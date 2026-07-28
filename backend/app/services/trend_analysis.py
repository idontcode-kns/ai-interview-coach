"""
Pulls a user's recent sessions and formats them into a compact summary
string the feedback agent can use as memory (kept short to save free-tier
tokens), plus structured data for the frontend's trend chart.
"""
from sqlalchemy.orm import Session as DBSession

from app.models.db_models import InterviewSession, ProsodyMetric, Feedback

RECENT_N = 3


def get_recent_summary(db: DBSession, user_id: int) -> str:
    rows = (
        db.query(InterviewSession, ProsodyMetric, Feedback)
        .join(ProsodyMetric, ProsodyMetric.session_id == InterviewSession.id)
        .join(Feedback, Feedback.session_id == InterviewSession.id)
        .filter(InterviewSession.user_id == user_id)
        .order_by(InterviewSession.created_at.desc())
        .limit(RECENT_N)
        .all()
    )
    if not rows:
        return ""

    lines = []
    for sess, prosody, fb in reversed(rows):  # oldest first, reads like a trend
        lines.append(
            f"- Session {sess.id}: clarity={fb.clarity_score}, pace={fb.pace_score}, "
            f"confidence={fb.confidence_score}, filler_rate={prosody.filler_rate_per_100_words}/100w, wpm={prosody.wpm}"
        )
    return "\n".join(lines)


def get_trend_series(db: DBSession, user_id: int) -> list[dict]:
    rows = (
        db.query(InterviewSession, ProsodyMetric, Feedback)
        .join(ProsodyMetric, ProsodyMetric.session_id == InterviewSession.id)
        .join(Feedback, Feedback.session_id == InterviewSession.id)
        .filter(InterviewSession.user_id == user_id)
        .order_by(InterviewSession.created_at.asc())
        .all()
    )
    return [
        {
            "session_id": sess.id,
            "created_at": sess.created_at.isoformat(),
            "clarity_score": fb.clarity_score,
            "pace_score": fb.pace_score,
            "confidence_score": fb.confidence_score,
            "filler_rate_per_100_words": prosody.filler_rate_per_100_words,
            "wpm": prosody.wpm,
        }
        for sess, prosody, fb in rows
    ]
