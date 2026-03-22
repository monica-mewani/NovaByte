"""
Enhanced agent state with tool results tracking and agentic metadata.
"""
from typing import TypedDict, Annotated, List, Optional, Any
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the onboarding agent graph."""
    # Core message history (LangGraph manages appending)
    messages: Annotated[List[BaseMessage], add_messages]
    # Session tracking
    session_id: str
    matched_persona: Optional[str]
    current_phase: str  # greeting | collect_info | onboarding | completed
    onboarding_complete: bool
    # Agentic context
    tool_results: List[str]  # Results from tool calls
    suggested_actions: List[str]  # Suggested next actions for the frontend
    context_docs: str  # RAG context injected into prompt
