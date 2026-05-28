def chunk_fixed(text, size=200):
    return [text[i:i + size] for i in range(0, len(text), size)]


def chunk_sliding(text, size=200, step=100):
    return [text[i:i + size] for i in range(0, len(text) - size + 1, step)]
