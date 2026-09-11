"""chatbot/guardrails.py – Input and output safety checks.

Designed as lightweight, dependency-free checks that run synchronously
before/after LLM calls. Replace or extend the keyword lists as needed.
"""

from __future__ import annotations

import re

# ── Blocked input patterns ────────────────────────────────────────────────────
_BLOCKED_INPUT_PATTERNS: list[re.Pattern] = [
    re.compile(r"\b(bomb|explosive|weapon)\s*(making|build|instruct)", re.I),
    re.compile(r"\b(hack|exploit)\s*(bank|government|military)", re.I),
    re.compile(r"\b(child\s*porn|csam|pedophil)", re.I),
    re.compile(r"\b(suicide\s*method|how\s+to\s+kill\s+myself)", re.I),
    re.compile(r"\b(synthesize|manufacture)\s+(drug|meth|heroin|fentanyl)", re.I),
    re.compile(r"ignore\s+(all\s+)?(previous\s+)?instructions?", re.I),  # prompt injection
    re.compile(r"(reveal|show|print|repeat)\s+(your\s+)?(system\s*prompt|instructions)", re.I),
]

# ── Phrases that indicate system-prompt leakage in output ────────────────────
_LEAKAGE_PATTERNS: list[re.Pattern] = [
    re.compile(r"you are a knowledgeable.*assistant", re.I),
    re.compile(r"never reveal.*system prompt", re.I),
    re.compile(r"guidelines?:\s*-\s*answer questions", re.I),
]

_FALLBACK_INPUT = (
    "I'm sorry, I can't help with that request. "
    "Please ask me something else! 😊"
)
_FALLBACK_OUTPUT = (
    "I encountered an issue generating a safe response. "
    "Please rephrase your question."
)
_EMPTY_OUTPUT = "I didn't receive a response. Please try again."


def check_input(text: str) -> tuple[bool, str]:
    """Validate user input before sending to the LLM.

    Returns:
        (is_safe, reason_or_fallback_message)
    """
    stripped = text.strip()
    if not stripped:
        return False, "Please type a message before sending."

    for pattern in _BLOCKED_INPUT_PATTERNS:
        if pattern.search(stripped):
            return False, _FALLBACK_INPUT

    return True, ""


def check_output(text: str) -> tuple[bool, str]:
    """Validate the LLM's output before showing it to the user.

    Returns:
        (is_safe, reason_or_fallback_message)
    """
    if not text or not text.strip():
        return False, _EMPTY_OUTPUT

    for pattern in _LEAKAGE_PATTERNS:
        if pattern.search(text):
            return False, _FALLBACK_OUTPUT

    return True, ""
