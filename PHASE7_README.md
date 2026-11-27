# WardTalk Phase 7 — reliability and release checks

## Install (requires working Phase 6)
Stop the server with Ctrl+C. Extract the update into D:\WardTalk, merging folders and replacing templates/index.html. Keep the existing .venv, app.py, requirements.txt, static files and other tests. No additional runtime packages are required. The ZIP includes only the new/changed files. The Phase 6 CSS, Phase 5.2 voice detector, Phase 4 feedback engine and Python backend are byte-for-byte unchanged.

Start with `.\.venv\Scripts\python.exe app.py` in PowerShell. Open http://127.0.0.1:5050 and hard refresh (Ctrl+F5). Header: Phase 7.

## Changes
- Microphone setup and capture permission requests recover after 20 seconds; a microphone returned by an expired request is released. A denied microphone can use text instead.
- A missing MediaRecorder stop event recovers after five seconds instead of leaving the interface stuck.
- A transcription request that times out after 45 seconds releases the interface; responses from obsolete requests are ignored. Unexpected/non-JSON server replies have actionable errors; a 413 asks for a shorter recording.
- On an offline event or when the tab becomes hidden, capture and playback are stopped, pending requests invalidated and completed turns retained. Resume explicitly when ready. A browser online event is not proof the transcription server is reachable. The five-minute wall-clock timer continues, including while paused. No unfinished response is guaranteed to be retained.
- Returning via the browser back/forward cache ends an interrupted practice rather than restarting the mic unexpectedly.
- Privacy notice: use fictional patient information only. Transcripts are in browser-tab memory, not persistent storage; refreshing or closing the page loses them. Audio is sent to the Python server; the application does not intentionally save audio files.

## Automated tests
From the root, if Node.js is installed:
```
node tests/voice.test.js
node tests/feedback.test.js
```
With the existing Python environment:
```
.\.venv\Scripts\python.exe tests/backend_metadata_test.py
```
For optional browser developer tests (not runtime dependencies):
```
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/voice_browser_test.py
.\.venv\Scripts\python.exe tests/reliability_browser_test.py
```
Set CHROMIUM_PATH if using an existing Chromium executable. Both browser scripts mock microphone, speech playback and transcription; fault-test watchdog durations are shortened. Voice and feedback unit suites and both browser suites passed in the build environment. Backend route tests could not run there because Flask is absent. Real hardware, model inference and a full five-minute session are not independently verified there.

## Manual release gate
1. Complete all three scenarios with spoken English and review feedback against the required points. Use fictional data only; test paraphrasing and a deliberately missed point.
2. Verify two or more hands-free turns, quiet speech and a noisy room; use Finish my turn if automatic detection is unreliable. Check manual and text modes.
3. Block microphone permission, confirm useful guidance, re-enable permission and resume. Verify correct physical microphone.
4. With an active turn, switch tabs; verify capture stops and completed turns remain. Return and resume explicitly.
5. Stop Flask while on a live session, finish a spoken turn, verify the server error or timeout and text fallback. Restart Flask and resume; do not refresh the tab if preserving the conversation. This tests server reachability, not just browser offline status.
6. Complete one full five-minute session. Confirm timer reaches zero, audio stops, and completed turns appear in feedback. Test End early and Delete conversation as well.
7. Check 320–390 px layout in Chrome device emulation. Actual Android microphone and speech playback must be verified on an HTTPS deployment in Phase 8; a desktop loopback URL is not reachable from a phone.
8. Before submission: review fictional clinical scenarios with a nurse or OET trainer if possible, record actual pilot outcomes without claiming OET pass improvements, verify no secret keys or personal transcripts enter Git, and test a fresh installation. Deployment, Docker, and fresh installation verification remain Phase 8 tasks.

Known limits: deterministic patient dialogue rather than a generative LLM; audio-energy detector can be affected by continuous loud noise; feedback is a concept-matching estimate, not a clinical/official OET assessment; no overall grade; CPU transcription may take time. Word probabilities are recognition uncertainty, not pronunciation scores. No reliable language-switch detection is claimed. These limits must be represented honestly in the demo and pitch.
