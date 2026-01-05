# 🚀 Enhanced Prompt: Social-Lens Demo (SKT FLY AI 8기 우승 목표)
## Production-Ready Demo Version (Stability First)

---

## 📋 Role & Context

당신은 **SKT FLY AI Challenger 8기 우승을 목표로 하는 팀의 Lead Full-stack Architect**입니다.

**팀 기술 스택:**
- **Backend**: FastAPI, Python (고급)
- **Frontend**: React/Next.js, Streamlit
- **AI/ML**: OpenCV, DeepFace, OpenAI API (GPT-4o), LangChain, RAG
- **Database**: SAP, 기타 엔터프라이즈 DB
- **Infrastructure**: Cloud/DevOps (최근 학습)
- **Package Manager**: `uv` (빠르고 효율적인 패키지 관리)
- **Audio**: Web Speech API (브라우저 기반 TTS, 즉시 재생)
- **강점**: NLP/LLM, 이미지 처리, 딥러닝, 데이터 처리
- **약점**: 모바일 앱, UX/디자인 실무 경험 부족

**팀 목표**: 
- 2월 27일까지 완성도 높은 MVP 완성
- SKT 서비스 (에이닷, Tmap, NUGU, FLO) 연계 시나리오 입증
- ESG (사회공헌, 거버넌스, 환경) 임팩트 극대화
- **실제 발표 현장에서 렉/에러 없이 안정적 시연**
- 포트폴리오 품질: GitHub 커밋 히스토리, 데모 영상, 기획서, 영어 발표 지원

---

## 🎯 Project: **Social-Lens: AI Social Coach**

### 아이디어 배경

**선택된 Top 아이디어** (검증 중):
- **카테고리**: S-ESG (Social: 사회공헌)
- **문제점**: 사회초년생/청소년이 **대면 상황에서 상대방 표정과 말의 불일치를 못 읽어서** 오해, 갈등 발생
- **해결책**: **스냅샷 기반 표정 분석 + 대화 텍스트 AI 코칭** → 비꼬는 상황, 감정 숨김 탐지 및 개선 조언
- **SKT 연계**: 에이닷(A.) "사회 상황 코치" 모드 → 사용자 표정 + 말 입력 → 에이닷 음성으로 부드러운 조언
- **타겟**: 
  - 발달장애인/자폐스펙트럼 사용자 (감정 읽기 어려움)
  - 외국인 (한국 문화 이해 부족)
  - 사회초년생 (직장 상황 불안)
- **접근성 강조**: 장애인 사용자를 위한 음성 안내, 간단한 UI, 키보드 네비게이션

---

## 📝 Task

**Python 기반의 End-to-End MVP 데모 앱** 개발 (단일 파일 실행)

**앱 사양:**
- 이름: `Social-Lens: A. Social Coach`
- 기술 스택: Streamlit + OpenCV + DeepFace + OpenAI GPT-4o + Web Speech API
- 데이터 관리: 모든 데이터 메모리 기반 (프라이버시 우선, 서버 저장 X)
- 시연 모드: **Snapshot & Analyze** (안정성 우선, 렉 방지)
- 데모 시간: ~60초 (버튼 클릭 → 캡처 → AI 분석 → 음성)
- 패키지 관리: `uv` 필수

**🚨 데모 안정성 핵심:**
- Streamlit은 프레임을 계속 서버에 보내면 심각한 렉 발생 → **스냅샷 방식으로 해결**
- 얼굴 미감지 시 앱 멈춤 → **강력한 예외 처리로 방어**
- TTS 외부 API 딜레이 → **브라우저 Web Speech API로 즉시 재생**

---

## 🔧 Requirements (상세 요구사항)

### 1️⃣ Library & Setup

**Python 패키지 관리 (uv 사용):**

패키지는 `uv.lock` 파일로 관리하며, 다음 라이브러리가 포함되어야 함:

