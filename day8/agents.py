
import logging
from typing import Literal, Optional

from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import (
    llm, MENU, get_price, is_open,
    search_faq, save_order
)

log = logging.getLogger("team")


# Order details passed between agents
class Order(BaseModel):
    name: str = Field(
        description="Customer's first name"
    )

    item: Literal[
        "plum cake",
        "chocolate cake",
        "cupcake"
    ]

    qty: int = Field(
        description="Number of cakes",
        ge=1
    )

    date: str = Field(
        description="Pickup date as customer said it"
    )

    eggless: bool = Field(
        description="True for eggless, false for regular"
    )


class OrderCheck(BaseModel):
    complete: bool = Field(
        description="True only when all order details are explicitly provided"
    )

    order: Optional[Order] = Field(
        default=None,
        description="Complete order details when available"
    )


# SALES AGENT
SALES_PROMPT = """
You are Sales and Support for Sweet Crumbs Home Bakery.

Answer customer questions using get_price, is_open and search_faq.

Never invent prices, policies or availability.

If the customer wants to order, collect:
1. Customer name
2. Cake item
3. Quantity
4. Pickup date
5. Eggless or regular preference

Ask for missing details politely.
Do not guess missing details.

When all details are available, calculate the total using the menu.
Tell the customer that the owner must approve the order.

Keep replies under 60 words.
"""

sales_agent = create_agent(
    model=llm,
    tools=[get_price, is_open, search_faq],
    system_prompt=SALES_PROMPT
)


checker = llm.with_structured_output(OrderCheck)


def sales(state: dict) -> dict:
    message = state["message"]

    result = sales_agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    reply = result["messages"][-1].content

    update = {
        "reply": reply,
        "done": state.get("done", []) + ["sales"]
    }

    # Extract an order only when all details are provided
    check = checker.invoke([
        (
            "system",
            """
            Extract order details only when explicitly provided
            in the customer's message.

            Do not invent names, dates, quantities or preferences.
            Do not replace unavailable menu items with another item.

            Mark complete true only when name, item, quantity,
            pickup date and eggless or regular preference
            are all explicitly available.

            Otherwise mark complete false.
            """
        ),
        ("human", message)
    ])

    if check.complete and check.order:
        order = check.order.model_dump()

        order["total"] = (
            MENU[order["item"]] * order["qty"]
        )

        update["order"] = order

    log.info("sales: order=%s", update.get("order"))

    return update


# MARKETING AGENT
def marketing(state: dict) -> dict:
    post = llm.invoke([
        (
            "system",
            """
            You write short, warm Instagram posts
            for Sweet Crumbs Home Bakery.

            Keep the post under 40 words.
            Never invent prices, discounts or offers.
            """
        ),
        ("human", state["message"])
    ]).content

    log.info("marketing: draft post written")

    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# OWNER APPROVAL
def owner_approval(state: dict) -> dict:
    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower()
        in ("yes", "y")
    )

    log.info(
        "owner_approval: approved=%s",
        approved
    )

    return {"approved": approved}


# OPERATIONS AGENT
def operations(state: dict) -> dict:
    order = state["order"]

    # Save only after owner approval
    save_order(order)

    invoice = (
        f"INVOICE - Sweet Crumbs Home Bakery\n"
        f"{order['name']} - {order['qty']} x {order['item']}"
        f"{' (eggless)' if order['eggless'] else ''}"
        f" - pickup {order['date']}\n"
        f"Total: Rs {order['total']}"
    )

    log.info(
        "operations: saved and invoiced Rs %s",
        order["total"]
    )

    return {
        "invoice": invoice,
        "reply": f"Confirmed, {order['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# DECLINE AGENT
def decline(state: dict) -> dict:
    log.info("decline: owner said no")

    return {
        "reply": (
            "Sorry, we can't confirm this order right now. "
            "The owner will contact you shortly."
        ),
        "done": state.get("done", []) + ["decline"]
    }
