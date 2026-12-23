
import json

from langgraph.types import interrupt

from app.state import ResearchState

from app.chains import (
    planning_chain,
    summary_chain,
    claim_chain,
    verification_chain,
    conflict_chain,
    report_chain
)

from app.tools import (
    collect_sources,
    serialize_sources
)


# 1. Planner Node
def planner_node(state: ResearchState):

    print("\n[1] Creating research plan...")

    plan = planning_chain.invoke({
        "user_request": state["user_request"]
    })

    print("Research plan created.")

    return {
        "research_plan": plan.model_dump(),
        "status": "planning_completed"
    }


# 2. Researcher Node
def researcher_node(state: ResearchState):

    print("\n[2] Researching the topic...")

    queries = state["research_plan"]["search_queries"]

    sources = collect_sources(queries)

    print("Sources found:", len(sources))

    return {
        "sources": sources,
        "status": "research_completed"
    }



# ==========================================
# 3. ANALYST NODE
# ==========================================

def analyst_node(state: ResearchState):

    print("\n[3] Analyzing research sources...")

    question = state["user_request"]

    # Get sources from LangGraph state
    sources = state.get("sources", [])

    if not sources:
        raise ValueError("No research sources available for analysis.")

    # Select sources for initial analysis
    selected_sources = []

    for source in sources[:8]:

        selected_sources.append({
            **source,
            "content": source.get("content", "")[:900]
        })

    # Convert sources into text
    sources_text = serialize_sources(selected_sources)

    # Generate research summary
    summary = summary_chain.invoke({
        "question": question,
        "sources": sources_text
    })

    print("Research summary generated.")

    # Prepare material for claim extraction
    research_material = (
        "RESEARCH SUMMARY:\n"
        + summary.model_dump_json(indent=2)
        + "\nRESEARCH SOURCES:\n"
        + sources_text
    )

    # Extract research claims
    claims_output = claim_chain.invoke({
        "question": question,
        "research_material": research_material
    })

    print(f"Claims extracted: {len(claims_output.claims)}")

    return {
        "research_summary": summary.model_dump(),

        "claims": [
            item.model_dump()
            for item in claims_output.claims
        ],

        "status": "analysis_completed"
    }


# 4. Verification Node

def verification_node(state: ResearchState):

    print("\n[4] Verifying research claims...")

    claims = state.get("claims", [])
    original_sources = state.get("sources", [])

    verification_results = []
    unique_verification_sources = []
    existing_urls = {
        source.get("url") for source in original_sources
    }

    # Verify up to 6 claims
    for index, claim in enumerate(claims[:6], start=1):

        print(f"Verifying claim {index}/6...")

        query = (
            "Verify this factual claim using reliable sources: "
            + claim["claim"]
        )

        # Search specifically for this claim
        new_sources = collect_sources([query])

        claim_sources = []

        for source in new_sources:

            url = source.get("url", "")

            if not url or url in existing_urls:
                continue

            source["id"] = f"V{len(unique_verification_sources) + 1}"

            # Limit source content
            source["content"] = source.get("content", "")[:600]

            unique_verification_sources.append(source)
            claim_sources.append(source)
            existing_urls.add(url)

            if len(claim_sources) >= 3:
                break

        # Limit original sources too
        limited_original = []

        for source in original_sources[:2]:
            limited_original.append({
                **source,
                "content": source.get("content", "")[:400]
            })

        # Verify one claim per LLM request
        verification = verification_chain.invoke({
            "claims": json.dumps([claim], indent=2),

            "original_sources": serialize_sources(
                limited_original
            ),

            "verification_sources": serialize_sources(
                claim_sources
            )
        })

        verification_results.extend([
            item.model_dump()
            for item in verification.verifications
        ])

    combined_sources = (
        original_sources + unique_verification_sources
    )

    print(
        "Verification completed for",
        len(verification_results),
        "claims."
    )

    return {
        "sources": combined_sources,
        "verification_results": verification_results,
        "status": "verification_completed"
    }

