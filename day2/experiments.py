
import json
import functools
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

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


def ask(system_prompt, user_message):
    """Send a question to the AI model."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        temperature=0.3
    )
    return response.choices[0].message.content


# EXPERIMENT 1: PROMPT PARTS

def experiment1():
    print("\n--- EXPERIMENT 1: PROMPT PARTS ---")

    prompt_without_rules = """
    You are a friendly assistant for Sweet Crumbs Home Bakery.
    We make cakes and cupcakes.
    """

    prompt_with_rules = """
    You are a friendly assistant for Sweet Crumbs Home Bakery.
    We make cakes and cupcakes.

    RULES:
    - Orders need 24 hours' notice.
    - Never promise a delivery time.
    - If information is unknown, say I'll check with the owner.
    """

    question = "Can you deliver a cake in 1 hour?"

    print("\nWithout rules:")
    print(ask(prompt_without_rules, question))

    print("\nWith rules:")
    print(ask(prompt_with_rules, question))


# EXPERIMENT 2: FEW-SHOT CLASSIFICATION

def experiment2():
    print("\n--- EXPERIMENT 2: FEW-SHOT CLASSIFICATION ---")

    prompt = """
    Classify bakery customer messages into one category:
    PRICE, ORDER, MENU, or OTHER.

    Examples:
    Message: How much is a chocolate cake?
    Category: PRICE

    Message: I want to order two cupcakes.
    Category: ORDER

    Message: What cakes are available?
    Category: MENU

    Return only the category name.
    """

    messages = [
        "What is the price of plum cake?",
        "I need one eggless chocolate cake.",
        "Do you have cupcakes?",
        "Can you deliver in one hour?",
        "I want to buy three cupcakes."
    ]

    for message in messages:
        result = ask(prompt, message)
        print(f"Message: {message}")
        print(f"Category: {result}\n")


# EXPERIMENT 3: JSON OUTPUT

def experiment3():
    print("\n--- EXPERIMENT 3: JSON OUTPUT ---")

    prompt = """
    You are a bakery order assistant.
    Return the order details as valid JSON only.

    Use these keys:
    name, item, qty, date, eggless.

    If a value is unknown, use null.
    Do not include Markdown or explanations.
    """

    question = """
    My name is Ravi. I want 2 eggless chocolate cakes
    for December 31.
    """

    result = ask(prompt, question)

    print("AI response:")
    print(result)

    try:
        order = json.loads(result)

        print("\nParsed JSON:")
        print(order)

        print("\nCustomer:", order["name"])
        print("Item:", order["item"])
        print("Quantity:", order["qty"])

    except (json.JSONDecodeError, TypeError):
        print("The response was not valid JSON.")


# EXPERIMENT 4: MEMORY TRIMMING

def experiment4():
    print("\n--- EXPERIMENT 4: MEMORY TRIMMING ---")

    system_prompt = """
    You are a friendly bakery assistant.
    Remember the customer's name during the conversation.
    """

    history = [
        {"role": "system", "content": system_prompt}
    ]

    MAX_TURNS = 2

    messages = [
        "My name is Ravi.",
        "I like chocolate cake.",
        "What flavours do you have?",
        "What is my name?"
    ]

    for message in messages:

        history.append({
            "role": "user",
            "content": message
        })

        recent = [history[0]] + history[1:][-MAX_TURNS * 2:]

        response = client.chat.completions.create(
            model=MODEL,
            messages=recent,
            temperature=0.3
        )

        reply = response.choices[0].message.content

        history.append({
            "role": "assistant",
            "content": reply
        })

        print("\nYou:", message)
        print("Bot:", reply)


# EXPERIMENT 5: YOUR OWN BUSINESS

MILL_CATALOGUE = {
    "wheat": 40,
    "ragi": 50,
    "jowar": 45
}


def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print("[LOG]", func.__name__, "->", result)
        return result
    return wrapper


@log_call
def calculate_mill_price(grain: str, quantity: int = 1) -> int:
    """Calculate the total price for grain quantity in kilograms."""
    return MILL_CATALOGUE[grain.lower().strip()] * quantity


def experiment5():
    print("\n--- EXPERIMENT 5: MY BUSINESS ---")

    mill_system = f"""
    ROLE: You are a friendly assistant for a local flour mill.

    FACTS:
    - We process and sell wheat, ragi and jowar.
    - Prices per kg: {json.dumps(MILL_CATALOGUE)} rupees.
    - Customers can ask about grain processing and purchasing.
    - We serve regular and new customers.

    RULES:
    - Be polite and simple.
    - Never invent prices or services.
    - If information is unknown, say "I'll check with the owner."

    FORMAT:
    Keep answers short and friendly.
    """

    questions = [
        "What is the price of wheat per kg?",
        "Do you sell ragi?",
        "Can you process jowar?"
    ]

    for question in questions:
        print("\nCustomer:", question)
        print("Assistant:", ask(mill_system, question))

    print("\nPrice calculation test:")
    print("5 kg wheat price:", calculate_mill_price("wheat", 5))


# RUN ALL EXPERIMENTS

if __name__ == "__main__":
    experiment1()
    experiment2()
    experiment3()
    experiment4()
    experiment5()

    print("\nAll five experiments completed!")
