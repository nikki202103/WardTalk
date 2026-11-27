<div align="center">

# WardTalk

### Better conversations. More confidence.

**Voice-first AI patient simulation for Indian nurses preparing for OET Speaking.**

[![Regression checks](https://github.com/nikki202103/WardTalk/actions/workflows/tests.yml/badge.svg)](https://github.com/nikki202103/WardTalk/actions/workflows/tests.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-supported-2496ED?logo=docker&logoColor=white)
![API keys](https://img.shields.io/badge/API%20keys-not%20required-075E60)
![Theme](https://img.shields.io/badge/Theme-Inclusive%20Education-075E60)

**Scaler × Wispr Flow · Build for Bharat Hackathon · Solo project**

[Quick start](#quick-start-for-judges) · [How it works](#how-it-works) · [Local AI mode](#optional-generative-ai-mode) · [Testing](#testing) · [Roadmap](#launch-plan-and-impact)

<img src="docs/images/wardtalk-home.png" alt="Actual WardTalk homepage showing three patient scenarios" width="900">

*Screenshot from the working prototype.*

</div>

## Why WardTalk?

Indian nurses pursuing international careers may need to demonstrate English-language clinical communication skills. For nurses preparing alongside hospital shifts, access to a regular speaking partner or individual tutor can be difficult. WardTalk gives learners a way to rehearse patient conversations on their own schedule.

Designed with nurses in Kerala and other Indian states in mind, WardTalk uses everyday English, supports natural Indian-accented speech as a design goal, and makes typing optional. It focuses on communicating care clearly, not teaching clinical medicine or scoring an exam.

## Quick start for judges

**No secret API keys or Ollama installation are required for the default Docker mode.** Install Docker, start its engine and run from a terminal:

```sh
git clone https://github.com/nikki202103/WardTalk.git
cd WardTalk
docker build -t wardtalk:latest .
docker run --rm -p 127.0.0.1:8080:8080 wardtalk:latest
```

- Open **[WardTalk](http://localhost:8080)** in Chrome.
- Check [server readiness](http://localhost:8080/healthz): expect `status: ok` and `model_loaded: true`.
- Choose Mr Thomas, skip preparation, select your physical microphone and start hands-free practice. Speak in English and pause after each response. End the session to view feedback.

The build needs internet access to fetch dependencies and the public speech model; inference runs on CPU. The default container uses the adaptive patient, not the optional generative model. See below to enable the latter on your own computer.

<!-- Once the YouTube demo is published, add its public or unlisted URL here. -->

## How it works

| Step | Learner experience |
| --- | --- |
| 01 · Choose | Select one of three fictional patients. |
| 02 · Prepare | Read the role card and choose a two- or three-minute preparation period, or skip it. |
| 03 · Speak | Practise for up to five minutes with automatic audio-level turn detection. |
| 04 · Respond | Listen to the patient's spoken questions and reply naturally. |
| 05 · Reflect | Review evidence-linked feedback and the conversation transcript. |
| 06 · Repeat | Retry the same scenario or delete the conversation. |

### Meet the patients

| Patient | Scenario | Communication objectives |
| --- | --- | --- |
| Mr Thomas, 68 | Discharge after hip surgery | Pain medication schedule, warning signs, physiotherapy follow-up |
| Mrs Patel, 54 | New blood-pressure medication | Medication purpose, how to take it, side effects to report |
| Mr Evans, 45 | Upcoming endoscopy | Fasting, procedure explanation, aftercare |

### Feedback that helps you improve

| Feedback | What WardTalk shows |
| --- | --- |
| Task coverage | Required points, partial coverage and supporting transcript evidence. |
| Patient-friendly language | Medical terms and simpler alternatives, such as analgesics → pain relief medicine. |
| Recognition uncertainty | Low-probability words flagged as potentially unclear, not as pronunciation errors. |
| Speaking delivery | Estimated words per minute and recognised filler words. |

There is **no overall score or predicted OET grade**. Feedback is rule-based and can miss paraphrases or misrecognised speech; it is not a judgment of clinical correctness.

## Architecture

```mermaid
flowchart TD
    A[Nurse speaks in English] --> B[Browser MediaRecorder and audio-level detection]
    B --> C[Flask /transcribe]
    C --> D[Faster-Whisper base.en on CPU]
    D --> E[Recognised text and word metadata]
    E --> F{Patient mode}
    F -->|Default| G[Adaptive dialogue rules]
    F -->|Optional| H[Flask /patient-reply]
    H --> I[Ollama and Qwen 2.5]
    I -->|Unavailable or timed out| G
    I --> J[Browser speech synthesis]
    G --> J
    J --> K[Next turn]
    K --> A
    E --> L[Browser feedback engine]
    L --> M[Feedback and transcript]
```

| Layer | Technology |
| --- | --- |
| Interface | HTML, CSS, JavaScript; responsive mobile-first layout |
| Audio | MediaRecorder, Web Audio API, browser speech synthesis |
| Backend | Python, Flask, Waitress |
| Speech recognition | Faster-Whisper `base.en`, CPU INT8 |
| Optional patient intelligence | Ollama with `qwen2.5:3b` |
| Packaging and verification | Docker, GitHub Actions |

## Run natively (Windows)

Python 3.11, Chrome and a working microphone are recommended. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe serve.py
```

Open http://127.0.0.1:5050 and check http://127.0.0.1:5050/healthz. The first startup may download the speech model. Keep the pinned dependencies in `requirements.txt`; they avoid a known PyAV compatibility issue. For local development, `app.py` is also available.

## Optional generative AI mode

For open-ended, context-aware patient replies, install [Ollama](https://ollama.com/download/windows), start it and pull the model:

```powershell
ollama pull qwen2.5:3b
```

With Ollama running, enable the integration and launch WardTalk from the project root:

```powershell
$env:WARDTALK_LLM="1"
.\.venv\Scripts\python.exe serve.py
```

Choose **Local AI** on the practice screen. The interface identifies generative replies versus adaptive fallback replies. The model is prompted to stay in character, question vague or potentially unsafe answers and request clarification of jargon; compliance is not guaranteed.

For a smaller model, pull `qwen2.5:1.5b` and set `$env:WARDTALK_LLM_MODEL="qwen2.5:1.5b"` before launching. No application API key is needed. The default Docker setup does not enable Ollama; use native mode for the local generative demonstration.

## Designed for real-world practice

- Microphone selection to avoid incorrect input devices.
- Adjustable voice detection sensitivity and automatic turn-taking.
- Manual finish-turn control and text fallback when speech capture is difficult.
- Recovery from interrupted recordings, tab changes and network errors; completed turns are retained during the session.
- A responsive interface with large controls and a five-minute practice timer.

### Mobile and HTTPS

Browser microphone access on a remote device requires a secure context. For a short supervised mobile test, run the native server and then use [Cloudflare Quick Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/):

```powershell
cloudflared tunnel --url http://127.0.0.1:5050
```

Use the generated HTTPS URL in Android Chrome. The tunnel is temporary, depends on the host computer being online, and is not a permanent judging URL. Only expose the WardTalk server, never Ollama directly. See [DEPLOY.md](DEPLOY.md) for hosting alternatives and operational caveats.

## Testing

The project includes automated regression checks for voice detection, feedback, backend metadata, deployment and optional AI integration. Browser tests exercise simulated voice events and interruption handling.

```sh
python tests/backend_metadata_test.py
python tests/deployment_test.py
python tests/patient_ai_test.py
node tests/voice.test.js
node tests/feedback.test.js
```

Run Python tests in the installed project environment and use Node.js for the JavaScript tests. Optional browser checks require Playwright and Chromium:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/voice_browser_test.py
python tests/reliability_browser_test.py
```

[View GitHub Actions](https://github.com/nikki202103/WardTalk/actions) · [Manual quality checks](PHASE7_README.md)

Prototype validation by the developer includes desktop voice interaction, local Ollama replies, Docker execution and Android Chrome over HTTPS. Automated mocked tests are not evidence of real speech recognition quality; broader testing across accents, devices and noisy settings remains necessary.

## Launch plan and impact

1. Review the fictional scenarios with a nurse or OET trainer before a wider pilot.
2. Recruit consenting learners in Kerala and other Indian states through nursing educators and preparation groups.
3. Run a small pilot using fictional cases and compare repeated practice attempts.
4. Improve recognition, feedback rules and reliability based on the results before expanding access.

Proposed metrics: session completion, retries, sessions per learner per week, text-fallback frequency, task-coverage improvements and recognised fillers per minute. These are planned measurements, not collected pilot results. No improvement in OET pass rates is claimed.

## Privacy and limitations

WardTalk is an independent educational prototype, not an official OET product, clinical decision support tool or medical advice service. Do not enter real patient information.

Transcripts remain in browser-tab memory and can be deleted; refreshing or closing the page loses them. Speech and, in optional AI mode, recent conversation text are sent to the Python server for processing. The application does not intentionally retain recordings or transcripts on the server. Remote access is not equivalent to on-device inference.

CPU inference may be slow; noisy environments can disrupt audio-level detection. Small language models can produce inappropriate replies. The project is not clinically validated and has no formal accessibility audit, user authentication or production-grade abuse controls. Use public deployment only for limited testing.

## Repository guide

```text
WardTalk/
├── .github/workflows/tests.yml   # Automated regression checks
├── static/                       # Voice, feedback and styling
├── templates/index.html          # Application interface
├── tests/                        # Unit and integration tests
├── app.py                        # Speech transcription backend
├── patient_ai.py                 # Optional Ollama integration
├── serve.py                      # Waitress deployment entry point
├── Dockerfile                    # Key-free container build
├── requirements.txt              # Python dependencies
└── DEPLOY.md                     # Hosting instructions
```

<div align="center">

**Built by Aditya Panwar · Build for Bharat · Inclusive Education**

*Practise anytime. Speak with confidence.*

</div>
