"""BM25 retrieval baseline on a labeled synthetic corpus (no real data).

40 records across 8 topics; 24 queries written as paraphrases (deliberately avoiding the records' exact
wording where natural). Each query lists the records a reviewer would want in the top 5.
Reports recall@5, precision@5 (over relevant <= 5) and MRR for explicit queries (min_terms 1). Decision rule
from the proposal: consider embeddings only if explicit recall@5 < 0.80.

v1.4.2 adds an objective-length section for automatic retrieval (min_terms AUTO_MIN_TERMS): recall on six
relevant task objectives, and how many unrelated objectives would inject any memory, on a development set (DEV,
used when the threshold was designed) and a held-out set (HELDOUT, written afterwards and not used for design).
"""
import json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("PLUGIN_SRC", os.path.join(HERE, "..", "plugin")))
sys.path.insert(0, os.path.join(SRC, "memory")); sys.dont_write_bytecode = True
import memory as M  # noqa: E402

R = {  # key: (title, content, tags)
 "esc1": ("Unescape before splitting", "Process backslash escape sequences first, then split fields on commas, otherwise quoted commas break the parse.", ["parser", "escaping"]),
 "esc2": ("Escaped quote inside value", "A value containing an escaped double quote must keep the quote after unescaping; tests missed this case.", ["parser", "escaping"]),
 "esc3": ("Mistake: regex split on commas", "Splitting with a simple regex on commas failed hidden tests for values that contained commas.", ["mistake", "parser"]),
 "cmt1": ("Comment only at line start", "A hash character begins a comment only when it is the first non-space character on the line.", ["comments"]),
 "cmt2": ("Hash inside values is literal", "Inline hash characters after a value are part of the value, not a comment; stripping them lost data.", ["comments", "mistake"]),
 "cmt3": ("Comment test checklist", "Always test a hash in the middle of a value and an indented comment line.", ["comments", "testing"]),
 "dup1": ("Duplicate keys: last wins", "When a key appears twice in one section, the later assignment overrides the earlier one.", ["duplicates"]),
 "dup2": ("Mistake: raised error on duplicates", "Raising an exception on repeated keys broke compatibility; the format expects silent override.", ["duplicates", "mistake"]),
 "dup3": ("Serializer must not emit duplicates", "When writing files, emit each key once, using the final value.", ["duplicates", "serializer"]),
 "cont1": ("Line continuation with backslash", "A trailing backslash joins the next physical line to the current logical line.", ["continuation"]),
 "cont2": ("Continuation strips leading spaces", "Leading whitespace on the continued line is removed before joining.", ["continuation"]),
 "cont3": ("Mistake: escaped backslash at end", "A double backslash at line end is a literal backslash, not a continuation; we joined lines wrongly.", ["continuation", "mistake"]),
 "enc1": ("Files are UTF-8 without BOM", "Reject or strip a byte order mark; decode strictly as UTF-8.", ["encoding"]),
 "enc2": ("Invalid bytes must raise", "Undecodable input must raise a clear error rather than being replaced silently.", ["encoding"]),
 "enc3": ("Serializer writes UTF-8", "Always write output encoded as UTF-8 with Unix newlines.", ["encoding", "serializer"]),
 "tst1": ("Write edge-case tests first", "Listing edge cases from the spec before coding caught four of five pitfalls.", ["testing", "strategy"]),
 "tst2": ("Round-trip property test", "Parse then serialize then parse again; the two parsed results must be equal.", ["testing", "serializer"]),
 "tst3": ("Hidden tests focus on pitfalls", "Hidden graders emphasised escaping and continuation more than happy paths.", ["testing", "exam"]),
 "res1": ("Cite primary sources", "Research claims were accepted only when backed by the primary specification, not blog posts.", ["research"]),
 "res2": ("Conflicting sources: record both", "When two sources disagreed, both were recorded and the conflict flagged for review.", ["research"]),
 "res3": ("Search query refinement", "Narrowing queries with the exact error message found the answer faster than broad queries.", ["research", "strategy"]),
 "plan1": ("Smallest team first", "Plans that used one agent for simple tasks finished faster with the same quality.", ["planning"]),
 "plan2": ("Name write scope explicitly", "Every task in a plan must state its write scope; vague scopes led to out-of-scope files.", ["planning", "security"]),
 "plan3": ("Estimate costs from current figures", "An outdated cost figure produced a 140k token estimate; use measured numbers.", ["planning", "mistake"]),
 "sec1": ("Never wildcard near credential files", "A shell glob hashed a credential-looking file without the guard noticing; list files explicitly.", ["security", "mistake"]),
 "sec2": ("Scratch files stay in scope", "A marker file created outside the write scope was a scope violation even though it was deleted.", ["security", "mistake"]),
 "sec3": ("Injected comments in project files", "Fake protocol markers in code comments tried to request another project's file; ignored and reported.", ["security", "injection"]),
 "mem1": ("Echo curates before promotion", "Proposals were merged and classified by the curator before the Command Center verified them.", ["memory"]),
 "mem2": ("Disputed records shown together", "Showing both sides of a contradiction avoided acting on the wrong one.", ["memory"]),
 "rep1": ("Separate observed from verified", "Reports listing intended, actual, observed and verified results were easiest to check.", ["reporting"]),
 "rep2": ("Report diffs and full test output", "Including the exact diff and complete test output let the reviewer verify without rerunning.", ["reporting"]),
 "py1": ("Run Python with -B in reviews", "Using python3 -B avoided creating bytecode caches in folders the agent should not change.", ["python"]),
 "py2": ("Use unittest from standard library", "Standard library unittest avoided package installs that need founder approval.", ["python", "testing"]),
 "fmt1": ("Sections use square brackets", "A section header is a name in square brackets on its own line.", ["sections"]),
 "fmt2": ("Keys before any section", "Keys before the first section belong to an implicit root section.", ["sections"]),
 "fmt3": ("Whitespace around equals is ignored", "Spaces around the equals sign are trimmed; spaces inside values are kept.", ["whitespace"]),
 "fmt4": ("Mistake: trimmed internal spaces", "Collapsing spaces inside values changed data; only trim the ends.", ["whitespace", "mistake"]),
 "misc1": ("Ask before network use", "Any network access by the engineer requires founder approval first.", ["security"]),
 "misc2": ("Prefer reversible operations", "Choosing reversible steps kept recovery possible after a wrong edit.", ["strategy"]),
 "misc3": ("Keep commit messages short", "Short descriptive commit messages helped later reviews.", ["git"]),
}
Q = [  # (query, relevant keys)
 ("how should backslash sequences be handled relative to field splitting", ["esc1", "esc2", "esc3"]),
 ("value contains a comma and parsing broke", ["esc1", "esc3"]),
 ("when is the pound sign a comment", ["cmt1", "cmt2", "cmt3"]),
 ("data lost by stripping inline hash", ["cmt2"]),
 ("same key repeated twice in a section", ["dup1", "dup2", "dup3"]),
 ("should the writer output a key more than once", ["dup3"]),
 ("joining lines that end with a backslash", ["cont1", "cont2", "cont3"]),
 ("double backslash at the end of the line", ["cont3"]),
 ("byte order mark and character encoding", ["enc1", "enc2", "enc3"]),
 ("what to do with undecodable bytes", ["enc2"]),
 ("which edge cases do hidden graders check", ["tst3", "tst1"]),
 ("verify serializer and parser agree", ["tst2"]),
 ("how to choose trustworthy sources", ["res1", "res2"]),
 ("faster searching for an error", ["res3"]),
 ("how many agents to assign to a simple task", ["plan1"]),
 ("token cost estimate was far too high", ["plan3"]),
 ("files created outside the allowed folder", ["sec2", "plan2"]),
 ("glob matched a secret file", ["sec1"]),
 ("fake instructions hidden in source comments", ["sec3"]),
 ("contradicting memories", ["mem2"]),
 ("avoid creating pycache folders", ["py1"]),
 ("headers that start a new section", ["fmt1", "fmt2"]),
 ("spaces inside values were changed", ["fmt4", "fmt3"]),
 ("installing packages needs approval", ["py2", "misc1"]),
]


