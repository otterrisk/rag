from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from src.embedding import embed
from src.pipeline import from_text_file

DB_PATH = Path(__file__).parent.parent / "data" / "chromadb"


def create_records(dir_path: str, strategy: str):
    result = []
    for path in Path(dir_path).glob('*.txt'):
        print(f"Processing path: {path}")
        chunks, embeddings = from_text_file(str(path), strategy)
        ids = [f"{path.stem}_{i}" for i in range(len(chunks))]
        metadata = [{"source": path.name, "strategy": strategy} for _ in range(len(chunks))]
        result.append({"ids": ids, "documents": chunks, "embeddings": embeddings, "metadatas": metadata})
    return result


def build_collection(records, strategy, model):
    client = chromadb.PersistentClient(path=DB_PATH)
    name = collection_name(strategy, model)
    try:
        client.delete_collection(name)
    except NotFoundError:
        pass
    collection = client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )
    for record in records:
        collection.add(**record)
    return collection


def get_collection(strategy: str, model: str):
    client = chromadb.PersistentClient(path=DB_PATH)
    return client.get_collection(collection_name(strategy, model))


def collection_name(strategy: str, model: str) -> str:
    return f"{strategy}_{model}"


def query_collection(collection, query_text, top_k):
    query_embedding = embed(query_text)
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )
