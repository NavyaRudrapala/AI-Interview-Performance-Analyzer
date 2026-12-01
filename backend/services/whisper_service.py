import os
import threading

import whisper
from whisper.audio import SAMPLE_RATE, load_audio

# tiny = fastest, base = good default for laptops, small = more accurate but slower
MODEL_NAME = os.getenv("WHISPER_MODEL", "base")
MIN_DURATION_SECONDS = 1.0

# Segments that Whisper itself thinks are silence/noise are dropped
NO_SPEECH_THRESHOLD = 0.6
LOGPROB_THRESHOLD = -1.0

# Whisper tends to delete "um/uh" from transcripts. A prompt containing
# disfluencies nudges it to keep them (not guaranteed). Varsha needs these.
FILLER_PROMPT = "Umm, let me think, like, hmm... okay, so, uh, you know, I think it is like this."

_model = None
_model_lock = threading.Lock()


class AudioDecodeError(Exception):
    """File could not be read as audio."""


class EmptyAudioError(Exception):
    """Audio is silent or too short."""


class TranscriptionError(Exception):
    """Whisper failed while transcribing."""


def get_model():
    """Load the Whisper model once and reuse it (loading is slow)."""
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = whisper.load_model(MODEL_NAME)
    return _model


def transcribe_audio(file_path: str) -> dict:
    """Transcribe an audio file and return transcript, duration and timestamps."""
    # 1. Decode the file with ffmpeg (also validates that it is real audio)
    try:
        audio = load_audio(file_path)
    except Exception as exc:
        raise AudioDecodeError("Could not read the file as audio.") from exc

    duration = round(len(audio) / SAMPLE_RATE, 2)
    if duration < MIN_DURATION_SECONDS:
        raise EmptyAudioError("Recording is too short.")

    # 2. Run Whisper
    try:
        result = get_model().transcribe(
            audio,
            language="en",                 # use None for auto-detect
            fp16=False,                    # fp16 only works on GPU
            word_timestamps=True,          # gives precise word times for pause detection
            initial_prompt=FILLER_PROMPT,
            condition_on_previous_text=False,
        )
    except Exception as exc:
        raise TranscriptionError(f"Whisper failed: {exc}") from exc

    # 3. Clean the output into our agreed format
    segments, words = [], []
    for seg in result["segments"]:
        text = seg["text"].strip()
        if not text:
            continue
        if seg["no_speech_prob"] > NO_SPEECH_THRESHOLD and seg["avg_logprob"] < LOGPROB_THRESHOLD:
            continue
        segments.append({
            "start": round(seg["start"], 2),
            "end": round(seg["end"], 2),
            "text": text,
        })
        for w in seg.get("words", []):
            words.append({
                "start": round(w["start"], 2),
                "end": round(w["end"], 2),
                "text": w["word"].strip(),
            })

    transcript = " ".join(s["text"] for s in segments).strip()

    return {
        "transcript": transcript,
        "duration": duration,
        "segments": segments,
        "words": words,
        "language": result.get("language", "en"),
        "model": MODEL_NAME,
    }