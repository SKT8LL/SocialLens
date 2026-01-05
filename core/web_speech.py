def generate_speech_button(text: str, button_id: str = "speech-btn") -> str:
    escaped = text.replace("'", "&#39;").replace("\"", "&quot;")
    return f"""
    <button id='{button_id}' style='width:100%;height:48px;font-size:16px;background:#004aad;color:#fff;border:none;border-radius:8px;cursor:pointer;'>🎵 에이닷 말 듣기</button>
    <script>
    const btn = document.getElementById('{button_id}');
    if (btn) {{
      btn.onclick = () => {{
        const utterance = new SpeechSynthesisUtterance('{escaped}');
        utterance.lang = 'ko-KR';
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(utterance);
      }};
    }}
    </script>
    """
