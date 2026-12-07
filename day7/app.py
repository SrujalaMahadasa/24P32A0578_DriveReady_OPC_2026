
import uuid

from langgraph.types import Command
from graph import graph


print("======================================")
print("       SWEET CRUMBS AI WORKFORCE")
print("======================================")

while True:

    print("\nStart a new cake order.")

    msg = input("\nCustomer (or 'quit'): ").strip()

    if msg.lower() == "quit":
        print("Thank you!")
        break

    if not msg:
        print("Please enter a message.")
        continue

    # One conversation thread for one order
    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        }
    }

    try:

        # Continue collecting information
        while True:

            result = graph.invoke(
                {"message": msg},
                config
            )

            # Check whether owner approval is required
            if "__interrupt__" in result:

                order = result["__interrupt__"][0].value["order"]

                print("\n========== OWNER APPROVAL ==========")
                print(f"Customer: {order['name']}")
                print(f"Item: {order['qty']} x {order['item']}")
                print(f"Pickup date: {order['date']}")
                print(f"Eggless: {order['eggless']}")
                print(f"Total: Rs {order['total']}")
                print("====================================")

                answer = input(
                    "\nOwner, approve this order? (yes/no): "
                ).strip().lower()

                # Resume the interrupted graph
                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

                print("\nBot:", result["reply"])

                break

            # Display follow-up question
            print("\nBot:", result["reply"])

            # If details are incomplete, continue conversation
            if not result.get("complete", False):

                msg = input("\nCustomer: ").strip()

                if msg.lower() == "quit":
                    print("Order conversation ended.")
                    break

                if not msg:
                    print("Please enter your answer.")
                    msg = input("\nCustomer: ").strip()

                continue

            break

    except Exception as e:

        print("\nBot: Sorry, something went wrong.")
        print("Error:", e)
