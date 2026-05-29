import ollama

MODEL = 'nomic-embed-text'


def embed(text):
    return ollama.embed(model=MODEL, input=[text])['embeddings'][0]


def embed_chunks(chunks: list[str]) -> dict[str, list[float]]:
    embeddings = ollama.embed(model=MODEL, input=chunks)['embeddings']
    return {k: v for k, v in zip(chunks, embeddings)}
