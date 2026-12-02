
import json
import functools
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APIConnectionError

# Load API key
project_folder = Path(__file__).resolve().parent.parent

env_files = [
    project_folder / ".env",
    project_folder / "Day-1" / ".env",
    project_folder / "day1" / ".env",
    project_folder / "Day-2" / ".env"
]

for env_file in env_files:
    if env_file.exists():
        load_dotenv(env_file)
        break

# Connect to Groq
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"

# Bakery menu
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}

# System prompt
SYSTEM = f"""
ROLE: You are the friendly assistant for Sweet Crumbs Home Bakery.

FACTS:
Menu with prices in rupees: {json.dumps(MENU)}
Orders need 24 hours' notice.
All cakes have eggless versions.

RULES:
Never promise a delivery time.
If information is unknown, say "I'll check with the owner."
Remember the customer's name and order during the chat.
Orders must be placed at least 24 hours in advance.
Do not say an order is confirmed unless it actually is.

FORMAT:
Under 50 words.
Friendly tone.
Reply in English or Telugu matching the customer.
"""

# Decorator
def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}{args} -> {result}")
        return result
    return wrapper

# Price calculation
@log_call
def get_price(item: str, qty: int = 1) -> int:
    """Calculate the total price of bakery items."""
    return MENU[item.lower().strip()] * qty

# Chat history
history = [
    {"role": "system", "content": SYSTEM}
]

MAX_TURNS = 8

def chat(user_text: str) -> str:

    history.append({
        "role": "user",
        "content": user_text
    })

    # Keep recent conversation messages
    recent = [history[0]] + history[1:][-MAX_TURNS * 2:]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=recent,
            temperature=0.3
        )

        reply = response.choices[0].message.content

    except RateLimitError:
        reply = "We're a little busy. Please try again in a minute."

    except APIConnectionError:
        reply = "I can't reach the server right now. Please try again shortly."

    except Exception as error:
        print("Error:", error)
        reply = "Sorry, something went wrong. Please try again."

    history.append({
        "role": "assistant",
        "content": reply
    })

    return reply


# Test price calculation
print("Total for 6 cupcakes:", get_price("cupcake", 6))

# Chat loop
print("\nWelcome to Sweet Crumbs Bakery!")
print("Type 'bye' to exit.\n")

while True:

    text = input("You: ")

    if text.lower().strip() in ("bye", "exit", "quit"):
        print("Bot: Thank you for visiting Sweet Crumbs!")
        break

    print("Bot:", chat(text))
