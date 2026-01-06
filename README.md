# Social-Lens: A. Social Coach

## 프로젝트 목적
**Social-Lens: A. Social Coach**는 사회적 상호작용에 어려움을 겪거나 자신의 감정 전달 상태를 확인하고 싶은 사용자를 위한 **실시간 코칭 도우미**입니다.
카메라를 통해 사용자의 **표정(Vision)** 을 분석하고, 입력한 **대화 내용(Text)** 과의 일치 여부를 판단하여, 상황에 적절한 **따뜻한 조언**을 제공합니다.
이 프로젝트는 SKT A. (에이닷) 서비스의 "사회 상황 코치" 기능을 가정한 데모로, **프라이버시 보호(On-device cleanup)** 와 **안정성(Graceful Degradation)** 을 핵심 가치로 합니다.

## 개요
스냅샷 기반 표정 분석과 텍스트 컨텍스트를 결합해 조언을 제공하는 데모 앱입니다. 안정성과 프라이버시를 최우선으로 하는 Streamlit/FastAPI 하이브리드 구조를 채택했습니다.

## 주요 특징
- **Streamlit 스냅샷 플로우**: `st.camera_input`으로 단일 프레임만 전송해 렉 최소화.
- **Vision 모듈**: OpenCV Haar + FER+ ONNX(`emotion-ferplus-8.onnx`), 상위 3개 감정 + 대표 감정 + 박스 주석(메모리 내 처리).
- **Reasoning 모듈**: GPT-4o JSON 모드 + 지수 백오프, `OPENAI_API_KEY` 없으면 mock 응답(한국어 2~4문장, 부드러운 질문 포함)으로 데모 가능.
- **Explainability**: `face_detected`, `top_emotions`, `primary_emotion`, `notes` 를 UI와 `/analyze` 응답에 노출.
- **Web Speech API**: 브라우저 내장 합성으로 즉시 재생, gTTS 불필요.
- **프라이버시**: 프레임 메모리 삭제, 히스토리 5턴 제한, Reset으로 세션 초기화, PII(이메일/전화/주민번호) 마스킹.
- **FastAPI 백엔드**: `/health`, `/analyze` 엔드포인트로 동일한 reasoning 모듈을 활용.
- **모바일용 API**: `/v1/analyze-image` (multipart image+text, API Key 헤더)로 앱 클라이언트 연동.

## 구조
```
social-lens/
├── app.py                 # Streamlit 메인 엔트리 (Snapshot & Analyze)
├── api/
│   ├── __init__.py
│   └── main.py            # FastAPI 엔트리 (건강검사, /analyze)
├── core/
│   ├── __init__.py
│   ├── vision.py          # DeepFace/OpenCV
│   ├── reasoning.py       # GPT-4o + mock + 백오프
│   └── web_speech.py      # Web Speech API 버튼 HTML
├── utils/
│   ├── __init__.py
│   ├── validators.py      # 텍스트 검증, 유해어 감지
│   ├── pii.py             # 이메일/전화/주민번호 마스킹
│   ├── errors.py          # 예외 스텁
│   └── memory.py          # 세션/GC 정리
├── tests/
│   ├── test_e2e.py        # End-to-End 통합 테스트
│   ├── test_api_contract.py # FastAPI 계약 테스트
│   ├── test_reasoning.py  # Reasoning mock/백오프 테스트
│   ├── test_pii.py        # PII 마스킹 테스트
│   ├── test_vision.py     # 비전 예외 처리 테스트
│   └── test_docker_e2e.py # Docker 실행 테스트
├── scripts/
│   ├── download_models.py # 모델 사전 다운로드
│   └── dev.sh             # install/app/api/test 헬퍼
├── docs/
│   └── ARCHITECTURE.md    # 데이터 플로우/엔드포인트/프라이버시
├── pyproject.toml         # uv 관리 의존성
├── uv.lock
├── .env.example           # OPENAI_API_KEY 템플릿, MOCK_MODE 샘플
└── social-lens-demo-prompt.md
```

## 추가 문서
- `docs/ARCHITECTURE.md`: 데이터 플로우, 엔드포인트 요약, 프라이버시/폴백 동작.

