from __future__ import annotations

import io
import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple, List

import numpy as np
import cv2
import onnxruntime as ort
from PIL import Image, ImageDraw

from utils.memory import cleanup_frames

# Paths to models
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACE_MODEL_PATH = os.path.join(BASE_DIR, "models", "haarcascade_frontalface_default.xml")
EMOTION_MODEL_PATH = os.path.join(BASE_DIR, "models", "emotion-ferplus-8.onnx")

# FER+ Emotion Mapping
EMOTION_TABLE = {
    0: "neutral",
    1: "happy",
    2: "surprise",
    3: "sad",
    4: "angry",
    5: "disgust",
    6: "fear",
    7: "contempt"
}

@dataclass
class EmotionScore:
    label: str
    score: float


@dataclass
class VisionResult:
    emotion: Optional[str]
    confidence: float
    face_detected: bool
    error: Optional[str] = None
    top_emotions: List[EmotionScore] = field(default_factory=list)
    primary_emotion: Optional[EmotionScore] = None
    annotated_image: Optional[Image.Image] = None
    notes: Optional[str] = None

    def explain_dict(self) -> Dict[str, Any]:
        return {
            "top_emotions": [
                {"label": item.label, "score": item.score} for item in self.top_emotions
            ],
            "primary_emotion": (
                {"label": self.primary_emotion.label, "score": self.primary_emotion.score}
                if self.primary_emotion
                else None
            ),
            "face_detected": self.face_detected,
            "notes": self.notes,
        }


