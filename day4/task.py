import csv
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


# --------------------------------------------------
# 1. PROJECT PATHS AND API KEY
# --------------------------------------------------

DAY4_DIR = Path(__file__).resolve().parent
ROOT_DIR = DAY4_DIR.parent

load_dotenv(ROOT_DIR / ".env")

if not __import__("os").getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

ORDERS_FILE = DAY4_DIR / "orders.csv"
TESTS_FILE = DAY4_DIR / "tests.csv"


# --------------------------------------------------
# 2. BAKERY DETAILS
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
# 3. LLM SETUP
# --------------------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)


# --------------------------------------------------
# 4. PYDANTIC ORDER MODEL
# --------------------------------------------------

class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(ge=1, description="Quantity must be at least 1")
    date: str = Field(description="Pickup date")
    eggless: bool = Field(description="Whether eggless is required")


# --------------------------------------------------
# 5. TOOL 1 - GET PRICE
# --------------------------------------------------

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the price of a bakery item and calculate the total amount."""

    item = item.lower().strip()

    if item not in MENU:
        return "This item is not available in our bakery."

    if qty < 1:
        return "Invalid quantity. Quantity must be at least 1."

    total = MENU[item] * qty

    return (
        f"{qty} {item}(s) cost Rs {total}. "
        f"Price per item is Rs {MENU[item]}."
    )


# --------------------------------------------------
# 6. TOOL 2 - CHECK BAKERY HOURS
# --------------------------------------------------

@tool
def is_open(day: str) -> str:
    """Check the bakery opening hours for a given day."""

    day = day.lower().strip()

    if day not in HOURS:
        return "Please provide a valid day of the week."

    return f"On {day.capitalize()}, bakery hours are {HOURS[day]}."


# --------------------------------------------------
# 7. TOOL 3 - SAVE CUSTOMER ORDER
# --------------------------------------------------

@tool
def log_order(
    name: str,
    item: str,
    qty: int,
    date: str,
    eggless: bool
) -> str:
    """Validate and save a complete customer order into orders.csv."""

    try:
        order = Order(
            name=name,
            item=item.lower().strip(),
            qty=qty,
            date=date,
            eggless=eggless
        )
    except Exception as error:
        return f"Order not saved. Invalid order details: {error}"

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
        f"Item: {order.item}. Quantity: {order.qty}. "
        f"Total: Rs {total}."
    )


# --------------------------------------------------
# 8. TOOL 4 - CHECK MENU
# --------------------------------------------------

@tool
def check_menu(item: str) -> str:
    """Check whether a particular bakery item is available."""

    item = item.lower().strip()

    if item in MENU:
        return f"Yes, {item} is available."

    return (
        f"Sorry, {item} is not available. "
        "We have plum cake, chocolate cake and cupcakes."
    )


# --------------------------------------------------
# 9. TOOL 5 - BULK ORDER CALCULATION
# --------------------------------------------------

@tool
def calculate_bulk_order(item: str, qty: int) -> str:
    """Calculate the total price for a bulk bakery order."""

    item = item.lower().strip()

    if item not in MENU:
        return "This item is not available."

    if qty < 1:
        return "Invalid quantity. Quantity must be at least 1."

    total = MENU[item] * qty

    return f"Total price for {qty} {item}(s) is Rs {total}."


# --------------------------------------------------
# 10. CREATE THE MAIN AI AGENT
# --------------------------------------------------

SYSTEM = """
You are Sweet Crumbs, a helpful assistant for Sweet Crumbs Home Bakery.

Available items and prices:
- Plum cake: Rs 500
- Chocolate cake: Rs 650
- Cupcake: Rs 80

All our cakes have an eggless option.

Rules:
1. Use tools to check prices, availability and bakery timings.
2. Use calculate_bulk_order for bulk price calculations.
3. Before saving an order, collect the customer's name, item,
   quantity and pickup date.
4. Ask for any missing order details.
5. Never save an incomplete or invalid order.
6. Quantity must be at least 1.
7. Use log_order only when all required details are available
   and the customer clearly wants to place the order.
8. We require 24 hours' advance notice for orders.
9. Do not claim an order is saved unless log_order succeeds.
10. Do not invent menu items, prices or business information.
11. If an item is unavailable, politely explain this and show
    the available bakery items.
