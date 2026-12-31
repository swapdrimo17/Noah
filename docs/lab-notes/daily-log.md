# Daily upgrade log

One real, measured improvement per run. Numbers are from the run's own benchmark on synthetic data.

## Item list (in order)
1. Retrieval speed: cache the BM25 index; measure search latency at 100, 1,000 and 10,000 records. **Done 2026-12-30.**
2. Memory capacity: 10k and 50k record stress store; measure verify, search, library time and file size; fix the worst bottleneck.
3. Smarter role-lesson pinning: rank approved lessons by relevance to the task (newest as fallback), still capped at 5.
4. Context budget: package tokens per category; shrink the largest modules without losing rules.
5. Duplicate detection: flag near-duplicate proposals before curation.
6. Retrieval quality: a new held-out query set written before tuning; report recall@5 honestly.
7. Router latency: profile route.py end to end and remove the top cost.
8. Ledger read speed: optional verified snapshot index; hash chain stays authoritative.
9. Library search: `memory.py library-search` over shelves.
10. Audit containment report: one command summarising audit_check per agent for a run.
11. Bridge robustness: tests for malformed or hostile GPT reply files.
12. Benchmarks page: dated table of every daily measurement (started 2026-12-30 in docs/BENCHMARKS.md).

## 2026-12-30 — item 1, cached BM25 index (native v1.5.4)
- Change: `plugin/memory/memory.py` caches each ledger's parsed, chain-checked, tokenized index, keyed by the SHA-256 of the file's bytes; `stem()` memoized. New `tests/bench_search.py` and `tests/test_v154.py` (10 tests).
- Before → after (ms, median of 3 runs, same host): repeat search 2.6 → 0.5 (100), 27.4 → 4.1 (1,000), 290.5 → 52.5 (10,000); first search 2.7 → 2.4, 26.6 → 21.3, 272.1 → 220.7.
- Results identical to v1.5.3 on 63 query/size/threshold combinations. 349/349 tests, doctor OK.
- What failed: my first version split lines with `str.splitlines()`, which also breaks on U+2028 inside JSON strings; caught before testing and covered by a test. Sage's review then found that results shared nested lists and dicts with the cache, and that a tampered line with missing fields crashed instead of being refused. Both fixed and tested. The bench's first IDs used Python's per-process `hash()`, which made before/after comparisons look different; switched to SHA-256 IDs.
- Limit: the one-shot `memory.py search` CLI runs one search per process, so it gets only the ~19% first-search gain. At 10,000 records a repeat search still costs ~52 ms, mostly hashing the 6.3 MB of ledgers and scoring.
- Next: item 2, memory capacity stress test (10k and 50k records).
