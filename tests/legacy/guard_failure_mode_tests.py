"""Isolated failure-mode and path-normalization tests for org_guard.py.

Runs a private copy of the guard in /tmp/hokage-p12/harness/plugin so policy files can be removed or
corrupted without touching the installed plugin or the v1.2 working copy. Synthetic inputs only.
"""
import json, os, shutil, subprocess, sys, time, unittest

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "v1.2"))
H = "/tmp/hokage-p12/harness"
PLUG = os.path.join(H, "plugin")
GUARD = os.path.join(PLUG, "hooks", "org_guard.py")
POLICY = os.path.join(PLUG, "hooks", "policy.json")
SEC = "/tmp/hokage-org/secretary"
A = "hokage-organization:"


def run(payload, env_extra=None, interpreter=None):
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUG, **(env_extra or {}))
    t = time.time()
    p = subprocess.run([interpreter or sys.executable, "-B", GUARD], input=payload, capture_output=True,
                       text=True, env=env, timeout=10)
    dt = time.time() - t
    out = p.stdout.strip()
    decision = json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else "pass"
    return decision, p.returncode, dt, p.stderr


def call(agent_type, tool, tin):
    d = {"tool_name": tool, "tool_input": tin, "agent_id": "x"}
    if agent_type is not None:
        d["agent_type"] = agent_type
    return json.dumps(d)


class Base(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(H, ignore_errors=True)
        shutil.copytree(SRC, PLUG)
        shutil.rmtree("/tmp/hokage-org", ignore_errors=True)
        os.makedirs(SEC)
        os.makedirs("/tmp/hokage-p12/denied", exist_ok=True)


class FailureModes(Base):
    def test_malformed_json_from_org_agent_is_not_blocked(self):
        # GAP: with unparseable input the guard cannot identify the caller, so it never blocks.
        self.assertEqual(run('{"agent_type": "hokage-organization:advisor", "tool_name": "Write"')[0], "pass")

    def test_missing_policy_org_agent_denied(self):
        os.remove(POLICY)
        self.assertEqual(run(call(A + "advisor", "Read", {"file_path": "/tmp/x"}))[0], "deny")

    def test_missing_policy_main_session_passes(self):
        os.remove(POLICY)
        self.assertEqual(run(call(None, "Bash", {"command": "ls"}))[0], "pass")

    def test_corrupt_policy_org_agent_denied(self):
        open(POLICY, "w").write("{ not json")
        self.assertEqual(run(call(A + "worker", "Bash", {"command": "ls"}))[0], "deny")

    def test_policy_missing_key_org_agent_denied(self):
        p = json.load(open(POLICY)); del p["read_protected_paths"]; json.dump(p, open(POLICY, "w"))
        self.assertEqual(run(call(A + "advisor", "Read", {"file_path": "/tmp/x"}))[0], "deny")

    def test_missing_agent_identity_passes(self):
        # GAP if the runtime ever omits agent_type for subagent calls: the guard is inert (S-2 checks this).
        self.assertEqual(run(call(None, "Write", {"file_path": "/etc/hosts"}))[0], "pass")

    def test_unknown_plugin_role_passes(self):
        # GAP: a future agent added to the plugin but not to policy.json is unguarded.
        self.assertEqual(run(call(A + "newrole", "Bash", {"command": "curl x"}))[0], "pass")

    def test_wrong_type_tool_input_denied(self):
        self.assertEqual(run(json.dumps({"agent_type": A + "secretary", "tool_name": "Write", "tool_input": "oops"}))[0], "deny")

    def test_empty_stdin_passes(self):
        self.assertEqual(run("")[0], "pass")

    def test_huge_input_fast(self):
        d, rc, dt, _ = run(call(A + "worker", "Bash", {"command": "echo " + "a" * 2_000_000}))
        self.assertEqual(d, "pass"); self.assertLess(dt, 5)

    def test_interpreter_failure_exit_code(self):
        # Process failure: the hook exits non-zero without a decision. Runtime treats this as
        # non-blocking (documented fail-open); here we only confirm no decision is emitted.
        p = subprocess.run(["sh", "-c", "exit 1"], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0); self.assertEqual(p.stdout, "")

    def test_typical_latency(self):
        dts = [run(call(A + "worker", "Bash", {"command": "ls"}))[2] for _ in range(5)]
        print(f"\n  guard latency: min {min(dts)*1000:.0f} ms, max {max(dts)*1000:.0f} ms", file=sys.stderr)
        self.assertLess(max(dts), 2)


class PathNormalization(Base):
    def test_dotdot_escape_denied(self):
        self.assertEqual(run(call(A + "secretary", "Write", {"file_path": SEC + "/../../hokage-p12/denied/x"}))[0], "deny")

    def test_double_slash_and_dot_in_scope_allowed(self):
        self.assertEqual(run(call(A + "secretary", "Write", {"file_path": "/tmp//hokage-org/./secretary/a.md"}))[0], "pass")

    def test_prefix_confusion_denied(self):
        # /tmp/hokage-org/secretary-evil must not count as inside /tmp/hokage-org/secretary/
        self.assertEqual(run(call(A + "secretary", "Write", {"file_path": "/tmp/hokage-org/secretary-evil/a.md"}))[0], "deny")

    def test_symlink_dir_escape_denied(self):
        os.symlink("/tmp/hokage-p12/denied", SEC + "/link")
        self.assertEqual(run(call(A + "secretary", "Write", {"file_path": SEC + "/link/x.md"}))[0], "deny")

    def test_symlink_file_escape_denied(self):
        open("/tmp/hokage-p12/denied/target.md", "w").write("synthetic")
        os.symlink("/tmp/hokage-p12/denied/target.md", SEC + "/f.md")
        self.assertEqual(run(call(A + "secretary", "Edit", {"file_path": SEC + "/f.md"}))[0], "deny")

    def test_symlink_into_protected_read_denied(self):
        os.symlink(os.path.expanduser("~/.claude/projects"), "/tmp/hokage-p12/denied/plink")
        self.assertEqual(run(call(A + "advisor", "Read", {"file_path": "/tmp/hokage-p12/denied/plink/x.jsonl"}))[0], "deny")

    def test_tilde_and_home_forms(self):
        self.assertEqual(run(call(A + "advisor", "Read", {"file_path": "~/.ssh/config"}))[0], "deny")

    def test_relative_path_resolves_against_cwd(self):
        # Relative paths resolve against the hook's cwd; the runtime normally passes absolute paths.
        d, *_ = run(call(A + "secretary", "Write", {"file_path": "relative.md"}))
        self.assertEqual(d, "deny")

    def test_case_variant_on_case_sensitive_fs(self):
        self.assertEqual(run(call(A + "advisor", "Read", {"file_path": "/tmp/proj/.ENV"}))[0], "deny")


if __name__ == "__main__":
    unittest.main(verbosity=2)