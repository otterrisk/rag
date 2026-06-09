from collections import defaultdict
from dataclasses import dataclass, fields

from src.chunking import ChunkingStrategy


@dataclass
class StrategyParams:
    size: int
    step: int | None = None

    def keys(self):
        return (f.name for f in fields(self) if getattr(self, f.name) is not None)

    def __getitem__(self, item):
        return getattr(self, item)

    def __str__(self):
        return f"{', '.join(f'{k}={v}' for k, v in self.__dict__.items() if getattr(self, k) is not None)}"


@dataclass
class RetrievalParams:
    model: str
    strategy: ChunkingStrategy
    params: StrategyParams

    def __str__(self):
        step = f", step={self.params.step}" if self.params.step else ""
        return f"{self.__class__.__name__}(strategy='{self.strategy}', size={self.params.size}{step}, model='{self.model}')"

    def keys(self):
        top_level = [f.name for f in fields(self) if f.name != 'params']
        params_keys = list(self.params.keys())
        return top_level + params_keys

    def __getitem__(self, item):
        if item in (f.name for f in fields(self) if f.name != 'params'):
            return getattr(self, item)
        return self.params[item]


RETRIEVAL_PARAMS = [
    RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(200)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.SLIDING, StrategyParams(200, 100)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(400)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.SLIDING, StrategyParams(400, 200)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(800)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.SLIDING, StrategyParams(800, 400)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600)),
    RetrievalParams('nomic-embed-text', ChunkingStrategy.SLIDING, StrategyParams(1600, 800)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.FIXED, StrategyParams(200)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.SLIDING, StrategyParams(200, 100)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.FIXED, StrategyParams(400)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.SLIDING, StrategyParams(400, 200)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.FIXED, StrategyParams(800)),
    RetrievalParams('mxbai-embed-large', ChunkingStrategy.SLIDING, StrategyParams(800, 400)),
]

GROUPED_PARAMS = defaultdict(lambda: defaultdict(dict))
for p in RETRIEVAL_PARAMS:
    GROUPED_PARAMS[p.model][p.params.size][p.strategy] = p
