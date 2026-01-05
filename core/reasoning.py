from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional

import streamlit as st
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError
from pydantic_settings import BaseSettings

OPENAI_MODEL = "gpt-4o"
OPENAI_MAX_TOKENS = 200
OPENAI_TEMPERATURE = 0.7
OPENAI_TOP_P = 0.9
BACKOFF_BASE = 1.0
BACKOFF_MAX_RETRIES = 2
MAX_ADVICE_CHARS = 150


class Settings(BaseSettings):
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    debug: bool = False

    class Config:
        extra = "ignore"


def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError:
        return Settings()


class AdviceResponse(BaseModel):
    coaching_advice: str
    sarcasm_score: float
    emotion_mismatch: str


def _mock_response() -> AdviceResponse:
    return AdviceResponse(
        coaching_advice="상대방이 웃고 있는데 말 톤이 차가워 보여요. '혹시 뭔가 힘든 건 아니에요?'라고 물어보세요.",
        sarcasm_score=0.6,
        emotion_mismatch="약간 불일치",
    )


def compute_mismatch_score(emotion: Optional[str], user_text: str) -> float:
    if not emotion or not user_text:
        return 0.0
    text_lower = user_text.lower()
    score = 0.0
    negative_keywords = ["싫", "화", "짜증", "힘들", "슬프", "불안", "걱정", "불만"]
    positive_keywords = ["좋", "행복", "기쁘", "고마"]

    if emotion == "happy" and any(neg in text_lower for neg in negative_keywords):
        score += 0.5
    if emotion in {"sad", "angry", "fear", "disgust"} and any(pos in text_lower for pos in positive_keywords):
        score += 0.4
    if emotion == "neutral" and ("장난" in text_lower or "비꼬" in text_lower):
        score += 0.3
    return min(score, 1.0)


def _backoff_sleep(attempt: int) -> None:
    delay = min(BACKOFF_BASE * (2 ** attempt), 4.0)
    time.sleep(delay)


def analyze_social_context(
    settings: Settings,
    emotion: Optional[str],
    user_text: str,
    history: List[Dict[str, Any]],
    debug: bool = False,
) -> AdviceResponse:
    if OpenAI is None or not settings.openai_api_key:
        return _mock_response()

    mismatch_score = compute_mismatch_score(emotion, user_text)

    system_prompt = (
        "당신은 SKT 에이닷(A.) '사회 상황 코치'입니다. "
        "표정(emotion)과 말(user_text), 최근 3턴의 히스토리를 참고해 1문장만 따뜻하게 조언하세요. "
        "말투: 존대, 전문 용어 금지, 긍정적 리프레이밍, 감정 이모지 포함 (😊, 💭, 🎯 등). "
        "output JSON keys: coaching_advice (<=150 chars), sarcasm_score (0~1), emotion_mismatch (일치/약간 불일치/심각한 불일치)."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": json.dumps(
                {
                    "emotion": emotion,
                    "user_text": user_text,
                    "history": history[-3:],
                    "mismatch_score": mismatch_score,
                },
                ensure_ascii=False,
            ),
        },
    ]

    client = OpenAI(api_key=settings.openai_api_key)
    last_error = None
    for attempt in range(BACKOFF_MAX_RETRIES + 1):
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=messages,  # type: ignore[arg-type]
                max_tokens=OPENAI_MAX_TOKENS,
                temperature=OPENAI_TEMPERATURE,
                top_p=OPENAI_TOP_P,
                response_format={"type": "json_object"},
            )
            content = resp.choices[0].message.content if resp and resp.choices else None
            if not content:
                raise RuntimeError("Empty response from OpenAI")
            parsed = json.loads(content)
            return AdviceResponse(
                coaching_advice=str(parsed.get("coaching_advice", ""))[:MAX_ADVICE_CHARS],
                sarcasm_score=float(parsed.get("sarcasm_score", 0.0)),
                emotion_mismatch=str(parsed.get("emotion_mismatch", "일치")),
            )
        except Exception as exc:  # pragma: no cover - defensive for runtime
            last_error = exc
            if debug:
                try:
                    st.sidebar.error(f"[Reasoning Error] attempt={attempt} error={exc}")
                except Exception:
                    pass
            if attempt < BACKOFF_MAX_RETRIES:
                _backoff_sleep(attempt)
                continue
            return _mock_response()

    if debug and last_error:
        try:
            st.sidebar.error(f"[Reasoning Error] fallback due to {last_error}")
        except Exception:
            pass
    return _mock_response()
