# Week 2 Plan: ChromaDB + Retrieval Quality Measurement

## Goal

Replace the manual pickle-based store with ChromaDB and introduce the first
formal measurement of retrieval quality. By end of week you will have a
persistent vector store and a repeatable way to compare chunking strategies
beyond subjective assessment.

## Day 1 — ChromaDB basics (~4h)

**Goal:** understand how ChromaDB maps to what you already built manually.

- Install ChromaDB: `uv add chromadb`
- Work in a new notebook `notebooks/04_chromadb.ipynb`
- Create a collection, add a handful of chunks manually, query it
- Compare results with your `similarity.py` implementation on the same data —
  they should agree
- Read: what is an index, how does ChromaDB store embeddings on disk

**Outcome:** intuition for what ChromaDB replaces (the pickle dict + cosine
similarity loop) and what it adds (persistence, metadata filtering, scalability).

## Day 2 — Ingest full corpus into ChromaDB (~4h)

**Goal:** replace pickle workflow with ChromaDB as the single source of truth.

- Add `src/vectorstore.py` with:
  - `build_collection(chunks, strategy, model)` — creates or overwrites a collection
  - `query_collection(collection, query_text, top_k)` — returns chunks + distances
- Add a `scripts/build_vectorstore.py` script and a `make vectorstore` target
- Use metadata to tag each chunk: `{"source": filename, "strategy": "fixed"|"sliding"}`
- Keep both `fixed` and `sliding` as separate collections

**Outcome:** `make vectorstore` builds the full persistent store; pickle files
become redundant (but keep them for now as a reference).

## Day 3 — Golden dataset (~5h)

**Goal:** create the evaluation foundation that Week 4 (RAGAS) depends on.

- Create `experiments/golden_dataset.json` — 20 question/answer pairs
- Source questions only from content actually present in the corpus;
  verify each answer against the source chunk manually
- Aim for variety: factual ("What metric does RAGAS use for faithfulness?"),
  conceptual ("Why does chunk position in context affect generation quality?"),
  cross-paper ("How do Lewis 2020 and Jiang 2023 differ in their approach to RAG?")
- Add a short `experiments/golden_dataset_README.md` explaining how it was built

**Outcome:** a reusable evaluation set that will drive all formal measurements
from Week 4 onward.

## Day 4 — Retrieval metrics: recall@k and MRR (~5h)

**Goal:** measure retrieval quality on the golden dataset for the first time.

- Add `src/evaluation.py` with:
  - `recall_at_k(relevant_chunks, retrieved_chunks, k)` — what fraction of
    relevant chunks appear in top-k results
  - `mean_reciprocal_rank(relevant_chunks, retrieved_chunks)` — how high the
    first relevant chunk ranks
- For each question in the golden dataset, manually annotate which chunks
  are relevant (by source file + approximate position)
- Run both metrics for: `fixed` vs `sliding`, `top_k` in {1, 3, 5}
- Save results to `experiments/retrieval_metrics.json`

**Outcome:** first quantitative comparison of chunking strategies.

## Day 5 — Analysis and iteration (~5h)

**Goal:** interpret results and make at least one informed change.

- Work in `notebooks/05_retrieval_evaluation.ipynb`
- Plot recall@k and MRR as a function of top_k for both strategies (matplotlib)
- Identify the worst-performing questions — read the retrieved chunks manually
  and diagnose why retrieval failed
- Try one change based on what you find; likely candidates:
  - Adjust chunk size or overlap in `chunking.py`
  - Switch embedding model (`mxbai-embed-large` instead of `nomic-embed-text`)
  - Re-run `make vectorstore` and repeat metrics
- Document the change and its effect in the notebook

**Outcome:** a documented experiment showing that you can diagnose and improve
retrieval quality — this is the core of the Week 4–5 RAGAS work, done early.

## End-of-week checklist

- [ ] ChromaDB replaces pickle as the query backend
- [ ] `make vectorstore` builds the full persistent store from scratch
- [ ] `experiments/golden_dataset.json` with 20 annotated QA pairs
- [ ] recall@k and MRR measured for fixed vs sliding across top_k values
- [ ] At least one iteration based on metrics with documented outcome
- [ ] `notebooks/05_retrieval_evaluation.ipynb` with plots and written conclusions

## Notes

- ChromaDB stores data in `data/chromadb/` — add to `.gitignore`
- The golden dataset **is** committed to the repo; it is hand-crafted and
  not reproducible by a script
- If Day 3 takes longer than expected, reduce the dataset to 15 pairs —
  quality of annotations matters more than quantity
- MRR requires knowing which chunks are relevant, which means manually
  reading chunks and marking them — budget at least 2h for this on Day 4