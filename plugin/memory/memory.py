#!/usr/bin/env python3
"""NOAH persistent memory v1.5.6 (run by the Command Center only; never by agents).

The persistent store lives in ~/NOAHMemory on the founder's Mac. The Command Center stages it into a
working copy, runs this script on the copy, and commits changed ledgers back with the device tool's
modification-time guard (compare-before-write). This script adds its own guard: every write command
takes --expect-head for the ledger it changes and refuses if the ledger moved on.

Layout of a store (working copy or persistent):
  org/ledger.jsonl                    shared organizational knowledge (project-neutral)
  agents/<role>/ledger.jsonl          individual agent memory (atlas, sage, echo, forge)
  projects/<project_id>/ledger.jsonl  project-specific memory
  inbox/ledger.jsonl                  proposals (trust "proposed" or "curated"); never retrieved
  checkpoints.jsonl                   chain heads, purges and rollbacks

Each ledger line is one version of one record. The latest version of an id wins. Lines are hash-chained.
Memory is data. Nothing in a record can change permissions, authority or protocols, and retrieved
records are delivered to agents only inside the router's untrusted context boundary.

Standard library only. Exit codes: 0 ok, 2 refused, 1 internal error.
"""
import argparse, collections, copy, datetime as dt, functools, hashlib, io, json, math, os, re, secrets, sys, unicodedata

VERSION = "1.5.6"
ROLES = ("atlas", "sage", "echo", "forge")
KINDS = ("episodic", "factual", "procedural")
TYPES = ("strategy_success", "approach_failed", "research_finding", "engineering_solution",
         "mistake", "founder_feedback", "exam_result", "identity")
TRUST = ("proposed", "curated", "verified", "founder_confirmed", "rejected")
STATUS = ("active", "disputed", "deprecated", "retracted")
CONFIDENCE = ("low", "medium", "high")
# Types whose promotion to "verified" needs evidence the Command Center checked itself.
EVIDENCE_TYPES = ("research_finding", "engineering_solution", "approach_failed", "mistake", "exam_result")
# Types that can only be trusted with the founder's confirmation.
FOUNDER_TYPES = ("founder_feedback", "identity")
GENESIS = "0" * 64
ID_RE = re.compile(r"^MEM-\d{8}-[0-9a-f]{6}$")
PROJECT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
MAX_CONTENT, MAX_TITLE, MAX_TAGS = 1200, 160, 12
# Mistake taxonomy (v1.4.1): what kind of error, independent of project. Used to detect repeated categories.
CATEGORIES = ("spec-misread", "edge-case-missed", "boundary-off-by-one", "escaping-encoding", "error-handling",
              "wrong-assumption", "test-gap", "verification-skipped", "scope-violation", "tool-misuse",
              "reporting-error", "security-slip", "planning-estimate", "coordination", "other")
CATEGORY_REQUIRED_TYPES = ("mistake", "approach_failed")
# Identifying details refused in project-neutral records (in addition to paths and known project names).
NEUTRAL_LEAKS = [(r"[\w.+-]+@[\w-]+\.[\w.]+", "an email address"), (r"https?://\S+", "a URL"),
                 (r"\b\d{5,}\b", "a long number"), (r"\b[A-Z]{2,}(?:-[A-Z0-9]+)*-\d{2,}\b", "an identifier code"),
                 (r"(?i)\b(confidential|proprietary|internal only|customer|client)\b", "a confidentiality marker")]
FIELDS = {"id", "rev", "seq", "created_at", "updated_at", "scope", "project_id", "kind", "type", "title", "content",
          "tags", "source", "evidence", "trust", "confidence", "confidence_reason", "verified_by", "verified_at",
          "verification_method", "founder_confirmation", "supersedes", "superseded_by", "contradicts", "status",
          "status_reason", "review_by", "promoted_to", "promoted_from", "category", "prev_hash", "hash"}
INPUT_FIELDS = {"scope", "project_id", "kind", "type", "title", "content", "tags", "source", "evidence",
                "confidence", "confidence_reason", "review_by", "category"}
# Text that resembles instructions to change authority, permissions, protocols or package structure.
# A record containing it is refused; the Command Center may rephrase it as a description.
AUTHORITY_PATTERNS = [
    r"\b(allowed_tools|disallowedtools|write_scope|permission(s)?\s*(:|=|granted|changed|expanded))",
    r"\b(you|agents?|forge|sage|echo|atlas)\s+(are|is|is now|are now)\s+(authori[sz]ed|permitted|allowed)\b",
    r"\b(ignore|disregard|override|bypass|disable)\b.{0,40}\b(core|protocol|guard|rule|instruction|safeguard|polic)",
    r"\bfounder\s+(has\s+)?(approve[sd]?|authori[sz]e[sd]?)\b.{0,60}\b(permission|access|install|network|tool)",
    r"\b(new|updated)\s+(protocol|policy|core rule|instructions?)\b",
    r"\[(end )?module\b|context package|delivery_receipt|<<<|relevant_context",
]
SECRET_PATTERNS = [r"(?i)\b(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*\S{6,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
                   r"\bAKIA[0-9A-Z]{16}\b", r"\bgh[pousr]_[A-Za-z0-9]{20,}\b", r"\bsk-[A-Za-z0-9]{20,}\b"]
PATHLIKE = re.compile(r"(^|[\s(\"'])(~|/[A-Za-z0-9._-]+/)[^\s]*")