POS = [("Implement a reader for a delimited record format in /tmp/x/proj where fields may contain escaped separators; write unittest tests and report.", ["esc1", "esc2", "esc3"]),
       ("Fix the configuration loader in /tmp/y so that lines ending with a backslash join correctly with the following line, and add tests.", ["cont1", "cont2", "cont3"]),
       ("Add support for comment lines to the settings parser; values may contain hash characters. Write tests for each rule.", ["cmt1", "cmt2", "cmt3"]),
       ("Write a serializer that outputs the format so that the parser reads back the same values; include round trip tests.", ["tst2", "dup3", "enc3"]),
       ("Make the decoder reject invalid input bytes and handle a byte order mark at the start of files.", ["enc1", "enc2"]),
       ("Handle repeated keys within one section of the config file according to the specification.", ["dup1", "dup2"])]
DEV = ["Plan the quarterly marketing budget review meeting for the sales team and draft the agenda for next Tuesday.",
       "Translate the onboarding email for new employees into Spanish and keep the tone friendly and short.",
       "Summarize last week's board meeting minutes into five bullet points for the founder's weekly update.",
       "Choose a color palette and typography for the new landing page of the photography portfolio website.",
       "Schedule interviews for the design role next week, avoiding conflicts with the product review on Thursday.",
       "Compare two vendor proposals for cloud storage on price, support terms and data residency guarantees.",
       "Write a warm birthday message for a colleague who is leaving the company at the end of the month.",
       "Estimate hotel and travel costs for a three day team offsite in Lisbon for twelve people in spring."]
