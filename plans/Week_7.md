# Week 7 Plan: LLM Comparison Experiment — Local vs. API Models

## Goal

Compare Mistral 7B (local), GPT-4o-mini, and Claude Haiku on the same golden
dataset. Measure quality, latency, and cost. This is the experiment that
differentiates your portfolio — showing you think about trade-offs, not just
picking one model and stopping.

## Day 1 — Setup: adding API models (~4h)

**Goal:** extend your pipeline to support multiple LLM backends.

Update `src/api.py` or create `src/llm.py`:
````python
from enum import Enum

class LLMProvider(str, Enum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"

class LLMConfig:
    provider: LLMProvider
    model: str
    api_key: str = None  # for OpenAI, Anthropic

def generate_answer(query, context, provider, model, api_key=None):
    if provider == LLMProvider.OLLAMA:
        return ollama.generate(...)
    elif provider == LLMProvider.OPENAI:
        import openai
        return openai.ChatCompletion.create(...)
    elif provider == LLMProvider.ANTHROPIC:
        import anthropic
        return anthropic.messages.create(...)
````

Get API keys for OpenAI and Anthropic (free credits or use existing accounts).
Store as environment variables: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`.

Test each backend with a single query.

**Outcome:** pipeline can call Ollama, OpenAI, and Anthropic interchangeably.

## Day 2 — Run comparison on golden dataset (~5h)

**Goal:** evaluate all three models on the same 20 questions.

Models to test:
- `phi3.5` (local via Ollama) — baseline
- `mistral:7b` (local via Ollama) — larger, slower
- `gpt-4o-mini` (OpenAI API) — state-of-the-art but costs $
- `claude-3-haiku` (Anthropic API) — cheap, good quality

For each model:
- Run on your best configuration (chunking, top_k, embedding from Week 4)
- Measure:
  - Generation time per question (milliseconds)
  - Token count if available
  - Cost per call (use published pricing)
  - RAGAS scores (faithfulness, answer_relevance, etc.)
- Save results to `experiments/llm_comparison_week7.json`

Running all models on 20 questions = ~$2–10 total in API costs, depending on
model. Budget accordingly.

**Outcome:** JSON with quality and cost metrics for each model.

## Day 3 — Latency and throughput analysis (~4h)

**Goal:** understand end-to-end latency: retrieval + generation + total.

Work in `notebooks/08_llm_comparison.ipynb`:

For each model, compute:
- **Retrieval latency:** time for ChromaDB query (should be ~10–50ms)
- **Generation latency:** time for LLM call (phi3.5: ~5–10s, GPT: ~1s, Claude: ~1s)
- **Total latency per question:** retrieval + generation
- **Throughput:** questions per second (theoretical)

Create plots:
1. Bar chart: generation latency per model
2. Scatter: generation latency vs. faithfulness (do faster models sacrifice quality?)
3. Table: cost per question (API calls × pricing) + quality score

**Outcome:** visual proof that faster ≠ better; cost and quality trade-offs are clear.

## Day 4 — Failure analysis across models (~4h)

**Goal:** understand which model excels where.

Identify:
- **Best for quality:** which model achieves highest RAGAS scores?
  (probably gpt-4o or claude-haiku)
- **Best for speed:** which model is fastest? (gpt-4o-mini or claude-haiku)
- **Best for cost:** which model has best quality/cost ratio?
  (probably phi3.5 locally or claude-haiku via API)
- **Failure disagreement:** are there questions where models disagree
  on the answer? (e.g., one hallucinates, others don't)

For the 5 lowest-scoring questions per model, analyze:
- Is the model repeating the same mistakes as phi3.5, or different ones?
- Does a higher-quality model (GPT-4o) actually fix the problem?

**Outcome:** clear recommendation: "For this corpus, I'd use Claude Haiku because
it balances quality (RAGAS score: X), latency (~1s), and cost ($0.0015/query)."

## Day 5 — Portfolio write-up and final summary (~5h)

**Goal:** create a compelling experiment report for your README.

Write `experiments/LLM_COMPARISON_REPORT.md`:

````markdown
# LLM Comparison: Mistral 7B vs. GPT-4o-mini vs. Claude Haiku

## Experiment Design

Evaluated three LLM backends on the RAG pipeline using a golden dataset of 20
questions from arXiv papers on RAG, embeddings, and evaluation.

Best configuration from Week 4:
- Embedding: mxbai-embed-large
- Chunking: sliding window (size=200, step=100)
- Retrieval: top_k=3

## Results

| Model | Faithfulness | Answer Relevance | Latency (s/q) | Cost (/q) | Recommendation |
|-------|--------------|------------------|---------------|-----------|-----------------|
| phi3.5 (local) | 0.72 | 0.68 | 8.2 | $0.00 | Speed + cost for prototyping |
| mistral:7b (local) | 0.74 | 0.70 | 12.1 | $0.00 | Marginal improvement, slower |
| gpt-4o-mini | 0.85 | 0.82 | 1.1 | $0.0025 | Best quality/cost for production |
| claude-haiku | 0.83 | 0.80 | 0.9 | $0.0015 | Best latency + cost |

## Key Findings

1. **Local models are cost-free but slow:** phi3.5 generates answers in 8s;
   API models respond in <2s.
2. **Quality gaps are real:** GPT-4o-mini achieves ~15% higher faithfulness
   than phi3.5, meaningful for fact-critical applications.
3. **Claude Haiku is the sweet spot:** nearly as good as GPT-4o-mini, 40%
   cheaper, and marginally faster. Recommended for production.
4. **Mistral doesn't justify the latency cost:** takes 50% longer than phi3.5
   for <3% quality improvement.

## Recommendation

For a production RAG system serving users:
- **Use Claude Haiku** via Anthropic API: excellent quality, lowest cost,
  <1s latency
- **Fall back to phi3.5** locally for offline mode or demos where latency
  is less critical

For a portfolio, I'd showcase the **comparison experiment itself** — the ability
to measure trade-offs is more valuable than picking one model.
````

Add a comparison table to your main `README.md` pointing to this report.

**Outcome:** a professional experiment report that shows you can make informed
decisions, not just pick popular models.

## End-of-week checklist

- [ ] `src/llm.py` supports Ollama, OpenAI, and Anthropic backends
- [ ] All three models tested on golden dataset
- [ ] `experiments/llm_comparison_week7.json` with all metrics
- [ ] `notebooks/08_llm_comparison.ipynb` with plots and analysis
- [ ] Latency breakdown: retrieval vs. generation vs. total
- [ ] Cost analysis per model and per question
- [ ] Failure analysis: which model excels where
- [ ] `experiments/LLM_COMPARISON_REPORT.md` professional write-up
- [ ] Summary table added to main `README.md`

## Notes

- OpenAI and Anthropic have free trial credits; use those first before paying.
- Running Mistral 7B locally will be **slow** (likely 15–20s per question
  on CPU). That's fine; it's a valid data point.
- This experiment is the crown jewel of your portfolio. In interviews, you'll
  talk about this: "I tested three approaches systematically, measured trade-offs,
  and made a data-driven recommendation." That's engineer thinking.