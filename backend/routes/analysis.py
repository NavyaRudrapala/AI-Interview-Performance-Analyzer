from typing import List
from fastapi import APIRouter
from pydantic import BaseModel
from services.analysis_service import analyze

router = APIRouter()


class WordItem(BaseModel):
    start: float
    end: float
    text: str


class AnalysisRequest(BaseModel):
    question: str
    keywords: List[str] = []
    transcript: str
    duration: float
    words: List[WordItem] = []


@router.post("/analyze")
def analyze_answer(req: AnalysisRequest):
    words = [w.dict() for w in req.words]
    return analyze(req.question, req.keywords, req.transcript, req.duration, words)
