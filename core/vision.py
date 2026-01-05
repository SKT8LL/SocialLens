from __future__ import annotations

import io
import os
from dataclasses import dataclass
from typing import Any, Optional, Tuple, List

import numpy as np
import cv2
import onnxruntime as ort
from PIL import Image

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
class VisionResult:
    emotion: Optional[str]
    confidence: float
    face_detected: bool
    error: Optional[str] = None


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
                self._ort_session = ort.InferenceSession(EMOTION_MODEL_PATH)
            except Exception as e:
                print(f"Failed to load ONNX model: {e}")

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

    def predict_emotion(self, face_roi: np.ndarray) -> Tuple[Optional[str], float]:
        if not self.is_ready:
            return None, 0.0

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
            
            pred_idx = np.argmax(probs)
            confidence = float(probs[pred_idx])
            emotion = EMOTION_TABLE.get(pred_idx, "neutral")
            
            return emotion, confidence
        except Exception as e:
            print(f"Emotion prediction error: {e}")
            return None, 0.0


def _load_image_to_array(image_file: Any) -> Optional[np.ndarray]:
    try:
        img = Image.open(image_file)
        img = img.convert("RGB")
        return np.array(img)
    except Exception:
        return None


def analyze_face_emotion(frame_bytes: bytes, debug: bool = False) -> VisionResult:
    vision = VisionSystem()
    
    if not vision.is_ready:
        return VisionResult(None, 0.0, False, "Vision models unavailable (check models/ directory)")

    frame_array = _load_image_to_array(io.BytesIO(frame_bytes))
    if frame_array is None or frame_array.size == 0:
        return VisionResult(None, 0.0, False, "카메라 오류 발생. 다시 시도하세요.")

    try:
        # Convert to Grayscale for Haar Cascade
        gray_frame = cv2.cvtColor(frame_array, cv2.COLOR_RGB2GRAY)
        
        # Detect Face
        face_rect = vision.detect_face(gray_frame)
        if face_rect is None:
             return VisionResult(None, 0.0, False, "얼굴을 카메라 중앙에 맞춰주세요")
        
        x, y, w, h = face_rect
        
        # Extract ROI (Region of Interest)
        face_roi = gray_frame[y:y+h, x:x+w]
        
        # Predict Emotion
        emotion, confidence = vision.predict_emotion(face_roi)
        
        if emotion:
             return VisionResult(emotion, confidence, True, None)
        else:
             return VisionResult(None, 0.0, True, "감정 분석 실패")

    except Exception as e:
        if debug:
            print(f"Analysis error: {e}")
        return VisionResult(None, 0.0, False, "이미지 처리 오류. 다시 시도하세요.")
    finally:
        cleanup_frames(frame_array)
