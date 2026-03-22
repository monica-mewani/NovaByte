# Implementation Plan — PS-03: Autonomous Developer Onboarding Agent

## 15-Phase Development Plan

> Each phase builds on the previous one. Complete phases sequentially for consistency.
> Estimated total effort: ~40–50 hours

---

## Phase 1: Project Scaffolding & Monorepo Setup
**Goal:** Set up the complete project structure, install core dependencies, and configure dev tooling.

### Tasks
- [ ] Initialize monorepo structure:
  ```
  Syrus2026_CodeCraft/
  ├── backend/                  # FastAPI + LangChain + LangGraph
  │   ├── app/
  │   │   ├── main.py           # FastAPI entry point
  │   │   ├── config.py         # Environment variables & settings
  │   │   ├── models/           # Pydantic models
  │   │   ├── routes/           # API endpoints
  │   │   ├── services/         # Business logic
  │   │   ├── agent/            # LangGraph agent
  │   │   ├── rag/              # RAG pipeline (ChromaDB)
  │   │   ├── integrations/     # Email, Slack, GitHub, Jira (mock/real)
  │   │   └── db/               # SQLite/database layer
  │   ├── knowledge_base/       # Tier 1 files (copied from PS03)
  │   ├── agent_data/           # Tier 2 files (personas, checklists, tickets)
  │   ├── templates/            # Tier 3 files (email templates)
  │   ├── tests/
  │   ├── requirements.txt
  │   ├── pyproject.toml
  │   └── .env.example
  ├── frontend/                 # React + TypeScript + Tailwind
  │   ├── src/
  │   │   ├── components/
  │   │   ├── pages/
  │   │   ├── hooks/
  │   │   ├── services/
  │   │   ├── types/
  │   │   └── App.tsx
  │   ├── package.json
  │   ├── tailwind.config.js
  │   ├── tsconfig.json
  │   └── vite.config.ts
  ├── PS03/                     # Original knowledge base (read-only reference)
  ├── docs/                     # Architecture diagrams, slides
  ├── ps.md
  ├── techstack.md
  ├── implementation_plan.md
  └── README.md
  ```
- [ ] Backend: Initialize Python project with `pyproject.toml` or `requirements.txt`
- [ ] Install core backend dependencies:
  - `fastapi`, `uvicorn`, `python-dotenv`
  - `langchain`, `langchain-openai`, `langchain-community`, `langgraph`
  - `chromadb`, `openai`
  - `pydantic`, `sqlalchemy`, `aiosqlite`
- [ ] Frontend: Initialize React+TS project with Vite
- [ ] Install core frontend dependencies:
  - `react`, `react-dom`, `typescript`
  - `tailwindcss`, `postcss`, `autoprefixer`
  - `axios`, `react-router-dom`, `react-markdown`
- [ ] Create `.env.example` with placeholder keys (`OPENAI_API_KEY`, `SMTP_*`, etc.)
- [ ] Verify both servers start (`uvicorn` on port 8000, `vite dev` on port 5173)

### Deliverable
Both servers running with hello-world endpoints. Project structure ready for development.

---

## Phase 2: Database Schema & Pydantic Models
**Goal:** Define all data models for employees, onboarding sessions, checklist items, and chat messages.

### Tasks
- [ ] Define Pydantic models in `backend/app/models/`:
  ```python
  # schemas.py
  class EmployeeProfile:
      name: str
      email: str
      employee_id: str | None
      role: str                    # "Backend" | "Frontend" | "DevOps" | "Full-Stack"
      experience_level: str        # "Intern" | "Junior" | "Senior"
      tech_stack: list[str]        # ["Node.js", "TypeScript", ...]
      team: str | None
      manager: str | None
      mentor: str | None
      start_date: str | None

  class ChecklistItem:
      id: str                      # "C-01", "BI-03", etc.
      task: str
      category: str
      owner: str
      deadline: str
      status: str                  # "Not Started" | "In Progress" | "Blocked" | "Completed" | "Skipped"
      completed_at: datetime | None

  class OnboardingSession:
      session_id: str
      employee: EmployeeProfile
      persona_match: str           # Matched persona name
      common_checklist: list[ChecklistItem]
      role_checklist: list[ChecklistItem]
      status: str                  # "Not Started" | "In Progress" | "Completed"
      started_at: datetime
      completed_at: datetime | None
      current_phase: str

  class ChatMessage:
      id: str
      session_id: str
      role: str                    # "user" | "assistant" | "system"
      content: str
      timestamp: datetime
      metadata: dict | None        # For storing actions taken, checklist updates, etc.
  ```