12. Keep responses simple and friendly.
"""

bakery_tools = [
    get_price,
    is_open,
    log_order,
    check_menu,
    calculate_bulk_order
]

agent = create_agent(
    model=llm,
    tools=bakery_tools,
    system_prompt=SYSTEM
)


# --------------------------------------------------
# 11. CHAT WITH THE BAKERY ASSISTANT
# --------------------------------------------------

def get_ai_text(messages):
    """Get the latest AI response from agent messages."""

    for message in reversed(messages):
        if isinstance(message, AIMessage):
            content = message.content

            if isinstance(content, str):
                return content

            return str(content)

    return "No AI response received."


def run_chat():
    print("\n--- Sweet Crumbs Bakery Assistant ---")
    print("Type 'exit' to return to the main menu.\n")

    history = []

    while True:
        question = input("You: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            result = agent.invoke({
                "messages": history + [HumanMessage(content=question)]
            })

            history = result["messages"]

            print("\nAssistant:", get_ai_text(history), "\n")

        except Exception as error:
            print("Error:", error)


# --------------------------------------------------
# 12. STRUCTURED OUTPUT TESTS
# --------------------------------------------------

def run_structured_tests():
    print("\n--- Structured Output Tests ---")

    structured_llm = llm.with_structured_output(Order)

    test_messages = [
        "Hey I'm Ravi, need 2 chocolate cakes eggless for 24 Dec.",
        "This is Priya, one plum cake, normal one, pickup on 25 Dec.",
        "John needs 5 eggless cupcakes for 26 Dec.",
        "Anu wants 3 eggless plum cakes on 27 Dec.",
        "Rahul wants 2 normal cupcakes for 28 Dec."
    ]

    passed = 0

    for index, message in enumerate(test_messages, start=1):
        print(f"\nTest {index}: {message}")

        try:
            result = structured_llm.invoke(message)
            print(result.model_dump())

            if isinstance(result, Order):
                passed += 1
                print("PASS")
            else:
                print("FAIL")

        except Exception as error:
            print("FAIL:", error)

    print(f"\nStructured Output Score: {passed}/5")


# --------------------------------------------------
# 13. VAGUE TOOL DESCRIPTION EXPERIMENT
# --------------------------------------------------

@tool("tool1")
def vague_menu_tool(item: str) -> str:
    """does stuff"""

    item = item.lower().strip()

    if item in MENU:
        return f"Yes, {item} is available."

    return f"Sorry, {item} is not available."


def run_tool_experiment():
    print("\n--- Vague Tool Description Experiment ---")

    vague_agent = create_agent(
        model=llm,
        tools=[vague_menu_tool],
        system_prompt=(
            "You are a bakery assistant. "
            "Use the available tool to answer questions about "
            "whether a bakery item is available."
        )
    )

    question = input(
        "Ask about a bakery item (example: Is chocolate cake available?): "
    )

    try:
        result = vague_agent.invoke({
            "messages": [HumanMessage(content=question)]
        })

        print("\n--- Experiment Trace ---")

        tool_count = 0

        for message in result["messages"]:
            message.pretty_print()

            if isinstance(message, AIMessage):
                tool_count += len(message.tool_calls)

        print("\nTool calls:", tool_count)

        if tool_count == 0:
            print("The agent did not use tool1 for this question.")
        else:
            print("The agent selected a tool.")

    except Exception as error:
        print("Experiment error:", error)


# --------------------------------------------------
# 14. AGENT TRACE
# --------------------------------------------------

def run_trace():
    print("\n--- Agent Trace ---")

    question = input("Enter a bakery question: ")

    try:
        result = agent.invoke({
            "messages": [HumanMessage(content=question)]
        })

        messages = result["messages"]

        print("\n--- Complete Execution Trace ---")

        for message in messages:
            message.pretty_print()

        model_calls = sum(
            1 for message in messages
            if isinstance(message, AIMessage)
        )

        tool_calls = sum(
            len(message.tool_calls)
            for message in messages
            if isinstance(message, AIMessage)
        )

        tool_results = sum(
            1 for message in messages
            if isinstance(message, ToolMessage)
        )

        print("\n--- Trace Summary ---")
        print("Model calls:", model_calls)
        print("Tool calls:", tool_calls)
        print("Tool results:", tool_results)

    except Exception as error:
        print("Trace error:", error)


# --------------------------------------------------
# 15. AUTOMATED TESTING USING tests.csv
# --------------------------------------------------

def run_csv_tests():
    print("\n--- Automated Tests from tests.csv ---")

    if not TESTS_FILE.exists():
        print("tests.csv not found in the day4 folder.")
        return

    passed = 0
    failed = 0

    with open(TESTS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "test_number",
            "input",
            "expected_keywords"
        }

        if not required_columns.issubset(set(reader.fieldnames or [])):
            print("CSV columns are incorrect.")
            print("Required columns:", required_columns)
            return

        test_cases = list(reader)

    for test in test_cases:
        test_number = test["test_number"]
        question = test["input"]
        expected = [
            word.strip().lower()
            for word in test["expected_keywords"].split(";")
            if word.strip()
        ]

        print(f"\nTest {test_number}: {question}")

        try:
            result = agent.invoke({
                "messages": [HumanMessage(content=question)]
            })

            actual = get_ai_text(result["messages"])
            actual_lower = actual.lower()

            print("Assistant:", actual)

            missing = [
                word for word in expected
                if word not in actual_lower
            ]

            if not missing:
                print("PASS")
                passed += 1
            else:
                print("FAIL")
                print("Expected keywords not found:", missing)
                failed += 1

        except Exception as error:
            print("FAIL:", error)
            failed += 1

    total = passed + failed

    print("\n========== TEST RESULTS ==========")
    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", failed)

    if total > 0:
        print(f"Score: {passed}/{total} ({passed / total * 100:.1f}%)")


# --------------------------------------------------
# 16. MAIN MENU
# --------------------------------------------------

def main():
    while True:
        print("\n================================")
        print("     SWEET CRUMBS AI AGENT")
        print("================================")
        print("1. Chat with Bakery Assistant")
        print("2. Run Structured Output Tests")
        print("3. Test Vague Tool Description")
        print("4. Read Agent Trace")
        print("5. Run Automated CSV Tests")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            run_chat()

        elif choice == "2":
            run_structured_tests()

        elif choice == "3":
            run_tool_experiment()

        elif choice == "4":
            run_trace()

        elif choice == "5":
            run_csv_tests()

        elif choice == "6":
            print("Thank you for using Sweet Crumbs AI!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()