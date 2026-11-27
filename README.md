# WardTalk
**Speak with confidence.** A mobile-first, voice-first OET-style speaking practice prototype for Indian nurses, especially those preparing alongside hospital shifts.

**Hackathon theme:** Inclusive education. Independent practice tool; not an official OET product, clinical advice, or a prediction of exam grades.

## What works
Three fictional patient scenarios (hip surgery discharge, blood-pressure medication, endoscopy), two- or three-minute preparation, five-minute practice, microphone selection, hands-free audio-level detection, Faster-Whisper English transcription on CPU, spoken patient responses, manual and typed fallback, evidence-based practice feedback, and transcript deletion. Patient replies default to adaptive rules, with an opt-in local Ollama generative language model when configured. Rule-based mode does not validate clinical correctness. Word probabilities flag recognition uncertainty, not pronunciation errors. Feedback is rule-based and may miss paraphrases. Transcripts are held in browser-tab memory and lost on refresh/close; speech is transmitted to the Python server. The application does not intentionally persist recordings or transcripts on the server. Do not use real patient information.

## Architecture
Browser MediaRecorder + audio-level detector -> Flask `/transcribe` -> Faster-Whisper `base.en` (CPU int8) -> browser patient dialogue rules (or optional local Ollama via `/patient-reply`) -> browser speech synthesis. Feedback uses only the nurse's completed responses. Manual fallback is retained. The release adds a Waitress deployment entry point (`serve.py`); `app.py` and both existing voice/feedback engines are unchanged. No secret API key is needed. Initial dependency/model downloads need internet; hosted use needs internet and HTTPS.

## Run locally (Windows PowerShell)
Python 3.11, Chrome, and a physical microphone recommended. From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe serve.py
```
Open http://127.0.0.1:5050. The model is downloaded on first startup if not already cached. `app.py` also remains available for local-only development. If upgrading an existing working WardTalk virtual environment, simply install `waitress==3.0.2` and use its Python executable with this release's `serve.py`. Do not upgrade PyAV beyond the pinned compatible version; PyAV 19 removed an argument used by Faster-Whisper 1.2.1.

## Docker (no keys)
```sh
docker build -t wardtalk:phase8 .
docker run --rm -p 127.0.0.1:8080:8080 wardtalk:phase8
```
Open http://localhost:8080. Check http://localhost:8080/healthz for `model_loaded: true`. The build fetches a public model, then the container runs with the hub offline; no model download should be needed at runtime. Uses a non-root user and binds to the platform's `PORT`. Build time and CPU inference speed depend on hardware. For public access use the instructions in [DEPLOY.md](DEPLOY.md); do not expose Flask's development server.

## Tests
```sh
python tests/backend_metadata_test.py
python tests/deployment_test.py
node tests/voice.test.js
node tests/feedback.test.js
```
Optional browser regression tests: install `playwright` and its Chromium browser, then run `python tests/voice_browser_test.py` and `python tests/reliability_browser_test.py`. Browser and backend mock tests do not prove real speech inference. See [PHASE7_README.md](PHASE7_README.md) for the full manual quality gate. Check actual Android Chrome through an HTTPS URL, all three scenarios and a full five-minute session. GitHub Actions runs the unit and fake-backend tests automatically after push.

## Known limits and launch plan
CPU transcription may be slow, especially under concurrent demand. Audio-level turn detection may struggle in noise; the user can finish a turn manually. Public deployment is a limited prototype: no user accounts, distributed rate limiting, clinical validation or formal accessibility audit. A single-process admission guard limits simultaneous transcriptions but does not prevent sustained abuse. The next pilot should measure completed sessions, retries, text-fallback frequency and coverage improvements with consent and fictional cases. No claims of exam pass-rate improvement without evidence. Clinical scenario review and real-device testing are required before wider rollout.

## Optional local generative patient (Phase 8.1)
Install Ollama for Windows from https://ollama.com/download/windows, run `ollama pull qwen2.5:3b` (about 1.9 GB), and start Ollama. In PowerShell, set `$env:WARDTALK_LLM="1"` and then start `serve.py` using your working Python environment. Choose Local AI in the patient conversation mode on the practice screen. A smaller option is `qwen2.5:1.5b` (set `$env:WARDTALK_LLM_MODEL="qwen2.5:1.5b"` after pulling it). The default key-free Docker deployment uses rules only, not the LLM; it needs no Ollama service. The UI labels which mode produced the reply. If a model is unavailable, busy or exceeds the time budget, the app falls back to rules. LLM outputs are not medically validated. Use fictional data only. No new Python dependencies are required. Test `python tests/patient_ai_test.py` (mocked model).
