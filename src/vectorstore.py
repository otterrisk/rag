from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from src.pipeline import from_text_file

DB_PATH = "data/chromadb"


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
    collection_name = f"{strategy}_{model}"
    try:
        client.delete_collection(collection_name)
    except NotFoundError:
        pass
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )
    for record in records:
        collection.add(**record)
    return collection
