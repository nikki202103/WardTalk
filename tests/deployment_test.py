"""Deployment wrapper checks; uses fake speech model, no network/model download."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from io import BytesIO
import serve
from backend_metadata_test import FakeModel

client = serve.app.test_client()
serve.ward.model = FakeModel()
assert client.get('/healthz').json == {'status': 'ok', 'model_loaded': True}
page = client.get('/')
assert page.status_code == 200 and b'Phase 8' in page.data
assert page.headers['Cache-Control'] == 'no-store'
assert page.headers['Permissions-Policy'].startswith('microphone=(self)')
for f in ('voice.js', 'feedback.js', 'phase6.css'):
    assert client.get('/static/'+f).status_code == 200
assert serve.slot.acquire(blocking=False)
try:
    assert client.post('/transcribe').status_code == 503
finally:
    serve.slot.release()
assert client.post('/transcribe').status_code == 400
for _ in range(2):
    response = client.post('/transcribe', data={'audio':(BytesIO(b'fake audio'),'test.webm')})
    assert response.status_code == 200 and response.json['text'] == 'hello'
    assert response.headers['Cache-Control'] == 'no-store'
print('PASS: release route, assets, health, no-store, busy response, semaphore release and transcription compatibility (fake model).')
