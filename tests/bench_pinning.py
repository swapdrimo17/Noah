"""Role-lesson pinning benchmark on a fixed synthetic set (no real data).

One agent (sage) has 12 founder-confirmed, project-neutral lessons on distinct topics, written oldest to newest.
12 tasks each name the one lesson a reviewer would want pinned for it. The set was written before the ranking
change and is not tuned to it. Only 5 lessons can be pinned, so newest-only pinning can never reach the 7 oldest.
Reports hit@5 (the intended lesson is among the pinned 5), hit@1, and the median time of one role_lessons call.
Usage: python3 -B bench_pinning.py   (prints JSON). Set NEWEST_ONLY=1 to measure the old behaviour (no query).
"""
import hashlib, json, os, shutil, statistics, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from bench_capacity import BASE, _chain, M  # noqa: E402

LESSONS = [  # (key, title, content, tags), oldest first
    ("grading", "Grade every source explicitly", "Classify each cited source as strong, weak or unusable and give the reason.", ["sources", "grading"]),
    ("dates", "Check the publication date", "A statistic without a date may be stale; record when each figure was published.", ["dates", "statistics"]),
    ("licence", "Confirm the licence before reuse", "Before recommending a library or dataset, read its licence and note any copyleft terms.", ["licence", "dependencies"]),
    ("sample", "Report the sample size", "When quoting a study, give its sample size and whether it was randomized.", ["studies", "sample"]),
    ("security", "Look for injection paths", "In a code review, trace every input that reaches a shell, SQL query or template.", ["security", "review"]),
    ("benchmark", "Distrust single benchmark runs", "One timing run is noise; ask for the median of several runs on the same machine.", ["benchmark", "timing"]),
    ("scope", "Stay inside the assigned scope", "Answer the question that was assigned; list other findings separately as out of scope.", ["scope"]),
    ("quotes", "Quote primary sources", "Prefer the original paper or official page over a blog that summarizes it.", ["primary", "sources"]),
    ("tests", "Ask what the tests cover", "A passing suite proves little until you know which behaviours the tests exercise.", ["tests", "coverage"]),
    ("privacy", "Flag personal data", "Point out any personal data in logs, exports or examples and ask whether it must be kept.", ["privacy", "data"]),
    ("units", "Check units and currencies", "Confirm the unit, currency and year of every number before comparing two figures.", ["units", "currency"]),
    ("uncertain", "State uncertainty plainly", "Say which conclusions are confirmed and which are inferences, and how confident you are.", ["uncertainty"]),
]

TASKS = [  # (objective, intended lesson key)
    ("Assess the reliability of the sources cited in the market report", "grading"),
    ("Review the licence terms of the charting library we plan to adopt", "licence"),
    ("Evaluate the clinical study behind the sleep app's claims", "sample"),
    ("Security review of the upload handler that builds a shell command", "security"),
    ("Check whether the claimed 3x speedup in the benchmark results holds", "benchmark"),
    ("Summarize what the new test suite actually covers", "tests"),
    ("Audit the export feature for personal data in the logs", "privacy"),
    ("Compare the two vendors' prices quoted in euros and dollars", "units"),
    ("Find how old the usage statistics in the pitch deck are", "dates"),
    ("Check the original paper behind the blog post's claim", "quotes"),
    ("Review the migration plan for hidden risks", "uncertain"),  # weak wording match: honest hard case
    ("Research competitor pricing pages", "scope"),  # no wording match: honest miss expected
]


def build(store):
    recs, ids = [], {}
    for i, (key, title, content, tags) in enumerate(LESSONS, 1):
        rid = "MEM-20270102-" + hashlib.sha256(f"pin#{key}".encode()).hexdigest()[:6]
        t = f"2027-01-02T00:{i:02d}:00Z"
        recs.append(dict(BASE, id=rid, rev=1, created_at=t, updated_at=t, scope="agent:sage", project_id="general",
                         kind="procedural", type="mistake", category="reporting-error", title=title, content=content,
                         tags=tags, confidence="high", trust="founder_confirmed", status="active",
                         founder_confirmation={"quote": "approved (synthetic)", "at": t}))
        ids[key] = rid
    p = os.path.join(store, "agents/sage/ledger.jsonl")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(_chain(recs)) + "\n")
    return ids


def run(newest_only=False, reps=200):
    store = tempfile.mkdtemp(prefix="noah-pin-")
    try:
        ids = build(store)
        hit5 = hit1 = 0
        rows = []
        for objective, key in TASKS:
            kw = {} if newest_only else {"query": objective}
            got = [r["record"]["id"] for r in M.role_lessons(store, "sage", **kw)]
            ok5, ok1 = ids[key] in got, bool(got) and got[0] == ids[key]
            hit5 += ok5; hit1 += ok1
            rows.append({"task": objective, "want": key, "hit@5": ok5, "hit@1": ok1})
        times = []
        for _ in range(reps):
            kw = {} if newest_only else {"query": TASKS[0][0]}
            t = time.perf_counter(); M.role_lessons(store, "sage", **kw); times.append((time.perf_counter() - t) * 1000)
        return {"mode": "newest_only" if newest_only else "relevance", "tasks": len(TASKS),
                "hit@5": hit5, "hit@1": hit1, "median_call_ms": round(statistics.median(times), 4), "rows": rows}
    finally:
        shutil.rmtree(store, ignore_errors=True)


if __name__ == "__main__":
    print(json.dumps(run(newest_only=bool(os.environ.get("NEWEST_ONLY"))), indent=1))