- [ ] Set up SQLAlchemy + SQLite for persistence:
  - `onboarding_sessions` table
  - `checklist_items` table
  - `chat_messages` table
- [ ] Create database initialization script (`backend/app/db/init_db.py`)
- [ ] Create CRUD operations (`backend/app/db/crud.py`)

### Deliverable
Database schema created, models validated, CRUD operations working.

---

## Phase 3: Knowledge Base Ingestion (RAG Pipeline — Tier 1)
**Goal:** Ingest the 7 Tier 1 Markdown files into ChromaDB with proper chunking and embeddings.

### Tasks
- [ ] Copy Tier 1 files into `backend/knowledge_base/`:
  - `company_overview.md`
  - `engineering_standards.md`
  - `architecture_documentation.md`
  - `setup_guides.md`
  - `policies.md`
  - `org_structure.md`
  - `onboarding_faq.md`
- [ ] Build RAG ingestion pipeline (`backend/app/rag/ingest.py`):
  - Use `langchain.text_splitter.RecursiveCharacterTextSplitter`
  - Chunk size: ~1000 chars, overlap: ~200 chars
  - Use Markdown-aware splitting (split on headers `#`, `##`, `###`)
  - Add metadata: `source_file`, `section_heading`, `document_id`
- [ ] Set up ChromaDB persistent collection (`backend/app/rag/vectorstore.py`):
  - Collection name: `novabyte_knowledge_base`
  - Embedding model: OpenAI `text-embedding-3-small` (or HuggingFace fallback)
  - Persist directory: `backend/chroma_db/`
- [ ] Build retrieval function (`backend/app/rag/retriever.py`):
  - `retrieve(query: str, k: int = 5) -> list[Document]`
  - Return documents with source citations
- [ ] Create startup script to run ingestion if ChromaDB is empty
- [ ] Test: Query "What's the branching strategy?" → should return engineering_standards content

### Deliverable
ChromaDB populated with 7 files. Retrieval returning accurate, sourced results.

---

## Phase 4: Tier 2 — Persona Matching Engine
**Goal:** Parse employee personas and build a matching system to identify persona from user input.

### Tasks
- [ ] Copy `employee_personas.md` to `backend/agent_data/`
- [ ] Build persona parser (`backend/app/services/persona_matcher.py`):
  - Parse all 6 personas from Markdown into structured `EmployeeProfile` objects
  - Store in memory as a lookup table
- [ ] Build matching logic:
  - Extract from user's introduction: `name`, `role`, `experience_level`, `tech_stack`
  - Use LLM to extract structured data from free-text intro
  - Match against closest persona using: role (exact) > experience_level (exact) > tech_stack (fuzzy)
  - Fallback: If no exact match, pick closest persona and adapt
- [ ] Define matching rules:
  | User Says | Matched Persona |
  |---|---|
  | "Backend Intern, Node.js" | Riya Sharma (BI) |
  | "Junior Backend, Python" | Vikram Desai (JBP) |
  | "Junior Frontend, React" | Ananya Iyer (JFR) |
  | "Senior Backend, Node.js" | Karan Patel (SBN) |
  | "Senior DevOps" | Meera Joshi (SDO) |
  | "Junior Full-Stack" | Arjun Nair (JFS) |
- [ ] Test with all 6 personas and edge cases

### Deliverable
Given a user introduction, system returns matched persona + expected onboarding focus.

---

## Phase 5: Tier 2 — Checklist Loader & State Machine
**Goal:** Parse onboarding checklists, load the correct checklist per persona, and manage state transitions.

### Tasks
- [ ] Copy `onboarding_checklists.md` to `backend/agent_data/`
- [ ] Build checklist parser (`backend/app/services/checklist_manager.py`):
  - Parse Common Checklist (C-01 to C-28) — 28 items
  - Parse all 6 role-specific checklists (BI, JBP, JFR, SBN, SDO, JFS)
  - Convert each into `list[ChecklistItem]`
