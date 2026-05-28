import unittest

from src import chunking


class TestFixedChunking(unittest.TestCase):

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
