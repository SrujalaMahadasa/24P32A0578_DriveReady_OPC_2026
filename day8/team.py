
import json
import logging
from typing import Literal

from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from tools import llm
from agents import (
    sales, marketing, owner_approval,
    operations, decline
)

log = logging.getLogger("team")


# Shared information between team members
class TeamState(TypedDict, total=False):
    message: str       # Input read by supervisor and agents
    reply: str         # Reply written by sales, marketing or operations
    order: dict        # Order written by sales, read by approval and operations
    approved: bool     # Decision written by owner_approval
    invoice: str       # Invoice written by operations
    post: str          # Post written by marketing
    done: list         # Completed roles written by agents
    next: str          # Next role selected by supervisor


class Decision(BaseModel):
    next: Literal[
        "marketing",
        "sales",
        "operations",
        "FINISH"
    ]

    reason: str = Field(
        description="One short reason for the decision"
    )


SUPERVISOR_PROMPT = """
You manage the Sweet Crumbs Home Bakery team.

Choose who should work next.

- marketing: Owner asks for a post, offer or promotion.
- sales: Customer asks a question or wants to order.
- operations: A complete order exists and is ready for approval.
- FINISH: The request has already been handled.

Each worker should act at most once per request.
Never send an incomplete order for approval.
"""


decider = llm.with_structured_output(Decision)


# SUPERVISOR
def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    message = state.get("message", "")

    # Code rules first
    if "approved" in state:
        nxt = "FINISH"
        why = "Owner decision has been handled"

    elif "decline" in done:
        nxt = "FINISH"
        why = "Owner rejected the order"

    elif "marketing" in done:
        nxt = "FINISH"
        why = "Marketing draft completed"

    elif "operations" in done:
        nxt = "FINISH"
        why = "Order saved and invoice generated"

    elif "Owner:" in message:
        nxt = "marketing"
        why = "Owner requested marketing content"

    elif "sales" in done and not state.get("order"):
        nxt = "FINISH"
        why = "Customer question answered or details are incomplete"

    elif state.get("order") and "sales" in done:
        nxt = "operations"
        why = "Complete order is ready for owner approval"

    else:
        # LLM fallback when no code rule matches
        summary = {
            "message": message,
            "done": done,
            "has_order": bool(state.get("order"))
        }

        decision = decider.invoke([
            ("system", SUPERVISOR_PROMPT),
            ("human", json.dumps(summary))
        ])

        nxt = decision.next
        why = decision.reason

    log.info(
        "supervisor -> %s (%s)",
        nxt,
        why
    )

    return {"next": nxt}


def route(state: TeamState) -> str:
    return state["next"]


def after_approval(state: TeamState) -> str:
    if state["approved"]:
        return "operations"

    return "decline"


# BUILD GRAPH
builder = StateGraph(TeamState)

nodes = [
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline)
]

for name, function in nodes:
    builder.add_node(name, function)


builder.add_edge(START, "supervisor")


builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END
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


for name in ["sales", "marketing", "operations", "decline"]:
    builder.add_edge(name, "supervisor")


graph = builder.compile(
    checkpointer=InMemorySaver()
)