- [ ] Build state machine:
  ```
  States: Not Started → In Progress → Completed/Skipped/Blocked
  
  Transitions:
  - start_task(id) → "In Progress"
  - complete_task(id) → "Completed"
  - skip_task(id, reason) → "Skipped"
  - block_task(id, reason) → "Blocked"
  - unblock_task(id) → "In Progress"
  ```
- [ ] Build checklist loading function:
  - Input: matched persona key (e.g., "backend_intern_nodejs")
  - Output: Common Checklist + Role-Specific Checklist merged
- [ ] Build progress tracking:
  - `get_progress(session_id)` → returns counts: total, completed, pending, skipped, blocked
  - `get_next_tasks(session_id, n=3)` → returns next N uncompleted tasks
  - `is_onboarding_complete(session_id)` → checks completion criteria
- [ ] Persist checklist state to SQLite per session
- [ ] Completion criteria check (from KB-007):
  1. All Common items Completed or Skipped (with approval)
  2. All role-specific items Completed or Skipped (with approval)
  3. First task PR merged
  4. All compliance training completed
  5. All legal documents signed

### Deliverable
Checklist state machine working. Given a persona, loads correct checklist. State transitions persisted.

---

## Phase 6: Tier 2 — Starter Ticket Assignment
**Goal:** Parse starter tickets and assign the correct ticket when user reaches the "First Task" phase.

### Tasks
- [ ] Copy `starter_tickets.md` to `backend/agent_data/`
- [ ] Build ticket parser (`backend/app/services/ticket_manager.py`):
  - Parse all tickets: FLOW-INTERN-001/002, FLOW-JR-001/002, FLOW-FE-001/002, FLOW-FS-001/002, FLOW-SR-001, FLOW-INFRA-001
  - Fields: ticket_id, project, type, priority, story_points, repository, description, acceptance_criteria, files_to_modify, helpful_resources
- [ ] Build ticket assignment logic:
  - Map persona → ticket(s):
    | Persona | Primary Ticket | Secondary Ticket |
    |---|---|---|
    | Backend Intern (Node.js) | FLOW-INTERN-001 | FLOW-INTERN-002 |
    | Junior Backend (Python) | FLOW-JR-001 | FLOW-JR-002 |
    | Junior Frontend (React) | FLOW-FE-001 | FLOW-FE-002 |
    | Senior Backend (Node.js) | FLOW-SR-001 | — |
    | Senior DevOps | FLOW-INFRA-001 | — |
    | Junior Full-Stack | FLOW-FS-001 | FLOW-FS-002 |
- [ ] Format ticket for chat display (Markdown formatted)
- [ ] Track ticket status in session (assigned / in_progress / pr_submitted / pr_merged)

### Deliverable
Ticket assignment engine working. Given a persona, returns formatted starter ticket(s).

---

## Phase 7: LangGraph Agent — Core Orchestration
**Goal:** Build the main LangGraph agent that orchestrates the entire onboarding flow as a state machine.

### Tasks
- [ ] Design agent state graph (`backend/app/agent/graph.py`):
  ```
  Agent States:
  ┌──────────────┐
  │   GREETING   │ ← Initial state, welcome user
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │  COLLECTING   │ ← Extract name, role, level, stack
  │    INFO       │   (may take multiple turns)
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │   PERSONA     │ ← Match persona, load checklist
  │   MATCHED     │   Confirm with user
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │  ONBOARDING   │ ← Guide through checklist step-by-step
  │   ACTIVE      │   Answer questions (RAG), update checklist
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │  FIRST TASK   │ ← Assign starter ticket, guide through it
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │  COMPLETING   │ ← Verify all items done, generate HR email
  └──────┬───────┘
         ▼
  ┌──────────────┐
  │  COMPLETED    │ ← Onboarding done, email sent
  └──────────────┘
  ```
- [ ] Define `AgentState` TypedDict:
  ```python
  class AgentState(TypedDict):
      messages: list[BaseMessage]
      employee_profile: EmployeeProfile | None
      matched_persona: str | None
      checklist: list[ChecklistItem]
      current_phase: str
      session_id: str
      onboarding_complete: bool
  ```
