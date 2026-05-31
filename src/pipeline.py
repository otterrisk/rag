from pathlib import Path

from src.chunking import clean_text_2, CHUNKING
from src.embedding import embed_chunks


def from_text_file(file_path: str, strategy: str) -> tuple[list[str], list[list[float]]]:
    if strategy not in CHUNKING:
        raise ValueError(f"Invalid strategy: {strategy}")

    path = Path(file_path)
    text = clean_text_2(path.read_text())
    chunks = CHUNKING[strategy](text)
    embeddings = embed_chunks(chunks)
    return chunks, embeddings
