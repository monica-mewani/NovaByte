"""
Agent tools that the LLM can autonomously call during onboarding.

These tools give the agent the ability to:
- Read and update the onboarding checklist
- Track progress
- Retrieve knowledge base documents (RAG)
- Generate completion emails
"""
import logging
from typing import Optional
from langchain_core.tools import tool

logger = logging.getLogger(__name__)


# ─── Database session helper ───
def _get_db():
    """Get a database session."""
    from app.db.database import SessionLocal
    return SessionLocal()


@tool
def get_checklist(session_id: str) -> str:
    """
    Retrieve the current onboarding checklist for a session.
    Use this when the user asks about their tasks, what to do next,
    or when you need to know their current onboarding status.

    Args:
        session_id: The onboarding session identifier
    """
    try:
        db = _get_db()
        from app.db import models
        items = db.query(models.ChecklistItemDB).filter(
            models.ChecklistItemDB.session_id == session_id
        ).all()
        db.close()

        if not items:
            return "No checklist items found. The checklist may not have been generated yet."

        result = "📋 **Current Onboarding Checklist:**\n\n"
        for item in items:
            display_id = item.id.split("::", 1)[1] if "::" in item.id else item.id
            status_emoji = {
                "Not Started": "⬜",
                "In Progress": "🔄",
                "Completed": "✅",
                "Blocked": "🚫",
                "Skipped": "⏭️"
            }.get(item.status, "⬜")
            result += f"{status_emoji} **{display_id}**: {item.task} — *{item.status}*\n"

        return result
    except Exception as e:
        logger.error(f"get_checklist error: {e}")
        return f"Error retrieving checklist: {str(e)}"


@tool
def update_checklist_item(session_id: str, item_id: str, new_status: str) -> str:
    """
    Update the status of a checklist item. Use this when the user wants to
    mark a task as complete, start a task, or report a task as blocked.

    Args:
        session_id: The onboarding session identifier
        item_id: The checklist item ID (e.g., 'COMMON-1', 'BE-1')
        new_status: New status - one of 'Not Started', 'In Progress', 'Completed', 'Blocked', 'Skipped'
    """
    valid_statuses = ["Not Started", "In Progress", "Completed", "Blocked", "Skipped"]
    if new_status not in valid_statuses:
        return f"Invalid status. Must be one of: {', '.join(valid_statuses)}"

    try:
        db = _get_db()
        from app.db.crud import update_checklist_status
        item = update_checklist_status(db, item_id, new_status, session_id=session_id)
        db.close()

        if not item:
            return f"Could not find checklist item with ID '{item_id}'."

        display_id = item.id.split("::", 1)[1] if "::" in item.id else item.id
        return f"✅ Task **{display_id}** ({item.task}) has been updated to **{new_status}**."
    except Exception as e:
        logger.error(f"update_checklist_item error: {e}")
        return f"Error updating task: {str(e)}"


@tool
def get_progress(session_id: str) -> str:
    """
    Get the overall onboarding progress summary for a session.
    Use this to provide the user with a progress update or when
    you need to determine what percentage of onboarding is complete.

    Args:
        session_id: The onboarding session identifier
    """
    try:
        db = _get_db()
        from app.db import models
        items = db.query(models.ChecklistItemDB).filter(
            models.ChecklistItemDB.session_id == session_id
        ).all()
        db.close()

        if not items:
            return "No checklist items found for this session."

        total = len(items)
        completed = sum(1 for i in items if i.status == "Completed")
        in_progress = sum(1 for i in items if i.status == "In Progress")
        blocked = sum(1 for i in items if i.status == "Blocked")
        not_started = sum(1 for i in items if i.status == "Not Started")
        pct = round((completed / total) * 100) if total > 0 else 0

        # Find next pending task
        next_task = next((i for i in items if i.status == "Not Started"), None)

        result = (
            f"📊 **Onboarding Progress: {pct}%**\n\n"
            f"- ✅ Completed: {completed}/{total}\n"
            f"- 🔄 In Progress: {in_progress}\n"
            f"- ⬜ Not Started: {not_started}\n"
            f"- 🚫 Blocked: {blocked}\n"
        )

        if next_task:
            result += f"\n**🎯 Recommended Next Task:** {next_task.id} — {next_task.task}"

        if pct == 100:
            result += "\n\n🎉 **All tasks complete!** Ready to finalize onboarding."

        return result
    except Exception as e:
        logger.error(f"get_progress error: {e}")
        return f"Error getting progress: {str(e)}"


