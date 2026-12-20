# 449th place (bronze): candidate coverage and rank fusion

Our team, **Never gonna give you GOLD**, finished 449th and earned bronze ([certificate](https://www.kaggle.com/certification/competitions/seme4k0/enveda-CASMI26-molecule-id-mass-spectra)).

Kaggle shows two selected notebooks, both version 1: `casmi26-547-rr-isocross-tail3` (submitted by Semyon Davshits) and `casmi26-547-rr-fiora-apexref` (submitted by Ivan Safonov). Both display **0.379 private MRR@25** and **0.547 public MRR@25**, rounded to three decimal places.

## What we built on

Both final notebooks kept the upstream V66AG candidate and scorer stack. Our changes were mainly about which candidates could enter the pool and when a later stage was allowed to move them.

## What we changed

1. **Retrieve analogs the base stack may miss.** We proposed one-step molecular edits from mass-shifted library neighbors and scored them with LightGBM. This channel could add candidates but not take rank 1 by itself. Agreement with the virtual-candidate channel gave eligible candidates a bonus.
2. **Fuse late scores without replacing strong leaders.** Our late ranker combined eight team-trained scores with four cached external scores in a 55/45 mix. It blended standardized scores and reciprocal-rank fusion, reranked positions 2–25, and protected rank 1 and strong reference-library matches.
3. **Try two different finishing passes.** IsoCross Tail3 used RR IsoCross and a restricted RR-NP Quad overlay before reranking only positions 3–25. RR–FIORA–APEXREF used restricted RR fragmentation, a Neon17 rank-1 overlay, more conservative negative-mode FIORA gates and a final APEXREF library lookup that could update rank 1. Both branches contained FIORA; their gates and final stages differed.

## The debugging check that mattered most

When we missed a molecule, we first checked whether it was in the candidate pool at all. If it wasn't, the reranker couldn't fix it. If it was, we could compare alternative rankers on the same candidate pool.

That check changed how we read our experiments. One ranker gained 0.0147 MRR on a 240-case tuning set, then lost 0.0139 on a separate 137-case comparison involving new structures. These two differences are from our local comparisons, not Kaggle scores.

Thanks to Roman Rozen and the other team contributors, Enveda and Kaggle for hosting, and the authors of the external models and reference libraries.

The companion notebook demonstrates score fusion and Tail3 reranking on synthetic candidates. It does not process raw spectra or reproduce the leaderboard scores.