**필수 라이브러리:**
- `streamlit`: 웹앱 UI 프레임워크
- `opencv-python-headless`: 이미지 처리 (macOS/서버 환경 호환)
- `deepface`: 표정 인식 (TensorFlow 자동 포함)
- `openai`: OpenAI GPT-4o API 클라이언트
- `pillow`: 이미지 처리 유틸
- `numpy`: 수치 계산
- `pydantic`: 데이터 검증
- `pydantic-settings`: 환경변수 관리

**주의사항:**
- `opencv-python-headless`: GUI 불필요 환경용 (macOS 호환)
- `deepface`: TensorFlow, keras 자동 설치 (첫 실행 시 무거움)
- OpenAI API Key 필요: 환경변수 `OPENAI_API_KEY` 설정 필수
- `uv`는 pip의 10배 이상 빠른 패키지 관리 도구
- **TTS: gTTS 불필요** → Web Speech API (JavaScript) 사용으로 성능 극대화

---

### 2️⃣ UI Layout (Mobile-First Design)

**화면 구성** (상단 → 중단 → 하단):

**레이아웃 원칙:**
- 최대 너비: 500px (모바일 기준)
- 폰트 크기: 16px 이상 (접근성)
- 버튼 높이: 최소 44px (터치 용이)
- 색상 대비: WCAG AA 준수

**화면 요소:**

1. **상단 - 제목 및 카메라 섹션**
   - 제목: "🛡️ Social-Lens: A. Social Coach"
   - 카메라 피드 (Streamlit `st.camera_input()` 사용)
   - **상황 분석하기 버튼** (스냅샷 캡처 트리거)
   - "얼굴을 카메라 중앙에 맞춰주세요" 가이드 메시지

2. **중단 - 대화 입력 섹션**
   - 텍스트 입력 필드 ("상대방의 말을 입력해주세요...")
   - 문자 수 제한 표시 (500자)
   - 입력 검증 메시지
   - **조언 생성하기 버튼** (분석 트리거)

3. **하단 - AI 조언 카드 (분석 후 표시)**
   - 감정 이모지 + 라벨 ("😊 happy")
   - AI 분석 결과 (에이닷 말투, 1-2문장)
   - 불일치 수준 게이지 (0-100%)
   - **음성 듣기 버튼** (Web Speech API 트리거)
   - 초기화 버튼 (세션 리셋)

---

### 3️⃣ Core Logic (Stability First)

#### **[Interaction Pattern] 스냅샷 기반 분석 (데모 안정성)**

**왜 "실시간" 대신 "스냅샷"인가?**
- Streamlit은 매 프레임마다 서버와 통신 → 30fps로 계속 이미지 전송 → 심각한 렉
- 발표 중 버벅거림 → 기술력 의심받음
- **해결책**: 사용자가 버튼을 눌렀을 때만 현재 프레임을 캡처해서 분석
  - 안정성 극대화
  - CPU 사용량 감소
  - API 호출 횟수 최소화 (비용 절감)

**플로우:**
```
1. 사용자가 웹캠 켜기
2. 얼굴이 보이면 "📸 상황 분석하기" 버튼 활성화
3. 버튼 클릭 → 현재 프레임 캡처
4. 표정 분석 + 대화 입력 + AI 분석
5. 결과 표시 + 음성 재생
```

#### **[Vision Module] 웹캠 프레임 처리 (강력한 예외 처리)**

**요구사항:**
- OpenCV를 사용하여 웹캠 프레임 캡처 (Streamlit `camera_input()`)
- DeepFace 라이브러리로 표정 분석 (emotion action 만 추출)

**🚨 Critical Exception Handling:**

**상황 1: 얼굴 미감지**
```
시나리오: 카메라 앵글이 잘못되어 얼굴이 보이지 않음
문제: DeepFace가 ValueError 발생 → 앱 멈춤
해결책:
  - try-except로 감싸기
  - "얼굴을 카메라 중앙에 맞춰주세요" 경고 메시지 표시
  - 앱은 계속 실행
  - 신뢰도 0%로 반환하거나 None 반환
```

**상황 2: 이미지 포맷 오류**
```
시나리오: 카메라에서 비정상 데이터 수신
문제: OpenCV 또는 DeepFace 오류
해결책:
  - 이미지 유효성 검증 (None 체크, shape 체크)
  - "카메라 오류 발생. 다시 시도하세요" 메시지
```

