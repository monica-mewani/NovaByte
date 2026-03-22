from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Dict


class EmployeeProfile(BaseModel):
    name: str
    email: str
    employee_id: Optional[str] = None
    role: str
    experience_level: str
    tech_stack: List[str]
    team: Optional[str] = None
    manager: Optional[str] = None
    mentor: Optional[str] = None
    start_date: Optional[str] = None


class ChecklistItem(BaseModel):
    id: str
    task: str
    category: str
    owner: str
    deadline: str
    status: str
    completed_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class OnboardingSession(BaseModel):
    session_id: str
    employee: EmployeeProfile
    persona_match: str
    common_checklist: List[ChecklistItem]
    role_checklist: List[ChecklistItem]
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    current_phase: str

    class Config:
        orm_mode = True


class ChatMessage(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    timestamp: datetime
    metadata: Optional[Dict] = None

    class Config:
        orm_mode = True