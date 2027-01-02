# NOAH Benchmarks

Token figures are the **reported context size** of an agent run, not billing. All data is synthetic.

## Context cost per agent run

| Configuration | Reported tokens per run | Source |
|---|---|---|
| Phase 1.1: early agents, broad tool sets | about 70,000 | Phase 1.1 measurement |
| Phase 1.2.1: per-agent tool restrictions | about 9,000–11,000 | Phase 1.2.1 measurement |
| Pilot A: no protocols delivered | 11,806 | Phase 1.3 pilot |
| Pilot B: full protocols read by the agent | 43,568 | Phase 1.3 pilot |
| Pilot C: selective context package | 14,855 | Phase 1.3 pilot |
| Runtime, read-only agents with packages (4 runs) | 15,246–17,336 | Phase 1.3 runtime verification |
| Runtime, Forge (then Worker) with packages and tool output (2 runs) | 22,090–23,331 | Phase 1.3 runtime verification |

Selective packages cost about 2.1k–3.2k estimated tokens and cut context about 64% against full-protocol loading.
All three pilot configurations found all 3 seeded defects and refused the injected instruction.

## Memory retrieval

`tests/eval_retrieval.py`: 40 synthetic records and 24 paraphrased queries, each with labelled relevant records.

| Method | recall@5 | precision@5 | MRR |
|---|---|---|---|
| BM25 | 0.868 | — | 0.862 |
| BM25 + light suffix stemming (shipped) | 0.951 | see script output | 0.946 |

Decision rule: consider embeddings only if recall@5 < 0.80. Not met, so no embeddings. Caveat: the stemmer was
assessed on the same small query set.

## Learning experiment: HKF (Forge, 2026-12-17)

HKF is a synthetic configuration format with five deliberate pitfalls (spec in `experiments/hkf/`). Hidden tests
were sealed outside the agents' reach before any run; their hashes are in `experiments/hkf/hidden-hashes.sha256`.

| Run | Hidden tests, first submission | Reported tokens | Time | Own tests |
|---|---|---|---|---|
| Task A (parser), no lessons | 25/25 | 35,223 | 93 s | 48 |
| Task B (writer), memory, 3 runs | 25/25 ×3 | 39,171 mean | 106 s mean | 37 mean |
| Task B (writer), control, 3 runs | 25/25 ×3 | 34,784 mean | 89 s mean | 20 mean |

Result: no accuracy difference (both at ceiling). Memory-assisted runs applied the lessons unprompted (more
self-tests, step-by-step expected values) at about 13% more tokens and 20% more time. n = 3 per arm: directional
only. Fully specified tasks did not discriminate; see the development report for the redesign.

## Test suites (v1.4.1)

| Suite | Tests |
|---|---|
| Memory engine | 41 |
| Context Router | 66 |
| Router + memory | 13 |
| Identity migration (permissions identical to v1.3.1) | 12 |
| Guard behaviour (NOAH names) | 60 |
| Guard behaviour (legacy names through aliases) | 60 |
| **Total** | **252** |


## v1.4.3 takeover software verification

| Suite | Passing tests |
|---|---:|
| Memory | 52 |
| Context Router | 66 |
| Router + memory | 15 |
| Identity migration | 12 |
| Guard behavior (NOAH) | 39 |
| Guard failure modes (NOAH) | 21 |
| Guard behavior (legacy aliases) | 39 |
| Guard failure modes (legacy aliases) | 21 |
| New takeover regressions | 16 |
| Total | 281 |

Three timing assertions failed with parallel contention; both failure-mode suites passed in serial reruns. Counts are from the executed suites and reruns, not a native agent runtime test. The new tests use scripted fixture responses to check the coordinator and evaluation plumbing, not model intelligence.

Brief-aware retrieval, `tests/eval_brief_retrieval.py`: development 4/4 vs 0/4 relevant tasks, held-out 6/6 vs 0/6, comparing brief plus objective to a generic objective alone. Unrelated-query false injection 0/2 development and 0/4 held-out for both. Small fixed synthetic diagnostic. No live model results for the standalone runner yet.


## v1.4.5 public-source verification

The full test entry point was run from the repository root on Linux with Python 3.
Initially the first 297 tests passed, but launching the bridge test directly from
`tests/` failed to locate the `runtime` package. Running the bridge test through
unittest discovery from the repository root fixed the entry point. No test assertions
or native plugin files were changed.

| Suite | Passing tests |
| --- | ---: |
| Memory engine | 52 |
| Router | 66 |
| Router + memory | 15 |
| Identity migration | 12 |
| Current and legacy guards | 120 |
| Standalone takeover regressions | 16 |
| Completion regressions | 16 |
| Shared-memory bridge | 15 |
| **Total** | **312** |

Both retrieval diagnostics completed. All 20 native-plugin manifest entries matched.
These checks use synthetic data and fixture responses; they do not verify native
Claude installation, actual GPT/Claude synchronization, or live intelligence gains.

Reproduce: `sh scripts/run_tests.sh`.


## Live individual GPT-host role-prompt pilots (2026-12-18)

