"""NOAH v1.5.5 regressions: linear-time provenance check in verify. Synthetic data, temporary directories only."""
import os, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bench_capacity as B  # noqa: E402

M = B.M
PROJ = "projects/bench/ledger.jsonl"


def reference_provenance(store):
    """The v1.5.4 per-record inbox scan, kept here as the behaviour the fast check must match."""
    inbox = M.read_lines(store, "inbox/ledger.jsonl") if "inbox/ledger.jsonl" in M.all_ledgers(store) else None
    out = {}
    for rel in M.all_ledgers(store):
        probs = []
        for rid, rec in M.latest(M.read_lines(store, rel)).items():
            if not rel.startswith("inbox") and rec.get("promoted_from") and inbox is not None:
                src, _, seq = rec["promoted_from"].partition("#")
                hit = [v for v in inbox if str(v.get("seq")) == seq] if src == "inbox/ledger.jsonl" else []
                if not hit or hit[0].get("id") != rid:
                    probs.append(f"{rid}: promoted_from {rec['promoted_from']} not found in the inbox history")
        out[rel] = probs
    return out


def provenance_problems(rep):
    return {rel: [p for p in v["problems"] if "promoted_from" in p] for rel, v in rep["ledgers"].items()}


class LinearVerify(unittest.TestCase):
    def setUp(self):
        self.st = tempfile.mkdtemp(prefix="noah-v155-")
        B.build(self.st, 60)

    def tearDown(self):
        shutil.rmtree(self.st, ignore_errors=True)

    def tamper(self, rel, fn, rechain=True):
        lines = M.read_lines(self.st, rel)
        fn(lines)
        if rechain:
            recs = [{k: v for k, v in r.items() if k not in ("seq", "prev_hash", "hash")} for r in lines]
            with open(os.path.join(self.st, rel), "w", encoding="utf-8") as f:
                f.write("\n".join(B._chain(recs)) + "\n")
        else:  # raw write: keep the forged fields exactly as set
            with open(os.path.join(self.st, rel), "w", encoding="utf-8") as f:
                f.write("\n".join(M.canon(r) for r in lines) + "\n")

    def check_same(self):
        rep = M.cmd_verify(self.st)
        self.assertEqual(provenance_problems(rep), reference_provenance(self.st))
        return rep

    def test_clean_synthetic_store_verifies(self):
        rep = self.check_same()
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["ledgers"][PROJ]["records"], 36)

    def test_missing_seq_is_reported(self):
        self.tamper(PROJ, lambda ls: ls[0].update(promoted_from="inbox/ledger.jsonl#99999"))
        rep = self.check_same()
        self.assertFalse(rep["ok"])
        self.assertTrue(any("not found in the inbox history" in p for p in rep["ledgers"][PROJ]["problems"]))

    def test_seq_of_another_record_is_reported(self):
        self.tamper(PROJ, lambda ls: ls[0].update(promoted_from="inbox/ledger.jsonl#2"))  # seq 2 is a different id
        rep = self.check_same()
        self.assertEqual(len(provenance_problems(rep)[PROJ]), 1)

    def test_source_other_than_inbox_is_reported(self):
        seq = M.read_lines(self.st, PROJ)[0]["promoted_from"].split("#")[1]
        self.tamper(PROJ, lambda ls: ls[0].update(promoted_from=f"org/ledger.jsonl#{seq}"))
        self.assertEqual(len(provenance_problems(self.check_same())[PROJ]), 1)

    def test_malformed_reference_is_reported(self):
        self.tamper(PROJ, lambda ls: ls[0].update(promoted_from="inbox/ledger.jsonl"))
        self.assertEqual(len(provenance_problems(self.check_same())[PROJ]), 1)

    def test_duplicate_inbox_seq_uses_first_line_like_before(self):
        # A forged inbox with a repeated seq breaks the chain (reported) and the first line still decides provenance.
        def dup(ls):
            ls[3]["seq"] = 2
        self.tamper("inbox/ledger.jsonl", dup, rechain=False)
        rep = self.check_same()
        self.assertFalse(rep["ok"])
        self.assertTrue(rep["ledgers"]["inbox/ledger.jsonl"]["problems"])

    def test_none_reference_is_reported(self):
        self.tamper(PROJ, lambda ls: ls[0].update(promoted_from="inbox/ledger.jsonl#None"))
        self.assertEqual(len(provenance_problems(self.check_same())[PROJ]), 1)

    def test_empty_inbox_file_flags_every_promoted_record(self):
        open(os.path.join(self.st, "inbox", "ledger.jsonl"), "w").close()
        rep = self.check_same()
        self.assertEqual(len(provenance_problems(rep)[PROJ]), 36)

    def test_no_inbox_skips_provenance(self):
        os.rename(os.path.join(self.st, "inbox", "ledger.jsonl"), os.path.join(self.st, "inbox-moved.jsonl"))
        rep = self.check_same()
        self.assertTrue(rep["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
