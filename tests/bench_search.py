"""Search latency benchmark on synthetic stores (no real data).

Builds stores of N synthetic records (default 100, 1000, 10000), split across the org, agent and project
ledgers, with valid hash chains. For each size it reports, in milliseconds:
  cold  - the first search in a fresh process state (cache cleared, if the engine has one)
  warm  - median of repeated searches with different queries on the unchanged store
Usage: python3 -B bench_search.py [N ...]   (prints JSON). Timings depend on the machine; compare runs on one host.
"""
import hashlib, json, os, random, shutil, statistics, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("PLUGIN_SRC", os.path.join(HERE, "..", "plugin")))
sys.path.insert(0, os.path.join(SRC, "memory")); sys.dont_write_bytecode = True
import memory as M  # noqa: E402

WORDS = ("parser escaping comment duplicate continuation encoding serializer testing research planning security "
         "injection memory reporting python section whitespace network commit review latency cache index ledger "
         "router guard policy shelf library budget token module scope folder backup checksum archive retry "
         "timeout schema migration fixture benchmark profile queue worker thread socket render layout").split()
QUERIES = ["escaping before splitting fields", "cache the ledger index", "network retry timeout policy",
           "duplicate keys in a section", "router token budget module", "schema migration fixture",
           "security scope folder guard", "benchmark latency profile", "unicode encoding serializer",
           "worker queue thread socket"]


def build(store, n, seed=7):
    rnd = random.Random(seed)
    split = {"org/ledger.jsonl": n // 10, "agents/forge/ledger.jsonl": n * 3 // 10}
    split["projects/bench/ledger.jsonl"] = n - sum(split.values())
    for rel, count in split.items():
        p = os.path.join(store, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        prev, out = M.GENESIS, []
        for i in range(1, count + 1):
            words = rnd.sample(WORDS, 12)
            rec = {"id": "MEM-20261230-" + hashlib.sha256(f"{rel}#{i}".encode()).hexdigest()[:6], "rev": 1, "seq": i,
                   "created_at": "2026-12-30T00:00:00Z", "updated_at": f"2026-12-30T00:{i % 60:02d}:00Z",
                   "scope": "org" if rel.startswith("org") else "agent:forge" if "forge" in rel else "project:bench",
                   "project_id": "general" if not rel.startswith("projects") else "bench",
                   "kind": "procedural", "type": "engineering_solution", "title": " ".join(words[:4]),
                   "content": " ".join(words) + f" record {i}", "tags": words[:2], "trust": "verified",
                   "confidence": "medium", "status": "active", "contradicts": [], "prev_hash": prev}
            rec["hash"] = M.record_hash(rec)
            prev = rec["hash"]
            out.append(M.canon(rec))
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")


def clear():
    if hasattr(M, "_INDEX_CACHE"):
        M._INDEX_CACHE.clear()


def run(n, reps=10):
    store = tempfile.mkdtemp(prefix="noah-bench-")
    try:
        build(store, n)
        clear()
        t = time.perf_counter()
        M.search(store, QUERIES[0], "bench", "forge")
        cold = (time.perf_counter() - t) * 1000
        warm = []
        for i in range(reps):
            t = time.perf_counter()
            M.search(store, QUERIES[i % len(QUERIES)], "bench", "forge")
            warm.append((time.perf_counter() - t) * 1000)
        size = sum(os.path.getsize(os.path.join(store, r)) for r in M.all_ledgers(store))
        return {"records": n, "bytes": size, "cold_ms": round(cold, 1), "warm_median_ms": round(statistics.median(warm), 1)}
    finally:
        shutil.rmtree(store, ignore_errors=True)


if __name__ == "__main__":
    sizes = [int(a) for a in sys.argv[1:]] or [100, 1000, 10000]
    print(json.dumps({"engine": M.VERSION, "results": [run(n) for n in sizes]}, indent=2))