- [ ] Implement node functions:
  - `greeting_node` — Welcome, ask for intro
  - `collect_info_node` — Extract structured info from user message via LLM
  - `match_persona_node` — Call persona matcher, load checklist
  - `onboarding_node` — Main loop: guide tasks, answer questions, update checklist
  - `first_task_node` — Assign ticket, guide through it
  - `completion_node` — Check criteria, generate email, send
- [ ] Implement conditional edges (routing logic):
  - After greeting → collect_info
  - After collect_info → check if enough info → persona_match OR ask again
  - After persona_match → onboarding_active
  - During onboarding → check if all pre-task items done → first_task
  - After first_task complete → completion
- [ ] Integrate RAG retriever for question-answering within onboarding_node
- [ ] Build the compiled graph with `StateGraph` + `compile()`

### Deliverable
LangGraph agent with all states and transitions. Agent can flow through the complete onboarding lifecycle.

---

## Phase 8: Tier 3 — HR Email Generation
**Goal:** Parse email templates, fill placeholders from agent state, and generate structured HR completion email.

### Tasks
- [ ] Copy `email_templates.md` to `backend/templates/`
- [ ] Build template parser (`backend/app/services/email_generator.py`):
  - Parse Template 1 (Onboarding Completion Notification) — extract all `{placeholder}` fields
  - Template has 30+ placeholders grouped in sections:
    - Employee info (name, ID, role, team, manager, start date, email)
    - Checklist summary (total, completed, skipped, pending, completion %)
    - Compliance status (5 trainings + 4 documents = 9 items)
    - Access provisioned (GitHub, Jira, Slack, AWS, VPN, email — 6 items)
    - First task status (ticket ID, title, PR link, merge status)
    - Confidence score, report timestamp, agent version
- [ ] Build placeholder mapping function:
  - Input: `OnboardingSession` state
  - Output: `dict[str, str]` mapping placeholder → value
  - Calculate: completion percentages, compliance status, confidence score
- [ ] Build email rendering:
  - Fill all placeholders
  - Output: formatted email string (HTML or plain text)
- [ ] Build email sending:
  - Real mode: `smtplib` + Gmail SMTP (TLS)
  - Mock mode: Save to file + print to console + return in API response
- [ ] Also implement Template 4 (Welcome Email) for Day 1 bonus feature

### Deliverable
Given a completed session, generates a professional HR email with all fields filled.

---

## Phase 9: FastAPI Backend — API Endpoints
**Goal:** Expose RESTful API endpoints for the frontend to interact with the agent.

### Tasks
- [ ] Design API routes (`backend/app/routes/`):
  ```
  POST   /api/sessions              → Create new onboarding session
  GET    /api/sessions/{id}         → Get session details
  POST   /api/sessions/{id}/chat    → Send message, get agent response
  GET    /api/sessions/{id}/checklist → Get current checklist state
  PATCH  /api/sessions/{id}/checklist/{item_id} → Update checklist item status
  GET    /api/sessions/{id}/progress → Get onboarding progress summary
  POST   /api/sessions/{id}/complete → Trigger completion + HR email
  GET    /api/sessions              → List all sessions (for HR dashboard)
  ```
- [ ] Implement WebSocket endpoint for real-time chat (optional, fallback to REST):
  ```
  WS     /ws/chat/{session_id}      → Real-time bidirectional chat
  ```
- [ ] Implement request/response models for each endpoint
- [ ] Add CORS middleware for frontend access
- [ ] Add error handling and validation
- [ ] Add streaming support for agent responses (SSE or WebSocket)
- [ ] Test all endpoints with curl / httpie / Postman

### Deliverable
All API endpoints working. Frontend can create sessions, send messages, and receive responses.

---

## Phase 10: React Frontend — Chat Interface
**Goal:** Build the primary chat-based onboarding interface.

