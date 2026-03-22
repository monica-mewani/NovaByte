from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path
import re


# Path to persona dataset
PERSONA_FILE = Path(__file__).resolve().parents[2] / "agent_data" / "employee_personas.md"




@dataclass
class Persona:
    name: str
    role: str
    experience_level: str
    tech_stack: List[str]
    persona_key: str


# -----------------------------
# Load Personas from Markdown
# -----------------------------
def load_personas() -> List[Persona]:
    personas = []

    if not PERSONA_FILE.exists():
        raise FileNotFoundError(
            f"Persona file not found at {PERSONA_FILE}"
        )

    content = PERSONA_FILE.read_text(encoding="utf-8")

    pattern = r"### (.*?)\nRole: (.*?)\nExperience: (.*?)\nTech Stack: (.*?)\n"

    matches = re.findall(pattern, content)

    for name, role, exp, tech in matches:
        persona = Persona(
            name=name.strip(),
            role=role.strip(),
            experience_level=exp.strip(),
            tech_stack=[t.strip().lower() for t in tech.split(",")],
            persona_key=name.lower().replace(" ", "_"),
        )

        personas.append(persona)

    return personas


# -----------------------------
# Extract profile from intro
# -----------------------------
def extract_user_profile(message: str):

    text = message.lower()

    role = None
    experience = None
    tech_stack = []

    if "backend" in text:
        role = "backend"
    elif "frontend" in text:
        role = "frontend"
    elif "devops" in text:
        role = "devops"
    elif "full" in text:
        role = "full-stack"

    if "intern" in text:
        experience = "intern"
    elif "junior" in text:
        experience = "junior"
    elif "senior" in text:
        experience = "senior"

    tech_keywords = [
        "node",
        "node.js",
        "python",
        "react",
        "docker",
        "aws",
        "typescript",
        "javascript",
    ]

    for tech in tech_keywords:
        if tech in text:
            tech_stack.append(tech)

    return {
        "role": role,
        "experience_level": experience,
        "tech_stack": tech_stack,
    }


# -----------------------------
# Persona Matching Logic
# -----------------------------
def match_persona(user_profile, personas: List[Persona]) -> Optional[Persona]:

    best_match = None
    best_score = -1

    for persona in personas:

        score = 0

        # Role match
        if user_profile["role"] and user_profile["role"] in persona.role.lower():
            score += 3

        # Experience match
        if (
            user_profile["experience_level"]
            and user_profile["experience_level"] in persona.experience_level.lower()
        ):
            score += 2

        # Tech overlap
        overlap = set(user_profile["tech_stack"]) & set(persona.tech_stack)
        score += len(overlap)

        if score > best_score:
            best_score = score
            best_match = persona

    return best_match


# -----------------------------
# Main Function
# -----------------------------
def identify_persona(user_message: str) -> Optional[Persona]:

    personas = load_personas()

    profile = extract_user_profile(user_message)

    persona = match_persona(profile, personas)

    return persona


# -----------------------------
# Test Runner
# -----------------------------
if __name__ == "__main__":

    intro = "Hi I am Monica, backend intern working with Node.js"

    persona = identify_persona(intro)

    if persona:
        print("Matched Persona:")
        print(persona)
    else:
        print("No matching persona found.")
