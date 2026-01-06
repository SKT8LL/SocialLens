
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

pytest.importorskip("cv2")

from core.vision import VisionResult
from core.reasoning import analyze_social_context, Settings, AdviceResponse
from utils.memory import cleanup_frames, reset_session_state

# ----------------------------------------------------------------------------
# 1. Vision to Reasoning Flow Test
# ----------------------------------------------------------------------------
def test_vision_to_reasoning_flow():
    """
    Simulate a full flow: 
    Vision (Emotion=Happy) + User Text (Negative content) -> Reasoning (Mismatch)
    """
    # 1. Setup Mock Inputs
    mock_emotion = "happy"
    user_text = "난 지금 너무 화가 나고 짜증나."  # Contradictory text
    history = []
    
    # 2. Mock Settings to bypass OpenAI or use Mock Response
    settings = Settings(OPENAI_API_KEY="sk-fake", debug=True)
    
    # 3. Patch OpenAI to avoid real API calls
    with patch("core.reasoning.OpenAI") as MockOpenAI:
        # Mock the client instance and method chains
        mock_client = MockOpenAI.return_value
        mock_completion = mock_client.chat.completions.create.return_value
        
        # Define the expected JSON response from the LLM
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = '''
        {
            "coaching_advice": "웃고 계시지만 말씀에서 화가 느껴지네요. 잠시 심호흡을 해보세요.",
            "sarcasm_score": 0.8,
            "emotion_mismatch": "심각한 불일치"
        }
        '''
        
        # 4. Execute Logic
        advice = analyze_social_context(settings, mock_emotion, user_text, history, debug=True)
        
        # 5. Assertions
        assert advice.emotion_mismatch == "심각한 불일치"
        assert advice.sarcasm_score == 0.8
        assert "화가 느껴지네요" in advice.coaching_advice

# ----------------------------------------------------------------------------
# 2. Privacy Verification Test
# ----------------------------------------------------------------------------

def test_reset_session_state_clears_history(monkeypatch):
    """Reset should drop sensitive caches and keep history empty."""
    import streamlit as st

    class MockSessionState(dict):
        def __getattr__(self, key):
            return self[key]
        def __setattr__(self, key, value):
            self[key] = value

    dummy_state = MockSessionState({
        "history": [{"user_text": "테스트"}],
        "last_advice": "dummy",
        "last_emotion": "happy",
        "last_confidence": 0.9,
        "mismatch_score": 0.5,
        "last_explain": {"face_detected": True},
        "last_annotated": b"image",
    })
    monkeypatch.setattr(st, "session_state", dummy_state, raising=False)

    reset_session_state()

    assert st.session_state.history == []
    for key in [
        "last_advice",
        "last_emotion",
        "last_confidence",
        "mismatch_score",
        "last_explain",
        "last_annotated",
    ]:
        assert key not in st.session_state
