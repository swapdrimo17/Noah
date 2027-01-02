# Daily upgrade log

One real, measured improvement per run. Numbers are from the run's own benchmark on synthetic data.

## Item list (in order)
1. Retrieval speed: cache the BM25 index; measure search latency at 100, 1,000 and 10,000 records. **Done 2026-12-30.**
2. Memory capacity: 10k and 50k record stress store; measure verify, search, library time and file size; fix the worst bottleneck. **Done 2026-12-31.**
3. Smarter role-lesson pinning: rank approved lessons by relevance to the task (newest as fallback), still capped at 5. **Done 2027-01-01.**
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

## 2026-12-31 — item 2, memory capacity stress test (native v1.5.5)
- Change: new `tests/bench_capacity.py` (realistic inbox → curated → promoted shape). `cmd_verify` in `plugin/memory/memory.py` now builds a seq index of the inbox once instead of scanning the inbox for every promoted record. New `tests/test_v155.py` (9 tests) compares it with the old logic.
- Measured before the fix (verify, s): 0.30 (1,000), 1.95 (2,000), 5.8 (4,000), 122.5 (10,000), not finished after 9 minutes (50,000; stopped, about 50 minutes projected). That is quadratic growth.
- After (s): verify 0.12 (1,000), 1.1 (10,000, median of 3), 9.4 (50,000). First search 0.30 s and 2.2 s, library 0.14 s and 1.1 s at 10,000 and 50,000 (both unchanged by this fix). Store size: 35 MB at 10,000 records, 175 MB at 50,000.
- What failed: a planned test for an inbox line `{}` showed that verify crashes with KeyError('id') in `latest()` rather than reporting the line. I confirmed v1.5.4 does the same, so this is an existing bug, not a regression. It is logged here, not fixed. My first duplicate-seq test used `rewrite_ledger`, which re-sequences lines and hid the forgery; switched to a raw write.
- Sage's review: semantics identical (missing, string/int, duplicate seq; None vs empty inbox); no check weakened. It suggested `#None` and empty-inbox tests (added). It also noted that provenance compares only `id`, not the curated state or hash. That predates this change and is a possible future item.
- Not guarded: no test asserts verify stays linear. The benchmark is the only guard.
- Memory: saved project lesson MEM-20270101-1bbec8 to projects/noah-dev (verified); proposed general lesson MEM-20270101-27053f ("Shape stress data like real data") to the inbox, awaiting the founder. Rebuilt the library (it was stale since 2026-12-29). Added noah-dev to the store README.
- Next: item 3, smarter role-lesson pinning. Follow-ups: report id-less lines in verify instead of crashing; at 50,000 records the first search (2.2 s) is the next cost.

## 2027-01-01 — item 3, relevance-ranked role lessons (native v1.5.6)
- Change: `role_lessons()` in `plugin/memory/memory.py` takes the assignment's memory query and ranks the role's eligible lessons by BM25 (generic words ignored, tokens summed in sorted order so every process gets the same result); unscored lessons follow newest first. It takes `exclude` so the router drops lessons search already delivered before the cap of 5. `route.py` passes the query and the search ids. New `tests/bench_pinning.py` (fixed set, written before the ranking code) and `tests/test_v156.py` (11 tests).
- Before → after: hit@5 5/12 → 11/12; hit@1 1/12 → 10/12; on the 7 tasks whose lesson is among the oldest, 0/7 → 6/7. Call time 0.070 → 0.113 ms (median of 3 runs, 12 lessons). 369/369 tests, doctor OK.
- Honest limits: one of the 10 first-place hits came from the newest-first fallback, not relevance. "Research competitor pricing pages" still misses its scope lesson (no shared word); "prices quoted in euros" ranks the study lesson first because "quoted" stems like "quoting". Word overlap cannot see meaning.
- What failed: my first router test passed on the old code too (the lesson was found by search, and lessons written in the same second made "newest" arbitrary); rewritten so it fails on v1.5.5 and passes now. Sage's review found that the cap was applied before the router removed lessons search had already delivered, so ranked pinning could have delivered fewer distinct lessons than before; fixed with `exclude` and two tests. Sage also noted that summing over a Python set could order floats differently per process; fixed with sorted order.
- Next: item 4, context budget (package tokens per category). Follow-ups from earlier runs still open: verify crashes on an id-less ledger line; first search at 50,000 records (2.2 s).

