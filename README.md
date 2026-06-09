# Local RAG Pipeline on AI Research Papers

A from-scratch implementation of a Retrieval-Augmented Generation pipeline
built on arXiv papers about RAG, embeddings, and LLM evaluation.
Work in progress - see roadmap below.

## What it does (so far)

- Downloads arXiv papers and converts them to text
- Chunks documents using fixed-size and sliding-window strategies
- Embeds chunks locally with `nomic-embed-text` via Ollama (no GPU required)
- Semantic search over embedded corpus using cosine similarity

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) with `nomic-embed-text`, `mxbai-embed-large` pulled
- `pdftotext` - part of poppler: `sudo apt install poppler-utils`

## Setup

```bash
git clone https://github.com/repo
cd repo
uv pip install -e .
ollama pull nomic-embed-text
ollama pull mxbai-embed-large
```

## Usage

```bash
# 1. Download papers
python scripts/download_papers.py

# 2. Convert PDFs to text
make texts

# 3. Chunk texts and create embeddings
make embeddings
```

## Project structure

    scripts/    # CLI entry points
    src/        # core logic (chunking, embeddings)
    tests/      # tests
    notebooks/  # exploration and experiments
    data/       # generated, not tracked in git

## Roadmap

- [x] Embeddings and cosine similarity from scratch
- [x] Chunking pipeline (fixed + sliding window)
- [x] Local embedding with nomic-embed-text
- [ ] Semantic search and retrieval
- [ ] RAG pipeline (retrieval + generation)
- [ ] Evaluation with RAGAS
- [ ] FastAPI service
- [ ] Docker Compose

## Known Limitations

**PDF parsing quality:** `pdftotext` treats the entire document as flat text,
including appendices, bibliographies, and example prompts embedded in papers.
This introduces noise into the corpus — e.g. a paper about RAG evaluation
(yan2024_crag) contains an appendix with sample QA pairs that get indexed
alongside the actual content, confusing retrieval.

Potential mitigations (not implemented):
- Section-aware parsing (e.g. PyMuPDF with layout analysis)
- Filtering chunks below a similarity threshold before passing to LLM
- Using arXiv LaTeX source instead of PDF