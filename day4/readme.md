# Day 4 – Sweet Crumbs AI Agent

## Project Overview

Sweet Crumbs AI is an AI-powered assistant for a home bakery. It helps customers check menu availability, calculate prices, check opening hours and place orders.

The project uses LangChain agents and custom Python tools to perform actual business actions.

## Technologies Used

- Python
- LangChain
- LangChain Groq
- Pydantic
- CSV file handling
- python-dotenv

## Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

## Features

### 1. AI Agent with Tools

Created an AI agent using LangChain's `create_agent()`.

The agent has five tools:

- `get_price()` – Calculates item prices.
- `is_open()` – Checks bakery opening hours.
- `log_order()` – Validates and saves orders.
- `check_menu()` – Checks item availability.
- `calculate_bulk_order()` – Calculates bulk order totals.

### 2. Pydantic Structured Output

Created an `Order` model using Pydantic.

It extracts:
- Customer name
- Item
- Quantity
- Pickup date
- Eggless preference

Used `with_structured_output()` to convert customer messages into structured order details.

### 3. Order Storage

Implemented local CSV storage using `orders.csv`.

Valid orders are saved with customer details. Invalid orders are rejected.

Local CSV storage is used instead of Google Sheets to avoid additional cloud authentication and billing setup.

### 4. Tool Description Experiment

Created an experimental tool named `tool1` with the description `does stuff`.

Tested whether the AI agent could select the tool despite its unclear description.

### 5. Agent Trace

Used `pretty_print()` to inspect the agent's execution trace.

Counted:
- Model calls
- Tool calls
- Tool results

### 6. Automated CSV Testing

Created `tests.csv` to store test inputs and expected keywords.

The Python program:
1. Reads test cases from the CSV file.
2. Sends each input to the AI agent.
3. Checks the actual response against expected keywords.
4. Displays PASS or FAIL.
5. Calculates the final test score.

## How to Run

Activate the existing virtual environment and navigate to the `day4` folder.

Run:

```bash
python task.py
```

Choose an option from the menu.

To run automated tests, select option 5.

## Project Files

- `task.py` – Main AI agent program and testing functions.
- `tests.csv` – Automated test cases.
- `README.md` – Project documentation.
- `orders.csv` – Generated file containing successfully saved orders.

## Learning Outcomes

- Learned to create AI agents using LangChain.
- Learned to define and use custom tools.
- Understood Pydantic structured output.
- Practiced order validation and CSV storage.
- Learned to inspect agent execution traces.
- Implemented automated testing using CSV files.

## Conclusion

The Sweet Crumbs AI Agent demonstrates how an AI assistant can perform useful bakery operations through custom tools. It can answer customer questions, calculate prices, validate orders and save valid orders. Automated testing helps verify the assistant's responses.
