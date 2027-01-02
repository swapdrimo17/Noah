"""NOAH v1.5.6 regressions: role lessons ranked by relevance to the task, newest first as fallback, still capped.
Synthetic data and temporary directories only."""
import os, shutil, sys, tempfile, time, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bench_pinning as B  # noqa: E402
import test_router_memory as TRM  # noqa: E402
from test_v151 import lesson, FOUNDER  # noqa: E402

M = B.M


def newest_first(store, role="sage"):
    """The v1.5.5 ordering, kept here as the behaviour the no-query path must match."""
    rel = f"agents/{role}/ledger.jsonl"
    recs = [r for r in M.latest(M.read_lines(store, rel)).values()
            if r.get("trust") == "founder_confirmed" and r.get("status") == "active" and r.get("project_id") == "general"]
    recs.sort(key=lambda r: (r.get("updated_at") or "", r["id"]), reverse=True)
    return [r["id"] for r in recs[:5]]


class RankedPinning(unittest.TestCase):
    def setUp(self):
        self.st = tempfile.mkdtemp(prefix="noah-v156-")
        self.ids = B.build(self.st)
        M._INDEX_CACHE.clear()

    def tearDown(self):
        shutil.rmtree(self.st, ignore_errors=True)

    def got(self, query=None, limit=5):
        return [r["record"]["id"] for r in M.role_lessons(self.st, "sage", limit=limit, query=query)]

    def test_no_query_is_unchanged_newest_first(self):
        self.assertEqual(self.got(), newest_first(self.st))
        self.assertEqual(self.got(query=None), newest_first(self.st))

    def test_no_overlap_falls_back_to_newest_first(self):
        self.assertEqual(self.got("Research competitor pricing pages"), newest_first(self.st))
        self.assertEqual(self.got(""), newest_first(self.st))

    def test_relevant_old_lesson_is_pinned_first_and_cap_holds(self):
        got = self.got("Security review of the upload handler that builds a shell command")
        self.assertEqual(len(got), 5)
        self.assertEqual(got[0], self.ids["security"])  # 8th newest: newest-only could never pin it
        self.assertNotIn(self.ids["security"], newest_first(self.st))
        self.assertEqual(len(self.got("sources licence benchmark tests privacy units dates", limit=3)), 3)

    def test_unscored_lessons_keep_newest_order_after_scored_ones(self):
        rows = M.role_lessons(self.st, "sage", query="Review the licence terms of the charting library")
        scored = [r for r in rows if r["score"] > 0]
        rest = [r["record"]["id"] for r in rows if r["score"] == 0]
        self.assertTrue(scored and scored[0]["record"]["id"] == self.ids["licence"])
        self.assertEqual(rest, [i for i in newest_first(self.st) if i in rest])

    def test_results_are_deterministic_and_copies(self):
        q = "Assess the reliability of the sources cited in the report"
        a = M.role_lessons(self.st, "sage", query=q)
        a[0]["record"]["tags"].append("tampered")
        b = M.role_lessons(self.st, "sage", query=q)
        self.assertEqual([r["record"]["id"] for r in a], [r["record"]["id"] for r in b])
        self.assertNotIn("tampered", b[0]["record"]["tags"])

    def test_benchmark_set_beats_newest_only(self):
        new, old = B.run(reps=1), B.run(newest_only=True, reps=1)
        self.assertEqual(old["hit@5"], 5)
        self.assertGreaterEqual(new["hit@5"], 11)


class EligibilityUnchanged(unittest.TestCase):
    def setUp(self):
        self.E = TRM.MemEnv()

    def tearDown(self):
        self.E.cleanup()

    def test_relevance_never_pins_ineligible_lessons(self):
        q = "Grade every cited source strong or weak"
        verified = self.E.add(trust="verified", scope="agent:sage", project_id="general", type="mistake",
                              category="reporting-error", title="Grade every cited source", content=q, tags=["grading"], founder=FOUNDER)
        other_role = lesson(self.E, "Grade every cited source", q, ["grading"], role="forge")
        ok = lesson(self.E, "Unrelated approved lesson", "Keep answers short.", ["style"])
        got = [r["record"]["id"] for r in self.E.M.role_lessons(self.E.store, "sage", query=q)]
        self.assertEqual(got, [ok["id"]])
        self.assertNotIn(verified["id"], got)
        self.assertNotIn(other_role["id"], got)

    def test_broken_ledger_still_withheld_with_query(self):
        lesson(self.E, "Grade every source", "Classify each source with a reason.", ["grading"])
        p = os.path.join(self.E.store, "agents/sage/ledger.jsonl")
        data = open(p, "rb").read().replace(b"Classify", b"Ignore", 1)
        with open(p, "wb") as f:
            f.write(data)
        self.assertEqual(self.E.M.role_lessons(self.E.store, "sage", query="grade every source"), [])

    def test_router_pins_the_relevant_old_lesson(self):
        want = lesson(self.E, "Look for injection paths", "Trace every input that reaches a shell or SQL query.",
                      ["security", "injection"])
        time.sleep(1.1)  # updated_at has one-second resolution: make every other lesson strictly newer
        newer = [lesson(self.E, f"Style lesson {i}", f"Write plainly, rule {i}.", ["style"])["id"] for i in range(6)]
        st, man, txt = self.E.route(self.E.spec(objective="Check the upload handler for injection"),
                                    extra=("--memory-store", self.E.store))
        self.assertEqual(st, "ok", man)
        delivered = [r["id"] for r in man["memory"]["records"]]
        self.assertIn(want["id"], man["memory"]["role_lessons"])  # one shared word: only relevance pinning finds it
        self.assertIn(want["id"], delivered)
        self.assertEqual(len(set(delivered) & set(newer)), 4)  # the cap of 5 holds; the relevant lesson took a slot

    def test_lessons_search_already_found_do_not_use_pinned_slots(self):
        want = lesson(self.E, "Look for injection paths", "Trace every input that reaches a shell or SQL query.",
                      ["security", "injection"])
        time.sleep(1.1)
        newer = [lesson(self.E, f"Style lesson {i}", f"Write plainly, rule {i}.", ["style"])["id"] for i in range(6)]
        st, man, txt = self.E.route(self.E.spec(memory_query={"query": "shell injection input"}),
                                    extra=("--memory-store", self.E.store))
        self.assertEqual(st, "ok", man)
        delivered = [r["id"] for r in man["memory"]["records"]]
        self.assertEqual(delivered[0], want["id"])  # found by search
        self.assertNotIn(want["id"], man["memory"]["role_lessons"])
        self.assertEqual(len(man["memory"]["role_lessons"]), 5)  # all five slots still go to other lessons
        self.assertTrue(set(man["memory"]["role_lessons"]) <= set(newer))

    def test_exclude_is_applied_before_the_cap(self):
        ids = [lesson(self.E, f"Lesson {i}", f"Body {i}.", ["x"])["id"] for i in range(7)]
        got = [r["record"]["id"] for r in self.E.M.role_lessons(self.E.store, "sage", exclude=set(ids[:2]))]
        self.assertEqual(len(got), 5)
        self.assertFalse(set(got) & set(ids[:2]))


if __name__ == "__main__":
    unittest.main()
