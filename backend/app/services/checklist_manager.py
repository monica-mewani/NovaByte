from pathlib import Path
import re
from datetime import datetime
from typing import List, Dict

from app.db.crud import create_checklist_item, update_checklist_status


CHECKLIST_FILE = Path(__file__).resolve().parents[2] / "agent_data" / "onboarding_checklists.md"

# --------------------------------------------------
# Load checklist markdown file
# --------------------------------------------------
def load_checklists() -> Dict:

    if not CHECKLIST_FILE.exists():
        raise FileNotFoundError(
            f"Checklist file not found at {CHECKLIST_FILE}"
        )

    content = CHECKLIST_FILE.read_text()

    sections = re.split(r"## ", content)

    checklists = {}

    for section in sections:

        lines = section.strip().split("\n")

        if len(lines) < 2:
            continue

        title = lines[0].strip()

        tasks = []

        # Parse markdown table rows such as:
        # | C-01 | Receive and set up company laptop | IT Setup | IT Team | Day 1 |
        for line in lines[1:]:
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            if re.match(r"^\|\s*[-:]+\s*\|", stripped):
                continue

            parts = [p.strip() for p in stripped.strip("|").split("|")]
            if len(parts) < 2:
                continue

            item_id = parts[0]
            task_text = parts[1]

            if not re.match(r"^[A-Z]{1,5}-\d{2}$", item_id):
                continue

            tasks.append(
                {
                    "id": item_id,
                    "task": task_text,
                    "status": "Not Started",
                    "completed_at": None,
                    "category": parts[2] if len(parts) > 2 else "onboarding",
                    "owner": parts[3] if len(parts) > 3 else "system",
                    "deadline": parts[4] if len(parts) > 4 else "N/A",
                }
            )

        checklists[title] = tasks

    return checklists


# --------------------------------------------------
# Load checklist for matched persona
# --------------------------------------------------
def load_checklist_for_persona(persona_name: str) -> List:

    checklists = load_checklists()
    
    # Resolve key to persona details if possible
    try:
        from app.services.persona_matcher import load_personas
        all_personas = load_personas()
        persona_obj = next((p for p in all_personas if p.persona_key == persona_name.lower() or p.name.lower() == persona_name.lower()), None)
        if persona_obj:
            persona_name = f"{persona_obj.role} {persona_obj.experience_level} {persona_obj.name}"
    except Exception as e:
        print(f"Error resolving persona: {e}")

    # helper to find section by keyword
    def find_section(keywords: List[str]):
        for k, v in checklists.items():
            if all(kw.lower() in k.lower() for kw in keywords):
                return v
        return []

    common_tasks = find_section(["Common"])
    role_tasks = []
    persona = persona_name.lower()

    if "backend" in persona and "intern" in persona:
        role_tasks = find_section(["Backend", "Intern"])
    elif "backend" in persona and "junior" in persona:
        role_tasks = find_section(["Backend", "Junior"])
    elif "frontend" in persona:
        role_tasks = find_section(["Frontend"])
    elif "devops" in persona:
        role_tasks = find_section(["DevOps"])
    elif "full" in persona:
        role_tasks = find_section(["Full-Stack"])
    elif "senior" in persona and "backend" in persona:
        role_tasks = find_section(["Senior Backend"])

    return common_tasks + role_tasks


# --------------------------------------------------
# Persist checklist items to database
# --------------------------------------------------
def persist_checklist(db, session_id: str, tasks: List):

    from app.db import models

    for task in tasks:
        db_item_id = f"{session_id}::{task['id']}"

        # Idempotent insert: skip if already present for this session.
        exists = db.query(models.ChecklistItemDB).filter(
            models.ChecklistItemDB.id == db_item_id
        ).first()
        if exists:
            continue

        create_checklist_item(
            db=db,
            item_id=db_item_id,
            session_id=session_id,
            task=task["task"],
            category=task.get("category", "onboarding"),
            owner=task.get("owner", "system"),
            deadline=task.get("deadline", "N/A"),
        )


# --------------------------------------------------
# State Machine Functions
# --------------------------------------------------
def start_task(task):

    task["status"] = "In Progress"

    return task


def complete_task(task):

    task["status"] = "Completed"

    task["completed_at"] = datetime.utcnow()

    return task


def skip_task(task):

    task["status"] = "Skipped"

    return task


def block_task(task):

    task["status"] = "Blocked"

    return task


# --------------------------------------------------
# Progress Tracking
# --------------------------------------------------
def get_progress(tasks: List):

    total = len(tasks)

    completed = sum(1 for t in tasks if t["status"] == "Completed")

    skipped = sum(1 for t in tasks if t["status"] == "Skipped")

    blocked = sum(1 for t in tasks if t["status"] == "Blocked")

    pending = total - completed - skipped

    return {
        "total": total,
        "completed": completed,
        "skipped": skipped,
        "blocked": blocked,
        "pending": pending,
    }


# --------------------------------------------------
# Next tasks recommendation
# --------------------------------------------------
def get_next_tasks(tasks: List, n=3):

    pending = [t for t in tasks if t["status"] == "Not Started"]

    return pending[:n]


# --------------------------------------------------
# Check onboarding completion
# --------------------------------------------------
def is_onboarding_complete(tasks: List):

    return all(
        task["status"] in ["Completed", "Skipped"]
        for task in tasks
    )


# --------------------------------------------------
# Test runner
# --------------------------------------------------
if __name__ == "__main__":

    tasks = load_checklist_for_persona("backend intern")

    print("\nLoaded Tasks:\n")

    for t in tasks:
        print(t)

    tasks[0] = start_task(tasks[0])
    tasks[0] = complete_task(tasks[0])

    progress = get_progress(tasks)

    print("\nProgress:")
    print(progress)

    next_tasks = get_next_tasks(tasks)

    print("\nNext Tasks:")
    print(next_tasks)
