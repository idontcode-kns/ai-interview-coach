# 🎙️ AI Interview Coach

Structured, data-driven feedback on **how** you answer interview questions — not just what you say. Records your spoken answer, transcribes it locally, analyzes delivery (pace, pauses, filler words, tone), and generates coaching feedback via an LLM agent that remembers your last few sessions to track improvement over time.

Built entirely on free-tier and open-source tools — **$0 to build, $0 to run.**

> Demo GIF / screenshot goes here — record a 15–20s clip of a real session and drop it in.

## Features

- 🎧 **Local speech-to-text** (faster-whisper) — no audio ever leaves your machine unless you choose a cloud fallback
- 📊 **Delivery analysis** — words-per-minute, pause detection, filler-word rate, pitch variance (via librosa)
- 🤖 **Agentic feedback generation** (LangGraph) with a 3-provider fallback chain (Groq → Gemini → local Ollama) so a demo never dies mid-presentation
- 📈 **Session memory & trend tracking** — feedback explicitly references your recent progress, not just this one answer
- ✅ **Rubric-based eval harness** — automated tests that verify the agent actually catches known delivery issues, not just "looks plausible"
- 🐳 **One-command deploy** — single Docker container, free on Hugging Face Spaces

## Architecture

```mermaid
graph TD
    A[User: records answer in browser] --> B[React Frontend]
    B -->|audio blob| C[FastAPI Backend]
    C --> D[Transcription Service<br/>faster-whisper, local]
    D --> E[Prosody Analyzer<br/>librosa: pace, pauses, pitch]
    D --> F[Filler-Word Detector]
    E --> G[Feedback Agent<br/>LangGraph + Groq/Gemini/Ollama]
    F --> G
    G --> H[(SQLite:<br/>sessions, transcripts,<br/>metrics, feedback)]
    H --> I[Trend Analyzer]
    G --> J[Structured Feedback JSON]
    I --> J
    J --> B
```

## Tech Stack

| Layer | Choice | Status |
|---|---|---|
| Speech-to-text | faster-whisper (local) | ✅ Free |
| Prosody analysis | librosa | ✅ Free |
| Agent orchestration | LangGraph | ✅ Free |
| LLM (primary) | Groq API | 🟡 Free tier |
| LLM (fallback) | Gemini 2.0 Flash | 🟡 Free tier |
| LLM (offline fallback) | Ollama (local) | ✅ Free |
| Database | SQLite | ✅ Free |
| Backend | FastAPI | ✅ Free |
| Frontend | React + Vite + recharts | ✅ Free |
| Deployment | Render (free web service) | ✅ Free |

## Quickstart

**Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your free Groq API key: console.groq.com
uvicorn app.main:app --reload
```

**Frontend**
```bash
cd frontend
cp .env.example .env
npm install && npm run dev
```

Open the printed localhost URL, record an answer, get feedback. Do it 2+ times to see the trend chart populate.

## Running the eval harness

```bash
cd backend
python -m app.eval.eval_harness
```
Runs the feedback agent against a rubric of engineered test cases (excessive fillers, rushed pace, hesitant pauses, and a clean control case) and reports whether it correctly identifies each known issue.

## Project Structure

See `backend/app/` for the service layer (`transcription.py`, `prosody.py`, `filler_detector.py`, `feedback_agent.py`, `trend_analysis.py`) and `frontend/src/components/` for the UI. Each service is independently testable — most only need synthetic inputs, not real audio.

## Deployment

See [`DEPLOY.md`](./DEPLOY.md) for the free Hugging Face Spaces deployment guide.

## Roadmap

- Video input for body-language scoring (MediaPipe, free/local)
- Shared engine with a case-interview content layer (delivery coaching + case-cracking, same feedback loop)
- Multi-language support

## License

MIT
