import pickle
from pathlib import Path


def pickle_dump(obj, file_path: Path):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open('wb') as f:
        pickle.dump(obj, f)


def pickle_load(file_path: Path):
    with file_path.open('rb') as f:
        return pickle.load(f)
