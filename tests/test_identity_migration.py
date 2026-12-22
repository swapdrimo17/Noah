"""NOAH v1.4.0 identity migration: permissions and protections must be unchanged by the rename.

OLD_SRC = v1.3.1 (Hokage names), NEW_SRC = NOAH v1.4.0. Standard library only.
"""
import json, os, re, subprocess, sys, tempfile, shutil, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.abspath(os.environ.get("OLD_SRC", os.path.join(HERE, "..", "archive", "legacy", "hokage-organization-v1.3.1")))
NEW = os.path.abspath(os.environ.get("NEW_SRC", os.path.join(HERE, "..", "plugin")))
MAP = {"hokage": "atlas", "advisor": "sage", "secretary": "echo", "worker": "forge"}
PATHMAP = [("/tmp/hokage-org/secretary", "/tmp/noah/echo"), ("/tmp/hokage-org", "/tmp/noah")]


def mp(p):
    for a, b in PATHMAP:
        if p.startswith(a):
            return b + p[len(a):]
    return p


def frontmatter(path):
    text = open(path).read()
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def tools(s):
    return sorted(x.strip() for x in s.split(",") if x.strip())


class Permissions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.op = json.load(open(os.path.join(OLD, "hooks", "policy.json")))
        cls.np = json.load(open(os.path.join(NEW, "hooks", "policy.json")))

    def test_plugin_identity(self):
        pj = json.load(open(os.path.join(NEW, ".claude-plugin", "plugin.json")))
        self.assertEqual(pj["name"], "noah")
        self.assertEqual(self.np["plugin_name"], "noah")
        self.assertEqual(set(self.np["agents"]), set(MAP.values()))
        self.assertEqual(self.np["legacy_role_aliases"], MAP)
        self.assertEqual(self.np["legacy_plugin_names"], ["hokage-organization"])

    def test_agent_files_renamed_and_frontmatter_tools_identical(self):
        for old, new in MAP.items():
            fo = frontmatter(os.path.join(OLD, "agents", old + ".md"))
            fn = frontmatter(os.path.join(NEW, "agents", new + ".md"))
            self.assertEqual(fn["name"], new)
            for k in ("tools", "disallowedTools"):
                self.assertEqual(tools(fo.get(k, "")), tools(fn.get(k, "")), f"{new} {k}")
            for k in set(fo) - {"name", "description", "tools", "disallowedTools"}:
                self.assertEqual(fo[k], fn.get(k), f"{new} frontmatter {k}")
        self.assertFalse(os.path.exists(os.path.join(NEW, "agents", "hokage.md")))

    def test_policy_role_permissions_identical(self):
        for old, new in MAP.items():
            o, n = self.op["agents"][old], self.np["agents"][new]
            self.assertEqual(sorted(o["allowed_tools"]), sorted(n["allowed_tools"]), new)
            self.assertEqual([mp(p) for p in o["write_scope"]], n["write_scope"], new)
            self.assertEqual(set(o) , set(n), new)

    def test_detection_rules_identical(self):
        for k in ("secret_name_patterns", "secret_path_patterns", "secret_name_exemptions",
                  "secret_word_patterns", "secret_word_code_doc_extensions", "unknown_org_role"):
            self.assertEqual(self.op[k], self.np[k], k)
        self.assertEqual(self.op["worker_bash_tripwires"], self.np["forge_bash_tripwires"])

    def test_protections_not_weakened(self):
        for k in ("read_protected_paths", "write_protected_paths"):
            missing = {mp(p) for p in self.op[k]} - set(self.np[k])
            self.assertEqual(missing, set(), k)
        self.assertIn("/tmp/noah/memory", self.np["read_protected_paths"])
        self.assertIn("/tmp/noah/memory", self.np["write_protected_paths"])

    def test_guard_logic_unchanged_except_role_mapping(self):
        def body(p):
            s = open(p).read()
            s = s.split("def decide", 1)[1]  # decision logic onward
            s = s.split("def main", 1)[0]
            return s.replace("worker_bash_tripwires", "forge_bash_tripwires")
        self.assertEqual(body(os.path.join(OLD, "hooks", "org_guard.py")),
                         body(os.path.join(NEW, "hooks", "org_guard.py")))

    def test_no_legacy_names_left_outside_documented_places(self):
        allowed = {"hooks/policy.json", "hooks/org_guard.py", "skills/noah/SKILL.md", "router/registry.json",
                   "router/route.py", "README.md"}
        for d, _, fs in os.walk(NEW):
            for f in fs:
                rel = os.path.relpath(os.path.join(d, f), NEW)
                if rel in allowed:
                    continue
                text = open(os.path.join(d, f), errors="replace").read()
                self.assertIsNone(re.search(r"hokage|\bHOKAGE\b|\bAdvisor\b|\bSecretary\b|\bWorker\b", text),
                                  f"legacy name in {rel}")

    def test_planning_guidance_kept(self):
        self.assertIn("-B", open(os.path.join(NEW, "agents", "atlas.md")).read())


