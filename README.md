# AI-Based Interview Performance Analyzer

Major Project (9E888), Batch E8 · Department of Computer Science and Engineering, Sreenidhi Institute of Science and Technology

A web application that helps students practice interviews. The student speaks an answer to an interview question, and the system gives objective feedback built only on measurable parameters. It does not assign a subjective confidence score.

## What is measured

- **Answer relevance**: semantic similarity between the question and the answer (sentence embeddings and cosine similarity). It does not prove the answer is correct.
- **Keyword coverage**: how many of the expected concepts for the question were mentioned.
- **Speaking speed**: words per minute (WPM).
- **Filler words**: "um", "uh", "like" and similar, with a count per word.
- **Pauses**: gaps of 1 second or more between words.
- A combined feedback report, stored in a practice history with a progress chart.

## Tech stack

| Part | Technology |
|---|---|
| Frontend | React (Vite), React Router, Recharts |
| Backend | Python, FastAPI |
| Speech to text | OpenAI Whisper |
| NLP | Sentence Transformers |
| Database | SQLite (SQLAlchemy) |
| Authentication | JWT tokens, PBKDF2 password hashing |

## Project structure

```
AI-Interview-Performance-Analyzer/
├── backend/
│   ├── main.py                 # FastAPI app, CORS, startup
│   ├── routes/                 # transcription, analysis, auth, questions, sessions
│   ├── services/               # whisper_service, analysis_service, auth_service
│   ├── database/               # db.py, models.py, seed.py
│   └── requirements.txt
├── frontend/
│   ├── src/                    # pages, components, api.js
│   └── package.json
└── README.md
```

## Requirements

- Python 3.11 or 3.12
- Node.js 18 or newer
- ffmpeg (needed by Whisper). On Windows: `winget install ffmpeg`, then open a new terminal.
- Internet on the first run, to download the Whisper and Sentence Transformers models.

## Run the backend

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Wait for "Application startup complete." The API runs at http://127.0.0.1:8000 and its documentation is at http://127.0.0.1:8000/docs.

## Run the frontend

In a second terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## How to use

1. Register an account and log in.
2. Choose an interview question.
3. Record your answer with the microphone, or upload an audio file.
4. Submit and read the feedback report.
5. Open the History page to see past attempts and your progress.

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Create an account, log in |
| GET | `/api/questions` | List interview questions |
| POST | `/api/sessions` | Upload audio; transcribe, analyze, save and return the report |
| GET | `/api/sessions` | Practice history of the logged-in user |
| GET / DELETE | `/api/sessions/{id}` | One session, delete a session |
| POST | `/api/transcribe` | Speech to text only |
| POST | `/api/analyze` | Analysis of a transcript only |

## Team

- Rudrapala Navya: speech processing and transcription API
- Kokkonda Varsha: NLP analysis and feedback engine
- Dheeksitha Kasireddy: frontend, database and integration

Internal Guide: Mr. Ankur Kumar, Assistant Professor