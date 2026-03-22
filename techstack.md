# Tech Stack Recommendation — PS-03: Autonomous Developer Onboarding Agent

## Directory Analysis Summary

The `PS03/` directory contains **12 well-structured Markdown files** serving as a complete knowledge base for a fictional company **NovaByte Technologies**. The `README.md` explicitly defines a **3-tier access pattern**:

| Tier | Purpose | Files |
|---|---|---|
| **Tier 1 — RAG/Vector DB** | Ingested for user queries | 7 files (company overview, standards, architecture, setup guides, policies, org structure, FAQ) |
| **Tier 2 — Agent Logic** | Read on-demand | 3 files (personas, checklists, starter tickets) |
| **Tier 3 — Templates** | Read once at completion | 1 file (email templates) |

---

## Recommended Tech Stack

### Backend: Python (FastAPI)
- **Why:** The README pseudocode is Python-style. Python dominates the AI/agent ecosystem. FastAPI is async, fast, and already in NovaByte's stack.
- **Handles:** API endpoints, agent orchestration, email generation

### Agent Framework: LangChain + LangGraph
- **Why:** Agent Intelligence is **30%** of evaluation. LangGraph gives you a proper **state-machine** (the README describes checklist tracking as a state machine). LangChain provides RAG pipelines out of the box.
- **Handles:** Persona matching → dynamic onboarding flow → checklist state management → HR email trigger

### LLM: OpenAI GPT-4o (or Gemini 1.5 Pro)
- **Why:** Best reasoning for personalization and context-aware responses. Can swap with any LLM via LangChain abstraction.

### Vector Database: ChromaDB (or FAISS)
- **Why:** Lightweight, Python-native, perfect for 7 Markdown files. No external infra needed. ChromaDB for persistence, FAISS if you want in-memory speed.
- **Handles:** Tier 1 RAG retrieval over knowledge base

### Embeddings: OpenAI `text-embedding-3-small` (or HuggingFace `all-MiniLM-L6-v2`)
- **Why:** OpenAI for best quality, HuggingFace for free/local option. Both work with LangChain.

### Frontend: React + TypeScript + Tailwind CSS
- **Why:** Matches NovaByte's own stack (React 18/TS/Tailwind). Chat UI is a natural fit for React. Evaluation values **system architecture** (20%) — using the company's own stack shows alignment.
- **Library:** `react-chat-elements` or custom chat UI with Tailwind

### Database: SQLite (or PostgreSQL)
- **Why:** SQLite for prototype simplicity — stores user sessions, checklist state, onboarding progress. PostgreSQL if you want to match NovaByte's production stack.

### Email: SMTP (Python `smtplib`) or Mock
- **Why:** Constraints say APIs may be mocked. Use `smtplib` + Gmail SMTP for real emails, or mock with console output + structured JSON.

### Bonus Integrations (Mocked APIs)

| Integration | Approach |
|---|---|
| **GitHub** | PyGithub or mock API — repo access provisioning |
| **Slack** | `slack_sdk` or mock — welcome message, channel invites |
| **Jira** | `jira` Python lib or mock — assign starter tickets from `starter_tickets.md` |

---

## Recommended Architecture

```
┌─────────────────────────────────────────────────┐
│                React + TS Frontend               │
│            (Chat UI + Checklist Dashboard)        │
└──────────────────────┬──────────────────────────┘
                       │ REST / WebSocket
┌──────────────────────▼──────────────────────────┐
│              FastAPI Backend                      │
│  ┌─────────────┐  ┌──────────────┐              │
│  │ LangGraph   │  │ Checklist    │              │
│  │ Agent       │  │ State Manager│              │
│  │ (Orchestr.) │  │ (SQLite/PG)  │              │
│  └──────┬──────┘  └──────────────┘              │
│         │                                        │
│  ┌──────▼──────┐  ┌──────────────┐              │
│  │ LangChain   │  │ Email/Slack/ │              │
│  │ RAG Pipeline│  │ Jira/GitHub  │              │
│  │ (ChromaDB)  │  │ (Mock/Real)  │              │
│  └─────────────┘  └──────────────┘              │
└─────────────────────────────────────────────────┘
```

---

## Why This Stack Wins on Evaluation Criteria

| Criteria (Weight) | How This Stack Scores |
|---|---|
| **Agent Intelligence (30%)** | LangGraph state machine = personalized flows, dynamic checklist, context-aware responses |
| **Knowledge Retrieval (20%)** | ChromaDB + LangChain RAG = accurate retrieval with source citations, no hallucination |
| **System Architecture (20%)** | Clean separation: FastAPI backend, LangGraph agent, React frontend, modular MCP-style |
| **Completion Reporting (10%)** | Template engine fills 30+ placeholders from agent state → structured HR email |
| **Innovation (10%)** | Adaptive checklist, real-time progress tracking, persona-aware conversation |
| **Bonus Integrations (10%)** | Python has best SDK support for GitHub/Slack/Jira |

---

## Summary

**Python (FastAPI + LangChain + LangGraph + ChromaDB)** for backend/agent, **React + TypeScript + Tailwind** for frontend. This gives the strongest agent intelligence, cleanest RAG pipeline, and modular architecture — hitting the top 3 evaluation criteria (70% combined).
