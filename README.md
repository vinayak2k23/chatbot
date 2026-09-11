# Vinayak AI – LangChain + Groq Chatbot

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ardnhdzesc9gd7tjycxbfp.streamlit.app/)

🚀 **Live Demo:** https://ardnhdzesc9gd7tjycxbfp.streamlit.app/

A conversational AI chatbot built with **LangChain**, **Groq API**, and **Streamlit**.

## Features

- 🤖 **LLM Chat** – Powered by Groq (`groq/compound` and other models)
- 🧠 **Conversation Memory** – Per-session in-memory history
- 📄 **RAG** – Upload PDF/TXT → auto-indexed via HuggingFace + FAISS
- 🔒 **Guardrails** – Input/output safety checks + prompt-injection protection
- 🔗 **Middleware Pipeline** – Composable pre/post hooks with logging
- 🎨 **Premium Dark UI** – Glassmorphism Streamlit interface

## Project Structure

```
chatbox/
├── app.py                  # Streamlit UI – run this
├── chatbot/
│   ├── llm.py              # ChatGroq factory
│   ├── memory.py           # Session chat history
│   ├── prompt.py           # ChatPromptTemplate
│   ├── rag.py              # Document loading, splitting, FAISS retrieval
│   ├── guardrails.py       # Input/output safety checks
│   └── middleware.py       # Composable pre/post hook pipeline
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/vinayak2k23/chatbot.git
cd chatbot
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get your free Groq API key at: https://console.groq.com

### 5. Run the app
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## Available Models

| Model | Description |
|-------|-------------|
| `groq/compound` | Groq flagship model (default) |
| `groq/compound-mini` | Faster/lighter model |
| `openai/gpt-oss-120b` | 120B parameter model |
| `openai/gpt-oss-20b` | Efficient 20B model |
| `qwen/qwen3.8-27b` | Qwen 27B model |

## Usage

- **Chat** – Type any question in the input box
- **RAG** – Upload a PDF or TXT file in the sidebar; the bot will answer based on its contents
- **Model** – Switch between available Groq models from the sidebar
- **Session** – Reset or start a new conversation session anytime
