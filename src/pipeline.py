from src.pdf_parser import extract_text_from_pdf
from src.text_cleaner import clean_text

from src.llm import (
    extract_cv_profile,
    extract_job_description
)

from src.chunker import create_cv_chunks
from src.embeddings import create_embeddings
from src.vector_store import create_index
from src.retriever import retrieve_for_requirement
from src.evidence import build_evidence

from src.final_analysis import generate_career_analysis


def analyze_cv_and_jd(cv_file, jd_file):

    # =====================================
    # 1. Extract text from CV
    # =====================================

    cv_text = extract_text_from_pdf(cv_file)
    cv_text = clean_text(cv_text)


    # =====================================
    # 2. Extract text from JD
    # =====================================

    jd_text = extract_text_from_pdf(jd_file)
    jd_text = clean_text(jd_text)


    # =====================================
    # 3. Structure CV and JD using Gemini
    # =====================================

    cv_profile = extract_cv_profile(cv_text)

    job_description = extract_job_description(jd_text)


    # =====================================
    # 4. Create CV chunks
    # =====================================

    cv_chunks = create_cv_chunks(cv_profile)


    # =====================================
    # 5. Create embeddings
    # =====================================

    embeddings = create_embeddings(cv_chunks)


    # =====================================
    # 6. Create FAISS index
    # =====================================

    index = create_index(embeddings)


    # =====================================
    # 7. Retrieve evidence for each
    #    JD requirement
    # =====================================

    all_evidence = []
  
    requirements = (
        job_description.required_skills
        + job_description.preferred_skills
        + job_description.responsibilities
        + job_description.qualifications
    )

    for requirement in requirements:

        results = retrieve_for_requirement(
            requirement,
            index,
            cv_chunks,
            top_k=3
        )

        evidence = build_evidence(
            requirement,
            results
        )

        all_evidence.extend(evidence)


    # =====================================
    # 8. Final Gemini analysis
    # =====================================

    career_analysis = generate_career_analysis(
        job_description,
        all_evidence,
        cv_profile.experience
    )

    return career_analysis