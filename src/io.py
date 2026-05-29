import pickle
from pathlib import Path


def pickle_dump(obj, file_path: str):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as f:
        pickle.dump(obj, f)


def pickle_load(file_path: str):
    path = Path(file_path)
    with path.open('rb') as f:
        return pickle.load(f)
