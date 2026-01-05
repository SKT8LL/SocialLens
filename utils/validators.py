from typing import Tuple, Optional

MAX_TEXT_LEN = 500

def validate_user_text(text: str) -> Tuple[bool, Optional[str]]:
    if not text or not text.strip():
        return False, "텍스트를 입력해주세요."
    if len(text) > MAX_TEXT_LEN:
        return False, f"텍스트는 {MAX_TEXT_LEN}자 이하로 입력해주세요."
    return True, None

def contains_harmful_content(text: str) -> bool:
    harmful_keywords = ["욕", "비하", "혐오", "폭력", "자해", "자살"]
    lowered = text.lower()
    return any(keyword in lowered for keyword in harmful_keywords)
