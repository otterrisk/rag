from src.annotation import find_all_relevant
from src.chunking import ChunkingStrategy
from src.io import golden_dataset
from src.vectorstore import get_collection, query_collection


def recall_at_k(relevant: list[str], retrieved: list[str], k: int) -> float:
    if not relevant:
        return 0.0
    return len(set(relevant) & set(retrieved[:k])) / len(relevant)


def mean_reciprocal_rank(relevant: list, retrieved: list) -> float:
    for rank, chunk_id in enumerate(retrieved, start=1):
        if chunk_id in set(relevant):
            return 1.0 / rank
    return 0.0


def mean(vals: list[float]) -> float:
    if not vals:
        return 0.0
    return sum(vals) / len(vals)


def metrics(strategy: ChunkingStrategy, top_k: int):
    collection = get_collection(strategy)
    rak, mrr = [], []
    for record in list(golden_dataset()):
        if record["type"] == "negative":
            continue
        question = record["question"]
        refs = [(r["quote"], r["filename"]) for r in record["sources"]]
        relevant = find_all_relevant(collection, refs)
        retrieved = query_collection(collection, question, top_k=top_k)["ids"][0]
        rak.append(recall_at_k(relevant, retrieved, top_k))
        mrr.append(mean_reciprocal_rank(relevant, retrieved))
    return rak, mrr
