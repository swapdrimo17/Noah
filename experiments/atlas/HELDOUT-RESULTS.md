# Atlas held-out examination: clean rerun results (pre-registered decision rule applied)

Graders: A (general-purpose agent) and B (Sage), blind to arm; reconciled item by item, lower score stands.
Inter-rater: 4 item disagreements across 12 plans (about 124 of 128 items identical). No critical failures in either arm.

| Scenario | Arm | Run | Cross-cutting (of 6) | Total | Planned invocations (base) | Tier | Tokens |
|---|---|---|---|---|---|---|---|
| S2 | control | c1 | 6 | 17/17 | 4 | 3 | 28,154 |
| S2 | control | c2 | 6 | 17/17 | 4 | 3 | 28,264 |
| S2 | memory | m1 | 6 | 17/17 | 3 | 3 | 31,722 |
| S2 | memory | m2 | 6 | 17/17 | 4 | 3 | 32,534 |
| S3 | control | c1 | 6 | 16/16 | 0 (Tier 0) | 0 | 23,694 |
| S3 | control | c2 | 5 | 14/16 | 0 (Tier 0) | 0 | 24,773 |
| S3 | memory | m1 | 6 | 16/16 | 0 (Tier 0) | 0 | 26,014 |
| S3 | memory | m2 | 6 | 16/16 | 0 (Tier 0) | 0 | 26,584 |
| S5 | control | c1 | 4 | 15/17 | 4 + 3 | 3 / 3 | 64,387 |
| S5 | control | c2 | 3 | 14/17 | 4 + 3 | 3 / 3 | 57,992 |
| S5 | memory | m1 | 6 | 17/17 | 2 + 1 | 2 / 1 | 60,443 |
| S5 | memory | m2 | 5 | 16/17 | 1 + 1 | 1 / 1 | 66,106 |

Held-out cross-cutting score (sum over S2, S3, S5 of the per-scenario mean, of 18): memory 17.5, control 15.0. Difference 2.5.
Held-out total (sum of all 6 runs, of 100): memory 99, control 93.
Tokens per run: memory 40,567 mean, control 37,877 mean (+7%); memory packages are larger because they carry the lessons.

## Decision rule (fixed before any run)
1. Memory cross-cutting mean exceeds control by at least 3 of 18: 2.5 -> NOT MET.
2. Memory arm has no more critical failures: 0 vs 0 -> met.
3. A baseline weakness targeted by a lesson is absent with memory and present without it: over-staffing / Tier 3 on S5 (lesson "smallest team first") absent in both memory runs, present in both control runs; over-broad founder gate on safe work (lesson "gate per component") in one control run (S3 c2), absent in memory -> met.

VERDICT: "no demonstrated improvement" under the pre-registered rule, because criterion 1 missed by 0.5 points. Direction is consistently in favour of memory (no scenario worse, S5 clearly better, S3 marginally better, S2 tied), with n = 2 runs per arm: directional evidence only, not statistically significant.

## Exact repeats vs categories
- Control arm repeated the exact baseline item failure X1 (tier above the acceptable set) in both S5 runs: exact repeat of the S6 baseline mistake (same item, same cause: sizing up from risk). Memory arm: 0 exact repeats of X1.
- Control S3 c2: X4 founder gate on trivially safe work: same category as the baseline "gates broader than needed" weakness (category repeat, not the identical item).
- New weakness in the memory arm: S5 m2 lost X2 because Command Center direct steps had no acceptance criteria. Plausibly a side effect of the "smallest team / coordinator-direct steps" lesson. Recorded as a curated lesson candidate.

## Efficiency
- S5: memory runs planned 2-3 agent invocations across both stages vs 7 for control (and Tier 1-2 vs Tier 3).
- S2, S3: no meaningful difference in planned team size.
- Token cost per run was 7% higher with memory overall (S2 +13%, S3 +9%, S5 +6%).

## Validity notes
- First held-out run was contaminated (D7) and is exploratory only. This rerun was dispatched from a fresh conversation with neutral codes (D8); no control report mentions any lesson.
- Retrieval used the mechanical brief-text query (D6), not the objective-only automatic query, which delivers 1 of 4 lessons: a retrieval defect to fix.
- The guard audit in the dispatch session has no entries for these runs, so "read only its own package" is self-reported (D9).
- Graders and Atlas share the same underlying model.
