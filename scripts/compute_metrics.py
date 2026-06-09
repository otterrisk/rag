import json
from pathlib import Path

from src.chunking import ChunkingStrategy
from src.evaluation import metrics, mean
from src.params import GROUPED_PARAMS
from src.plotting import plot_retrieval_metrics

TOP_KS = [1, 3, 5, 10]

for size in GROUPED_PARAMS.keys():
    print(f"Size: {size}")
    result = {}
    for strategy in GROUPED_PARAMS[size].keys():
        params = GROUPED_PARAMS[size][strategy]
        print(f"Strategy: {strategy}, params: {params}")
        result[strategy] = {}
        for k in TOP_KS:
            rak, mrr = metrics(params, top_k=k)
            result[strategy][f"k{k}"] = {
                "recall": round(mean(rak), 4),
                "mrr": round(mean(mrr), 4),
            }

    output_path = Path(f"experiments/retrieval_metrics/size{size}.json")
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2))
    print(f"Saved to {output_path}")

    p = GROUPED_PARAMS[size][ChunkingStrategy.SLIDING]
    fig = plot_retrieval_metrics(p, result)
    fig.savefig(f"experiments/retrieval_metrics/size{size}.png", dpi=150, bbox_inches="tight")
