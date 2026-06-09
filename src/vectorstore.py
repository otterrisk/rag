from pathlib import Path

import chromadb

from src.chunking import clean_text_2, CHUNKING
from src.embedding import embed, embed_chunks
from src.params import RetrievalParams

DB_PATH = Path(__file__).parent.parent / "data" / "chromadb"


def create_records(dir_path: str, p: RetrievalParams):
    result = []
    for path in Path(dir_path).glob('*.txt'):
        print(f"Reading: '{path}'")
        text = clean_text_2(path.read_text())
        print(f"Text length: {len(text)}")
        print(f"Chunking: strategy='{p.strategy}', {p.params}")
        chunks = CHUNKING[p.strategy](text=text, **p.params)
        print(f"Number of chunks: {len(chunks)}")
        print(f"Embedding: model='{p.model}'")
        embeddings = embed_chunks(chunks, p.model)
        print(f"Number of embeddings: {len(embeddings)}")
        ids = [f"{path.stem}_{i}" for i in range(len(chunks))]
        metadata = [{"source": path.name, **p} for _ in range(len(chunks))]
        result.append({"ids": ids, "documents": chunks, "embeddings": embeddings, "metadatas": metadata})
        print("---")
    return result


def build_collection(records, p: RetrievalParams):
    client = chromadb.PersistentClient(path=DB_PATH)
    name = collection_name(p)
    collection = client.create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )
    for record in records:
        collection.add(**record)
    return collection


def get_collection(p: RetrievalParams):
    client = chromadb.PersistentClient(path=DB_PATH)
    return client.get_collection(collection_name(p))


def collection_name(p: RetrievalParams) -> str:
    step = f"_step{p.params.step}" if p.params.step else ""
    return f"{p.strategy}_size{p.params.size}{step}_{p.model}"


def query_collection(collection, query_text, top_k):
    query_embedding = embed(query_text)
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )
