# Week 8 Plan: Advanced RAG — MMR, Re-ranking, and Self-RAG Patterns

## Goal

Implement techniques that address known RAG limitations. By end of week you'll
have demonstrated understanding of the cutting edge and improved your pipeline
beyond the baseline.

## Day 1 — Maximal Marginal Relevance (MMR) retrieval (~4h)

**Goal:** replace naive top-k with MMR to reduce redundancy in retrieved chunks.

**Problem:** with sliding window, top-3 chunks often overlap significantly,
wasting context window with repeated information.

**Solution:** MMR selects k chunks that maximize relevance (similarity to query)
while minimizing redundancy (similarity to already-selected chunks).

Implement in `src/retrieval.py`:
````python
def mmr_retrieval(collection, query, top_k=3, lambda_param=0.5):
    """
    Maximal Marginal Relevance: select chunks that are relevant to query
    AND diverse (not similar to each other).
    
    lambda_param: trade-off between relevance (1.0) and diversity (0.0)
    """
    # Get all chunks + scores
    all_results = collection.query(query_texts=[query], n_results=10)
    
    # Greedy selection: start with best, then pick next best that's diverse
    selected = []
    remaining = [(chunk, score) for chunk, score in zip(..., ...)]
    
    for _ in range(top_k):
        if not remaining:
            break
        # Score = lambda * relevance - (1 - lambda) * max(redundancy with selected)
        best_idx = argmax([
            lambda_param * relevance - (1 - lambda_param) * max_similarity_to_selected
            for relevance, chunk in remaining
        ])
        selected.append(remaining.pop(best_idx))
    
    return selected
````

Test: compare top-k vs MMR on 5 queries. Verify that MMR chunks are less similar
to each other while maintaining relevance.

**Outcome:** MMR integrated into pipeline, measurable reduction in chunk redundancy.

## Day 2 — Re-ranking with a cross-encoder (~4h)

**Goal:** improve retrieval quality by re-ranking chunks with a specialized model.

**Problem:** embedding similarity is a rough proxy for relevance. A re-ranker
model can be more precise: it looks at the full query + chunk pair.

Options:
- Use `cross-encoder` library: `uv add sentence-transformers`
- Load a model like `cross-encoder/ms-marco-MiniLM-L-6-v2` (fast, good quality)

Implement in `src/retrieval.py`:
````python
from sentence_transformers import CrossEncoder

def rerank_chunks(query, chunks, top_k=3):
    """Re-rank chunks using a cross-encoder, return top-k."""
    reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    
    # Score each (query, chunk) pair
    scores = reranker.predict([
        [query, chunk] for chunk in chunks
    ])
    
    # Sort by score, return top-k
    ranked = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)
    return [chunk for chunk, _ in ranked[:top_k]]
````

Integrate into pipeline: after ChromaDB retrieval, re-rank before passing
to LLM.

Test: measure if re-ranking improves RAGAS scores on golden dataset.

**Outcome:** re-ranking integrated, hopefully measurable quality improvement.

## Day 3 — Self-RAG pattern exploration (~5h)

**Goal:** understand and implement the Self-RAG pattern: let the model decide
whether to retrieve.

**Pattern:** Instead of always retrieving for every query, ask the LLM:
"Do you need external information to answer this?"
- If no → generate answer directly
- If yes → retrieve, then generate

This saves retrieval latency for questions the model can answer from training
data alone.

Implement a simple version:
````python
def should_retrieve(query, model="phi3.5"):
    """Ask model if it needs external info."""
    prompt = f"""
    Question: {query}
    
    Do you need to look up external documents to answer this accurately?
    Answer with ONLY 'yes' or 'no':
    """
    response = ollama.generate(model=model, prompt=prompt)
    return "yes" in response.lower()

def self_rag_ask(query, collection, model="phi3.5"):
    if should_retrieve(query, model):
        chunks = mmr_retrieval(collection, query)
        context = "\n\n".join([c for c in chunks])
    else:
        context = ""
    
    # Standard generation with or without context
    return generate_answer(query, context, model)
````

Test on golden dataset:
- Measure how many questions trigger retrieval vs. are answered directly
- Compare latency: self-RAG should be faster on average (fewer retrievals)
- Check if quality is maintained (should be, since model is selective)

**Outcome:** self-RAG implemented and evaluated on latency/quality trade-off.

## Day 4 — Integration and comparative evaluation (~5h)

**Goal:** test all three techniques together and measure their impact.

Run evaluation comparing:
1. **Baseline (Week 4 best config)**
2. **Baseline + MMR** (same retrieval, better ranking)
3. **Baseline + Re-ranking** (embedding retrieval, then cross-encoder)
4. **Baseline + MMR + Re-ranking** (all together)
5. **Self-RAG variant** (conditional retrieval)

For each, measure:
- RAGAS scores (faithfulness, relevance)
- Retrieval latency
- Generation latency
- Total latency
- "Utility": questions answered directly vs. with retrieval

Save results to `experiments/advanced_rag_week8.json`.

**Outcome:** data showing which combination of techniques helps most.

## Day 5 — Documentation and optional fine-tuning (~5h)

**Goal:** document the advanced techniques and optionally explore fine-tuning.

Write `experiments/ADVANCED_RAG_REPORT.md`:
- Explain MMR, re-ranking, self-RAG with examples
- Show results comparing techniques (table + plots)
- Recommendation: which combination to use

**Optional (if time allows):** Fine-tuning exploration
- Use `unsloth` or `peft` library to fine-tune phi3.5 on your golden dataset
  (20 examples is tiny, but it's a proof-of-concept)
- Compare quality of fine-tuned vs. base model
- Document learning: fine-tuning likely won't help much with 20 examples,
  but you'll understand the mechanics

Update `README.md`:
- Add section: "Advanced Techniques" with links to Week 8 report
- Note: "The baseline pipeline uses MMR + re-ranking for optimal quality"

**Outcome:** comprehensive documentation of advanced techniques and their impact.

## End-of-week checklist

- [ ] MMR retrieval implemented in `src/retrieval.py`
- [ ] Cross-encoder re-ranking integrated
- [ ] Self-RAG conditional retrieval working
- [ ] All techniques tested on golden dataset
- [ ] `experiments/advanced_rag_week8.json` with comparative results
- [ ] `notebooks/09_advanced_rag.ipynb` with plots and analysis
- [ ] `experiments/ADVANCED_RAG_REPORT.md` comprehensive documentation
- [ ] README updated with techniques and results
- [ ] (Optional) Fine-tuning experiment with results and learnings

## Notes

- MMR and re-ranking both improve quality at small cost in latency
  (re-ranking adds ~500ms per query).
- Self-RAG is more about latency optimization than quality improvement;
  useful if you need <1s response times.
- Fine-tuning with 20 examples won't help much, but attempting it and
  documenting why shows thoughtfulness.
- This Week 8 showcases that you understand the RAG literature beyond
  the basics (Lewis et al. 2020). Recruiters will notice.