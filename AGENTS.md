# AGENTS

## 1) 프로젝트 개요 & 코어 가치
- Social-Lens는 스냅샷 기반 표정 + 대화 맥락으로 따뜻한 코칭을 제공하는 데모입니다.
- 핵심 가치: **프라이버시 우선**, **우아한 폴백(Graceful Degradation)**, **따뜻한 톤**, **의료·정신건강 진단 금지**.

## 2) 퀵스타트 (uv 기반)
- 의존성 설치: `uv sync`
- Streamlit UI: `uv run streamlit run app.py`
- FastAPI 서버: `uv run uvicorn api.main:app --reload --port 8000`
- 테스트: `uv run --with pytest python -m pytest -q`

## 3) 레포 맵
- `app.py`: Streamlit 엔트리, 스냅샷 촬영 → 비전 → 리즈닝 → 코칭 UI.
- `api/main.py`: FastAPI 엔트리, `/health`, `/analyze` API.
- `core/vision.py`: Haar cascade 얼굴 검출 + FER+ ONNX 감정 분류.
- `core/reasoning.py`: GPT-4o 백오프 + mock, 불일치 점수 계산.
- `core/web_speech.py`: 브라우저 Web Speech API 버튼 HTML.
- `utils/validators.py`: 텍스트 길이/유해어 검증.
- `utils/memory.py`: 세션 히스토리 관리, 프레임 클린업.
- `utils/errors.py`: 예외 정의.
- `scripts/download_models.py`: Haar/FER+ 모델 다운로드.
- `tests/`: E2E 및 Docker 테스트.
- `models/`: `haarcascade_frontalface_default.xml`, `emotion-ferplus-8.onnx` 보관.

## 4) 코딩 규칙
- 함수는 작게 유지, 대규모 리팩터 금지. 가능한 범위 내 타입 힌트 추가.
- 신규 의존성은 꼭 필요할 때만 추가 (무거운 라이브러리 지양).
- 현재 코드 스타일·패턴을 따르고, 기존 흐름을 깨지 않는 최소 변경을 선호.

## 5) 프라이버시 규칙
- 이미지/오디오/텍스트를 디스크에 기록하지 않는다 (in-memory-only).
- 세션 히스토리는 최대 5턴, Reset 시 완전 초기화.
- 프레임/버퍼 사용 후 dereference + `gc.collect()` 등 정리 훅 유지/강화.
- 로그와 LLM 프롬프트에는 PII(이메일/전화/주민번호 등)를 마스킹한다.

## 6) 테스트 규칙
- 모든 행위 변경 시 테스트를 추가/갱신한다.
- `/health`, `/analyze` API 계약을 테스트로 보장한다.

## 7) 변경 전 필수 참조 파일
- `README.md`, `social-lens-request-roadmap.md`
- `core/vision.py`, `core/reasoning.py`, `utils/validators.py`, `utils/memory.py`
- `tests/*`
