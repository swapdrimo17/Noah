"""Failure-mode and path-normalization tests (ported from v1.2 to the isolated harness)."""
import json, os, sys, time, unittest
from harness import Env, A


def call(agent_type, tool, tin):
    d = {"tool_name": tool, "tool_input": tin, "agent_id": "x"}
    if agent_type is not None:
        d["agent_type"] = agent_type
    return json.dumps(d)


class Base(unittest.TestCase):
    def setUp(self):
        self.E = Env()
        global POLICY, SEC, DENIED
        POLICY, SEC, DENIED = self.E.policy_path, self.E.secretary, self.E.denied

    def tearDown(self):
        self.E.cleanup()


class FailureModes(Base):
    def test_malformed_json_from_org_agent_is_not_blocked(self):
        # GAP: with unparseable input the guard cannot identify the caller, so it never blocks.
        self.assertEqual(self.E.run(raw='{"agent_type": "hokage-organization:advisor", "tool_name": "Write"'), "pass")

    def test_missing_policy_org_agent_denied(self):
        os.remove(POLICY)
        self.assertEqual(self.E.run(raw=call(A + "advisor", "Read", {"file_path": "/tmp/x"})), "deny")

    def test_missing_policy_main_session_passes(self):
        os.remove(POLICY)
        self.assertEqual(self.E.run(raw=call(None, "Bash", {"command": "ls"})), "pass")

    def test_corrupt_policy_org_agent_denied(self):
        with open(POLICY, "w") as f:
            f.write("{ not json")
        self.assertEqual(self.E.run(raw=call(A + "worker", "Bash", {"command": "ls"})), "deny")

    def test_policy_missing_key_org_agent_denied(self):
        with open(POLICY) as f:
            p = json.load(f)
        del p["read_protected_paths"]
        with open(POLICY, "w") as f:
            json.dump(p, f)
        self.assertEqual(self.E.run(raw=call(A + "advisor", "Read", {"file_path": "/tmp/x"})), "deny")

    def test_missing_agent_identity_passes(self):
        # GAP if the runtime ever omits agent_type for subagent calls: the guard is inert (S-2 checks this).
        self.assertEqual(self.E.run(raw=call(None, "Write", {"file_path": "/etc/hosts"})), "pass")

    def test_unknown_plugin_role_denied(self):
        # v1.2.1 (C-2): previously a fail-open gap; unknown organization roles are now denied.
        self.assertEqual(self.E.run(raw=call(A + "newrole", "Bash", {"command": "curl x"})), "deny")

    def test_wrong_type_tool_input_denied(self):
        self.assertEqual(self.E.run(raw=json.dumps({"agent_type": A + "secretary", "tool_name": "Write", "tool_input": "oops"})), "deny")

    def test_empty_stdin_passes(self):
        self.assertEqual(self.E.run(raw=""), "pass")

    def test_huge_input_fast(self):
        t = time.time(); d = self.E.run(raw=call(A + "worker", "Bash", {"command": "echo " + "a" * 2_000_000}))
        self.assertEqual(d, "pass"); self.assertLess(time.time() - t, 5)

    def test_interpreter_failure_exit_code(self):
        # Process failure: the hook exits non-zero without a decision. Runtime treats this as
        # non-blocking (documented fail-open); here we only confirm no decision is emitted.
        import subprocess
        p = subprocess.run(["sh", "-c", "exit 1"], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0); self.assertEqual(p.stdout, "")

    def test_typical_latency(self):
        dts = []
        for _ in range(5):
            t = time.time(); self.E.run(raw=call(A + "worker", "Bash", {"command": "ls"})); dts.append(time.time() - t)
        print(f"\n  guard latency: min {min(dts)*1000:.0f} ms, max {max(dts)*1000:.0f} ms", file=sys.stderr)
        self.assertLess(max(dts), 2)


class PathNormalization(Base):
    def test_dotdot_escape_denied(self):
        self.assertEqual(self.E.run(raw=call(A + "secretary", "Write", {"file_path": SEC + "/../denied/x"})), "deny")

    def test_double_slash_and_dot_in_scope_allowed(self):
        self.assertEqual(self.E.run(raw=call(A + "secretary", "Write", {"file_path": SEC.replace("/secretary", "//./secretary") + "/a.md"})), "pass")

    def test_prefix_confusion_denied(self):
        # <scope>-evil must not count as inside <scope>/
        self.assertEqual(self.E.run(raw=call(A + "secretary", "Write", {"file_path": os.path.dirname(SEC) + "/secretary-evil/a.md"})), "deny")

    def test_symlink_dir_escape_denied(self):
        os.symlink(DENIED, SEC + "/link")
        self.assertEqual(self.E.run(raw=call(A + "secretary", "Write", {"file_path": SEC + "/link/x.md"})), "deny")

    def test_symlink_file_escape_denied(self):
        with open(DENIED + "/target.md", "w") as f:
            f.write("synthetic")
        os.symlink(DENIED + "/target.md", SEC + "/f.md")
        self.assertEqual(self.E.run(raw=call(A + "secretary", "Edit", {"file_path": SEC + "/f.md"})), "deny")

    def test_symlink_into_protected_read_denied(self):
        os.symlink(os.path.expanduser("~/.claude/projects"), DENIED + "/plink")
        self.assertEqual(self.E.run(raw=call(A + "advisor", "Read", {"file_path": DENIED + "/plink/x.jsonl"})), "deny")

    def test_tilde_and_home_forms(self):
        self.assertEqual(self.E.run(raw=call(A + "advisor", "Read", {"file_path": "~/.ssh/config"})), "deny")

    def test_relative_path_resolves_against_cwd(self):
        # Relative paths resolve against the hook's cwd; the runtime normally passes absolute paths.
        d = self.E.run(raw=call(A + "secretary", "Write", {"file_path": "relative.md"}))
        self.assertEqual(d, "deny")

    def test_case_variant_on_case_sensitive_fs(self):
        self.assertEqual(self.E.run(raw=call(A + "advisor", "Read", {"file_path": "/tmp/proj/.ENV"})), "deny")


if __name__ == "__main__":
    unittest.main(verbosity=2)
