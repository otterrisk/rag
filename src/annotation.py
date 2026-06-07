def find_relevant_chunks(collection, quote: str, filename: str, match_length: int = 50) -> list[str]:
    """
    Returns a list of chunk_ids, whose text contains the first match_length characters
    of the quote. Chunks are filtered by source filename.
    """
    anchor = quote[:match_length]

    results = collection.get(
        where={"source": filename},
        include=["documents"]
    )

    relevant_ids = []
    for chunk_id, document in zip(results["ids"], results["documents"]):
        if anchor in document:
            relevant_ids.append(chunk_id)

    return relevant_ids
