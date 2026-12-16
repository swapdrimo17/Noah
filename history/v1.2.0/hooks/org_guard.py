#!/usr/bin/env python3
"""Hokage Organization v1.2 guard (PreToolUse hook).

Scope: acts ONLY on tool calls made by the four Hokage Organization agents
(agent_type "hokage-organization:<role>" or the bare role name). Tool calls from
the main session or any other agent pass through untouched (exit 0, no output).

Layers it adds on top of the agents' `tools:` allowlists:
  1. Per-role tool allowlist (second copy of the frontmatter allowlist).
  2. Read protection for credential and session locations.
  3. Write protection for system, configuration and plugin locations, and a
     per-role write scope (Secretary: approved directory only).
  4. Worker Bash tripwires (network clients, package installs, git push,
     privilege changes, root deletes, protected-path references).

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


def role_of(agent_type, policy):
    if not agent_type:
        return None
    prefix = policy["plugin_name"] + ":"
    name = agent_type[len(prefix):] if agent_type.startswith(prefix) else agent_type
    return name if name in policy["agents"] else None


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
        for pat in policy["secret_name_patterns"]:
            if re.search(pat, path, re.IGNORECASE):
                return deny(f"file name looks like a credential or secret ('{base}')")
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
