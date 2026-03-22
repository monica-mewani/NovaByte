from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import crud
from app.services.email_generator import generate_email
from typing import Dict, Any
from datetime import datetime
import uuid
import json
import logging
import asyncio
import re
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from app.agent.state import AgentState
from app.agent.nodes import detect_phase_transition
from app.services.checklist_manager import load_checklist_for_persona, persist_checklist
from app.auth.utils import get_current_user
from app.db.models import UserDB

logger = logging.getLogger(__name__)

router = APIRouter()


def serialize(obj):
    d = obj.__dict__.copy()
    d.pop("_sa_instance_state", None)
    return d


def save_email(email_content: str) -> str:
    out_dir = Path("sent_emails")
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = out_dir / f"completion_email_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
    filename.write_text(email_content, encoding="utf-8")
    return str(filename)


def infer_checklist_status_from_message(message: str) -> str | None:
    text = message.lower()
    if any(k in text for k in ["complete", "completed", "done", "finished"]):
        return "Completed"
    if any(k in text for k in ["in progress", "started", "starting", "working on"]):
        return "In Progress"
    if any(k in text for k in ["blocked", "stuck"]):
        return "Blocked"
    if any(k in text for k in ["skip", "skipped"]):
        return "Skipped"
    return None


def extract_checklist_item_ids(message: str) -> list[str]:
    return list({m.upper() for m in re.findall(r"\b[A-Z]{1,6}-\d{1,3}\b", message, flags=re.IGNORECASE)})


def apply_checklist_update_from_message(db: Session, session_id: str, message: str) -> tuple[str, str] | None:
    """Best-effort fallback: update checklist when user clearly asks to change task status."""
    status = infer_checklist_status_from_message(message)
    if not status:
        return None

    candidate_ids = extract_checklist_item_ids(message)
    if not candidate_ids:
        return None

    updated_item = None
    for item_id in candidate_ids:
        updated_item = crud.update_checklist_status(db, item_id, status, session_id=session_id)
        if updated_item:
            break

    if not updated_item:
        return None

    display_id = normalize_checklist_id(updated_item.id)
    tool_note = f"Auto tool fallback: update_checklist_item({display_id}, {status})"
    crud.create_chat_message(db, str(uuid.uuid4()), session_id, "tool", tool_note)
    return display_id, status


def ensure_checklist_for_message(db: Session, session, session_id: str, message: str) -> str | None:
    """Generate checklist once persona can be inferred from user message."""
    existing = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).count()
    if existing > 0:
        return None

    from app.services.persona_matcher import identify_persona

    detected = identify_persona(message)
    if not detected:
        return None

    session.persona_match = detected.persona_key
    tasks = load_checklist_for_persona(detected.persona_key)
    persist_checklist(db, session_id, tasks)
    session.current_phase = "onboarding"
    db.commit()
    return detected.persona_key


def normalize_checklist_id(item_id: str) -> str:
    if "::" in item_id:
        return item_id.split("::", 1)[1]
    return item_id


