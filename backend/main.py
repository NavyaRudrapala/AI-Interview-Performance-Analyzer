from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import transcription
from routes import analysis          # NEW (Varsha)
from services.whisper_service import MODEL_NAME, get_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Loading Whisper model '{MODEL_NAME}'...")
    get_model()          # load once at startup so the first request is not slow
    print("Whisper model ready.")
    yield


app = FastAPI(title="AI Interview Performance Analyzer API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcription.router)
app.include_router(analysis.router, prefix="/api")   # NEW (Varsha)


@app.get("/api/health")
def health():
    return {"status": "ok"}
