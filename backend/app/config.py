"""
Configuration settings loaded from environment variables.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_BASE_PATH = BASE_DIR / "knowledge_base"
VECTOR_DB_PATH = BASE_DIR / "vector_db"

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings."""

    # --- Paths ---
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    KNOWLEDGE_BASE_DIR: Path = BASE_DIR / "knowledge_base"
    AGENT_DATA_DIR: Path = BASE_DIR / "agent_data"
    TEMPLATES_DIR: Path = BASE_DIR / "templates"
    CHROMA_DB_DIR: Path = BASE_DIR / "chroma_db"
    SQLITE_DB_PATH: str = str(BASE_DIR / "onboarding.db")

    # --- OpenAI ---
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    # --- Server ---
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    FRONTEND_BASE_URL: str = os.getenv("FRONTEND_BASE_URL", "http://localhost:5173")
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")
    PASSWORD_RESET_EXPIRE_MINUTES: int = int(os.getenv("PASSWORD_RESET_EXPIRE_MINUTES", "30"))

    # --- Email (SMTP) ---
    EMAIL_MODE: str = os.getenv("EMAIL_MODE", "mock")  # "mock" | "real"
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    HR_EMAIL: str = os.getenv("HR_EMAIL", "hr@novabyte.com")

    # --- Integrations ---
    SLACK_MODE: str = os.getenv("SLACK_MODE", "mock")  # "mock" | "real"
    SLACK_BOT_TOKEN: str = os.getenv("SLACK_BOT_TOKEN", "")
    GITHUB_MODE: str = os.getenv("GITHUB_MODE", "mock")  # "mock" | "real"
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    JIRA_MODE: str = os.getenv("JIRA_MODE", "mock")  # "mock" | "real"
    JIRA_URL: str = os.getenv("JIRA_URL", "")
    JIRA_TOKEN: str = os.getenv("JIRA_TOKEN", "")

    # --- RAG ---
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "5"))
    RAG_SCORE_THRESHOLD: float = float(os.getenv("RAG_SCORE_THRESHOLD", "0.7"))


settings = Settings()
