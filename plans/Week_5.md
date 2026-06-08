# Week 5 Plan: Observability, Structured Output, and FastAPI Prep

## Goal

Add observability (tracing) to the pipeline so every LLM call is logged and
inspectable. Build structured output extraction to show you can do more than
just unstructured QA. Prepare the code for Week 6 FastAPI service.

## Day 1 — LangSmith / MLflow tracing setup (~4h)

**Goal:** add observability so you can debug and audit the pipeline.

Choose one:
- **LangSmith (recommended):** use LangChain's tracer for free tier; nice UI
  for visualizing call graphs
- **MLflow (if on-prem):** open source, self-hosted; works well locally

Steps:
- Install LangSmith: `uv add langsmith` and get API key (free tier at langsmith.smith.com)
- Create a tracer context wrapper in `src/tracing.py`:
````python
  from langsmith import trace
  
  @trace
  def traced_ask(collection, query, top_k, model):
      # existing ask() logic
      return answer
````
- Update `src/retrieval.py` to use the traced version
- Run a few queries and inspect traces in the LangSmith UI (or MLflow) —
  you should see: retrieval latency, LLM latency, token counts, prompt/response

**Outcome:** every call to `ask()` is now traced and visible for debugging.

## Day 2 — Structured output extraction (~4h)

**Goal:** demonstrate that the pipeline can extract more than just free-form text.

Add `src/extraction.py`:
- `extract_entities(text, query)` — pull named entities, dates, numbers
  from the context using the LLM (via prompt or function calling)
- `extract_action_items(text)` — if the answer contains action items, extract
  them as a list
- Use LLM-as-judge pattern or function calling (if supported by your model)

Example: given a question about a paper's methodology, extract:
- **Key metrics** (faithfulness, recall@k, etc.)
- **Datasets used**
- **Main contribution** (as a bullet list)

Test on 3–5 golden dataset questions. Save outputs to
`experiments/extraction_examples.json`.

**Outcome:** proof that your pipeline can handle structured downstream tasks,
not just QA.

## Day 3 — API scaffolding (~5h)

**Goal:** design the FastAPI interface and validate it works with your code.

Create `src/api.py`:
````python
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel

class IngestRequest(BaseModel):
    filepath: str  # relative to data/texts/
    chunking_strategy: str = "fixed"

class QueryRequest(BaseModel):
    query: str
    top_k: int = 3
    model: str = "phi3.5"

app = FastAPI()

@app.post("/ingest")
def ingest(req: IngestRequest, background_tasks: BackgroundTasks):
    # Queue chunking and embedding in the background
    # Return immediately with job ID
    pass

@app.post("/query")
def query(req: QueryRequest):
    # Use traced_ask() from Day 1
    # Return answer + context + scores
    pass
````

- Validate that FastAPI can import your modules (fix any import issues now)
- Run locally: `uvicorn src.api:app --reload`
- Test `/query` endpoint with a curl or Postman
- Document endpoints in docstrings

**Outcome:** working API that calls your existing pipeline code.

## Day 4 — Response schema and documentation (~4h)

**Goal:** design clean response formats and add to README.

Define Pydantic response models:
````python
class Chunk(BaseModel):
    text: str
    source: str
    similarity: float

class QueryResponse(BaseModel):
    question: str
    answer: str
    context: list[Chunk]
    metrics: dict  # faithfulness, relevance, etc. if available
    model: str
    latency_ms: float
````

Update `/query` to return `QueryResponse`.

Add to `README.md`:
- API section with endpoint descriptions
- Example requests/responses (copy-paste from actual calls)
- Setup instructions: `uv run uvicorn src.api:app --reload`

**Outcome:** API is self-documenting; someone can read README and use it
without source code inspection.

## Day 5 — Integration test and Week 6 prep (~5h)

**Goal:** verify the entire API works end-to-end and plan for Docker.

- Write a simple test script `scripts/test_api.py`:
  - Start FastAPI server (subprocess or manual)
  - Make 5–10 requests to `/query` endpoint
  - Verify responses match expected schema
  - Print latencies
- Document in `experiments/api_test_results.txt`
- Plan for Week 6:
  - What additional configuration (env vars, config file) does the API need?
  - Which endpoints need auth? (probably none for portfolio, but think about it)
  - How should ChromaDB and Ollama be configured in Docker?

Update `README.md` with a "Running the API" section:
````bash
# Terminal 1: start Ollama (if not running)
ollama serve

# Terminal 2: start the API
uv run uvicorn src.api:app --reload --port 8000

# Terminal 3: test it
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is RAG?"}'
````

**Outcome:** working API with tests and clear documentation for Week 6 Dockerization.

## End-of-week checklist

- [ ] LangSmith or MLflow tracing integrated into `ask()`
- [ ] `src/extraction.py` with entity/action-item extraction working
- [ ] `experiments/extraction_examples.json` with examples
- [ ] `src/api.py` with `/query` endpoint and Pydantic schemas
- [ ] FastAPI running and tested locally
- [ ] Example requests/responses documented in README
- [ ] `scripts/test_api.py` validates API responses
- [ ] Plan for Docker (Week 6 preparation)

## Notes

- Don't over-engineer the API yet. Simple `/query` endpoint that takes a
  question and returns an answer is enough for now. Auth, rate limiting,
  caching — leave for Week 6 if time allows.
- LangSmith or MLflow traces are impressive in interviews. Save screenshots
  of a trace showing retrieval + generation flow.
- Extraction is a "bonus feature" — if it's taking too long, simplify to
  just returning top-5 entities via regex. The point is showing you think
  about downstream uses.