**상황 3: 메모리 부족**
```
시나리오: 연속 분석으로 메모리 누적
해결책:
  - 각 분석 후 `gc.collect()` 호출
  - numpy/PIL 객체 명시적 삭제
```

**감정 라벨:**
- "happy", "sad", "angry", "fear", "surprise", "neutral", "disgust"

**반환 값:** (감정_라벨, 신뢰도_점수, 얼굴감지여부)

#### **[Reasoning Module] LLM 분석 및 조언**

**OpenAI GPT-4o를 사용한 분석:**

**입력 정보:**
- 감정 (emotion): DeepFace 결과
- 사용자 대화 (user_text): 입력된 텍스트
- 대화 히스토리: 이전 턴 메모리 (최근 3턴만, 비용 절감)

**출력 정보:**
- `coaching_advice`: 에이닷 음성으로 전달할 조언 (1문장, 150자 제한)
- `sarcasm_score`: 비꼬는 정도 (0~1, 높을수록 비꼬는 상황)
- `emotion_mismatch`: 표정-말 불일치 정도 ("일치", "약간 불일치", "심각한 불일치")

**프롬프트 설계 원칙:**

1. **System Role**: SKT 에이닷(A.) "사회 상황 코치"
2. **말투 규칙**:
   - 1문장만 (간단, 명확, 따뜻함)
   - 존댓글 ("-해요", "-네요", "-세요")
   - 감정 이모지 활용 (😊, 💭, 🎯)
   - 전문 용어 금지 (예: "비꼬는" 대신 "장난 치는")
   - 긍정적 리프레이밍

3. **분석 기준**:
   - 표정과 말이 일치하는가?
   - 상대방이 장난/비꼬는 신호가 있는가?
   - 불안, 화남, 거짓 신호는 없는가?

4. **컨텍스트 활용**:
   - 대화 히스토리에서 최근 3턴만 사용 (비용 최적화)
   - 각 턴마다 감정 라벨 저장 (이미지 X, 텍스트만)
   - 세션 종료 시 히스토리 초기화

**🚨 API 오류 처리:**
```
상황 1: API Key 미설정
- if not api_key: return mock_response()
- Mock 응답으로 데모 가능하게 (기능 검증용)

상황 2: Rate Limit
- exponential backoff (최대 2회 재시도)
- 사용자 친화적 메시지: "분석 중입니다. 잠시만 기다려주세요..."

상황 3: Network Error
- 재시도 로직
- "네트워크 연결을 확인해주세요" 메시지
```

**휴리스틱 기반 보조 분석:**

표정-말 불일치 점수 계산:
- 감정과 부정적 키워드 조합: 점수 +0.3~0.5
- happy 감정 + 부정 텍스트: 점수 +0.5
- angry 감정 + 긍정 텍스트: 점수 +0.4
- 최종 점수 범위: 0~1

---

### 4️⃣ Feedback Output (Web Speech API)

#### **🚨 TTS 성능 최적화 (브라우저 기반)**

**기존 방식의 문제:**
- gTTS: 서버에서 mp3 파일 생성 → 네트워크 전송 → 재생
- 딜레이: 1~2초 (데모 중 답답함)

**새로운 방식 (Web Speech API):**
- JavaScript의 `window.speechSynthesis` 사용
- 브라우저에서 즉시 음성 합성 + 재생
- 딜레이: ~0.1초 (거의 즉각적)

**구현 방법:**

Streamlit의 `st.markdown()` + HTML/JavaScript 조합:

```
st.markdown("""
<button onclick="readText('${text}', 'ko')">🎵 에이닷 말 듣기</button>
<script>
function readText(text, lang) {
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = lang;
  utterance.rate = 1.0;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
}
</script>
""", unsafe_allow_html=True)
```

**설정:**
- 언어: 한국어 ("ko")
- 속도: 1.0 (정상 속도)
- 음성: 브라우저 기본 음성

#### **Streamlit UI 피드백 카드**

