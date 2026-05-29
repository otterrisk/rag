import unittest

from src.similarity import cosine_sim


class TestSimilarity(unittest.TestCase):

    def test_identical(self):
        res = cosine_sim([1, 2, 3], [1, 2, 3])
        self.assertEqual(res, 1)

    def test_parallel(self):
        res = cosine_sim([1, 2, 3], [2, 4, 6])
        self.assertEqual(res, 1)

    def test_orthogonal(self):
        res = cosine_sim([1, 0, 0], [0, 1, 0])
        self.assertEqual(res, 0)

    def test_opposite(self):
        res = cosine_sim([1, 0, 0], [-1, 0, 0])
        self.assertEqual(res, -1)


if __name__ == '__main__':
    unittest.main()
