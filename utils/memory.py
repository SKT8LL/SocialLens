import gc
import streamlit as st
from typing import Any, List, Dict

def cleanup_frames(*frames: Any) -> None:
    """Explicitly delete frames and collect garbage for privacy/memory"""
    for frame in frames:
        try:
            del frame
        except Exception:
            pass
    gc.collect()

def reset_session_state() -> None:
    """Reset session history and last results"""
    keys_to_del = [
        "history",
        "last_advice",
        "last_emotion",
        "last_confidence",
        "mismatch_score",
        "last_explain",
        "last_annotated",
    ]
    for key in keys_to_del:
        if key in st.session_state:
            del st.session_state[key]
    st.session_state.history = []

def ensure_history() -> List[Dict[str, Any]]:
    """Initialize history if not exists"""
    if "history" not in st.session_state:
        st.session_state.history = []
    return st.session_state.history  # type: ignore
