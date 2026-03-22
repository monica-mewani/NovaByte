from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.utils import get_current_user
from app.db.database import get_db
from app.db.models import UserDB, OnboardingSessionDB, ChecklistItemDB, ChatMessageDB, UserIntegrationDB

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

INTEGRATION_DEFAULTS = [
    {
        "id": "github",
        "name": "GitHub",
        "description": "Repository access, code review, and CI/CD pipeline integration.",
        "color": "bg-gray-800 dark:bg-gray-700",
    },
    {
        "id": "slack",
        "name": "Slack",
        "description": "Team communication, channel access, and bot notifications.",
        "color": "bg-purple-500",
    },
    {
        "id": "email",
        "name": "Email Notifications",
        "description": "Onboarding progress updates and HR completion emails.",
        "color": "bg-blue-500",
    },
    {
        "id": "jira",
        "name": "Jira",
        "description": "Task tracking, sprint board access, and ticket assignment.",
        "color": "bg-blue-600",
    },
]

ROADMAP_TEMPLATE = [
    {
        "id": "1",
        "title": "Account & Access Setup",
        "duration": "Day 1",
        "description": "Set up your accounts, access permissions, and security credentials.",
        "tasks": ["Create developer account", "Configure SSO & 2FA", "Set up GitHub access", "Join Slack channels"],
    },
    {
        "id": "2",
        "title": "Development Environment",
        "duration": "Day 1-2",
        "description": "Configure your local development environment with all required tools.",
        "tasks": ["Install required tools", "Clone repositories", "Configure environment variables", "Run local dev server"],
    },
    {
        "id": "3",
        "title": "Team & Culture",
        "duration": "Day 2-3",
        "description": "Meet your team, understand company culture, and learn communication norms.",
        "tasks": ["Meet your mentor", "Team introduction meeting", "Review communication guidelines", "Understand sprint workflow"],
    },
    {
        "id": "4",
        "title": "Architecture Deep Dive",
        "duration": "Day 3-5",
        "description": "Understand the system architecture, codebase structure, and technical decisions.",
        "tasks": ["Review architecture docs", "Codebase walkthrough", "Understand data flow", "Review coding standards"],
    },
    {
        "id": "5",
        "title": "First Contribution",
        "duration": "Day 5-7",
        "description": "Make your first meaningful contribution to the codebase.",
        "tasks": ["Pick a starter issue", "Write code & tests", "Submit pull request", "Address code review"],
    },
    {
        "id": "6",
        "title": "Independence & Growth",
        "duration": "Day 7-10",
        "description": "Transition to independent work and start contributing to larger features.",
        "tasks": ["Take ownership of a feature", "Participate in design review", "Mentor check-in", "Complete onboarding survey"],
    },
]


def _get_latest_session(db: Session, user_id: int):
    return (
        db.query(OnboardingSessionDB)
        .filter(OnboardingSessionDB.user_id == user_id)
        .order_by(OnboardingSessionDB.started_at.desc())
        .first()
    )


