#!/usr/bin/env python3

from pathlib import Path

from src.io import pickle_load_all
from src.retrieval import ask

ROOT = Path(__file__).parent.parent

stores = {
    "fixed": pickle_load_all(f"{ROOT}/data/embeddings/", "*__fixed.pkl"),
    "sliding": pickle_load_all(f"{ROOT}/data/embeddings/", "*__sliding.pkl"),
}

configs = [
    {"store": {}, "top_k": 0},
    {"store": stores["fixed"], "top_k": 1},
    {"store": stores["fixed"], "top_k": 3},
    {"store": stores["sliding"], "top_k": 1},
    {"store": stores["sliding"], "top_k": 3},
]

questions = [
    "What is retrieval-augmented generation?",
    "What is the capital of France?",
]

for question in questions:
    for cfg in configs:
        response = ask(question, **cfg)
        print(f"{question}\ntop_k={cfg['top_k']}\n{response}\n---")
