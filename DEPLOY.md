# Deploying to Render (free)


```
 Free-tier constraints — know these before demoing
- **512MB RAM / 0.1 CPU** on the free instance. `faster-whisper` with `WHISPER_MODEL_SIZE=base` should fit, but if you see out-of-memory errors in the Render logs, set `WHISPER_MODEL_SIZE=tiny` as an environment variable — smaller model, still usable, much lighter footprint.
- **Spins down after 15 minutes of inactivity**, ~1 minute cold start on the next request. Warm it up yourself a few minutes before any live demo.
- **750 free instance-hours/month**, pooled across all your free services in the workspace — plenty for a single portfolio project.
- Filesystem (and therefore your SQLite data) resets on redeploy/restart — fine for a demo; the honest upgrade path if asked is a persistent disk (paid) or migrating to Neon's free Postgres tier.

## Why not Hugging Face Spaces?
HF's own docs now state Docker Spaces require a paid plan (PRO for personal accounts); only Static Spaces remain free, and Static can't run a Python backend. If that changes back in the future, worth re-checking — but as of now, Render is the correct free path for this project.

## Known Limitations

**Intermittent audio analysis failures on free-tier hosting.** This app runs on Render's free instance (512MB RAM, 0.1 shared vCPU) to keep the entire project at $0 hosting cost — a deliberate constraint, not an oversight. Under that ceiling, longer or noisier recordings occasionally exceed available memory/CPU mid-request and fail, while shorter ones succeed reliably.

This is a known and accepted tradeoff of the free-tier deployment, not a bug in the transcription/analysis pipeline itself — the same code runs reliably without this constraint locally or on a paid instance with more headroom.

**Production fix (not applied here, to preserve the $0 constraint):** move to a paid instance tier (2GB+ RAM) or add a task queue (Celery + Redis) so audio processing runs asynchronously instead of within the request/response cycle — the latter is the correct pattern at any real scale regardless of hosting tier, and is noted as a scaling consideration in [`Phase 4 architecture`](#) as well.
