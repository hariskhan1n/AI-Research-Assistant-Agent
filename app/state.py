from typing import TypedDict, Optional
class ResearchState(TypedDict, total=False):

    user_request: str
    research_plan: dict

    sources: list[dict]
    research_summary: dict

    claims: list[dict]
    verification_results: list[dict]

    conflict_analysis: dict

    human_decision: str
    human_feedback: str

    final_report: str

    status: str
    errors: list[str]