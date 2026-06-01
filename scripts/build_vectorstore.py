#!/usr/bin/env python3

from src.chunking import CHUNKING
from src.embedding import MODEL
from src.vectorstore import build_collection, create_records

DATA_DIR = "data/texts"


def main():
    for strategy in CHUNKING:
        print(f"Using strategy: {strategy}")
        records = create_records(DATA_DIR, strategy)
        build_collection(records, strategy, MODEL)


if __name__ == "__main__":
    main()
