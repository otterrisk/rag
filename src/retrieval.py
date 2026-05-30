import ollama

from src.embedding import embed
from src.similarity import cosine_sim


def search(query: str, store: dict[str, list[float]], top_k=5):
    if top_k < 1:
        return []
    q_emb = embed(query)
    scores = [(text, cosine_sim(q_emb, emb)) for text, emb in store.items()]
    return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]


def ask(query: str, store: dict[str, list[float]], top_k=3):
    chunks = search(query, store, top_k)
    context = "\n\n".join([c for c, _ in chunks]) if chunks else ""
    prompt = f"Use the context below to answer the question.\n\nContext:\n{context}\n\nQuestion: {query}"
    return ollama.generate(
        model="phi3.5",
        prompt=prompt,
        system="You are a concise assistant. Answer in 2-3 sentences.",
        options={"num_predict": 150},
    )["response"]
