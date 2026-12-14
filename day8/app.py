
import logging
import uuid

from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler("team.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

from team import graph


print("\n======================================")
print("   SWEET CRUMBS HOME BAKERY TEAM")
print("======================================")
print("Enter a customer message.")
print("Start with 'Owner:' for marketing requests.")
print("Type 'quit' to stop.")


while True:
    msg = input("\nYou: ").strip()

    if msg.lower() == "quit":
        print("Thank you!")
        break

    if not msg:
        print("Please enter a message.")
        continue

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        },
        "recursion_limit": 15
    }

    try:
        result = graph.invoke(
            {
                "message": msg,
                "done": []
            },
            config
        )

        # Check whether owner approval is required
        if result.get("__interrupt__"):

            order = result["__interrupt__"][0].value["order"]

            print("\n========== OWNER APPROVAL ==========")
            print("Customer:", order["name"])
            print("Item:", order["item"])
            print("Quantity:", order["qty"])
            print("Pickup:", order["date"])
            print("Eggless:", order["eggless"])
            print("Total: Rs", order["total"])

            answer = input(
                "\nOwner, approve this order? (yes/no): "
            ).strip()

            result = graph.invoke(
                Command(resume=answer),
                config
            )

        print("\nBot:", result.get(
            "reply",
            "The request has been completed."
        ))

    except GraphRecursionError:
        print(
            "Bot: Sorry, that took longer than expected. "
            "The owner will reply personally."
        )

    except Exception:
        logging.getLogger("team").exception(
            "An error occurred"
        )

        print(
            "Bot: Sorry, something went wrong. "
            "Please try again."
        )
