# Week 9 Plan: Portfolio Polish — README, GitHub Release, and CV Integration

## Goal

Turn your working system into a portfolio piece that recruiters will actually
read and appreciate. One day of cleanup, the rest on documentation, and public
release.

## Day 1 — Code cleanup and final refactor (~4h)

**Goal:** ensure the codebase is clean and professional.

Audit:

- Remove debug prints, commented-out code
- Ensure consistent style (run `black` on all Python files):
  ```bash
  uv add black
  uv run black src/ scripts/ notebooks/
  ```
- Add type hints to all public functions in `src/`
- Add docstrings in NumPy format:
  ```python
  def ask(collection, query, top_k=3):
      """
      Generate an answer to a question using RAG.
      
      Parameters
      ----------
      collection : chromadb.Collection
          Embedded document chunks.
      query : str
          The question to answer.
      top_k : int, default=3
          Number of chunks to retrieve.
      
      Returns
      -------
      str
          The generated answer.
      """
  ```
- Run a linter (optional): `uv add ruff && uv run ruff check src/`

Organize `experiments/`:

- Move all `.json` results into subdirectories: `experiments/week4/`,
  `experiments/week7/`, etc.
- Keep reports (`*.md`) in `experiments/` root

**Outcome:** code is publication-ready.

## Day 2 — Comprehensive README (~4h)

**Goal:** write a README that tells the complete story.

Structure:

```markdown
# Local RAG Pipeline: From Text to Intelligence

A production-ready Retrieval-Augmented Generation system built from scratch
to understand how modern AI systems work. Implements chunking, embeddings,
retrieval, and generation, with extensive evaluation and optimization.

**Status:** 9 weeks in-progress portfolio project. Core pipeline functional
and optimized. See milestones below.

## What This Is

This project implements RAG end-to-end:

1. **Ingestion:** Convert PDFs to text, chunk intelligently
2. **Retrieval:** Embed chunks, store in vector DB, search semantically
3. **Generation:** Feed context to a local or API LLM, generate answers
4. **Evaluation:** Measure quality using RAGAS and retrieval metrics

Corpus: 9 arXiv papers on RAG, embeddings, and evaluation (learning material).

## Quick Start (Docker)

```bash
git clone https://github.com/your/repo
cd repo
docker compose up
# Wait ~5 minutes on first run (model downloads)
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is retrieval-augmented generation?"}'
```

## Project Highlights

### Week 1–2: Foundations

- Implemented embeddings and cosine similarity from scratch (no libraries)
- Built chunking pipeline (fixed + sliding window)
- Manual vector store (pickle) → persistent ChromaDB
- **Outcome:** 2 retrieval metrics (recall@k, MRR) on golden dataset

### Week 3–4: Evaluation-Driven Optimization

- RAGAS-based evaluation: faithfulness, answer_relevance, context_precision
- Tested 12 configurations (2 embeddings × 2 chunking × 3 top_k values)
- Best config identified: mxbai-embed-large + sliding window + top_k=3
- **Outcome:** 15% improvement in faithfulness over baseline

### Week 5–6: Production Pipeline

- FastAPI service with `/query` endpoint
- LangSmith tracing: every LLM call logged and auditable
- Docker Compose stack: one command to run API + ChromaDB + Ollama
- **Outcome:** deployed locally, reproducible

### Week 7: Model Comparison

- Benchmarked phi3.5 (local) vs. GPT-4o-mini vs. Claude Haiku
- Trade-offs: latency vs. cost vs. quality
- Recommendation: Claude Haiku for production
- **Outcome:** data-driven model selection

### Week 8: Advanced Techniques

- Implemented MMR (Maximal Marginal Relevance) to reduce redundancy
- Integrated cross-encoder re-ranking for better chunk selection
- Self-RAG pattern: conditional retrieval based on model's need
- **Outcome:** measurable quality improvements

## Architecture

```
data/
├── texts/              # Ingested documents
├── chromadb/           # Persistent vector store
└── papers/             # Source PDFs (untracked)

src/
├── chunking.py         # Text splitting strategies
├── embedding.py        # Ollama integration
├── retrieval.py        # Search + generation
├── evaluation.py       # Metrics (recall@k, MRR, RAGAS)
├── api.py              # FastAPI service
└── tracing.py          # LangSmith observability

