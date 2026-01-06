# Social-Lens Architecture Design

## 1. 개요 (Overview)
Social-Lens는 자폐 스펙트럼 장애(ASD) 사용자를 위해 실시간으로 비꼬기(Sarcasm)를 탐지하고 사회적 맥락에 맞는 피드백을 제공하는 지능형 시스템입니다. 단일 모달 분석의 한계를 넘어 **비전(표정), 오디오(프로소디), 텍스트(언어적 맥락)** 를 결합한 멀티모달 프레임워크를 지향합니다.

## 2. 데이터 플로우 (Data Flow)
```mermaid
graph TD
    Input[Input: Image/Audio/Text] --> V[Vision: FER+ ONNX]
    Input --> A[Audio: openSMILE]
    Input --> T[Text: Whisper-tiny]
    V --> F[Multimodal Fusion]
    A --> F
    T --> F
    F --> D[Sarcasm Detector: ViT/LSTM/BERT]
    D --> X[Explainability: SHAP/Grad-CAM]
    D --> C[Coach Agent: GPT-4o/Claude]
    X --> UI[Dashboard/UI]
    C --> UI
```

## 3. 핵심 모듈 (Core Modules)

### 3.1 Vision Module
- **Haar Cascade**: 고속 얼굴 검출.
- **FER+ ONNX**: 7가지 감정(Happy, Sad, Angry 등) 확률 분포 추출.

### 3.2 Audio Module
- **openSMILE 3.0**: 운율(Prosody), 주파수, 리듬 등 150차원 특징 벡터 추출.
- **Whisper-tiny**: 한국어/영어 음성 인식(STT).

### 3.3 Text Module
- **LLM Embeddings**: 대화의 문맥적 의미 파악.

### 3.4 Fusion & Detection
- **Late Fusion**: 각 모달리티의 출력을 통합하여 최종 비꼬기 점수 산출.
- **ViT + CNN-LSTM + DistilBERT**: 복합 모델 아키텍처를 통한 탐지 정확도 극대화.

### 3.5 Personalization (RAG)
- **ChromaDB**: 사용자의 과거 대화 패턴 및 선호 코칭 스타일 저장.
- **Sentence-Transformers**: 문장 유사도 기반 검색.

## 4. SKT Ecosystem Integration
본 프로젝트는 SKT의 기술 생태계와 밀접하게 연동될 수 있도록 설계되었습니다.

- **API Portal**: [SK Open API (openapi.sk.com)](https://openapi.sk.com/)를 통해 App Key를 획득합니다.
- **LLM Engine**: `GPT-4o`를 `A.X 4.0` 모델로 교체하여 한국어 맥락 이해도를 높입니다.
- **HW Acceleration**: `SAPEON X220` 및 `5G MEC`를 통해 실시간 멀티모달 추론 지연시간을 단축합니다.
- **Social Value**: `CareVia`와 연계하여 발달장애인 지원 전문성을 강화합니다.

## 5. 배포 아키텍처 (Deployment)
- **On-device (Mobile/Edge)**: ONNX Runtime을 사용한 저지연 추론.
- **SKT 5G MEC**: SAPEON X220 가속기를 활용한 초저지연 기술 실증.
- **Cloud Optional**: 고사양 LLM 추론이 필요한 경우 선택적 활용.

## 5. 프라이버시 및 윤리 (Privacy & Ethics)
- **In-memory Processing**: 모든 이미지는 분석 직후 메모리에서 제거.
- **PII Masking**: 개인정보(전화번호, 주민번호 등) 자동 마스킹.
- **Medical Disclaimer**: 의료적 진단이 아닌 '사회적 조언'임을 명시.
