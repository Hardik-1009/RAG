import os

from dotenv import load_dotenv
from google import genai

from src.schemas import CVProfile, JobDescription


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


MODEL_NAME = "gemini-3.5-flash-lite"


def extract_cv_profile(cv_text):

    prompt = """
You are an expert resume parser.

Extract structured information from the CV provided below.

Rules:

1. Only extract information explicitly present in the CV.

2. Do not invent skills, projects, technologies, education,
   responsibilities, or experience.

3. Preserve the original meaning of project descriptions.

4. Extract each project separately.

5. Identify technologies explicitly mentioned for each project.

6. Extract all professional experience separately, including:
   - Internships
   - Full-time employment
   - Part-time employment
   - Research positions
   - Other relevant professional roles

7. For each experience entry, extract:
   - Company or organization
   - Job title / role
   - Type of experience
   - Description of responsibilities and work performed
   - Technologies, tools, or methods explicitly mentioned

8. Classify the experience type as one of:
   - Internship
   - Full-time
   - Part-time
   - Research
   - Other

9. Do not treat projects as professional experience unless
   the CV explicitly presents them as employment or a formal role.

10. If information is not present, leave the corresponding
    field empty.

11. Keep experience descriptions concise while preserving
    the important details from the CV.

CV:
""" + cv_text

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": CVProfile,
        },
    )

    return response.parsed


def extract_job_description(jd_text):

    prompt = """
You are an expert job-description parser.

Extract the requirements from the job description provided below.

Rules:
1. Only extract information explicitly present in the job description.
2. Do not invent requirements.
3. Separate required skills from preferred skills.
4. Extract responsibilities separately.
5. Extract qualifications separately.

Job Description:
""" + jd_text

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": JobDescription,
        },
    )

    return response.parsed