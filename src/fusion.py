"""Small, independent score-fusion example for already-ranked candidates."""
from dataclasses import dataclass
from math import log, isfinite
from .tail_rerank import zscores


@dataclass(frozen=True)
class RankedRow:
    identifier: str
    signals: tuple[float, ...]


def fuse_tail(rows, *, library_similarity=0.0, shield=0.80, rrf_k=4):
    """Illustrate shared late fusion; inputs are pool scores, not raw spectra.

    This example ranks eligible slots 2–25. The first eight columns are team
    signals, the last four external. Any competition-specific masks are outside
    its scope.
    """
    rows = list(rows)
    if library_similarity >= shield or len(rows) < 3:
        return rows
    tail = rows[1:25]
    if any(len(row.signals) != 12 or not all(isfinite(x) for x in row.signals)
           for row in tail):
        raise ValueError("Each eligible row must have twelve finite scores.")
    combined = [0.0] * len(tail)
    for col in range(12):
        values = [row.signals[col] for row in tail]
        standardized = zscores(values)
        indices = sorted(range(len(values)), key=lambda j: (-values[j], j))
        ranks = {j: rank for rank, j in enumerate(indices, start=1)}
        reciprocal = zscores([1.0 / (rrf_k + ranks[j]) for j in range(len(values))])
        weight = 0.55 / 8 if col < 8 else 0.45 / 4
        for j in range(len(values)):
            combined[j] += weight * (0.75 * standardized[j] + 0.25 * reciprocal[j])
    order = sorted(range(len(tail)), key=lambda j: (-(-log(j + 2) + 0.31 * combined[j]), j))
    return rows[:1] + [tail[j] for j in order] + rows[25:]
