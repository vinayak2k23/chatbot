"""chatbot/llm.py – ChatGroq factory."""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Models confirmed available for this API key
AVAILABLE_MODELS = [
    "groq/compound",
    "groq/compound-mini",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "qwen/qwen3.6-27b",
]

DEFAULT_MODEL = "groq/compound"


def get_llm(temperature: float = 0.7, model: str = DEFAULT_MODEL) -> ChatGroq:
    """Return a ChatGroq instance.

    Args:
        temperature: Controls response creativity (0 = deterministic, 1 = creative).
        model: Groq model ID to use (defaults to groq/compound).
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. Add it to your .env file."
        )

    return ChatGroq(
        model=model,
        temperature=temperature,
        groq_api_key=api_key,
    )
