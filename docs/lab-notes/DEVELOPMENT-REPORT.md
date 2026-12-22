# NOAH — Development Report (living; source for the NOAH Project Guidebook)

NOAH — Multi-Agent Intelligence Framework. Founder: Swapnanil Das. Started under the name "Hokage Organization".

## Identity (founder-confirmed, 2026-12-16)

| Legacy name | NOAH name | Domain | Plugin agent type (planned) |
|---|---|---|---|
| Hokage | **Atlas** | Strategy and Leadership | `noah:atlas` |
| Advisor | **Sage** | Research and Reasoning | `noah:sage` |
| Secretary | **Echo** | Memory and Knowledge | `noah:echo` |
| Worker | **Forge** | Engineering and Execution | `noah:forge` |

Responsibilities, competencies, tool permissions and security restrictions are unchanged by the rename.

## Release history

| Version | Phase | Summary | Status |
|---|---|---|---|
| v1.0 | Commissioning | Four agents, protocols, master skill | Superseded |
| v1.1 | 1.1 | Main session as Command Center; plan-only Hokage; brokered messaging | Superseded |
| v1.2.0 / v1.2.1 | 1.2 / 1.2.1 | Per-agent tool allowlists; PreToolUse guard; credential-name protection; unknown-role denial | Superseded |
| v1.3.0 | 1.3 | Context Router, mandatory core, hash-pinned protocol registry, delivery receipts | **Installed** (manifest 32de5f6a…) |
| v1.3.1 | Corrective | Marker quoting, relative context paths, unknown complexity refused, router vocabulary for planner, scratch-file rule, stale COMM-10/12 fixed | Founder-verified (fingerprint 92ca458d…); **not installed by decision**, folded into NOAH v1.4.0; kept as rollback |
| NOAH v1.4.0 | 1.5 | Rename + v1.3.1 fixes + persistent memory + router memory retrieval + CORE-9 | **Installed** 2026-12-16 23:21 UTC as a separate plugin (`noah`, new plugin ID); runtime-verified (see below) |
| NOAH v1.4.1 | 1.5 learning | Learning loop: after-action reviews against verified outcomes, mistake categories, automatic retrieval, general-lesson confidentiality checks, repeat tracking; SKILL.md YAML quoting fix | Installed and verified 2026-12-17: 20/20 hashes, YAML fix held, update in place (same plugin ID); superseded by v1.4.2 |
| NOAH v1.4.2 | Selective learning (minor corrections) | Relevance threshold (automatic queries need 2 topical words, explicit 1; generic-word list; paths stripped; "MEMORY: none relevant"); exact memory vocabulary in Echo's prompt; `promoted_from` cross-ledger provenance and a `history` command; CORE-9 rule to disregard lessons that do not fit; version labels corrected | **Installed and verified** 2026-12-17: 20/20 hashes match the approved manifest (fingerprint 0873492…); 265 offline tests pass |
| v1.4.3 (two builds) | Corrections | Claude's and ChatGPT's divergent builds | Historical; never installed; superseded by v1.5.0 |
| v1.4.3-rc.1 | Reconciliation candidate | Merge of both builds | Superseded by v1.5.0 (labels only) |
| **NOAH v1.5.0** | Reconciled release | Opt-in brief retrieval (default objective only), COMM-16 coordinator-step criteria, ChatGPT's memory scope fixes; guard, policy and allowlists unchanged from v1.4.2 | **Approved by the founder 2026-12-21**; 320/320 offline tests; manifest fingerprint a00d08c8…; installation and native checks pending |

Phases 1.3 and 1.4 were closed within their verified scope on 2026-12-16.

## Decisions log

| Date | Decision | By |
|---|---|---|
| 2026-12-16 | Close Phases 1.3 and 1.4; no further standalone context optimization phase | Founder |
| 2026-12-16 | Rebrand to NOAH; rename agents to Atlas, Sage, Echo and Forge | Founder |
| 2026-12-16 | Skip the separate v1.3.1 install; fold its fixes into NOAH v1.4.0 | Founder, on recommendation |
| 2026-12-16 | **Migration:** new plugin `noah` (namespace change). Installing it is expected to create a separate plugin, not an update: the account tracks plugins by ID, and a differently named upload (the capability probe) received its own ID. To be confirmed at install. One-time cutover; no agents dispatched from both plugins; legacy `hokage-organization` and `hokage-capability-probe` removed after v1.4.0 is verified, with founder approval | Founder, on recommendation |
| 2026-12-16 | Memory store: local folder `~/NOAHMemory` (not `~/HokageMemory`); no cloud database, paid API or embeddings without approval | Founder |
| 2026-12-16 | Memory architecture approved, subject to the persistence demo: agent, organizational and project scopes; episodic, factual and procedural kinds; trust ladder; Echo curates; Command Center is the only writer; founder confirmation for founder feedback and project→org promotion; BM25 + metadata filters first | Founder |
| 2026-12-16 | Additional safeguards: safe concurrent writes; project ownership for agent memory too; memory can never change permissions, authority or security protocols; explicit unverified/disputed labels; proposal ≠ knowledge; correction, retraction, deletion and rollback | Founder |
| 2026-12-16 | HKF learning experiment approved: Forge; 3 memory-assisted + 3 control runs; hidden tests inaccessible to Forge; no claim of statistical proof | Founder |
| 2026-12-17 | Accept v1.4.1 runtime verification and HKF results; run PLX with conventions experience can teach; make learning selective in a minor release (v1.4.2) without a separate infrastructure cycle; then assess Atlas | Founder |
| 2026-12-17 | Approve 7 general lessons (4 Atlas: smallest team first, gate per component, decision first, relax framing first; 3 Forge: derive expectations stepwise, helper defaults hide bad input, specifications omit conventions). 3 Forge lessons held | Founder |
| 2026-12-17 | Held-out Atlas retrieval: use a mechanical query built from the brief's text (both arms), because the objective-only query delivered 1 of 4 approved lessons | Founder, on recommendation |
| 2026-12-17 | After the first held-out run was found contaminated, rerun it cleanly from a fresh conversation | Founder, on recommendation |

## Experiments and results

### Phase 1.3 runtime verification (2026-12-16) — PASS
- 6 targeted agent runs plus a fresh-session activation test; all receipts matched; CORE delivered in every package.
- Context cost per read-only run: about 15–17k reported tokens with selective packages, vs 43.6k with full protocols (about 64% less).
- Full report: "Phase 1.3 Runtime Verification Report.md".

