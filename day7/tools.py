import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load API key from the existing root .env file
load_dotenv()

# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Bakery menu and prices
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}


def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved order to the orders file."""

    os.makedirs(os.path.dirname(path), exist_ok=True)

    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "name",
                "item",
                "qty",
                "date",
                "eggless",
                "total"
            ]
        )

        if is_new:
            writer.writeheader()

        writer.writerow(order)