# Phase 8 deployment guide

## Publish to GitHub
Create an empty public repository named `WardTalk` at https://github.com/new (do not initialize a README). Extract this full release into a clean folder. From that folder:

```powershell
git init
git branch -M main
git add .gitignore .dockerignore .gcloudignore .github Dockerfile README.md DEPLOY.md requirements.txt app.py serve.py static templates tests PHASE6_README.md PHASE7_README.md
git diff --cached --stat
git status --short
git commit -m "Release WardTalk voice-first prototype"
git remote add origin https://github.com/YOUR_USERNAME/WardTalk.git
git push -u origin main
```
Replace YOUR_USERNAME with your GitHub username. Sign in using Git Credential Manager/browser as prompted. Never paste a token into a source file or remote URL. Confirm the GitHub repository is public and that .venv, caches, personal data, credentials and recordings are absent. If Git asks for identity, set `git config user.name` and `git config user.email` (use GitHub's no-reply email if preferred). If origin already exists, inspect `git remote -v` before changing it. If the destination is not empty, do not force push; use a fresh repository or reconcile its history.

## Option A: free temporary HTTPS demo (no Cloudflare account)
On Windows, use the existing WardTalk venv and install only the new server dependency:
```powershell
D:\WardTalk\.venv\Scripts\python.exe -m pip install waitress==3.0.2
D:\WardTalk\.venv\Scripts\python.exe serve.py
```
Run from the release folder. Confirm http://127.0.0.1:5050/healthz and a voice turn. Install cloudflared from https://developers.cloudflare.com/tunnel/downloads/ (Windows). If using the standalone executable, rename it to cloudflared.exe and run from its folder with `.\cloudflared.exe` instead of `cloudflared`. In another terminal:
```powershell
cloudflared tunnel --url http://127.0.0.1:5050
```
Open the HTTPS URL printed by the tool directly in Android Chrome. Allow microphone access. This is a temporary public URL; both terminal processes and your laptop/internet must stay running. It changes on restart and is not a dependable judging link. Stop the tunnel with Ctrl+C after testing. Never send genuine patient data. This route is for short testing, not production.

## Option B: independently hosted HTTPS URL (Google Cloud Run)
Cloud Run requires a Google Cloud account/project with billing enabled. Compute has a free allowance, but builds, storage, network and usage can cost money. Set budget alerts (not hard caps), and do not deploy if you cannot accept potential charges. A single 2-vCPU, 4-GiB instance is a conservative starting allocation; actual performance is not yet benchmarked. The app itself requires no secret keys.

1. Open https://console.cloud.google.com/ and create/select a billing-enabled project. Start Cloud Shell. Ensure your user has permission to enable APIs, build/deploy and allow public invocation.
2. Set the project ID (not project name), then clone the public GitHub repository:
```bash
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
git clone https://github.com/YOUR_USERNAME/WardTalk.git
cd WardTalk
```
3. Deploy using the Dockerfile:
```bash
gcloud run deploy wardtalk --source . --region asia-south1 --port 8080 --cpu 2 --memory 4Gi --concurrency 1 --min-instances 0 --max-instances 1 --timeout 60 --allow-unauthenticated
```
Accept required API/Artifact Registry creation prompts if appropriate. The first build downloads the model. Cloud Run terminates HTTPS at the platform; the container listens on `0.0.0.0:$PORT`. The service URL is printed on success. If organization policy disallows public access or build permissions are missing, follow the error's IAM guidance; do not create/download service account keys.
4. Visit the service URL plus `/healthz`. Expect status `ok` and `model_loaded: true`. Test the root URL directly on a phone, not inside an iframe. Verify actual speech, patient reply, feedback and deletion. Cold starts and the client's 45-second transcription timeout may be noticeable; wake the service shortly before the demo.
5. After evaluation, delete the service if no longer needed (`gcloud run services delete wardtalk --region asia-south1`), review/delete unused Artifact Registry images and build artifacts, and check billing. Public exposure can attract abusive requests; the single-instance cap is not a spending cap. Do not use this prototype for sensitive data.

References: https://docs.cloud.google.com/run/docs/deploying-source-code ; https://cloud.google.com/run/pricing ; https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/ ; https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github

## Judge-ready release checklist
- Public repository opens in a signed-out browser, contains Dockerfile and requirements, and CI checks pass.
- Fresh Docker build and run work without keys; verify a real speech turn.
- Hosted link opens over HTTPS on Android Chrome (optional for hackathon). Test a full conversation and fallback. Do not submit an expired quick tunnel URL.
- No real patient data or secrets in Git; pitch accurately describes adaptive rules and AI transcription, recognition uncertainty and pending clinical review.
- PDF pitch and public/unlisted demo <=3 min are Phase 9. Submit only once after checking all fields.
