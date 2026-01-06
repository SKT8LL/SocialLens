from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from core.reasoning import AdviceResponse, Settings, analyze_social_context
from utils.validators import contains_harmful_content, validate_user_text
from utils.pii import redact_history, redact_pii

app = FastAPI(title="Social-Lens API", version="0.1.0")
settings = Settings()


class HistoryItem(BaseModel):
    emotion: Optional[str]
    user_text: str
    sarcasm_score: Optional[float] = None


class AnalyzeRequest(BaseModel):
    emotion: Optional[str]
    user_text: str
    history: List[HistoryItem] = []


class EmotionScoreModel(BaseModel):
    label: Optional[str]
    score: float


class ExplainPayload(BaseModel):
    top_emotions: List[EmotionScoreModel] = []
    primary_emotion: Optional[EmotionScoreModel] = None
    face_detected: bool = False
    notes: Optional[str] = None


class AnalyzeResponse(BaseModel):
    coaching_advice: str
    sarcasm_score: float
    emotion_mismatch: str
    explain: ExplainPayload
    ask_back: Optional[str] = None


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    valid, msg = validate_user_text(req.user_text)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)
    if contains_harmful_content(req.user_text):
        raise HTTPException(status_code=400, detail="부적절한 내용이 감지되었습니다.")

    history_dicts: List[Dict[str, Any]] = [item.model_dump() for item in req.history][-5:]
    redacted_text = redact_pii(req.user_text)
    redacted_history = redact_history(history_dicts)
    try:
        advice: AdviceResponse = analyze_social_context(
            settings=settings,
            emotion=req.emotion,
            user_text=redacted_text,
            history=redacted_history,
            debug=False,
        )
        explain = ExplainPayload(
            top_emotions=[EmotionScoreModel(label=req.emotion, score=1.0)] if req.emotion else [],
            primary_emotion=EmotionScoreModel(label=req.emotion, score=1.0) if req.emotion else None,
            face_detected=bool(req.emotion),
            notes="입력된 emotion 기반으로 기본 설명을 제공합니다." if req.emotion else "emotion 값이 없어 설명을 단순화했습니다.",
        )
        return AnalyzeResponse(
            coaching_advice=advice.coaching_advice,
            sarcasm_score=advice.sarcasm_score,
            emotion_mismatch=advice.emotion_mismatch,
            explain=explain,
            ask_back=advice.ask_back,
        )
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - runtime safety
        raise HTTPException(status_code=500, detail=str(exc))
