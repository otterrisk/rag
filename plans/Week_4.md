# Week 4 Plan: RAGAS-Driven Optimization — Finding the Best Configuration

## Goal

Systematically test configurations using RAGAS metrics as your north star.
By end of week you will have identified the best chunking strategy, embedding
model, and top_k value for your corpus. This is your "proof that you can iterate
on quality, not just build code."

## Day 1 — Embedding model comparison (~4h)

**Goal:** test if a different embedding model improves retrieval and generation.

- Currently using: `nomic-embed-text`
- Test alternative: `mxbai-embed-large` (larger, potentially better for RAG)
- Pull the new model through Ollama: `ollama pull mxbai-embed-large`
- Create a new ChromaDB collection with the same chunks, re-embedded with
  `mxbai-embed-large`
- Run quick sanity check: query the same 5 questions, compare retrieved chunks
  subjectively with the nomic version
- If retrieval improves visually, proceed to full evaluation

**Outcome:** intuition for whether embedding model matters; ready for full metric
run.

## Day 2 — Full evaluation: all embeddings + chunking + top_k (~6h)

**Goal:** run RAGAS on the expanded configuration space.

Test matrix:
- **Embedding models:** `nomic-embed-text`, `mxbai-embed-large`
- **Chunking strategies:** `fixed`, `sliding`
- **top_k values:** 1, 3, 5
- **Total:** 2 × 2 × 3 = 12 configurations

Run batch evaluation (from Week 3 code) for all 12:
- Save each to `experiments/generation_metrics_config_{embedding}_{chunking}_{top_k}.json`
- OR aggregate into one file `experiments/generation_metrics_week4_full.json`
  with configuration as metadata

Time estimate: 120 questions × 12 configs = 1,440 API calls, ~2–3 hours runtime
(parallel if possible, otherwise sequential overnight).

**Outcome:** complete metrics table across the configuration space.

## Day 3 — Statistical analysis (~5h)

**Goal:** convert raw scores into actionable insights.

Work in `notebooks/07_configuration_comparison.ipynb`:

- Load all Week 4 metrics
- For each metric (faithfulness, answer_relevance, context_precision):
  - Compute mean ± std across all 20 questions, per configuration
  - Create a heatmap: rows = chunking × top_k, columns = embedding models
  - Identify the best-performing configuration
- Statistical test (optional but impressive): t-test between top-2 configurations
  to check if difference is significant
- Create a summary table ranked by overall "quality" (e.g., mean of all three
  metrics, or weighted: 0.4 × faithfulness + 0.4 × answer_relevance
  + 0.2 × context_precision)

**Outcome:** a ranked list of configurations with confidence in top choice.

## Day 4 — Deep dive into failure modes (~5h)

**Goal:** understand why the best configuration still fails on some questions.

- Identify the 5 lowest-scoring questions across all configurations
- For the best configuration, manually read for each:
  - The question
  - The retrieved context
  - The generated answer
  - RAGAS component scores (which metric is dragging down the total?)
- Categorize failures:
  - *Retrieval failure:* right chunks aren't in top-k (context_precision low)
  - *Generation failure:* context is good but answer is hallucinated
    (faithfulness low)
  - *Question mismatch:* question has no good answer in corpus
    (answer_relevance low)
- Document with concrete examples in the notebook

**Outcome:** a list of "systematic failure modes" with examples — shows
you understand where the pipeline breaks.

## Day 5 — Final iteration and documentation (~5h)

**Goal:** one final targeted improvement and prepare for RAGAS-driven iteration
in Week 4.

Based on failure mode analysis, try one more change:
- If retrieval failures dominate: re-chunk with optimal size from Day 3
  (e.g., if fixed/200 works, try fixed/300)
- If generation failures dominate: add a prompt instruction ("cite the
  retrieved context directly where possible")
- If question mismatch: note which questions lack coverage in golden dataset
  (acceptable; expand dataset later if needed)

Re-evaluate only the improved configuration (30–40 minutes).

Then write `experiments/WEEK4_RESULTS.md`:
- Best configuration: embedding model, chunking strategy, top_k
- Mean scores: faithfulness, answer_relevance, context_precision
- Comparison table: top-5 configurations ranked
- Failure mode categories with examples
- Next steps for Week 5

**Outcome:** a concise, portfolio-ready summary of your optimization work.

## End-of-week checklist

- [ ] `mxbai-embed-large` ChromaDB collection built and evaluated
- [ ] Full 12-configuration evaluation completed
- [ ] `experiments/generation_metrics_week4_full.json` saved
- [ ] `notebooks/07_configuration_comparison.ipynb` with heatmaps and rankings
- [ ] Failure mode analysis with concrete examples
- [ ] One final iteration based on analysis
- [ ] `experiments/WEEK4_RESULTS.md` summary for portfolio

## Notes

- If RAGAS API costs are a concern, use Claude API for scoring (cheaper) or
  run a local open-source evaluator (slower but free)
- The "best" configuration will be your default for Week 5 onwards
- This week is the heart of "AI Engineer work" — not building features, but
  measuring and improving quality. Rekruerzy will appreciate this.