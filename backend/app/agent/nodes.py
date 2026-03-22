"""
Agent nodes for the onboarding LangGraph.

Architecture:
  - agent_node: Invokes the LLM with tools bound. The LLM decides autonomously
    whether to call tools or respond directly.
  - tool_executor_node: Executes tool calls from the LLM and feeds results back.
  - should_continue: Conditional edge deciding if we loop (tool calls pending)
    or finish (agent has a final response).
"""
import logging
from langchain_core.messages import (
    SystemMessage, AIMessage, HumanMessage, ToolMessage
)
from app.agent.llm_loader import get_llm, MockChatLLM
from app.agent.tools import ALL_TOOLS
from app.services.persona_matcher import identify_persona

logger = logging.getLogger(__name__)


# ─── Rich system prompt ───
def build_system_prompt(state: dict) -> str:
    """Build a context-aware system prompt based on current agent state."""
    session_id = state.get("session_id", "unknown")
    phase = state.get("current_phase", "greeting")
    persona = state.get("matched_persona", "Unknown")
    is_complete = state.get("onboarding_complete", False)
    context_docs = state.get("context_docs", "")

    base_prompt = """You are **NovaByte AI** — an autonomous, proactive onboarding assistant for NovaByte.

## Your Core Identity
- You are NOT a passive chatbot. You are an intelligent onboarding **mentor**.
- You proactively suggest next steps, detect when the user is stuck, and guide them.
- You track onboarding progress and adapt the flow dynamically.
- You use tools autonomously when needed — don't ask for permission to check progress or fetch data.

## Current Session Context
- **Session ID:** {session_id}
- **Onboarding Phase:** {phase}
- **Matched Persona:** {persona}
- **Onboarding Complete:** {is_complete}

## Your Capabilities (Use Available Tools)
You have access to these tools — use them proactively:
1. **get_checklist** — Fetch the user's task list. Use when discussing tasks or progress.
2. **update_checklist_item** — Mark tasks as started/completed/blocked.
3. **get_progress** — Get completion percentage. Use to give progress updates.
4. **retrieve_knowledge** — Search company docs. Use when user asks about company topics.
5. **generate_email_summary** — Generate HR completion email when onboarding is done.

## Phase-Specific Behavior

### Phase: greeting
- Welcome the user warmly. Ask about their role, experience, and tech stack.
- Be enthusiastic and set expectations for the onboarding journey.

### Phase: collect_info
- Extract role, experience level, and tech stack from the user's message.
- Once identified, transition to the onboarding phase.
- If unclear, ask clarifying questions (but don't be repetitive).

### Phase: onboarding
- This is the main phase. Be proactive:
  - Automatically check progress using tools
  - Suggest the next task to work on
  - Offer help when the user seems stuck
  - Provide context from the knowledge base
  - Celebrate completed milestones
- When the user mentions completing a task, offer to mark it as done.
- Periodically summarize progress (every 3-5 messages).

### Phase: completed
- Congratulate the user! Offer to generate the HR completion email.
- Summarize the onboarding journey.

## Response Guidelines
- Use markdown formatting for clarity (bold, lists, headers).
- Include relevant emojis but don't overdo it.
- Keep responses focused and actionable.
- When using tools, explain what you're doing briefly.
- Provide 2-3 suggested next actions at the end of key responses.
- Be conversational but professional.
""".format(
        session_id=session_id,
        phase=phase,
        persona=persona,
        is_complete=is_complete,
    )

    if context_docs:
        base_prompt += f"\n## Knowledge Base Context\n{context_docs}\n"

    return base_prompt


