from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel

from core.reasoning import AdviceResponse, Settings, analyze_social_context
from core.vision import analyze_face_emotion, VisionResult
from utils.validators import contains_harmful_content, validate_user_text
from utils.pii import redact_history, redact_pii

app = FastAPI(title="Social-Lens API", version="0.1.0")
settings = Settings()
API_KEY = os.getenv("API_KEY")


def require_api_key(x_api_key: Optional[str] = Header(default=None), authorization: Optional[str] = Header(default=None)) -> bool:
    if not API_KEY:
        return True
    candidate = x_api_key
    if not candidate and authorization and authorization.lower().startswith("bearer "):
        candidate = authorization[7:]
    if candidate != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return True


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


@app.post("/v1/analyze-image", response_model=AnalyzeResponse, dependencies=[Depends(require_api_key)])
async def analyze_image(
    image: UploadFile = File(...),
    user_text: str = Form(...),
    history: Optional[str] = Form(default=None),
) -> AnalyzeResponse:
    valid, msg = validate_user_text(user_text)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)
    if contains_harmful_content(user_text):
        raise HTTPException(status_code=400, detail="부적절한 내용이 감지되었습니다.")

    raw_history: List[Dict[str, Any]] = []
    if history:
        try:
            parsed = json.loads(history)
            if isinstance(parsed, list):
                raw_history = [item for item in parsed if isinstance(item, dict)]
        except Exception:
            raise HTTPException(status_code=400, detail="history는 JSON 배열이어야 합니다.")

    try:
        image_bytes = await image.read()
    except Exception:
        raise HTTPException(status_code=400, detail="이미지 데이터를 읽을 수 없습니다.")

    vision: VisionResult = analyze_face_emotion(image_bytes, debug=False)
    if not vision.face_detected:
        raise HTTPException(status_code=400, detail=vision.error or "얼굴을 감지하지 못했습니다.")

    redacted_text = redact_pii(user_text)
    redacted_history = redact_history(raw_history)
    advice: AdviceResponse = analyze_social_context(
        settings=settings,
        emotion=vision.emotion,
        user_text=redacted_text,
        history=redacted_history,
        debug=False,
    )

    explain = ExplainPayload(
        top_emotions=[EmotionScoreModel(label=item.label, score=item.score) for item in (vision.top_emotions or [])],
        primary_emotion=EmotionScoreModel(label=vision.primary_emotion.label, score=vision.primary_emotion.score)
        if vision.primary_emotion
        else None,
        face_detected=vision.face_detected,
        notes=vision.notes,
    )

    return AnalyzeResponse(
        coaching_advice=advice.coaching_advice,
        sarcasm_score=advice.sarcasm_score,
        emotion_mismatch=advice.emotion_mismatch,
        explain=explain,
        ask_back=advice.ask_back,
    )


@app.post("/analyze", response_model=AnalyzeResponse, dependencies=[Depends(require_api_key)])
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