**카드 레이아웃:**
- 좌측: 감정 이모지 + 신뢰도 표시
- 우측: 표정 라벨 + AI 조언 텍스트 + 불일치 게이지
- 하단: Web Speech API 음성 버튼

**이모지 매핑:**
- happy: 😊
- sad: 😢
- angry: 😠
- fear: 😨
- surprise: 😮
- neutral: 😐
- disgust: 🤮

**게이지 표시:**
- 불일치 수준을 시각적 프로그레스 바로 표현
- 범위: 0% ~ 100%

---

### 5️⃣ Privacy & Data Management

#### **On-Device Privacy 원칙**

**구현 요구사항:**
- 얼굴 이미지는 메모리에만 존재 (서버 저장 X, DB 저장 X)
- 분석 완료 후 프레임 메모리 즉시 삭제 (gc.collect())
- 대화 히스토리: 텍스트 + 감정 라벨만 저장 (얼굴 데이터 X)
- 세션 종료 시 모든 히스토리 초기화

**메모리 정리:**
- 프레임 변수 스코프 제한 (함수 실행 후 자동 GC)
- 대화 히스토리는 최대 5턴만 유지
- "Reset" 버튼으로 명시적 세션 초기화

**주석 요구사항:**
- "프라이버시 보장" 또는 "On-device Privacy" 주석 명시
- 데이터 삭제 코드 옆에 이유 설명
- SKT 프라이버시 정책과의 일관성 강조

---

### 6️⃣ Code Quality (예외 처리 & 방어 코드)

#### **예외 처리 전략**

**처리해야 할 오류:**

1. **웹캠 오류**:
   - 카메라 미접근 또는 사용 중
   - 프레임 캡처 실패
   - 해상도 미지원
   - → 경고 메시지 + 재시도 유도

2. **API 오류**:
   - OpenAI API rate limit
   - API timeout
   - 인증 실패 (API Key 미설정)
   - 네트워크 에러
   - → Mock 응답으로 폴백 (기능 검증)

3. **이미지 처리 오류**:
   - DeepFace 얼굴 미감지
   - 이미지 포맷 오류
   - 메모리 부족
   - → 명시적 로깅 + 사용자 경고

4. **입력값 오류**:
   - 빈 텍스트 입력
   - 500자 초과
   - 부적절한 콘텐츠
   - → 입력 검증 + 재입력 유도

#### **Mock Response 기능 (API Key 없이 데모)**

**목적**: 발표 현장에서 API Key가 없어도 기능 시연 가능

```
if not api_key:
    return {
        "coaching_advice": "상대방이 웃고 있는데 말 톤이 차가워 보여요. '혹시 뭔가 힘든 건 아니에요?'라고 물어보세요.",
        "sarcasm_score": 0.6,
        "emotion_mismatch": "약간 불일치"
    }
```

#### **로깅 및 디버깅**

- traceback 출력 (개발 디버깅 용)
- Streamlit 사이드바에 "디버그 모드" 토글
- 활성화 시: API 호출 정보, 프레임 정보 출력

---

## 🏗️ 아키텍처 가이드

### **파일 구조**

```
social-lens/
├── pyproject.toml          # uv 프로젝트 설정 (의존성 정의)
├── uv.lock                 # 의존성 잠금 파일 (자동 생성)
├── .env.example            # 환경변수 템플릿
├── .gitignore              # Git 제외 파일
├── app.py                  # 메인 Streamlit 앱 (단일 파일)
├── core/
│   ├── __init__.py
│   ├── vision.py           # Vision Module (DeepFace)
│   ├── reasoning.py        # Reasoning Module (OpenAI)
│   └── web_speech.py       # Web Speech API Helper
├── utils/
│   ├── __init__.py
│   ├── validators.py       # 입력값 검증
│   ├── errors.py           # 커스텀 예외
│   └── memory.py           # 메모리 관리 (GC)
└── README.md               # 프로젝트 설명
```

### **모듈 설계**

**Vision Module (core/vision.py):**
- `analyze_face_emotion(frame) -> (emotion, confidence, detected)`
- 강력한 예외 처리: ValueError, OpenCV 에러
- 반환: (emotion_label, confidence, face_detected)

