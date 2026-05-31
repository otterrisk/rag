#!/usr/bin/env python3

from pathlib import Path

from src.chunking import clean_text_2, chunk_fixed, chunk_sliding
from src.embedding import MODEL, embed_chunks
from src.vectorstore import build_collection

DATA_DIR = "data/texts"

chunking = {
    "fixed": chunk_fixed,
    "sliding": chunk_sliding,
}


def create_records(dir_path: str, strategy: str):
    if strategy not in chunking:
        raise ValueError(f"Invalid strategy: {strategy}")
    result = []
    for path in Path(dir_path).glob('02*.txt'):
        print(f"Processing path: {path}")
        text = clean_text_2(path.read_text())
        chunks = chunking[strategy](text)
        embeddings = list(embed_chunks(chunks).values())
        ids = [f"{path.stem}_{i}" for i in range(len(chunks))]
        metadata = [{"source": path.name, "strategy": strategy} for _ in range(len(chunks))]
        result.append({"ids": ids, "documents": chunks, "embeddings": embeddings, "metadatas": metadata})
    return result


def main():
    for strategy in chunking:
        print(f"Using strategy: {strategy}")
        records = create_records(DATA_DIR, strategy)
        build_collection(records, strategy, MODEL)


if __name__ == "__main__":
    main()
