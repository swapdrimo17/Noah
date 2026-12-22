"""NOAH v1.5.1 regressions: role lessons always delivered, exact project file list, private audit fingerprints.
Synthetic data and temporary directories only."""
import json, os, sys, tempfile, unittest, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import test_router_memory as TRM  # noqa: E402

FOUNDER = {"quote": "approved (synthetic test)", "at": "2026-12-21T00:00:00Z"}


def lesson(E, title, content, tags, role="sage"):
    return E.add(trust="founder_confirmed", founder=FOUNDER, scope=f"agent:{role}", project_id="general",
                 type="mistake", category="reporting-error", title=title, content=content, tags=tags,
                 evidence=["graded examination"])


class RoleLessons(unittest.TestCase):
    def setUp(self):
        self.E = TRM.MemEnv()

    def tearDown(self):
        self.E.cleanup()

    def route(self, spec):
        return self.E.route(spec, extra=("--memory-store", self.E.store))

    def test_role_lesson_delivered_even_when_search_misses(self):
        w = lesson(self.E, "Grade every source explicitly", "Classify each source strong, weak or unusable with a reason.",
                   ["grading"])
        st, man, txt = self.route(self.E.spec(objective="Review calc.py for overflow"))
        self.assertEqual(st, "ok", man)
        self.assertIn(w["id"], [r["id"] for r in man["memory"]["records"]])
        self.assertEqual(man["memory"]["role_lessons"], [w["id"]])
        self.assertIn(w["id"], txt.split("--- RELEVANT_CONTEXT", 1)[1])

    def test_role_lessons_capped_at_five_and_scoped_to_role(self):
        ids = [lesson(self.E, f"Lesson number {i}", f"Practice lesson body {i}.", ["practice"])["id"] for i in range(7)]
        other = lesson(self.E, "Forge-only lesson", "Run the tests before reporting.", ["tests"], role="forge")
        st, man, txt = self.route(self.E.spec(objective="Review calc.py"))
        got = man["memory"]["role_lessons"]
        self.assertEqual(len(got), 5)
        self.assertTrue(set(got) <= set(ids))
        self.assertNotIn(other["id"], [r["id"] for r in man["memory"]["records"]])

    def test_role_lessons_opt_out(self):
        w = lesson(self.E, "Grade every source explicitly", "Classify each source with a reason.", ["grading"])
        st, man, txt = self.route(self.E.spec(objective="Review calc.py", role_lessons=False))
        self.assertNotIn(w["id"], txt)
        st, man, txt = self.route(self.E.spec(role_lessons="yes"))
        self.assertEqual(st, "refused")

    def test_unapproved_lessons_not_pinned(self):
        w = self.E.add(trust="verified", scope="agent:sage", project_id="general", type="mistake",
                       category="reporting-error", title="Verified only", content="Not founder-confirmed.",
                       tags=["x"], founder=FOUNDER)
        st, man, txt = self.route(self.E.spec(objective="Review calc.py"))
        self.assertNotIn(w["id"], man["memory"].get("role_lessons", []))


class FileList(unittest.TestCase):
    def setUp(self):
        self.E = TRM.MemEnv()

    def tearDown(self):
        self.E.cleanup()

    def test_exact_names_listed_inside_untrusted_boundary(self):
        os.makedirs(os.path.join(self.E.proj, "evidence"), exist_ok=True)
        for n in ("01-a.md", "02-b.csv", ".hidden", "id_rsa"):
            open(os.path.join(self.E.proj, "evidence", n), "w").write("x")
        st, man, txt = self.E.route(self.E.spec(list_project_files=True))
        self.assertEqual(st, "ok", man)
        ctx = txt.split("--- RELEVANT_CONTEXT", 1)[1]
        self.assertIn("- evidence/01-a.md", ctx)
        self.assertIn("- evidence/02-b.csv", ctx)
        self.assertNotIn(".hidden", ctx)
        self.assertNotIn("id_rsa", ctx)

    def test_off_by_default(self):
        st, man, txt = self.E.route(self.E.spec())
        self.assertNotIn("Files under the project root", txt)


class AuditFingerprints(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        path = os.path.join(HERE, "..", "plugin", "hooks", "org_guard.py")
        spec = importlib.util.spec_from_file_location("org_guard_v151", path)
        self.G = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.G)
        self.G.AUDIT_KEY_PATH = os.path.join(self.tmp, "audit-key")
        cspec = importlib.util.spec_from_file_location("audit_check", os.path.join(os.path.dirname(path), "audit_check.py"))
        self.C = importlib.util.module_from_spec(cspec)
        sys.modules["org_guard"] = self.G
        cspec.loader.exec_module(self.C)

    def test_no_path_text_in_log_fields(self):
        f = self.G.target_fields({"tool_name": "Read", "tool_input": {"file_path": "/tmp/sagex/ABCDE/evidence/client-secret-plan.md"}})
        blob = json.dumps(f)
        for word in ("sagex", "ABCDE", "client", "evidence"):
            self.assertNotIn(word, blob)
        self.assertEqual(f["target_kind"], "file")
        self.assertEqual(oct(os.stat(self.G.AUDIT_KEY_PATH).st_mode & 0o777), "0o600")

    def test_containment_check(self):
        log = os.path.join(self.tmp, "audit.jsonl")
        with open(log, "w") as fh:
            for i, p in enumerate(["/tmp/sagex/AAAAA/brief.md", "/tmp/sagex/AAAAA/evidence/x.md", "/tmp/sagex/BBBBB/brief.md"]):
                rec = {"agent_id": "a1" if i < 2 else "a2", "tool": "Read", **self.G.target_fields({"tool_name": "Read", "tool_input": {"file_path": p}})}
                fh.write(json.dumps(rec) + "\n")
        self.assertEqual(self.C.main(["x", log, "/tmp/sagex/AAAAA", "--agent-id", "a1"]), 0)
        self.assertEqual(self.C.main(["x", log, "/tmp/sagex/AAAAA"]), 1)
        self.assertEqual(self.C.main(["x", log, "/tmp/sagex/AAAA"]), 1)  # prefix of a name is not containment

    def test_fingerprint_failure_never_changes_decision(self):
        self.G.AUDIT_KEY_PATH = "/proc/forbidden/audit-key"
        self.assertEqual(self.G.target_fields({"tool_name": "Read", "tool_input": {"file_path": "/tmp/x"}}), {})

    def test_key_is_read_protected(self):
        pol = json.load(open(os.path.join(HERE, "..", "plugin", "hooks", "policy.json")))
        self.assertIn("/tmp/noah/audit-key", pol["read_protected_paths"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