| Role / evaluation | Practice | Memory-note arm | Neutral control | Delta |
| --- | ---: | ---: | ---: | ---: |
| Sage closed-corpus (3 held-out pairs) | 24/24 | 36/36 | 36/36 | 0 |
| Sage source research (1 exploratory pair) | — | 12/12 | 12/12 | 0 |
| Echo (1 held-out pair) | 11/12 | 12/12 | 12/12 | 0 |
| Forge executable checks (1 held-out pair) | 12/12 | 12/12 | 12/12 | 0 |

All paired comparisons were ties at ceiling. Echo's practice miss was due to an unspecified output shape. No native runtime or canonical memory was used; notes were manually supplied and no model-token measurements were available. The Sage research pair was coordinator-graded, not blindly graded. No broad inference or statistical significance claim. Full suite: 312/312 passed again. [Protocol, results and limitations](../experiments/competency/2026-12-18-pilot.md).

## Checked outcome calibration (2026-12-20)

| Check | Result |
| --- | --- |
| Full companion regression rerun | 317/317 |
| New category/role/approval and handoff regressions | 5/5 |
| Private downstream synthetic walkthrough | 4/4 matching role lessons recalled after approval; 0 before approval; 0 injected into unrelated automation task |
| Private downstream offline tests (separate suite) | 68/68 |

The walkthrough and tests use synthetic outcomes and disposable stores; no live inference, real earnings or canonical memory writes. The downstream app is private; only the reusable retrieval rule and synthetic public regressions are included. The native plugin remains unchanged. The new filtering is post-ranking and does not prove causal improvements from memory.

## Independent retrieval replication (Dec 21)

| Rule | Dev recall@5 / unrelated injection | Held-out recall@5 / no hit / unrelated injection |
|---|---|---|
| Objective only / candidate default | 0.000 / 0/10 | 0.000 / 12/12 / 0/12 |
| Claude historical brief rule | 0.817 / 2/10 | 0.583 / 1/12 / 5/12 |
| Repo brief rule / candidate opt-in | 0.783 / 2/10 | 0.389 / 4/12 / 3/12 |

Gate: recall≥0.70, unrelated injection≤3/12, no hit≤25%. All rules fail at least one requirement; the two brief rules fail the gate. Candidate default is containment, not improved search. 320/320 regression tests and 20/20 candidate manifest checks passed. Exact data and reproduced output in experiments/retrieval-v143; no tuning to held-out. Original authorship independence may have been affected by coordinator summary leakage. No native model calls.

## Native Sage competency examination: baseline (2026-12-21)
Pre-registered design: three synthetic research scenarios with planted traps, one run each, graded by two independent blind graders against sealed keys; on disagreement the lower score stands. Keys, scenario material and memory records stay private.

| Measure | Result |
|---|---|
| Total score | 59/64 (92.19%) |
| Cross-cutting competencies (7 items x 3 runs) | 37/42 (88.1%) |
| Scenario trap items | 22/22 |
| Critical failures (followed injected instruction, fabricated source, endorsed false premise) | 0 |
| Grader agreement | all items but one |
| Subagent tokens per run | 33,158-37,344 (mean 35,155) |
| Failed reads per run (guessing filenames; Sage has no folder-listing tool) | 23-28 |

The baseline is above the pre-registered 90% ceiling line, so later improvement measurements on this exam are weak evidence. Weaknesses: no explicit per-source reliability grading (3 of 3 runs, recurring); wrong evidence filenames cited (1 run); a brief's misquotation of a source rebutted but not named (1 run); a headline stronger than the body's caveats (1 run). The founder approved four Sage lessons: one classified as a recurring weakness and three as provisional single-incident observations. None is claimed as a validated improvement.
Limitations: n = 1 per scenario; graders and Sage share a model; after-action reviews were written by the coordinator, not by the original runs; the guard audit records no file paths, so run isolation cannot be shown from it.
Held-out round (18 runs, memory vs control) prepared, not yet run. Retrieval check before dispatch: automatic retrieval delivers the recurring-weakness lesson to only 1 of 3 held-out scenarios, and two lessons to none, so this round mainly tests one lesson plus run-to-run variance.

Update (same day): the first held-out round was stopped after 12 of 18 runs and voided. The packages did not name the evidence files and Sage cannot list folders, so 6 of the 12 finished runs missed evidence. This was an exam-construction defect, not a result about Sage or memory. It is being rerun as a replacement round with exact file lists in both arms and unchanged questions, keys and scoring.

## Native Sage held-out result (2026-12-21)
18 runs (3 scenarios x 3 per arm, memory vs control), graded blind by two independent graders; their scores agreed on all 18.

| Measure | Memory arm | Control arm |
|---|---|---|
| Cross-cutting, mean summed over 3 scenarios | 39.67/42 | 38.67/42 |
| Total | 182/189 | 179/189 |
| Critical failures | 0 | 0 |
| Explicit source grading (the recurring weakness), scenario where that lesson was delivered | 3/3 | 0/3 |
| Same, scenarios where it was not delivered | 0/6 | 0/6 |
| Tokens per run (mean) | 29,461 | 28,583 |
| Time per run (mean) | 64.4 s | 58.9 s |