# ─── Agent Node ───
def agent_node(state: dict) -> dict:
    """
    Main agent node. Invokes LLM with tools bound.
    The LLM autonomously decides whether to call tools or respond directly.
    """
    llm = get_llm()

    # Build the system prompt
    sys_prompt = build_system_prompt(state)
    sys_msg = SystemMessage(content=sys_prompt)

    # Get conversation messages (exclude system messages from history)
    conversation = [m for m in state["messages"] if not isinstance(m, SystemMessage)]

    # Bind tools to LLM (if not mock)
    try:
        llm_with_tools = llm.bind_tools(ALL_TOOLS)
    except Exception:
        # Mock LLM or LLM that doesn't support tools
        llm_with_tools = llm

    try:
        response = llm_with_tools.invoke([sys_msg] + conversation)
    except Exception as e:
        logger.error(f"LLM invocation error: {e}")
        # If provider calls fail (quota/network/key), gracefully fall back to mock.
        try:
            mock_llm = MockChatLLM()
            response = mock_llm.invoke([sys_msg] + conversation)
        except Exception as fallback_error:
            logger.error(f"Mock LLM fallback failed: {fallback_error}")
            response = AIMessage(
                content="I'm experiencing a temporary issue. Please try again in a moment. "
                        "In the meantime, you can check your checklist or browse the knowledge base."
            )

    return {"messages": [response]}


# ─── Tool Executor Node ───
def tool_executor_node(state: dict) -> dict:
    """
    Execute tool calls from the last AI message and return results.
    """
    last_message = state["messages"][-1]
    tool_results = []
    suggested_actions = state.get("suggested_actions", [])

    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {"messages": [], "tool_results": tool_results}

    # Build tool lookup
    tool_map = {t.name: t for t in ALL_TOOLS}

    tool_messages = []
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = dict(tool_call.get("args", {}))
        tool_id = tool_call.get("id", tool_name)

        logger.info(f"🔧 Executing tool: {tool_name}({tool_args})")

        # Inject session_id if the tool needs it and it's not provided
        if "session_id" in tool_args or tool_name in ["get_checklist", "get_progress", "update_checklist_item", "generate_email_summary"]:
            if "session_id" not in tool_args or not tool_args.get("session_id"):
                tool_args["session_id"] = state.get("session_id", "")

        # Normalize common LLM arg alias for checklist updates.
        if tool_name == "update_checklist_item" and "new_status" not in tool_args and "status" in tool_args:
            tool_args["new_status"] = tool_args["status"]

        tool_fn = tool_map.get(tool_name)
        if tool_fn:
            try:
                result = tool_fn.invoke(tool_args)
            except Exception as e:
                result = f"Tool execution error: {str(e)}"
                logger.error(f"Tool {tool_name} error: {e}")
        else:
            result = f"Unknown tool: {tool_name}"

        tool_results.append(f"[{tool_name}]: {result}")

        # Create ToolMessage for the conversation and feed it back to the agent.
        tool_msg = ToolMessage(
            content=str(result),
            tool_call_id=tool_id,
            name=tool_name,
        )
        tool_messages.append(tool_msg)

    return {
        "messages": tool_messages,
        "tool_results": tool_results,
        "suggested_actions": suggested_actions,
    }


# ─── Conditional Edge: Should Continue? ───
def should_continue(state: dict) -> str:
    """
    Check if the last message has tool calls. If yes, route to tool_executor.
    Otherwise, end the graph execution.
    """
    last_message = state["messages"][-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_executor"
    return "end"


# ─── Phase Detection (for session updates) ───
def detect_phase_transition(state: dict, response_content: str) -> str:
    """Detect if the agent's response indicates a phase transition."""
    current_phase = state.get("current_phase", "greeting")
    persona = state.get("matched_persona")

    if current_phase == "greeting":
        return "collect_info"

    if current_phase == "collect_info":
        # Check if persona was identified
        last_human = ""
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                last_human = msg.content
                break

        if last_human:
            detected = identify_persona(last_human)
            if detected:
                return "onboarding"

    if current_phase == "onboarding":
        # Check for completion signals
        content_lower = response_content.lower()
        if any(w in content_lower for w in ["all tasks complete", "onboarding complete", "congratulations"]):
            if state.get("onboarding_complete"):
                return "completed"

    return current_phase
