# Golden Dataset — README

## Purpose

This dataset is the evaluation foundation for the RAG project. It contains 21 manually verified question/answer pairs drawn from the project's paper corpus and is used to drive all formal measurements from Week 4 onward (RAGAS evaluation framework).

The dataset is **read-only**. It is never modified during evaluation runs. Evaluation scripts read from this file and write their outputs (retrieved contexts, generated answers, RAGAS scores) to `experiments/`.

---

## Corpus

The dataset covers 8 of the 9 papers in the project corpus:

| File | Authors | arXiv ID |
|------|---------|----------|
| `01_lewis2020_rag_original` | Lewis et al. 2020 | 2005.11401 |
| `02_karpukhin2020_dpr` | Karpukhin et al. 2020 | 2004.04906 |
| `03_liu2023_lost_in_the_middle` | Liu et al. 2023 | 2307.03172 |
| `04_wang2024_rag_best_practices` | Wang et al. 2024 | 2407.01219 |
| `05_es2023_ragas` | Es et al. 2023 | 2309.15217 |
| `06_saad2023_ares` | Saad-Falcon et al. 2023 | 2311.09476 |
| `07_yan2024_crag` | Yan et al. 2024 | 2401.15884 |
| `08_asai2023_self_rag` | Asai et al. 2023 | 2310.11511 |

`09_gupta2024_rag_comprehensive` (survey) was excluded because it does not present original experimental results, making answer verification against a specific source passage unreliable.

---

## Question Types

| Type | Count | Description |
|------|-------|-------------|
| `conceptual` | 14 | Questions about mechanisms, trade-offs, and reasoning |
| `factual` | 3 | Questions with a specific, directly quoted answer |
| `cross_paper` | 2 | Questions requiring synthesis across two papers |
| `negative` | 2 | Questions whose answer is not present in the corpus |

The `negative` pairs test whether the RAG system correctly abstains rather than hallucinating an answer.

---

## Schema

Each record contains the following fields:

```json
{
  "id": "01",
  "question": "...",
  "ground_truth": "...",
  "type": "factual | conceptual | cross_paper | negative",
  "sources": [
    {
      "arxiv_id": "...",
      "filename": "...",
      "location": "page X, section Y",
      "quote": "Direct quote from the source. [...] indicates skipped text within the same passage."
    }
  ]
}
```

`cross_paper` records have two entries in `sources`, one per paper. The `quote` field is provided for human verification only — it is not used by the evaluation pipeline.

### RAGAS compatibility

RAGAS expects four fields per record: `question`, `ground_truth`, `contexts`, and `answer`. The last two are dynamic — generated at evaluation time by the RAG pipeline — and are intentionally absent from this file. In the evaluation script, wrap `ground_truth` as a single-element list: `[item["ground_truth"]]`.

---

## How It Was Built

Building the dataset was treated as an editorial task, not a domain expertise task. The guiding principle was: *every answer must be verifiable against a specific passage in the source text*. No answer was accepted on the basis of general knowledge alone.

**Step 1 — Fragment selection.** Plain-text versions of the papers (generated with `pdftotext`) were read systematically. Passages were flagged as candidates when they contained a clearly bounded, verifiable claim — a definition, a measured result, a design decision with stated reasoning, or a direct comparison between systems. Passages that required domain knowledge to evaluate were deprioritized in favor of passages where correctness could be confirmed by re-reading the source.

**Step 2 — Question and answer drafting.** For each candidate passage, a question was written to make the passage's key claim retrievable without quoting it directly. Answers were drafted in two ways: written manually based on close reading of the source, or generated with an LLM (ChatGPT) and then verified against the source quote. In several cases the LLM also suggested a sharper question formulation than the initial draft.

**Step 3 — Variety check.** The draft set was reviewed for coverage across papers and question types. Pairs that were too close to the source wording (essentially paraphrased quotes) were revised to require more synthesis. Two `negative` pairs were added to test abstention behavior: one where the answer is explicitly absent from the corpus, one where the question contains a false premise that the source text contradicts.

**Step 4 — Structural review.** The full dataset was reviewed for schema consistency, type taxonomy, and source attribution. Specific issues addressed: unifying the `sources` array structure, merging split quotes from the same passage using `[...]` notation, correcting misattributed `arxiv_id` values, and replacing a weak negative pair with one whose answer is genuinely absent from the corpus.

The process took approximately one full working day — significantly longer than initially estimated — primarily because careful source verification takes time that question generation does not.

---

## Lessons Learned

**Corpus-first, not knowledge-first.** Starting from a passage and asking *what would someone want to know after reading this?* consistently produced better pairs than starting from a topic and searching for supporting text.

**Negative pairs are harder than they look.** A question whose answer is explicitly denied in the corpus is not a true negative — the RAG system can retrieve the denial and answer correctly. A genuine negative requires a question whose answer simply does not exist anywhere in the corpus.

**The editorial role is underrated.** Verifying that an answer comes *only* from the cited passage — and not from a combination of the passage and background knowledge — is the most important and most time-consuming step. Skipping it produces a dataset that tests the LLM's parametric memory rather than retrieval quality.

---

## How to Extend

If new papers are added to the corpus, follow the same process: identify candidate passages first, draft questions against the passage, verify answers by re-reading the source, and add at least one `negative` pair per five new questions. Update the corpus table above and increment the question IDs sequentially.
