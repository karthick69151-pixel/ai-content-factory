# Professional AI Content Factory

An AI-powered content factory for producing short-form social videos (Instagram Reels & YouTube Shorts) with a safety-first workflow: **research ? verify ? script ? translate ? produce ? QC ? human approval ? publish ? analytics**.

> **Safety rules (enforced by design):** never publish without explicit human approval, never invent facts/statistics, never store social passwords (OAuth only), never overwrite original videos, and require renewed approval if approved content changes.

## What’s included

- **Backend:** FastAPI + SQLAlchemy (SQLite by default) with 10 agent endpoints (research, verification, script, translation, video, audio, quality, approval, publishing, analytics) and project/task persistence.
- **Frontend:** React + Vite dashboard (Overview, Research, Script Studio, Translation Studio, Approval Centre, Publishing, Analytics, Settings, Project Detail).
- **AI provider layer:** Gemini REST via `urllib` (no SDK required) with timeout, retries, circuit breaker, and placeholder fallback when keys/rate limits fail.
- **Deployment:** Dockerfiles + `docker-compose.yml` + `render.yaml`.

## Quick start (local)

### 1) Backend
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then edit .env (set GOOGLE_API_KEY etc.)
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```
- App: http://localhost:5173
- Dev proxy forwards API routes to `http://localhost:8000` (see `frontend/vite.config.js`).

## Configuration

Copy `.env.example` to `.env`. Key settings:

- `GOOGLE_API_KEY` / `OPENROUTER_API_KEY` / `OPENAI_API_KEY` – AI provider keys (missing/invalid keys fall back to placeholder mode).
- `DEFAULT_AI_PROVIDER` / `GEMINI_MODEL` – provider + model selection.
- `DATABASE_URL` – defaults to local SQLite `data/content_factory.db`.
- `SECRET_KEY` – set a real secret for production.
- `ALLOWED_ORIGINS` – comma-separated CORS origins for the frontend.
- `NEVER_PUBLISH_WITHOUT_APPROVAL`, `NEVER_OVERWRITE_ORIGINALS`, `REQUIRE_APPROVAL_RENEWAL` – safety flags (keep `true`).

Frontend build-time API base:
- `VITE_API_BASE` (optional). Leave empty when using the dev proxy or same-origin reverse proxy; set to your backend URL for split deployments.

## Docker (local/prod-like)

```bash
docker compose up --build
```
- Frontend: http://localhost:5173
- Backend: http://localhost:8000

`docker-compose.yml` reads `.env` and mounts `./data` for persistence.

## Deploy (Render)

`render.yaml` includes a Docker web service for the backend and a static site for the frontend.
- Set backend env vars: `GOOGLE_API_KEY` (and/or other provider keys), `SECRET_KEY`, `ALLOWED_ORIGINS` (your frontend URL).
- Set frontend env var: `VITE_API_BASE` to the backend URL (e.g. `https://your-backend.onrender.com`).
- The frontend includes an SPA rewrite to `index.html`.

## Tests

```bash
python -m unittest discover -s tests -v
python test_runner.py
python tests/test_full_pipeline.py
```

Frontend build:
```bash
cd frontend
npm run build
```

## Notes / limitations

- **FFmpeg** is required for real video/audio processing; without it the video/audio agents produce placeholder outputs (the app still runs).
- Real AI calls depend on valid provider keys and quota; the system falls back to deterministic placeholders on timeout/rate-limit.
- Publishing uses OAuth tokens only (no passwords). Real platform posting requires configured OAuth credentials/tokens.
- `data/content_factory.db` is local dev data (gitignored). Do not commit `.env` or secrets.