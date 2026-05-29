import ollama

from src.embedding import embed
from src.similarity import cosine_sim


def search(query: str, store: dict[str, list[float]], top_k=5):
    q_emb = embed(query)
    scores = [(text, cosine_sim(q_emb, emb)) for text, emb in store.items()]
    return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]


def ask(query: str, store: dict[str, list[float]]):
    chunks = search(query, store, top_k=3)
    context = "\n\n".join([c[0] for c in chunks])
    prompt = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
    return ollama.generate(model="phi3.5", prompt=prompt)
