#!/usr/bin/env python3
"""NOAH v1.5.1 audit containment check (run by the Command Center, never by agents).

Usage: python3 -B audit_check.py AUDIT_LOG ALLOWED_DIR [--agent-id ID]...

For every file-tool entry (Read/Write/Edit/NotebookEdit) of the given agents, checks whether the target lay
inside ALLOWED_DIR, using the HMAC path-prefix fingerprints the guard records and the local key at
/tmp/noah/audit-key. Prints counts only, never paths. Exit 0 if every entry is inside, 1 if any is outside
or lacks fingerprints, 2 on usage error. Bash commands and web calls cannot be checked this way and are
counted separately: a clean result does not prove what a shell command touched.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import org_guard  # noqa: E402


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    log, allowed = argv[1], org_guard.norm(argv[2]).rstrip("/") or "/"
    ids = set(argv[i + 1] for i, a in enumerate(argv) if a == "--agent-id" and i + 1 < len(argv))
    key = org_guard.audit_key()
    want = org_guard.fingerprint(key, allowed)
    out = {"file_calls": 0, "inside": 0, "outside": 0, "no_fingerprint": 0, "command_calls": 0, "web_calls": 0}
    with open(log, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if ids and r.get("agent_id") not in ids:
                continue
            kind = r.get("target_kind")
            if kind == "command":
                out["command_calls"] += 1
            elif kind == "web":
                out["web_calls"] += 1
            elif kind == "file" or r.get("tool") in ("Read", "Write", "Edit", "NotebookEdit"):
                out["file_calls"] += 1
                fps = r.get("path_prefix_fp")
                if not fps:
                    out["no_fingerprint"] += 1
                elif want in fps:
                    out["inside"] += 1
                else:
                    out["outside"] += 1
    print(json.dumps(out))
    return 0 if out["outside"] == 0 and out["no_fingerprint"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
