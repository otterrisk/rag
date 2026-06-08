import json
from pathlib import Path

from src.annotation import find_all_relevant
from src.chunking import ChunkingStrategy
from src.io import golden_dataset
from src.vectorstore import get_collection

STRATEGIES = {
    ChunkingStrategy.FIXED: "annotations_fixed_200.json",
    ChunkingStrategy.SLIDING: "annotations_sliding_200_50.json",
}

for strategy, filename in STRATEGIES.items():
    collection = get_collection(strategy)
    results = []
    for record in golden_dataset():
        if record["type"] == "negative":
            continue
        refs = [(s["quote"], s["filename"]) for s in record["sources"]]
        relevant = find_all_relevant(collection, refs)
        results.append({
            "id": record["id"],
            "question": record["question"],
            "relevant_chunks": relevant,
        })

    output_path = Path("experiments") / filename
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(json.dumps(results, indent=2))
    print(f"Saved {len(results)} records to {output_path}")
