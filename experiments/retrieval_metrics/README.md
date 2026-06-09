# Day 5 — Retrieval Evaluation: Analysis and Iteration

## Goal

Interpret retrieval metrics across configurations and make informed changes
to improve pipeline quality. Experiments run in `notebooks/08_retrieval_evaluation.ipynb`.

---

## Baseline

Starting point: results from Week 2 (Days 3–4) `notebooks/07_metrics.ipynb`.

| Strategy | Recall@5 | MRR@5 |
|----------|----------|-------|
| fixed (cs=200) | 0.193 | 0.179 |
| sliding (cs=200) | 0.187 | 0.313 |

Model: `nomic-embed-text`. All experiments use the same golden dataset of 21 QA pairs.

---

## Experiment 1 — Effect of chunk size (`nomic-embed-text`)

**Hypothesis:** chunk size of 200 tokens is too small — relevant information is split
across chunk boundaries, reducing embedding similarity to the query.

**Configurations tested:** fixed and sliding strategies at cs=200, 400, 800.
Sliding step set to cs/2 in all cases. Metrics computed at k=1, 3, 5, 10.

**Results:**

| Model | Strategy | cs | Recall@5 | MRR@5 |
|-------|----------|----|----------|-------|
| nomic | fixed | 200 | 0.193 | 0.179 |
| nomic | fixed | 400 | 0.395 | 0.304 |
| nomic | fixed | 800 | 0.420 | 0.368 |
| nomic | sliding | 200 | 0.187 | 0.313 |
| nomic | sliding | 400 | 0.218 | 0.306 |
| nomic | sliding | 800 | 0.304 | 0.377 |

![Recall, MRR — nomic cs=200](nomic-embed-text_size200.png)
![Recall, MRR — nomic cs=400](nomic-embed-text_size400.png)
![Recall, MRR — nomic cs=800](nomic-embed-text_size800.png)

**Observations:**

- Larger chunks consistently improve recall for the fixed strategy — hypothesis confirmed.
- Sliding strategy shows a characteristic pattern: MRR saturates early (relevant chunk
  ranks high when found), but recall grows slowly due to duplicate/overlapping chunks
  consuming retrieval slots.
- At cs=200, recall@10 for fixed (0.41) jumps disproportionately relative to recall@5 (0.19),
  suggesting many relevant chunks rank between position 6–10 rather than being absent entirely.
- `nomic-embed-text` shows diminishing returns beyond cs=400 on recall.

---

## Experiment 2 — Effect of embedding model (`mxbai-embed-large`)

**Hypothesis:** the embedding model has a larger impact than chunk size tuning.
`mxbai-embed-large` has stronger semantic representations for technical English text.

**Configurations tested:** same cs=200, 400, 800 with both strategies.

**Results:**

| Model | Strategy | cs | Recall@5 | MRR@5 |
|-------|----------|----|----------|-------|
| mxbai | fixed | 200 | 0.399 | 0.418 |
| mxbai | fixed | 400 | 0.509 | 0.509 |
| mxbai | fixed | 800 | **0.594** | **0.605** |
| mxbai | sliding | 200 | 0.253 | 0.390 |
| mxbai | sliding | 400 | 0.340 | 0.511 |
| mxbai | sliding | 800 | 0.402 | 0.512 |

![Recall, MRR — mxbai cs=200](mxbai-embed-large_size200.png)
![Recall, MRR — mxbai cs=400](mxbai-embed-large_size400.png)
![Recall — mxbai cs=800](mxbai-embed-large_size800.png)

**Observations:**

- `mxbai-embed-large` outperforms `nomic-embed-text` in every configuration.
  At cs=800 fixed: recall@5 improves from 0.42 → 0.59, MRR@5 from 0.37 → 0.61.
- The model change alone (at cs=200) yields recall@5=0.40 — already matching the best
  nomic result at cs=800. **Model choice had a larger impact than all chunk size tuning combined.**
- MRR@1 for mxbai fixed cs=800 is 0.53, meaning the relevant chunk is the top result
  for over half of questions — strong ranking signal.
- Sliding continues to underperform fixed on recall while remaining competitive on MRR,
  consistent with the duplicate-chunk hypothesis.

---

## Best configuration

`mxbai-embed-large` + `fixed` + `cs=800` selected as the baseline for subsequent weeks.

| k | Recall@k | MRR |
|---|----------|-----|
| 1 | 0.332 | 0.526 |
| 3 | 0.525 | 0.579 |
| 5 | 0.594 | 0.605 |
| 10 | 0.795 | 0.619 |

---

## Failure analysis — worst-performing questions

Four questions had recall=0 at k=5 in the best configuration.
Manual inspection of retrieved chunks reveals three distinct failure modes:

**Topical ambiguity (Q05)**
> "Why is a retrieval component required in open-domain QA?"

The question is semantically close to the entire corpus — every paper discusses
open-domain QA. Retrieval returns plausible-looking chunks from multiple papers,
none of which directly answers the causal "why". The relevant chunk drowns in
topically similar noise.

**Multi-aspect question (Q16)**
> "How does SELF-RAG use reflection tokens to improve both training and inference?"

The question asks about two distinct mechanisms simultaneously. Retrieved chunks
cover training *or* inference separately, but no single chunk covers both.
The answer is distributed across chunks; dense retrieval optimizes for single-chunk
relevance and cannot aggregate across them.

**Cross-paper question with lexical overlap (Q17)**
> "How does Self-RAG extend the original RAG framework?"

"Self-RAG" appears frequently in the CRAG paper as a baseline for comparison,
pulling those chunks to the top. The chunks mention Self-RAG without explaining
how it extends vanilla RAG — a classic false positive driven by keyword overlap
rather than semantic match.

**Abstraction mismatch (Q21)**
> "What are the three metrics used by RAGAS to evaluate a RAG pipeline without reference answers?"

The phrase "without reference answers" does not appear verbatim in the source text.
The paper describes four RAGAS metrics without distinguishing which require reference
answers. The question is formulated at a higher level of abstraction than the text,
causing embedding similarity to miss the relevant chunk.

**Summary:** none of the four failures are caused by chunk size or model choice.
They represent structural limitations of dense retrieval: inability to aggregate
across chunks, sensitivity to lexical overlap, and abstraction mismatch between
query and document language.

---

## Infrastructure changes

- ChromaDB now maintains one collection per configuration, named
  `chunks_{strategy}_cs{size}_{model}`, enabling non-destructive re-runs.
- Metric outputs saved per configuration:
  `experiments/retrieval_metrics_{model}_cs{size}.json`.
- `RETRIEVAL_PARAMS` list in `scripts/compute_metrics.py` drives all sweeps
  without manual edits between runs.
