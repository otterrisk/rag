import json
import pickle
from pathlib import Path

GOLDEN_DATASET_PATH = Path(__file__).parent.parent / "data" / "golden_dataset.json"


def golden_dataset(file_path: str = GOLDEN_DATASET_PATH):
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as f:
        records = json.load(f)
    yield from records


def pickle_dump(obj, file_path: str):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as f:
        pickle.dump(obj, f)


def pickle_load(file_path: str):
    path = Path(file_path)
    with path.open('rb') as f:
        return pickle.load(f)


def pickle_load_all(dir_path: str, pattern='*.pkl'):
    res = {}
    for path in Path(dir_path).glob(pattern):
        with path.open('rb') as f:
            d = pickle.load(f)
        if isinstance(d, dict):
            res.update(d)
    return res
