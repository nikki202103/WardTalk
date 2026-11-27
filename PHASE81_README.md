# Phase 8.1 — Patient conversation upgrade
Extract into the existing release folder (D:\WardTalkRealease). Stop the server first. Keep your existing Python virtual environment. No new Python packages needed. See README.md for local Ollama opt-in. Always launch serve.py, not app.py, for the /patient-reply and /healthz routes.

Default mode remains rules: unrelated answers request clarification; obvious risky samples trigger doubt; generic automatic agreement removed. It is not a clinical validator. Optional generative mode uses recent conversation history and the assigned fictional patient persona. It may be slow or generate unsuitable responses; actual inference and clinical review are pending. Public Docker image does not include Ollama, and no cloud API is called. See the patient mode status to distinguish generated replies from fallback.

Health: open http://127.0.0.1:5050/healthz in Chrome or use Invoke-RestMethod in a second terminal. If serve.py exits immediately, check $LASTEXITCODE and Test-NetConnection 127.0.0.1 -Port 5050 before continuing.

Tests run: JS syntax, voice/feedback units, off-topic/risky fallback samples, mocked Ollama request, Python syntax, existing simulated browser voice regression. Actual Ollama inference, Flask route execution and physical audio remain untested here.
