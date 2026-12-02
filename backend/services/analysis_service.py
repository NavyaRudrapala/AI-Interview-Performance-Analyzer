import re
from sentence_transformers import SentenceTransformer, util

# Load once at startup (slow to load, so we reuse it)
_model = SentenceTransformer("all-MiniLM-L6-v2")

FILLER_WORDS = [
    "um", "uh", "like", "you know", "basically",
    "actually", "literally", "i mean", "sort of", "kind of",
]

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "is", "are",
    "was", "were", "for", "with", "that", "this", "it", "as", "at", "by",
    "be", "i", "you", "we", "they", "my", "your", "have", "has", "had",
    "what", "how", "why", "do", "does", "did", "about", "from", "me",
}


def _clean_words(text):
    return re.findall(r"[a-z']+", text.lower())


def relevance_score(question, transcript):
    """Cosine similarity between question and answer, scaled to 0-100."""
    if not transcript.strip():
        return 0.0
    q_emb = _model.encode(question, convert_to_tensor=True)
    a_emb = _model.encode(transcript, convert_to_tensor=True)
    sim = float(util.cos_sim(q_emb, a_emb))
    return round(max(0.0, min(1.0, sim)) * 100, 1)


def keyword_coverage(keywords, transcript):
    """Percent of expected keywords found in the answer."""
    if not keywords:
        return {"coverage": 0.0, "found": [], "missing": []}
    text = transcript.lower()
    found = [k for k in keywords if k.lower() in text]
    missing = [k for k in keywords if k.lower() not in text]
    coverage = round(len(found) / len(keywords) * 100, 1)
    return {"coverage": coverage, "found": found, "missing": missing}


def words_per_minute(transcript, duration_seconds):
    if duration_seconds <= 0:
        return 0.0
    count = len(_clean_words(transcript))
    return round(count / (duration_seconds / 60), 1)


def detect_fillers(transcript):
    text = " " + " ".join(_clean_words(transcript)) + " "
    counts = {}
    for filler in FILLER_WORDS:
        n = text.count(" " + filler + " ")
        if n > 0:
            counts[filler] = n
    return {"total": sum(counts.values()), "breakdown": counts}


def detect_pauses(words, threshold=1.0):
    """A pause is a gap between two words longer than threshold seconds."""
    pauses = []
    for i in range(1, len(words)):
        gap = words[i]["start"] - words[i - 1]["end"]
        if gap >= threshold:
            pauses.append({
                "after_word": words[i - 1]["text"].strip(),
                "start": round(words[i - 1]["end"], 2),
                "duration": round(gap, 2),
            })
    total = round(sum(p["duration"] for p in pauses), 2)
    return {"count": len(pauses), "total_seconds": total, "pauses": pauses}


def build_feedback(relevance, coverage, wpm, fillers, pauses):
    tips = []
    if relevance < 40:
        tips.append("Your answer drifted from the question. Start by answering it directly.")
    elif relevance >= 70:
        tips.append("Your answer stayed on topic. Good job.")
    if coverage < 50:
        tips.append("Mention more of the key points the question expects.")
    if wpm < 110:
        tips.append("You spoke slowly. Aim for about 120 to 160 words per minute.")
    elif wpm > 170:
        tips.append("You spoke fast. Slow down so the interviewer can follow.")
    else:
        tips.append("Your speaking speed was good.")
    if fillers["total"] >= 5:
        tips.append("You used many filler words. Pause silently instead.")
    if pauses["count"] >= 3:
        tips.append("You paused often. Practise the answer to speak more smoothly.")
    return tips


def analyze(question, keywords, transcript, duration, words):
    rel = relevance_score(question, transcript)
    cov = keyword_coverage(keywords, transcript)
    wpm = words_per_minute(transcript, duration)
    fill = detect_fillers(transcript)
    pau = detect_pauses(words)
    return {
        "relevance_score": rel,
        "keyword_coverage": cov,
        "words_per_minute": wpm,
        "filler_words": fill,
        "pauses": pau,
        "feedback": build_feedback(rel, cov["coverage"], wpm, fill, pau),
    }
