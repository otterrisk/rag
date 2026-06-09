#!/bin/bash

uv run python -c "
import chromadb
client = chromadb.PersistentClient(path='data/chromadb')
for c in client.list_collections():
    print(f'{c.name}: {c.count()} documents')
"