# 5. Conflict Analysis Node


def conflict_node(state: ResearchState):

    print("\n[5] Evaluating conflicts and uncertainty...")

    # Limit sources to control token usage
    sources = state.get("sources", [])

    limited_sources = []

    for source in sources[:10]:
        limited_sources.append({
            "id": source.get("id"),
            "title": source.get("title"),
            "url": source.get("url"),
            "content": source.get("content", "")[:400]
        })

    # Prepare summary
    summary = state.get("research_summary", {})

    # Prepare verification results
    verifications = state.get(
        "verification_results", []
    )[:6]

    # Run conflict analysis
    analysis = conflict_chain.invoke({

        "question": state["user_request"],

        "summary": json.dumps(
            summary,
            indent=2
        ),

        "verifications": json.dumps(
            verifications,
            indent=2
        ),

        "sources": serialize_sources(
            limited_sources
        )
    })

    print("Conflict analysis completed.")

    return {
        "conflict_analysis": analysis.model_dump(),
        "status": "conflict_analysis_completed"
    }



# 6. Human Review Node
def human_review_node(state: ResearchState):

    print("\n[6] Waiting for human review...")

    review = interrupt({
        "message": "Research is ready for human review.",

        "question": state["user_request"],

        "conflicts": state.get("conflict_analysis", {}),

        "instructions": (
            "Resume with decision='approve' or 'revise'. "
            "You may also provide feedback."
        )
    })

    decision = review.get("decision", "approve")

    feedback = review.get("feedback", "")

    return {
        "human_decision": decision,
        "human_feedback": feedback,
        "status": "human_review_completed"
    }


# 7. Feedback Research Node
def feedback_research_node(state: ResearchState):

    print("\n[7] Incorporating human feedback...")

    feedback = state.get("human_feedback", "")

    feedback_query = (
        state["user_request"]
        + " "
        + feedback
    )

    additional_sources = collect_sources([
        feedback_query
    ])

    existing_sources = state.get("sources", [])

    existing_urls = {
        source.get("url")
        for source in existing_sources
    }

    for source in additional_sources:

        url = source.get("url", "")

        if url and url not in existing_urls:

            source["id"] = (
                f"S{len(existing_sources) + 1}"
            )

            existing_sources.append(source)
            existing_urls.add(url)

    sources_text = serialize_sources(existing_sources)

    summary = summary_chain.invoke({
        "question": state["user_request"],
        "sources": sources_text
    })

    research_material = (
        summary.model_dump_json(indent=2)
        + "\n"
        + sources_text
    )

    claims_output = claim_chain.invoke({
        "question": state["user_request"],
        "research_material": research_material
    })

    return {
        "sources": existing_sources,

        "research_summary": summary.model_dump(),

        "claims": [
            item.model_dump()
            for item in claims_output.claims
        ],

        "status": "feedback_research_completed"
    }


# 8. Report Node

# 8. Report Node
def report_node(state: ResearchState):

    print("\n[8] Generating final research report...")

    # Limit the amount of source information sent to the LLM
    sources = state.get("sources", [])

    limited_sources = sources[:8]

    report = report_chain.invoke({
        "question": state["user_request"],

        "plan": json.dumps(
            state["research_plan"],
            indent=2
        ),

        "summary": json.dumps(
            state["research_summary"],
            indent=2
        ),

        "claims": json.dumps(
            state["claims"][:6],
            indent=2
        ),

        "verifications": json.dumps(
            state["verification_results"][:6],
            indent=2
        ),

        "conflicts": json.dumps(
            state["conflict_analysis"],
            indent=2
        ),

        "sources": serialize_sources(limited_sources),

        "feedback": state.get("human_feedback", "")
    })

    return {
        "final_report": report.content,
        "status": "report_generated"
    }
