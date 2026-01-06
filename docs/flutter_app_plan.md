# Flutter App Kickoff (iOS-first)

## 목표
- iOS 시뮬레이터 → 실기기 순으로 빠르게 동작 확인
- 서버 비전(이미지 업로드) + `X-API-Key` 인증 연동
- 기본 UI: 카메라/갤러리 업로드, 텍스트 입력, 결과 표시 + 네이티브 TTS

## 빠른 시작
1) Flutter SDK 설치/업데이트
2) 프로젝트 생성(예시):
   ```bash
   flutter create social_lens_flutter
   cd social_lens_flutter
   ```
3) 플랫폼 준비
   - iOS: `open ios/Runner.xcworkspace` 후 시뮬레이터 선택
   - Android: `flutter doctor --android-licenses` (필요시), 에뮬레이터 준비
4) 의존성(추천)
   - 이미지 업로드: `image_picker`, `http`
   - 상태관리: `provider` (또는 Riverpod 등 선호에 따라)
   - TTS: `flutter_tts`
   - JSON: 내장 `dart:convert`
5) 환경 설정
   - `lib/config.dart` 등에서 서버 Base URL/`API_KEY`를 주입하도록 분리
   - iOS/Android Info.plist/AndroidManifest에 카메라/갤러리 권한 추가

## API 연동 요약
- Base URL: 개발 시 `http://<맥북_LAN_IP>:8000`
- 엔드포인트: `POST /v1/analyze-image`
- 헤더: `X-API-Key: <API_KEY>`
- Body: multipart (`image`, `user_text`, optional `history` JSON string)
- 응답: `coaching_advice`, `sarcasm_score`, `emotion_mismatch`, `explain`(top_emotions, primary_emotion, face_detected, notes), `ask_back`

## UI 플로우 제안
1) 홈 화면: 이미지 선택(카메라/갤러리), 텍스트 입력 필드
2) "분석하기" 버튼 → 로딩 표시 → 결과 카드 표시
3) 결과 카드: emotion/ask_back/coaching_advice, TTS 버튼
4) 오류 처리: 네트워크/인증/서버 오류에 대한 토스트/다이얼로그

## 테스트/디버그 팁
- iOS 시뮬레이터는 카메라 미지원 → 갤러리(샘플 이미지) 선택 우선
- 실기기 테스트 시 동일 Wi-Fi + `http://<맥북_LAN_IP>:8000`
- API 실패 시 응답 코드/본문을 로깅하여 UI에 표시

## 빌드/환경 주입 가이드
- 개발용 Base URL: `http://<맥북_LAN_IP>:8000`
- 인증: `X-API-Key: <API_KEY>` (앱에는 서버 접근키만, LLM 키는 절대 포함 금지)
- dart-define으로 주입 예시:
  ```bash
  flutter run \
    --dart-define=API_BASE_URL=http://192.168.0.12:8000 \
    --dart-define=API_KEY=dev-api-key
  ```
- iOS 권한(Info.plist): 카메라/포토 라이브러리 접근 문구 추가
- Android 권한(AndroidManifest.xml): READ_MEDIA_IMAGES 또는 READ_EXTERNAL_STORAGE/WRITE_EXTERNAL_STORAGE (타깃 SDK에 맞게)

## 프로젝트 구조 권장안(레포 내 `mobile/`)
- flutter create . (mobile 디렉토리에서 실행)
- 핵심 파일
  - `lib/api_config.dart`: dart-define 값을 읽어 Base URL / API_KEY 제공
  - `lib/main.dart`: 이미지 선택 → /v1/analyze-image 호출 → 응답 표시 → TTS
  - `pubspec.yaml`: http, image_picker, flutter_tts, provider 등 의존성 관리
  - `analysis_options.yaml`: flutter_lints
  - `.gitignore`: build, .dart_tool 등 제외

## 실행 체크리스트
- [ ] FastAPI 서버 기동: `uv run uvicorn api.main:app --host 0.0.0.0 --port 8000`
- [ ] iPhone/Safari에서 `http://<맥북_LAN_IP>:8000/health` 응답 확인
- [ ] `flutter pub get`
- [ ] `flutter run --dart-define=API_BASE_URL=... --dart-define=API_KEY=...`
- [ ] 이미지+텍스트 업로드 → 응답(조언/감정) 표시 → TTS 재생 확인

## 다음 액션
- 레포 내 `mobile/`을 정식 flutter create 구조로 확정하고, Info.plist/AndroidManifest 권한을 추가
- UI/UX 개선(에러 메시지/로딩/다크모드 등)과 온디바이스 비전 전환은 후속 단계
- CI/테스트는 이후 단계에서 별도 논의
