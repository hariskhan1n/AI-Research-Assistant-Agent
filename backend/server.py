
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from langgraph.types import Command
from app.graph import research_agent


# ==========================================
# 1. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="AI Research Assistant",
    description="AI-powered research platform",
    version="1.0.0"
)


# ==========================================
# 2. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://127.0.0.1:5500",
    "http://localhost:5500"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 3. API REQUEST SCHEMAS
# ==========================================

class ResearchRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=2000
    )


class ReviewRequest(BaseModel):
    decision: str
    feedback: str = ""


# ==========================================
# 4. RESPONSE FORMATTER
# ==========================================

def format_result(result: dict, thread_id: str):

    interruptions = result.get("__interrupt__", [])

    if interruptions:
        review_data = [
            interruption.value
            for interruption in interruptions
        ]

        return {
            "thread_id": thread_id,
            "status": "awaiting_review",
            "review": review_data
        }

    return {
        "thread_id": thread_id,
        "status": result.get(
            "status",
            "completed"
        ),
        "report": result.get("final_report"),
        "research_summary": result.get("research_summary"),
        "sources": result.get("sources", []),
        "claims": result.get("claims", []),
        "verification_results": result.get(
            "verification_results", []
        ),
        "conflict_analysis": result.get(
            "conflict_analysis", {}
        )
    }


# ==========================================
# 5. HEALTH CHECK
# ==========================================

@app.get("/")
def health_check():

    return {
        "message": "AI Research Assistant API is running",
        "status": "online"
    }


# ==========================================
# 6. START NEW RESEARCH
# ==========================================


@app.post("/api/research")
def start_research(request: ResearchRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Research question cannot be empty."
        )

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = research_agent.invoke(
            {"user_request": question},
            config=config
        )

        return format_result(result, thread_id)

    except Exception as error:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 7. HUMAN REVIEW AND GRAPH RESUMPTION
# ==========================================

@app.post("/api/research/{thread_id}/review")
def submit_review(
    thread_id: str,
    request: ReviewRequest
):

    import traceback

    decision = request.decision.lower().strip()

    if decision not in ["approve", "revise"]:
        raise HTTPException(
            status_code=400,
            detail="Decision must be approve or revise."
        )

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:

        result = research_agent.invoke(
            Command(
                resume={
                    "decision": decision,
                    "feedback": request.feedback
                }
            ),
            config=config
        )

        return format_result(result, thread_id)

    except Exception as error:

        print("\n========== REVIEW ERROR ==========")
        traceback.print_exc()
        print("==================================\n")

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

# ==========================================
# 8. GET RESEARCH STATE
# ==========================================

@app.get("/api/research/{thread_id}")
def get_research(thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:

        snapshot = research_agent.get_state(config)

        if not snapshot.values:

            raise HTTPException(
                status_code=404,
                detail="Research session not found."
            )

        state = snapshot.values

        return {
            "thread_id": thread_id,
            "status": state.get("status"),
            "question": state.get("user_request"),
            "research_summary": state.get(
                "research_summary"
            ),
            "sources": state.get("sources", []),
            "claims": state.get("claims", []),
            "verification_results": state.get(
                "verification_results", []
            ),
            "conflict_analysis": state.get(
                "conflict_analysis", {}
            ),
            "final_report": state.get("final_report")
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
