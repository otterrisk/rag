# Week 3 Plan: RAG End-to-End + Generation Quality First Look

## Goal

Build a complete RAG pipeline that connects retrieval to generation, and start
measuring generation quality beyond subjective assessment. By end of week you'll
have a quantitative baseline for answer quality that you can improve in Week 4.

## Day 1 — RAG pipeline refactor (~4h)

**Goal:** replace your notebook prototype with production-ready code.

- Refactor `src/retrieval.py`:
  - Update `ask()` to use ChromaDB collections instead of pickle dicts
  - Add parameters: `collection`, `query`, `top_k`, `llm_model`
  - Add system prompt parameter for conciseness control
- Test against Week 1 notebook results — should be identical or better
- Fix prompt format to avoid "Question: Answer:" artifacts from Week 1

**Outcome:** `ask(collection, query, top_k=3, model="phi3.5")` is your standard
interface for the entire pipeline.

## Day 2 — RAGAS setup and first evaluation (~4h)

**Goal:** install and understand RAGAS metrics before measuring your answers.

- Install RAGAS: `uv add ragas`
- Read RAGAS documentation focusing on three metrics:
  - `faithfulness` — does the answer contradict the context?
  - `answer_relevance` — does the answer address the question?
  - `context_precision` — are retrieved chunks actually relevant?
- Run RAGAS on a single golden dataset question with a known-good context
  and a known-bad context (hallucinated answer). Print scores for both.
- Understand: RAGAS uses an LLM (by default gpt-3.5) to evaluate; you need
  API access for Week 3. If you don't have it, use Claude API for now as backup.

**Outcome:** RAGAS is installed and you can score a single QA triple
(question, context, answer).

## Day 3 — Batch evaluation on golden dataset (~5h)

**Goal:** measure generation quality across all golden dataset questions.

- Create `src/evaluation.py` additions:
  - `evaluate_generation(golden_dataset, collection, top_k, model, embedding_model)`
  - Iterates over each question, retrieves context, generates answer, scores
    with RAGAS, saves results
- Run evaluation for:
  - `fixed` chunking, `top_k` in {1, 3, 5}
  - `sliding` chunking, `top_k` in {1, 3, 5}
  - Model: `phi3.5` (local)
- Save results to `experiments/generation_metrics_week3.json` with all scores

**Outcome:** JSON file with faithfulness, answer_relevance, context_precision
for each question under each configuration.

## Day 4 — Analysis: what's working, what's broken (~5h)

**Goal:** diagnose failure modes and document them.

- Work in `notebooks/06_generation_evaluation_week3.ipynb`
- Load `generation_metrics_week3.json`, compute mean scores per configuration
- Plot faithfulness vs answer_relevance vs context_precision as a function
  of top_k and chunking strategy (3 separate plots)
- For the bottom 3 questions (lowest scores), manually read:
  - The question
  - The retrieved context
  - The generated answer
  - RAGAS explanation (if available)
- Identify patterns:
  - Are failures due to bad retrieval (context_precision) or bad generation
    (faithfulness)?
  - Does `sliding` consistently outperform `fixed` or vice versa?
  - Is there a sweet spot for `top_k`?

**Outcome:** written analysis in notebook with 2-3 concrete observations.
E.g., "Faithfulness drops sharply for `top_k=1` with sliding window, suggesting
overlapping chunks confuse the model."

## Day 5 — Baseline iteration and Week 4 prep (~5h)

**Goal:** make one targeted improvement and prepare for RAGAS-driven iteration
in Week 4.

- Based on Day 4 analysis, try one change:
  - If context_precision is low: adjust chunk size/overlap in `chunking.py`
  - If faithfulness is low: improve system prompt or try `mxbai-embed-large`
  - If answer_relevance is low: add a prompt instruction for direct answers
- Re-run evaluation on the changed configuration only (1-2 hours)
- Document the change and before/after scores in the notebook
- Create a summary table: all configurations tested so far with their scores

**Outcome:** evidence that you can diagnose and fix problems using metrics,
not just intuition. A baseline ready for Week 4 iteration.

## End-of-week checklist

- [ ] `src/retrieval.py` updated to use ChromaDB and support system prompts
- [ ] RAGAS installed and working with single QA triple
- [ ] `src/evaluation.py` has batch generation evaluation function
- [ ] `experiments/generation_metrics_week3.json` with all scores
- [ ] `notebooks/06_generation_evaluation_week3.ipynb` with plots and analysis
- [ ] One iteration based on metrics with documented before/after
- [ ] Summary table of all configurations tested (retrieval metrics + generation metrics)

## Notes

- RAGAS evaluation for 20 questions × 6 configurations = 120 API calls to OpenAI.
  Budget ~$2–5 depending on model size. If this is a blocker, switch to Claude API
  or Ollama-based evaluation (slower but free).
- Keep `experiments/generation_metrics_week3.json` in repo as documentation
- By end of Week 3, you have enough data to make intelligent decisions in Week 4