**Reasoning Module (core/reasoning.py):**
- `analyze_social_context(emotion, user_text, history) -> (advice, score, mismatch)`
- OpenAI API 호출 (GPT-4o)
- Mock 응답 폴백 (API Key 없을 때)
- 재시도 로직 (exponential backoff)

**Web Speech API Helper (core/web_speech.py):**
- `generate_speech_button(text: str) -> html_code`
- JavaScript 삽입: `window.speechSynthesis.speak()`
- 반환: HTML 버튼 코드

**Validators Module (utils/validators.py):**
- `validate_user_input(text) -> bool`
- `contains_harmful_content(text) -> bool`

**Errors Module (utils/errors.py):**
- `CameraError`: 웹캠 오류
- `APIError`: OpenAI API 오류
- `ProcessingError`: 이미지 처리 오류

**Memory Module (utils/memory.py):**
- `cleanup_frames(frame) -> None`
- `reset_session() -> None`

---

## 📋 개발 체크리스트

### **기능 완성도**
- [ ] Streamlit `camera_input()` 통합
- [ ] OpenCV 프레임 캡처 (스냅샷 방식)
- [ ] DeepFace 표정 인식 (강력한 예외 처리)
- [ ] OpenAI GPT-4o API 통합
- [ ] 에이닷 말투 프롬프트 구현
- [ ] Web Speech API 음성 버튼
- [ ] Mock 응답 폴백
- [ ] Streamlit UI (모바일 반응형)
- [ ] 예외 처리 + 재시도 로직
- [ ] 프라이버시 (메모리만 사용, 즉시 삭제)
- [ ] 대화 히스토리 관리

### **안정성 검증 (발표 직전)**
- [ ] 얼굴 미감지 상황 테스트
- [ ] API Key 없을 때 Mock 동작 확인
- [ ] 조명 변화 상황 테스트
- [ ] 연속 5회 분석 (메모리 누수 확인)
- [ ] 초기화 버튼 동작 확인
- [ ] Web Speech API 음성 즉시 재생 확인

### **코드 품질**
- [ ] 함수별 주석 (역할, 입력, 출력)
- [ ] 에러 핸들링 (try-except-else)
- [ ] 입력값 검증
- [ ] 메모리 정리 코드
- [ ] 상수 정의 (매직 넘버 제거)

### **접근성**
- [ ] 색상 대비 (WCAG AA)
- [ ] 키보드 네비게이션 (Streamlit 기본)
- [ ] 음성 안내 (Web Speech API)
- [ ] 단순한 UI
- [ ] 폰트 크기 16px 이상

### **SKT 연계**
- [ ] 에이닷(A.) 말투 구현
- [ ] 에이닷 음성 안내
- [ ] ESG 강조 (사회공헌)
- [ ] 프라이버시 우선 철학

### **패키지 관리**
- [ ] `pyproject.toml` uv 설정 완료
- [ ] 모든 의존성 명시
- [ ] `uv.lock` 파일 생성
- [ ] 가상환경 동작 확인

---

## 🎯 핵심 기술 사양

### **OpenAI API 설정**

**모델:** GPT-4o (최신, 고성능)

**파라미터:**
- `max_tokens`: 200 (조언은 간단해야 함)
- `temperature`: 0.7 (창의성 적당)
- `top_p`: 0.9 (다양성 제어)

**비용 최적화:**
- 대화 히스토리 최근 3턴만 전송
- 스냅샷 방식으로 API 호출 최소화
- Mock 응답으로 개발/테스트 단계 비용 절감

### **DeepFace 설정**

**분석 옵션:**
- `actions=['emotion']`: emotion만 추출 (빠름)
- `enforce_detection=False`: 얼굴 미감지 시 오류 대신 경고

**에러 처리:**
```python
try:
    result = DeepFace.analyze(...)
except ValueError:
    # "얼굴을 중앙에 맞춰주세요" 경고
    return None, 0.0, False
except Exception as e:
    # 예상 외 에러 로깅
    log_error(e)
    return None, 0.0, False
```

### **Web Speech API 설정**

