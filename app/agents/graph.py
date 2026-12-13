
from langgraph.graph import StateGraph, START, END

from app.agents.state import SanadAgentState

from app.agents.nodes import (
    load_ticket,
    generate_recommendation,
    human_approval,
    process_decision,
)


def build_agent_graph(checkpointer):
    """
    Build and compile the Sanad AI Agent workflow.
    """

    workflow = StateGraph(SanadAgentState)

    workflow.add_node("load_ticket", load_ticket)
    workflow.add_node(
        "generate_recommendation",
        generate_recommendation
    )
    workflow.add_node("human_approval", human_approval)
    workflow.add_node("process_decision", process_decision)

    # Define execution flow
    workflow.add_edge(START, "load_ticket")

    workflow.add_edge(
        "load_ticket",
        "generate_recommendation"
    )

    workflow.add_edge(
        "generate_recommendation",
        "human_approval"
    )

    workflow.add_edge(
        "human_approval",
        "process_decision"
    )

    workflow.add_edge(
        "process_decision",
        END
    )

    agent_graph = workflow.compile(
        checkpointer=checkpointer
    )

    return agent_graph
