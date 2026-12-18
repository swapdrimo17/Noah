# v1.4.3 verification record

Date: 2026-12-17. Source baseline: founder-supplied NOAH-repo-source_1.zip. This record covers offline software checks, not a model competency assessment or a native installation.

- Memory 52/52; Router 66/66; Router-memory 15/15; Identity migration 12/12; current and legacy guard behavior 39/39 each; guard failure modes 21/21 each after serial rerun; new regressions 16/16. Total 281 distinct test cases passed across runs. Three wall-clock timing assertions failed in the initial parallel run; serial reruns resolved them. No test thresholds were relaxed.
- Final memory, router-memory and takeover suites were rerun after the relevant memory changes. Native agent permissions and guard logic were not altered.
- Existing retrieval evaluation: explicit recall@5 0.938, precision@5 0.59, MRR 0.969; automatic objective recall@5 0.889, unrelated injection 1/8 development and 0/8 held-out. Small inherited synthetic benchmark.
- Brief retrieval diagnostic: 4/4 development and 6/6 held-out positive cases retrieved versus 0/4 and 0/6 for generic objective alone. Zero false injections on two development and four held-out negative cases.
- Plugin manifest generated and independently checked: all 20 entries match. ZIP archive integrity checked at packaging.
- Local/standalone model calls were tested using a deterministic fixture backend, not an AI model. No local model was installed in this environment. No external native agents were available for dispatch. No new live intelligence score, game execution, or real-project learning improvement is claimed.
- The old private memory store is not shipped; the standalone workflow starts with a new separate store. Use a real model, verify the game changes and supply observations to the learner before relying on it.
