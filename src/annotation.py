def normalize(text: str) -> str:
    return "".join(text.split())


def find_relevant1(collection, quote: str, filename: str, match_length: int = 50) -> list[str]:
    """
    Returns a list of chunk_ids, whose text contains the first match_length characters
    of the quote. Chunks are filtered by source filename.
    """
    anchor = normalize(quote[:match_length])
    results = collection.get(where={"source": filename}, include=["documents"])
    relevant_ids = []
    for id_, doc in zip(results["ids"], results["documents"]):
        if anchor in normalize(doc):
            relevant_ids.append(id_)
    return relevant_ids


def find_relevant(collection, quote, filename, match_length=50):
    # try different anchor starting positions
    normalized_quote = normalize(quote)
    results = collection.get(where={"source": filename}, include=["documents"])
    relevant_ids = []
    for id_, doc in zip(results["ids"], results["documents"]):
        normalized_doc = normalize(doc)
        # search for anchor starting at 0, 10, 20...
        for start in range(0, len(normalized_quote) - match_length, 10):
            anchor = normalized_quote[start:start + match_length]
            if anchor in normalized_doc:
                relevant_ids.append(id_)
                break
    return relevant_ids


def find_all_relevant(collection, refs: list[tuple[str, str]], match_length: int = 50) -> list[str]:
    relevant_ids = []
    for quote, filename in refs:
        relevant_ids.extend(find_relevant(collection, quote, filename, match_length))
    return list(set(relevant_ids))
