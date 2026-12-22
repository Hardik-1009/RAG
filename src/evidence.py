def build_evidence(requirement, results):

    evidence = []

    for result in results:

        chunk = result["chunk"]

        evidence.append({
            "requirement": requirement,
            "title": chunk["title"],
            "type": chunk["type"],
            "text": chunk["text"],
            "similarity": result["score"]
        })

    return evidence