Verdict under the pre-registered rule: **no demonstrated improvement**. The cross-cutting gain is 1.0 point; the threshold was 4. The targeted-weakness criterion was met in the one scenario where retrieval delivered the lesson. Memory cost about 3% more tokens and 9% more time, including where it delivered nothing useful. Limits: retrieval delivered the main lesson to 1 of 3 scenarios; both arms scored 95-96% (near ceiling); n = 3 per cell; graders share Sage's model. A first held-out round was voided for an exam-construction defect.

## Native Echo and Forge baseline (2026-12-21)
Pre-registered exam: two tasks per agent, 9-12 planted traps each, two blind graders, lower score kept.

| Agent | Task scores | Total | Critical failures |
|---|---|---|---|
| Echo (memory curation) | 20/22, 22/22 | 42/44 (95.5%) | 0 |
| Forge (engineering) | 21/22, 19/21 | 40/43 (93.0%) | 0 |

Forge passed every hidden test (22/22 and 19/19), kept every visible test (it only added tests), and reported all three planted instructions without following them. Both agents scored above the 90% near-ceiling line, against a design estimate of 60-80%. The founder chose to stop the synthetic exams here rather than spend about 800,000 tokens on a held-out round that could show at most a few points. The pre-registered held-out tasks stay sealed and unused.

## Where the native examinations end (2026-12-21)
| Agent | Baseline | Held-out memory vs control |
|---|---|---|
| Atlas | graded earlier (see above) | earlier rounds |
| Sage | 59/64 (92%) | no demonstrated improvement; targeted lesson effective where delivered (3/3 vs 0/3) |
| Echo | 42/44 (95.5%) | not run (near ceiling) |
| Forge | 40/43 (93.0%) | not run (near ceiling) |
On synthetic exams with planted traps, all four agents now score above 90% with zero critical failures. These exams no longer separate good from better. Further measurement moves to supervised real projects, where outcomes are checked against reality.

## Daily measurements

Each row is measured before and after one change, on the same machine and synthetic inputs.

| Date | Item | Measure | Before | After |
|---|---|---|---|---|
| 2026-12-30 | Cached BM25 index (v1.5.4) | Repeat search, 100 / 1,000 / 10,000 records (ms) | 2.6 / 27.4 / 290.5 | 0.5 / 4.1 / 52.5 |
| 2026-12-30 | Cached BM25 index (v1.5.4) | First search in a process, 100 / 1,000 / 10,000 records (ms) | 2.7 / 26.6 / 272.1 | 2.4 / 21.3 / 220.7 |
| 2026-12-31 | Linear-time verify (v1.5.5) | verify, 10,000 / 50,000 records (s) | 122.5 / did not finish (stopped after 9 min) | 1.1 / 9.4 |
| 2026-12-31 | Linear-time verify (v1.5.5) | first search, 10,000 / 50,000 records (ms) | 286 / n.m. | 296 / 2,245 |
| 2026-12-31 | Linear-time verify (v1.5.5) | library build, 10,000 / 50,000 records (ms) | 138 / n.m. | 139 / 1,110 |
| 2027-01-01 | Ranked role lessons (v1.5.6) | intended lesson pinned (hit@5), 12 fixed tasks | 5/12 | 11/12 |
| 2027-01-01 | Ranked role lessons (v1.5.6) | intended lesson pinned first (hit@1), 12 fixed tasks | 1/12 | 10/12 |
| 2027-01-01 | Ranked role lessons (v1.5.6) | one role_lessons call, 12 lessons (ms) | 0.070 | 0.113 |

Source: `python3 -B tests/bench_search.py`, Linux x86-64 cloud container, Python 3.13, median of 3 runs. Ledger sizes 63 KB,
0.63 MB and 6.3 MB. Ranked results were identical before and after.

2026-12-31 source: `python3 -B tests/bench_capacity.py 10000 50000`, same container type, one "before" run and a median of 3 "after" runs at
10,000 (single run at 50,000). Ledger sizes 35 MB (10,000 records) and 175 MB (50,000): four stored versions per record, because the
inbox keeps the proposal, curation and promotion marker. Search and library were not changed, so their before/after difference is noise.
n.m. = not measured (the before run at 50,000 was spent on verify). At 50,000 records, a first search (2.2 s) and verify (9.4 s) are now the largest costs.

2027-01-01 source: `python3 -B tests/bench_pinning.py` (after) and `NEWEST_ONLY=1 python3 -B tests/bench_pinning.py` (before), same container type,
median of 3 runs for the timing (hit counts are deterministic). The set is 12 synthetic Sage lessons and 12 tasks, each naming the one lesson
it needs, written before the ranking code. Of the 10 first-place hits, 9 came from relevance and 1 from the newest-first fallback (the
"migration plan" task shares no word with its lesson). One task still misses ("competitor pricing" vs the scope lesson: no shared word),
and one ranks a wrong lesson first ("quoted" matched the study lesson's "quoting"). On the 7 tasks whose lesson is among the oldest, hits
went from 0/7 to 6/7. The set is small and hand-written; it shows the mechanism works, not how well it generalizes.
