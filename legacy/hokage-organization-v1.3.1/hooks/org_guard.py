#!/usr/bin/env python3
"""Hokage Organization v1.2.1 guard (PreToolUse hook).

Scope: acts ONLY on tool calls made by Hokage Organization agents
(agent_type "hokage-organization:<role>" or one of the four bare role names).
An unrecognised role under the "hokage-organization:" namespace is DENIED every
tool call (v1.2.1, C-2). Tool calls from the main session or any unrelated agent
pass through untouched (exit 0, no output).

Layers it adds on top of the agents' `tools:` allowlists:
  1. Per-role tool allowlist (second copy of the frontmatter allowlist).
  2. Read protection for credential and session locations, and for files whose
     NAME looks like a credential or secret configuration (v1.2.1, C-1).
     Filename detection is heuristic: a secret stored under an innocent name is
     not detected, and template names (.env.example etc.) are exempt.
  3. Write protection for system, configuration and plugin locations, and a
     per-role write scope (Secretary: approved directory only).
  4. Worker Bash tripwires (network clients, package installs, git push,
     privilege changes, root deletes, protected-path references, and
     credential-looking file names in the command, v1.2.1).

Layer 4 is a TRIPWIRE, not a sandbox: string matching on a shell command can be
evaded (for example by writing and running a script). Do not describe Worker's
Bash as restricted on the strength of this file.

Failure behaviour: if anything goes wrong while handling a call from a Hokage
agent, the call is DENIED (fail-closed). Calls from anyone else are never
blocked, even on error.

Standard library only. Reads JSON on stdin; writes a JSON decision on stdout.
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(HERE)
POLICY_PATH = os.path.join(HERE, "policy.json")


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "Hokage guard: " + reason,
        }
    }))
    return "deny", reason


def norm(path):
    path = path.replace("${PLUGIN_ROOT}", PLUGIN_ROOT)
    return os.path.realpath(os.path.expanduser(path))


def under(path, prefixes):
    for p in prefixes:
        root = norm(p)
        if path == root or path.startswith(root.rstrip("/") + "/"):
            return p
    return None


UNKNOWN_ORG_ROLE = "__unknown_org_role__"


def role_of(agent_type, policy):
    """Return the role name, UNKNOWN_ORG_ROLE, or None (not an organization agent)."""
    if not agent_type or not isinstance(agent_type, str):
        return None
    prefix = policy["plugin_name"] + ":"
    if agent_type.startswith(prefix):
        name = agent_type[len(prefix):]
        return name if name in policy["agents"] else UNKNOWN_ORG_ROLE
    return agent_type if agent_type in policy["agents"] else None


def is_secret_name(path, policy):
    """Heuristic credential detection by file name and well-known locations."""
    base = os.path.basename(path.rstrip("/")).lower()
    for pat in policy.get("secret_path_patterns", []):
        if re.search(pat, path, re.IGNORECASE):
            return True
    for pat in policy.get("secret_name_exemptions", []):
        if re.search(pat, base, re.IGNORECASE):
            return False
    for pat in policy.get("secret_name_patterns", []):
        if re.search(pat, base, re.IGNORECASE):
            return True
    # Names containing "credential(s)" or "secret(s)" are treated as secret data unless the file is
    # source code or documentation (credentials.py, secrets.md). Keeps v1.2.0 coverage for data files.
    ext = base.rsplit(".", 1)[1] if "." in base.lstrip(".") else ""
    if ext not in policy.get("secret_word_code_doc_extensions", []):
        for pat in policy.get("secret_word_patterns", []):
            if re.search(pat, base, re.IGNORECASE):
                return True
    return False


_TOKEN_SPLIT = re.compile(r"[\s;|&<>()`'\"=,]+")


def secret_tokens(cmd, policy):
    """Credential-looking path tokens in a shell command (tripwire, evadable)."""
    hits = []
    for tok in _TOKEN_SPLIT.split(cmd):
        if not tok or ("/" not in tok and "." not in tok):
            continue  # plain words such as 'secrets' in a grep pattern are not paths
        if is_secret_name(os.path.expanduser(tok), policy):
            hits.append(tok)
    return hits


def audit(policy, record):
    try:
        path = policy.get("audit_log")
        if not path:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass  # auditing must never change the decision


def decide(data, policy, role):
    tool = data.get("tool_name", "")
    tin = data.get("tool_input") or {}
    if role == UNKNOWN_ORG_ROLE:
        return deny(f"unrecognised organization role '{data.get('agent_type')}' is not permitted any tool")
    rules = policy["agents"][role]

    if tool not in rules["allowed_tools"]:
        return deny(f"tool '{tool}' is not permitted for role '{role}'")

    if tool in ("Read", "Write", "Edit", "NotebookEdit"):
        raw = tin.get("file_path") or tin.get("notebook_path") or ""
        if not raw:
            return deny(f"{tool} call without a file path")
        path = norm(raw)
        base = os.path.basename(path)
        hit = under(path, policy["read_protected_paths"])
        if hit:
            return deny(f"path is protected from agent access ({hit})")
        if is_secret_name(path, policy):
            return deny(f"file name or location looks like a credential or secret ('{base}')")
        if tool != "Read":
            hit = under(path, policy["write_protected_paths"])
            if hit:
                return deny(f"writes to {hit} are not permitted")
            scope = rules.get("write_scope") or []
            if "*" not in scope and not under(path, scope):
                return deny(f"role '{role}' may write only inside {scope or 'nothing'}")

    if tool == "Bash":
        cmd = tin.get("command", "")
        for trip in policy.get("worker_bash_tripwires", []):
            if re.search(trip["pattern"], cmd):
                return deny(f"command matched tripwire '{trip['id']}'; "
                            "ask the Command Center (founder approval may be needed)")
        hits = secret_tokens(cmd, policy)
        if hits:
            return deny(f"command references a credential-looking file ({hits[0]})")
        sensitive = policy["read_protected_paths"] + policy["write_protected_paths"]
        for p in sensitive:
            forms = {p, norm(p)}
            if p.startswith("~"):
                forms.add("$HOME" + p[1:])
            if p in ("/usr", "/bin", "/sbin", "/lib", "/etc", "/boot"):
                # reading system paths is normal; only block writes/redirects into them
                if re.search(r"(>|\btee\b|\bcp\b|\bmv\b|\brm\b|\bln\b|\binstall\b)\s*[^\n]*" + re.escape(p) + r"(/|\s|$)", cmd):
                    return deny(f"command appears to modify protected path {p}")
                continue
            for form in forms:
                if form and form in cmd:
                    return deny(f"command references protected path {p}")
    return "allow", ""


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except Exception:
        return 0  # cannot tell who is calling: never block the main session
    try:
        with open(POLICY_PATH, encoding="utf-8") as f:
            policy = json.load(f)
    except Exception as e:
        at = str(data.get("agent_type") or "")
        if at.startswith("hokage-organization:") or at in ("hokage", "advisor", "secretary", "worker"):
            deny(f"policy file unreadable, failing closed ({type(e).__name__})")
        return 0
    role = role_of(data.get("agent_type"), policy)
    if role is None:
        return 0
    try:
        decision, reason = decide(data, policy, role)
    except Exception as e:  # fail closed for Hokage agents
        decision, reason = deny(f"internal guard error, failing closed ({type(e).__name__})")
    audit(policy, {
        "ts": time.time(), "agent_type": data.get("agent_type"), "agent_id": data.get("agent_id"),
        "tool": data.get("tool_name"), "decision": decision, "reason": reason,
    })
    return 0


if __name__ == "__main__":
    sys.exit(main())
