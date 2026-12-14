# Day 8 – Sweet Crumbs Multi-Agent Team

## Project Overview
A multi-agent AI system for Sweet Crumbs Home Bakery. It uses specialized agents to handle customer orders, answer FAQs, create marketing content, and manage owner approvals.

## Technologies Used
- Python
- LangChain
- LangGraph
- Groq LLM
- ChromaDB
- Pydantic

## Project Structure
- `tools.py` – Bakery tools, menu, FAQ database, and order saving.
- `agents.py` – Sales, marketing, owner approval, and operations agents.
- `team.py` – Supervisor and multi-agent workflow.
- `app.py` – Terminal chatbot application.
- `requirements.txt` – Required Python packages.

## Features
1. Answers customer questions about bakery services.
2. Provides cake prices and availability information.
3. Collects customer order details.
4. Requests owner approval before confirming orders.
5. Generates invoices for approved orders.
6. Handles rejected orders without saving them.
7. Creates marketing posts for bakery products.
8. Stores frequently asked questions using ChromaDB.
9. Maintains application logs in `team.log`.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

## Testing
Tested workflows:
- Customer delivery enquiry.
- Order creation and owner approval.
- Order rejection.
- Invoice generation.
- Marketing content generation.

## Security
The `.env` file containing the Groq API key is excluded from GitHub.
Generated logs and database/order data are also excluded.