"""
Social-Lens: A. Social Coach — Streamlit demo

Spec source: social-lens-demo-prompt.md (snapshot-first, privacy-first, stability-first)
- Stack: Streamlit + OpenCV (opencv-python-headless) + DeepFace + OpenAI GPT-4o
- TTS: Web Speech API (browser-side, instant playback)
- Data: in-memory only, explicit cleanup, no persistence
- Package manager: uv (dependencies locked in pyproject/uv.lock)

Env:
  OPENAI_API_KEY (optional — mock fallback when missing)
"""
from __future__ import annotations

from typing import Any
import os

import streamlit as st

from core.reasoning import (
    AdviceResponse,
    Settings,
    analyze_social_context,
    compute_mismatch_score,
    get_settings,
)
from core.vision import EmotionScore, VisionResult, analyze_face_emotion
from core.web_speech import generate_speech_button
from utils.memory import cleanup_frames, ensure_history, reset_session_state
from utils.validators import MAX_TEXT_LEN, contains_harmful_content, validate_user_text

# --------------------------- Constants & Config --------------------------- #
APP_TITLE = "🛡️ Social-Lens: A. Social Coach"
MAX_HISTORY = 5
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"

EMOTION_EMOJI = {
    "happy": "😊",
    "sad": "😢",
    "angry": "😠",
    "fear": "😨",
    "surprise": "😮",
    "neutral": "😐",
    "disgust": "🤮",
}

# --------------------------- UI Helpers --------------------------- #

def render_header():
    st.markdown(f"<h2 style='text-align:center'>{APP_TITLE}</h2>", unsafe_allow_html=True)
    if MOCK_MODE:
        st.warning("⚠️ MOCK MODE ACTIVATED: Fake data will be used for demo.")
    st.caption("프라이버시 보장: 얼굴 이미지는 저장되지 않고 메모리에서 바로 삭제됩니다.")


def render_debug_sidebar():
    settings = get_settings()
    debug_mode = st.sidebar.checkbox("디버그 모드", value=settings.debug)
    st.session_state.debug = debug_mode
    st.sidebar.markdown("- 카메라/이미지/LLM 오류를 여기서 확인하세요.")


def render_layout_css():
    st.markdown(
        """
        <style>
        .main { max-width: 500px; margin: auto; }
        button[kind="primary"], .stButton button { height: 48px; font-size: 16px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# --------------------------- Main App --------------------------- #

def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🛡️", layout="centered")
    render_layout_css()
    render_header()
    render_debug_sidebar()

    settings = get_settings()
    debug_mode: bool = bool(getattr(st.session_state, "debug", settings.debug))
    history = ensure_history()

    with st.form("capture_form"):
        st.subheader("1) 카메라 스냅샷")
        st.caption("얼굴을 카메라 중앙에 맞춰주세요")
        camera_input = st.camera_input("카메라", label_visibility="collapsed")

        st.subheader("2) 대화 입력")
        user_text = st.text_area("상대방의 말을 입력해주세요...", max_chars=MAX_TEXT_LEN, height=120)
        submitted = st.form_submit_button("📸 상황 분석하기", use_container_width=True)

    if submitted:
        valid, msg = validate_user_text(user_text)
        if not valid:
            st.warning(msg)
            return
        if contains_harmful_content(user_text):
            st.warning("부적절한 내용이 감지되었습니다. 다른 표현을 사용해주세요.")
            return
        if MOCK_MODE:
            # Mock Vision
            mock_top = [
                EmotionScore(label="happy", score=0.98),
                EmotionScore(label="neutral", score=0.01),
                EmotionScore(label="surprise", score=0.01),
            ]
            vision = VisionResult(
                emotion="happy",
                confidence=0.98,
                face_detected=True,
                error=None,
                top_emotions=mock_top,
                primary_emotion=mock_top[0],
                notes="MOCK_MODE: 샘플 감정입니다.",
            )
            fake_bytes = b"mock_data"
            frame_bytes = fake_bytes
        else:
            if not camera_input:
                st.warning("스냅샷이 필요합니다. '카메라' 섹션에서 사진을 찍어주세요.")
                return

            try:
                frame_bytes: Any = camera_input.getvalue()
            except Exception:
                st.error("카메라 데이터를 읽을 수 없습니다. 다시 시도해주세요.")
                return
            
            vision: VisionResult = analyze_face_emotion(frame_bytes, debug=debug_mode)

        if debug_mode and vision.error:
            st.sidebar.write(vision.error)
        if not vision.face_detected:
            st.warning(vision.error or "얼굴을 감지하지 못했어요. 다시 시도해주세요.")
            return
 
        advice: AdviceResponse = analyze_social_context(
            settings, vision.emotion, user_text, history, debug=debug_mode
        )
        mismatch_score = compute_mismatch_score(vision.emotion, user_text)

        history.append(
            {
                "emotion": vision.emotion,
                "user_text": user_text,
                "sarcasm_score": advice.sarcasm_score,
            }
        )
        st.session_state.history = history[-MAX_HISTORY:]
        st.session_state.last_advice = advice
        st.session_state.last_emotion = vision.emotion
        st.session_state.last_confidence = vision.confidence
        st.session_state.last_explain = vision.explain_dict()
        st.session_state.last_annotated = vision.annotated_image
        st.session_state.mismatch_score = mismatch_score

        cleanup_frames(frame_bytes)

    if st.session_state.get("last_advice"):
        advice: AdviceResponse = st.session_state.last_advice  # type: ignore
        emotion_label = st.session_state.get("last_emotion")
        confidence = st.session_state.get("last_confidence", 0.0)
        mismatch = st.session_state.get("mismatch_score", 0.0)

        col1, col2 = st.columns([1, 3])
        with col1:
            emoji = EMOTION_EMOJI.get(emotion_label or "neutral", "😐")
            st.markdown(f"### {emoji}")
            st.caption(f"신뢰도: {int(confidence * 100)}%")
        with col2:
            st.markdown(f"**표정**: {emotion_label or '알 수 없음'}")
            st.markdown(f"**조언**: {advice.coaching_advice}")
            st.markdown(f"**불일치**: {advice.emotion_mismatch}")
            st.progress(min(max(mismatch, 0.0), 1.0))
            st.caption("표정-말 불일치 추정 (0~1)")
            if advice.notes:
                st.caption(f"노트: {advice.notes}")
            if advice.ask_back:
                st.info(advice.ask_back)

        explain = st.session_state.get("last_explain", {})
        if explain:
            st.caption("설명(상위 감정)")
            st.json(explain)

        annotated = st.session_state.get("last_annotated")
        if annotated:
            st.image(annotated, caption="감정 추정 박스(메모리 내 처리)", use_column_width=True)

        st.markdown(generate_speech_button(advice.coaching_advice), unsafe_allow_html=True)

    st.divider()
    cols = st.columns(2)
    if cols[0].button("Reset", use_container_width=True):
        reset_session_state()
        st.experimental_rerun()
    if cols[1].button("히스토리 보기", use_container_width=True):
        st.json(st.session_state.get("history", []))

    st.caption("모든 데이터는 메모리에만 존재하며 세션 종료 시 삭제됩니다. (On-device Privacy)")


if __name__ == "__main__":
    main()
