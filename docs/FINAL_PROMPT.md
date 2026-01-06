# Social-Lens Full Implementation Prompt

**Objective:** Implement the complete Social-Lens production package as defined in the roadmap and technical architecture.

---

## 🚀 Step 1: Core Modules (src/social_lens/)
Implement 8 modules with 100% type hints and Google-style docstrings:
1. **vision/processor.py**: Emotion extraction using FER+ ONNX.
2. **audio/prosody.py**: Feature extraction via openSMILE.
3. **text/stt.py**: Whisper-tiny integration for KO/EN.
4. **fusion/aggregator.py**: Attention-based multimodal fusion.
5. **detection/classifier.py**: Sarcasm detection (ViT+LSTM+BERT).
6. **explain/xai.py**: SHAP and Grad-CAM visualizations.
7. **personalization/rag.py**: Chroma-based vector search.
8. **coaching/agent.py**: Supportive AI dialogue agent.

## 🧪 Step 2: Testing Suite (tests/)
Create 80+ unit and integration tests covering all modules:
- Vision/Audio/Text unit tests.
- Fusion logic validation.
- End-to-end pipeline verification.
- Latency and performance benchmarks.

## 📦 Step 3: Deployment & Examples
1. **Dockerfile**: Multi-stage build with ONNX Runtime.
2. **examples/01_live_demo.py**: Real-time multimodal session.
3. **docs/API.md**: Full function reference.
4. **pyproject.toml**: Version-locked dependencies using `uv`.

---

## 🛠️ Execution Context
- **Base Repo**: Already includes research pipeline and `architecture_design.yaml`.
- **Constraint**: Maintain privacy-first (in-memory) and graceful degradation logic.
- **Target**: SKT FLY AI Challenger submission standards.

**"Please generate the complete source code for all 8 modules and the testing suite now."**
