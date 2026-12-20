"""Synthetic demonstration of the finalist's late-reranking constraints.

This is an independently written example, not the original Kaggle code.
The model scores are supplied by the caller, not computed from spectra.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import isfinite
from statistics import fmean, pstdev


@dataclass(frozen=True)
class Candidate:
    identifier: str
    formula: str
    model_score: float | None = None
    train_known: bool = False


def zscores(values):
    center = fmean(values)
    spread = pstdev(values)
    return [(v - center) / spread if spread else 0.0 for v in values]


def reorder_tail(candidates, library_similarity, *, library_cutoff=0.90):
    """Permute eligible slots only, with a deterministic original-slot tiebreak."""
    original = list(candidates)
    result = original.copy()
    if library_similarity >= library_cutoff:
        return result

    by_formula = defaultdict(list)
    for position, row in enumerate(original[:25]):
        if (position >= 2 and not row.train_known and row.model_score is not None
                and isfinite(row.model_score)):
            by_formula[row.formula].append(position)

    for slots in by_formula.values():
        if len(slots) < 2:
            continue
        # The synthetic example standardizes over eligible slots only.
        prior = zscores([1.0 / (3 + position) for position in slots])
        model = zscores([original[position].model_score for position in slots])
        sorted_indices = sorted(
            range(len(slots)), key=lambda j: (-(prior[j] + model[j]), slots[j])
        )
        for destination, source_index in zip(slots, sorted_indices):
            result[destination] = original[slots[source_index]]
    return result


def reciprocal_rank_at_25(canonical_ids, target):
    """Return one query's RR@25; IDs are assumed to be canonical already."""
    return next((1.0 / rank for rank, identifier in enumerate(canonical_ids[:25], 1)
                 if identifier == target), 0.0)


def synthetic_candidates():
    return [
        Candidate("rank1", "A", 50), Candidate("rank2", "B", -50),
        Candidate("a", "A", 0), Candidate("frozen", "A", 100, True),
        Candidate("b", "A", 10), Candidate("other", "B", 70),
        Candidate("c", "A", 9), Candidate("missing", "A"),
    ]