@router.get("/analytics")
def get_analytics(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    sessions = db.query(OnboardingSessionDB).filter(OnboardingSessionDB.user_id == current_user.id).all()
    session_ids = [s.session_id for s in sessions]

    checklist_items = []
    if session_ids:
        checklist_items = db.query(ChecklistItemDB).filter(ChecklistItemDB.session_id.in_(session_ids)).all()

    total_sessions = len(sessions)
    completed_sessions = sum(1 for s in sessions if s.status == "Completed")
    completion_rate = round((completed_sessions / total_sessions) * 100, 2) if total_sessions else 0

    blocked = sum(1 for i in checklist_items if i.status == "Blocked")

    completed_items = [i for i in checklist_items if i.status == "Completed"]

    onboarding_days = []
    for s in sessions:
        if s.started_at and s.completed_at:
            onboarding_days.append((s.completed_at - s.started_at).days or 1)

    average_onboarding_time = (
        round(sum(onboarding_days) / len(onboarding_days), 1)
        if onboarding_days
        else 7.2
    )

    weekly = [0, 0, 0, 0, 0, 0, 0]
    for i in completed_items:
        if i.completed_at:
            weekly[i.completed_at.weekday()] += 1

    total_count = sum(weekly)
    if total_count:
        weekly = [round((v / total_count) * 100) for v in weekly]

    dept = {}
    for s in sessions:
        key = (s.persona_match or "Unknown").replace("_", " ").title()
        dept[key] = dept.get(key, 0) + 1

    by_category_total = {}
    by_category_completed = {}
    for item in checklist_items:
        cat = item.category or "General"
        by_category_total[cat] = by_category_total.get(cat, 0) + 1
        if item.status == "Completed":
            by_category_completed[cat] = by_category_completed.get(cat, 0) + 1

    phase_breakdown = []
    for cat, total in by_category_total.items():
        done = by_category_completed.get(cat, 0)
        pct = round((done / total) * 100) if total else 0
        phase_breakdown.append(
            {
                "phase": cat,
                "avg": f"{max(1, total)} tasks",
                "pct": pct,
            }
        )

    if not phase_breakdown:
        phase_breakdown = [
            {"phase": "Account Setup", "avg": "1 day", "pct": 0},
            {"phase": "Development", "avg": "2 days", "pct": 0},
            {"phase": "Team Onboarding", "avg": "1 day", "pct": 0},
        ]

    insights = [
        {
            "label": "Developers completed onboarding this month",
            "value": str(completed_sessions),
            "trend": "+0%",
        },
        {
            "label": "Average time to first completed task",
            "value": f"{average_onboarding_time} days",
            "trend": "-0%",
        },
        {
            "label": "Tasks completed",
            "value": str(len(completed_items)),
            "trend": "+0%",
        },
        {
            "label": "Chat interactions",
            "value": str(
                db.query(ChatMessageDB)
                .join(OnboardingSessionDB, ChatMessageDB.session_id == OnboardingSessionDB.session_id)
                .filter(OnboardingSessionDB.user_id == current_user.id)
                .count()
            ),
            "trend": "+0%",
        },
    ]

    return {
        "averageOnboardingTime": average_onboarding_time,
        "completionRate": completion_rate,
        "activeOnboardings": sum(1 for s in sessions if s.status != "Completed"),
        "blockedTasks": blocked,
        "weeklyCompletions": weekly,
        "departmentBreakdown": dept,
        "insights": insights,
        "phaseBreakdown": phase_breakdown,
    }


@router.get("/timeline")
def get_timeline(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    session = _get_latest_session(db, current_user.id)
    if not session:
        return {"events": []}

    items = db.query(ChecklistItemDB).filter(ChecklistItemDB.session_id == session.session_id).all()
    messages = (
        db.query(ChatMessageDB)
        .filter(ChatMessageDB.session_id == session.session_id)
        .order_by(ChatMessageDB.timestamp.asc())
        .all()
    )

    events = [
        {
            "id": f"session-{session.session_id}",
            "title": "Account Created",
            "description": "Your developer account was set up and onboarding session started.",
            "date": session.started_at.isoformat() if session.started_at else datetime.utcnow().isoformat(),
            "completed": True,
            "kind": "account",
        }
    ]

    if messages:
        events.append(
            {
                "id": "chat-start",
                "title": "Onboarding Chat Started",
                "description": "First interaction with AI onboarding assistant.",
                "date": messages[0].timestamp.isoformat() if messages[0].timestamp else datetime.utcnow().isoformat(),
                "completed": True,
                "kind": "chat",
            }
        )

    for item in items:
        events.append(
            {
                "id": item.id,
                "title": item.task,
                "description": f"Checklist task in {item.category}",
                "date": (item.completed_at.isoformat() if item.completed_at else session.started_at.isoformat()),
                "completed": item.status == "Completed",
                "kind": "task",
            }
        )

    events.sort(key=lambda e: e["date"])
    return {"events": events}


@router.get("/roadmap")
def get_roadmap(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    session = _get_latest_session(db, current_user.id)
    if not session:
        steps = [{**s, "status": "locked"} for s in ROADMAP_TEMPLATE]
        steps[0]["status"] = "active"
        return {"steps": steps}

    items = db.query(ChecklistItemDB).filter(ChecklistItemDB.session_id == session.session_id).all()
    completed = sum(1 for i in items if i.status == "Completed")
    ratio = (completed / len(items)) if items else 0

    active_index = min(int(ratio * len(ROADMAP_TEMPLATE)), len(ROADMAP_TEMPLATE) - 1)
    steps = []
    for i, step in enumerate(ROADMAP_TEMPLATE):
        status = "locked"
        if i < active_index:
            status = "completed"
        elif i == active_index:
            status = "active"
        steps.append({**step, "status": status})

    return {"steps": steps}


@router.get("/integrations")
def get_integrations(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    rows = db.query(UserIntegrationDB).filter(UserIntegrationDB.user_id == current_user.id).all()
    by_name = {r.integration: r for r in rows}

    out = []
    for item in INTEGRATION_DEFAULTS:
        row = by_name.get(item["id"])
        out.append(
            {
                **item,
                "status": (row.status if row else "pending" if item["id"] == "email" else "disconnected"),
                "lastSync": (row.last_sync.isoformat() if row and row.last_sync else None),
            }
        )

    return {"integrations": out}


@router.post("/integrations/{integration_id}/connect")
def connect_integration(
    integration_id: str,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    row = (
        db.query(UserIntegrationDB)
        .filter(UserIntegrationDB.user_id == current_user.id, UserIntegrationDB.integration == integration_id)
        .first()
    )
    now = datetime.utcnow()

    if not row:
        row = UserIntegrationDB(user_id=current_user.id, integration=integration_id, status="connected", last_sync=now)
        db.add(row)
    else:
        row.status = "connected"
        row.last_sync = now

    db.commit()
    return {"ok": True}


@router.post("/integrations/sync")
def sync_integrations(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    rows = db.query(UserIntegrationDB).filter(UserIntegrationDB.user_id == current_user.id).all()
    now = datetime.utcnow()

    for row in rows:
        if row.status == "connected":
            row.last_sync = now

    db.commit()
    return {"ok": True, "synced": sum(1 for r in rows if r.status == "connected")}
