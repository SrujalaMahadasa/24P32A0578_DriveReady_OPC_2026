# Day-2: Sweet Crumbs AI Chatbot with Memory

## 1. Objective

The objective of this task is to build an AI-powered chatbot for Sweet Crumbs Home Bakery that can remember customer conversations, calculate prices, handle customer queries and manage conversation history.

It also demonstrates prompt engineering, few-shot learning, JSON output, memory management and business customization.

## 2. Technologies Used

- Python
- Groq API
- OpenAI Python SDK
- JSON
- Python Decorators
- python-dotenv
- VS Code

## 3. Main Chatbot Features

- **Menu Dictionary:** Stores bakery items and their prices.
- **System Prompt:** Defines the chatbot's role, facts and rules.
- **Price Calculator:** Calculates the total price of bakery items.
- **Decorator:** Logs function calls and their results.
- **Conversation Memory:** Maintains customer conversation history.
- **History Trimming:** Keeps recent conversation messages to control context size.
- **Error Handling:** Handles API rate limits, connection errors and unexpected errors.

## 4. Experiments

### Experiment 1: Prompt Parts

Tested the chatbot with and without business rules.

**Observation:** Business rules help the chatbot give more appropriate responses and avoid making unsupported delivery promises.

### Experiment 2: Few-Shot Classification

Created a bakery message classifier using three examples.

Tested it with five new customer messages.

Categories used:
- PRICE
- ORDER
- MENU
- OTHER

**Observation:** Providing examples helps the AI understand how to classify customer messages.

### Experiment 3: JSON Output

Asked the chatbot to return customer order details in JSON format.

The output contains:
- Customer name
- Item
- Quantity
- Date
- Eggless preference

Used `json.loads()` inside a try/except block to convert the AI response into a Python dictionary.

**Observation:** JSON makes order information structured and easier for Python to process.

### Experiment 4: Memory Trimming

Set `MAX_TURNS = 2` and tested the chatbot with multiple messages.

**Observation:** Only recent conversation messages are retained. Older information, such as the customer's name, may be forgotten after it is removed from the conversation history.

### Experiment 5: Customize for Your Own Business

Customized the chatbot for a local flour mill business.

The catalogue includes:
- Wheat – ₹40 per kg (sample price)
- Ragi – ₹50 per kg (sample price)
- Jowar – ₹45 per kg (sample price)

Created a price calculation function with a docstring and a logging decorator.

Tested the assistant with three customer questions.

**Observation:** The same AI chatbot concept can be customized for different businesses by changing the catalogue, function and system prompt.

*Note: The grain prices are sample values and should be replaced with actual business prices.*

## 5. Project Files

```text
Day-2/
│
├── task.py
├── experiments.py
└── README.md
```

## 6. How to Run

1. Install the required packages:

```bash
pip install openai python-dotenv
```

2. Configure your Groq API key in the `.env` file:

```text
GROQ_API_KEY=your_api_key
```

3. Run the main chatbot:

```bash
python Day-2/task.py
```

4. Run all five experiments:

```bash
python Day-2/experiments.py
```

## 7. Learning Outcomes

- Learned how to build a chatbot using an AI API.
- Understood the importance of system prompts and business rules.
- Practiced few-shot classification.
- Learned how to generate and parse JSON responses.
- Understood conversation memory and history trimming.
- Learned Python decorators and error handling.
- Customized an AI assistant for a real-world business.

## 8. Conclusion

Successfully developed a Sweet Crumbs Home Bakery chatbot with conversation memory and price calculation. Completed five experiments to understand prompt engineering, few-shot learning, JSON output, memory trimming and business customization.

The task demonstrates how AI assistants can support everyday business operations.