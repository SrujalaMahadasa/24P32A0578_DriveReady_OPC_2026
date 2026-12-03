# Day-3: Sweet Crumbs AI Assistant using LangChain

## 1. Project Overview

Sweet Crumbs AI Assistant is a chatbot developed using LangChain and Groq. It helps customers get information about bakery products, prices, eggless options and ordering requirements.

The assistant follows predefined business rules and maintains conversation history to provide relevant responses.

## 2. Technologies Used

- Python
- LangChain
- LangChain-Groq
- Groq LLM API
- Python-dotenv
- CSV

## 3. Business Information

**Business:** Sweet Crumbs Home Bakery

| Product | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

Additional rules:
- All cakes have eggless versions.
- Orders require at least 24 hours' notice.
- Delivery time and location are not guaranteed.
- Unknown information is referred to the owner.

## 4. Project Features

1. AI-powered customer chatbot.
2. System prompt with bakery-specific instructions.
3. Conversation memory using chat history.
4. LangChain prompt templates.
5. Automated testing using CSV test cases.
6. Temperature experimentation.
7. LangChain agent creation using `create_agent()`.

## 5. Project Structure

```text
day3/
│
├── task.py
├── tests.csv
└── README.md
```

## 6. Installation and Setup

Install the required packages:

```bash
pip install langchain langchain-groq python-dotenv
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_actual_api_key
```

Run the application:

```bash
python task.py
```

## 7. Automated Testing

Created 10 customer questions in `tests.csv`.

The tests check:
- Product prices.
- Eggless availability.
- Multiple-item calculations.
- Same-day order requirements.
- Delivery-related questions.
- Menu information.

**Initial result:** 9/10 tests passed (90%).

**After prompt improvement:** 10/10 tests passed (100%).

## 8. Experiment 1: Prompt Improvement

Improved the system prompt by adding clearer instructions for:
- Exact product prices.
- Correct total calculations.
- Same-day order requirements.
- Order confirmation rules.

**Observation:** The improved prompt helped the assistant pass all 10 test cases.

## 9. Experiment 2: Temperature Comparison

Tested the assistant using two temperature settings.

| Temperature | Run 1 | Run 2 |
|---|---:|---:|
| 0.3 | 100% | — |
| 1.0 | 100% | 100% |

**Observation:** Both settings achieved a 100% test pass rate in the recorded runs. Higher temperature can produce more varied responses.

## 10. LangChain Agent

Used LangChain's `create_agent()` to create an AI agent.

The agent uses:
- Groq language model.
- System prompt.
- Agent invocation through `agent.invoke()`.

The current demonstration uses an empty tools list. Therefore, it demonstrates agent creation and response generation, not external tool execution.

## 11. Key Concepts Learned

- Large Language Models (LLMs).
- Prompt Engineering.
- System Prompts.
- Conversation Memory.
- LangChain Chains.
- Output Parsers.
- Automated Testing.
- Temperature.
- AI Agent Creation.

## 12. Conclusion

Successfully developed a bakery customer assistant using LangChain and Groq. Implemented conversation memory, automated testing, prompt improvement and temperature comparison. Also explored creating an AI agent using LangChain's agent framework.
## 13. Business Job Classification

| Business Task | Category | Reason |
|---|---|---|
| Calculate the total price of bakery products | Plain Python Code | Uses simple mathematical operations. |
| Translate customer messages into another language | One LLM Call | Requires natural language understanding. |
| Receive an order, check availability, calculate the bill and update inventory | AI Agent | Requires multiple steps and interaction with tools. |

**Conclusion:** Simple calculations can be handled by normal Python code, language-related tasks can use an LLM, and complex multi-step tasks are suitable for AI agents.