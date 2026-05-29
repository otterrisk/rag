#!/usr/bin/env python3

import sys
from pathlib import Path

from src.chunking import chunk_fixed, chunk_sliding, clean_text_2
from src.embedding import embed_chunks
from src.io import pickle_dump

inp_path, strategy, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

text = clean_text_2(Path(inp_path).read_text())
chunk_fn = chunk_fixed if strategy == "fixed" else chunk_sliding
chunks = chunk_fn(text)
chunks_with_embeddings = embed_chunks(chunks)
pickle_dump(chunks_with_embeddings, Path(out_path))
print(f"{strategy} {len(chunks_with_embeddings)} chunks:embeddings → {out_path}")