## 진행 상황
- Streamlit/FastAPI 하이브리드 데모 동작: 단일 스냅샷 기반 감정 추론 + 텍스트 불일치 판단.
- Vision: Haar + FER+ ONNX로 상위 3개 감정/대표 감정/주석 반환, 모델 부재 시 명시적 에러와 폴백 메시지 제공.
- Reasoning: GPT-4o JSON 모드 + 백오프, `OPENAI_API_KEY` 없으면 mock 응답으로 한국어 2~4문장 조언 제공.
- 프라이버시/세션: PII 마스킹, 히스토리 5턴 제한, 프레임 메모리 정리(hooks) 포함.
- 테스트: API 계약, E2E, PII/비전/리즌잉 단위 테스트 준비됨.

## 다음 단계 (social-lens-request-roadmap.md 기반)
- 요청 1: 20개 논문 자동 수집·추출·검증 파이프라인 작성(script 3종, `data/papers_database_final.json`).
- 요청 2: 논문 결과 기반 아키텍처 설계 산출물 작성(`architecture_design.yaml`, `requirements`, `docs/ARCHITECTURE.md` 확장 등).
- 요청 3: 8모듈 구현 + 80+ 테스트 + examples/deploy/CI 등 전체 패키지 완성.

## 주의
- LLM 키/설정: `LLM_API_KEY`, `LLM_PROVIDER`(기본 openai), `LLM_BASE_URL`, `LLM_MODEL` (A.X 전환 시 env만 교체).
- API 보안: 서버 호출 시 `API_KEY`를 `X-API-Key` 또는 `Authorization: Bearer ...` 헤더로 전달.
- ONNX provider: `ONNX_PROVIDERS`로 우선순위 설정(예: `SapeonExecutionProvider,CPUExecutionProvider`), 실패 시 CPU 폴백.
- `MOCK_MODE=true`로 키 없이도 동작 확인 가능.
- onnxruntime + OpenCV 모델(haar/FER+) 로드가 필요하므로 `scripts/download_models.py` 실행 또는 models/ 사전 배포 권장.
- UI는 모바일 폭 500px 기준, 버튼 높이 48px 이상으로 접근성을 기본 확보.
- FastAPI 서버 실행 예: `uv run uvicorn api.main:app --host 0.0.0.0 --port 8000`
  - iOS 시뮬레이터: `http://localhost:8000`
  - 실기기(동일 Wi-Fi): `http://<맥북_LAN_IP>:8000`
  - 앱 호출 시 `/v1/analyze-image` + `X-API-Key` 헤더 사용

## 테스트 및 검증 방법

### 1. 로컬 환경 설정 (Setup)
`uv` 패키지 매니저를 사용하여 의존성을 설치합니다.
```bash
uv sync
```

### 2. Mock 모드 실행 (Mock Mode)
API 키나 카메라 연결 없이 UI 및 로직 흐름을 테스트하려면 `MOCK_MODE`를 활성화하세요.
```bash
export MOCK_MODE=true
uv run streamlit run app.py
```

### 3. E2E 테스트 실행 (Automated Tests)
Vision-Reasoning 파이프라인 및 프라이버시 클린업 로직을 검증합니다.
```bash
# pytest 실행 (onnxruntime 등 의존성 포함)
uv run --with pytest python -m pytest tests/test_e2e.py
```

### 4. Docker 배포 및 테스트
도커 이미지를 빌드하고 컨테이너 상태를 검증합니다.
```bash
# Docker 빌드 및 테스트 자동화 스크립트 실행
uv run python tests/test_docker_e2e.py

# 또는 수동 실행
docker build -t social-lens .
docker run -p 8501:8501 social-lens
```

### 5. Streamlit Community Cloud 배포
이 프로젝트는 Streamlit Cloud에 최적화되어 있습니다. 다음 절차를 따르세요.

1. GitHub 저장소에 코드를 푸시합니다.
   - **주의**: `models/` 폴더 내의 `.xml` 및 `.onnx` 파일이 함께 커밋되었는지 확인하세요.
2. Streamlit Cloud에 접속하여 'New app'을 클릭합니다.
3. 저장소와 브랜치를 선택하고, 메인 파일 경로에 `app.py`를 입력합니다.
4. **Advanced settings**에서 `LLM_API_KEY`를 Secrets에 추가합니다.
   ```toml
   LLM_API_KEY = "sk-..."
   ```
5. 'Deploy'를 클릭합니다. (필요한 라이브러리는 `requirements.txt`를 통해 자동 설치됩니다)
