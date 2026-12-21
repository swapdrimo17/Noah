"""v1.4.3 brief-aware automatic retrieval: recall and irrelevant-memory injection, dev vs held-out.

Corpus: the 40 synthetic records of eval_retrieval.py. Each case is a generic objective plus a task brief.
Rule A (v1.4.2): automatic query = objective only. Rule B (v1.4.3): objective + context_terms(brief).
Both use the automatic threshold (AUTO_MIN_TERMS). Reported per set:
  recall@5 on relevant briefs, cases with no relevant record found, mean irrelevant records returned per
  relevant brief, and unrelated briefs that inject any memory.
The held-out file was written by a separate agent that did not see the dev set or the rule's code.
"""
import importlib.util, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("PLUGIN_SRC", os.path.join(HERE, "..", "v1.4.3")))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(SRC, "memory")); sys.dont_write_bytecode = True
import memory as M  # noqa: E402
import eval_retrieval as ER  # noqa: E402
spec = importlib.util.spec_from_file_location("route", os.path.join(SRC, "router", "route.py"))
RT = importlib.util.module_from_spec(spec); spec.loader.exec_module(RT)


def build_store():
    st = tempfile.mkdtemp(prefix="noah-evalbrief-"); ids = {}
    for key, (t, c, tags) in ER.R.items():
        h = M.head_of(M.read_lines(st, "inbox/ledger.jsonl"))
        p = M.cmd_propose(st, {"scope": "agent:forge", "project_id": "hkf", "kind": "procedural",
                               "type": "mistake" if "mistake" in tags else "engineering_solution",
                               **({"category": "other"} if "mistake" in tags else {}),
                               "title": t, "content": c, "tags": tags,
                               "source": {"agent": "forge", "assignment": "EVAL"}, "evidence": ["synthetic"]}, h)
        M.cmd_curate(st, p["id"], None, None, M.head_of(M.read_lines(st, "inbox/ledger.jsonl")))
        heads = {"inbox/ledger.jsonl": M.head_of(M.read_lines(st, "inbox/ledger.jsonl")),
                 "agents/forge/ledger.jsonl": M.head_of(M.read_lines(st, "agents/forge/ledger.jsonl"))}
        M.cmd_promote(st, p["id"], "curated", None, None, heads)
        ids[p["id"]] = key
    return st, ids


def query(obj, brief, rule):
    q = obj[:300]
    if rule == "B":
        extra = RT.context_terms([("brief", brief)], q)
        q = (q + " " + extra) if extra else q
    return q


def evaluate(st, ids, data, rule):
    got = lambda q: [ids[r["record"]["id"]] for r in M.search(st, q, "hkf", "forge", k=5, min_terms=M.AUTO_MIN_TERMS)["results"]][:5]
    rec = zero = irr = 0
    for c in data["relevant"]:
        g = got(query(data["objective"], c["brief"], rule))
        hit = [x for x in g if x in c["rel"]]
        rec += len(hit) / len(c["rel"]); zero += (not hit); irr += len([x for x in g if x not in c["rel"]])
    n = len(data["relevant"])
    inj = sum(bool(got(query(data["objective"], b, rule))) for b in data["unrelated"])
    return {"recall_at_5": round(rec / n, 3), "relevant_briefs_with_no_hit": f"{zero}/{n}",
            "irrelevant_records_per_relevant_brief": round(irr / n, 2),
            "unrelated_briefs_injecting": f"{inj}/{len(data['unrelated'])}"}


def main():
    st, ids = build_store()
    try:
        out = {}
        for name in ("brief_dev.json", "brief_heldout.json"):
            p = os.path.join(HERE, "data", name)
            if not os.path.exists(p):
                out[name] = "missing"; continue
            data = json.load(open(p))
            out[name] = {"rule_A_objective_only_v1.4.2": evaluate(st, ids, data, "A"),
                         "rule_B_objective_plus_brief_v1.4.3": evaluate(st, ids, data, "B")}
        print(json.dumps(out, indent=1))
    finally:
        shutil.rmtree(st)


if __name__ == "__main__":
    main()
