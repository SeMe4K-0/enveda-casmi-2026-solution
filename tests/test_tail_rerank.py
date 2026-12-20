import unittest
from src.tail_rerank import Candidate, reciprocal_rank_at_25, reorder_tail, synthetic_candidates


class TailRerankTests(unittest.TestCase):
    def setUp(self):
        self.rows = synthetic_candidates()

    def test_positions_and_order(self):
        result = reorder_tail(self.rows, 0.30)
        self.assertEqual([r.identifier for r in result],
                         ["rank1", "rank2", "b", "frozen", "a", "other", "c", "missing"])
        self.assertEqual([r.formula for r in result], [r.formula for r in self.rows])
        self.assertCountEqual(result, self.rows)
        self.assertEqual(reorder_tail(self.rows, 0.30), result)
        self.assertEqual(self.rows[2].identifier, "a")

    def test_library_guard(self):
        self.assertEqual(reorder_tail(self.rows, 0.90), self.rows)

    def test_top_25_boundary(self):
        rows = self.rows + [Candidate(f"pad{i}", "A", float(i)) for i in range(20)]
        self.assertEqual(reorder_tail(rows, 0.30)[25:], rows[25:])

    def test_reciprocal_rank(self):
        self.assertEqual(reciprocal_rank_at_25(["a", "b"], "b"), 0.5)
        self.assertEqual(reciprocal_rank_at_25(["a", "b"], "c"), 0.0)
        self.assertEqual(reciprocal_rank_at_25(["a"] * 25 + ["b"], "b"), 0.0)
