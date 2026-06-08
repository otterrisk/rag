# Week 6 Plan: Docker Compose — One Command to Run Everything

## Goal

Package the entire pipeline as a Docker Compose stack so someone can clone
the repo, run `docker compose up`, and have a working RAG system in minutes.
This is production thinking — the kind of thing that impresses in interviews.

## Day 1 — Dockerfile for API service (~4h)

**Goal:** containerize the FastAPI application.

Create `Dockerfile`:
````dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (for pdftotext, Ollama client, etc.)
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Copy project files
COPY pyproject.toml uv.lock* .
COPY src/ src/
COPY scripts/ scripts/

# Install dependencies
RUN uv pip install --no-cache -e .

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
````

Build and test locally:
````bash
docker build -t rag-pipeline:latest .
docker run -p 8000:8000 rag-pipeline:latest
````

Test the API is reachable at `http://localhost:8000`.

**Outcome:** Docker image that runs the FastAPI service.

## Day 2 — Docker Compose orchestration (~4h)

**Goal:** define a multi-container stack: API + ChromaDB + Ollama.

Create `docker-compose.yml`:
````yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: rag-ollama
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "11434:11434"
    environment:
      - OLLAMA_MODELS=/root/.ollama/models
    # Note: models must be pulled manually or via script

  api:
    build: .
    container_name: rag-api
    ports:
      - "8000:8000"
    depends_on:
      - ollama
    volumes:
      - ./data/chromadb:/app/data/chromadb
      - ./data/texts:/app/data/texts:ro
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - PYTHONUNBUFFERED=1
    command: >
      sh -c "sleep 10 && 
             uv run python scripts/build_vectorstore.py && 
             uv run uvicorn src.api:app --host 0.0.0.0 --port 8000"

volumes:
  ollama_data:
````

Test locally:
````bash
docker compose up
# Should take 30s–2min to start API and build vectorstore
# Then POST to http://localhost:8000/query
````

**Outcome:** one command to run the entire stack.

## Day 3 — Model pre-download and initialization (~4h)

**Goal:** ensure the stack comes with models pre-loaded (or downloads them on first run).

Options:

**Option A (simpler):** Add a script that pulls models on first startup
````python
# scripts/ensure_models.py
import ollama
models_to_pull = ["phi3.5", "nomic-embed-text", "mxbai-embed-large"]
for model in models_to_pull:
    try:
        ollama.pull(model)
    except:
        print(f"Model {model} already exists or failed to pull")
````

Call from docker-compose before the API starts:
````yaml
command: >
  sh -c "uv run python scripts/ensure_models.py && 
         uv run python scripts/build_vectorstore.py && 
         uv run uvicorn src.api:app --host 0.0.0.0 --port 8000"
````

**Option B (more robust):** Bake models into the Ollama image at build time
(more complex, requires Dockerfile for Ollama).

Recommend **Option A** for simplicity.

Update `README.md` with:
````markdown
## Quick Start (Docker)

```bash
git clone <your-repo>
cd <your-repo>
docker compose up
# First run: downloads models + builds vectorstore (~10 minutes)
# Subsequent runs: ~10 seconds
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is retrieval-augmented generation?"}'
```
````

**Outcome:** models are automatically available in the container.

## Day 4 — Volume management and persistence (~4h)

**Goal:** ensure data survives container restarts and is manageable.

Update `docker-compose.yml` volumes:
- ChromaDB state persists in `data/chromadb/` (bind mount)
- Text files mounted read-only (no accidental changes in container)
- Ollama models in named volume `ollama_data` (cleaner than bind mount)

Test:
- Stop and restart the container: `docker compose down && docker compose up`
- Verify ChromaDB data is still there
- Verify queries still work

Add to `.dockerignore`:
````
.git .gitignore *.pyc pycache .pytest_cache experiments/ notebooks/
````

This keeps the image small (no unnecessary files).

**Outcome:** data persists cleanly, no surprises on container restart.

## Day 5 — Documentation and final checks (~5h)

**Goal:** document the stack and prepare for Week 7.

Update `README.md` with sections:
1. **Quick Start (Docker)** — copy-paste command above
2. **Manual Setup (without Docker)** — for development
3. **Project Structure** — brief overview of src/, data/, etc.
4. **API Reference** — endpoint documentation + examples
5. **Performance** — latency estimates (retrieval: X ms, generation: Y ms)
6. **Troubleshooting** — "port 8000 already in use", etc.

Create `docker-compose.override.yml` for local development (optional):
````yaml
services:
  api:
    command: uv run uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
    volumes:
      - ./src:/app/src
      - ./scripts:/app/scripts
````

This allows hot-reloading during development.

Test the full startup fresh:
````bash
rm -rf data/chromadb  # Fresh start
docker compose down
docker compose up
# Measure time: should be X seconds on first run, Y seconds after
````

Document observed latencies in README.

**Outcome:** comprehensive documentation ready for someone to clone and run.

## End-of-week checklist

- [ ] `Dockerfile` builds successfully
- [ ] `docker-compose.yml` orchestrates API + Ollama + ChromaDB
- [ ] `scripts/ensure_models.py` pulls models on first startup
- [ ] Volumes persist data across restarts
- [ ] `.dockerignore` reduces image size
- [ ] `README.md` has comprehensive Docker Quick Start
- [ ] Fresh `docker compose up` works end-to-end
- [ ] Latencies documented (retrieval ms, generation ms)
- [ ] `docker-compose.override.yml` for local hot-reload (optional but nice)

## Notes

- Building the Docker image first time may take 2–3 minutes (pip install).
  Subsequent builds cache dependencies and are faster.
- Ollama model download is large (~5–10 GB for all three models). First
  startup will be slow; document this expectation.
- This Week 6 Docker stack is what you show in interviews: "Clone, run one
  command, try it immediately." Very impressive for a portfolio project.