
import json
from typing import Optional, Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, MENU, save_order


# Pydantic model for extracting available order details
class OrderDraft(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Customer's first name, or null if not provided"
    )

    item: Optional[str] = Field(
        default=None,
        description="Requested cake item, using the customer's actual words"
    )

    qty: Optional[int] = Field(
        default=None,
        description="Quantity requested, or null if missing"
    )

    date: Optional[str] = Field(
        default=None,
        description="Pickup date explicitly provided by customer, or null"
    )

    eggless: Optional[bool] = Field(
        default=None,
        description="True for eggless, false for regular, null if not specified"
    )


# Final validated order
class Order(BaseModel):
    name: str = Field(min_length=1)

    item: Literal[
        "plum cake",
        "chocolate cake",
        "cupcake"
    ]

    qty: int = Field(ge=1)

    date: str = Field(min_length=1)

    eggless: bool


# Graph state
class BakeryState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    complete: bool
    reply: str


# Structured extraction model
extractor = llm.with_structured_output(
    OrderDraft,
    method="json_schema",
    strict=True
)


# Node 1: Sales Agent

def sales(state: BakeryState) -> dict:

    message = state["message"]

    # Keep previous order details
    previous_order = state.get("order", {})

    prompt = f"""
You are the Sales Assistant for Sweet Crumbs Home Bakery.

Extract order information from the customer's LATEST message.

Previously collected details:
{json.dumps(previous_order)}

Latest customer message:
{message}

Rules:
1. Extract only information explicitly provided by the customer.
2. Never invent a name, item, quantity, date or eggless preference.
3. Never replace a missing date with today's date.
4. Never convert an unsupported item into a valid menu item.
5. If the customer corrects an earlier detail, use the new detail.
6. For eggless, use true for eggless and false for regular.
7. If eggless preference is not mentioned, return null.
8. If a detail is not supplied in this message, return null.
"""

    extracted = extractor.invoke(prompt)

    new_details = extracted.model_dump()

    # Merge new details with previously collected details
    order = previous_order.copy()

    for key, value in new_details.items():
        if value is not None:
            order[key] = value

    
# Normalize item names before checking the menu
    if order.get("item"):
        item = order["item"].strip().lower()

    item_aliases = {
        "plum cakes": "plum cake",
        "chocolate cakes": "chocolate cake",
        "cupcakes": "cupcake"
    }

    item = item_aliases.get(item, item)

    if item not in MENU:
        return {
            "order": order,
            "complete": False,
            "reply": (
                f"Sorry, we don't have {item} in our menu. "
                "We currently offer plum cake, chocolate cake "
                "and cupcakes. Which would you like?"
            )
        }

    order["item"] = item


    # Ask for missing details one at a time
    questions = {
        "name": "May I know your name, please?",
        "item": "Which cake would you like: plum cake, chocolate cake or cupcake?",
        "qty": "How many cakes would you like?",
        "date": "When would you like to pick up your order?",
        "eggless": "Would you like your cake eggless or regular?"
    }

    for field, question in questions.items():

        if field not in order or order[field] is None or order[field] == "":
            return {
                "order": order,
                "complete": False,
                "reply": question
            }

    # Validate the complete order
    validated = Order.model_validate(order)

    order = validated.model_dump()

    # Calculate price
    order["total"] = MENU[order["item"]] * order["qty"]

    print("\nSales: All order details collected successfully.")

    return {
        "order": order,
        "complete": True,
        "reply": "All order details collected."
    }


# Node 2: Owner approval
def owner_approval(state: BakeryState) -> dict:

    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower() in ("yes", "y")
    )

    return {
        "approved": approved
    }


# Node 3: Operations
def operations(state: BakeryState) -> dict:

    order = state["order"]

    save_order(order)

    print("\nOperations: Order saved successfully.")

    return {
        "reply": (
            f"Your order is confirmed, {order['name']}! "
            f"{order['qty']} x {order['item']} "
            f"for {order['date']}. "
            f"Eggless: {order['eggless']}. "
            f"Total: Rs {order['total']}."
        )
    }


# Node 4: Decline
def decline(state: BakeryState) -> dict:

    return {
        "reply": (
            "Sorry, the owner has not approved this order. "
            "Please contact the bakery for assistance."
        )
    }


# Route after collecting details
def after_sales(state: BakeryState) -> str:

    if state["complete"]:
        return "owner_approval"

    return "end"


# Route after owner decision
def after_approval(state: BakeryState) -> str:

    if state["approved"]:
        return "operations"

    return "decline"


# Build graph
builder = StateGraph(BakeryState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")

builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "owner_approval": "owner_approval",
        "end": END
    }
)

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)


# Compile with conversation memory
graph = builder.compile(
    checkpointer=InMemorySaver()
)
