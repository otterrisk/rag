#!/usr/bin/env python3

import sys

from src.io import pickle_dump
from src.pipeline import from_text_file

inp_path, strategy, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

chunks, embeddings = from_text_file(inp_path, strategy)
pickle_dump(dict(zip(chunks, embeddings)), out_path)
print(f"{strategy} chunks({len(chunks)}):embeddings({len(embeddings)}) → {out_path}")
