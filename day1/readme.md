# Day 1 – Sweet Crumbs Home Bakery AI Assistant

## 1. Project Overview

This task demonstrates how to build an AI-powered customer assistant for Sweet Crumbs Home Bakery using Python, Groq API, and the OpenAI Python SDK.

The assistant answers customer questions using predefined bakery information and follows specific business rules.

## 2. Objective

- Understand system prompts and user messages.
- Learn how temperature affects AI responses.
- Understand AI hallucinations.
- Explore conversation memory.
- Compare token usage in English and Telugu.
- Customize an AI assistant for a business.

## 3. Technologies Used

- Python 3
- Groq API
- OpenAI Python SDK
- python-dotenv
- GPT-OSS-20B model

## 4. Business Information

**Business Name:** Sweet Crumbs Home Bakery

### Five Business Facts

1. The bakery prepares products based on customer orders.
2. Orders require 24 hours' advance notice.
3. All cakes have eggless versions.
4. Plum cake costs Rs 500 and chocolate cake costs Rs 650.
5. Cupcakes cost Rs 80.

### Three Business Rules

1. Never promise a delivery time.
2. If information is unavailable, respond with "I'll check with the owner."
3. Never accept orders that do not meet the 24-hour notice requirement.

## 5. Experiments Performed

### Experiment 1 – Temperature

Asked the AI to generate three taglines at temperature 0.2 and three at temperature 1.2.

**Observation:**
- At 0.2, the responses were consistent and similar.
- At 1.2, the responses were more varied and creative.

**Conclusion:** Lower temperature produces more predictable responses, while higher temperature allows greater variation.

### Experiment 2 – Hallucination

Removed the bakery facts from the system prompt and asked:

"Do you deliver to Kakinada?"

**Observation:** The assistant replied that it would check with the owner instead of inventing delivery information.

**Conclusion:** System instructions help prevent unsupported answers.

### Experiment 3 – Conversation Memory

Performed three tests:

1. Asked "My name is Ravi" in one API call.
2. Asked "What is my name?" in a separate API call.
3. Sent both messages in one conversation.

**Observation:**
- The separate second call did not remember Ravi.
- The combined conversation correctly identified Ravi.

**Conclusion:** Conversation history must be passed in the messages list for the AI to use previous information.

### Experiment 4 – Token Comparison

Asked the same question in English and Telugu.

| Language | Prompt Tokens |
|---|---:|
| English | 180 |
| Telugu | 192 |

**Observation:** Telugu used 12 more prompt tokens in this experiment.

**Conclusion:** Token usage can vary depending on the language and text encoding.

### Experiment 5 – Business Customization

Customized the system prompt for Sweet Crumbs Home Bakery using five business facts and three rules.

Asked three customer questions:

1. What is the price of a chocolate cake?
2. Can I order an eggless plum cake?
3. Do you deliver to Kakinada?

**Expected Behaviour:**
- The assistant provides the chocolate cake price as Rs 650.
- The assistant confirms that eggless cakes are available.
- The assistant says it will check with the owner about delivery to Kakinada.

**Conclusion:** A customized system prompt helps an AI assistant answer business-related customer questions according to predefined information and rules.

## 6. Sample Output

Customer: Can I get an eggless cake today evening?

Assistant: Eggless cakes are available, but orders require 24 hours' notice, so today evening is not possible.

## 7. How to Run the Program

### Step 1: Install required packages

```bash
pip install openai python-dotenv
```

### Step 2: Configure API key

Create a `.env` file and add:

```env
GROQ_API_KEY=your_groq_api_key
```

### Step 3: Run the program

```bash
python task.py
```

## 8. Learning Outcomes

- Learned to connect Python applications with an AI API.
- Understood system prompts and temperature settings.
- Explored hallucination and conversation memory.
- Learned how to measure prompt and completion tokens.
- Built a basic AI customer assistant for a small business.

## 9. Conclusion

Successfully implemented a bakery customer assistant using Python and Groq API. Completed five experiments to understand AI responses, temperature, hallucination, memory, token usage, and business customization.