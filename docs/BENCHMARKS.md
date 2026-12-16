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

## Test suites (v1.4.0)

| Suite | Tests |
|---|---|
| Memory engine | 35 |
| Context Router | 66 |
| Router + memory | 11 |
| Identity migration (permissions identical to v1.3.1) | 12 |
| Guard behaviour (NOAH names) | 60 |
| Guard behaviour (legacy names through aliases) | 60 |
| **Total** | **244** |