### Tasks
- [ ] Set up React project structure:
  ```
  frontend/src/
  ├── components/
  │   ├── Chat/
  │   │   ├── ChatWindow.tsx        # Main chat container
  │   │   ├── MessageBubble.tsx     # Individual message
  │   │   ├── InputBar.tsx          # Text input + send button
  │   │   ├── TypingIndicator.tsx   # Agent typing animation
  │   │   └── WelcomeScreen.tsx     # Initial landing screen
  │   ├── Checklist/
  │   │   ├── ChecklistPanel.tsx    # Side panel with checklist
  │   │   ├── ChecklistItem.tsx     # Individual item with status
  │   │   └── ProgressBar.tsx       # Visual progress indicator
  │   ├── Layout/
  │   │   ├── Sidebar.tsx           # Navigation sidebar
  │   │   ├── Header.tsx            # Top bar with session info
  │   │   └── MainLayout.tsx        # Page layout wrapper
  │   └── common/
  │       ├── Button.tsx
  │       ├── Badge.tsx
  │       └── Avatar.tsx
  ├── pages/
  │   ├── OnboardingPage.tsx        # Main onboarding chat + checklist
  │   ├── DashboardPage.tsx         # HR dashboard (sessions overview)
  │   └── LandingPage.tsx           # Start new onboarding
  ├── hooks/
  │   ├── useChat.ts                # Chat state management
  │   ├── useChecklist.ts           # Checklist state management
  │   └── useSession.ts             # Session management
  ├── services/
  │   └── api.ts                    # Axios API client
  └── types/
      └── index.ts                  # TypeScript interfaces
  ```
- [ ] Build `ChatWindow` component:
  - Scrollable message list
  - Auto-scroll to latest message
  - Render Markdown in agent messages (`react-markdown`)
  - Support code blocks with syntax highlighting
- [ ] Build `MessageBubble` component:
  - User messages: right-aligned, blue
  - Agent messages: left-aligned, gray, with NovaByte avatar
  - Timestamp display
- [ ] Build `InputBar` component:
  - Text input with send button
  - Enter to send, Shift+Enter for newline
  - Disable while agent is responding
- [ ] Build `WelcomeScreen`:
  - NovaByte branding
  - "Start Onboarding" button
  - Brief description of what the agent does
- [ ] Connect to backend API (`useChat` hook):
  - POST message → receive agent response
  - Handle loading states
  - Store message history locally

### Deliverable
Functional chat UI. User can type messages and see agent responses rendered in Markdown.

---

## Phase 11: React Frontend — Checklist Dashboard & Progress Tracking
**Goal:** Build the checklist side panel and progress tracking UI.

### Tasks
- [ ] Build `ChecklistPanel` component:
  - Two sections: "Common Tasks" and "Role-Specific Tasks"
  - Collapsible categories (IT Setup, Security, Compliance, etc.)
  - Filter by status: All / Pending / Completed / Blocked
  - Search/filter functionality
- [ ] Build `ChecklistItem` component:
  - Status icon: ⬜ Not Started, 🔄 In Progress, ✅ Completed, ⏭️ Skipped, 🚫 Blocked
  - Task name, category, owner, deadline
  - Click to mark complete (with confirmation)
  - Color-coded by status
- [ ] Build `ProgressBar` component:
  - Visual progress bar (completed / total)
  - Percentage display
  - Separate bars for Common and Role-specific
  - Overall progress indicator
- [ ] Build real-time checklist updates:
  - When agent completes a task in chat → checklist updates in real-time
  - When user manually marks a task → chat acknowledges
- [ ] Build `DashboardPage` (HR view):
  - Table of all onboarding sessions
  - Status, progress %, employee name, role, start date
  - Click to view details
  - Filter by status (Active / Completed)

### Deliverable
Checklist panel showing real-time progress. HR dashboard listing all sessions.

---

## Phase 12: Integration Layer — Email, Slack, GitHub, Jira (Mock + Real)
**Goal:** Build modular integration layer with mock implementations and optional real integrations.

### Tasks
- [ ] Design integration interface (`backend/app/integrations/base.py`):
  ```python
  class IntegrationBase(ABC):
      @abstractmethod
      async def execute(self, action: str, params: dict) -> dict: ...

  class EmailIntegration(IntegrationBase): ...
  class SlackIntegration(IntegrationBase): ...
  class GitHubIntegration(IntegrationBase): ...
  class JiraIntegration(IntegrationBase): ...
  ```
- [ ] Implement **Email** integration:
  - Real: `smtplib` + Gmail SMTP with TLS
  - Mock: Log to console + save to `backend/sent_emails/` as `.html`
  - Actions: `send_completion_email`, `send_welcome_email`, `send_status_update`
