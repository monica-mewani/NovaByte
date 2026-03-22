"""
Flexible LLM loader: Gemini -> OpenAI -> Mock fallback.

Priority:
  1. If GOOGLE_API_KEY exists -> use ChatGoogleGenerativeAI (Gemini)
  2. If OPENAI_API_KEY exists -> use ChatOpenAI
  3. Else -> use a deterministic mock LLM for development
"""
import os
import logging
import re
from typing import Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage

logger = logging.getLogger(__name__)


class MockChatLLM(BaseChatModel):
    """Deterministic mock LLM for development without API keys."""

    model_name: str = "mock-llm"

    @property
    def _llm_type(self) -> str:
        return "mock-chat"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        from langchain_core.outputs import ChatResult, ChatGeneration

        last_human = ""
        for msg in reversed(messages):
            if hasattr(msg, "type") and msg.type == "human":
                last_human = msg.content.lower()
                break
            elif hasattr(msg, "role") and msg.role == "user":
                last_human = msg.content.lower()
                break

        # Rule-based tool calls so fallback mode can still update/check checklist.
        task_match = re.search(r"\b([A-Z]{2,}(?:-[A-Z]{1,3})?-\d+|[A-Z]{2,}-\d+)\b", last_human.upper())
        if task_match:
            item_id = task_match.group(1)
            status = None
            if any(w in last_human for w in ["complete", "completed", "done", "finish", "finished"]):
                status = "Completed"
            elif any(w in last_human for w in ["start", "started", "in progress", "working"]):
                status = "In Progress"
            elif any(w in last_human for w in ["block", "blocked", "stuck"]):
                status = "Blocked"
            elif any(w in last_human for w in ["skip", "skipped"]):
                status = "Skipped"

            if status:
                ai_msg = AIMessage(
                    content="",
                    tool_calls=[{
                        "name": "update_checklist_item",
                        "args": {"item_id": item_id, "new_status": status},
                        "id": "mock-tool-update-checklist"
                    }]
                )
                return ChatResult(generations=[ChatGeneration(message=ai_msg)])

        if any(w in last_human for w in ["checklist", "my tasks", "tasks"]) and not any(w in last_human for w in ["complete", "completed", "done", "start", "blocked", "skip"]):
            ai_msg = AIMessage(
                content="",
                tool_calls=[{
                    "name": "get_checklist",
                    "args": {},
                    "id": "mock-tool-get-checklist"
                }]
            )
            return ChatResult(generations=[ChatGeneration(message=ai_msg)])

        if any(w in last_human for w in ["progress", "percentage", "how much", "status"]):
            ai_msg = AIMessage(
                content="",
                tool_calls=[{
                    "name": "get_progress",
                    "args": {},
                    "id": "mock-tool-get-progress"
                }]
            )
            return ChatResult(generations=[ChatGeneration(message=ai_msg)])

        # Context-aware mock responses
        if any(w in last_human for w in ["hi", "hello", "hey", "start"]):
            content = (
                "Welcome to NovaByte! 🚀 I'm your AI onboarding assistant.\n\n"
                "I'll guide you through your entire onboarding journey. To get started, "
                "could you tell me:\n"
                "1. **Your name** and **role** (e.g., Backend, Frontend, DevOps, ML)\n"
                "2. **Experience level** (Intern, Junior, Senior)\n"
                "3. **Tech stack** you're familiar with\n\n"
                "This helps me personalize your onboarding experience!"
            )
        elif any(w in last_human for w in ["backend", "frontend", "devops", "ml", "fullstack"]):
            content = (
                "Great! I've identified your profile. Let me set up your personalized "
                "onboarding checklist.\n\n"
                "📋 **Your onboarding plan includes:**\n"
                "- Environment setup & access provisioning\n"
                "- Team introductions & culture overview\n"
                "- Codebase walkthrough & architecture review\n"
                "- First contribution guidance\n\n"
                "I'll track your progress and guide you through each step. "
                "Would you like to start with your first task?"
            )
        elif any(w in last_human for w in ["checklist", "task", "progress", "status"]):
            content = (
                "Let me check your onboarding progress...\n\n"
                "📊 I'm fetching your current checklist and progress data. "
                "I'll provide a summary of completed and pending tasks."
            )
        elif any(w in last_human for w in ["help", "stuck", "issue", "problem"]):
            content = (
                "I'm here to help! 💡\n\n"
                "Here are some things I can assist with:\n"
                "- **Check your progress** and recommend next steps\n"
                "- **Answer questions** about company policies, tools, or codebase\n"
                "- **Mark tasks complete** or update their status\n"
                "- **Search the knowledge base** for documentation\n\n"
                "What would you like help with?"
            )
        else:
            content = (
                "I understand your question. As your onboarding assistant, "
                "I'm here to help you get productive as quickly as possible.\n\n"
                "**Suggested next steps:**\n"
                "- Review your onboarding checklist\n"
                "- Check out the knowledge base for documentation\n"
                "- Ask me about team structure or coding standards\n\n"
                "Is there anything specific you'd like to know?"
            )

        # Check for tool calls in the messages
        if hasattr(messages[-1], 'additional_kwargs'):
            tool_calls = messages[-1].additional_kwargs.get('tool_calls', [])
            if tool_calls:
                content = "I've processed the tool results. " + content

        ai_msg = AIMessage(content=content)
        return ChatResult(generations=[ChatGeneration(message=ai_msg)])


_llm_instance: Optional[BaseChatModel] = None


def get_llm(temperature: float = 0.3) -> BaseChatModel:
    """
    Get the LLM instance with priority: Gemini -> OpenAI -> Mock.
    Caches the instance for reuse.
    """
    global _llm_instance
    if _llm_instance is not None:
        return _llm_instance

    google_key = os.getenv("GOOGLE_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")

    # Priority 1: Gemini
    if google_key and not google_key.startswith("sk-"):
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            _llm_instance = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash-latest",
                google_api_key=google_key,
                temperature=temperature,
                convert_system_message_to_human=True,
            )
            logger.info("✅ LLM Provider: Google Gemini (gemini-1.5-flash-latest)")
            return _llm_instance
        except Exception as e:
            logger.warning(f"⚠️ Gemini initialization failed: {e}")

    # Priority 2: OpenAI
    if openai_key:
        try:
            from langchain_openai import ChatOpenAI
            model = os.getenv("LLM_MODEL", "gpt-4o")
            _llm_instance = ChatOpenAI(
                model=model,
                api_key=openai_key,
                temperature=temperature,
            )
            logger.info(f"✅ LLM Provider: OpenAI ({model})")
            return _llm_instance
        except Exception as e:
            logger.warning(f"⚠️ OpenAI initialization failed: {e}")

    # Priority 3: Mock
    logger.warning("⚠️ No API keys found. Using Mock LLM for development.")
    _llm_instance = MockChatLLM()
    return _llm_instance


def get_llm_provider_info() -> dict:
    """Get info about the current LLM provider."""
    google_key = os.getenv("GOOGLE_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")

    if google_key and not google_key.startswith("sk-"):
        return {"provider": "gemini", "model": "gemini-1.5-flash-latest", "status": "active"}
    elif openai_key:
        return {"provider": "openai", "model": os.getenv("LLM_MODEL", "gpt-4o"), "status": "active"}
    else:
        return {"provider": "mock", "model": "mock-llm", "status": "fallback"}


def reset_llm():
    """Reset the cached LLM instance (useful for testing)."""
    global _llm_instance
    _llm_instance = None
