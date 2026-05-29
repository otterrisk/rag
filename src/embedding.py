import ollama


def embed_chunks(chunks: list[str]) -> dict[str, list[float]]:
    embeddings = ollama.embed(model='nomic-embed-text', input=chunks)['embeddings']
    return {k: v for k, v in zip(chunks, embeddings)}
