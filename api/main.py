from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from core.reasoning import AdviceResponse, Settings, analyze_social_context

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


class AnalyzeResponse(BaseModel):
    coaching_advice: str
    sarcasm_score: float
    emotion_mismatch: str


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    history_dicts: List[Dict[str, Any]] = [item.model_dump() for item in req.history]
    try:
        advice: AdviceResponse = analyze_social_context(
            settings=settings,
            emotion=req.emotion,
            user_text=req.user_text,
            history=history_dicts,
            debug=False,
        )
        return AnalyzeResponse(
            coaching_advice=advice.coaching_advice,
            sarcasm_score=advice.sarcasm_score,
            emotion_mismatch=advice.emotion_mismatch,
        )
    except Exception as exc:  # pragma: no cover - runtime safety
        raise HTTPException(status_code=500, detail=str(exc))
