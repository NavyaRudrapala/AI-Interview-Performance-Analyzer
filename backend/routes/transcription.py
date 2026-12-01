import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from services.whisper_service import (
    AudioDecodeError,
    EmptyAudioError,
    TranscriptionError,
    transcribe_audio,
)

router = APIRouter(prefix="/api", tags=["transcription"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".webm", ".ogg", ".mp4", ".flac"}
MAX_FILE_SIZE_MB = 25
CHUNK_SIZE = 1024 * 1024  # read 1 MB at a time


class Segment(BaseModel):
    start: float
    end: float
    text: str


class TranscriptionResponse(BaseModel):
    transcript: str
    duration: float
    segments: List[Segment]
    words: List[Segment] = []
    language: str = "en"
    model: str = ""


def api_error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"error_code": code, "message": message})


@router.post("/transcribe", response_model=TranscriptionResponse)
def transcribe(audio: UploadFile = File(...)):
    # 1. Check the file extension
    ext = Path(audio.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise api_error(
            400, "UNSUPPORTED_FORMAT",
            f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    temp_path = UPLOAD_DIR / f"{uuid.uuid4().hex}{ext}"
    size = 0

    try:
        # 2. Save the upload to disk, enforcing the size limit
        with open(temp_path, "wb") as buffer:
            while chunk := audio.file.read(CHUNK_SIZE):
                size += len(chunk)
                if size > MAX_FILE_SIZE_MB * 1024 * 1024:
                    raise api_error(413, "FILE_TOO_LARGE", f"File exceeds {MAX_FILE_SIZE_MB} MB.")
                buffer.write(chunk)

        if size == 0:
            raise api_error(400, "EMPTY_FILE", "The uploaded file is empty.")

        # 3. Transcribe
        try:
            result = transcribe_audio(str(temp_path))
        except AudioDecodeError:
            raise api_error(400, "INVALID_AUDIO", "The file is not valid audio or is corrupted.")
        except EmptyAudioError:
            raise api_error(400, "AUDIO_TOO_SHORT", "The recording is too short. Please speak for longer.")
        except TranscriptionError as exc:
            raise api_error(500, "TRANSCRIPTION_FAILED", str(exc))

        if not result["transcript"]:
            raise api_error(422, "NO_SPEECH_DETECTED", "No speech was detected in the recording.")

        return result
    finally:
        # 4. Always delete the temporary audio file
        temp_path.unlink(missing_ok=True)