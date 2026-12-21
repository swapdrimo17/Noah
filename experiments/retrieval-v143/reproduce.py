"""Reproduce the frozen independent benchmark without modifying original data.
Pass the extracted original Claude candidate plugin path; no live store or model.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE / "frozen"
sys.dont_write_bytecode = True

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claude-plugin", type=Path, required=True)
    a = parser.parse_args()
    for line in (FROZEN / "DATA.sha256").read_text().splitlines():
        sha, name = line.split()
        src = FROZEN / ("data" if name.startswith("brief_") else "") / name
        if hashlib.sha256(src.read_bytes()).hexdigest() != sha:
            raise ValueError("Frozen evidence changed: " + name)
    os.environ["PLUGIN_SRC"] = str(a.claude_plugin.resolve())
    sys.path.insert(0, str(FROZEN))
    import eval_brief_retrieval as original
    merged = module("merged_router", ROOT / "plugin/router/route.py")
    st, ids = original.build_store()
    out = {}
    try:
        for name in ("brief_dev.json", "brief_heldout.json"):
            data = json.loads((FROZEN / "data" / name).read_text())
            def evaluate(get_ids):
                rec = zero = irr = 0
                for c in data["relevant"]:
                    g = get_ids(c["brief"])
                    hit = [x for x in g if x in c["rel"]]
                    rec += len(hit)/len(c["rel"])
                    zero += not hit
                    irr += len([x for x in g if x not in c["rel"]])
                n = len(data["relevant"])
                inj = sum(bool(get_ids(b)) for b in data["unrelated"])
                return {"recall_at_5": round(rec/n,3), "no_hit": f"{zero}/{n}",
                        "irrelevant_per_relevant": round(irr/n,2),
                        "unrelated_injecting": f"{inj}/{len(data['unrelated'])}"}
            def retrieve(m, q):
                return [ids[r["record"]["id"]] for r in m.search(st,q,"hkf","forge",k=5,min_terms=m.AUTO_MIN_TERMS)["results"]][:5]
            def route(brief, flag):
                spec = dict(objective=data["objective"], task_brief=brief, memory_from_context=flag,
                            project_id="hkf", agent="forge")
                _, entry = merged.retrieve_memory(spec, {"memory_store_base":str(Path(st).parent)}, st)
                return [ids[r["id"]] for r in entry["records"]][:5]
            results = {
                "original_objective_only": evaluate(lambda b: retrieve(original.M, original.query(data["objective"], b,"A"))),
                "original_claude_brief": evaluate(lambda b: retrieve(original.M, original.query(data["objective"],b,"B"))),
                "repo_rule_original_memory": evaluate(lambda b: retrieve(original.M, merged.automatic_query(data["objective"],b))),
                "merged_default_off": evaluate(lambda b: route(b,False)),
                "merged_explicitly_on": evaluate(lambda b: route(b,True)),
            }
            out[name] = results
        print(json.dumps(out, indent=2))
    finally:
        shutil.rmtree(st)
if __name__ == "__main__":
    main()
