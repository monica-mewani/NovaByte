import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.utils import get_current_user
from app.db.database import get_db
from app.db.models import UserDB, UserProfileDB

router = APIRouter(prefix="/profile", tags=["profile"])

PROFILE_OPTIONS = {
    "roles": ["Frontend", "Backend", "DevOps", "ML", "Fullstack"],
    "languages": [
        "JavaScript", "TypeScript", "Python", "Go", "Rust", "Java", "C++", "C#", "Ruby", "PHP", "Swift", "Kotlin"
    ],
    "skills": [
        "React", "Vue", "Angular", "Node.js", "Express", "FastAPI", "Django", "Docker", "Kubernetes", "AWS", "GCP", "Azure",
        "PostgreSQL", "MongoDB", "Redis", "GraphQL", "REST API", "CI/CD", "Git", "Linux"
    ],
    "tools": [
        "VS Code", "WebStorm", "Vim", "Neovim", "Emacs", "Sublime Text", "IntelliJ", "PyCharm", "Figma", "Postman",
        "Docker Desktop", "iTerm2", "Windows Terminal"
    ],
    "timezones": [
        "UTC-12", "UTC-11", "UTC-10", "UTC-9", "UTC-8 (PST)", "UTC-7 (MST)", "UTC-6 (CST)", "UTC-5 (EST)",
        "UTC-4", "UTC-3", "UTC-2", "UTC-1", "UTC+0 (GMT)", "UTC+1 (CET)", "UTC+2", "UTC+3", "UTC+4", "UTC+5",
        "UTC+5:30 (IST)", "UTC+6", "UTC+7", "UTC+8", "UTC+9", "UTC+10", "UTC+11", "UTC+12"
    ],
}


DEFAULT_PROFILE = {
    "name": "",
    "email": "",
    "role": "",
    "skills": [],
    "programming_languages": [],
    "tech_stack": [],
    "years_of_experience": 0,
    "current_projects": "",
    "past_experience": "",
    "github_username": "",
    "preferred_tools": [],
    "timezone": "",
}


class ProfilePayload(BaseModel):
    name: str
    email: str
    role: str
    skills: list[str]
    programming_languages: list[str]
    tech_stack: list[str]
    years_of_experience: int
    current_projects: str
    past_experience: str
    github_username: str
    preferred_tools: list[str]
    timezone: str


def _read_profile(db: Session, user: UserDB) -> dict:
    row = db.query(UserProfileDB).filter(UserProfileDB.user_id == user.id).first()
    if not row:
        merged = DEFAULT_PROFILE.copy()
        merged["name"] = user.username
        merged["email"] = user.email
        return merged

    try:
        payload = json.loads(row.payload)
    except Exception:
        payload = {}

    merged = DEFAULT_PROFILE.copy()
    merged.update({k: v for k, v in payload.items() if k in merged})
    if not merged.get("name"):
        merged["name"] = user.username
    if not merged.get("email"):
        merged["email"] = user.email
    return merged


@router.get("")
def get_profile(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    return _read_profile(db, current_user)


@router.get("/options")
def get_profile_options(
    current_user: UserDB = Depends(get_current_user),
):
    _ = current_user
    return PROFILE_OPTIONS


@router.put("")
def update_profile(
    payload: ProfilePayload,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    row = db.query(UserProfileDB).filter(UserProfileDB.user_id == current_user.id).first()
    data = payload.model_dump()

    if not row:
        row = UserProfileDB(user_id=current_user.id, payload=json.dumps(data))
        db.add(row)
    else:
        row.payload = json.dumps(data)

    db.commit()
    return data
