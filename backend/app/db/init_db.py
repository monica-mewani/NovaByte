from sqlalchemy import text

from app.db.database import engine
from app.db.models import Base


def _get_table_columns(conn, table_name: str) -> set[str]:
    rows = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
    return {row[1] for row in rows}


def _migrate_onboarding_sessions_table(conn):
    table_exists = conn.execute(
        text("SELECT name FROM sqlite_master WHERE type='table' AND name='onboarding_sessions'")
    ).fetchone()
    if not table_exists:
        return

    columns = _get_table_columns(conn, "onboarding_sessions")

    # Legacy DBs may not have user_id, which breaks /api/sessions filtering.
    if "user_id" not in columns:
        conn.execute(text("ALTER TABLE onboarding_sessions ADD COLUMN user_id INTEGER"))


def init_db():
    with engine.begin() as conn:
        _migrate_onboarding_sessions_table(conn)

    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully.")


if __name__ == "__main__":
    init_db()