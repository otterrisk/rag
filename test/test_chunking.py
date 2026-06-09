import unittest

from src import chunking
from src.chunking import CHUNKING, ChunkingStrategy
from src.params import RetrievalParams, StrategyParams


class TestFixedChunking(unittest.TestCase):

    def test_calling(self):
        p = RetrievalParams('nomic-embed-text', ChunkingStrategy.FIXED, StrategyParams(300))
        CHUNKING[p.strategy](text="abc", **p.params)
        self.assertEqual({**p.params}, {'size': 300})



    def test_something(self):
        inp = 'abcd'
        chunks = chunking.chunk_fixed(inp, 1)
        self.assertEqual(['a', 'b', 'c', 'd'], chunks)  # add assertion here

    def test_something_else(self):
        inp = 'abcd'
        chunks = chunking.chunk_fixed(inp, 2)
        self.assertEqual(['ab', 'cd'], chunks)  # add assertion here


class TestSlidingChunking(unittest.TestCase):

    def test_something(self):
        inp = 'abcd'
        chunks = chunking.chunk_sliding(inp, 2, 1)
        self.assertEqual(['ab', 'bc', 'cd'], chunks)  # add assertion here

    def test_something_else(self):
        inp = 'abcd'
        chunks = chunking.chunk_sliding(inp, 2, 2)
        self.assertEqual(['ab', 'cd'], chunks)  # add assertion here


if __name__ == '__main__':
    unittest.main()
