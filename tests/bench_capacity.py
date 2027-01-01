"""Memory capacity stress benchmark on synthetic stores (no real data).

Builds a store shaped like real use: every committed record went through the inbox (proposed, curated, then a
deprecated promotion marker, three inbox versions per record) and carries promoted_from back to its curated
inbox line. Committed records are split across org (10%), agents/forge (30%) and projects/bench (60%).
For each size it reports: ledger bytes, and in milliseconds (in-process, search cache cleared first)
  verify   - cmd_verify over every ledger
  search   - one first search (cold cache)
  library  - cmd_library into a temporary folder
Usage: python3 -B bench_capacity.py [N ...]   (default 10000 50000; prints JSON). Compare runs on one host.
Set BENCH_SKIP_VERIFY_OVER=N to skip verify above N records (for an engine where it is too slow to finish).
"""
import hashlib, json, os, random, shutil, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("PLUGIN_SRC", os.path.join(HERE, "..", "plugin")))
sys.path.insert(0, os.path.join(SRC, "memory")); sys.dont_write_bytecode = True
import memory as M  # noqa: E402
from bench_search import WORDS, QUERIES, clear  # noqa: E402

BASE = {"supersedes": None, "superseded_by": None, "contradicts": [], "verified_by": None, "verified_at": None,
        "verification_method": None, "founder_confirmation": None, "status_reason": None, "promoted_to": None,
        "review_by": None, "confidence_reason": None}


def _chain(recs):
    prev, out = M.GENESIS, []
    for i, rec in enumerate(recs, 1):
        rec = dict(rec, seq=i, prev_hash=prev)
        rec["hash"] = prev = M.record_hash(rec)
        out.append(M.canon(rec))
    return out


def build(store, n, seed=11):
    rnd = random.Random(seed)
    targets = [("org/ledger.jsonl", "org", "general")] * (n // 10) + \
              [("agents/forge/ledger.jsonl", "agent:forge", "bench")] * (n * 3 // 10)
    targets += [("projects/bench/ledger.jsonl", "project:bench", "bench")] * (n - len(targets))
    inbox, committed = [], {}
    for i, (rel, scope, pid) in enumerate(targets, 1):
        words = rnd.sample(WORDS, 12)
        rid = "MEM-20261231-" + hashlib.sha256(f"cap#{i}".encode()).hexdigest()[:6]
        t = f"2026-12-31T{(i // 3600) % 24:02d}:{(i // 60) % 60:02d}:{i % 60:02d}Z"
        rec = dict(BASE, id=rid, rev=1, created_at=t, updated_at=t, scope=scope, project_id=pid,
                   kind="procedural", type="engineering_solution", title=" ".join(words[:4]),
                   content=" ".join(words) + f" record {i}", tags=words[:2], confidence="medium",
                   trust="proposed", status="active")
        inbox.append(rec)
        inbox.append(dict(rec, rev=2, trust="curated", status_reason="curated by echo"))
        curated_seq = len(inbox)
        inbox.append(dict(rec, rev=3, trust="curated", status="deprecated", promoted_to=rel,
                          status_reason=f"promoted to {rel}"))
        committed.setdefault(rel, []).append(dict(rec, rev=3, trust="curated",
                                                  promoted_from=f"inbox/ledger.jsonl#{curated_seq}"))
    for rel, recs in [("inbox/ledger.jsonl", inbox)] + list(committed.items()):
        p = os.path.join(store, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(_chain(recs)) + "\n")


def timed(fn):
    clear()
    t = time.perf_counter()
    out = fn()
    return round((time.perf_counter() - t) * 1000, 1), out


def run(n):
    store = tempfile.mkdtemp(prefix="noah-cap-")
    lib = tempfile.mkdtemp(prefix="noah-cap-lib-")
    try:
        build(store, n)
        size = sum(os.path.getsize(os.path.join(store, r)) for r in M.all_ledgers(store))
        res = {"records": n, "bytes": size}
        skip = int(os.environ.get("BENCH_SKIP_VERIFY_OVER", "0") or 0)
        if skip and n > skip:
            res["verify_ms"] = None
        else:
            res["verify_ms"], rep = timed(lambda: M.cmd_verify(store))
            assert rep["ok"], [v["problems"][:1] for v in rep["ledgers"].values() if v["problems"]]
        res["search_ms"], _ = timed(lambda: M.search(store, QUERIES[0], "bench", "forge"))
        res["library_ms"], _ = timed(lambda: M.cmd_library(store, lib))
        return res
    finally:
        shutil.rmtree(store, ignore_errors=True)
        shutil.rmtree(lib, ignore_errors=True)


if __name__ == "__main__":
    sizes = [int(a) for a in sys.argv[1:]] or [10000, 50000]
    print(json.dumps({"engine": M.VERSION, "results": [run(n) for n in sizes]}, indent=2))
