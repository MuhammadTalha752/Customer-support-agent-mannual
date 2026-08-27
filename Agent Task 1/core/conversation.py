"""
Manages per-session chat history so the agent remembers earlier turns
within the same conversation (e.g. user gives a complaint number in one
message, asks about its status in the next, without repeating themselves).

Storage is a simple in-memory dict for now, keyed by session_id.
Swap _sessions for a database table later if you need history to survive
a server restart or work across multiple server instances.
"""

_sessions: dict[str, list[dict]] = {}

MAX_HISTORY_MESSAGES = 20  # keep recent context only, avoid unbounded growth


def get_history(session_id: str) -> list[dict]:
    """Returns the message history for a session (empty list if new)."""
    return _sessions.get(session_id, [])


def add_message(session_id: str, role: str, content: str):
    """Appends a message to a session's history, trimming if too long."""
    if session_id not in _sessions:
        _sessions[session_id] = []

    _sessions[session_id].append({"role": role, "content": content})

    # keep only the most recent messages to bound memory/token usage
    if len(_sessions[session_id]) > MAX_HISTORY_MESSAGES:
        _sessions[session_id] = _sessions[session_id][-MAX_HISTORY_MESSAGES:]


def clear_session(session_id: str):
    """Wipes a session's history, e.g. when the user starts a new chat."""
    _sessions.pop(session_id, None)