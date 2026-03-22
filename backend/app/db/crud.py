from sqlalchemy.orm import Session
from datetime import datetime
from app.db import models


# Create onboarding session
def create_session(db: Session, session_id: str, email: str, persona: str):
    session = models.OnboardingSessionDB(
        session_id=session_id,
        employee_email=email,
        persona_match=persona,
        status="Not Started",
        started_at=datetime.utcnow(),
        current_phase="greeting"
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


# Get session
def get_session(db: Session, session_id: str):
    return db.query(models.OnboardingSessionDB).filter(
        models.OnboardingSessionDB.session_id == session_id
    ).first()


# Create chat message
def create_chat_message(
    db: Session,
    message_id: str,
    session_id: str,
    role: str,
    content: str
):
    message = models.ChatMessageDB(
        id=message_id,
        session_id=session_id,
        role=role,
        content=content,
        timestamp=datetime.utcnow()
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


# Get messages for a session
def get_chat_messages(db, session_id):

    return (
        db.query(models.ChatMessageDB)
        .filter(models.ChatMessageDB.session_id == session_id)
        .order_by(models.ChatMessageDB.timestamp.asc())
        .all()
    )


# Create checklist item
def create_checklist_item(
    db: Session,
    item_id: str,
    session_id: str,
    task: str,
    category: str,
    owner: str,
    deadline: str
):
    item = models.ChecklistItemDB(
        id=item_id,
        session_id=session_id,
        task=task,
        category=category,
        owner=owner,
        deadline=deadline,
        status="Not Started"
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item


# Update checklist status
def update_checklist_status(
    db: Session,
    item_id: str,
    status: str,
    session_id: str | None = None,
):
    query = db.query(models.ChecklistItemDB)
    if session_id:
        query = query.filter(models.ChecklistItemDB.session_id == session_id)
        item = query.filter(
            (models.ChecklistItemDB.id == item_id)
            | (models.ChecklistItemDB.id == f"{session_id}::{item_id}")
        ).first()
    else:
        item = query.filter(models.ChecklistItemDB.id == item_id).first()

    if not item:
        return None

    item.status = status

    if status == "Completed":
        item.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(item)

    return item