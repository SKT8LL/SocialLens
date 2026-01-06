# SKT AI Ecosystem Integration Guide

Social-Lens 프로젝트에 SKT의 실제 AI 기술과 인프라를 연동하여 '실체 있는' 서비스로 발전시키기 위한 기술 가이드입니다.

## 1. SK Open API 포털 접속 및 API 키 획득
SKT의 주요 AI 서비스(TTS, STT, NUGU 등)는 **SK Open API**를 통해 제공됩니다.

- **포털 주소**: [https://openapi.sk.com/](https://openapi.sk.com/)
- **획득 절차**:
    1. 포털 회원가입 및 로그인.
    2. **[My Page] > [App 등록]**: 서비스명(Social-Lens) 입력 후 앱 생성.
    3. **[API 상품]**: 사용하고자 하는 API 선택 및 구매(구독).
    4. **App Key 확인**: 생성된 앱의 상세 정보에서 `Client ID`, `App Key` 확인.

---

## 2. A.X (에이닷) LLM 연동 (Reasoning 업그레이드)
현재 GPT-4o로 구현된 Reasoning 모듈을 SKT 자체 모델인 **A.X 4.0**으로 전환할 수 있습니다.

- **모델 특징**: 한국어 특화 및 한국 문화 이해도 최적화. OpenAI API 호환성 제공.
- **연동 방법**:
    - **Open API 방식**: 포털에서 상품 구매 후 Endpoint URL(`https://api.skt.ai/v1/chat/completions`) 호출.
    - **Open Source 활용**: [SKT-AI GitHub](https://github.com/SKT-AI/A.X-4.0)에서 모델 가중치를 다운로드하여 온프레미스/엣지 서버에 배포 가능.

---

## 3. SAPEON X220 & 5G MEC (추론 가속)
실시간 감정 분석 및 비꼬기 탐지의 지연시간을 최소화하기 위해 **SAPEON X220** 가속기를 활용합니다.

- **기술적 특징**: GPU 대비 낮은 전력 소모, 높은 추론 속도 (ResNet-50 기준 6,700 fps).
- **ONNX Runtime 연동**:
    ```python
    import onnxruntime as ort
    
    # SAPEON 전용 Execution Provider 설정 (SDK 설치 필요)
    providers = ['SapeonExecutionProvider', 'CPUExecutionProvider']
    session = ort.InferenceSession("emotion-ferplus.onnx", providers=providers)
    ```
- **MEC 배포**: SKT 5G MEC(Mobile Edge Computing) 환경에 컨테이너화된 Social-Lens를 배포하여 단말기-서버 간 지연시간 수 ms 달성.

---

## 4. CareVia 연동 (사회 공헌 확장)
SKT의 발달장애인 케어 서비스인 **CareVia(케어비아)** 의 비전 분석 기술과 협업 모델을 구축합니다.

- **협업 포인트**: Social-Lens의 '대화 코칭' 기능과 CareVia의 '행동 분석' 데이터를 통합하여 종합적인 복지 플랫폼 구축.
- **ESG 가치**: SKT의 'AI for Good' 이니셔티브와 연계하여 공익적 가치 극대화.

---

## 5. API 연동 요약 표

| 모듈 | 기술/API | 제공처 | 비고 |
| :--- | :--- | :--- | :--- |
| **TTS (음성)** | A.X TTS API | SK Open API | 30종 이상 고품질 한국어 보이스 |
| **Logic (추론)** | A.X 4.0 LLM | SK Open API / GitHub | OpenAI API 호환, 한국어 최적화 |
| **Infra (가속)** | SAPEON X220 | SAPEON / SKT MEC | 실시간 멀티모달 추론 필수 |
| **Care (복지)** | CareVia 연계 | SKT AIX 부문 | 발달장애인 전문 케어 노하우 활용 |
