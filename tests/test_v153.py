"""NOAH v1.5.3 regressions: the memory library view. Synthetic data, temporary directories only."""
import json, os, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import test_router_memory as TRM  # noqa: E402
M = TRM.M if hasattr(TRM, "M") else None
if M is None:
    sys.path.insert(0, os.path.join(HERE, "..", "plugin", "memory"))
    import memory as M  # noqa: E402

FOUNDER = {"quote": "approved (synthetic test)", "at": "2026-12-29T00:00:00Z"}


class Library(unittest.TestCase):
    def setUp(self):
        self.E = TRM.MemEnv()
        self.out = tempfile.mkdtemp()

    def tearDown(self):
        self.E.cleanup()

    def add(self, **kw):
        base = dict(trust="founder_confirmed", founder=FOUNDER, project_id="general", evidence=["graded run"])
        base.update(kw)
        return self.E.add(**base)

    def build(self):
        return M.cmd_library(self.E.store, os.path.join(self.out, "library"))

    def read(self, rel):
        with open(os.path.join(self.out, "library", rel), encoding="utf-8") as f:
            return f.read()

    def test_lessons_land_on_the_right_shelf_per_agent(self):
        t = self.add(scope="agent:forge", type="mistake", category="test-gap", title="Run seeds", content="Run randomised tests on several seeds.", tags=["testing"])
        r = self.add(scope="agent:sage", type="strategy_success", title="Ask what tests cannot show", content="Ask what the test environment cannot show.", tags=["review"])
        c = self.add(scope="agent:echo", type="mistake", category="wrong-assumption", title="Confidence by evidence", content="Set confidence by the evidence.", tags=["confidence"])
        p = self.add(scope="agent:atlas", type="mistake", category="wrong-assumption", title="Check the design premise", content="Check the design premise first.", tags=["design"])
        res = self.build()
        self.assertTrue(res["ok"])
        self.assertIn(t["id"], self.read("agents/forge/testing-and-verification/lessons.md"))
        self.assertIn(r["id"], self.read("agents/sage/research-and-review/lessons.md"))
        self.assertIn(c["id"], self.read("agents/echo/curation/lessons.md"))
        self.assertIn(p["id"], self.read("agents/atlas/planning-and-scoping/lessons.md"))
        self.assertIn("| [testing-and-verification](testing-and-verification/lessons.md) | 1 |", self.read("agents/forge/INDEX.md"))

    def test_every_shelf_exists_and_is_rewritten(self):
        self.build()
        for role in M.ROLES:
            for sid in M.SHELF_IDS:
                self.assertIn("No lessons on this shelf yet.", self.read(f"agents/{role}/{sid}/lessons.md"))
        self.add(scope="agent:forge", type="mistake", category="test-gap", title="Run seeds", content="Run randomised tests on several seeds.", tags=["testing"])
        self.build()
        self.assertNotIn("No lessons", self.read("agents/forge/testing-and-verification/lessons.md"))

    def test_shared_and_project_sections_and_inactive_left_out(self):
        o = self.add(scope="org", project_id=None, type="founder_feedback", title="One sentence per bullet", content="Write one sentence per bullet.", tags=["writing"])
        q = self.add(scope="project:demo", project_id="demo", type="engineering_solution", title="Demo fix", content="Use the demo fix.", tags=["demo"])
        self.build()
        self.assertIn(o["id"], self.read("shared/founder-preferences/lessons.md"))
        self.assertIn(q["id"], self.read("projects/demo/building/lessons.md"))
        self.assertIn("projects/<id>", self.read("README.md"))

    def test_library_does_not_touch_ledgers(self):
        self.add(scope="agent:forge", type="mistake", category="test-gap", title="Run seeds", content="Run randomised tests on several seeds.", tags=["testing"])
        before = {rel: M.head_of(M.read_lines(self.E.store, rel)) for rel in M.all_ledgers(self.E.store)}
        self.build()
        after = {rel: M.head_of(M.read_lines(self.E.store, rel)) for rel in M.all_ledgers(self.E.store)}
        self.assertEqual(before, after)
        self.assertTrue(M.cmd_verify(self.E.store)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
