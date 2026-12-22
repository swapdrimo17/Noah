#!/usr/bin/env python3
"""Release-time tool: build router/registry.json from the canonical protocol files.

Run only when preparing a release (founder-approved). The registry pins, for every protocol module
(a `## N.` section, or the whole core file), its source file, heading, protocol version, size and SHA-256.
At dispatch time the router re-extracts each module from the canonical file and refuses to package it
unless its hash matches the registry. No protocol text is copied into the registry.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOLS = {  # id prefix -> file
    "COMM": "protocols/communication.md",
    "MEM": "protocols/memory.md",
    "EVAL": "protocols/evaluation.md",
    "SEC": "protocols/security.md",
}
CORE_FILE = "protocols/core.md"
HEADING = re.compile(r"^## (\d+)\. (.+)$", re.M)
VERSION = re.compile(r"\bv(\d+(?:\.\d+)*)\b")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sections(text):
    """Yield (number, title, section_text) for each '## N. Title' section."""
    marks = list(HEADING.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        yield int(m.group(1)), m.group(2).strip(), text[m.start():end].rstrip() + "\n"


def protocol_version(text):
    """Version from the first '#' title line that carries one (protocol titles span 1-2 lines)."""
    for line in text.splitlines()[:5]:
        if line.startswith("# "):
            m = VERSION.search(line)
            if m:
                return "v" + m.group(1)
    return "unversioned"


def build(root=ROOT):
    reg = {"registry_format": 1, "release": None, "protocols": {}, "modules": {}}
    with open(os.path.join(root, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        reg["release"] = json.load(f)["version"]
    with open(os.path.join(root, CORE_FILE), encoding="utf-8") as f:
        core = f.read()
    reg["protocols"]["core"] = {"file": CORE_FILE, "version": protocol_version(core), "sha256": sha(core)}
    reg["modules"]["CORE"] = {"protocol": "core", "heading": None, "title": "Mandatory core rules",
                              "sha256": sha(core), "chars": len(core), "mandatory": True}
    for prefix, rel in PROTOCOLS.items():
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            text = f.read()
        name = os.path.splitext(os.path.basename(rel))[0]
        reg["protocols"][name] = {"file": rel, "version": protocol_version(text), "sha256": sha(text)}
        seen = set()
        for num, title, body in sections(text):
            mid = f"{prefix}-{num:02d}"
            if mid in seen:
                sys.exit(f"duplicate section number {mid} in {rel}")
            seen.add(mid)
            reg["modules"][mid] = {"protocol": name, "heading": f"## {num}. {title}", "title": title,
                                   "sha256": sha(body), "chars": len(body), "mandatory": False}
    return reg


if __name__ == "__main__":
    out = os.path.join(ROOT, "router", "registry.json")
    reg = build()
    with open(out, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"wrote {out}: {len(reg['modules'])} modules, release {reg['release']}")
