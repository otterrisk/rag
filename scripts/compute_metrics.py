import json
from pathlib import Path

from src.evaluation import metrics, mean, ChunkingStrategy

CHUNK_SIZE = 200
SLIDING_STEP = 100
N_QUESTIONS = 19
TOP_KS = [1, 3, 5, 10]

output = {
    "chunk_size": CHUNK_SIZE,
    "sliding_step": SLIDING_STEP,
    "n_questions": N_QUESTIONS,
}

for strategy in ChunkingStrategy:
    output[strategy] = {}
    for k in TOP_KS:
        rak, mrr = metrics(strategy, top_k=k)
        output[strategy][f"k{k}"] = {
            "recall": round(mean(rak), 4),
            "mrr": round(mean(mrr), 4),
        }

output_path = Path(f"experiments/retrieval_metrics_size{CHUNK_SIZE}_step{SLIDING_STEP}.json")
output_path.parent.mkdir(exist_ok=True)
output_path.write_text(json.dumps(output, indent=2))
print(f"Saved to {output_path}")