- [ ] Implement **Slack** integration (mock):
  - Actions: `send_welcome_message`, `invite_to_channels`, `notify_team`
  - Mock: Log the message content + channel targets
  - Optional real: `slack_sdk` with bot token
- [ ] Implement **GitHub** integration (mock):
  - Actions: `add_to_org`, `grant_repo_access`, `assign_issue`
  - Mock: Log the actions + return success
  - Optional real: `PyGithub` with PAT
- [ ] Implement **Jira** integration (mock):
  - Actions: `assign_ticket`, `create_ticket`, `update_status`
  - Mock: Log actions + return ticket URL
  - Optional real: `jira` Python lib
- [ ] Configuration toggle in `.env`:
  ```
  EMAIL_MODE=mock          # mock | real
  SLACK_MODE=mock          # mock | real
  GITHUB_MODE=mock         # mock | real
  JIRA_MODE=mock           # mock | real
  ```
- [ ] Agent calls integrations at appropriate points:
  - On persona match → GitHub access, Slack invite
  - On first task → Jira ticket assignment
  - On completion → HR email

### Deliverable
All 4 integrations working in mock mode. Agent triggers them at correct points.

---

## Phase 13: Polish, Edge Cases & Error Handling
**Goal:** Handle edge cases, improve UX, add error boundaries, and polish the experience.

### Tasks
- [ ] Agent edge cases:
  - User provides incomplete info → agent asks follow-up questions
  - User asks off-topic question → agent redirects politely
  - User asks question not in knowledge base → agent says "I don't have info on that" (no hallucination)
  - User wants to skip a task → agent asks for reason, marks as Skipped
  - User wants to go back to a previous step → agent navigates
  - Session recovery: user returns after closing browser → resume from last state
- [ ] Chat UX improvements:
  - Typing indicator while agent responds
  - Message timestamps
  - Quick-action buttons (e.g., "Mark as Complete", "Skip", "Show Checklist")
  - Suggested prompts / quick replies
  - Mobile-responsive design
- [ ] Error handling:
  - API timeout → retry with exponential backoff
  - LLM rate limiting → queue requests
  - Database connection errors → graceful fallback
  - Invalid session ID → proper 404 response
  - Frontend error boundary → crash recovery
- [ ] Anti-hallucination safeguards:
  - System prompt: "Only answer from the provided knowledge base. If unsure, say so."
  - RAG confidence threshold: if similarity score < 0.7, don't use the result
  - Source citation in every knowledge-base answer
- [ ] Loading states and skeleton UI
- [ ] Toast notifications for important events (task completed, email sent)

### Deliverable
Robust, polished application handling all edge cases gracefully.

---

## Phase 14: Testing & Demo Walkthrough
**Goal:** Test all 6 persona flows end-to-end, fix bugs, and prepare demo walkthrough.

### Tasks
- [ ] End-to-end test: **Riya Sharma (Backend Intern, Node.js)**
  - Full flow: Intro → Persona match → Common checklist → Role checklist (BI) → Starter ticket (FLOW-INTERN-001) → Completion → HR email
  - This is the **mandatory demo walkthrough** per deliverables
- [ ] End-to-end test: **Vikram Desai (Junior Backend, Python)**
- [ ] End-to-end test: **Ananya Iyer (Junior Frontend, React)**
- [ ] End-to-end test: **Karan Patel (Senior Backend, Node.js)**
- [ ] End-to-end test: **Meera Joshi (Senior DevOps)**
- [ ] End-to-end test: **Arjun Nair (Junior Full-Stack)**
- [ ] Test RAG quality:
  - "What's the branching strategy?" → engineering_standards.md
  - "How do I set up VPN?" → setup_guides.md / policies.md
  - "Who is my team lead?" → org_structure.md
  - "What's NovaByte's tech stack?" → company_overview.md
- [ ] Test email output: verify all 30+ placeholders filled correctly
- [ ] Fix all bugs found during testing
- [ ] Record demo walkthrough (Riya Sharma: Intern → Completed → HR email)

### Deliverable
All 6 personas tested successfully. Demo walkthrough recorded.

---

## Phase 15: Documentation, Architecture Diagram & Presentation
**Goal:** Create all required deliverables — architecture diagram, README, presentation slides.

