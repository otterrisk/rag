# Retrieval Metrics: Recall@k and MRR

## What Was Done

- Implemented `src/annotation.py` with `find_relevant_chunks()` and `find_all_relevant()` — maps golden dataset quotes to chunk IDs for a given chunking strategy
- Implemented `src/evaluation.py` with `recall_at_k()`, `mean_reciprocal_rank()`, `mean()`, and `metrics()` — computes retrieval quality metrics for a given strategy and k
- Added `scripts/compute_metrics.py` — runs metrics for both strategies across k∈{1,3,5} and saves results to `experiments/retrieval_metrics.json`
- Added `scripts/compute_annotations.py` — persists relevant chunk mappings to `experiments/annotations_fixed_200.json` and `experiments/annotations_sliding_200_50.json`
- Excluded 2 `negative`-type questions from evaluation (by design — no relevant chunks exist for them), leaving 19 questions for metrics

## Architecture Decisions

**Annotation as a separate concern.** Relevant chunk IDs are strategy-dependent (chunk boundaries differ between `fixed` and `sliding`), so they cannot live in `golden_dataset.json`. Instead, quotes from the golden dataset serve as strategy-agnostic anchors, and `annotation.py` maps them to chunk IDs at runtime. Results are persisted in `experiments/` per strategy.

**Text containment matching.** Relevant chunks are identified by checking whether a substring of the quote (anchor) appears in the chunk text. This is deterministic and debuggable, unlike semantic similarity. `collection.get()` with a `source` filter is used rather than `collection.query()`, since ranking is irrelevant here.

**Strict recall definition.** A chunk is relevant only if it physically contains the anchor text. This means recall measures whether the retriever finds the exact chunk the quote came from — not whether it finds semantically equivalent content.

## Problems Encountered

**`match_length=50` too long for some chunks.** Some quotes started near a chunk boundary, so no single chunk contained the first 50 characters. Fixed by sliding the anchor position in steps of 10 characters across the quote, taking the first match found.

**PDF extraction artefacts.** Two quotes failed to match because `pdftotext` introduced spaces within words (e.g. `"S ELF -R AG"` instead of `"SELF-RAG"`). Fixed by normalizing whitespace in both quote and chunk text before comparison (`"".join(text.split())`).

**Incorrect quote in golden dataset.** One `factual`-type question had a quote that did not correspond to the actual text in the source file. Fixed by correcting the quote directly in `golden_dataset.json`.

## Results

Recall@k
```
strategy | recall@1 | recall@3 | recall@5
---------|----------|----------|---------
fixed    |  0.1053  |  0.1491  |  0.1930
sliding  |  0.0482  |  0.1307  |  0.1868
```

Mean Reciprocal Rank
```
strategy |   MRR@1  |   MRR@3  |   MRR@5
---------|----------|----------|--------
fixed    |  0.1053  |  0.1579  |  0.1789
sliding  |  0.1579  |  0.2895  |  0.3132
```


## Preliminary Conclusions

**`sliding` wins on MRR, `fixed` wins marginally on recall.** `sliding` consistently ranks the first relevant chunk higher (MRR 0.31 vs 0.18 at k=5), but does not cover more relevant chunks overall. `fixed` retrieves a slightly higher fraction of relevant chunks at k=5.

**The MRR/recall gap in `sliding` is a symptom of overlap.** Sliding window generates multiple near-duplicate chunks from the same passage. One of them ranks high (good MRR), but the remaining relevant chunks are displaced from top-k by these duplicates (lower recall). MMR (Maximal Marginal Relevance) is the standard mitigation and a candidate for a future experiment.

**Absolute values are low — but expected.** Strict text containment matching means a chunk is only relevant if the anchor lands fully inside it. Boundary cases (anchor split across two chunks) are counted as misses even when the retriever returns an adjacent chunk with equivalent content. These numbers should be interpreted as a lower bound on true retrieval quality, and as a consistent baseline for comparing strategies rather than an absolute quality score.