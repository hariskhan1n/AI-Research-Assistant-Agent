
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.state import ResearchState

from app.nodes import (
    planner_node,
    researcher_node,
    analyst_node,
    verification_node,
    conflict_node,
    human_review_node,
    feedback_research_node,
    report_node
)


# 1. Routing Function
def route_after_human_review(state: ResearchState):

    if state["human_decision"] == "revise":
        return "revise"

    return "approve"


# 2. Initialize MemorySaver
checkpointer = MemorySaver()


# 3. Create StateGraph
workflow = StateGraph(ResearchState)


# 4. Register Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("researcher", researcher_node)
workflow.add_node("analyst", analyst_node)
workflow.add_node("verification", verification_node)
workflow.add_node("conflict_analysis", conflict_node)
workflow.add_node("human_review", human_review_node)
workflow.add_node("feedback_research", feedback_research_node)
workflow.add_node("report", report_node)


# 5. Define Main Workflow
workflow.add_edge(START, "planner")

workflow.add_edge("planner", "researcher")

workflow.add_edge("researcher", "analyst")

workflow.add_edge("analyst", "verification")

workflow.add_edge("verification", "conflict_analysis")

workflow.add_edge("conflict_analysis", "human_review")


# 6. Conditional Routing After Human Review
workflow.add_conditional_edges(
    "human_review",
    route_after_human_review,
    {
        "approve": "report",
        "revise": "feedback_research"
    }
)


# 7. Feedback Workflow
workflow.add_edge("feedback_research", "verification")


# 8. Final Report
workflow.add_edge("report", END)


# 9. Compile Graph
research_agent = workflow.compile(
    checkpointer=checkpointer
)


print("Research Assistant Agent compiled successfully.")