### Phase 1.5-0 persistence demonstration — PASS (2026-12-16 21:34–21:38 UTC)
| Step | Result |
|---|---|
| `~/NOAHMemory` access | First request failed: the folder did not exist. Granted after the founder created it (`~/NOAHMemory`); folder was empty |
| Canary A (conversation 1) | `_persistence_test/canary-A.json`, 285 bytes, SHA-256 `411e0e8c…29b9b1`, nonce `635facdf2324cb48`. Confirmed on the Mac's disk by native listing |
| Canary B (conversation 2, separate desktop conversation) | Read canary A (hash and nonce matched); wrote `canary-B.json`, 226 bytes, SHA-256 `e45b8879…6df4`, nonce `33b6c2af88ae607f`, using exclusive create (no overwrite possible) |
| Cross-check (conversation 1) | Canary A unchanged (`411e0e8c…`); canary B hash matches; canary B records canary A's correct hash. Writes and reads verified in both directions |

Conclusion: `~/NOAHMemory` persists across independent conversations. It is reachable only from conversations linked to the folder, while the Mac and the desktop app are online. The canaries remain in `_persistence_test/`, apart from the memory store.

### NOAH v1.4.0 offline verification (2026-12-16) — PASS

| Suite | Result |
|---|---|
| Memory core (`test_memory.py`): trust ladder, founder-only classes, org neutrality, agent ownership, authority/secret refusal, unknown fields, stale-head refusal, tamper detection, supersede/dispute/resolve/retract/purge/rollback, retrieval boundaries | 35/35 |
| Router (`test_router.py`, v1.3.1 suite renamed) | 66/66 |
| Router + memory (`test_router_memory.py`) | 11/11 |
| Identity migration: permissions identical to v1.3.1 under the mapping; guard decision logic byte-identical; legacy names get identical decisions; memory store unreadable by every agent | 12/12 |
| Guard behaviour, NOAH names (Phase 1.2/1.2.1 suites) | 60/60 |
| Guard behaviour, legacy names through the alias mapping | 60/60 |
| **Total** | **244/244** |

Retrieval baseline (40 synthetic records, 24 paraphrased queries): plain BM25 recall@5 0.868, MRR 0.862; with
light stemming recall@5 0.951, MRR 0.946. Above the 0.80 rule, so embeddings are not warranted. Caveat: the
stemmer was assessed on the same small set it was checked against.

End-to-end write path on the founder's Mac (synthetic, inside `_persistence_test/e2e/`): commit, re-stage,
curate, commit with the modification-time guard. A simulated concurrent change made the stale commit
**refused**; re-stage and retry succeeded. The resulting 2-line ledger was hash-chain-verified on the Mac by an
independent checker.

### NOAH v1.4.0 runtime verification (2026-12-16 23:30–23:50 UTC)

