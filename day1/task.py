from openai import OpenAI
from dotenv import load_dotenv
import os

# Connect to Groq
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"

SYSTEM = """ROLE: You are the assistant for Sweet Crumbs Home Bakery.
FACTS: We bake to order. Orders need 24 hours' notice.
All cakes have eggless versions.
Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80.
RULES: Never promise a delivery time.
If the answer isn't in FACTS, say "I'll check with the owner."
FORMAT: Under 50 words, friendly, English or Telugu matching the customer.
"""


# Function to get AI response
def ask_ai(messages, temperature=0.2):
    response = client.chat.completions.create(
        model=MODEL,
        temperature=temperature,
        messages=messages
    )
    return response


# MAIN TASK: Sweet Crumbs first answer
print("\n===== SWEET CRUMBS FIRST ANSWER =====")

response = ask_ai([
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content":
     "Can I get an eggless cake today evening?"}
])

print(response.choices[0].message.content)
print("Token Usage:", response.usage)


# EXPERIMENT 1: TEMPERATURE
print("\n===== EXPERIMENT 1: TEMPERATURE =====")

question = "Write a tagline for Sweet Crumbs."

for temperature in [0.2, 1.2]:
    print("\nTemperature:", temperature)

    for i in range(3):
        result = ask_ai([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": question}
        ], temperature)

        print("Attempt", i + 1, ":",
              result.choices[0].message.content)


# EXPERIMENT 2: HALLUCINATION
print("\n===== EXPERIMENT 2: HALLUCINATION =====")

system_without_facts = """ROLE: You are the assistant
for Sweet Crumbs Home Bakery.
RULES: If the answer is not known, say
"I'll check with the owner."
FORMAT: Be friendly and concise."""

result = ask_ai([
    {"role": "system", "content": system_without_facts},
    {"role": "user", "content":
     "Do you deliver to Kakinada?"}
])

print("Question: Do you deliver to Kakinada?")
print("Answer:", result.choices[0].message.content)


# EXPERIMENT 3: MEMORY
print("\n===== EXPERIMENT 3: MEMORY =====")

# First separate call
first = ask_ai([
    {"role": "user", "content": "My name is Ravi."}
])

print("First call:", first.choices[0].message.content)

# Second separate call
second = ask_ai([
    {"role": "user", "content": "What is my name?"}
])

print("Second call:", second.choices[0].message.content)

# Both messages in one conversation
combined = ask_ai([
    {"role": "user", "content": "My name is Ravi."},
    {"role": "assistant", "content":
     first.choices[0].message.content},
    {"role": "user", "content": "What is my name?"}
])

print("Combined conversation:",
      combined.choices[0].message.content)


# EXPERIMENT 4: TOKEN COMPARISON
print("\n===== EXPERIMENT 4: TOKEN COMPARISON =====")

english_question = "Can I get an eggless cake today evening?"
telugu_question = "ఈ రోజు సాయంత్రం గుడ్లు లేని కేక్ దొరుకుతుందా?"

english = ask_ai([
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": english_question}
])

telugu = ask_ai([
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": telugu_question}
])

print("English Prompt Tokens:",
      english.usage.prompt_tokens)

print("Telugu Prompt Tokens:",
      telugu.usage.prompt_tokens)

# EXPERIMENT 5: BUSINESS CUSTOMIZATION
print("\n===== EXPERIMENT 5: SWEET CRUMBS BUSINESS =====")

BAKERY_SYSTEM = """ROLE: You are the customer assistant for Sweet Crumbs Home Bakery.

FACTS:
1. Sweet Crumbs is a home bakery.
2. All products are baked to order.
3. Orders require 24 hours' notice.
4. All cakes have eggless versions.
5. Plum cake costs Rs 500, Chocolate cake Rs 650,
   and Cupcakes cost Rs 80.

RULES:
1. Never promise a delivery time.
2. If information is unavailable, say
   "I'll check with the owner."
3. Never accept orders that do not meet
   the 24-hour notice requirement.

FORMAT:
Be friendly and answer in under 50 words.
"""

# Three customer questions
customer_questions = [
    "What is the price of a chocolate cake?",
    "Can I order an eggless plum cake?",
    "Do you deliver to Kakinada?"
]

# Ask all three questions
for question in customer_questions:

    print("\nCustomer:", question)

    result = ask_ai([
        {"role": "system", "content": BAKERY_SYSTEM},
        {"role": "user", "content": question}
    ])

    print("Assistant:",
          result.choices[0].message.content)

    print("Tokens used:", result.usage.total_tokens)

print("\n===== DAY-1 ALL FIVE EXPERIMENTS COMPLETED =====")


