import chromadb
from chromadb.errors import NotFoundError

DB_PATH = "data/chromadb"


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
