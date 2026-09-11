"""chatbot/memory.py – Per-session in-memory conversation history.

Structured so the backing store can be swapped to SQLChatMessageHistory
or RedisChatMessageHistory by changing only `get_session_history` —
the chain logic in app.py stays identical.
"""

from langchain_core.chat_history import InMemoryChatMessageHistory as ChatMessageHistory

# Global registry: session_id → ChatMessageHistory
_store: dict[str, ChatMessageHistory] = {}


def get_session_history(session_id: str) -> ChatMessageHistory:
    """Return (or create) the message history for a given session."""
    if session_id not in _store:
        _store[session_id] = ChatMessageHistory()
    return _store[session_id]


def clear_session(session_id: str) -> None:
    """Wipe all messages for the given session."""
    if session_id in _store:
        _store[session_id].clear()


def list_sessions() -> list[str]:
    """Return all active session IDs."""
    return list(_store.keys())