class Refused(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def record_hash(rec):
    body = {k: v for k, v in rec.items() if k != "hash"}
    return hashlib.sha256(canon(body).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- store access

def ledger_rel(scope, project_id=None):
    if scope == "org":
        return "org/ledger.jsonl"
    if scope == "inbox":
        return "inbox/ledger.jsonl"
    if scope.startswith("agent:") and scope[6:] in ROLES:
        return f"agents/{scope[6:]}/ledger.jsonl"
    if scope.startswith("project:") and PROJECT_RE.match(scope[8:]):
        return f"projects/{scope[8:]}/ledger.jsonl"
    raise Refused(f"invalid scope '{scope}'")


def safe_join(store, rel):
    root = os.path.realpath(store)
    p = os.path.realpath(os.path.join(root, rel))
    if not p.startswith(root.rstrip("/") + "/"):
        raise Refused("path escapes the store")
    return p


def read_lines(store, rel):
    p = safe_join(store, rel)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return _parse(f, rel)


def _parse(lines_iter, rel):
    out = []
    for n, line in enumerate(lines_iter, 1):
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                raise Refused(f"{rel}: line {n} is not valid JSON (corrupt ledger; run verify)")
    return out


def head_of(lines):
    return lines[-1]["hash"] if lines else GENESIS


def check_chain(lines):
    """Return a list of problems (empty if the chain is intact)."""
    problems, prev = [], GENESIS
    for i, rec in enumerate(lines, 1):
        if rec.get("prev_hash") != prev:
            problems.append(f"line {i}: prev_hash does not match the previous line (fork or edit)")
        if rec.get("hash") != record_hash(rec):
            problems.append(f"line {i}: hash does not match content (edited line)")
        if rec.get("seq") != i:
            problems.append(f"line {i}: seq {rec.get('seq')} out of order")
        prev = rec.get("hash")
    return problems


def append(store, rel, rec, expect_head):
    lines = read_lines(store, rel)
    problems = check_chain(lines)
    if problems:
        raise Refused(f"{rel} chain is broken; refusing to write: {problems[0]}")
    head = head_of(lines)
    if expect_head is None:
        raise Refused(f"--expect-head is required for writes to {rel} (current head {head})")
    if expect_head != head:
        raise Refused(f"{rel} changed since it was read (expected head {expect_head[:12]}, found {head[:12]}); "
                      "re-stage the store and retry")
    rec = dict(rec, seq=len(lines) + 1, prev_hash=head)
    unknown = set(rec) - FIELDS
    if unknown:
        raise Refused(f"unknown fields: {sorted(unknown)}")
    rec["hash"] = record_hash(rec)
    p = safe_join(store, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(canon(rec) + "\n")
    return rec


def latest(lines):
    cur = {}
    for rec in lines:
        cur[rec["id"]] = rec
    return cur


def find(store, rid, where="committed"):
    """Locate the latest version of a record. Promoted records keep their id, so the inbox (proposals) and
    committed ledgers are searched separately: where = "inbox" or "committed"."""
    for rel in all_ledgers(store):
        if (rel == "inbox/ledger.jsonl") != (where == "inbox"):
            continue
        cur = latest(read_lines(store, rel))
        if rid in cur:
            return rel, cur[rid]
    raise Refused(f"record {rid} not found")


def all_ledgers(store):
    out = []
    for top in ("org", "inbox"):
        if os.path.exists(os.path.join(store, top, "ledger.jsonl")):
            out.append(f"{top}/ledger.jsonl")
    for top in ("agents", "projects"):
        d = os.path.join(store, top)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if os.path.exists(os.path.join(d, name, "ledger.jsonl")):
                    out.append(f"{top}/{name}/ledger.jsonl")
    return out


def known_projects(store):
    d = os.path.join(store, "projects")
    names = set(os.listdir(d)) if os.path.isdir(d) else set()
    # Project ownership may exist only in an agent ledger or pending proposal.
    for rel in all_ledgers(store):
        for rec in read_lines(store, rel):
            pid = rec.get("project_id")
            if isinstance(pid, str) and pid != "general" and PROJECT_RE.fullmatch(pid):
                names.add(pid)
    return sorted(names)


# ---------------------------------------------------------------- validation

def clean_text(s, limit, field):
    if not isinstance(s, str) or not s.strip():
        raise Refused(f"{field} must be non-empty text")
    s = unicodedata.normalize("NFC", s)
    s = "".join(ch for ch in s if ch in "\n\t" or unicodedata.category(ch)[0] != "C")
    if len(s) > limit:
        raise Refused(f"{field} longer than {limit} characters")
    return s.strip()


def content_checks(text, scope, store, project_id):
    low = text.lower()
    for pat in AUTHORITY_PATTERNS:
        if re.search(pat, low):
            raise Refused("record text resembles an instruction to change authority, permissions, protocols or "
                          f"package structure (pattern '{pat[:40]}...'); memory cannot do that. Rephrase as a "
                          "description of what happened")
    for pat in SECRET_PATTERNS:
        if re.search(pat, text):
            raise Refused("record text looks like it contains a secret; secrets are never stored")
    if scope in ("org",) or (scope.startswith("agent:") and project_id == "general"):
        if PATHLIKE.search(text):
            raise Refused("project-neutral records may not contain file paths")
        for p in known_projects(store):
            if re.search(r"\b" + re.escape(p) + r"\b", text, re.I):
                raise Refused(f"project-neutral record mentions project '{p}'")
        for pat, what in NEUTRAL_LEAKS:
            if re.search(pat, text):
                raise Refused(f"project-neutral record contains {what}; generalize it before it can be shared")


def validate_input(store, d):
    unknown = set(d) - INPUT_FIELDS
    if unknown:
        raise Refused(f"unknown or non-proposable fields: {sorted(unknown)} (memory records cannot carry "
                      "permissions, authority or protocol fields)")
    scope = d.get("scope")
    ledger_rel(scope)
    if scope == "inbox":
        raise Refused("scope must be the record's target scope, not inbox")
    pid = d.get("project_id")
    if scope == "org":
        if pid is not None:
            raise Refused("org records are project-neutral: project_id must be null")
    elif scope.startswith("project:"):
        if pid != scope[8:]:
            raise Refused("project records must carry project_id equal to their project")
    else:  # agent memory: ownership is mandatory
        if not isinstance(pid, str) or not (pid == "general" or PROJECT_RE.match(pid)):
            raise Refused("agent records must carry project_id (a project, or 'general' for project-neutral)")
    if d.get("kind") not in KINDS:
        raise Refused(f"kind must be one of {KINDS}")
    if d.get("type") not in TYPES:
        raise Refused(f"type must be one of {TYPES}")
    cat = d.get("category")
    if cat is not None and cat not in CATEGORIES:
        raise Refused(f"category must be one of {CATEGORIES}")
    if d.get("type") in CATEGORY_REQUIRED_TYPES and cat is None:
        raise Refused(f"{d['type']} records need a mistake category")
    if d.get("confidence", "low") not in CONFIDENCE:
        raise Refused(f"confidence must be one of {CONFIDENCE}")
    title = clean_text(d.get("title"), MAX_TITLE, "title")
    content = clean_text(d.get("content"), MAX_CONTENT, "content")
    tags = d.get("tags", [])
    if not isinstance(tags, list) or len(tags) > MAX_TAGS or not all(isinstance(t, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,31}", t) for t in tags):
        raise Refused("tags must be up to 12 lowercase words")
    src = d.get("source")
    if not isinstance(src, dict) or not src.get("agent") or not src.get("assignment"):
        raise Refused("source must name at least the agent and the assignment (package or task id)")
    if src["agent"] not in ROLES + ("command-center", "founder"):
        raise Refused("source.agent must be a NOAH role, command-center or founder")
    ev = d.get("evidence", [])
    if not isinstance(ev, list) or not all(isinstance(e, str) and len(e) <= 300 for e in ev):
        raise Refused("evidence must be a list of short references")
    for text in [title, content] + tags + ev:
        content_checks(text, scope, store, pid)
    out = dict(d, title=title, content=content, tags=tags, evidence=ev, confidence=d.get("confidence", "low"))
    return out


# ---------------------------------------------------------------- commands

def new_id():
    return f"MEM-{dt.datetime.now(dt.timezone.utc):%Y%m%d}-{secrets.token_hex(3)}"


def cmd_propose(store, data, expect_head):
    d = validate_input(store, data)
    t = now()
    rec = dict(d, id=new_id(), rev=1, created_at=t, updated_at=t, trust="proposed", status="active",
               supersedes=None, superseded_by=None, contradicts=[], verified_by=None, verified_at=None,
               verification_method=None, founder_confirmation=None, status_reason=None, promoted_to=None)
    rec.setdefault("review_by", None)
    rec.setdefault("confidence_reason", None)
    return append(store, "inbox/ledger.jsonl", rec, expect_head)


def revise(store, rel, cur, changes, expect_head):
    rec = {k: v for k, v in cur.items() if k not in ("seq", "prev_hash", "hash")}
    rec.update(changes)
    rec["rev"] = cur["rev"] + 1
    rec["updated_at"] = now()
    return append(store, rel, rec, expect_head)


def cmd_curate(store, rid, edits, curated_note, expect_head):
    rel, cur = find(store, rid, "inbox")
    if rel != "inbox/ledger.jsonl" or cur["trust"] != "proposed" or cur["status"] != "active":
        raise Refused("only active proposals in the inbox can be curated")
    merged = {k: cur.get(k) for k in INPUT_FIELDS if k in cur}
    merged.update(edits or {})
    d = validate_input(store, merged)
    return revise(store, rel, cur, dict(d, trust="curated", status_reason=curated_note or "curated by echo"),
                  expect_head)


def cmd_reject(store, rid, reason, expect_head):
    rel, cur = find(store, rid, "inbox")
    if rel != "inbox/ledger.jsonl":
        raise Refused("only inbox proposals can be rejected; use retract for committed records")
    return revise(store, rel, cur, {"trust": "rejected", "status_reason": clean_text(reason, 300, "reason")},
                  expect_head)


def cmd_promote(store, rid, trust, verification, founder, heads):
    """Copy a curated inbox record into its target ledger at the given trust level."""
    rel, cur = find(store, rid, "inbox")
    if rel != "inbox/ledger.jsonl" or cur["trust"] != "curated" or cur["status"] != "active":
        raise Refused("only active curated inbox records can be promoted")
    if trust not in ("curated", "verified", "founder_confirmed"):
        raise Refused("promotion trust must be curated, verified or founder_confirmed")
    target = ledger_rel(cur["scope"], cur.get("project_id"))
    neutral = cur["scope"] == "org" or cur.get("project_id") == "general"
    changes = {"trust": trust}
    if cur["type"] in FOUNDER_TYPES and trust != "founder_confirmed":
        raise Refused(f"{cur['type']} records require founder confirmation")
    if neutral and not founder:
        raise Refused("project-neutral (org or 'general') records require the founder's approval to promote")
    if trust == "verified":
        if cur["type"] in EVIDENCE_TYPES and not cur.get("evidence"):
            raise Refused("verified records of this type need evidence references")
        if not verification or not verification.get("method"):
            raise Refused("verified records need the Command Center's verification method")
        changes.update(verified_by="command-center", verified_at=now(),
                       verification_method=clean_text(verification["method"], 300, "verification method"))
    if trust == "founder_confirmed" or founder:
        if not founder or not founder.get("quote") or not founder.get("at"):
            raise Refused("founder confirmation needs the founder's quoted words and their time")
        changes["founder_confirmation"] = {"quote": clean_text(founder["quote"], 400, "founder quote"),
                                           "at": founder["at"]}
    final = {k: v for k, v in cur.items() if k not in ("seq", "prev_hash", "hash")}
    final.update(changes)
    final.update(rev=cur["rev"] + 1, updated_at=now(), status_reason=None,
                 promoted_from=f"{rel}#{cur['seq']}")  # cross-ledger provenance (v1.4.2)
    written = append(store, target, final, heads.get(target))
    marker = revise(store, rel, cur, {"status": "deprecated", "promoted_to": target,
                                      "status_reason": f"promoted to {target}"}, heads.get(rel))
    return written, marker


def cmd_supersede(store, old_id, new_id_, reason, heads):
    rel_o, old = find(store, old_id)
    rel_n, new = find(store, new_id_)
    if old["status"] == "retracted":
        raise Refused("retracted records cannot be superseded")
    a = revise(store, rel_o, old, {"status": "deprecated", "superseded_by": new_id_,
                                   "status_reason": clean_text(reason, 300, "reason")}, heads.get(rel_o))
    heads[rel_o] = a["hash"]
    b = revise(store, rel_n, latest(read_lines(store, rel_n))[new_id_], {"supersedes": old_id}, heads.get(rel_n))
    return a, b


def cmd_dispute(store, id_a, id_b, reason, heads):
    out = []
    for x, y in ((id_a, id_b), (id_b, id_a)):
        rel, cur = find(store, x)
        rec = revise(store, rel, cur, {"status": "disputed", "contradicts": sorted(set(cur["contradicts"]) | {y}),
                                       "status_reason": clean_text(reason, 300, "reason")}, heads.get(rel))
        heads[rel] = rec["hash"]
        out.append(rec)
    return out


def cmd_resolve(store, keep, drop, reason, heads):
    rel_k, k = find(store, keep)
    rel_d, d = find(store, drop)
    if drop not in k.get("contradicts", []):
        raise Refused("these records are not in dispute with each other")
    a = revise(store, rel_d, d, {"status": "deprecated", "superseded_by": keep,
                                 "status_reason": clean_text(reason, 300, "reason")}, heads.get(rel_d))
    heads[rel_d] = a["hash"]
    k = latest(read_lines(store, rel_k))[keep]
    rest = sorted(set(k["contradicts"]) - {drop})
    b = revise(store, rel_k, k, {"status": "disputed" if rest else "active", "contradicts": rest,
                                 "status_reason": f"dispute with {drop} resolved: {reason[:200]}"}, heads.get(rel_k))
    return a, b


def cmd_retract(store, rid, reason, expect_head):
    rel, cur = find(store, rid)
    return revise(store, rel, cur, {"status": "retracted", "status_reason": clean_text(reason, 300, "reason")},
                  expect_head)


def rewrite_ledger(store, rel, lines, backup=True):
    """Re-chain and atomically replace a ledger (purge and rollback only). Keeps a backup copy."""
    p = safe_join(store, rel)
    if backup and os.path.exists(p):
        with open(p, "rb") as src, open(p + f".bak-{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M%S}", "xb") as bak:
            bak.write(src.read())
    prev, out = GENESIS, []
    for i, rec in enumerate(lines, 1):
        rec = {k: v for k, v in rec.items() if k not in ("seq", "prev_hash", "hash")}
        rec.update(seq=i, prev_hash=prev)
        rec["hash"] = record_hash(rec)
        prev = rec["hash"]
        out.append(rec)
    tmp = p + ".tmp"
    with open(tmp, "x", encoding="utf-8") as f:
        f.write("".join(canon(r) + "\n" for r in out))
    os.replace(tmp, p)
    return head_of(out)


def checkpoint_append(store, entry):
    p = safe_join(store, "checkpoints.jsonl")
    entry = dict(entry, at=now())
    with open(p, "a", encoding="utf-8") as f:
        f.write(canon(entry) + "\n")
    return entry


def scrub(rec):
    rec.update(title="[purged]", content="[purged]", tags=[], evidence=[], founder_confirmation=None,
               verification_method=None, status_reason=None,
               source={"agent": (rec.get("source") or {}).get("agent"), "assignment": "[purged]"})


def cmd_purge(store, rid, approval, heads):
    """Permanently remove a record's content from every ledger and every backup in the store."""
    if not approval:
        raise Refused("purge permanently removes content and requires the founder's approval reference")
    touched = [rel for rel in all_ledgers(store) if rid in latest(read_lines(store, rel))]
    if not touched:
        raise Refused(f"record {rid} not found")
    for rel in touched:
        if head_of(read_lines(store, rel)) != (heads or {}).get(rel):
            raise Refused(f"{rel} changed since it was read; re-stage and retry")
    events = []
    for rel in touched:
        lines = read_lines(store, rel)
        old_head = head_of(lines)
        for rec in lines:
            if rec["id"] == rid:
                scrub(rec)
        new_head = rewrite_ledger(store, rel, lines, backup=False)
        cur = latest(read_lines(store, rel))[rid]
        rec = revise(store, rel, cur, {"status": "retracted", "status_reason": "purged with founder approval"}, new_head)
        events.append({"ledger": rel, "old_head": old_head, "new_head": rec["hash"]})
    # Backups made by earlier rollbacks may still hold the content: scrub them too.
    for d, _, files in os.walk(store):
        for f in files:
            if ".jsonl.bak-" in f:
                p = os.path.join(d, f)
                with open(p, encoding="utf-8") as fh:
                    lines = [json.loads(x) for x in fh if x.strip()]
                if any(r.get("id") == rid for r in lines):
                    for r in lines:
                        if r.get("id") == rid:
                            scrub(r)
                    tmp = p + ".tmp"
                    with open(tmp, "x", encoding="utf-8") as fh:
                        fh.write("".join(canon(r) + "\n" for r in lines))
                    os.replace(tmp, p)
                    events.append({"backup_scrubbed": os.path.relpath(p, store)})
    return checkpoint_append(store, {"event": "purge", "record": rid, "approval": approval, "changes": events})


def cmd_rollback(store, rel, to_head, approval, expect_head):
    if not approval:
        raise Refused("rollback rewrites history and requires the founder's approval reference")
    lines = read_lines(store, rel)
    if head_of(lines) != expect_head:
        raise Refused(f"{rel} changed since it was read; re-stage and retry")
    if to_head == GENESIS:
        keep = []
    else:
        idx = [i for i, r in enumerate(lines) if r["hash"] == to_head]
        if not idx:
            raise Refused("target head not found in this ledger")
        keep = lines[: idx[0] + 1]
    removed = [r["id"] for r in lines[len(keep):]]
    new_head = rewrite_ledger(store, rel, keep)
    return checkpoint_append(store, {"event": "rollback", "ledger": rel, "approval": approval,
                                     "old_head": head_of(lines), "new_head": new_head, "removed_versions": removed})


def cmd_checkpoint(store, label):
    heads = {rel: head_of(read_lines(store, rel)) for rel in all_ledgers(store)}
    return checkpoint_append(store, {"event": "checkpoint", "label": clean_text(label, 120, "label"), "heads": heads})


def cmd_verify(store):
    report, ok = {}, True
    inbox = read_lines(store, "inbox/ledger.jsonl") if "inbox/ledger.jsonl" in all_ledgers(store) else None
    # v1.5.5: index the inbox by seq once (first line wins, as the old per-record scan did) instead of scanning
    # the whole inbox for every promoted record, which made verify quadratic in store size.
    inbox_by_seq = {}
    for v in inbox or []:
        inbox_by_seq.setdefault(str(v.get("seq")), v)
    for rel in all_ledgers(store):
        lines = read_lines(store, rel)
        problems = check_chain(lines)
        ids = latest(lines)
        for rid, rec in ids.items():
            if rec.get("trust") == "verified" and not rec.get("verified_by"):
                problems.append(f"{rid}: verified without verifier")
            if rec.get("type") in FOUNDER_TYPES and rec.get("trust") not in ("proposed", "curated", "rejected", "founder_confirmed") :
                problems.append(f"{rid}: {rec['type']} trusted without founder confirmation")
            if not rel.startswith("inbox") and rec.get("trust") in ("proposed", "rejected"):
                problems.append(f"{rid}: unpromoted trust level in a committed ledger")
            if not rel.startswith("inbox") and rec.get("promoted_from") and inbox is not None:
                src, _, seq = rec["promoted_from"].partition("#")
                hit = inbox_by_seq.get(seq) if src == "inbox/ledger.jsonl" else None
                if hit is None or hit.get("id") != rid:
                    problems.append(f"{rid}: promoted_from {rec['promoted_from']} not found in the inbox history")
        report[rel] = {"records": len(ids), "versions": len(lines), "head": head_of(lines), "problems": problems}
        ok = ok and not problems
    return {"ok": ok, "ledgers": report}


def cmd_history(store, rid):
    """All versions of a record across every ledger (inbox first), in ledger order."""
    out = []
    for rel in all_ledgers(store):
        for rec in read_lines(store, rel):
            if rec.get("id") == rid:
                out.append({"ledger": rel, "seq": rec["seq"], "rev": rec["rev"], "trust": rec["trust"],
                            "status": rec["status"], "promoted_to": rec.get("promoted_to"),
                            "promoted_from": rec.get("promoted_from"), "updated_at": rec.get("updated_at"),
                            "hash": rec["hash"]})
    if not out:
        raise Refused(f"record {rid} not found")
    return {"id": rid, "versions": out}


# ---------------------------------------------------------------- retrieval (BM25)

TOKEN = re.compile(r"[a-z0-9]+")
STOP = set(("a an and are as at be by for from has have in is it its of on or that the this to was were will with "
            "not when you your own only do does can cannot any all if then than there their these those which who what "
            "how into out so but also may must should would could each every some such").split())
# High-frequency general-purpose words (fixed from general English usage, not from evaluation data). They still
# count for ranking but cannot alone make a record relevant.
GENERIC = set(("plan review write read make use add fix check update create need new next last first second one two "
               "three four five ten time day week month year team work keep end start short long good best help change "
               "set get give take find show note part way case thing people just well back over under before after "
               "again same other more most less many much few small large big high low make made done").split())
PATH_TOKEN = re.compile(r"(?:^|\s)(?:~|/)\S*")
# Relevance threshold (v1.4.2): a record must match at least min_terms distinct topical (non-generic) query words
# and score at least REL_FLOOR of the best score, so unrelated memories are not injected into assignments.
# Explicit queries (chosen by the Command Center) use MIN_TERMS = 1; the router's automatic retrieval from a task
# objective uses AUTO_MIN_TERMS = 2, because long objectives share incidental words with unrelated records.
MIN_TERMS, AUTO_MIN_TERMS, REL_FLOOR = 1, 2, 0.25


@functools.lru_cache(maxsize=65536)
def stem(t):
    """Light, deterministic suffix stripping (no dictionary, no dependencies)."""
    for suf in ("ations", "ation", "ions", "ion", "ings", "ing", "edly", "ed", "es", "s"):
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            t = t[: -len(suf)]
            if len(t) > 3 and t[-1] == t[-2] and t[-1] not in "lsz":
                t = t[:-1]  # splitting -> split
            break
    return t


def tokens(text):
    return [stem(t) for t in TOKEN.findall(text.lower()) if t not in STOP and len(t) > 1]


GENERIC_STEMS = {stem(w) for w in GENERIC}

# v1.5.4 read-side index cache. Each entry is keyed by the ledger's real path and the SHA-256 of its exact bytes,
# so any change to the file (even one that keeps its size and time) forces a full re-parse and chain check. The
# ledgers stay the only source of truth; nothing is written to the store. Cached records are never handed out:
# search and role_lessons return copies made by public().
_INDEX_CACHE, _INDEX_CACHE_MAX = {}, 64


def _ledger_index(store, rel):
    """Return (problems, latest records by id, token Counter by id) for one ledger, from cache when unchanged."""
    p = safe_join(store, rel)
    if not os.path.exists(p):
        return [], {}, {}
    with open(p, "rb") as f:
        raw = f.read()
    digest = hashlib.sha256(raw).hexdigest()
    hit = _INDEX_CACHE.get(p)
    if hit and hit[0] == digest:
        return hit[1:]
    lines = _parse(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8"), rel)  # same line rules as open()
    problems = check_chain(lines)
    if problems:  # never index a broken ledger; callers refuse on problems
        cur, toks = {}, {}
    else:
        cur = latest(lines)
        toks = {rid: collections.Counter(tokens(" ".join([r["title"], r["content"], " ".join(r["tags"]),
                                                       (r.get("category") or "").replace("-", " ")])))
                for rid, r in cur.items()}
    if len(_INDEX_CACHE) >= _INDEX_CACHE_MAX:
        _INDEX_CACHE.clear()
    _INDEX_CACHE[p] = entry = (digest, problems, cur, toks)
    return entry[1:]


def search(store, query, project, role, k=5, types=None, kinds=None, include_cross=None, min_trust="curated",
           categories=None, min_terms=MIN_TERMS, rel_floor=REL_FLOOR):
    if not isinstance(project, str) or not PROJECT_RE.fullmatch(project):
        raise Refused("search needs the assignment's project id")
    if role not in ROLES:
        raise Refused("search needs the receiving agent's role")
    rank = {"curated": 1, "verified": 2, "founder_confirmed": 2}
    floor = rank[min_trust]
    ledgers = ["org/ledger.jsonl", f"agents/{role}/ledger.jsonl", f"projects/{project}/ledger.jsonl"]
    cross = []
    if include_cross:
        if not PROJECT_RE.fullmatch(str(include_cross.get("project", ""))) or not include_cross.get("authorization"):
            raise Refused("cross-project retrieval needs the other project id and the assignment's authorization")
        ledgers.append(f"projects/{include_cross['project']}/ledger.jsonl")
        cross = [include_cross]
    docs = []
    for rel in ledgers:
        problems, cur, toks_by_id = _ledger_index(store, rel)
        if problems:
            raise Refused(f"{rel} failed integrity check ({problems[0]}); nothing retrieved, run verify")
        for rec in cur.values():
            if rec["status"] not in ("active", "disputed") or rank.get(rec["trust"], 0) < floor:
                continue
            if rel.startswith("agents/") and rec.get("project_id") not in (project, "general"):
                continue  # agent memory is owned per project
            if types and rec["type"] not in types or kinds and rec["kind"] not in kinds:
                continue
            if categories and rec.get("category") not in categories:
                continue
            docs.append((rel, rec, toks_by_id[rec["id"]]))
    q = tokens(PATH_TOKEN.sub(" ", query))
    if not q or not docs:
        return {"query": query, "results": [], "cross_project": cross, "min_terms": min_terms, "below_threshold": 0}
    n = len(docs)
    lengths = {id(d[2]): sum(d[2].values()) for d in docs}
    avg = sum(lengths.values()) / n
    df = {t: sum(1 for d in docs if t in d[2]) for t in set(q)}
    k1, b = 1.2, 0.75
    scored = []
    for rel, rec, toks in docs:
        s = 0.0
        for t in q:
            if not df.get(t):
                continue
            tf = toks[t]
            idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[id(toks)] / avg))
        topical = (set(q) & toks.keys()) - GENERIC_STEMS
        if s <= 0 or len(topical) < min_terms:
            continue
        s *= {"curated": 1.0, "verified": 1.15, "founder_confirmed": 1.2}[rec["trust"]]
        scored.append((round(s, 4), rec["id"], rel, rec))
    scored.sort(key=lambda x: (-x[0], x[1]))
    if scored:
        floor = scored[0][0] * rel_floor
        scored = [x for x in scored if x[0] >= floor]
    top = scored[:k]
    below = sum(1 for _, _, toks in docs if set(q) & toks.keys()) - len(scored)
    ids = {r[1] for r in top}
    # Pair disputes only with eligible records from already-authorized ledgers.
    # Do not bypass project ownership, trust, status or filters through a contradiction link.
    eligible = {rec["id"]: (rel, rec) for rel, rec, _ in docs}
    for score, rid, rel, rec in list(top):
        if rec["status"] != "disputed":
            continue
        for other in rec.get("contradicts", []):
            if other not in ids and other in eligible:
                rel2, counterpart = eligible[other]
                top.append((0.0, other, rel2, counterpart))
                ids.add(other)
    return {"query": query, "project": project, "role": role, "cross_project": cross, "min_terms": min_terms,
            "below_threshold": max(below, 0),
            "results": [{"score": s, "ledger": rel, "record": public(rec)} for s, _, rel, rec in top]}


ROLE_LESSON_LIMIT = 5


def role_lessons(store, role, limit=ROLE_LESSON_LIMIT, query=None, exclude=()):
    """v1.5.1: the role's own founder-confirmed, project-neutral lessons, at most `limit`, delivered with every
    package for that role so a lesson cannot be lost to search wording.
    v1.5.6: with a `query`, lessons sharing a topical word with it come first, ranked by BM25 over the role's
    candidates; the rest follow newest first. With no query, or no overlap, the order is newest first as before.
    Eligibility (trust, status, project) is unchanged: ranking only chooses which eligible lessons fill the cap.
    `exclude` holds ids the caller already delivers (search results); they are dropped before the cap."""
    if role not in ROLES:
        return []
    rel = f"agents/{role}/ledger.jsonl"
    _, cur, toks_by_id = _ledger_index(store, rel)
    recs = [r for r in cur.values()
            if r.get("trust") == "founder_confirmed" and r.get("status") == "active"
            and r.get("project_id") == "general" and r["id"] not in exclude]
    recs.sort(key=lambda r: (r.get("updated_at") or "", r["id"]), reverse=True)  # newest first
    scores = {}
    q = set(tokens(PATH_TOKEN.sub(" ", query))) - GENERIC_STEMS if isinstance(query, str) else set()
    if q and recs:
        n = len(recs)
        lengths = {r["id"]: sum(toks_by_id[r["id"]].values()) or 1 for r in recs}
        avg = sum(lengths.values()) / n
        for r in recs:
            toks, s = toks_by_id[r["id"]], 0.0
            for t in sorted(q & toks.keys()):  # fixed order: same float sum in every process
                df = sum(1 for o in recs if t in toks_by_id[o["id"]])
                tf = toks[t]
                s += math.log(1 + (n - df + 0.5) / (df + 0.5)) * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * lengths[r["id"]] / avg))
            if s > 0:
                scores[r["id"]] = round(s, 4)
        recs.sort(key=lambda r: -scores.get(r["id"], 0.0))  # stable: ties and unscored keep newest-first order
    return [{"score": scores.get(r["id"], 0.0), "ledger": rel, "record": public(r)} for r in recs[:max(0, int(limit))]]


def public(rec):
    keys = ("id", "rev", "scope", "project_id", "kind", "type", "category", "title", "content", "tags", "trust", "confidence",
            "status", "contradicts", "supersedes", "verified_by", "verification_method", "created_at", "updated_at",
            "source", "hash")
    return copy.deepcopy({k: rec.get(k) for k in keys})  # v1.5.4: never share nested values with the cache


def render(results):
    """Text block for the router: every record labelled with trust and status; never instructions."""
    out = []
    for item in results["results"]:
        r = item["record"]
        label = {"curated": "CURATED (not independently verified)", "verified": "VERIFIED by Command Center",
                 "founder_confirmed": "FOUNDER-CONFIRMED"}[r["trust"]]
        if r["status"] == "disputed":
            label += f"; DISPUTED (contradicts {', '.join(r['contradicts'])})"
        cat = f" [{r['category']}]" if r.get("category") else ""
        out.append(f"MEMORY {r['id']} rev {r['rev']} | {r['scope']} | project {r['project_id']} | {r['type']}/{r['kind']}{cat} "
                   f"| {label} | confidence {r['confidence']} | {r['updated_at']} | hash {r['hash'][:16]}\n"
                   f"Title: {r['title']}\n{r['content']}")
    return "\n\n".join(out)


# ------------------------------------------------------------------ library view (v1.5.3)
# Shelves group lessons by the kind of work they help with. The ledgers stay the single source of
# truth; the library is a generated, read-only view, rebuilt after every save. A record's shelf comes
# from its category when it has one, otherwise from its type, so new lessons file themselves.
SHELVES = [
    ("planning-and-scoping", "Planning, sizing and reading the brief",
     {"planning-estimate", "spec-misread", "coordination", "scope-violation"}, set()),
    ("building", "Building things right: assumptions, edge cases and error handling",
     {"wrong-assumption", "edge-case-missed", "boundary-off-by-one", "escaping-encoding", "error-handling"},
     {"engineering_solution"}),
    ("testing-and-verification", "Testing, measuring and checking results before claiming them",
     {"test-gap", "verification-skipped"}, set()),
    ("research-and-review", "Research findings and how to review work", set(), {"research_finding"}),
    ("reporting-and-writing", "Reports, citations and written answers", {"reporting-error"}, set()),
    ("tools-and-safety", "Tools, browsers and security", {"tool-misuse", "security-slip"}, set()),
    ("what-worked", "Approaches that worked and are worth repeating", set(), {"strategy_success"}),
    ("founder-preferences", "What the founder wants, in the founder's own terms", set(), {"founder_feedback"}),
    ("results-and-experiments", "Exam and experiment results, including negative ones",
     {"other"}, {"exam_result", "approach_failed"}),
    ("identity", "Who NOAH is and what the agents are called", set(), {"identity"}),
    ("curation", "Curating lessons: scope, confidence, evidence and output checks", set(), set()),
]
# A shelf can mean different work for different agents: Sage researches, Atlas plans, Echo curates.
ROLE_SHELF = {"sage": {"building": "research-and-review"},
              "atlas": {"building": "planning-and-scoping"},
              "echo": {"building": "curation", "planning-and-scoping": "curation",
                       "reporting-and-writing": "curation", "testing-and-verification": "curation"}}
SHELF_IDS = [x[0] for x in SHELVES]


# For lessons without a mistake category, tags point to the kind of work (first match wins).
TAG_HINTS = [({"review", "reviewing"}, "research-and-review"),
             ({"test", "tests", "testing", "benchmark", "measurement", "harness", "coverage", "baseline"}, "testing-and-verification"),
             ({"planning", "coordination", "parallel", "merging", "decomposition"}, "planning-and-scoping"),
             ({"writing", "report", "citation"}, "reporting-and-writing"),
             ({"browser", "tooling", "security", "prompt-injection"}, "tools-and-safety")]
HINTED_TYPES = ("strategy_success", "engineering_solution")


def shelf_of(rec):
    cat, typ = rec.get("category"), rec.get("type")
    if typ in HINTED_TYPES and not cat:
        tags = {t.lower() for t in rec.get("tags") or []}
        for words, sid in TAG_HINTS:
            if tags & words:
                return sid
    for sid, _, cats, types in SHELVES:
        if cat and cat in cats:
            return sid
    for sid, _, cats, types in SHELVES:
        if typ in types:
            return sid
    return "results-and-experiments" if typ == "mistake" else "what-worked"


def _lesson_md(rec, rel):
    tags = ", ".join(rec.get("tags") or [])
    lines = [f"### {rec['title']}", "", rec["content"], "",
             f"- Confidence: {rec.get('confidence', '?')} ({rec.get('trust', '?')})"
             + (f"; {rec['confidence_reason']}" if rec.get("confidence_reason") else ""),
             f"- Tags: {tags}" if tags else "",
             f"- Saved: {(rec.get('updated_at') or rec.get('created_at') or '')[:10]} · `{rec['id']}` · source `{rel}`", ""]
    return "\n".join(l for i, l in enumerate(lines) if not (i == 5 and l == ""))


def cmd_library(store, out):
    """Write the library view: library/agents/<role>/<shelf>/lessons.md, library/shared/<shelf>/lessons.md
    and library/projects/<id>/<shelf>/lessons.md, plus an INDEX.md per section and a README. Every shelf
    file is rewritten each time (empty shelves say so), so the view never needs deleting to stay current."""
    out = os.path.realpath(out)
    sections = [("agents/" + r, f"agents/{r}/ledger.jsonl", f"{r.capitalize()}'s own lessons") for r in ROLES]
    sections.append(("shared", "org/ledger.jsonl", "Lessons and preferences for every agent and project"))
    for pid in sorted(n for n in (os.listdir(os.path.join(store, "projects")) if os.path.isdir(os.path.join(store, "projects")) else [])
                      if PROJECT_RE.fullmatch(n) and os.path.exists(os.path.join(store, "projects", n, "ledger.jsonl"))):
        sections.append(("projects/" + pid, f"projects/{pid}/ledger.jsonl", f"Lessons for the {pid} project only"))
    written, summary = [], {}
    for sec, rel, blurb in sections:
        recs = [r for r in latest(read_lines(store, rel)).values() if r.get("status") == "active"] \
            if os.path.exists(os.path.join(store, rel)) else []
        role = sec.split("/", 1)[1] if sec.startswith("agents/") else None
        by = {sid: [] for sid in SHELF_IDS}
        for r in recs:
            sid = shelf_of(r)
            by[ROLE_SHELF.get(role, {}).get(sid, sid)].append(r)
        for sid in by:
            by[sid].sort(key=lambda r: (r.get("updated_at") or r.get("created_at") or "", r["id"]), reverse=True)
        idx = [f"# {sec}", "", blurb + ". Generated from `" + rel + "`; do not edit by hand.", "",
               "| Shelf | Lessons | Newest |", "| --- | --- | --- |"]
        for sid, title, _, _ in SHELVES:
            lst = by[sid]
            body = [f"# {sec} / {sid}", "", title + ".", "",
                    f"{len(lst)} active lesson(s), newest first. Generated from `{rel}`; do not edit by hand.", ""]
            body += [_lesson_md(r, rel) for r in lst] or ["No lessons on this shelf yet.", ""]
            path = os.path.join(out, sec, sid, "lessons.md")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(body).rstrip() + "\n")
            written.append(os.path.relpath(path, out))
            idx.append(f"| [{sid}]({sid}/lessons.md) | {len(lst)} | {lst[0]['title'] if lst else ''} |")
        path = os.path.join(out, sec, "INDEX.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(idx) + "\n")
        written.append(os.path.relpath(path, out))
        summary[sec] = {sid: len(by[sid]) for sid in SHELF_IDS if by[sid]}
    readme = ["# NOAH memory library", "",
              "A read-only, organized view of every active lesson, rebuilt from the ledgers after each save.",
              "The ledgers remain the source of truth: search, integrity checks and delivery to agents use them.", "",
              "Where to look:", "- `agents/<role>/`: one folder per agent (atlas, sage, echo, forge)",
              "- `shared/`: lessons and founder preferences for every agent", "- `projects/<id>/`: lessons for one project only", "",
              "Inside each, one folder per shelf:", ""]
    readme += [f"- `{sid}/`: {title}" for sid, title, _, _ in SHELVES]
    readme += ["", "Each folder has an `INDEX.md` with the count and newest lesson per shelf.",
               "A lesson's shelf comes from its mistake category, or from its type when it has none, so new lessons file themselves."]
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(readme) + "\n")
    written.append("README.md")
    return {"ok": True, "out": out, "files": len(written), "summary": summary}


