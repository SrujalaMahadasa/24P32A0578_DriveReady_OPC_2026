# Day 5 – Complete Sweet Crumbs AI Agent

## Project Overview

Sweet Crumbs is an AI-powered bakery assistant built using Python, LangChain, Groq and ChromaDB.

It helps customers check bakery prices, opening hours, policies and place orders. It also remembers individual customer conversations.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- ChromaDB
- Pydantic
- CSV file handling

## Features Implemented

### 1. Bakery Knowledge Base

Stored 12 bakery facts in ChromaDB, covering:

- Delivery
- Payment
- Cancellation
- Photo cakes
- Advance notice
- Eggless options
- Allergens
- Storage
- Cake messages
- Candles
- Discounts
- Pickup timings

### 2. FAQ Search Tool

Created `search_faq()` to retrieve relevant bakery policies using semantic search.

### 3. AI Agent with Memory

Used LangChain `create_agent()` with LangGraph `InMemorySaver`.

The agent remembers previous messages within the same customer thread.

### 4. Customer-Specific Conversations

Used different thread IDs for different customers.

This keeps Ravi's and Sravani's conversation histories separate.

### 5. Existing Bakery Tools

- `get_price()` – Calculates item prices.
- `is_open()` – Checks bakery timings.
- `log_order()` – Validates and saves customer orders.
- `search_faq()` – Retrieves bakery policies.

### 6. Automated Testing

Created `tests.csv` and implemented automated testing.

The program reads test questions, checks expected keywords and displays PASS or FAIL.

## Testing Results

| Test | Result |
|---|---|
| Delivery policy | Passed |
| Allergen information | Passed |
| Photo cake notice | Passed |
| UPI payment | Passed |
| Unknown product question | Passed |
| Customer memory | Tested |
| Unknown policy question | Tested |
| Natural-language FAQ search | Tested |

**Automated test result: 5/5 passed (100%).**

## How to Run

Activate the virtual environment and navigate to the Day-5 folder.

Run:

```bash
python task.py
```

Select an option from the main menu.

## Project Files

- `task.py` – Complete AI agent implementation.
- `tests.csv` – Automated test cases.
- `README.md` – Project documentation.
- `orders.csv` – Generated customer order records, when orders are saved.

## Learning Outcomes

- Understood Retrieval-Augmented Generation (RAG).
- Learned how to store and retrieve knowledge using ChromaDB.
- Created a custom FAQ search tool.
- Implemented conversational memory using LangGraph.
- Learned how thread IDs separate customer conversations.
- Tested unknown questions and policy retrieval.
- Implemented automated CSV-based testing.

## Conclusion

The Sweet Crumbs AI Agent combines tool usage, knowledge retrieval and conversational memory to provide a more useful bakery assistant. It can answer customer questions using stored bakery policies, remember individual customers and perform order-related actions.
