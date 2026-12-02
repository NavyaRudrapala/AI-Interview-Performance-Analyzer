from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import Question

router = APIRouter(prefix="/api", tags=["questions"])


@router.get("/questions")
def list_questions(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Question)
    if category:
        query = query.filter(Question.category == category)
    return [
        {"id": q.id, "text": q.text, "category": q.category}
        for q in query.order_by(Question.id).all()
    ]
