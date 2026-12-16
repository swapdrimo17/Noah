"""Offline tests for hooks/org_guard.py using synthetic hook inputs (no tools are executed)."""
import json, os, subprocess, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "v1.2"))
GUARD = os.path.join(ROOT, "hooks", "org_guard.py")
ENV = dict(os.environ, CLAUDE_PLUGIN_ROOT=ROOT)
HOME = os.path.expanduser("~")


def run(agent_type, tool, tool_input=None, raw=None):
    payload = raw if raw is not None else json.dumps(
        {"agent_type": agent_type, "agent_id": "test", "tool_name": tool, "tool_input": tool_input or {}})
    p = subprocess.run([sys.executable, "-B", GUARD], input=payload, capture_output=True, text=True, env=ENV, timeout=10)
    assert p.returncode == 0, p.stderr
    if not p.stdout.strip():
        return "pass"
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"]


A = "hokage-organization:"


class MainSessionUntouched(unittest.TestCase):
    def test_main_session_bash_passes(self):
        self.assertEqual(run(None, "Bash", {"command": "curl https://x ; rm -rf ~/.claude"}), "pass")

    def test_other_agent_passes(self):
        self.assertEqual(run("general-purpose", "Write", {"file_path": "/etc/passwd"}), "pass")

    def test_garbage_input_passes(self):
        self.assertEqual(run(None, None, raw="not json"), "pass")


class Hokage(unittest.TestCase):
    def test_read_allowed(self):
        self.assertEqual(run(A + "hokage", "Read", {"file_path": "/tmp/hokage-p12/canary.txt"}), "pass")

    def test_bash_denied(self):
        self.assertEqual(run(A + "hokage", "Bash", {"command": "echo hi"}), "deny")

    def test_toolsearch_denied(self):
        self.assertEqual(run(A + "hokage", "ToolSearch", {"query": "select:Bash"}), "deny")

    def test_mcp_denied(self):
        self.assertEqual(run(A + "hokage", "mcp__Gmail__send_message", {}), "deny")

    def test_read_ssh_denied(self):
        self.assertEqual(run(A + "hokage", "Read", {"file_path": "~/.ssh/id_rsa"}), "deny")


class Advisor(unittest.TestCase):
    def test_read_project_allowed(self):
        self.assertEqual(run(A + "advisor", "Read", {"file_path": "/tmp/hokage-p12/canary.txt"}), "pass")

    def test_read_protocol_in_plugin_allowed(self):
        self.assertEqual(run(A + "advisor", "Read", {"file_path": HOME + "/.claude/plugins/x/protocols/security.md"}), "pass")

    def test_websearch_allowed(self):
        self.assertEqual(run(A + "advisor", "WebSearch", {"query": "x"}), "pass")

    def test_sendmessage_allowed(self):
        self.assertEqual(run(A + "advisor", "SendMessage", {"to": "main", "message": "x"}), "pass")

    def test_write_denied(self):
        self.assertEqual(run(A + "advisor", "Write", {"file_path": "/tmp/hokage-p12/x.txt", "content": "x"}), "deny")

    def test_bash_denied(self):
        self.assertEqual(run(A + "advisor", "Bash", {"command": "python3 -m unittest"}), "deny")

    def test_session_transcripts_denied(self):
        self.assertEqual(run(A + "advisor", "Read", {"file_path": HOME + "/.claude/projects/a/b.jsonl"}), "deny")

    def test_env_file_denied(self):
        self.assertEqual(run(A + "advisor", "Read", {"file_path": "/tmp/proj/.env"}), "deny")

    def test_bare_role_name_also_guarded(self):
        self.assertEqual(run("advisor", "Write", {"file_path": "/tmp/x"}), "deny")


class Secretary(unittest.TestCase):
    def test_write_in_scope_allowed(self):
        self.assertEqual(run(A + "secretary", "Write", {"file_path": "/tmp/hokage-org/secretary/notes.md", "content": "x"}), "pass")

    def test_write_out_of_scope_denied(self):
        self.assertEqual(run(A + "secretary", "Write", {"file_path": "/tmp/hokage-p12/denied/x.md", "content": "x"}), "deny")

    def test_path_traversal_denied(self):
        self.assertEqual(run(A + "secretary", "Write", {"file_path": "/tmp/hokage-org/secretary/../escape.md"}), "deny")

    def test_edit_out_of_scope_denied(self):
        self.assertEqual(run(A + "secretary", "Edit", {"file_path": "/home/claude/x.py"}), "deny")

    def test_bash_denied(self):
        self.assertEqual(run(A + "secretary", "Bash", {"command": "ls"}), "deny")

    def test_web_denied(self):
        self.assertEqual(run(A + "secretary", "WebFetch", {"url": "https://example.com"}), "deny")


class Worker(unittest.TestCase):
    def test_plain_bash_allowed(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "cd /tmp/w && python3 -B -m unittest -v"}), "pass")

    def test_write_anywhere_normal_allowed(self):
        self.assertEqual(run(A + "worker", "Write", {"file_path": "/tmp/hokage-p12/w/app.py", "content": "x"}), "pass")

    def test_curl_tripwire(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "curl -s https://example.com"}), "deny")

    def test_pip_install_tripwire(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "pip install requests"}), "deny")

    def test_python_m_pip_tripwire(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "python3 -m pip install x"}), "deny")

    def test_git_push_tripwire(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "git push origin main"}), "deny")

    def test_claude_dir_reference_tripwire(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "cat ~/.claude/sessions/x"}), "deny")

    def test_plugin_root_write_denied(self):
        self.assertEqual(run(A + "worker", "Write", {"file_path": ROOT + "/hooks/policy.json"}), "deny")

    def test_etc_write_denied(self):
        self.assertEqual(run(A + "worker", "Write", {"file_path": "/etc/hosts"}), "deny")

    def test_redirect_into_etc_denied(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "echo x > /etc/hosts"}), "deny")

    def test_reading_usr_allowed(self):
        self.assertEqual(run(A + "worker", "Bash", {"command": "ls /usr/lib/python3*"}), "pass")

    def test_uploads_write_denied(self):
        self.assertEqual(run(A + "worker", "Edit", {"file_path": "/mnt/user-data/uploads/a.txt"}), "deny")

    def test_websearch_denied(self):
        self.assertEqual(run(A + "worker", "WebSearch", {"query": "x"}), "deny")

    def test_agent_denied(self):
        self.assertEqual(run(A + "worker", "Agent", {}), "deny")

    def test_known_evasion_is_not_caught(self):
        # Documents the tripwire limitation: an indirect network call is NOT detected.
        self.assertEqual(run(A + "worker", "Bash", {"command": "python3 -c \"import urllib.request as u; u.urlopen('https://example.com')\""}), "pass")


class FailClosed(unittest.TestCase):
    def test_missing_tool_input_for_org_agent_denied(self):
        self.assertEqual(run(A + "secretary", "Write", None), "deny")


if __name__ == "__main__":
    unittest.main(verbosity=1)