# ─── Create Session ───
@router.post("/sessions")
def create_session(data: dict, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session_id = data.get("session_id")
    if not session_id:
        count = db.query(crud.models.OnboardingSessionDB).count()
        session_id = f"session_{count + 1}"

    email = current_user.email
    persona = data.get("persona_match", "Unknown")

    session = crud.create_session(db, session_id, email, persona)
    session.user_id = current_user.id
    db.commit()

    # Trigger initial greeting
    try:
        from app.agent.graph import invoke_agent

        initial_state: AgentState = {
            "messages": [HumanMessage(content="Hello, I am ready to start my onboarding.")],
            "session_id": session_id,
            "matched_persona": session.persona_match,
            "current_phase": session.current_phase,
            "onboarding_complete": False,
            "tool_results": [],
            "suggested_actions": [],
            "context_docs": ""
        }

        result = invoke_agent(initial_state)

        agent_msg = result["messages"][-1].content
        new_phase = detect_phase_transition(initial_state, agent_msg)

        session.current_phase = new_phase
        db.commit()

    except Exception as e:
        logger.error(f"Agent initial error: {e}")
        agent_msg = "Welcome to NovaByte! I'm your AI onboarding assistant. Let's get started. What is your role and experience level?"
        session.current_phase = "collect_info"
        db.commit()

    agent_msg_id = str(uuid.uuid4())
    crud.create_chat_message(db, agent_msg_id, session_id, "assistant", agent_msg)

    return {"session_id": session.session_id, "message": "Session created"}


# ─── List Sessions ───
@router.get("/sessions")
def list_sessions(db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    sessions = db.query(crud.models.OnboardingSessionDB).filter(
        crud.models.OnboardingSessionDB.user_id == current_user.id
    ).all()
    return {"sessions": [serialize(s) for s in sessions]}


# ─── Get Session ───
@router.get("/sessions/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")
    return serialize(session)


# ─── Get Chat History ───
@router.get("/sessions/{session_id}/chat")
def get_chat_history(session_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = crud.get_chat_messages(db, session_id)
    # We only return messages that the user should see (no raw tool calls)
    filtered_messages = []
    for m in messages:
        if m.role in ["user", "assistant"]:
            # If Content starts with a special prefix, it's a tool output for UI
            filtered_messages.append(serialize(m))

    return {"messages": filtered_messages}


# ─── Streaming Chat Logic ───
async def chat_stream_generator(session_id: str, content: str, db: Session):
    session = crud.get_session(db, session_id)
    if not session:
        yield json.dumps({"type": "error", "error": "Session not found"}) + "\n"
        return

    user_msg_id = str(uuid.uuid4())
    crud.create_chat_message(db, user_msg_id, session_id, "user", content)

    generated_persona = ensure_checklist_for_message(db, session, session_id, content)
    if generated_persona:
        yield f"data: {json.dumps({'type': 'checklist_generated', 'persona': generated_persona})}\n\n"

    # Fallback checklist update for explicit user commands (works even with mock LLM).
    fallback_update = apply_checklist_update_from_message(db, session_id, content)
    if fallback_update:
        item_id, new_status = fallback_update
        yield f"data: {json.dumps({'type': 'tool_call', 'name': 'update_checklist_item'})}\n\n"
        yield f"data: {json.dumps({'type': 'tool_result', 'count': 1})}\n\n"
        yield f"data: {json.dumps({'type': 'checklist_updated', 'item_id': item_id, 'status': new_status})}\n\n"

    # Proactive checklist generation fallback:
    # if persona is detectable and checklist has not been initialized yet.
    existing_items = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).count()
    if existing_items == 0 and session.current_phase in ["greeting", "collect_info"]:
        from app.services.persona_matcher import identify_persona

        detected = identify_persona(content)
        if detected:
            session.persona_match = detected.persona_key
            tasks = load_checklist_for_persona(detected.persona_key)
            persist_checklist(db, session_id, tasks)
            session.current_phase = "onboarding"
            db.commit()
            yield f"data: {json.dumps({'type': 'checklist_generated', 'persona': detected.persona_key})}\n\n"

    # 1. Fetch DB history and prepare LangChain format
    db_messages = crud.get_chat_messages(db, session_id)
    langchain_msgs = []
    for m in db_messages:
        if m.role == "user":
            langchain_msgs.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            langchain_msgs.append(AIMessage(content=m.content))
        elif m.role == "tool":
            langchain_msgs.append(ToolMessage(content=m.content, tool_call_id="none"))

    # 2. Prepare state
    from app.agent.graph import build_graph
    
    # We compile a fresh graph locally to use astream()
    local_graph = build_graph()

    initial_state: AgentState = {
        "messages": langchain_msgs,
        "session_id": session_id,
        "matched_persona": session.persona_match,
        "current_phase": session.current_phase,
        "onboarding_complete": session.status == "Completed",
        "tool_results": [],
        "suggested_actions": [],
        "context_docs": ""
    }

    current_phase = session.current_phase
    matched_persona = session.persona_match

    # Prepare for final database saving
    final_output = ""
    tool_usage_logs = []

    async def emit_incremental_chunks(text: str):
        """Emit progressively growing chunks so UI updates in real time."""
        words = text.split()
        if not words:
            return

        visible = ""
        for i, word in enumerate(words):
            visible = f"{visible} {word}".strip()
            # Emit every few words to balance smoothness and event volume.
            if i % 4 == 0 or i == len(words) - 1:
                yield f"data: {json.dumps({'type': 'chunk', 'content': visible})}\n\n"
                await asyncio.sleep(0.015)

    try:
        # Use graph.astream for asynchronous LangGraph execution
        async for output in local_graph.astream(initial_state, stream_mode="updates"):
            # Output dict looks like {"agent": {"messages": [...]}} or {"tool_executor": {"messages": [...]}}
            for node_name, state_update in output.items():
                
                if "messages" in state_update:
                    latest_msg = state_update["messages"][-1]
                    
                    if node_name == "agent" and isinstance(latest_msg, AIMessage):
                        if latest_msg.tool_calls:
                            # Send tool execution info to frontend
                            for tc in latest_msg.tool_calls:
                                yield f"data: {json.dumps({'type': 'tool_call', 'name': tc['name']})}\n\n"
                                tool_usage_logs.append(f"🔧 Tool called: {tc['name']}")
                        elif latest_msg.content:
                            # Send progressive chunks of text for real-time UX.
                            final_output = latest_msg.content
                            async for event in emit_incremental_chunks(final_output):
                                yield event
                
                if node_name == "tool_executor":
                    # Finished executing a tool
                    results = state_update.get("tool_results", [])
                    if results:
                        yield f"data: {json.dumps({'type': 'tool_result', 'count': len(results)})}\n\n"

        # After graph stream finishes, use the latest streamed assistant content.
        final_content = final_output

        # Phase transitions logic
        new_phase = detect_phase_transition(initial_state, final_content)

        if new_phase == "onboarding" and session.current_phase != "onboarding":
            # Just entered onboarding phase! Identify persona and assign tasks
            from app.services.persona_matcher import identify_persona

            # Identify persona from current user message first, then fall back to existing session value.
            detected = identify_persona(content)
            if detected:
                matched_persona = detected.persona_key
            
            if matched_persona and matched_persona != "Unknown":
                session.persona_match = matched_persona
                tasks = load_checklist_for_persona(matched_persona)
                persist_checklist(db, session_id, tasks)
                yield f"data: {json.dumps({'type': 'checklist_generated', 'persona': matched_persona})}\n\n"

        session.current_phase = new_phase
        db.commit()

        # Save assistant message to DB
        crud.create_chat_message(
            db, str(uuid.uuid4()), session_id, "assistant", final_content
        )

        yield f"data: {json.dumps({'type': 'done', 'content': final_content})}\n\n"

    except Exception as e:
        logger.error(f"Streaming error: {e}")
        fallback = "An error occurred while generating the response."
        crud.create_chat_message(db, str(uuid.uuid4()), session_id, "assistant", fallback)
        yield f"data: {json.dumps({'type': 'error', 'content': fallback})}\n\n"


@router.post("/sessions/{session_id}/chat/stream")
async def chat_stream(session_id: str, message_data: dict, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """Streaming chat endpoint using Server-Sent Events (SSE)."""
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")
        
    content = message_data.get("content", "")
    if not content:
        raise HTTPException(status_code=400, detail="Message content is required")
        
    return StreamingResponse(
        chat_stream_generator(session_id, content, db), 
        media_type="text/event-stream"
    )

# ─── Legacy Chat Endpoint ───
@router.post("/sessions/{session_id}/chat")
def chat(session_id: str, message_data: dict, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """Fallback non-streaming chat endpoint."""
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    user_msg_id = str(uuid.uuid4())
    content = message_data.get("content", "")
    crud.create_chat_message(db, user_msg_id, session_id, "user", content)

    ensure_checklist_for_message(db, session, session_id, content)

    # Keep non-stream route behavior aligned with stream route.
    apply_checklist_update_from_message(db, session_id, content)

    # Proactive checklist generation fallback for non-stream route.
    existing_items = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).count()
    if existing_items == 0 and session.current_phase in ["greeting", "collect_info"]:
        from app.services.persona_matcher import identify_persona

        detected = identify_persona(content)
        if detected:
            session.persona_match = detected.persona_key
            tasks = load_checklist_for_persona(detected.persona_key)
            persist_checklist(db, session_id, tasks)
            session.current_phase = "onboarding"
            db.commit()

    db_messages = crud.get_chat_messages(db, session_id)
    langchain_msgs = []
    for m in db_messages:
        if m.role == "user":
            langchain_msgs.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            langchain_msgs.append(AIMessage(content=m.content))
        elif m.role == "tool":
            langchain_msgs.append(ToolMessage(content=m.content, tool_call_id="none"))

    from app.agent.graph import invoke_agent

    initial_state: AgentState = {
        "messages": langchain_msgs,
        "session_id": session_id,
        "matched_persona": session.persona_match,
        "current_phase": session.current_phase,
        "onboarding_complete": session.status == "Completed",
        "tool_results": [],
        "suggested_actions": [],
        "context_docs": ""
    }

    try:
        result = invoke_agent(initial_state)
        agent_msg = result["messages"][-1].content
        
        # Check phase updates
        new_phase = detect_phase_transition(initial_state, agent_msg)
        
        if new_phase == "onboarding" and session.current_phase != "onboarding":
            from app.services.persona_matcher import identify_persona
            for m in reversed(result["messages"]):
                if isinstance(m, HumanMessage):
                    p = identify_persona(m.content)
                    if p:
                        session.persona_match = p.persona_key
                        tasks = load_checklist_for_persona(p.persona_key)
                        persist_checklist(db, session_id, tasks)
                        break
        
        session.current_phase = new_phase
        db.commit()
    except Exception as e:
        logger.error(f"Agent error: {e}")
        agent_msg = "I encountered an error while processing your request."

    agent_msg_id = str(uuid.uuid4())
    crud.create_chat_message(db, agent_msg_id, session_id, "assistant", agent_msg)

    return {"id": agent_msg_id, "role": "assistant", "content": agent_msg}


# ─── Get Checklist ───
@router.get("/sessions/{session_id}/checklist")
def get_checklist(session_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    items = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).all()
    checklist = []
    for item in items:
        checklist.append({
            "id": normalize_checklist_id(item.id),
            "task": item.task,
            "title": item.task,
            "description": "",
            "status": item.status,
            "category": item.category,
            "owner": item.owner,
            "deadline": item.deadline,
        })
    return {"checklist": checklist}


# ─── Update Checklist Item ───
@router.patch("/sessions/{session_id}/checklist/{item_id}")
def update_checklist_item(session_id: str, item_id: str, data: dict, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    status = data.get("status")
    if not status:
        raise HTTPException(status_code=400, detail="Status is required")

    item = crud.update_checklist_status(db, item_id, status, session_id=session_id)
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    # Add a system message to history invisible to user but acts as agent context
    sys_msg_id = str(uuid.uuid4())
    crud.create_chat_message(
        db, sys_msg_id, session_id, "tool", 
        f"Frontend UI triggered tool: update_checklist_item({normalize_checklist_id(item.id)}, {status})"
    )

    return {"message": "Checklist item updated", "item": serialize(item)}


# ─── Progress Summary ───
@router.get("/sessions/{session_id}/progress")
def get_progress(session_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    items = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).all()
    total = len(items)
    completed = sum(1 for item in items if item.status == "Completed")
    pending = sum(1 for item in items if item.status in ["Not Started", "In Progress"])
    skipped = sum(1 for item in items if item.status == "Skipped")
    blocked = sum(1 for item in items if item.status == "Blocked")

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "skipped": skipped,
        "blocked": blocked,
        "completion_percentage": (completed / total * 100) if total > 0 else 0,
        "percentage": round((completed / total * 100), 2) if total > 0 else 0,
    }


# ─── Complete Onboarding ───
@router.post("/sessions/{session_id}/complete")
def complete_onboarding(session_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    session = crud.get_session(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    items = db.query(crud.models.ChecklistItemDB).filter(
        crud.models.ChecklistItemDB.session_id == session_id
    ).all()

    if not all(item.status in ["Completed", "Skipped"] for item in items):
        raise HTTPException(
            status_code=400,
            detail="Checklist not fully completed"
        )

    mock_session_data = {
        "name": session.employee_email.split("@")[0].capitalize(),
        "role": session.persona_match,
        "email": session.employee_email,
        "total": len(items),
        "completed": sum(1 for i in items if i.status == "Completed"),
        "pending": 0,
        "ticket": "FLOW-123"
    }

    email_content = generate_email(mock_session_data)
    save_email(email_content)

    session.status = "Completed"
    session.completed_at = datetime.utcnow()
    db.commit()

    return {"message": "Onboarding completed", "email_generated": True}