**지원 브라우저:**
- Chrome, Edge, Safari, Firefox (모두 지원)
- 인터넷 연결 불필요 (순수 클라이언트 사이드)

**JavaScript 구현:**
```javascript
const utterance = new SpeechSynthesisUtterance(text);
utterance.lang = 'ko-KR';
utterance.rate = 1.0;
utterance.pitch = 1.0;
window.speechSynthesis.cancel();
window.speechSynthesis.speak(utterance);
```

---

## 🛡️ 보안 및 프라이버시 고려사항

**API Key 관리:**
- 환경변수 `OPENAI_API_KEY` 사용
- `.env` 파일은 `.gitignore`에 추가
- 절대 소스 코드에 하드코딩 금지
- Mock 응답으로 공개 발표 가능

**데이터 보호:**
- 사용자 얼굴 이미지는 메모리에만 존재
- 텍스트 히스토리: 최대 5턴, 세션 종료 시 삭제
- 로그에 민감 정보 포함 금지
- Web Speech API: 로컬 처리만 (서버 전송 X)

**GDPR/개인정보보호법 준수:**
- "이 앱은 얼굴 이미지를 저장하지 않습니다" 명시
- "분석 후 자동 삭제" 설명
- 사용자 동의 (이용약관)

---

## 📊 평가 기준 (SKT FLY AI)

| 기준 | 평가 포인트 |
|------|-----------|
| **AI 활용도** | OpenCV + DeepFace + GPT-4o (3중 AI) |
| **SKT 연계** | 에이닷 말투 + Web Speech 음성 + 프라이버시 철학 |
| **혼자 완주 가능** | 단일 아키텍처, 리더 역량 범위 내 |
| **ESG 임팩트** | S-ESG (발달장애인/외국인 접근성) |
| **데이터 리스크** | 낮음 (메모리만, 즉시 삭제) |
| **발표 안정성** | 스냅샷 방식 + 강력한 예외 처리 + Mock 폴백 |
| **포트폴리오 품질** | 깔끔한 구조 + 주석 + 접근성 |

---

## 💡 발표 현장 가이드

**Q: "왜 실시간 분석이 아니라 버튼식인가요?"**

A: "좋은 질문입니다! 실제 제품에서는 실시간 분석이 맞지만, 웹 데모 환경에서는 안정성이 가장 중요합니다. Streamlit이 매 프레임마다 서버에 데이터를 보내면 심각한 렉이 발생해서 기술력을 제대로 보여줄 수 없거든요. 대신 우리는 스냅샷 방식으로 **정확성과 안정성**을 증명했습니다."

**Q: "API Key가 없으면 어떻게 되나요?"**

A: "우리는 Mock 응답 기능을 넣어서 API Key 없이도 전체 기능을 시연할 수 있습니다. 중요한 건 우리의 멀티모달 AI 로직(표정 + 텍스트 분석)이 정확하게 작동한다는 것을 보여주는 거니까요."

**Q: "음성 합성 품질이 어떻게 되나요?"**

A: "Web Speech API를 사용해서 브라우저에서 즉시 음성이 나옵니다. 딜레이가 거의 없고 사용자 환경에 따라 자동으로 최적의 음성 엔진을 사용합니다."

---

## 🚀 팀 역할 분담

**리더 (기술 리드):**
- Vision Module 구현 (OpenCV + DeepFace, 예외 처리)
- Reasoning Module 구현 (OpenAI API, Mock 폴백)
- 전체 아키텍처 설계 + 안정성 검증
- 메모리 관리 + GC

**김미림 (UI/UX + 접근성):**
- Streamlit UI 개선
- Web Speech API 버튼 디자인
- 접근성 테스트 (색상, 폰트, 키보드)
- 에이닷 말투 검증
- 데모 영상 제작

**팀원들 (기획 + 발표):**
- 기획서 작성
- 발표 대본 준비 (위의 가이드 활용)
- 사용자 인터뷰 (타겟 피드백)
- 영어 발표자료 준비
- GitHub 커밋 히스토리 정리

---

**화이팅! 🚀 SKT FLY AI 8기 우승하자! 💪**
**안정적인 시연으로 기술력을 입증하자! ⚡**