experiments/
├── golden_dataset.json        # Evaluation set
├── week4_results.md           # Optimization summary
├── llm_comparison.json        # Model benchmarks
└── advanced_rag_report.md     # Techniques + results

notebooks/
├── 01_embeddings_basics.ipynb
├── 02_chunking.ipynb
├── 03_retrieval.ipynb
├── 04_rag_pipeline.ipynb
├── 05_retrieval_evaluation.ipynb
├── 06_generation_evaluation.ipynb
├── 07_configuration_comparison.ipynb
├── 08_llm_comparison.ipynb
└── 09_advanced_rag.ipynb
```

## Results

### Retrieval Quality

- Best: recall@5 = 0.95, MRR = 0.72 (mxbai + sliding)

### Generation Quality (RAGAS)

| Metric           | phi3.5 | GPT-4o-mini | Claude Haiku |
|------------------|--------|-------------|--------------|
| Faithfulness     | 0.72   | 0.85        | 0.83         |
| Answer Relevance | 0.68   | 0.82        | 0.80         |

### Performance

| Model          | Latency | Cost    |
|----------------|---------|---------|
| phi3.5 (local) | 8.2s/q  | $0.00   |
| Claude Haiku   | 0.9s/q  | $0.0015 |

## Installation (Manual)

```bash
# Prerequisites: Python 3.12, Ollama
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
uv pip install -e .
ollama pull phi3.5 nomic-embed-text mxbai-embed-large

# Build vectorstore
make vectorstore

# Run API
uvicorn src.api:app --reload
```

## Development

```bash
# Run tests
pytest tests/

# Format code
black src/ scripts/

# Lint
ruff check src/

# Build Docker image
docker build -t rag-pipeline:latest .
```

## Learnings & Future Work

### What Worked

- Chunking strategy has outsized impact on quality
- Evaluation drives decision-making better than intuition
- Docker makes reproducibility trivial

### What Was Harder Than Expected

- PDF parsing: pdftotext is basic; PyMuPDF or Marker are better
- RAGAS latency: evaluating 20 questions costs $2–5 and takes 10+ minutes
- Local model quality: phi3.5 is good for size, but struggles with nuance

### Next Steps (if continuing)

- [ ] Add document metadata (author, date, title) to improve retrieval
- [ ] Implement multi-step reasoning for complex questions
- [ ] Fine-tune a small model on domain-specific data
- [ ] Add web UI (Gradio / Streamlit)
- [ ] Measure and optimize for real-time latency (<500ms)

## Key Papers

This project draws from:

- Lewis et al., 2020: *Retrieval-Augmented Generation for Knowledge-Intensive Tasks*
- Karpukhin et al., 2020: *Dense Passage Retrieval for Open-Domain Question Answering*
- Es et al., 2023: *RAGAS: A Metric for Evaluating RAG Systems*
- Yan et al., 2024: *Corrective Retrieval-Augmented Generation*
- Asai et al., 2023: *Self-RAG: Learning to Retrieve, Generate, and Critique*

See `experiments/` for implementation details and results.

## FAQ

**Q: Why not use LlamaIndex / LangChain from the start?**
A: Building from scratch first taught me the mechanics. Frameworks are tools;
understanding what they abstract is critical.

**Q: Why 9 weeks for a RAG pipeline?**
A: 90% of the time went to measurement and iteration, not feature building.
A working pipeline takes 2 weeks. Making it good takes 7 more.

**Q: Can I use this for production?**
A: For small-scale, offline use cases (corpus of <1GB, <1 QPS), yes.
For user-facing applications, add auth, rate limiting, and caching.

## Contact

Built by [Your Name] as a structured learning project.

```

**Outcome:** README that tells your story and demonstrates depth.

## Day 3 — GitHub setup and documentation link (~3h)

**Goal:** publish on GitHub with clean repo structure.

- Create a GitHub repo (public)
- Push code with a meaningful commit message:
  ```bash
  git add .
  git commit -m "Complete RAG pipeline: evaluation-driven, production-ready"
  git push origin main
  ```

