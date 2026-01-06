from core.reasoning import AdviceResponse, Settings, analyze_social_context


def test_reasoning_mock_fallback_contains_notes():
    advice: AdviceResponse = analyze_social_context(
        settings=Settings(), emotion="happy", user_text="기분이 별로야", history=[], debug=False
    )
    assert advice.coaching_advice
    assert advice.emotion_mismatch in {"일치", "약간 불일치", "심각한 불일치"}
    assert advice.notes is not None