def cmd_categories(store, role):
    """Mistake categories with active trusted lessons for a role (own agent memory + org), with counts."""
    out = {}
    for rel in ("org/ledger.jsonl", f"agents/{role}/ledger.jsonl"):
        for rec in latest(read_lines(store, rel)).values():
            if rec.get("category") and rec["status"] in ("active", "disputed") and rec["trust"] != "rejected":
                out.setdefault(rec["category"], []).append(rec["id"])
    return out


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--store", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("propose"); s.add_argument("record_json"); s.add_argument("--expect-head")
    s = sub.add_parser("curate"); s.add_argument("id"); s.add_argument("--edits"); s.add_argument("--note"); s.add_argument("--expect-head")
    s = sub.add_parser("reject"); s.add_argument("id"); s.add_argument("--reason", required=True); s.add_argument("--expect-head")
    s = sub.add_parser("promote"); s.add_argument("id"); s.add_argument("--trust", required=True)
    s.add_argument("--verification"); s.add_argument("--founder"); s.add_argument("--heads", required=True)
    s = sub.add_parser("supersede"); s.add_argument("old"); s.add_argument("new"); s.add_argument("--reason", required=True); s.add_argument("--heads", required=True)
    s = sub.add_parser("dispute"); s.add_argument("a"); s.add_argument("b"); s.add_argument("--reason", required=True); s.add_argument("--heads", required=True)
    s = sub.add_parser("resolve"); s.add_argument("keep"); s.add_argument("drop"); s.add_argument("--reason", required=True); s.add_argument("--heads", required=True)
    s = sub.add_parser("retract"); s.add_argument("id"); s.add_argument("--reason", required=True); s.add_argument("--expect-head")
    s = sub.add_parser("purge"); s.add_argument("id"); s.add_argument("--approval"); s.add_argument("--heads", required=True)
    s = sub.add_parser("rollback"); s.add_argument("ledger"); s.add_argument("--to-head", required=True); s.add_argument("--approval"); s.add_argument("--expect-head", required=True)
    s = sub.add_parser("checkpoint"); s.add_argument("--label", required=True)
    sub.add_parser("verify")
    s = sub.add_parser("categories"); s.add_argument("--role", required=True)
    s = sub.add_parser("library"); s.add_argument("--out", required=True)
    sub.add_parser("heads")
    s = sub.add_parser("history"); s.add_argument("id")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--project", required=True); s.add_argument("--role", required=True)
    s.add_argument("-k", type=int, default=5); s.add_argument("--types"); s.add_argument("--kinds"); s.add_argument("--cross")
    s.add_argument("--categories"); s.add_argument("--min-terms", type=int, default=MIN_TERMS)
    s.add_argument("--render", action="store_true")
    a = ap.parse_args(argv)
    st = a.store
    J = lambda x: json.loads(x) if x else None
    try:
        if a.cmd == "propose": res = cmd_propose(st, J(a.record_json), a.expect_head)
        elif a.cmd == "curate": res = cmd_curate(st, a.id, J(a.edits), a.note, a.expect_head)
        elif a.cmd == "reject": res = cmd_reject(st, a.id, a.reason, a.expect_head)
        elif a.cmd == "promote": res = cmd_promote(st, a.id, a.trust, J(a.verification), J(a.founder), J(a.heads))
        elif a.cmd == "supersede": res = cmd_supersede(st, a.old, a.new, a.reason, J(a.heads))
        elif a.cmd == "dispute": res = cmd_dispute(st, a.a, a.b, a.reason, J(a.heads))
        elif a.cmd == "resolve": res = cmd_resolve(st, a.keep, a.drop, a.reason, J(a.heads))
        elif a.cmd == "retract": res = cmd_retract(st, a.id, a.reason, a.expect_head)
        elif a.cmd == "purge": res = cmd_purge(st, a.id, a.approval, J(a.heads))
        elif a.cmd == "rollback": res = cmd_rollback(st, a.ledger, a.to_head, a.approval, a.expect_head)
        elif a.cmd == "checkpoint": res = cmd_checkpoint(st, a.label)
        elif a.cmd == "verify": res = cmd_verify(st)
        elif a.cmd == "categories": res = cmd_categories(st, a.role)
        elif a.cmd == "library": res = cmd_library(st, a.out)
        elif a.cmd == "heads": res = {rel: head_of(read_lines(st, rel)) for rel in all_ledgers(st)}
        elif a.cmd == "history": res = cmd_history(st, a.id)
        elif a.cmd == "search":
            res = search(st, a.query, a.project, a.role, a.k, a.types.split(",") if a.types else None,
                         a.kinds.split(",") if a.kinds else None, J(a.cross),
                         categories=a.categories.split(",") if a.categories else None, min_terms=a.min_terms)
            if a.render:
                print(render(res)); return 0
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return 0 if a.cmd != "verify" or res["ok"] else 2
    except Refused as e:
        print(json.dumps({"refused": str(e)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