class VisionSystem:
    _instance = None
    _face_cascade = None
    _ort_session = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VisionSystem, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        # Load Face Detection Model
        if os.path.exists(FACE_MODEL_PATH):
            self._face_cascade = cv2.CascadeClassifier(FACE_MODEL_PATH)
        
        # Load ONNX Emotion Model
        if os.path.exists(EMOTION_MODEL_PATH):
            try:
                env_providers = os.getenv("ONNX_PROVIDERS", "CPUExecutionProvider")
                providers = [p.strip() for p in env_providers.split(",") if p.strip()]
                self._ort_session = ort.InferenceSession(EMOTION_MODEL_PATH, providers=providers)
            except Exception as e:
                print(f"Failed to load ONNX model with providers {env_providers}: {e}")
                try:
                    self._ort_session = ort.InferenceSession(EMOTION_MODEL_PATH, providers=["CPUExecutionProvider"])
                except Exception as final_err:
                    print(f"Failed to load ONNX model with CPU fallback: {final_err}")

    @property
    def is_ready(self) -> bool:
        return self._face_cascade is not None and self._ort_session is not None and not self._face_cascade.empty()

    def detect_face(self, gray_frame: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        if not self.is_ready:
            return None
        
        faces = self._face_cascade.detectMultiScale(
            gray_frame,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        if len(faces) == 0:
            return None
        
        # Return the largest face
        return max(faces, key=lambda rect: rect[2] * rect[3])

    def predict_emotion(self, face_roi: np.ndarray) -> Tuple[Optional[str], float, List[EmotionScore]]:
        if not self.is_ready:
            return None, 0.0, []

        try:
            # Preprocess for FER+ (64x64, grayscale)
            roi_resized = cv2.resize(face_roi, (64, 64))
            
            # The model expects float32 input [1, 1, 64, 64]
            roi_float = roi_resized.astype(np.float32)
            roi_norm = roi_float / 255.0  # Normalize to 0-1 (check if specific mean/std is needed, usually 0-1 or -1 to 1)
            # FER+ usually expected 64x64 grayscale
            
            input_tensor = roi_norm.reshape(1, 1, 64, 64)
            
            input_name = self._ort_session.get_inputs()[0].name
            outputs = self._ort_session.run(None, {input_name: input_tensor})
            scores = outputs[0][0]  # Raw logits
            
            # Softmax
            exp_scores = np.exp(scores - np.max(scores))
            probs = exp_scores / exp_scores.sum()
            
            emotion_scores = [
                EmotionScore(label=EMOTION_TABLE.get(int(idx), str(idx)), score=float(prob))
                for idx, prob in enumerate(probs)
            ]
            emotion_scores.sort(key=lambda item: item.score, reverse=True)
            primary = emotion_scores[0] if emotion_scores else None
            confidence = primary.score if primary else 0.0
            emotion = primary.label if primary else None
            
            return emotion, confidence, emotion_scores[:3]
        except Exception as e:
            print(f"Emotion prediction error: {e}")
            return None, 0.0, []


def _load_image_to_array(image_file: Any) -> Optional[np.ndarray]:
    try:
        img = Image.open(image_file)
        img = img.convert("RGB")
        return np.array(img)
    except Exception:
        return None


def _annotate_frame(frame_array: np.ndarray, face_rect: Tuple[int, int, int, int], label: str) -> Image.Image:
    pil_img = Image.fromarray(frame_array.copy())
    draw = ImageDraw.Draw(pil_img)
    x, y, w, h = face_rect
    draw.rectangle([(x, y), (x + w, y + h)], outline="green", width=3)
    text_y = y - 12 if y - 12 > 0 else y + 2
    draw.text((x, text_y), label, fill="green")
    return pil_img


def analyze_face_emotion(frame_bytes: bytes, debug: bool = False) -> VisionResult:
    vision = VisionSystem()
    
    if not vision.is_ready:
        return VisionResult(
            emotion=None,
            confidence=0.0,
            face_detected=False,
            error="Vision models unavailable (check models/ directory)",
            notes="모델을 불러오지 못했습니다. models/ 경로를 확인하세요.",
        )

    frame_array = _load_image_to_array(io.BytesIO(frame_bytes))
    if frame_array is None or frame_array.size == 0:
        return VisionResult(
            emotion=None,
            confidence=0.0,
            face_detected=False,
            error="카메라 오류 발생. 다시 시도하세요.",
            notes="이미지 데이터를 읽지 못했습니다.",
        )

    try:
        # Convert to Grayscale for Haar Cascade
        gray_frame = cv2.cvtColor(frame_array, cv2.COLOR_RGB2GRAY)
        
        # Detect Face
        face_rect = vision.detect_face(gray_frame)
        if face_rect is None:
             return VisionResult(
                 emotion=None,
                 confidence=0.0,
                 face_detected=False,
                 error="얼굴을 카메라 중앙에 맞춰주세요",
                 notes="얼굴을 감지하지 못했습니다.",
             )
        
        x, y, w, h = face_rect
        
        # Extract ROI (Region of Interest)
        face_roi = gray_frame[y:y+h, x:x+w]
        
        # Predict Emotion
        emotion, confidence, top_emotions = vision.predict_emotion(face_roi)
        primary = top_emotions[0] if top_emotions else None
        annotated_image = None
        if primary:
            label = f"{primary.label} ({int(primary.score * 100)}%)"
            annotated_image = _annotate_frame(frame_array, face_rect, label)
        
        if emotion:
             return VisionResult(
                 emotion=emotion,
                 confidence=confidence,
                 face_detected=True,
                 error=None,
                 top_emotions=top_emotions,
                 primary_emotion=primary,
                 annotated_image=annotated_image,
                 notes="가장 큰 얼굴 1개를 기준으로 감정을 추정했습니다.",
             )
        else:
             return VisionResult(
                 emotion=None,
                 confidence=0.0,
                 face_detected=True,
                 error="감정 분석 실패",
                 top_emotions=top_emotions,
                 primary_emotion=primary,
                 annotated_image=annotated_image,
                 notes="감정을 추정하지 못했습니다.",
             )

    except Exception as e:
        if debug:
            print(f"Analysis error: {e}")
        return VisionResult(
            emotion=None,
            confidence=0.0,
            face_detected=False,
            error="이미지 처리 오류. 다시 시도하세요.",
            notes="처리 중 오류가 발생했습니다.",
        )
    finally:
        cleanup_frames(frame_array)