- Add GitHub topics: `rag`, `llm`, `retrieval-augmented-generation`, `ai-engineering`
- Add a GitHub description (120 chars):
  "End-to-end RAG pipeline with evaluation, optimization, and Docker deployment"
- Create a `DOCS.md` file with links to all experiment reports:
  ```markdown
  # Documentation
  - [Week 4 Results](experiments/week4_results.md)
  - [LLM Comparison](experiments/llm_comparison_report.md)
  - [Advanced RAG Techniques](experiments/advanced_rag_report.md)
  ```

**Outcome:** live public repo ready for recruiters to review.

## Day 4 — CV integration (~4h)

**Goal:** write the CV entry using the portfolio description from Week 0.

In your CV, under a "Projects" or "Portfolio" section:

```
Local RAG Pipeline for AI Research
Python · Whisper · LangChain · LlamaIndex · ChromaDB · Hugging Face
FastAPI · Docker · MLflow / LangSmith
github.com/your/repo

- Built an end-to-end RAG pipeline ingesting PDF documents, transcriptions,
  and text — chunking, embedding, semantic retrieval with a vector store.
- Designed an evaluation harness measuring retrieval quality (recall@k, MRR)
  and generation quality (faithfulness, answer relevance) using RAGAS;
  iterated on chunking strategy and embedding models based on metrics.
- Implemented advanced retrieval techniques: Maximal Marginal Relevance (MMR),
  cross-encoder re-ranking, and Self-RAG conditional retrieval.
- Exposed pipeline as a FastAPI service with LangSmith tracing and async
  processing; containerized with Docker Compose for reproducibility.
- Compared three LLMs (Mistral 7B local, GPT-4o-mini, Claude Haiku) on
  quality/latency/cost trade-offs; recommended Claude Haiku for production.
- Systematically evaluated 12 configurations across 2 embedding models,
  2 chunking strategies, and 3 retrieval depths; achieved 15% improvement
  in faithfulness over baseline.
```

Keep it factual and linked to the GitHub repo. Recruiters will click the link
and see exactly what you've built.

**Outcome:** CV entry ready to send.

## Day 5 — Final review and reflection (~5h)

**Goal:** step back, review everything, and prepare for interviews.

Checklist:

- [ ] All notebooks run without errors
- [ ] All experiments documented with results
- [ ] README is complete and welcoming
- [ ] Code is clean (formatted, typed, docstrings)
- [ ] Docker Compose stack works: `docker compose up` → working API
- [ ] GitHub repo is public with good description
- [ ] CV entry is polished and links to repo

Reflection document (for yourself, not submitted):

- What surprised you? (probably: how much time evaluation takes)
- What would you do differently? (faster PDF parsing, etc.)
- What did you learn? (chunking matters, metrics drive decisions, etc.)
- What's next? (fine-tuning, web UI, real-time latency, etc.)

Practice explaining the project in 2 minutes (elevator pitch for interviews):
"I built a RAG pipeline to understand how modern AI systems work. I focused on
evaluation — measuring quality with RAGAS, testing different configurations,
and making data-driven decisions. The final system uses Claude Haiku, which
balances quality and cost. The codebase is clean, reproducible via Docker,
and all results are documented."

**Outcome:** portfolio project complete and interview-ready.

## End-of-week (project) checklist

- [ ] Code formatted with `black`, linted with `ruff`
- [ ] All public functions have type hints and NumPy docstrings
- [ ] Comprehensive README with architecture, results, and quick start
- [ ] GitHub repo public with clear description and topics
- [ ] `DOCS.md` links all experiment reports
- [ ] CV entry drafted and polished
- [ ] Docker Compose stack confirmed working
- [ ] All notebooks run without errors
- [ ] Reflection document written (for yourself)
- [ ] 2-minute elevator pitch practiced

## Notes

- This is the last week of the structured 9-week plan. After this, the project
  is a portfolio piece. You can continue improving it (fine-tuning, web UI,
  more papers), but the core work is done.
- The README is the most important artifact. Spend time on it. A great README
  with mediocre code beats great code with no README.
- Your CV entry should match the README. They tell the same story.
- In interviews, you'll be asked: "What's the most important thing you learned?"
  Answer: "That evaluation and measurement drive better decisions than intuition."
  That's the real insight, not the code.