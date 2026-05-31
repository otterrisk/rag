#!/usr/bin/env python3

from pathlib import Path

from src.chunking import CHUNKING
from src.embedding import MODEL
from src.pipeline import from_text_file
from src.vectorstore import build_collection

DATA_DIR = "data/texts"


def create_records(dir_path: str, strategy: str):
    result = []
    for path in Path(dir_path).glob('*.txt'):
        print(f"Processing path: {path}")
        chunks, embeddings = from_text_file(str(path), strategy)
        ids = [f"{path.stem}_{i}" for i in range(len(chunks))]
        metadata = [{"source": path.name, "strategy": strategy} for _ in range(len(chunks))]
        result.append({"ids": ids, "documents": chunks, "embeddings": embeddings, "metadatas": metadata})
    return result


def main():
    for strategy in CHUNKING:
        print(f"Using strategy: {strategy}")
        records = create_records(DATA_DIR, strategy)
        build_collection(records, strategy, MODEL)


if __name__ == "__main__":
    main()
