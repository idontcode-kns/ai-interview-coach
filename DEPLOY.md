# Deploying to Render (free)


```
 Free-tier constraints — know these before demoing
- **512MB RAM / 0.1 CPU** on the free instance. `faster-whisper` with `WHISPER_MODEL_SIZE=base` should fit, but if you see out-of-memory errors in the Render logs, set `WHISPER_MODEL_SIZE=tiny` as an environment variable — smaller model, still usable, much lighter footprint.
- **Spins down after 15 minutes of inactivity**, ~1 minute cold start on the next request. Warm it up yourself a few minutes before any live demo.
- **750 free instance-hours/month**, pooled across all your free services in the workspace — plenty for a single portfolio project.
- Filesystem (and therefore your SQLite data) resets on redeploy/restart — fine for a demo; the honest upgrade path if asked is a persistent disk (paid) or migrating to Neon's free Postgres tier.

## Why not Hugging Face Spaces?
HF's own docs now state Docker Spaces require a paid plan (PRO for personal accounts); only Static Spaces remain free, and Static can't run a Python backend. If that changes back in the future, worth re-checking — but as of now, Render is the correct free path for this project.
