"""
Entry point. The one important design decision here: the Whisper model
loads ONCE at startup and is stashed on app.state — never re-loaded per
request. Loading it per-request would add several seconds to every
single API call, which would make the app unusable on modest hardware.
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from faster_whisper import WhisperModel

from app.core.config import settings
from app.db.database import init_db
from app.api.routes import sessions, trends


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: load the model once, create tables if they don't exist
    print(f"Loading faster-whisper '{settings.whisper_model_size}' model...")
    app.state.whisper_model = WhisperModel(
        settings.whisper_model_size,
        device="cpu",
        compute_type="int8",  # quantized -> lower RAM, faster on CPU
    )
    init_db()
    print("Model loaded, DB ready.")
    yield
    # Shutdown: nothing to clean up yet


app = FastAPI(title="AI Interview Coach", lifespan=lifespan)

# Permissive CORS for local dev / demo — tighten origins before any public deploy
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

app.include_router(sessions.router)
app.include_router(trends.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "whisper_model": settings.whisper_model_size}


# Serve the built React frontend if present (only true inside the Docker image —
# the Dockerfile builds the frontend and copies dist/ here). Registered LAST so
# the API routes above take priority; StaticFiles(html=True) falls back to
# index.html for any unmatched path, which is what client-side routing needs.
_static_dir = Path(__file__).parent / "static"
if _static_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(_static_dir), html=True), name="static")
