import numpy as np


def cosine_sim(v1: list[float], v2: list[float]):
    return float(np.dot(v1, v2) / np.linalg.norm(v1) / np.linalg.norm(v2))
