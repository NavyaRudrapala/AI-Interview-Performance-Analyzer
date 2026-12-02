from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import FeedbackReport, InterviewSession, Question, User
from routes.auth import get_current_user
from routes.transcription import transcribe      # Navya's endpoint function (reused as-is)
from services.analysis_service import analyze    # Varsha's analysis function (reused as-is)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


def _error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"error_code": code, "message": message})


def _report_to_dict(report: FeedbackReport) -> dict:
    """Same shape as Varsha's analyze() output, so the frontend reads one format."""
    return {
        "relevance_score": report.relevance_score,
        "keyword_coverage": {
            "coverage": report.keyword_coverage,
            "found": report.keywords_found or [],
            "missing": report.keywords_missing or [],
        },
        "words_per_minute": report.words_per_minute,
        "filler_words": {
            "total": report.filler_count,
            "breakdown": report.filler_breakdown or {},
        },
        "pauses": {
            "count": report.pause_count,
            "total_seconds": report.pause_total_seconds,
            "pauses": report.pauses or [],
        },
        "feedback": report.feedback or [],
    }


def _session_to_dict(s: InterviewSession) -> dict:
    return {
        "id": s.id,
        "created_at": s.created_at.isoformat() + "Z",   # Z = UTC, so the browser converts correctly
        "question": {"id": s.question.id, "text": s.question.text, "category": s.question.category},
        "transcript": s.transcript,
        "duration": s.duration,
        "report": _report_to_dict(s.report) if s.report else None,
    }


@router.post("")
def create_session(
    question_id: int = Form(...),
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Full pipeline: audio -> Whisper transcript -> analysis -> save -> return report."""
    question = db.get(Question, question_id)
    if question is None:
        raise _error(404, "QUESTION_NOT_FOUND", "That question does not exist.")

    # 1. Transcription (raises HTTPException with a clear error code if audio is bad)
    trans = transcribe(audio)

    # 2. Analysis. Use word-level timestamps for pauses; fall back to segments if missing.
    timestamps = trans.get("words") or trans.get("segments") or []
    try:
        result = analyze(
            question.text,
            question.keywords or [],
            trans["transcript"],
            trans["duration"],
            timestamps,
        )
    except Exception as exc:
        raise _error(500, "ANALYSIS_FAILED", f"Analysis failed: {exc}")

    # 3. Save the session and its report, linked to the logged-in user
    session = InterviewSession(
        user_id=user.id,
        question_id=question.id,
        transcript=trans["transcript"],
        duration=trans["duration"],
    )
    session.report = FeedbackReport(
        relevance_score=result["relevance_score"],
        keyword_coverage=result["keyword_coverage"]["coverage"],
        keywords_found=result["keyword_coverage"]["found"],
        keywords_missing=result["keyword_coverage"]["missing"],
        words_per_minute=result["words_per_minute"],
        filler_count=result["filler_words"]["total"],
        filler_breakdown=result["filler_words"]["breakdown"],
        pause_count=result["pauses"]["count"],
        pause_total_seconds=result["pauses"]["total_seconds"],
        pauses=result["pauses"]["pauses"],
        feedback=result["feedback"],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return _session_to_dict(session)


@router.get("")
def list_sessions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Practice history for the logged-in user, newest first."""
    sessions = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
    return [_session_to_dict(s) for s in sessions]


@router.get("/{session_id}")
def get_session(session_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.get(InterviewSession, session_id)
    # Same error whether it doesn't exist or belongs to someone else
    if session is None or session.user_id != user.id:
        raise _error(404, "SESSION_NOT_FOUND", "Session not found.")
    return _session_to_dict(session)


@router.delete("/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.get(InterviewSession, session_id)
    if session is None or session.user_id != user.id:
        raise _error(404, "SESSION_NOT_FOUND", "Session not found.")
    db.delete(session)
    db.commit()
    return {"deleted": session_id}
