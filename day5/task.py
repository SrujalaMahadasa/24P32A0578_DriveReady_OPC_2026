import os
import csv
from pathlib import Path
from typing import Literal

import chromadb
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver


# --------------------------------------------------
# 1. PROJECT SETUP
# --------------------------------------------------

DAY5_DIR = Path(__file__).resolve().parent
ROOT_DIR = DAY5_DIR.parent

load_dotenv(ROOT_DIR / ".env")

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

ORDERS_FILE = DAY5_DIR / "orders.csv"
TESTS_FILE = DAY5_DIR / "tests.csv"


# --------------------------------------------------
# 2. BAKERY MENU AND HOURS
# --------------------------------------------------

MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}

HOURS = {
    "monday": "9 AM to 8 PM",
    "tuesday": "9 AM to 8 PM",
    "wednesday": "9 AM to 8 PM",
    "thursday": "9 AM to 8 PM",
    "friday": "9 AM to 8 PM",
    "saturday": "9 AM to 8 PM",
    "sunday": "10 AM to 6 PM"
}


# --------------------------------------------------
# 3. BAKERY KNOWLEDGE BASE
# --------------------------------------------------

FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All our cakes have eggless versions at the same price.",
    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A message on the cake is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm."
}

client = chromadb.Client()

faq = client.get_or_create_collection(
    name="sweet_crumbs_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)

print(f"{faq.count()} bakery facts stored in ChromaDB.")


# --------------------------------------------------
# 4. LLM SETUP
# --------------------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)


# --------------------------------------------------
# 5. PYDANTIC ORDER MODEL
# --------------------------------------------------

class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(ge=1)
    date: str = Field(description="Pickup date")
    eggless: bool


# --------------------------------------------------
# 6. TOOL - GET PRICE
# --------------------------------------------------

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the price of a bakery item and calculate the total."""

    item = item.lower().strip()

    if item not in MENU:
        return "This item is not available."

    if qty < 1:
        return "Invalid quantity. Quantity must be at least 1."

    total = MENU[item] * qty

    return f"{qty} {item}(s) cost Rs {total}."


# --------------------------------------------------
# 7. TOOL - CHECK OPENING HOURS
# --------------------------------------------------

@tool
def is_open(day: str) -> str:
    """Check bakery opening hours for a given day."""

    day = day.lower().strip()

    if day not in HOURS:
        return "Please provide a valid day."

    return f"On {day}, bakery hours are {HOURS[day]}."


# --------------------------------------------------
# 8. TOOL - SAVE ORDER
# --------------------------------------------------

@tool
def log_order(
    name: str,
    item: str,
    qty: int,
    date: str,
    eggless: bool
) -> str:
    """Validate and save a complete customer order to orders.csv."""

    try:
        order = Order(
            name=name,
            item=item.lower().strip(),
            qty=qty,
            date=date,
            eggless=eggless
        )
    except Exception as error:
        return f"Order not saved. Invalid details: {error}"

    file_exists = ORDERS_FILE.exists()

    with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Customer Name",
                "Item",
                "Quantity",
                "Pickup Date",
                "Eggless"
            ])

        writer.writerow([
            order.name,
            order.item,
            order.qty,
            order.date,
            order.eggless
        ])

    total = MENU[order.item] * order.qty

    return (
        f"Order successfully saved for {order.name}. "
        f"Total amount is Rs {total}."
    )


# --------------------------------------------------
# 9. TOOL - SEARCH FAQ USING CHROMADB
# --------------------------------------------------

@tool
def search_faq(question: str) -> str:
    """Search bakery policies and FAQs about delivery, payment,
    cancellation, photo cakes, allergens, storage, candles,
    cake messages, discounts, eggless options and pickup."""

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results["documents"][0]
    distances = results["distances"][0]

    relevant_facts = []

    for document, distance in zip(documents, distances):
        if distance <= 1.3:
            relevant_facts.append(document)

    if not relevant_facts:
        return "No relevant policy found. Please check with the owner."

    return "\n".join(relevant_facts)


# --------------------------------------------------
# 10. CREATE AGENT WITH MEMORY
# --------------------------------------------------

SYSTEM = """
ROLE:
You are the friendly assistant for Sweet Crumbs Home Bakery.

RULES:
1. Use get_price for prices. Never guess prices.
2. Use is_open for bakery timings. Never guess timings.
3. For every policy question, use search_faq.
4. Answer policy questions ONLY using relevant facts returned
   by search_faq.
5. If search_faq says no relevant policy was found, say:
   "I'll check with the owner."
6. Before using log_order, collect the customer's name,
   item, quantity and pickup date.
7. Ask the customer for any missing details.
8. Never save incomplete or invalid orders.
9. Quantity must be at least 1.
10. Never claim an order was saved unless log_order succeeds.

FORMAT:
Keep responses under 60 words.
Be friendly.
Reply in English or Telugu, matching the customer.
"""


memory = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=[
        get_price,
        is_open,
        log_order,
        search_faq
    ],
    system_prompt=SYSTEM,
    checkpointer=memory
)


# --------------------------------------------------
# 11. CHAT FUNCTION WITH CUSTOMER MEMORY
# --------------------------------------------------

def chat(thread_id: str, text: str) -> str:
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = agent.invoke(
            {
                "messages": [
                    {"role": "user", "content": text}
                ]
            },
            config
        )

        last_message = result["messages"][-1]

        return last_message.content

    except Exception as error:
        print("Agent error:", error)
        return "Sorry, I'm a little busy. Please try again."


# --------------------------------------------------
# 12. TEST CUSTOMER MEMORY
# --------------------------------------------------

def run_memory_demo():
    print("\n--- Customer Memory Test ---")

    print("\nCustomer Ravi:")
    print(chat("ravi", "Hi, I'm Ravi. Do you deliver? My order is about Rs 1,300."))

    print("\nRavi asks another question:")
    print(chat("ravi", "Does the plum cake have nuts?"))

    print("\nCustomer Sravani:")
    print(chat("sravani", "Can I cancel tomorrow morning if I pick up tomorrow evening?"))

    print("\nRavi asks a follow-up:")
    print(chat("ravi", "What's my name, and will I pay for delivery?"))

    print("\nSravani asks about her name:")
    print(chat("sravani", "Do you remember my name?"))

    print("\nMemory test completed.")


# --------------------------------------------------
# 13. AUTOMATED TESTS FROM tests.csv
# --------------------------------------------------

def get_response_text(thread_id, question):
    response = chat(thread_id, question)

    if isinstance(response, str):
        return response

    return str(response)


def run_tests():
    print("\n--- Day 5 Automated Tests ---")

    if not TESTS_FILE.exists():
        print("tests.csv not found.")
        return

    passed = 0
    failed = 0

    with open(TESTS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        test_cases = list(reader)

    for test in test_cases:
        number = test["test_number"]
        question = test["input"]

        expected = [
            word.strip().lower()
            for word in test["expected_keywords"].split(";")
            if word.strip()
        ]

        print(f"\nTest {number}: {question}")

        # A new thread keeps every test independent.
        actual = get_response_text(
            f"test_{number}",
            question
        )

        print("Assistant:", actual)

        actual_lower = actual.lower()

        if all(word in actual_lower for word in expected):
            print("PASS")
            passed += 1
        else:
            print("FAIL")
            print("Expected keywords:", expected)
            failed += 1

    total = passed + failed

    print("\n========== TEST RESULTS ==========")
    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", failed)

    if total > 0:
        print(f"Pass rate: {passed / total * 100:.1f}%")


# --------------------------------------------------
# 14. INTERACTIVE CUSTOMER CHAT
# --------------------------------------------------

def run_customer_chat():
    thread_id = input("Enter customer ID: ").strip()

    if not thread_id:
        print("Customer ID cannot be empty.")
        return

    print("\nSweet Crumbs Assistant")
    print("Type 'exit' to return to the menu.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() == "exit":
            break

        if question:
            print("Assistant:", chat(thread_id, question))


# --------------------------------------------------
# 15. MAIN MENU
# --------------------------------------------------

def main():
    print("\nSweet Crumbs FAQ Knowledge Base")
    print(f"{faq.count()} facts loaded.")

    while True:
        print("\n================================")
        print("       SWEET CRUMBS DAY 5")
        print("================================")
        print("1. Chat with Bakery Assistant")
        print("2. Test Customer Memory")
        print("3. Run Automated Tests")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            run_customer_chat()

        elif choice == "2":
            run_memory_demo()

        elif choice == "3":
            run_tests()

        elif choice == "4":
            print("Thank you!")
            break

        else:
            print("Invalid choice. Enter 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
