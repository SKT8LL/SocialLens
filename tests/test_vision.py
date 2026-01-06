import pytest

pytest.importorskip("cv2")

from core.vision import analyze_face_emotion


def test_analyze_face_emotion_handles_invalid_bytes():
    result = analyze_face_emotion(b"not_an_image", debug=True)
    assert result.face_detected is False
    assert result.top_emotions == []
    assert result.notes is not None
