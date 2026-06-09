#!/usr/bin/env python3

from chromadb.errors import NotFoundError

from src.params import RETRIEVAL_PARAMS
from src.vectorstore import build_collection, create_records, get_collection, collection_name

DATA_DIR = "data/texts"


def main():
    for p in RETRIEVAL_PARAMS:
        try:
            get_collection(p)
            print(f"Skipping collection '{collection_name(p)}', already exists")
        except NotFoundError:
            print(f"Creating collection '{collection_name(p)}'")
            records = create_records(DATA_DIR, p)
            build_collection(records, p)


if __name__ == "__main__":
    main()
