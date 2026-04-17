"""
utils/session.py
Initialises per-user session state and provides rate-limit helpers.
"""

import time
import streamlit as st

# ── Constants ─────────────────────────────────────────────────────────────────
RATE_LIMIT_CALLS   = 10          # max API calls per window
RATE_LIMIT_WINDOW  = 60          # seconds
MAX_INPUT_CHARS    = 500         # hard cap on input length


def init_session():
    """Boot up all session-state keys on first load."""
    defaults = {
        "call_timestamps": [],   # list of epoch floats for rate-limit tracking
        "cache": {},             # {hash: triples}
        "history": [],           # list of previously extracted triple sets
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


# ── Rate limiting ─────────────────────────────────────────────────────────────

def _prune_old_calls():
    """Remove timestamps older than the rate-limit window."""
    now = time.time()
    st.session_state.call_timestamps = [
        t for t in st.session_state.call_timestamps
        if now - t < RATE_LIMIT_WINDOW
    ]


def check_rate_limit() -> tuple[bool, int]:
    """
    Returns (allowed: bool, seconds_until_reset: int).
    Call BEFORE making an API request.
    """
    _prune_old_calls()
    remaining_calls = RATE_LIMIT_CALLS - len(st.session_state.call_timestamps)
    if remaining_calls <= 0:
        oldest = min(st.session_state.call_timestamps)
        wait   = int(RATE_LIMIT_WINDOW - (time.time() - oldest)) + 1
        return False, wait
    return True, 0


def record_call():
    """Record one API call in the session timestamp log."""
    st.session_state.call_timestamps.append(time.time())


def calls_remaining() -> int:
    """How many API calls the user has left in the current window."""
    _prune_old_calls()
    return max(0, RATE_LIMIT_CALLS - len(st.session_state.call_timestamps))
