from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional

import streamlit as st
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError
from pydantic_settings import BaseSettings

from utils.pii import redact_history, redact_pii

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
    notes: Optional[str] = None
    ask_back: Optional[str] = None


def _mock_response(mismatch_label: str = "약간 불일치") -> AdviceResponse:
    return AdviceResponse(
        coaching_advice="상대방이 웃고 있는데 말 톤이 차가워 보여요. '혹시 뭔가 힘든 건 아니에요?'라고 물어보세요.",
        sarcasm_score=0.6,
        emotion_mismatch=mismatch_label,
        notes="표정-말이 살짝 엇갈려 보여요.",
        ask_back="지금 기분이 괜찮으세요?"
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


def interpret_mismatch_label(score: float) -> str:
    if score >= 0.7:
        return "심각한 불일치"
    if score >= 0.3:
        return "약간 불일치"
    return "일치"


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
    history = history[-5:]
    mismatch_score = compute_mismatch_score(emotion, user_text)
    if OpenAI is None or not settings.openai_api_key:
        label = interpret_mismatch_label(mismatch_score)
        return _mock_response(mismatch_label=label)

    system_prompt = (
        "당신은 SKT 에이닷(A.) '사회 상황 코치'입니다. "
        "표정(emotion)과 말(user_text), 최근 3턴 히스토리를 참고해 한국어로 2~4문장 따뜻하게 조언하세요. "
        "말투: 존대, 전문 용어 금지, 긍정적 리프레이밍, 의료·정신건강 진단 금지. 불확실하면 1문장으로 부드럽게 확인 질문을 추가하세요. "
        "출력 JSON keys: coaching_advice(<=150자), sarcasm_score(0~1), emotion_mismatch(일치/약간 불일치/심각한 불일치), notes(불일치 해석 1줄), ask_back(질문 1줄 또는 빈 문자열)."
    )

    redacted_text = redact_pii(user_text)
    redacted_hist = redact_history(history[-3:])

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": json.dumps(
                {
                    "emotion": emotion,
                    "user_text": redacted_text,
                    "history": redacted_hist,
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
                notes=str(parsed.get("notes", "")) or None,
                ask_back=(str(parsed.get("ask_back", "")) or None),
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
            return _mock_response(mismatch_label=interpret_mismatch_label(mismatch_score))

    if debug and last_error:
        try:
            st.sidebar.error(f"[Reasoning Error] fallback due to {last_error}")
        except Exception:
            pass
    return _mock_response(mismatch_label=interpret_mismatch_label(mismatch_score))
