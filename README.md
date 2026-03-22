# NovaByte Autonomous Developer Onboarding Agent

NovaByte is our hackathon project to make developer onboarding faster, smoother, and less repetitive.
Instead of giving every new joiner a long list of docs and tasks, we provide an AI assistant that guides them step by step.

## Why We Built This
Onboarding usually depends on who is available to help, and that creates inconsistency.
We wanted a system that is:
- consistent for every new developer
- personalized based on role and progress
- easy for HR and engineering teams to track

## What You Can Do With It
- Chat with an AI onboarding assistant (with real-time streaming replies)
- Get role-aware onboarding guidance and checklist updates
- Ask questions over company docs using RAG + fallback retrieval
- Track progress in checklist, timeline, roadmap, and analytics views
- Use complete auth flow: signup, login, forgot password, reset password
- Support notification/completion email flow (mock mode or SMTP)

## Tech Stack
- Frontend: React 19, TypeScript, Vite, Tailwind CSS
- Backend: FastAPI, SQLAlchemy, Pydantic
- AI/Agent: LangChain + LangGraph
- Data Layer: SQLite (app data) + ChromaDB (vector retrieval)
- Integrations: Email, Slack, GitHub, Jira (mock-first, real-ready)

## High-Level Flow
1. User interacts from the frontend.
2. FastAPI routes process requests.
3. Database sessions are managed through dependency injection.
4. Agent flow runs through LangGraph.
5. App state is stored in SQLite (users, sessions, chat, checklist, profile, settings, integrations).

## Project Layout
- backend/: FastAPI app, agent graph, routes, DB models, services, tests
- frontend/: React app and API client
- PS03/: hackathon knowledge base and source onboarding docs
- RUN_INSTRUCTIONS.md: full setup guide
- implementation_plan.md: development phases

## Quick Start
1. Start backend
   - cd backend
   - pip install -r requirements.txt
   - python run.py
2. Start frontend
   - cd frontend
   - npm install
   - npm run dev
3. Open http://localhost:5173

API runs at http://localhost:8000

## Scope of the project
- End-to-end onboarding journey with authenticated user flow
- AI-guided checklist and live progress tracking
- Knowledge assistant grounded in provided company docs
- Dashboards for timeline, roadmap, analytics, and integrations

## Important Notes
- Configure secrets in backend/.env
- Use mock mode when external credentials are not available
- Never commit real keys or passwords
