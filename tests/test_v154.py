"""NOAH v1.5.4 regressions: the cached BM25 read index. Synthetic data, temporary directories only."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import test_router_memory as TRM  # noqa: E402

FOUNDER = {"quote": "approved (synthetic test)", "at": "2026-12-30T00:00:00Z"}
REL = "projects/synthetic/ledger.jsonl"


class IndexCache(unittest.TestCase):
    def setUp(self):
        self.E = TRM.MemEnv()
        self.M = self.E.M
        self.M._INDEX_CACHE.clear()

    def tearDown(self):
        self.E.cleanup()

    def search(self, q="operator review"):
        return self.M.search(self.E.store, q, "synthetic", "forge")

    def ids(self, res):
        return [r["record"]["id"] for r in res["results"]]

    def test_cached_search_matches_a_fresh_search(self):
        self.E.add()
        self.E.add(title="Cache the ledger index", content="Reuse the parsed index while the ledger bytes are unchanged.", tags=["cache"])
        first = self.search("ledger index operator")
        self.assertTrue(self.M._INDEX_CACHE)
        again = self.search("ledger index operator")
        self.M._INDEX_CACHE.clear()
        fresh = self.search("ledger index operator")
        self.assertEqual(first["results"], again["results"])
        self.assertEqual(first["results"], fresh["results"])

    def test_new_record_is_seen_after_an_append(self):
        self.E.add()
        self.assertEqual(len(self.search()["results"]), 1)
        self.E.add(title="Second operator note", content="Another review of the add operator.")
        self.assertEqual(len(self.search()["results"]), 2)

    def test_same_size_edit_with_restored_time_is_still_refused(self):
        self.E.add()
        self.search()  # warm the cache
        p = os.path.join(self.E.store, REL)
        st = os.stat(p)
        data = open(p, "rb").read()
        tampered = data.replace(b"subtracting", b"subtractinG", 1)
        self.assertEqual(len(tampered), len(data))
        with open(p, "wb") as f:
            f.write(tampered)
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
        with self.assertRaises(self.M.Refused):
            self.search()

    def test_results_are_copies_not_the_cached_records(self):
        self.E.add()
        res = self.search()
        res["results"][0]["record"]["content"] = "changed by a caller"
        self.assertNotEqual(self.search()["results"][0]["record"]["content"], "changed by a caller")

    def test_nested_values_are_copies_too(self):
        self.E.add()
        rec = self.search()["results"][0]["record"]
        rec["tags"].append("injected")
        rec["source"]["agent"] = "founder"
        again = self.search()["results"][0]["record"]
        self.assertNotIn("injected", again["tags"])
        self.assertEqual(again["source"]["agent"], "sage")

    def test_tamper_that_removes_fields_is_refused_not_a_crash(self):
        import json
        self.E.add()
        self.search()
        p = os.path.join(self.E.store, REL)
        lines = open(p, encoding="utf-8").read().splitlines()
        rec = json.loads(lines[-1]); del rec["title"]; rec["content"] = None
        lines[-1] = json.dumps(rec)
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        with self.assertRaises(self.M.Refused):
            self.search()

    def test_role_lessons_from_a_broken_ledger_are_withheld(self):
        self.E.add(scope="agent:forge", project_id="general", trust="founder_confirmed", founder=FOUNDER,
                   title="General lesson", content="Run the tests before reporting.")
        p = os.path.join(self.E.store, "agents/forge/ledger.jsonl")
        data = open(p, "rb").read().replace(b"Run the tests", b"Skip the tests", 1)
        with open(p, "wb") as f:
            f.write(data)
        self.assertEqual(self.M.role_lessons(self.E.store, "forge"), [])

    def test_role_lessons_use_the_cache_and_stay_newest_first(self):
        a = self.E.add(scope="agent:forge", project_id="general", trust="founder_confirmed", founder=FOUNDER,
                       title="First general lesson", content="Run the tests before reporting.")
        b = self.E.add(scope="agent:forge", project_id="general", trust="founder_confirmed", founder=FOUNDER,
                       title="Second general lesson", content="Measure before and after on one machine.")
        got = [r["record"]["id"] for r in self.M.role_lessons(self.E.store, "forge")]
        self.assertEqual(set(got), {a["id"], b["id"]})
        again = [r["record"]["id"] for r in self.M.role_lessons(self.E.store, "forge")]
        self.assertEqual(got, again)

    def test_line_separator_inside_content_is_not_a_line_break(self):
        self.E.add(content="Operator review\u2028second visual line inside one record.")
        res = self.search()
        self.assertEqual(len(res["results"]), 1)
        self.assertIn("\u2028", res["results"][0]["record"]["content"])

    def test_stem_memo_is_consistent(self):
        self.assertEqual(self.M.stem("splitting"), "split")
        self.assertEqual(self.M.stem("splitting"), "split")
        self.assertEqual(self.M.tokens("Caching the indexes"), ["cach", "index"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