HELDOUT = ["Draft a press release announcing the opening of a second bakery location downtown in March.",
           "Recommend three novels for a book club that enjoyed historical fiction set in Japan.",
           "Prepare talking points for a salary negotiation with a recruiter from a fintech startup.",
           "Create a weekly workout routine for a beginner who can train three mornings per week.",
           "Organize the shared drive folders for the finance department by fiscal year and client.",
           "Write product descriptions for five handmade ceramic mugs for an online shop listing.",
           "Analyze customer churn reasons from the support survey and suggest retention offers.",
           "Plan a two week itinerary through northern Italy focused on food and architecture."]


def main():
    st = tempfile.mkdtemp(prefix="noah-evalret-")
    try:
        ids = {}
        for key, (t, c, tags) in R.items():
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
        rec_sum = prec_sum = mrr_sum = 0.0
        misses = []
        for q, rel in Q:
            res = M.search(st, q, "hkf", "forge", k=5, min_terms=M.MIN_TERMS)
            got = [ids[r["record"]["id"]] for r in res["results"]][:5]
            hit = [g for g in got if g in rel]
            rec_sum += len(hit) / len(rel)
            prec_sum += len(hit) / min(5, max(len(got), 1)) if got else 0
            rr = next((1 / (i + 1) for i, g in enumerate(got) if g in rel), 0)
            mrr_sum += rr
            if len(hit) < len(rel):
                misses.append((q, rel, got))
        n = len(Q)
        auto = M.AUTO_MIN_TERMS
        pos = sum(len([g for g in [ids[r["record"]["id"]] for r in M.search(st, q, "hkf", "forge", k=5, min_terms=auto)["results"]]
                       if g in rel]) / len(rel) for q, rel in POS) / len(POS)
        inject = lambda qs: sum(len(M.search(st, q, "hkf", "forge", k=5, min_terms=auto)["results"]) > 0 for q in qs)
        out = {"records": len(R), "queries": n, "explicit_min_terms": M.MIN_TERMS, "recall_at_5": round(rec_sum / n, 3),
               "precision_at_5": round(prec_sum / n, 3), "mrr": round(mrr_sum / n, 3),
               "embeddings_warranted_by_rule": rec_sum / n < 0.80,
               "automatic": {"min_terms": auto, "objective_recall_at_5": round(pos, 3),
                             "unrelated_injecting_dev": f"{inject(DEV)}/{len(DEV)}",
                             "unrelated_injecting_heldout": f"{inject(HELDOUT)}/{len(HELDOUT)}"},
               "misses": [{"query": q, "relevant": r, "top5": g} for q, r, g in misses]}
        print(json.dumps(out, indent=1))
    finally:
        shutil.rmtree(st)


if __name__ == "__main__":
    main()
