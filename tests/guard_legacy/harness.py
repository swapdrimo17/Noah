"""Isolated test harness for the Hokage guard.

Each test case gets a uniquely allocated temporary directory (tempfile.mkdtemp) containing a private copy of
the plugin. The copy's policy is redirected so the audit log and Secretary's write scope live inside that
directory. Nothing outside the allocated directory is created, modified or deleted, and cleanup refuses to
delete any path that is not an allocated harness directory.

Select the plugin under test with PLUGIN_SRC (default: ../v1.2.1). The baseline used by the comparison
tests is V120_SRC (default: ../v1.2.0).
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_SRC = os.path.abspath(os.environ.get("PLUGIN_SRC", os.path.join(HERE, "..", "..", "plugin")))
PREFIX = "hokage-guardtest-"
A = "hokage-organization:"


class Env:
    def __init__(self):
        self.root = tempfile.mkdtemp(prefix=PREFIX)
        try:
            self._setup()
        except BaseException:
            self.cleanup()  # never leak an allocated directory if setup fails
            raise

    def _setup(self):
        self.plugin = os.path.join(self.root, "plugin")
        shutil.copytree(PLUGIN_SRC, self.plugin)
        self.secretary = os.path.join(self.root, "secretary")
        self.denied = os.path.join(self.root, "denied")
        os.makedirs(self.secretary)
        os.makedirs(self.denied)
        self.audit = os.path.join(self.root, "audit.jsonl")
        self.policy_path = os.path.join(self.plugin, "hooks", "policy.json")
        with open(self.policy_path, encoding="utf-8") as f:
            pol = json.load(f)
        pol["audit_log"] = self.audit
        pol["agents"][pol.get("legacy_role_aliases", {}).get("secretary", "secretary")]["write_scope"] = [self.secretary + "/"]
        with open(self.policy_path, "w", encoding="utf-8") as f:
            json.dump(pol, f, indent=2)
        self.guard = os.path.join(self.plugin, "hooks", "org_guard.py")

    def run(self, agent_type=None, tool=None, tool_input=None, raw=None):
        if raw is None:
            d = {"tool_name": tool, "tool_input": tool_input, "agent_id": "test"}
            if agent_type is not None:
                d["agent_type"] = agent_type
            raw = json.dumps(d)
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=self.plugin)
        p = subprocess.run([sys.executable, "-B", self.guard], input=raw, capture_output=True,
                           text=True, env=env, timeout=10, cwd=self.root)
        assert p.returncode == 0, p.stderr
        out = p.stdout.strip()
        return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else "pass"

    def reason(self, agent_type, tool, tool_input):
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=self.plugin)
        raw = json.dumps({"agent_type": agent_type, "tool_name": tool, "tool_input": tool_input})
        p = subprocess.run([sys.executable, "-B", self.guard], input=raw, capture_output=True, text=True,
                           env=env, timeout=10, cwd=self.root)
        out = p.stdout.strip()
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if out else ""

    def cleanup(self):
        real = os.path.realpath(self.root)
        tmp = os.path.realpath(tempfile.gettempdir())
        if not (os.path.dirname(real) == tmp and os.path.basename(real).startswith(PREFIX)):
            raise RuntimeError(f"refusing to delete non-harness path {real}")
        shutil.rmtree(real)
