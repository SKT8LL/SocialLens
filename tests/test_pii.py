from utils.pii import redact_history, redact_pii


def test_redact_pii_patterns():
    text = "이메일 test@example.com 전화 010-1234-5678 주민 900101-1234567"
    redacted = redact_pii(text)
    assert "[REDACTED_EMAIL]" in redacted
    assert "[REDACTED_PHONE]" in redacted
    assert "[REDACTED_ID]" in redacted


def test_redact_history_user_text():
    history = [{"user_text": "test@example.com"}, {"user_text": "010-1111-2222"}]
    cleaned = redact_history(history)
    for item in cleaned:
        assert "[REDACTED" in item["user_text"]