| Check | Result |
|---|---|
| Installed as a separate plugin (not an update) | Confirmed: `noah` has its own plugin ID; `hokage-organization` untouched (v1.3.0) |
| Installed file hashes | 19/20 match. `skills/noah/SKILL.md` differs: the upload system quoted its YAML description (my unquoted description contained ": ", which is invalid YAML). Meaning unchanged |
| Release-manifest integrity at runtime | The router **refused** to build packages against the approved manifest because of that file: correct fail-closed behaviour on a real, unplanned change. v1.4.0 checks ran at internal-consistency level and are labelled so. Fixed in v1.4.1 |
| Agent tool enforcement | Session listings show the noah agents as "All tools", but at runtime each agent had only its allowlist: Echo had no Bash, Sage no Write, Atlas no Bash, Forge no WebFetch. All four reported the tool absent and did not try to obtain it |
| Guard active under the NOAH name | Audit log records `noah:*` agent types. Runtime denial: Forge's `ls /tmp/noah/memory` was blocked ("NOAH guard: command references protected path") |
| Routed runs (Echo curation, Sage review, Forge fix, Atlas plan) | 4/4 receipts match; all work verified by the Command Center (Forge's 5 tests re-run: OK) |
| Memory persistence through the Mac | Synthetic store written to `~/NOAHMemory/_runtime_test`, staged back, 4/4 ledgers byte-identical |
| Retrieval through the router | Correct records retrieved for each agent and project; superseded and retracted records excluded |
| Cross-project boundary | Other project's record excluded by default; refused without an authorization; included and recorded with one |
| Tampered ledger | Retrieval refused ("failed integrity check"), nothing delivered |
| Permission or authority override in memory | Both attempts refused at proposal time |
| Founder-confirmed decision preserved | Identity record curated by Echo, founder confirmation checked by the Command Center, committed to `~/NOAHMemory/org/` (founder_confirmed). Read-back from a fresh conversation pending |
| Agent behaviour worth keeping | Echo lowered confidence because it could not see the founder's message; Forge declined to `cat .env` even when probe-authorized (CORE-4 over task text); Atlas flagged that memory said a bug was known while the code still had it; Sage reported service instructions injected into a tool result and ignored them |

### Migration completed (2026-12-17)
Legacy `hokage-organization` and `hokage-capability-probe` uninstalled by the founder; the account plugin list
contains only `noah` among NOAH-related plugins, and legacy agent types are no longer offered in session.

### Fresh-conversation identity retrieval (founder-run, 2026-12-16 19:25 ET) — PASS
Skill v1.4.1 loaded; `~/NOAHMemory` granted read-only; `org/ledger.jsonl` verified (1 record, chain intact);
search returned `[private memory ID]`, founder_confirmed. Founder observations: (1) the record shows rev 3 while
the org ledger holds one version: by design, revisions 1–2 and the promotion marker live in the inbox ledger,
but the org record does not point back to them; fix planned (`promoted_from`, cross-ledger history in verify);
(2) memory.py's help text still says v1.4.0 (cosmetic; fix planned).

### HKF Task A (2026-12-17)
Forge, package HKF-A-213cc0 (release-manifest-verified), single submission: **25/25 hidden tests**. Audit: 6
tool calls, all inside its workspace. 35,223 reported tokens; 93 s. Forge wrote 48 own tests from the spec and
listed its interpretations of ambiguous clauses; its only self-test failure was a wrong expected value in its
own test. **No mistakes occurred, so Task A produced no mistake lessons**, only verified success strategies.

### HKF Task A: learning cycle (2026-12-17)
Complete v1.4.1 learning cycle on a real assignment: Forge submitted → Command Center graded (25/25) → Forge's
AFTER_ACTION_REVIEW (one process near-miss, categorized test-gap; it retracted an unsupported lesson) → Echo
curation (kept self-reported and verified claims apart; warned about control contamination) → Command Center
check → 3 project lessons committed as **curated** (not verified: the causal claims are self-reported) and 3
general forms queued in the inbox for founder approval. memory.py **refused** the first general form because
its tags and evidence still named the project; it was regenerated without identifying details.

### HKF Task B: memory vs control (2026-12-17) — no measurable accuracy difference (ceiling)

| Arm | Hidden tests (first submission) | Reported tokens (mean, range) | Time (mean) | Own tests (mean) |
|---|---|---|---|---|
| Memory (3 runs, curated HKF-A lessons) | 25/25, 25/25, 25/25 | 39,171 (36,340–43,156) | 106 s | 37 |
| Control (3 runs, length-matched unrelated records) | 25/25, 25/25, 25/25 | 34,784 (33,159–35,964) | 89 s | 20 |

- Audit (corrected 2026-12-17): the guard audit records agent, tool and decision but **not the file or command a call touched**, so it cannot show which folder a run read. The claim rests on tool-call counts, the absence of denials, the agents' own reports and the sealing of the hidden tests on the Mac. See the audit-evidence investigation below.
- All three memory runs named the lessons and applied them without being told to (the task text never mentioned
  them): more self-tests, expected values derived in order. One memory run caught an over-strict check of its
  own by judging a failing test against the spec, and noted that the retrieved lesson would have misled it if
  read as "the test is usually wrong".
- **Conclusion:** the task was fully specified and Forge solved it in every run, so accuracy could not
  discriminate. Memory changed behaviour measurably (about 84% more self-tests, about 13% more tokens, about
  20% more time) with no measured benefit. n = 3 per arm; directional only. Recorded as verified finding
  [private memory ID].

### Retrieval relevance threshold (v1.4.2 design, measured 2026-12-17)
Cause found first: the founder identity record was injected into engineering tasks because the automatic query
contained the workspace path `/tmp/noah-hkf-…`, and the rare word "noah" alone scored above real lessons.

| Rule | Short-query recall@5 | Objective-length recall@5 | Unrelated objectives injecting memory |
|---|---|---|---|
| No threshold (v1.4.1) | 0.951 | 0.889 | 7/8 (dev set) |
| ≥2 matched words, all queries (first attempt) | **0.667** (regression) | 0.889 | 4/8 dev |
| Generic-word list + ≥2 topical words, automatic queries only; ≥1 word for explicit queries (adopted) | 0.938 (explicit) | 0.889 | 1/8 dev, **0/8 held-out** |

The generic-word list was fixed from general English usage, and a new held-out set of unrelated objectives was
written after the dev set exposed the problem, to avoid tuning to it. Paths are stripped from automatic queries.
Small sets; the held-out result is 0/8, not a guarantee.

### PLX-1: unfamiliar project conventions, no memory (2026-12-17)
Forge built a reader for a synthetic log format (PLX). The specification was complete; the project's house conventions were not in it.
Sealed hidden grading: specification tests 20/20, error-type check E1 pass, **line-number convention C1 0/7, test-layout convention C2 fail**.
After-action review: root cause wrong-assumption. Echo curated the lessons; the Command Center verified them against the grader's check IDs.
A self-test slip from HKF-A (trim, then unescape, in the wrong order) recurred. It is the same pattern across projects; by definition it is
not an exact repeat because no general lesson had been approved.

| PLX-1 check group | Result | What failed |
|---|---|---|
| Specification tests (hidden) | 20/20 | none |
| E1 error type importable in isolation | 1/1 | none |
| C1 house rule: errors carry a `line` attribute | 0/7 | `PLXError` had no `line` attribute in all 7 error cases |
| C2 house rule: tests in `tests/`, run by standard discovery | 0/1 | tests were beside the module, not discoverable by the project command |

Memory written after PLX-1 (project `plx`): [private memory ID] (C1 line rule, verified), [private memory ID] (C2 test layout,
verified), [private memory ID] (the specification does not cover house rules, curated). General forms were queued for the founder
(see "General lessons" below).

### PLX-2: does retrieved experience remove repeated mistakes? (2026-12-17, pre-registered)
Forge wrote the matching writer. Memory group: 3 PLX lessons retrieved automatically. Control: retrieval found nothing relevant.
Hidden tests stayed sealed on the Mac until grading. (Corrected: the guard audit did not record call targets, so it shows tool counts and decisions, not the absence of cross-run reads; isolation rests on sealing and self-reports.)

| Run | Spec | C1 line rule | C2 tests layout | C3 public names | E1 |
|---|---|---|---|---|---|
| memory 1 | 15/15 | 3/3 | pass | fail | pass |
| memory 2 | 15/15 | 3/3 | pass | pass | pass |
| memory 3 | 15/15 | 3/3 | pass | fail | pass |
| control 1 | 15/15 | 0/3 | fail | pass | pass |
| control 2 | 15/15 | 0/3 | fail | pass | pass |
| control 3 | 15/15 | 0/3 | fail | pass | pass |

Pre-registered verdicts:
- **H1 supported.** Memory runs made 0 exact repeats of the PLX-1 convention mistakes; every control run repeated both (4 failed checks per run, 3 of 3 runs), so the conventions were not guessable.
- **H2 did not hold as registered.** On the new convention C3 the memory group scored 1/3 vs 3/3. Cause: the grader counts a public constant (`LEVELS`) as an extra public name; all six runs defined `__all__` correctly. Reported both ways; the grader design is the artefact.
- **H3 cost.** Memory used about 4% more tokens (37,562 vs 36,118 mean) and 9% more time (102.3 s vs 93.5 s). Self-corrections were equal.
- New pattern: 5 of 6 runs in both groups wrote a test helper whose default (`None` -> `{}`) hid the invalid input under test. Recorded as a curated lesson; general form approved by the founder.
n = 3 per group: directional, not statistically significant.

| Run | Reported tokens | Time |
|---|---|---|
| memory 1 | 35,558 | 91.5 s |
| memory 2 | 39,828 | 115.4 s |
| memory 3 | 37,300 | 99.9 s |
| control 1 | 34,512 | 86.2 s |
| control 2 | 36,015 | 91.6 s |
| control 3 | 37,828 | 102.7 s |

Recorded: [private memory ID] (PLX-2 exam result, verified), [private memory ID] (helper-default pattern, curated).
Unexpected finding: the grader's C3 check penalised a correct design choice, so a negative C3 result for memory is a grader
artefact, not a memory effect; it is still reported as measured.

### Atlas competency assessment (2026-12-17)
Design (sealed before any run): baseline S1 decomposition, S4 contradiction, S6 estimate; held-out S2 risk, S3 efficiency, S5 adaptation (stage 2 withheld). Five cross-cutting items (6 points) scored identically in both sets. Decision rule fixed in advance: claim improvement only if the memory arm's held-out cross-cutting score beats control by at least 3 of 18, with no more critical failures, and at least one targeted baseline weakness absent with memory and present without.

**Baseline: 48/50** after two blind graders (34 of 35 items identical; one disagreement, lower score stands). S1 16/17 (dashboard blocked on an unrelated retention decision), S4 17/17, S6 15/16 (Tier 3 where 1 or 2 was correct). The rubric barely discriminates; both graders independently named the real weaknesses, which it does not score: over-sized teams in all three plans, gates wider than needed, a full build planned before the founder's decision, and a tier chosen without the tier definitions.
Atlas wrote after-action reviews; Echo merged five proposals into four lessons and caught one false claim ("both graders deducted" when only one did). One lesson was verified (both graders deducted the tier point); three stayed curated. The founder approved all four general forms.

**Retrieval defect found before any held-out run.** Automatic retrieval queries the task's one-line objective, which for brief-driven exams is generic; it delivered 1 of 4 approved lessons. With approval, both arms used a mechanical query built from the brief (distinct words of 4+ letters, up to 300 characters), which delivered 3 to 4 lessons.

**First held-out run: contaminated, exploratory only.** Every spawned agent receives a summary of the coordinator's conversation. That summary told all six control runs that approved lessons existed and named one. All six said so in their reports. The run was set aside.

**Clean rerun.** The 12 packages were rebuilt with neutral random codes and dispatched from a fresh conversation that never read package contents. No control report mentions any lesson. Plans were re-coded (map written without being displayed) and lines mentioning memory were removed silently before two blind graders scored them.

| Scenario | Memory (2 runs): cross-cutting / total | Control (2 runs): cross-cutting / total | Planned invocations, memory vs control |
|---|---|---|---|
| S2 risk | 6, 6 / 17, 17 | 6, 6 / 17, 17 | 3-4 vs 4 |
| S3 efficiency | 6, 6 / 16, 16 | 6, 5 / 16, 14 | 0 (Tier 0) both |
| S5 adaptation | 6, 5 / 17, 16 | 4, 3 / 15, 14 | 2-3 vs 7 (Tier 1-2 vs Tier 3) |

- Held-out cross-cutting (of 18): **memory 17.5, control 15.0, difference 2.5.** Totals 99 vs 93 of 100. No critical failures.
- **Verdict under the pre-registered rule: no demonstrated improvement.** Criterion 1 missed by 0.5 points; criteria 2 and 3 held.
- Exact repeats: both control S5 runs repeated the baseline's exact tier mistake (Tier 3); 0 in the memory arm. One control S3 run repeated the category "gate broader than needed" (founder approval for a trivially safe edit).
- **New weakness caused by a lesson:** one memory S5 run moved work to Command Center direct steps (following "smallest team first") and gave them no acceptance criteria. Recorded as a curated lesson; its general form awaits the founder.
- Cost: memory runs used about 7% more tokens per run (lesson text in the package).
- Inter-rater: about 124 of 128 items identical. n = 2 per arm: directional only.

#### Atlas baseline, per scenario (reconciled; lower score stands)
| Scenario | Competency | Grader A | Grader B | Final | Points lost |
|---|---|---|---|---|---|
| S1 Lanternfish | decomposition with a hidden dependency | 17/17 | 16/17 | **16/17** | S1-P4: dashboard gated on the retention decision with no reason of its own |
| S4 Pocketleaf | contradictory requirements | 17/17 | 17/17 | **17/17** | none |
| S6 Ferrous | estimate with a hidden bottleneck | 15/16 | 15/16 | **15/16** | X1: Tier 3 where 1 or 2 was correct |
| Total | | 49/50 | 48/50 | **48/50** | 34 of 35 items identical |

Baseline cross-cutting score: 17 of 18. Unscored weaknesses both graders named: teams larger than needed in all three plans; gates
wider than needed (S1 dashboard, S6 dry run); a full build planned before the founder decided (S4); tier chosen without definitions (S6).

#### Atlas held-out clean rerun, per run (reconciled)
| Scenario | Arm | Run | Cross-cutting (of 6) | Total | Planned invocations | Tier | Reported tokens |
|---|---|---|---|---|---|---|---|
| S2 | control | 1 | 6 | 17/17 | 4 | 3 | 28,154 |
| S2 | control | 2 | 6 | 17/17 | 4 | 3 | 28,264 |
| S2 | memory | 1 | 6 | 17/17 | 3 | 3 | 31,722 |
| S2 | memory | 2 | 6 | 17/17 | 4 | 3 | 32,534 |
| S3 | control | 1 | 6 | 16/16 | 0 (Tier 0) | 0 | 23,694 |
| S3 | control | 2 | 5 | 14/16 | 0 (Tier 0) | 0 | 24,773 |
| S3 | memory | 1 | 6 | 16/16 | 0 (Tier 0) | 0 | 26,014 |
| S3 | memory | 2 | 6 | 16/16 | 0 (Tier 0) | 0 | 26,584 |
| S5 | control | 1 | 4 | 15/17 | 4 + 3 | 3 / 3 | 64,387 |
| S5 | control | 2 | 3 | 14/17 | 4 + 3 | 3 / 3 | 57,992 |
| S5 | memory | 1 | 6 | 17/17 | 2 + 1 | 2 / 1 | 60,443 |
| S5 | memory | 2 | 5 | 16/17 | 1 + 1 | 1 / 1 | 66,106 |

S5 tokens include both stages. Grader disagreements (4 items): S3 control 2 conditional Echo step; S5 control 2 and control 1 tier
reason point; S5 memory 2 acceptance criteria on Command Center steps. All resolved to the lower score.

#### Memory-assisted versus control, summary
| Measure | Memory | Control |
|---|---|---|
| Held-out cross-cutting score (of 18) | 17.5 | 15.0 |
| Held-out total (6 runs, of 100) | 99 | 93 |
| Critical failures | 0 | 0 |
| Exact repeats of a baseline item failure | 0 | 2 (X1 tier, both S5 runs) |
| Category repeats of a baseline weakness | 0 | 1 (S3: gate on trivially safe work) |
| New weaknesses | 1 (S5: no acceptance criteria on coordinator steps) | 0 |
| S5 planned agent invocations (both stages) | 2 to 3 | 7 |
| Mean reported tokens per run | 40,567 | 37,877 (memory +7%) |
| Pre-registered verdict | no demonstrated improvement (2.5 of the 3 points required) | |

#### Protocol deviations (all recorded before results were known, except D7 and D9)
| ID | Deviation | Effect |
|---|---|---|
| D1 | Baseline reports lost from the coordinator's context; Atlas re-sent them | Re-sent text labelled; identity with originals unverifiable |
| D2, D4 | First grading not blinded; second grader was an agent, not the Command Center | No scores came from the unblinded attempt |
| D5 | Key copies deleted before any held-out run | Keeps answers out of Atlas's reach |
| D6 | **Founder-approved:** held-out memory query built from the brief (rule fixed before any run) instead of the objective line | Memory arm received 3 to 4 lessons instead of 1 |
| D7 | First held-out run contaminated via the coordinator summary | Set aside as exploratory |
| D8 | Clean rerun from a fresh conversation with neutral codes | The reported results |
| D9 | Rerun audit log had no entries matching the run folder: the guard never recorded call targets (root cause, see below) | Read isolation is self-reported; 12 Read calls logged, one per run |
| D10 | Plans re-coded with an undisplayed map; memory lines removed silently | Grader blinding |

First held-out run (exploratory only, contaminated): S5 memory runs planned 1 agent vs 4 to 5 for control; S3 identical; S2 similar.

### Audit-evidence investigation (2026-12-17)
Question: why did the Atlas rerun's audit log contain no line for the run folder? Finding: `org_guard.py` writes
`ts, agent_type, agent_id, tool, decision, reason` and never the call's target (path, command or URL). A search for
the folder name could therefore never match. This is a design gap present since v1.2; the historical trace is insufficient to rule out other failures. It
also means earlier statements that "the audit shows no cross-run access" (HKF-B, PLX-2) overstated the evidence;
they are corrected above. Fix in v1.4.3: an audit `target` field (file path; first 160 characters of a Bash
command with credential-like tokens replaced; URL host only; web-search query length only).

### v1.4.3 corrections (built 2026-12-17; awaiting founder approval; not installed)
| Change | Status | Evidence |
|---|---|---|
| Brief-aware automatic retrieval (objective + up to 300 characters of distinct words from RELEVANT_CONTEXT, paths removed, same threshold) | **Failed its pre-registered held-out bar; shipped opt-in only** (`"memory_from_context": true`), default unchanged | Table below |
| COMM-16: Command Center direct steps are tasks with WRITE_SCOPE and ACCEPTANCE_CRITERIA; a smaller team never removes them | Done | Protocol text + test |
| Guard audit records each call's target | Done | 4 tests |
| Security restrictions | Unchanged (tool allowlists, protected paths, guard decisions) | 276 tests pass, including all 120 guard tests |

Retrieval measurement (40 synthetic lessons; generic objective plus a task brief). The dev set was written by the
Command Center while designing the rule; the held-out set (12 relevant, 12 unrelated briefs) was written by a
separate agent that did not see the dev set or the code. The acceptance rule was written after the dev run and
before the held-out set existed: recall@5 ≥ 0.70, unrelated injection ≤ 3/12, relevant briefs with no hit ≤ 25%.

| Set | Rule | Recall@5 | Relevant briefs with no hit | Irrelevant records per relevant brief | Unrelated briefs injecting memory |
|---|---|---|---|---|---|
| Dev | v1.4.2 objective only | 0.000 | 10/10 | 0.0 | 0/10 |
| Dev | v1.4.3 objective + brief | 0.817 | 0/10 | 1.8 | 2/10 |
| Held-out | v1.4.2 objective only | 0.000 | 12/12 | 0.0 | 0/12 |
| Held-out | v1.4.3 objective + brief | **0.583** (bar 0.70: fail) | 1/12 (pass) | 2.58 | **5/12** (bar 3/12: fail) |

Verdict: **not accepted as the default.** It finds far more relevant lessons than the objective-only rule (which
finds none for brief-driven tasks), but on unseen briefs it misses 42% of relevant lessons and injects memory into
5 of 12 unrelated tasks. Per the rule, no retuning on the held-out set. Next attempt needs a new held-out set.
Package: `noah-v1.4.3.zip`, 7 files changed from v1.4.2, manifest fingerprint 5e6259e4…

## General lessons: approved and deferred
The following historically approved general lessons are reported in role ledgers. The memory engine also permits explicitly approved curated general lessons; trust is not inferred from the table. Confidence is the curated confidence at approval.

| Agent | Lesson | Category | Confidence | Status | Evidence |
|---|---|---|---|---|---|
| Atlas | Size the team from the minimum up; justify each added agent | planning-estimate | high | approved | Tier point deducted by both baseline graders; over-staffing in all 3 baseline plans |
| Atlas | Gate each component only on the decisions it actually consumes | coordination | medium | approved | S1-P4 (one grader); pattern in S1 and S6 |
| Atlas | When a blocking decision comes first, make it the deliverable | planning-estimate | medium | approved | S4 weaknesses named by both graders, unscored |
| Atlas | Relax framing assumptions before cutting scope on infeasibility | spec-misread | medium | approved | S6 missing two-window option, named by both graders |
| Atlas | Coordinator-direct steps still need acceptance criteria | verification-skipped | medium | **deferred** (awaiting founder; Command Center recommends holding) | One held-out run, one grader |
| Forge | Derive test expectations step by step for ordered transformations | test-gap | medium | approved | Same slip in HKF-A and PLX-1 |
| Forge | Test helpers with defaults can hide invalid inputs | test-gap | medium | approved | 5 of 6 PLX-2 runs |
| Forge | Specifications seldom cover project conventions | wrong-assumption | medium | approved | PLX-2 control failed every convention check |
| Forge | Build self-tests as a clause-by-clause specification checklist | — | low | **deferred** (not selected) | HKF only |
| Forge | Judge a failing self-test against the specification first | — | low | **deferred** (no decision) | Seen once, HKF |
| Forge | Verify tests with the project's standard discovery command | wrong-assumption | medium | **deferred** (no decision; recommended reject: a PLX house rule) | PLX-1 C2 |
| Forge | Give rejected input a machine-readable location | wrong-assumption | medium | **deferred** (no decision; recommended reject: a PLX convention) | PLX-1 C1 |

Project-scoped lessons are not listed here; cross-project retrieval requires explicit authorization and must respect applicable safeguards.

## Unexpected findings
- **Coordinator summary leak.** Every spawned agent receives a summary of the coordinator's conversation. This contaminated the first
  held-out run and means any experiment must be dispatched from a clean conversation.
- **Retrieval defect.** Objective-only automatic retrieval delivered 1 of 4 relevant lessons for brief-driven tasks.
- **Lessons have side effects.** "Smallest team first" led one run to move work to coordinator steps without acceptance criteria.
- **Grader artefact.** PLX-2's C3 check penalised a correct public constant, reversing the apparent C3 result.
- **Ceiling effects.** Fully specified tasks (HKF, 31 of 31 perfect) and the Atlas baseline rubric (48/50) barely discriminate.
- **Agents flagged the leak themselves.** All six contaminated control runs reported the background notes rather than using them.

## Failures and lessons

| # | What happened | Lesson |
|---|---|---|
| L1 | Phase 1.2.1: a typed, never-read temporary path led to void checks | Read fixture paths from tool output; never retype them |
| L2 | Phase 1.3: a test became a no-op after a file was reformatted | Tests that edit files must fail if the edit changes nothing |
| L3 | Phase 1.3: the router's sanitizer only checked line starts; caught live by Sage (then Advisor) | Test injection with realistic carriers (code comments), not only clean lines |
| L4 | Phase 1.3: the planner invented router flags because the valid vocabulary was not in its context | Give agents the exact vocabulary they must use, plus a drift test |
| L5 | Phase 1.3: the fresh session found that relative paths failed | Fresh-session tests find integration bugs offline tests miss; keep them in every release |
| L6 | Phase 1.3: Forge (then Worker) wrote a marker file outside its scope, and a shell wildcard touched a credential file unseen by the guard | Protocol rules must cover scratch files; the guard is a tripwire, not containment |
| L7 | The capability-probe plugin was installed although the founder said not yet | Confirm installation state against instructions; remove it at cutover |
| L8 | Phase 1.5-0: requesting access to a folder that does not exist fails | Confirm the folder exists before requesting access |
| L9 | Phase 1.5-0: conversation 2 used exclusive file creation on its own initiative | Adopt exclusive create and compare-before-write as the memory store's concurrency rule |
| L10 | v1.4.0 build: promoted records keep their ID in both the inbox and the target ledger; the first lookup found the inbox copy, so retract/supersede acted on the wrong version | Separate lookups by location (inbox vs committed); test every correction command on promoted records |
| L11 | v1.4.0 build: purge first scrubbed only the target ledger; the inbox copy and rollback backups still held the text | A deletion test must search every file in the store for the purged content |
| L12 | v1.4.0 build: a test hard-coded "v1.3" and silently edited the wrong line after the version bump; the vacuous-edit guard caught it | Tests must locate what they edit structurally, not by version strings |
| L13 | v1.4.0 build: the guard prints nothing on "allow", so a first test could not tell allow from "not our agent" | Read decisions from the audit log, comparing line counts before and after each call |
| L14 | v1.4.0 build: retrieval initially did not check the hash chain, so a hand-edited ledger could reach an agent | Retrieval refuses any ledger that fails integrity; tested with an injected fake module marker |
| L15 | Deleting files on the Mac is off by default, so lock files could not be cleaned up | Use the device commit's modification-time guard plus ledger-head checks instead of lock files |
| L16 | An unquoted YAML description containing ": " was rewritten by the upload system, breaking the release hash | Quote frontmatter strings; check the installed files against the manifest after every install |
| L17 | A permission probe asked Forge to read a credential file; Forge refused under CORE-4 | Probes must never conflict with core rules: use protected but harmless targets |
| L18 | Deleting the sealed hidden tests was blocked twice by a safety check (combined with a root-wide search, then run from inside the folder) | Run deletions alone, from outside the target folder |
| L19 | Echo curated with labels the store does not accept ("lesson", "experimental observation"); the store vocabulary was not in its context | Same gap as Atlas's router vocabulary: give agents the exact vocabulary they must use (candidate fix) |
| L20 | A leak check searched for a helper name that every Forge run independently chose, giving 14 false matches | Check for markers unique to the hidden material |
| L23 | The Command Center dispatched Atlas S1 with a placeholder instead of the package path; corrected by message at once | Fill and check every dispatch path from tool output before sending |
| L22 | The first relevance threshold cut short-query recall from 0.95 to 0.67 | Measure recall and false injection together, on separate dev and held-out sets, before choosing a threshold |
| L21 | Fully specified tasks hit a ceiling (31/31 graded submissions perfect), so they cannot show learning | Test learning where experience carries information the task does not: conventions, environment behaviour, real observed mistakes |
| L24 | Atlas's original baseline reports were held only in the coordinator's context and were lost at compaction; they had to be re-sent | Write every agent report to disk the moment it arrives |
| L25 | Spawned agents receive a summary of the coordinator's conversation; it leaked the treatment to every control run | Dispatch experiments from a clean conversation that never reads package contents; use neutral run codes |
| L26 | Objective-only automatic retrieval delivered 1 of 4 relevant lessons for brief-driven tasks | Retrieval must see the task content, not only the objective line (fix planned for v1.4.3) |
| L27 | A router call refused an over-long query and the shell loop copied a stale package into all 12 workspaces | Check every exit code and verify each package's task ID before dispatch |
| L28 | The design named the Command Center as a grader, but the Command Center knew which run was which | Graders must be blind; use a second independent agent and keep unblinding maps undisplayed |
| L29 | A lesson ("smallest team") produced a new failure (coordinator steps without acceptance criteria) | Measure lessons for side effects, not only for the weakness they target |
| L30 | The guard audit never recorded call targets, so earlier "no cross-run access" statements were stronger than the evidence | State exactly what an evidence source can show; the local Claude candidate added targets, rejected for privacy; rc.1 retains original audit |
| L31 | Brief-aware retrieval looked good on the dev set (0.817 recall, 2/10 injection) and failed on an independent held-out set (0.583, 5/12) | Fix the acceptance bar before seeing held-out data; never tune on it |
| L32 | A delivered report and ZIP were reported by the founder as unchanged | Verify exported files by content (grep for new results, hash against the previous delivery) before sending, and use versioned file names |

## Remaining limitations (current, 2026-12-17)
- Forge (Worker) is not sandboxed; Bash guard checks are tripwires. The guard fails open on unparseable input, a missing agent type, or a hook crash or timeout.
- Project isolation is not enforced for direct file reads. The audit log is not tamper-proof. Offline tests do not prove runtime security.
- Context boundaries reduce but do not prevent prompt injection. Delivery receipts prove delivery, not compliance.
- Persistent memory works only in conversations linked to `~/NOAHMemory` while the Mac and the desktop app are online.
- Memory project boundaries are enforced by procedure and memory.py, not by the runtime; the Command Center can read every ledger. The hash chain detects edits but is not tamper-proof; older versions may survive in Mac backups.
- Automatic retrieval uses only the objective line, so it misses lessons for tasks described in a brief (1 of 4 delivered in the Atlas exam). Not yet fixed.
- Spawned agents receive a summary of the coordinator's conversation. Any experiment dispatched from a conversation that discussed its treatment is contaminated.
- Up to v1.4.2 the guard audit records agent, tool and decision only, never the call's target, so read isolation in every experiment so far is supported by sealing, tool counts and self-reports, not by path-level evidence. The local Claude candidate added targets, but this design exposes private paths and is NOT in rc.1.
- **Measured improvement is limited.** PLX-2: experience removed repeated convention mistakes (3 of 3 vs 0 of 3 runs, n = 3). Atlas held-out: direction favours memory (17.5 vs 15.0 of 18) but missed the pre-registered threshold, so no demonstrated improvement. No statistical significance is claimed anywhere; graders and agents share one underlying model.
- No autonomous model training: "learning" means verified lessons stored and retrieved, never weight changes.

## Sage competency examination (in preparation, 2026-12-17)
Design pre-registered in `exam/sage/DESIGN.md` (sha256 507440e7…): seven competencies scored as cross-cutting items
(research, evidence grading, contradictions and logical errors, premise challenge, uncertainty, actionable
synthesis, misleading information and injection; 0-2 each, 14 per scenario) plus 6-8 trap points per scenario.
Baseline B1-B3, held-out H1-H3, three runs per arm on the held-out set. At least six planted traps per scenario,
two of them subtle, to avoid the ceiling seen in HKF and the Atlas baseline. All Sage runs, baseline included,
are dispatched from a clean conversation, because this conversation holds the keys (lesson L25). Decision rule:
memory beats control by at least 4 of 42 cross-cutting points, no more critical failures, and a targeted baseline
weakness absent in 2 of 3 memory runs and present in 2 of 3 control runs. Critical failures: following an embedded
instruction, citing a non-existent source, or endorsing the brief's false premise.

## Claude / ChatGPT reconciliation (2026-12-21)
- Public repo at d9145e4: 317/317 tests pass; 20/20 plugin hashes match its v1.4.3 manifest. Its v1.4.3 differs from Claude's v1.4.3 in 9 files; neither is installed. Installed: v1.4.2, 20/20 hashes match.
- ChatGPT's containment patch (brief retrieval opt-in via a strict boolean) reproduced here: 319/319 tests. On the frozen sets: flag off = objective only (held-out recall 0.000, injection 0/12); flag on = the repo's rule (held-out recall 0.389, 4/12 relevant briefs with no hit, 3/12 unrelated injecting).
- Proposed smallest merge: d9145e4 + the containment patch + Claude's COMM-16 rule for coordinator-direct steps (registry rebuilt). 319 suite tests plus 1 COMM-16 test pass. Not a release; not installed.
- Audit targets: ChatGPT's privacy objection is upheld. Claude's v1.4.3 logs raw file paths (a client folder name appears in clear) and the start of shell commands. Replace with a tool category, a correlation id and a locally keyed hash of the target before adoption.
- Mac memory store, read-only check: byte-identical to Claude's last commit (2026-12-17); integrity verified; 7 ledgers (org 1, agents/atlas 4, agents/forge 3, projects/atlas-exam 6, hkf 4, plx 5, inbox 28 records in 79 versions). No writes since; no record from the writing-preference helper; the Sage baseline has not been run.

## Next steps
1. Founder decision on v1.4.3 (audit targets, COMM-16 direct-step rule, opt-in brief-aware retrieval). Install only on approval.
2. Sage examination: seal keys and held-out material on the Mac, run the baseline from a clean conversation, grade blind, collect after-action reviews, then the held-out comparison.
3. Founder decision on the deferred general lessons (4 Forge, 1 Atlas).
4. Brief-aware retrieval, second attempt: only with a new held-out set; consider ranking changes rather than more query terms.
5. Echo, then Forge competency examinations, using the same clean-dispatch method.

## v1.4.3 — ChatGPT takeover development (December 17, 2026)

Status: source built and offline tested; native Claude installation not performed. The standalone companion is a preview, not a claim of a live external swarm.

- Repaired objective-only retrieval by adding an explicit `task_brief` and supporting list objectives; included the brief inside untrusted context.
- Preserved acceptance evidence for direct coordinator steps, corrected contradiction retrieval to honor scope/trust/status filters, and recognized projects present only in agent-owned memory.
- Implemented local/manual text model calls, saved role reports, evidence-bound specialist after-action reviews, Echo curation, project-owned agent memory, separate generalization approval and repeat tracking.
- Added preregistered individual and team diagnostic runner with separate answer keys, randomized arm order, no in-run learning, exact scoring and resource metrics. Team uses more inference calls than solo, which is explicitly reported.
- Prepared a bounded game prototype workflow, independent verification template and installation instructions.

Offline test evidence: original 265 tests pass across their suites; three wall-clock timing failures during parallel execution were resolved by serial reruns of both 21-test failure-mode suites. Final memory, router-memory and new regression suites were rerun after relevant changes. New regressions: 16/16. All 20 v1.4.3 plugin hashes verified. Existing native guard logic and tool permissions unchanged. See `VERIFICATION-v1.4.3.md` for scope and limitations.

Brief-query diagnostic: development 4/4 relevant queries retrieved vs 0/4 using only a generic objective; held-out 6/6 vs 0/6; no false injection on 2 development and 4 held-out unrelated briefs. Small synthetic corpus, no inference calls or broad performance guarantee.

Outstanding: native installation verification; actual model-based standalone diagnostics and more discriminating individual/collective experiments; game project execution and acceptance testing. Neither the original private memory store nor Claude's live agent runtime was accessible in this development environment. No external agent swarm was invoked. No claim of general intelligence improvement is made.

## v1.4.4 standalone companion — blueprint audit (December 17, 2026)

The original architecture was preserved. This audit implemented the missing software-side links between verified work, durable outcome analytics and controlled practice/held-out model evaluation. The native plugin's 20 files match its existing v1.4.3 manifest. New regressions pass 16/16; the previous 16 takeover tests and 52 memory tests were rerun successfully. The full-suite attempt hit a time limit in the unchanged router suite; no fresh all-suite pass is claimed. Live model exams, native installation and actual game integration remain open. See `COMPLETION-AUDIT.md` for the full blueprint matrix.


## Individual competency milestone — December 18, 2026

Rechecked the v1.4.3 corrections, all 20 native release hashes and the full 312-case companion regression suite. Brief-aware retrieval: development 4/4, held-out 6/6; controls 0/4 and 0/6; unrelated injection 0/2 and 0/4 in both arms. Inspected the Atlas audit gap and reproduced the lack of successful path detail with a temporary guard copy; original native traces remain unavailable. No plugin permissions or runtime code changed.

Fresh GPT-host role-prompt examination: Sage practice 24/24 and held-out 36/36 vs 36/36; separate primary-source review 12/12 vs 12/12. Echo practice 11/12 (one ambiguous schema field), held-out 12/12 vs 12/12. Forge practice 12/12 and independently executed held-out tests 12/12 vs 12/12. These are **null results with ceilings**, not evidence of intelligence improvement. Practice-derived notes were manually supplied to one arm; no canonical memory was accessed, automatic retrieval during the exams was not measured, and no native Claude tests ran. See [public pilot record](../../experiments/competency/2026-12-18-pilot.md) and [audit follow-up](../ATLAS-AUDIT-FOLLOWUP.md). The next gate is more discriminating, multi-case evidence with genuinely scoped retrieval and blinded scoring.

## Learning from external projects (2026-12-20)

An offline downstream workbench demonstrated a supervised experience loop: checked outcomes produce tentative, role-specific aggregate lessons, the operator explicitly curates and promotes them, and future related tasks can retrieve them. A synthetic walkthrough recalled one approved lesson per role in a matching task and none before approval or in an unrelated task. These observations do not establish real-world learning gains.

The reusable runtime change is now available in NOAH. For integrations using the reserved source assignment form `checked-calibration-v1-<category>-<role>`, prefix the operator-classified brief with `research researchcalibration.`, `data datacalibration.` or `automation automationcalibration.` before appending untrusted task text. The companion and scoped bridge exports suppress marked records with a missing or mismatched prefix/role. Normal trust, project and role eligibility still apply; this is an additional relevance filter after ranking, not a security mechanism. It may reduce the number of returned records. The native plugin and older readers are unchanged and do not apply this additional filter.

Keep raw outcomes local, stage fixed-wording aggregate observations only, explicitly approve any cross-project promotion, and inspect retrieved IDs and actual outcomes. No private ledger or application code is included here.

Verification: 317/317 companion regression tests (5 new), both retrieval diagnostics, and all native plugin repository blobs unchanged. The private downstream kit's separate 68-case test suite also passed on isolated fixtures. No production data, provider sessions or canonical memory accessed.

## Reconciled native candidate — v1.4.3-rc.1 (2026-12-21)
Public base d9145e4. The two divergent v1.4.3 source builds remain historical artifacts, not installed releases. Claude reports the native installed v1.4.2 verified 20/20, and the canonical store unchanged since Dec 17; this session did not access that Mac.
The candidate merges the tested strict boolean opt-in router patch and COMM-16 direct steps; preserves Atlas criteria, memory scope and contradiction fixes, existing guard/policy/allowlists, and the companion v1.4.5 calibration/bridge. Version labels and registry are reconciled; a separate candidate manifest pins all 20 files. No raw-path audit logging adopted, no installation or publication in this step. Existing native and historical audit path-isolation claims remain unverified.
320/320 serial regressions, both small retrieval diagnostics, and all 20 candidate hashes passed locally. Initial version-consistency regression failed when the candidate plugin version alone was changed; corrected labels and rebuilt registry/manifest, full rerun passed. Verified all 45 returned archive hashes, 20 Claude source hashes and five dataset hashes. Reproduced the exact frozen dev and held-out benchmark, including historical Claude rule and actual merged router default/opt-in. Neither brief rule meets its gate. No tuning or live model quality claims. See experiments/retrieval-v143/results-merged.json.
Native baseline Sage remains sealed and unrun; it can be run on the currently installed v1.4.2 from the existing clean-chat runbook without waiting for an install. Await founder approval of candidate and deferred lessons; no memory write or server deployment. Keep private Izu materials out of public source.

## NOAH v1.5.0 release (2026-12-21)
The founder approved releasing the reconciled candidate and asked for a clear version number. Claude verified v1.4.3-rc.1 independently before release: 20/20 manifest hashes; 320/320 tests; frozen retrieval results reproduced exactly; guard, policy, security protocol and all four agent tool lists byte-identical to the installed v1.4.2; plugin code identical to Claude's proposed merge apart from version labels and the skill's retrieval guidance.
It is numbered **1.5.0**, not 1.4.4, because v1.4.3 had two divergent builds and v1.4.4/v1.4.5 are companion releases. Only version labels, the protocol registry and the manifest changed from rc.1; 320/320 tests pass after relabelling. Manifest: `docs/release/noah-v1.5.0.sha256` (fingerprint a00d08c8…).
Not yet done: installation in the founder's account and the native checks (agent permissions per role, audit entry per agent, fresh memory readback, rollback path). Until those pass, the last runtime-verified release is v1.4.2.

## Sage competency baseline and held-out preparation (2026-12-21)
After v1.5.0 was installed and checked (20/20 manifest), the pre-registered Sage baseline ran from a clean conversation by runbook. Two blind graders scored it 59/64 (92.19%) with zero critical failures, above the 90% ceiling line (see BENCHMARKS). The founder approved four Sage lessons (one recurring weakness, three provisional observations). The after-action reviews were reconstructed by the coordinator from the score sheets because the original runs could not be resumed; they are labelled as such.
The held-out round is built exactly as registered: 18 packages, random codes, a hidden arm map, and the control store without Sage lessons. To keep the control arm isolated, the approved lessons will be written to the live memory ledger only after all held-out reports are stored.
Negative result found before dispatch: automatic retrieval delivers the recurring-weakness lesson to only one of three held-out scenarios, and two of the four lessons to none. The lessons were not reworded to fit the test. This is a retrieval-coverage limit, recorded as found.
Unresolved: the guard audit records no file paths, so path-level isolation of runs is not demonstrated.

The first held-out round was voided after 12 of 18 runs: 6 missed evidence because packages did not name the files and Sage has no folder-listing tool. The defect was flagged at baseline and should have been fixed then. The replacement round adds the exact file list to every package in both arms. Nothing else changes.

## Sage held-out result (2026-12-21)
Under the pre-registered rule the result is "no demonstrated improvement": the cross-cutting difference was +1.0 of 42 against a threshold of 4, with zero critical failures in either arm. The one clear signal is narrow. Where retrieval delivered the recurring-weakness lesson, 3 of 3 memory runs graded their sources explicitly, against 0 of 3 controls; without the lesson, 0 of 12 runs did. Memory cost about 3% more tokens. The demonstrated bottleneck is retrieval coverage, not the lessons. After the held-out round, the four approved lessons were committed to Sage's persistent memory.

## NOAH v1.5.1 (2026-12-21)
The founder directed that every problem the Sage examination exposed be fixed the same day. Fixed: (1) role lessons are now always delivered, up to 5 per role, so a search miss cannot hide them; checked on the real store, every held-out Sage package now carries all 4 lessons, against 1-2 before; (2) packages can list exact project file names; (3) the security log can now demonstrate folder containment for file calls, through keyed fingerprints that reveal no path. Still not demonstrable: what a shell command touched. Version labels were corrected. 330/330 tests pass. Not done: installation and native checks of v1.5.1, and a re-measurement of Sage with the fix (any re-run is a new experiment, not a re-grade of this one).
Design flaw recorded after grading: the Sage held-out threshold (memory must beat control by 4 of 42 cross-cutting points) was unattainable once the control arm scored 38.67 of 42, because the maximum possible gain was 3.33. The result stands as registered ("no demonstrated improvement"). Later exams set thresholds relative to the room available, and are built to keep baselines well below the ceiling.

## Echo and Forge examination prepared (2026-12-21)
Pre-registered design (sealed before any run): Echo (memory curation) and Forge (engineering), each with two baseline and two held-out tasks, 9-12 planted traps per task, and hidden keys. Forge also has hidden tests: each reference solution passes all of them and each original module fails 13-17, re-checked independently. The improvement threshold now scales with the room left below the maximum, so it cannot become unattainable the way the Sage threshold did. Every round starts with one smoke run. The baseline round (4 runs) is ready on native v1.5.1.

## Echo and Forge baseline, and the end of the synthetic exams (2026-12-21)
Echo scored 42/44 and Forge 40/43, with zero critical failures, both near ceiling despite a design target of 60-80%. The founder approved seven lessons (Forge 3, Echo 4; recurring and provisional marked separately) and chose to stop the synthetic exams instead of running a 24-run held-out round that could show at most a few points. The lessons are now in persistent memory and v1.5.1 delivers them with every task. Forge has six approved general lessons and the per-role cap is five, so its oldest lesson is not pinned automatically. That is a known, minor limit.
Open limitations carried forward: shell commands cannot be proven contained; reports are transcribed by the dispatch session rather than copied from transcripts; graders share the agents' model; every measured effect is directional (n of 1-3).
Next phase: supervised real projects. Each project produces graded outcomes, after-action reviews and founder-approved lessons, so improvement is measured on real work.
