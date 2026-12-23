from pydantic import BaseModel
from typing import Literal

class ResearchPlan(BaseModel):
    research_goal: str
    key_questions: list[str]
    search_queries: list[str]
    important_aspects: list[str]


class ResearchSummary(BaseModel):
    summary: str
    major_findings: list[str]
    limitations: list[str]


class ResearchClaim(BaseModel):
    claim: str
    explanation: str
    supporting_source_ids: list[str]
    confidence: Literal["High", "Medium", "Low"]


class ClaimExtraction(BaseModel):
    claims: list[ResearchClaim]


class VerificationResult(BaseModel):
    claim: str
    status: Literal[
        "Supported",
        "Partially Supported",
        "Contradicted",
        "Unverified"
    ]
    explanation: str
    supporting_sources: list[str]
    contradicting_sources: list[str]
    confidence: Literal["High", "Medium", "Low"]


class VerificationOutput(BaseModel):
    verifications: list[VerificationResult]


class ConflictAnalysis(BaseModel):
    conflicts_detected: bool
    conflicts: list[str]
    uncertainties: list[str]
    overall_assessment: str