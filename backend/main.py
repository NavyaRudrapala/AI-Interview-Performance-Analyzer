from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import models  # noqa: F401  (imported so the tables are registered)
from database.db import Base, SessionLocal, engine
from database.seed import seed_questions
from routes import analysis, auth, questions, sessions, transcription
from services.whisper_service import MODEL_NAME, get_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables and add starter questions (only the first time)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_questions(db)
    finally:
        db.close()

    print(f"Loading Whisper model '{MODEL_NAME}'...")
    get_model()          # load once at startup so the first request is not slow
    print("Whisper model ready.")
    yield


app = FastAPI(title="AI Interview Performance Analyzer API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", "http://127.0.0.1:5173",   # Vite (React) dev server
        "http://localhost:3000", "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcription.router)
app.include_router(analysis.router, prefix="/api")
app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(sessions.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
