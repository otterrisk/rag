import json
from pathlib import Path

from src.chunking import ChunkingStrategy
from src.params import GROUPED_PARAMS
from src.plotting import plot_retrieval_metrics

for model, sizes in GROUPED_PARAMS.items():
    for size, strategies in sizes.items():
        json_path = Path(f"experiments/retrieval_metrics/{model}_size{size}.json")
        png_path = Path(f"experiments/retrieval_metrics/{model}_size{size}.png")

        if png_path.exists():
            print(f"Skipping {model}/size{size} (already plotted)")
            continue

        if not json_path.exists():
            print(f"Skipping {model}/size{size} (no json, run compute_metrics first)")
            continue

        result = json.loads(json_path.read_text())
        p = strategies[ChunkingStrategy.SLIDING]
        fig = plot_retrieval_metrics(p, result)
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
        print(f"Saved to {png_path}")
