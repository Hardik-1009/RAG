import os

from dotenv import load_dotenv
from google import genai

from src.schemas import MatchResult


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-3.5-flash-lite"


def analyze_requirement(requirement, evidence):

    evidence_text = "\n\n".join(
        [
            f"Project: {item['project']}\n"
            f"Similarity: {item['similarity']:.3f}\n"
            f"Evidence: {item['text']}"
            for item in evidence
        ]
    )

    prompt = f"""
You are a career analysis assistant.

Analyze how well the candidate's CV supports the following
job requirement.

JOB REQUIREMENT:
{requirement}

RETRIEVED CV EVIDENCE:
{evidence_text}

Rules:
1. Use only the provided CV evidence.
2. Do not invent skills or experience.
3. Determine whether the requirement is strongly supported,
   partially supported, or not supported.
4. Identify the most relevant project.
5. Explain the reasoning briefly.
6. If there is no meaningful evidence, state that clearly.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": MatchResult,
        },
    )

    return response.parsed