"""
LangGraph agent graph for the onboarding assistant.

Architecture:
  agent_node <--> tool_executor_node (loop until no more tool calls)

The agent autonomously decides when to use tools and when to respond.
"""
from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes import agent_node, tool_executor_node, should_continue
import logging

logger = logging.getLogger(__name__)


def build_graph() -> StateGraph:
    """Build and compile the agent graph."""
    builder = StateGraph(AgentState)

    # Add nodes
    builder.add_node("agent", agent_node)
    builder.add_node("tool_executor", tool_executor_node)

    # Entry point -> agent
    builder.add_edge(START, "agent")

    # Agent decides: call tools or finish
    builder.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tool_executor": "tool_executor",
            "end": END,
        }
    )

    # After tool execution, go back to agent for another response
    builder.add_edge("tool_executor", "agent")

    return builder.compile()


# Singleton graph instance
graph = build_graph()


def invoke_agent(state: dict) -> dict:
    """
    Invoke the agent graph with the given state.
    Returns the final state after all tool calls and responses.
    """
    try:
        result = graph.invoke(state)
        return result
    except Exception as e:
        logger.error(f"Agent graph error: {e}")
        from langchain_core.messages import AIMessage
        fallback_msg = AIMessage(
            content="I encountered an issue processing your request. "
                    "Please try again, or ask me something else. "
                    "You can also check your checklist or browse the knowledge base directly."
        )
        state["messages"] = state.get("messages", []) + [fallback_msg]
        return state