@tool
def retrieve_knowledge(query: str) -> str:
    """
    Search the company knowledge base to answer questions about
    company policies, tools, architecture, coding standards, etc.
    Use this when the user asks questions that might be answered
    by company documentation.

    Args:
        query: The search query to find relevant documentation
    """
    try:
        from app.rag.retriever import retrieve_context
        result = retrieve_context(query, k=3)
        context = result.get("context", "")
        citations = result.get("citations", [])

        if not context:
            return "No relevant documentation found in the knowledge base for this query."

        response = f"📚 **Knowledge Base Results:**\n\n{context}\n"

        if citations:
            response += "\n**Sources:**\n"
            for c in citations:
                src = c.get("source", "unknown")
                score = c.get("score", 0)
                response += f"- {src} (relevance: {score:.2f})\n"

        return response
    except Exception as e:
        logger.error(f"retrieve_knowledge error: {e}")
        return f"Knowledge base search encountered an issue: {str(e)}. I'll try to answer from my general knowledge instead."


@tool
def generate_email_summary(session_id: str) -> str:
    """
    Generate an HR onboarding completion email summary.
    Use this when all checklist tasks are complete and
    the onboarding should be finalized.

    Args:
        session_id: The onboarding session identifier
    """
    try:
        db = _get_db()
        from app.db import models, crud
        session = crud.get_session(db, session_id)
        items = db.query(models.ChecklistItemDB).filter(
            models.ChecklistItemDB.session_id == session_id
        ).all()
        db.close()

        if not session:
            return "Session not found."

        total = len(items)
        completed = sum(1 for i in items if i.status == "Completed")

        summary = (
            f"📧 **Onboarding Completion Summary**\n\n"
            f"- **Employee:** {session.employee_email}\n"
            f"- **Role:** {session.persona_match}\n"
            f"- **Tasks Completed:** {completed}/{total}\n"
            f"- **Status:** {'✅ Complete' if completed == total else '⏳ In Progress'}\n\n"
        )

        if completed == total:
            # Actually send the email
            try:
                from app.services.email_generator import generate_email, send_email
                email_data = {
                    "name": session.employee_email.split('@')[0].replace('.', ' ').title(),
                    "role": session.persona_match,
                    "email": session.employee_email,
                    "total": total,
                    "completed": completed,
                    "pending": total - completed,
                    "ticket": f"ONB-{session_id.replace('session_', '')}"
                }
                
                email_text = generate_email(email_data)
                
                # In production, this should be a background task (e.g. Celery / BackgroundTasks)
                # But for our current async loop, we'll run it directly or hand it off
                send_email(
                    to_email="hr@novabyte.com", # Mock HR email
                    subject=f"✅ Onboarding Completed: {email_data['name']}",
                    email_text=email_text
                )
                
                summary += "All onboarding tasks have been completed. An HR notification email has been sent successfully."
            except Exception as e:
                logger.error(f"Failed to send email summary: {e}")
                summary += f"All onboarding tasks have been completed, but failed to send HR email: {e}"
        else:
            summary += f"Onboarding is {round((completed/total)*100) if total else 0}% complete. {total - completed} tasks remaining."

        return summary
    except Exception as e:
        logger.error(f"generate_email_summary error: {e}")
        return f"Error generating summary: {str(e)}"


# ─── Tool registry ───
ALL_TOOLS = [
    get_checklist,
    update_checklist_item,
    get_progress,
    retrieve_knowledge,
    generate_email_summary,
]
