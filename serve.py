"""Deployment entry point. The original app.py remains usable for local development."""
import os
from threading import BoundedSemaphore
from flask import g, jsonify, request
import app as ward
import patient_ai

app = ward.app
# Do not queue several CPU-heavy transcriptions on a single model instance.
slot = BoundedSemaphore(1)

@app.before_request
def limit_parallel_transcription():
    if request.path == '/transcribe' and request.method == 'POST':
        if not slot.acquire(blocking=False):
            return jsonify(error='The speech server is busy. Wait a moment and resume or use text.'), 503
        g.wardtalk_slot = True

@app.teardown_request
def release_transcription_slot(error=None):
    if getattr(g, 'wardtalk_slot', False):
        g.wardtalk_slot = False
        slot.release()

@app.after_request
def response_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Permissions-Policy'] = 'microphone=(self), camera=(), geolocation=()'
    if request.path in ('/', '/transcribe', '/patient-reply'):
        response.headers['Cache-Control'] = 'no-store'
    return response

@app.get('/healthz')
def health():
    return jsonify(status='ok', model_loaded=ward.model is not None)


@app.post('/patient-reply')
def patient_reply():
    if not patient_ai.enabled():
        return jsonify(mode='rules', reason='Local language model not enabled')
    if request.content_length is not None and request.content_length > 40000:
        return jsonify(error='History too large'), 413
    try:
        messages = patient_ai.messages_for(request.get_json(silent=True))
    except ValueError:
        return jsonify(error='Invalid conversation history'), 400
    if not patient_ai.SLOT.acquire(blocking=False):
        return jsonify(mode='rules', reason='Local model busy')
    try:
        return jsonify(mode='llm', reply=patient_ai.generate(messages))
    except Exception:
        # Never log conversation text or expose internal exceptions.
        return jsonify(mode='rules', reason='Local model unavailable')
    finally:
        patient_ai.SLOT.release()


def main():
    from waitress import serve
    if os.environ.get('WARDTALK_PREWARM', '1') == '1':
        from faster_whisper import WhisperModel
        print('Loading the WardTalk speech model...', flush=True)
        with ward.model_lock:
            ward.model = WhisperModel('base.en', device='cpu', compute_type='int8')
        print('Speech model ready.', flush=True)
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', '5050'))
    print(f'WardTalk listening on {host}:{port}', flush=True)
    serve(app, host=host, port=port, threads=4, max_request_body_size=5*1024*1024, channel_timeout=75)

if __name__ == '__main__':
    main()
