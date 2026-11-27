FROM python:3.11-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 \
    HOST=0.0.0.0 PORT=8080 WARDTALK_PREWARM=1 \
    HF_HOME=/home/wardtalk/.cache/huggingface HF_HUB_DISABLE_TELEMETRY=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 wardtalk
COPY requirements.txt .
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt
COPY app.py serve.py patient_ai.py ./
COPY static/ static/
COPY templates/ templates/
USER wardtalk
# Fetch the public model at build time, not on the first judge's request.
RUN python -c "from faster_whisper.utils import download_model; print(download_model('base.en'))"
ENV HF_HUB_OFFLINE=1
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:'+__import__('os').environ['PORT']+'/healthz', timeout=3).close()"
CMD ["python", "serve.py"]