### Tasks
- [ ] Create **Architecture Diagram** (`docs/architecture.png`):
  - System overview: Frontend ↔ Backend ↔ LLM / ChromaDB / SQLite / Integrations
  - Agent state machine diagram
  - RAG pipeline flow
  - Data flow: User message → Agent → RAG/Checklist/Tickets → Response
  - Use Mermaid or Excalidraw
- [ ] Update project **README.md**:
  - Project overview
  - Tech stack table
  - Setup instructions (clone, install, configure, run)
  - API documentation
  - Screenshots
  - Demo video link
- [ ] Create **Presentation** (max 10 slides — `docs/presentation.pptx`):
  1. Title: Autonomous Developer Onboarding Agent
  2. Problem Statement & Motivation
  3. Solution Overview
  4. Architecture Diagram
  5. Tech Stack & Design Decisions
  6. Key Features: Chat Interface
  7. Key Features: RAG + Personalization
  8. Key Features: Checklist + HR Email
  9. Demo Screenshots / Video Link
  10. Future Scope & Bonus Features
- [ ] Record **Demo Video** (5–7 minutes):
  - Show landing page
  - Walk through Riya Sharma (Backend Intern) onboarding
  - Show persona matching
  - Show checklist tracking in real-time
  - Show RAG answering questions
  - Show starter ticket assignment
  - Show completion + HR email
- [ ] Final code cleanup:
  - Remove unused imports
  - Add docstrings to key functions
  - Ensure `.env.example` is complete
  - Add `LICENSE` file

### Deliverable
All 5 deliverables complete: Prototype, Demo Video, Architecture Diagram, Presentation, Sample Walkthrough.

---

## Phase Summary

| Phase | Title | Focus Area | Est. Hours |
|---|---|---|---|
| 1 | Project Scaffolding & Monorepo Setup | Setup | 2–3 |
| 2 | Database Schema & Pydantic Models | Backend | 2–3 |
| 3 | Knowledge Base Ingestion (RAG — Tier 1) | AI/RAG | 3–4 |
| 4 | Persona Matching Engine (Tier 2) | AI/Agent | 2–3 |
| 5 | Checklist Loader & State Machine (Tier 2) | Backend | 3–4 |
| 6 | Starter Ticket Assignment (Tier 2) | Backend | 1–2 |
| 7 | LangGraph Agent — Core Orchestration | AI/Agent | 5–6 |
| 8 | HR Email Generation (Tier 3) | Backend | 2–3 |
| 9 | FastAPI Backend — API Endpoints | Backend | 3–4 |
| 10 | React Frontend — Chat Interface | Frontend | 4–5 |
| 11 | React Frontend — Checklist & Dashboard | Frontend | 3–4 |
| 12 | Integration Layer (Email/Slack/GitHub/Jira) | Integrations | 3–4 |
| 13 | Polish, Edge Cases & Error Handling | Quality | 3–4 |
| 14 | Testing & Demo Walkthrough | Testing | 3–4 |
| 15 | Documentation, Diagram & Presentation | Docs | 3–4 |
| | **Total** | | **~42–55 hrs** |

---

## Critical Path

```
Phase 1 → Phase 2 → Phase 3 ──┐
                                ├──→ Phase 7 → Phase 9 → Phase 10 → Phase 11 → Phase 13 → Phase 14 → Phase 15
Phase 4 → Phase 5 → Phase 6 ──┘
                                        ↑
                                   Phase 8 ─┘
                                   Phase 12 ─┘
```

**Parallel tracks possible:**
- Phases 3, 4, 5, 6 can be developed in parallel (all are data/service layers)
- Phase 8 and Phase 12 can be developed in parallel with Phase 9
- Phase 10 and Phase 11 can run while backend stabilizes

---

## Key Decisions to Lock In Before Starting

| Decision | Recommended | Alternative |
|---|---|---|
| LLM Provider | OpenAI GPT-4o | Gemini 1.5 Pro, local Llama |
| Embedding Model | OpenAI `text-embedding-3-small` | HuggingFace `all-MiniLM-L6-v2` (free) |
| Vector DB | ChromaDB (persistent) | FAISS (in-memory) |
| Database | SQLite (simple) | PostgreSQL (production-grade) |
| Email Mode | Mock (default) | Real SMTP (Gmail) |
| Chat Transport | REST (SSE streaming) | WebSocket |
