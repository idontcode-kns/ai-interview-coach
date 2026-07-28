from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Text, JSON, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, default="default_user")
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("InterviewSession", back_populates="user")


class InterviewSession(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    question_prompt = Column(Text, nullable=True)
    audio_duration_sec = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="sessions")
    transcript = relationship("Transcript", back_populates="session", uselist=False)
    prosody = relationship("ProsodyMetric", back_populates="session", uselist=False)
    feedback = relationship("Feedback", back_populates="session", uselist=False)


class Transcript(Base):
    __tablename__ = "transcripts"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    raw_text = Column(Text)
    word_count = Column(Integer)

    session = relationship("InterviewSession", back_populates="transcript")


class ProsodyMetric(Base):
    __tablename__ = "prosody_metrics"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    wpm = Column(Float)
    filler_count = Column(Integer)
    filler_rate_per_100_words = Column(Float)
    avg_pause_ms = Column(Float)
    pause_count = Column(Integer)
    pitch_variance = Column(Float)
    volume_variance = Column(Float)

    session = relationship("InterviewSession", back_populates="prosody")


class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    clarity_score = Column(Integer)
    pace_score = Column(Integer)
    confidence_score = Column(Integer)
    structured_feedback = Column(JSON)
    llm_provider_used = Column(String)  # "groq" | "gemini" | "ollama" — useful for debugging + a talking point
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("InterviewSession", back_populates="feedback")
