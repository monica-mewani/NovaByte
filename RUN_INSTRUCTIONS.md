# Run Instructions

## Prerequisites
- Windows + PowerShell
- Python 3.11+
- Node.js 18+ and npm
- Git

## 1. Clone and Open Project
```powershell
git clone <your-repo-url>
cd Syrus2026_CodeCraft
```

## 2. Backend Setup (FastAPI)
Open terminal 1:
```powershell
cd backend
pip install -r requirements.txt
Copy-Item .env.example .env
```

Notes:
- `EMAIL_MODE`, `SLACK_MODE`, `GITHUB_MODE`, `JIRA_MODE` are already set to `mock` in `.env.example`.
- Add your `OPENAI_API_KEY` in `backend/.env` when you start using LLM/RAG features.

## 3. Start Backend
In terminal 1 (inside `backend/`):
```powershell
python run.py
```

Backend runs at:
- `http://localhost:8000`
- Health check: `http://localhost:8000/health`

Quick test:
```powershell
Invoke-RestMethod http://localhost:8000/health
```

Expected response:
```text
status  version
------  -------
healthy 1.0.0
```

## 4. Frontend Setup (React + Vite)
Open terminal 2:
```powershell
cd frontend
npm install
```

## 5. Start Frontend
In terminal 2 (inside `frontend/`):
```powershell
npm run dev
```

Frontend runs at:
- `http://localhost:5173`

## 6. Full Run (Two-Terminal Workflow)
- Terminal 1: `cd backend` -> `python run.py`
- Terminal 2: `cd frontend` -> `npm run dev`

Then open:
- `http://localhost:5173` (UI)
- `http://localhost:8000/health` (API health)

## 7. Optional: Useful Commands
Backend dependency reinstall:
```powershell
cd backend
pip install -r requirements.txt
```

Frontend build:
```powershell
cd frontend
npm run build
```

Frontend preview build:
```powershell
cd frontend
npm run preview
```

## 8. Troubleshooting
### Backend error: `ModuleNotFoundError: No module named 'app'`
Run backend using:
```powershell
cd backend
python run.py
```
Do not start from root using `python -m uvicorn app.main:app`.

### PowerShell `curl` prompt/security warning
Use:
```powershell
Invoke-RestMethod http://localhost:8000/health
```
instead of `curl`.

### Git LF/CRLF warnings on Windows
Set once:
```powershell
git config core.autocrlf true
```
