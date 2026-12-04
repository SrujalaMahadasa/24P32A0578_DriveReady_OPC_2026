import csv
from pathlib import Path
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent

# Import the working Day 5 components
from task import llm, search_faq, get_price, is_open, log_order


# --------------------------------------------------
# 1. STATE
# --------------------------------------------------

class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str


# --------------------------------------------------
# 2. INTENT CLASSIFIER
# --------------------------------------------------

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = customer wants to buy, book or place a cake order. "
            "faq = customer asks about prices, delivery, timings or policies. "
            "other = greetings or unrelated messages. "
            "If the customer asks whether a cake can be made by a date, "
            "classify as faq unless they clearly ask to place an order."
        )
    )



classifier = llm.with_structured_output(
    Intent,
    method="json_schema",
    strict=True
)


# --------------------------------------------------
# 3. CREATE TWO FOCUSED AGENTS
# --------------------------------------------------

FAQ_PROMPT = """
You answer questions for Sweet Crumbs Home Bakery.

Use get_price for prices.
Use is_open for timings.
Use search_faq for bakery policies.

Never guess information.
If the answer is not found, say:
"I'll check with the owner."

Keep answers under 50 words.
"""

ORDER_PROMPT = """
You take cake orders for Sweet Crumbs Home Bakery.

Available menu items:
- Chocolate cake
- Plum cake
- Cupcakes

Eggless cakes are available at the same price as regular cakes.

Use get_price to calculate prices.
Before calling log_order, collect:
- Customer name
- Cake item
- Quantity
- Pickup date

Accept plum cake as a valid menu item.
Do not reject an item that is listed above.

If any detail is missing, ask the customer.
Never save an incomplete order.
After saving, read the order details back.

Keep answers under 60 words.
"""

faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT
)


# --------------------------------------------------
# 4. GRAPH NODES
# --------------------------------------------------

def classify(state: BakeryState) -> dict:
    result = classifier.invoke(state["message"])

    print("Detected intent:", result.intent)

    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    return result["messages"][-1].content


def answer_faq(state: BakeryState) -> dict:
    reply = ask_agent(faq_agent, state["message"])
    return {"reply": reply}


def take_order(state: BakeryState) -> dict:
    reply = ask_agent(order_agent, state["message"])
    return {"reply": reply}


def other(state: BakeryState) -> dict:
    return {
        "reply": (
            "Hello from Sweet Crumbs! I can help with cakes, "
            "prices, orders and our policies."
        )
    }


# --------------------------------------------------
# 5. ROUTING FUNCTION
# --------------------------------------------------

def route(state: BakeryState) -> str:
    return state["intent"]


# --------------------------------------------------
# 6. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

builder = StateGraph(BakeryState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "order": "order",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()


# --------------------------------------------------
# 7. TEST MESSAGES AND STREAM OUTPUT
# --------------------------------------------------

tests = [
    "Do you deliver to my area?",
    "I'm Ravi, book 2 eggless plum cakes for 24 Dec",
    "Good morning!",
    "Is the plum cake nut-free?",
    "I want to know if you can make 2 cakes by tomorrow",
    "Hi",
    "Hi, naaku chocolate cake price cheppandi"
]

def run_tests():
    print("\n========== DAY 6 AUTOMATED TESTS ==========")

    test_file = Path(__file__).with_name("tests.csv")

    passed = 0
    total = 0

    with open(test_file, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for test in reader:
            total += 1

            message = test["input"]
            expected = test["expected_intent"].strip().lower()

            print(f"\nTest {total}: {message}")

            try:
                result = classifier.invoke(message)
                actual = result.intent.lower()

                if actual == expected:
                    print(f"PASS | Expected: {expected} | Actual: {actual}")
                    passed += 1
                else:
                    print(f"FAIL | Expected: {expected} | Actual: {actual}")

            except Exception as e:
                print("ERROR:", e)

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}/{total}")

    if total > 0:
        percentage = (passed / total) * 100
        print(f"Success rate: {percentage:.1f}%")

    print("==================================")



# --------------------------------------------------
# 8. INTERACTIVE CHAT
# --------------------------------------------------

def chat():
    print("\nWelcome to Sweet Crumbs Router!")
    print("Type 'exit' to stop.\n")

    while True:
        message = input("Customer: ")

        if message.lower().strip() == "exit":
            print("Goodbye!")
            break

        result = graph.invoke({"message": message})

        print("Bakery:", result["reply"])


# --------------------------------------------------
# 9. MAIN MENU
# --------------------------------------------------
4
if __name__ == "__main__":

    while True:
        print("\n===== DAY 6 LANGGRAPH ROUTER =====")
        print("1. Run automated tests")
        print("2. Chat with router")
        print("3. Display graph workflow")
        print("4. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            run_tests()

        elif choice == "2":
            chat()

        elif choice == "3":
            print("\nGenerating workflow...\n")

            try:
                mermaid = graph.get_graph().draw_mermaid()
                print(mermaid)

                with open("day6_workflow.mmd", "w", encoding="utf-8") as file:
                    file.write(mermaid)

                print("\nWorkflow saved successfully!")
                input("\nPress Enter to return to menu...")

            except Exception as e:
                print("Error:", e)
                input("\nPress Enter to return to menu...")

        elif choice == "4":
            print("Day 6 program closed.")
            break

        else:
            print("Invalid choice. Try again.")
