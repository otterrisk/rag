## Experiment: How Query Parameters Affect Model Responses

### Setup

Two questions were tested across five configurations:

- **Q1:** "What is retrieval-augmented generation?" — answer present in corpus
- **Q2:** "What is the capital of France?" — answer absent from corpus

| # | chunking | top_k | context |
|---|----------|-------|---------|
| 1 | None     | 0     | no      |
| 2 | fixed    | 1     | yes     |
| 3 | fixed    | 3     | yes     |
| 4 | sliding  | 1     | yes     |
| 5 | sliding  | 3     | yes     |

Model: `phi3.5` via Ollama. Full output: `experiments/answers.txt`.

### Observations

**Q1 — answer in corpus:**
Responses with context (configs 2–5) are more precise than without (config 1).
Config 1 correctly defines RAG but incorrectly mentions BERT — a minor
hallucination from training data with no retrieved content to ground it.
Config 3 (`fixed, top_k=3`) adds the detail that RAG "has been studied mostly
for extractive tasks" — a specific claim traceable to the Lewis et al. 2020 paper,
showing retrieval is working. Config 5 (`sliding, top_k=3`) goes further, citing
Jiang et al. 2023 (arXiv:2305.06983) by name — the model surfaced a concrete
reference from the corpus.

Difference between `fixed` and `sliding` is negligible for this question,
suggesting chunking strategy matters less than retrieval quality (which chunks
actually make it into top-k). This will be measured formally with RAGAS.

**Q2 — answer absent from corpus:**
All configurations answer correctly ("Paris"). Configs 2–5 explicitly acknowledge
that the context does not contain relevant information before giving the answer —
the model does not hallucinate based on unrelated retrieved chunks. This is the
expected and correct behavior.

### Preliminary Conclusions

- Retrieved context improves answer quality when relevant chunks are present
- Higher `top_k` surfaces more specific claims and references from the corpus
- The model correctly ignores irrelevant context rather than confabulating
- Chunking strategy (fixed vs sliding) has minimal impact at this stage;
  retrieval quality is the more important variable
- Formal evaluation (RAGAS) needed to move beyond subjective assessment