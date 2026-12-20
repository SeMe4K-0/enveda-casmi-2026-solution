# Enveda CASMI 2026: bronze-medal solution

[Kaggle Solution Write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/writeups/449th-place-bronze-candidate-coverage-and-rank) · [Run the demo on Kaggle](https://www.kaggle.com/code/seme4k0/enveda-casmi-2026-rank-fusion-and-tail3-demo)

**Team:** Never gonna give you GOLD · **Result:** 449th place, bronze ([official Kaggle certificate](https://www.kaggle.com/certification/competitions/seme4k0/enveda-CASMI26-molecule-id-mass-spectra)).

## Final selected submissions

| Notebook (version 1) | Private MRR@25 | Public MRR@25 |
|---|---:|---:|
| `casmi26-547-rr-isocross-tail3` | 0.379 | 0.547 |
| `casmi26-547-rr-fiora-apexref` | 0.379 | 0.547 |

Kaggle displays both scores to three decimal places. The selected submissions are two separate variants, not a single combined entry.

## Task

Given a tandem mass spectrum, rank up to 25 candidate molecules. [MRR@25](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview/evaluation) rewards placing the first correct match high in the list. The scoring identifier is the first block of the InChIKey after tautomer canonicalization.

![Illustrative MRR@25 examples](img/07_metric_example.png)

## 1. Baseline

Both entries kept the upstream V66AG candidate and scorer stack. That stage retrieved possible structures from spectrum libraries and molecular catalogs and produced an initial ranking. We built on it rather than replacing it or retraining every scorer from scratch.

![Shared candidate and ranking pipeline](img/01_shared_pipeline.png)

## 2. What we added

- **An analog candidate channel.** Starting from nearby library spectra, we used mass shifts to propose one-step, site-specific structure edits. A LightGBM ranker scored those analogs. This channel could add candidates, but could not on its own promote one to rank 1.
- **A guarded agreement bonus.** When the virtual-candidate and analog channels agreed on an eligible structure, we boosted it rather than promoting all generated candidates. We also restored the earlier order for a weak positive-mode spectrum stratum where the late overlays were less reliable.
- **Late rank fusion.** For ranks 2–25, we mixed eight team-trained scores (55%) and four cached external scores (45%). The fusion combined standardized scores (75%) with reciprocal-rank fusion (25%, k = 4), then added that evidence to the log-rank score with a weight of 0.31. We protected rank 1 at this stage and shielded strong library matches (similarity ≥ 0.80).

## 3. Where the final entries differ

| Entry | Final modifications |
|---|---|
| **IsoCross Tail3** | Added RR IsoCross and a narrow RR-NP Quad rank-1 overlay. Tail3 reranked same-formula candidates in positions 3–25, combining standardized reciprocal position and RRIsoCross score. It kept the top two, froze slots filled by train-known connectivities, and skipped strong library hits (≥ 0.90). |
| **RR–FIORA–APEXREF** | Added a restricted RR fragment pass (up to two bond cleavages), a Neon17 rank-1 overlay, more conservative negative-mode FIORA gates, and a final lookup against APEXREF. The last stage allowed a high-confidence rank-1 update while protecting existing external-library rank-1 moves. |

FIORA and Neon17 appear in both branches. The final stages differ in which candidates are allowed to move and what evidence can change rank 1. The table describes those differences, not an isolated gain from each overlay.

![Which ranks and library hits the late stages protect](img/05_rank_protection.png)

![Where the selected notebooks diverged](img/02_finalist_branches.png)

## 4. What we learned

Coverage and ranking are different problems. First ask whether the correct structure is in the candidate pool. Only then ask why the ranker put it too low. Comparing rankers on the same candidate pools isolated that second question.

![Local diagnostic splitting retrieval and ranking misses](img/04_coverage_vs_ranking.png)

In a local fixed-pool comparison, one variant improved MRR by 0.0147 on 240 tuning cases but lost 0.0139 on 137 cases involving new structures. Both selected notebooks displayed 0.547 on the public leaderboard and 0.379 on the private leaderboard; these are different splits. The figure compares local rankers on fixed candidate pools, not complete submissions on the Kaggle leaderboard.

![Four local validation comparisons across RR, ENS2 and S6](img/06_validation_panels.png)

![A ranker gains on the tuning set but loses on a new-structure comparison](img/03_validation_reversal.png)

## 5. Run the code

Open [solution.ipynb](solution.ipynb) and run all cells (Python 3.10+, standard library only), or run the tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The [fusion module](src/fusion.py) and [tail reranking module](src/tail_rerank.py) demonstrate the ranking logic from already-scored candidates. The synthetic example exercises frozen slots, same-formula grouping, the top-25 boundary and strong library protection. Neither module generates or scores a molecular candidate from raw spectra. The [official competition Data tab](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data) is the authoritative access point for eligible participants. This repository does not include descriptors, prediction caches, third-party weights, or anything needed to recreate the official score from raw input.

## 6. Reproduction and credits

The first notebook was submitted by Semyon Davshits; the second was submitted by Ivan Safonov. This write-up describes the approach and does not by itself reproduce the scores: some inputs are not included. Do not redistribute competition data, competition-derived artifacts or third-party assets without documented permission. See the [competition rules](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules) for the companion Kaggle publication and licensing requirements.

This was a team effort. Thanks to Roman Rozen and the other contributors, the competition organizers, and the authors of the external models and reference libraries we used.
