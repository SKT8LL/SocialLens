# Implementation Plan: Mobile-first API & Provider-Ready Reasoning

## Objectives
- Expose a mobile-friendly API for image+text analysis with auth.
- Refactor reasoning to be provider-swappable (OpenAI now, SKT A.X later).
- Allow ONNX providers configuration (SAPEON-ready) with CPU fallback.
- Keep TTS strategy dual: native app TTS by default, optional server TTS.
- Document env vars and flows for Flutter client.

## Work Items & Order
1) **Reasoning provider refactor**
   - Add `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` to settings.
   - Create provider interface + `OpenAIReasoningProvider`; leave hook for A.X (OpenAI-compatible via `base_url`).
   - Remove Streamlit dependency from reasoning; use logging/callbacks.

2) **API: mobile endpoint + auth**
   - Add `POST /v1/analyze-image` (multipart: `image`, `user_text`, optional `history`).
   - Response: `{coaching_advice, sarcasm_score, emotion_mismatch, explain{top_emotions, primary_emotion, face_detected, notes}, ask_back}`.
   - Add simple API key auth (`X-API-Key` or `Authorization: Bearer ...`).

3) **ONNX providers (SAPEON-ready)**
   - `ONNX_PROVIDERS` env (e.g., `SapeonExecutionProvider,CPUExecutionProvider`), default CPU.
   - In vision session init, try env providers, fallback to CPU.

4) **TTS strategy**
   - Default: app-side native TTS (Flutter `flutter_tts`).
   - Optional: server `/v1/tts` (text -> audio/mpeg) with provider slot (openai/skt) — design stub only for now.

5) **Docs & env updates**
   - `.env.example`: add `LLM_*`, `ONNX_PROVIDERS`, `API_KEY` placeholder, `TTS_PROVIDER` (reserved).
   - README/ARCHITECTURE: add mobile flow diagram/description and `/v1/analyze-image` contract.

## Flutter Client (target flow)
- Capture image -> send to `/v1/analyze-image` with `user_text` and API key.
- Render returned fields; read `coaching_advice` via `flutter_tts`.
- Do not persist images locally; clear buffers after upload.

## Privacy & Compliance Notes
- No disk writes for images/audio on server; process in-memory and drop.
- PII masking remains in reasoning; keep history to last 5 turns.
- Medical/mental-health disclaimer unchanged.

## Success Criteria
- API endpoint usable by Flutter with minimal setup.
- Reasoning switchable to A.X by env-only change (no code change needed later).
- Vision runs with SAPEON EP if available; otherwise CPU automatically.
- Docs/env updated to reflect new configs and mobile flow.
