
import re
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.usefixtures("ensure_ui_alive")

def test_app_title(page: Page, base_url: str):
    page.goto(base_url)
    # Wait for the header to appear
    expect(page.get_by_text("Social-Lens: A. Social Coach")).to_be_visible()

def test_mock_mode_warning(page: Page, base_url: str):
    page.goto(base_url)
    # Check if mock mode warning is visible
    expect(page.get_by_text("MOCK MODE ACTIVATED")).to_be_visible()

def test_analyze_flow_mock(page: Page, base_url: str):
    page.goto(base_url)
    
    # 1. Input text
    text_area = page.get_by_label("상대방의 말을 입력해주세요...")
    text_area.fill("테스트 입력입니다. 기분이 어때 보이시나요?")
    
    # 2. Click Analyze Button
    analyze_button = page.get_by_role("button", name="📸 상황 분석하기")
    analyze_button.click()
    
    # 3. Check for results (Mock mode should return "happy" and coaching advice)
    # Streamlit might take a moment to re-render
    expect(page.get_by_text("조언:")).to_be_visible()
    expect(page.get_by_text("표정: happy")).to_be_visible()
