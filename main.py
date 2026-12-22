from src.pdf_parser import extract_text_from_pdf
from src.text_cleaner import clean_text
from src.embeddings import create_embeddings
from src.vector_store import create_index
from src.embeddings import model
from src.vector_store import search
from src.retriever import retrieve_for_requirement
from src.evidence import build_evidence
from src.final_analysis import generate_career_analysis

from src.llm import (
    extract_cv_profile,
    extract_job_description
)


# -------------------------
# File paths
# -------------------------

cv_path = "data/sample/resume.pdf"
jd_path = "data/sample/job_description.pdf"


# -------------------------
# Extract PDF text
# -------------------------

cv_pages = extract_text_from_pdf(cv_path)
jd_pages = extract_text_from_pdf(jd_path)


# -------------------------
# Clean text
# -------------------------

for page in cv_pages:
    page["text"] = clean_text(page["text"])


for page in jd_pages:
    page["text"] = clean_text(page["text"])


# -------------------------
# Combine pages
# -------------------------

cv_text = "\n\n".join(
    page["text"]
    for page in cv_pages
)

jd_text = "\n\n".join(
    page["text"]
    for page in jd_pages
)


# -------------------------
# Extract structured data
# -------------------------

cv_profile = extract_cv_profile(cv_text)

job_description = extract_job_description(jd_text)


# -------------------------
# Display results
# -------------------------

print("\n========== STRUCTURED CV ==========")

print(cv_profile.model_dump_json(indent=2))


print("\n========== STRUCTURED JOB DESCRIPTION ==========")

print(job_description.model_dump_json(indent=2))



from src.chunker import create_cv_chunks


cv_chunks = create_cv_chunks(cv_profile)


print("\n========== CV CHUNKS ==========")

for i, chunk in enumerate(cv_chunks):

    print(f"\n--- Chunk {i} ---")
    print(chunk["text"])
    print("Type:", chunk["type"])
    print("Title:", chunk["title"])


    # -------------------------
# Create embeddings
# -------------------------

embeddings = create_embeddings(cv_chunks)


print("\nEmbedding shape:")
print(embeddings.shape)


# -------------------------
# Create FAISS index
# -------------------------

index = create_index(embeddings)


print("\nFAISS index created.")
print("Number of vectors:", index.ntotal)


# -------------------------
# Test retrieval
# -------------------------

query = "Experience with NLP and text classification"

query_embedding = model.encode(
    query,
    normalize_embeddings=True
)

results = search(
    index,
    query_embedding,
    cv_chunks,
    top_k=3
)


print("\n========== RETRIEVAL RESULTS ==========")

for result in results:

    print("\nScore:", result["score"])
    print(result["chunk"]["text"])


# -------------------------
# Retrieve CV evidence
# -------------------------

print("\n========== JD → CV RETRIEVAL ==========")

for requirement in job_description.required_skills:

    print("\nRequirement:")
    print(requirement)

    results = retrieve_for_requirement(
        requirement,
        index,
        cv_chunks,
        top_k=3
    )

    for result in results:

        print("\nScore:", round(result["score"], 3))
        print(result["chunk"]["text"])


all_evidence = []

for requirement in job_description.required_skills:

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


   # -------------------------
# Final Career Analysis
# -------------------------

career_analysis = generate_career_analysis(
    job_description,
    all_evidence
)


# -------------------------
# Calculate deterministic score
# -------------------------

score_map = {
    "Strong": 1.0,
    "Partial": 0.5,
    "Weak": 0.25,
    "Missing": 0.0
}


scores = []

for item in career_analysis.requirement_analysis:

    score = score_map.get(
        item.match_strength,
        0.0
    )

    scores.append(score)


if scores:

    overall_score = (
        sum(scores) / len(scores)
    ) * 100

else:

    overall_score = 0


career_analysis.overall_match = round(
    overall_score
)


print("\n========== FINAL CAREER ANALYSIS ==========")

print(
    career_analysis.model_dump_json(
        indent=2
    )
)

