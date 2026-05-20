# AI Hiring Platform

Multi-agent recruitment pipeline powered by **CrewAI**, **Ollama (Mistral)**, and **FastAPI**, with a **React** dashboard for uploading resumes and viewing ranked candidates.

## Architecture

1. **Resume Analyst** — structured profile extraction  
2. **Skill Extractor** — normalized technical & soft skills  
3. **Interview Generator** — tailored interview questions  
4. **Scoring Analyst** — scores + Strong Hire / Hire / Weak Hire / Reject  

## Prerequisites

- Python 3.11+
- [Ollama](https://ollama.com) with Mistral: `ollama pull mistral`
- Node.js 18+ (for frontend)

## Backend setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## Frontend setup

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — uploads are proxied to the backend.

## Usage

1. Start Ollama (`ollama serve` if not running).
2. Start the backend (port 8000).
3. Start the frontend (port 5173).
4. Upload a **job description PDF** and one or more **resume PDFs**.
5. Wait for the four CrewAI agents to finish; view ranking and details.

## Environment variables

| Variable | Default |
|----------|---------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `mistral` |
| `CORS_ORIGINS` | `http://localhost:5173` |

## API

- `GET /api/health` — health check  
- `POST /api/rank-candidates` — multipart: `jd_file`, `resumes[]`  
