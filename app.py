from io import BytesIO
from math import isfinite
from threading import Lock
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
model = None
model_lock = Lock()

@app.get('/')
def home():
    return render_template('index.html')


def finite_number(value):
    try:
        number = float(value)
        return number if isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def feedback_metadata(segments):
    """Return optional recognition data, not a pronunciation assessment."""
    words, intervals = [], []
    for segment in segments:
        start, end = finite_number(segment.start), finite_number(segment.end)
        if segment.text.strip() and start is not None and end is not None and 0 <= start < end:
            intervals.append((start, end))
        for word in getattr(segment, 'words', None) or []:
            probability = finite_number(word.probability)
            words.append({'word': word.word, 'probability': probability if probability is not None and 0 <= probability <= 1 else None})
    # Merge overlaps so a recognised segment is never counted twice.
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return {'words': words, 'speechSeconds': round(sum(end-start for start,end in merged), 3) if merged else None}


@app.post('/transcribe')
def transcribe():
    global model
    audio = request.files.get('audio')
    if audio is None:
        return jsonify(error='No audio received.'), 400
    data = audio.read()
    if not data:
        return jsonify(error='Recording is empty.'), 400
    try:
        with model_lock:
            if model is None:
                from faster_whisper import WhisperModel
                model = WhisperModel('base.en', device='cpu', compute_type='int8')
            options = dict(language='en', beam_size=3, vad_filter=True, condition_on_previous_text=False)
            try:
                segments, _ = model.transcribe(BytesIO(data), **options, word_timestamps=True)
                segments = list(segments)
            except Exception:
                # If optional word alignment fails, retry the original Phase 3 path.
                app.logger.warning('Word alignment failed; retrying basic transcription.', exc_info=True)
                segments, _ = model.transcribe(BytesIO(data), **options)
                segments = list(segments)
            text = ' '.join(s.text.strip() for s in segments).strip()
            try:
                metadata = feedback_metadata(segments)
            except Exception:
                app.logger.warning('Feedback metadata unavailable.', exc_info=True)
                metadata = {'words': [], 'speechSeconds': None}
        return jsonify(text=text, **metadata)
    except Exception as exc:
        app.logger.exception('Transcription failed')
        return jsonify(error=f'Transcription failed: {type(exc).__name__}. Check the Python terminal.'), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5050, debug=False)
