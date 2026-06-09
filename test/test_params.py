import unittest

from src.chunking import ChunkingStrategy
from src.params import RetrievalParams, StrategyParams


class TestStrategyParams(unittest.TestCase):

    def test_unpack(self):
        p = StrategyParams(1600)
        self.assertEqual({'size': 1600}, {**p})

    def test_unpack_with_step(self):
        p = StrategyParams(1600, 800)
        self.assertEqual({'size': 1600, 'step': 800}, {**p})

    def test_str(self):
        p = StrategyParams(1600)
        self.assertEqual('size=1600', str(p))

    def test_str_with_step(self):
        p = StrategyParams(1600, 800)
        self.assertEqual('size=1600, step=800', str(p))

    def test_repr(self):
        p = StrategyParams(1600)
        self.assertEqual('StrategyParams(size=1600, step=None)', repr(p))

    def test_repr_with_step(self):
        p = StrategyParams(1600, 800)
        self.assertEqual('StrategyParams(size=1600, step=800)', repr(p))


class TestRetrievalParams(unittest.TestCase):

    def test_something(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600))
        self.assertEqual(p.strategy, ChunkingStrategy.FIXED)
        self.assertEqual(p.params.size, 1600)
        self.assertEqual(p.model, 'nomic-embed-text')

    def test_unpack(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600))
        self.assertEqual(
            {**p},
            {'model': 'nomic-embed-text', 'strategy': 'fixed', 'size': 1600}
        )

    def test_unpack_with_step(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600, 800))
        self.assertEqual(
            {**p},
            {'model': 'nomic-embed-text', 'strategy': 'fixed', 'size': 1600, 'step': 800}
        )

    def test_upack_params(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600))
        self.assertEqual({**p.params}, {'size': 1600})

    def test_upack_params_with_step(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(1600, 800))
        self.assertEqual({**p.params}, {'size': 1600, 'step': 800})


if __name__ == '__main__':
    unittest.main()
