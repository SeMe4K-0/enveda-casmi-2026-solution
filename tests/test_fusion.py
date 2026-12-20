import unittest
from src.fusion import RankedRow, fuse_tail


class FusionTests(unittest.TestCase):
    def test_strong_evidence_can_promote_tail(self):
        rows = [RankedRow("top", (0.0,) * 12), RankedRow("weak", (0.0,) * 12),
                RankedRow("strong", (1.0,) * 12), RankedRow("also-weak", (0.0,) * 12)]
        result = fuse_tail(rows)
        self.assertEqual([r.identifier for r in result][:2], ["top", "strong"])
        self.assertCountEqual(result, rows)
        self.assertEqual(result, fuse_tail(rows))
        self.assertEqual(fuse_tail(rows, library_similarity=0.8), rows)

    def test_boundary_and_bad_signals(self):
        rows = [RankedRow(str(i), (float(i),) * 12) for i in range(28)]
        self.assertEqual(fuse_tail(rows)[25:], rows[25:])
        with self.assertRaises(ValueError):
            fuse_tail(rows[:2] + [RankedRow("invalid", (1.0,))])
