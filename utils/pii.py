import re
from typing import Any, Dict, List, Optional

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"\b\d{2,3}-?\d{3,4}-?\d{4}\b")
RRN_PATTERN = re.compile(r"\b\d{6}-?\d{7}\b")


def redact_pii(text: Optional[str]) -> str:
    if not text:
        return ""
    redacted = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)
    redacted = PHONE_PATTERN.sub("[REDACTED_PHONE]", redacted)
    redacted = RRN_PATTERN.sub("[REDACTED_ID]", redacted)
    return redacted


def redact_history(history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    sanitized: List[Dict[str, Any]] = []
    for item in history:
        cleaned = dict(item)
        if "user_text" in cleaned:
            cleaned["user_text"] = redact_pii(str(cleaned.get("user_text")))
        sanitized.append(cleaned)
    return sanitized
