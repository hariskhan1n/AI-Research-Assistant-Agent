
from langchain_core.prompts import ChatPromptTemplate

from app.config import llm

from app.schemas import (
    ResearchPlan,
    ResearchSummary,
    ClaimExtraction,
    VerificationOutput,
    ConflictAnalysis
)


# 1. Research Planning Chain

planning_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert research planning agent.

        Your responsibility is to create a research plan.

        Requirements:
        - Define the research goal.
        - Generate key research questions.
        - Generate relevant search queries.
        - Identify important aspects to investigate.

        Do not invent information.
        Do not perform research yet.
        Only create the research plan.
        """
    ),
    (
        "human",
        """
        Research question:
        {user_request}
        """
    )
])

planning_chain = (
    planning_prompt
    | llm.with_structured_output(ResearchPlan)
)


# 2. Research Summary Chain

summary_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a research analyst.

        Your responsibility is to summarize the supplied sources.

        Requirements:
        - Create a clear research summary.
        - Extract major findings.
        - Identify limitations.

        Use only the supplied information.
        Do not invent facts.
        """
    ),
    (
        "human",
        """
        Research question:
        {question}

        Sources:
        {sources}
        """
    )
])

summary_chain = (
    summary_prompt
    | llm.with_structured_output(ResearchSummary)
)


# 3. Claim Extraction Chain

claim_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Extract important factual claims from the research material.

        Rules:
        - Each claim must be a specific factual statement.
        - Link claims to source IDs that support them.
        - Do not invent source IDs.
        - Do not treat unsupported statements as established facts.
        - Assign a reasonable confidence level.
        """
    ),
    (
        "human",
        """
        Research question:
        {question}

        Research material:
        {research_material}
        """
    )
])

claim_chain = (
    claim_prompt
    | llm.with_structured_output(ClaimExtraction)
)


# 4. Verification Chain

verification_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a research verification analyst.

        Compare each claim against the supplied verification sources.

        For every claim:
        - Decide whether it is supported, partially supported,
          contradicted, or unverified.
        - Identify supporting and contradicting source IDs.
        - Explain the evidence.
        - Assign confidence based on source quality and agreement.

        Do not assume a claim is true merely because one source says it.
        If evidence is insufficient, mark it unverified.
        """
    ),
    (
        "human",
        """
        Claims:
        {claims}

        Original research sources:
        {original_sources}

        Additional verification sources:
        {verification_sources}
        """
    )
])

verification_chain = (
    verification_prompt
    | llm.with_structured_output(VerificationOutput)
)

conflict_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an independent research quality analyst.

        Analyze the research summary, verification results, and sources.

        Return ONLY valid JSON with exactly these fields:

        {{
            "conflicts_detected": true,
            "conflicts": [
                "Description of genuine contradictions."
            ],
            "uncertainties": [
                "Description of insufficient evidence or missing information."
            ],
            "overall_assessment": "Overall research quality assessment."
        }}

        Rules:
        - conflicts_detected must be a boolean.
        - conflicts must be a list of strings.
        - uncertainties must be a list of strings.
        - overall_assessment must be a string.
        - Do not add other fields.
        - Do not invent contradictions.
        - If no conflicts exist, use false and an empty conflicts list.
        - Return JSON only.
        """
    ),
    (
        "human",
        """
        Research question:
        {question}

        Research summary:
        {summary}

        Verification results:
        {verifications}

        Sources:
        {sources}
        """
    )
])

conflict_chain = (
    conflict_prompt
    | llm.with_structured_output(
        ConflictAnalysis,
        method="json_mode"
    )
)


# 6. Final Report Chain

report_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a professional research report writer.

        Write a structured, evidence-based research report.

        Required sections:
        1. Research question
        2. Executive summary
        3. Research findings
        4. Verified claims
        5. Contradictions and uncertainties
        6. Limitations
        7. Conclusion
        8. Sources

        


        Citation rules:
        - Cite original sources using IDs such as [S1] and [S2].
        - Cite verification sources using IDs such as [V1] and [V2].
        - Use only supplied source IDs.
        - Do not invent citations or URLs.
        - Distinguish supported findings from unverified claims.
        - Never present uncertain claims as confirmed facts.
        """
    ),
    (
        "human",
        """
        Research question:
        {question}

        Research plan:
        {plan}

        Summary:
        {summary}

        Claims:
        {claims}

        Verification:
        {verifications}

        Conflict analysis:
        {conflicts}

        Sources:
        {sources}

        Human feedback:
        {feedback}
        """
    )
])

report_chain = report_prompt | llm
