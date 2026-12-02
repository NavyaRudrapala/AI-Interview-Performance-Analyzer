from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)          # e.g. "Java", "HR", "Python"
    keywords = Column(JSON, nullable=False, default=list)  # expected concepts, used for keyword coverage

    sessions = relationship("InterviewSession", back_populates="question")


class InterviewSession(Base):
    """One practice attempt: one user answering one question."""
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    transcript = Column(Text, nullable=False)
    duration = Column(Float, nullable=False)               # seconds
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="sessions")
    question = relationship("Question", back_populates="sessions")
    report = relationship("FeedbackReport", back_populates="session", uselist=False,
                          cascade="all, delete-orphan")


class FeedbackReport(Base):
    """The measured results for one session (one-to-one with InterviewSession)."""
    __tablename__ = "feedback_reports"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), unique=True, nullable=False)

    relevance_score = Column(Float, nullable=False)        # 0-100, semantic similarity
    keyword_coverage = Column(Float, nullable=False)       # 0-100, % of expected keywords found
    keywords_found = Column(JSON, default=list)
    keywords_missing = Column(JSON, default=list)
    words_per_minute = Column(Float, nullable=False)
    filler_count = Column(Integer, nullable=False)
    filler_breakdown = Column(JSON, default=dict)          # {"um": 2, "like": 1}
    pause_count = Column(Integer, nullable=False)
    pause_total_seconds = Column(Float, nullable=False)
    pauses = Column(JSON, default=list)                    # list of {after_word, start, duration}
    feedback = Column(JSON, default=list)                  # list of suggestion strings

    session = relationship("InterviewSession", back_populates="report")
