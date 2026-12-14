
import csv
import os

import chromadb
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool

# Load the root .env file
load_dotenv(
    dotenv_path=os.path.join(
        os.path.dirname(__file__), "..", ".env"
    )
)

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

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

FAQS = {
    "delivery": "We deliver within 5 km. Delivery charge is Rs 50. Delivery is free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 require a 50% advance through UPI.",
    "cancellation": "Orders can be cancelled free of charge up to 12 hours before pickup.",
    "photo_cake": "Photo cakes require 48 hours advance notice.",
    "notice": "Regular cake orders require 24 hours advance notice.",
    "eggless": "Eggless versions are available at the same price as regular cakes.",
    "allergens": "Plum cake contains nuts and dried fruits. Chocolate cakes and cupcakes are nut-free.",
    "storage": "Store cakes in the refrigerator and consume them within 3 days.",
    "message": "A free message of up to 20 letters can be added to the cake.",
    "candles": "Candles are provided free with cake orders.",
    "discounts": "Bulk order discounts require owner approval.",
    "pickup": "Pickup hours are Monday to Saturday, 9 AM to 8 PM, and Sunday, 10 AM to 6 PM."
}

# Persistent ChromaDB database
client = chromadb.PersistentClient(
    path=os.path.join(os.path.dirname(__file__), "data", "chroma")
)

faq = client.get_or_create_collection(
    name="sweet_crumbs_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)


@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the price of a bakery item for the requested quantity."""

    item = item.strip().lower()

    aliases = {
        "plum cakes": "plum cake",
        "chocolate cakes": "chocolate cake",
        "cupcakes": "cupcake"
    }

    item = aliases.get(item, item)

    if item not in MENU:
        return (
            f"{item} is not available. "
            f"We offer: {', '.join(MENU.keys())}."
        )

    if qty < 1:
        return "Quantity must be at least 1."

    total = MENU[item] * qty

    return f"{qty} x {item} = Rs {total}"


@tool
def is_open(day: str) -> str:
    """Check the bakery opening hours for a particular weekday."""

    day = day.strip().lower()

    if day not in HOURS:
        return "Please provide a valid weekday."

    return f"We are open {HOURS[day]} on {day}."


@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs frequently asked questions and policies."""

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "No relevant policy found. Please check with the owner."

    return "\n".join(documents)


def save_order(order: dict, path: str = None) -> None:
    """Save an approved order to the CSV file."""

    if path is None:
        path = os.path.join(
            os.path.dirname(__file__), "data", "orders.csv"
        )

    os.makedirs(os.path.dirname(path), exist_ok=True)

    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "name", "item", "qty",
                "date", "eggless", "total"
            ]
        )

        if is_new:
            writer.writeheader()

        writer.writerow(order)
