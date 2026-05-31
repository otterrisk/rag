import ollama

MODEL = 'nomic-embed-text'


def embed(text: str) -> list[float]:
    return ollama.embed(model=MODEL, input=[text])['embeddings'][0]


def embed_chunks(chunks: list[str]) -> list[list[float]]:
    return ollama.embed(model=MODEL, input=chunks)['embeddings']
