import re
from enum import StrEnum, auto


def chunk_fixed(text, size=200):
    return [text[i:i + size] for i in range(0, len(text), size)]


def chunk_sliding(text, size=200, step=100):
    return [text[i:i + size] for i in range(0, len(text) - size + 1, step)]


class ChunkingStrategy(StrEnum):
    FIXED = auto()
    SLIDING = auto()


CHUNKING = {
    ChunkingStrategy.FIXED: chunk_fixed,
    ChunkingStrategy.SLIDING: chunk_sliding,
}


def clean_text_1(text):
    return text.replace('\n', ' ')


def clean_text_2(text: str) -> str:
    # save paragraph boundaries
    text = re.sub(r'\n{2,}', '<<PARA>>', text)
    # remove single newlines (PDF artifact)
    text = re.sub(r'\n', ' ', text)
    # restore paragraph boundaries as double newline
    text = text.replace('<<PARA>>', '\n\n')
    # remove multiple spaces
    text = re.sub(r' +', ' ', text)
    return text.strip()
