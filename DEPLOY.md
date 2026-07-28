# Deploying to Render (free)

Render builds your `Dockerfile` directly from a connected GitHub repo — no
special README frontmatter or SDK config needed (unlike Hugging Face Spaces,
where the Docker SDK now requires a paid plan — Static Spaces are the only
free option there as of mid-2026).

## 1. Push your code to GitHub first
Render deploys *from* GitHub, so this has to exist before you create the service.
```bash
git init                     # skip if already a repo
git add .
git commit -m "Initial commit: AI Interview Coach"
git remote add origin https://github.com/<your-username>/ai-interview-coach.git
git push -u origin main
```

## 2. Create the Render service
1. Sign up at render.com (no credit card required for the free path)
2. Dashboard → **New** → **Web Service**
3. Connect your GitHub account, select the `ai-interview-coach` repo
4. Render auto-detects the root `Dockerfile`
5. **Instance Type: Free**
6. Region: pick the one closest to you (lower latency for testing)

## 3. Add your API keys as environment variables
On the service's **Environment** tab → **Add Environment Variable**:
- `GROQ_API_KEY` = your real key
- `GEMINI_API_KEY` = your real key (optional, fallback)

These are injected at runtime only, never baked into the image or visible in git history.

## 4. Deploy
Click **Create Web Service**. Render builds the Dockerfile (frontend `npm install`/`npm run build`, then backend `pip install`) — first build takes a few minutes. You'll get a live URL like:
```
https://ai-interview-coach.onrender.com
```

## 5. Free-tier constraints — know these before demoing
- **512MB RAM / 0.1 CPU** on the free instance. `faster-whisper` with `WHISPER_MODEL_SIZE=base` should fit, but if you see out-of-memory errors in the Render logs, set `WHISPER_MODEL_SIZE=tiny` as an environment variable — smaller model, still usable, much lighter footprint.
- **Spins down after 15 minutes of inactivity**, ~1 minute cold start on the next request. Warm it up yourself a few minutes before any live demo.
- **750 free instance-hours/month**, pooled across all your free services in the workspace — plenty for a single portfolio project.
- Filesystem (and therefore your SQLite data) resets on redeploy/restart — fine for a demo; the honest upgrade path if asked is a persistent disk (paid) or migrating to Neon's free Postgres tier.

## Why not Hugging Face Spaces?
HF's own docs now state Docker Spaces require a paid plan (PRO for personal accounts); only Static Spaces remain free, and Static can't run a Python backend. If that changes back in the future, worth re-checking — but as of now, Render is the correct free path for this project.
