from src.embeddings import model
from src.vector_store import search


def retrieve_for_requirement(
    requirement,
    index,
    chunks,
    top_k=3,
    threshold=0.25
):

    query_embedding = model.encode(
        requirement,
        normalize_embeddings=True
    )

    results = search(
        index,
        query_embedding,
        chunks,
        top_k=top_k
    )

    results = [
        result
        for result in results
        if result["score"] >= threshold
    ]

    return results