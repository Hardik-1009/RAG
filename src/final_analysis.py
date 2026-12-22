import os

from dotenv import load_dotenv
from google import genai

from src.schemas import (
    CareerAnalysis,
    CareerAnalysisLLM,
    RequirementAnalysis
)


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_career_analysis(
    job_description,
    all_evidence,
    cv_experience
):

    # -------------------------
    # Prepare JD requirements
    # -------------------------

    requirements = "\n".join(
        f"- {requirement}"
        for requirement in job_description.required_skills
    )

    # -------------------------
    # Prepare retrieved evidence
    # -------------------------

    evidence_text = ""

    for item in all_evidence:

        evidence_text += (
            f"\nRequirement: {item['requirement']}\n"
            f"Source Type: {item['type']}\n"
            f"Source: {item['title']}\n"
            f"Similarity: {item['similarity']:.3f}\n"
            f"Evidence: {item['text']}\n"
            f"{'-' * 50}\n"
        )

    # -------------------------
    # Prompt
    # -------------------------

    prompt = f"""
You are a career intelligence assistant.

Analyze the candidate's CV against the job description.

JOB REQUIREMENTS:
{requirements}

RETRIEVED CV EVIDENCE:
{evidence_text}

Instructions:

1. Analyze every job requirement.

2. Use only the retrieved CV evidence provided above.

3. Do not invent skills, experience, projects, technologies,
   responsibilities, or achievements.

4. Classify each requirement as:
   - Strong
   - Partial
   - Weak
   - Missing

5. Identify the most relevant CV evidence for each requirement
   and provide its title.

6. The relevant evidence may come from:
   - Projects
   - Professional experience
   - Skills
   - Education

7. Use the exact title of the relevant evidence when possible.

8. Explain the match using the retrieved CV evidence.

9. Identify genuine skill gaps.

10. For every skill gap, explain why it is considered a gap
    based on the job description and retrieved CV evidence.

11. Recommend the 3 most relevant projects for this job.

12. For every recommended project, explain why it is relevant
    to the job requirements.

13. When professional experience is relevant, consider it
    alongside projects when determining match strength.

14. Keep the reasoning concise and evidence-based.

15. Do not claim that a skill is present unless supported by
    the retrieved CV evidence.

16. Do not create or reproduce the retrieved evidence as a
    separate field. The application will attach the actual
    retrieved evidence itself.

17. Calculate an overall CV–job match score from 0 to 100.

18. The overall score must evaluate the ENTIRE job description,
    not just individual required skills.

19. Consider all of the following:
    - Required skills
    - Preferred skills
    - Job responsibilities
    - Qualifications
    - Professional experience
    - Projects
    - Technical skills
    - Education

20. Give greater importance to explicitly required skills,
    core responsibilities, and mandatory qualifications.

21. Missing critical requirements must materially reduce the
    overall score.

22. Do not give a high score simply because the candidate has
    several related skills. Evaluate the overall fit against
    the complete job description.

23. Professional internships and full-time employment should
    be treated as valid evidence of relevant experience.

24. Provide a concise explanation for the overall score.

25. The score must be between 0 and 100.
"""

    # -------------------------
    # Generate LLM analysis
    # -------------------------

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": CareerAnalysisLLM,
        },
    )

    llm_result = response.parsed

    # -------------------------
    # Build evidence lookup
    # -------------------------

    evidence_lookup = {}

    for item in all_evidence:

        requirement = item["requirement"]

        if requirement not in evidence_lookup:
            evidence_lookup[requirement] = []

        evidence_lookup[requirement].append(
            item["text"]
        )

    # -------------------------
    # Build requirement analysis
    # -------------------------

    requirement_analysis = []

    for item in llm_result.requirement_analysis:

        evidence = evidence_lookup.get(
            item.requirement,
            []
        )

        evidence_text = "\n\n".join(evidence)

        requirement_analysis.append(
            RequirementAnalysis(
                requirement=item.requirement,
                match_strength=item.match_strength,
                relevant_evidence=item.relevant_evidence,
                reasoning=item.reasoning,
                evidence=evidence_text,
                skill_gap=item.skill_gap
            )
        )

    # -------------------------
    # Return final analysis
    # -------------------------

    return CareerAnalysis(
        overall_match=llm_result.overall_match,
        overall_reasoning=llm_result.overall_reasoning,
        requirement_analysis=requirement_analysis,
        skill_gaps=llm_result.skill_gaps,
        recommended_projects=llm_result.recommended_projects,
        experience=cv_experience
    ) 