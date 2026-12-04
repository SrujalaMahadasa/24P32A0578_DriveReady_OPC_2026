# Day 6 – Sweet Crumbs Router using LangGraph

## Project Overview

Day 6 extends the Day 5 Sweet Crumbs Bakery AI Assistant by introducing a routing system using LangGraph.

The router identifies the customer's intention and directs the message to the appropriate agent.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic
- ChromaDB
- CSV

## Architecture

The system contains three routing branches:

1. **Order:** Handles cake booking requests through the Order Agent.
2. **FAQ:** Answers questions about prices, delivery, timings and bakery policies through the FAQ Agent.
3. **Other:** Handles greetings and unrelated messages.

## Workflow

Customer Message → Intent Classifier → Conditional Routing

- Order → Order Agent → END
- FAQ → FAQ Agent → END
- Other → Greeting Response → END

## Main Components

### 1. State Management
Uses `TypedDict` with three fields:
- message
- intent
- reply

### 2. Intent Classification
Uses Pydantic `BaseModel`, `Literal` and structured output to classify messages into:
- order
- faq
- other

### 3. Specialized Agents
- FAQ Agent: Uses `search_faq`, `get_price` and `is_open`.
- Order Agent: Uses `get_price` and `log_order`.

### 4. LangGraph
Uses `StateGraph`, `START`, `END`, nodes, edges and conditional edges to control the workflow.

### 5. Automated Testing
Uses `tests.csv` to test the classifier against different customer messages, including Telugu-English messages.

## Test Cases

The project includes 8 test cases covering:
- Greetings
- Bakery prices
- Delivery questions
- Allergen information
- Cake orders
- Telugu-English questions

## Execution

Run the program:

```bash
python router.py
```

Available options:
1. Run automated tests
2. Chat with router
3. Display graph workflow
4. Exit

## Project Files

- `