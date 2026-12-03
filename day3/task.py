import os
import csv
import re
from pathlib import Path
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage


# ----------------------------------
# 1. Load API Key
# ----------------------------------

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")


# ----------------------------------
# 2. Connect to LLM
# ----------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.3
)


# ----------------------------------
# 3. System Prompt
# ----------------------------------

SYSTEM = """
ROLE: You are a friendly assistant for Sweet Crumbs Home Bakery.

FACTS:
- Plum cake costs Rs 500.
- Chocolate cake costs Rs 650.
- Cupcake costs Rs 80 each.
- Orders require at least 24 hours' notice.
- All cakes have eggless versions.

RULES:
- Never promise a delivery time or place.
- If information is unavailable, say:
  "I'll check with the owner."
- Calculate totals carefully.
- Keep answers under 50 words.
- Reply in English or Telugu, matching the customer.
- Always mention the exact price when asked about a product.
- For multiple items, calculate the total correctly.
- For same-day orders, clearly explain the 24-hour notice requirement.
- Never say an order is confirmed unless the owner confirms it.
"""


# ----------------------------------
# 4. Create Prompt and Chain
# ----------------------------------

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),
    ("human", "{question}")
])

chain = prompt | llm | StrOutputParser()


# ----------------------------------
# 5. Conversation Memory
# ----------------------------------

history = []


def ask(question: str) -> str:

    answer = chain.invoke({
        "history": history,
        "question": question
    })

    history.extend([
        HumanMessage(content=question),
        AIMessage(content=answer)
    ])

    return answer


# ----------------------------------
# 6. Chatbot Function
# ----------------------------------

def run_chatbot():

    print("\nWelcome to Sweet Crumbs Bakery!")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("You: ")

        if question.lower().strip() in ["exit", "eexit"]:
            print("Thank you for visiting Sweet Crumbs!")
            break

        try:
            answer = ask(question)
            print("Assistant:", answer, "\n")

        except Exception as e:
            print("Something went wrong:", e)


# ----------------------------------
# 7. Automated Testing
# ----------------------------------

def normalize(text):
    text = text.lower()
    text = text.replace("\u202f", " ")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    return text


def run_tests(path="tests.csv"):

    test_path = Path(__file__).with_name(path)

    with open(test_path, "r", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        print("No test cases found.")
        return

    passed = 0

    for row in rows:

        answer = chain.invoke({
            "history": [],
            "question": row["question"]
        })

        expected = normalize(row["must_include"])
        actual = normalize(answer)

        success = expected in actual

        if success:
            passed += 1

        print(
            "PASS" if success else "FAIL",
            "|",
            row["question"],
            "->",
            answer[:70]
        )

    total = len(rows)

    print(f"\n{passed}/{total} tests passed ({passed / total:.0%})")


# ----------------------------------
# 8. LangChain Agent
# ----------------------------------

def run_agent():

    from langchain.agents import create_agent

    agent = create_agent(
        model=llm,
        tools=[],
        system_prompt=SYSTEM
    )

    question = input("\nAsk the AI agent: ")

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    print("\nAgent:", result["messages"][-1].content)


# ----------------------------------
# 9. Main Menu
# ----------------------------------

if __name__ == "__main__":

    while True:

        print("\n===== SWEET CRUMBS AI ASSISTANT =====")
        print("1. Chat with Bakery Assistant")
        print("2. Run Automated Tests")
        print("3. Run LangChain Agent")
        print("4. Exit")

        choice = input("\nEnter your choice: ")

        try:

            if choice == "1":
                run_chatbot()

            elif choice == "2":
                run_tests()

            elif choice == "3":
                run_agent()

            elif choice == "4":
                print("Thank you!")
                break

            else:
                print("Invalid choice. Please try again.")

        except Exception as e:
            print("Error:", e)
