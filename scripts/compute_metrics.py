import json
from pathlib import Path

from src.evaluation import metrics, mean
from src.params import GROUPED_PARAMS

TOP_KS = [1, 3, 5, 10]

for model, sizes in GROUPED_PARAMS.items():
    for size, strategies in sizes.items():
        output_path = Path(f"experiments/retrieval_metrics/{model}_size{size}.json")

        if output_path.exists():
            print(f"Skipping {model}/size{size} (already computed)")
            continue

        print(f"Model: {model}, size: {size}")
        result = {}
        for strategy, params in strategies.items():
            print(f"  Strategy: {strategy}, params: {params}")
            result[strategy] = {}
            for k in TOP_KS:
                _, rak, mrr = metrics(params, top_k=k)
                result[strategy][f"k{k}"] = {
                    "recall": round(mean(rak), 4),
                    "mrr": round(mean(mrr), 4),
                }

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, indent=2))
        print(f"  Saved to {output_path}")