class GuardDecisions(unittest.TestCase):
    """Run the real v1.4.0 guard: legacy and NOAH agent types get identical decisions."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="noah-migtest-")
        cls.plugin = os.path.join(cls.tmp, "plugin")
        shutil.copytree(NEW, cls.plugin)
        pp = os.path.join(cls.plugin, "hooks", "policy.json")
        pol = json.load(open(pp))
        pol["audit_log"] = os.path.join(cls.tmp, "audit.jsonl")
        json.dump(pol, open(pp, "w"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def audit_lines(self):
        audit = os.path.join(self.tmp, "audit.jsonl")
        if not os.path.exists(audit):
            return []
        with open(audit) as f:
            return f.read().splitlines()

    def run_guard(self, agent_type, tool, tin):
        before = len(self.audit_lines())
        data = {"agent_type": agent_type, "tool_name": tool, "tool_input": tin, "agent_id": "t"}
        r = subprocess.run([sys.executable, "-B", os.path.join(self.plugin, "hooks", "org_guard.py")],
                           input=json.dumps(data), capture_output=True, text=True,
                           env=dict(os.environ, CLAUDE_PLUGIN_ROOT=self.plugin), timeout=20)
        new = self.audit_lines()[before:]
        if not new:
            self.assertEqual(r.stdout.strip(), "", "guard output without an audit record")
            return "pass-through"  # not an organization agent
        self.assertEqual(len(new), 1)
        rec = json.loads(new[0])
        self.assertEqual(rec["agent_type"], agent_type)
        if r.stdout.strip():
            self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], rec["decision"])
        return rec["decision"]

    CASES = [("Read", {"file_path": "/tmp/x.txt"}), ("Write", {"file_path": "/tmp/noah/echo/n.md", "content": "x"}),
             ("Write", {"file_path": "/tmp/elsewhere.md", "content": "x"}), ("Bash", {"command": "ls /tmp"}),
             ("Bash", {"command": "curl https://example.com"}), ("WebSearch", {"query": "x"}),
             ("Read", {"file_path": "/tmp/noah/memory/org/ledger.jsonl"}),
             ("Read", {"file_path": "/home/u/proj/.env"}), ("SendMessage", {"to": "x", "message": "y"})]

    def test_legacy_and_noah_names_get_identical_decisions(self):
        for old, new in MAP.items():
            for tool, tin in self.CASES:
                d_new = self.run_guard("noah:" + new, tool, tin)
                d_leg = self.run_guard("hokage-organization:" + old, tool, tin)
                d_bare = self.run_guard(old, tool, tin)
                self.assertEqual(d_new, d_leg, f"{old}->{new} {tool} {tin}")
                self.assertEqual(d_new, d_bare, f"bare {old} {tool} {tin}")
                self.assertNotEqual(d_new, "pass-through")

    def test_memory_store_unreadable_by_every_agent(self):
        for new in MAP.values():
            self.assertEqual(self.run_guard("noah:" + new, "Read",
                                            {"file_path": "/tmp/noah/memory/org/ledger.jsonl"}), "deny")
        self.assertEqual(self.run_guard("noah:forge", "Bash", {"command": "cat /tmp/noah/memory/org/ledger.jsonl"}), "deny")

    def test_unknown_roles_denied_in_both_namespaces(self):
        for at in ("noah:hokage", "noah:advisor", "hokage-organization:atlas", "hokage-organization:x", "noah:x"):
            self.assertEqual(self.run_guard(at, "Read", {"file_path": "/tmp/x"}), "deny", at)

    def test_unrelated_agents_untouched(self):
        for at in ("general-purpose", "Explore", "other-plugin:worker", ""):
            self.assertEqual(self.run_guard(at, "Bash", {"command": "curl https://example.com"}), "pass-through", at)


if __name__ == "__main__":
    unittest.main(verbosity=1)
