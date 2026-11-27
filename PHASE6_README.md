# WardTalk Phase 6 — interface and responsive layout

Extract this ZIP into your existing `D:\WardTalk` folder and replace matching files. Keep `app.py`, `.venv`, `requirements.txt`, `static/voice.js`, and `static/feedback.js` unchanged. No additional libraries or model downloads are needed. This update requires Phase 5.2 already installed.

The two application files in this update are `templates/index.html` and `static/phase6.css`. The original Phase 5.2 session JavaScript is unchanged byte for byte; a separate presentation script sets the patient avatar and ward and collapses microphone setup when recording starts. Reopen Microphone setup to choose a device or sensitivity while idle. The recording playback panel can be expanded. The session timer is sticky during scrolling. There are no external fonts or image downloads.

Start from the project folder: `.\.venv\Scripts\python.exe app.py` and open http://127.0.0.1:5050 in Chrome. Hard refresh (Ctrl+F5). The header must show Phase 6. Select a patient, skip preparation, select the correct microphone, then start hands-free practice. Verify automatic start and stop, manual controls, feedback and delete. To preview a narrow mobile viewport in Chrome, use F12 then Ctrl+Shift+M. Real Android microphone access requires a secure origin (HTTPS); a desktop loopback URL cannot be opened on a phone to reach the desktop server.

Tests: `node tests/voice.test.js`, `node tests/feedback.test.js`. The included updated `tests/voice_browser_test.py` requires Playwright and Chromium; it uses simulated microphone and speech synthesis events and checks horizontal overflow at 320, 360, 390, 768 and 1280 px. No physical microphone, Android device or real Whisper inference was tested as part of this UI update.
