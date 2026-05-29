from src.embedding import embed
from src.similarity import cosine_sim


def search(query, store, top_k=5):
    q_emb = embed(query)
    scores = [(text, cosine_sim(q_emb, emb)) for text, emb in store.items()]
    return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]
