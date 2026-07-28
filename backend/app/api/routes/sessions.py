"""
The orchestration layer: upload audio -> transcribe -> analyze prosody ->
detect fillers -> generate feedback -> persist -> return. This route is
intentionally "thin" — it just calls the service functions in order and
handles persistence; all real logic lives in app/services/.
"""
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Request
from sqlalchemy.orm import Session as DBSession

from app.core.config import settings
from app.db.database import get_db
from app.models.db_models import User, InterviewSession, Transcript, ProsodyMetric, Feedback
from app.models.schemas import SessionCreate, FeedbackResponse
from app.services.transcription import transcribe
from app.services.prosody import analyze_prosody
from app.services.filler_detector import count_filler_words
from app.services.feedback_agent import run_feedback_agent
from app.services.trend_analysis import get_recent_summary

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("")
def create_session(payload: SessionCreate, db: DBSession = Depends(get_db)):
    user = db.get(User, payload.user_id)
    if not user:
        user = User(id=payload.user_id, name="default_user")
        db.add(user)
        db.commit()

    session = InterviewSession(user_id=payload.user_id, question_prompt=payload.question_prompt)
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": session.id}


@router.post("/{session_id}/audio", response_model=FeedbackResponse)
async def upload_audio(session_id: int, request: Request, file: UploadFile = File(...), db: DBSession = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.max_audio_mb:
        raise HTTPException(413, f"Audio exceeds {settings.max_audio_mb}MB limit")

    # Save to a temp file — faster-whisper needs a file path, not raw bytes
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename or "audio.wav").suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        whisper_model = request.app.state.whisper_model
        transcript = transcribe(whisper_model, tmp_path)
        prosody = analyze_prosody(tmp_path, transcript)
        filler = count_filler_words(transcript["text"])
        recent_summary = get_recent_summary(db, session.user_id)

        agent_out = run_feedback_agent(transcript["text"], prosody, filler, recent_summary)
        feedback_json = agent_out["feedback"]

        session.audio_duration_sec = transcript["duration_sec"]
        db.add(Transcript(session_id=session.id, raw_text=transcript["text"], word_count=transcript["word_count"]))
        db.add(ProsodyMetric(
            session_id=session.id, wpm=prosody["wpm"], filler_count=filler["filler_count"],
            filler_rate_per_100_words=filler["filler_rate_per_100_words"],
            avg_pause_ms=prosody["avg_pause_ms"], pause_count=prosody["pause_count"],
            pitch_variance=prosody["pitch_variance"], volume_variance=prosody["volume_variance"],
        ))
        db.add(Feedback(
            session_id=session.id,
            clarity_score=feedback_json.get("clarity_score", 0),
            pace_score=feedback_json.get("pace_score", 0),
            confidence_score=feedback_json.get("confidence_score", 0),
            structured_feedback=feedback_json,
            llm_provider_used=agent_out["provider_used"],
        ))
        db.commit()

        return FeedbackResponse(
            session_id=session.id,
            clarity_score=feedback_json.get("clarity_score", 0),
            pace_score=feedback_json.get("pace_score", 0),
            confidence_score=feedback_json.get("confidence_score", 0),
            structured_feedback=feedback_json,
            llm_provider_used=agent_out["provider_used"],
            prosody={**prosody, **filler},
        )
    finally:
        Path(tmp_path).unlink(missing_ok=True)  # never leave audio on disk longer than needed
