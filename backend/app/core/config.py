"""
Central config. Pulls from environment variables (.env file, gitignored)
so your Groq API key never gets committed to GitHub.
"""
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Free-tier LLM provider keys — get GROQ_API_KEY free at console.groq.com
    groq_api_key: str = ""
    gemini_api_key: str = ""  # fallback provider, free tier at aistudio.google.com

    # Whisper model size: "tiny", "base", "small" — base is the sweet spot
    # for CPU-only laptops (good accuracy, ~1x realtime on modern CPUs)
    whisper_model_size: str = "base"

    # Local SQLite file — zero setup, upgrade to Postgres later if needed
    database_url: str = "sqlite:///./interview_coach.db"

    # Max upload size in MB — keeps free-tier deploys safe from abuse
    max_audio_mb: int = 10

    class Config:
        env_file = Path(__file__).resolve().parents[2] / ".env"
        env_file_encoding = "utf-8"


settings = Settings()
