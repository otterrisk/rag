import ollama

MODEL = 'nomic-embed-text'


def embed(text: str, model: str = MODEL) -> list[float]:
    return ollama.embed(model=model, input=[text])['embeddings'][0]


def embed_chunks(chunks: list[str], model: str = MODEL) -> list[list[float]]:
    return ollama.embed(model=model, input=chunks)['embeddings']
