## Installation and CLI update (native v1.5.1 / companion v1.4.5)

- User-local installer, guided setup and assignment, read-only memory status, manifest-driven doctor and native plugin packaging. No changes to agent protocols, model behavior or memory format.
- Five new CLI regression tests; all 335 tests and both retrieval diagnostics passed on the Linux development host. CI verifies the version-selected manifest and publishes a downloadable plugin build artifact.

## Native v1.5.6 — relevance-ranked role lessons (2027-01-01)
- Every package still carries up to 5 of the agent's own founder-confirmed, project-neutral lessons. They are now chosen by relevance to the assignment's memory query (BM25 over that role's eligible lessons, generic words ignored); lessons with no topical overlap fill the remaining slots newest first, as before. With no overlap at all, the order is exactly the old newest-first order.
- Which lessons are eligible is unchanged (trust, status, project and role filters run before ranking). Lessons that search already delivers no longer use up a pinned slot: they are removed before the cap, not after it (found by Sage's review).
- Measured on a fixed synthetic set (`tests/bench_pinning.py`, 12 lessons and 12 tasks written before the change): the intended lesson was pinned in 5/12 tasks before and 11/12 after, and pinned first in 1/12 before and 10/12 after. One call costs 0.11 ms instead of 0.07 ms. One task still misses, and one ranks a wrong lesson first.
- 369/369 tests (11 new in `tests/test_v156.py`). Manifest docs/release/noah-v1.5.6.sha256.

## Native v1.5.5 — linear-time verify (2026-12-31)
- New stress benchmark `tests/bench_capacity.py` builds synthetic stores shaped like real use: every committed record went through the inbox (proposed, curated, promotion marker) and carries `promoted_from`. It times verify, first search and library, and reports ledger size.
- The worst bottleneck was `verify`: for each promoted record it rescanned the entire inbox to check provenance, so its cost grew with the square of the store. It now indexes the inbox by seq once (the first line still wins, as before). At 10,000 records verify drops from 122.5 s to 1.1 s, and at 50,000 it finishes in 9.4 s (before the fix it had not finished after 9 minutes and was stopped; from the quadratic growth it would need about 50 minutes).
- Every check and every problem message is unchanged: `tests/test_v155.py` (9 tests) compares the new check with the old per-record scan under tampered, missing, malformed, duplicated and empty inbox references. Sage's review found no semantic difference and no weakened check.
- Found, not fixed: a ledger line with no `id` crashes verify with a KeyError instead of being reported. This was already true in v1.5.4.
- Manifest docs/release/noah-v1.5.5.sha256.

## Native v1.5.4 — cached search index (2026-12-30)
- Memory search keeps each ledger's parsed, chain-checked and tokenized index in memory, keyed by the SHA-256 of the file's exact bytes. Any change to a ledger, even one that keeps its size and modification time, forces a full re-parse and chain check. The ledgers stay the only source of truth and nothing is written to the store. `stem()` is memoized.
- Measured on synthetic stores (`tests/bench_search.py`, same Linux host, median of 3 runs): repeat searches 2.6 → 0.5 ms (100 records), 27.4 → 4.1 ms (1,000), 290.5 → 52.5 ms (10,000); first search in a process 2.7 → 2.4, 26.6 → 21.3, 272.1 → 220.7 ms. Ranked results are identical to v1.5.3 on 63 query, size and threshold combinations.
- The one-shot `memory.py search` command runs one search per process, so it gets only the first-search gain (about 19%). The router and long-running callers get the repeat-search gain.
- Sage's review found two issues, both fixed before release: results now deep-copy nested fields so callers cannot change cached records, and a ledger whose chain is broken is never indexed (search refuses it instead of crashing; role lessons from it are withheld).
- 349/349 tests (10 new). Manifest docs/release/noah-v1.5.4.sha256.

## Native v1.5.3 — memory library (2026-12-29)
- New `memory.py library` command builds an organized, read-only view of memory: `library/agents/<role>/`, `library/shared/` and `library/projects/<id>/`, each with the same shelves by kind of work (planning and scoping, building, testing and verification, research and review, reporting and writing, tools and safety, what worked, founder preferences, results and experiments, identity, curation). Each shelf holds a `lessons.md`, newest first, and each section has an `INDEX.md`.
- A lesson's shelf comes from its mistake category, or from its type and tags, and adjusts per agent: Sage's assumption lessons go to research and review, Atlas's to planning, Echo's to curation. New lessons file themselves.
- The ledgers stay the single source of truth for search, delivery and integrity checks; the library never edits them. The Command Center rebuilds it after every save. 339/339 tests (4 new). Manifest docs/release/noah-v1.5.3.sha256.

## Native v1.5.2 — automatic close-out (2026-12-23)
- Every NOAH assignment now ends with an automatic close-out. When the memory store is connected, the Command Center proposes lessons for founder approval in the same reply, or says there are none. When it is not connected, it says plainly that nothing was saved and lists the lessons that would have been proposed. Lessons are still never saved without approval.
- Lessons are filed using a map at the root of the memory store, which lists the project IDs and which folder each kind of lesson belongs in.
- Found while checking memory: two real NOAH sessions ran correctly but ended without a review, so nothing was learned from them. Skill text only; code and guard are unchanged. 335/335 tests. Manifest docs/release/noah-v1.5.2.sha256.

## Native v1.5.1 — fixes from the Sage examination (2026-12-21)
- Role lessons always delivered: every package for a role carries that role's founder-confirmed, project-neutral lessons (newest first, up to 5), whatever the search finds. In the Sage exam, search had delivered the main lesson to 1 of 3 tasks; with this change it reaches all of them. Opt out per spec with "role_lessons": false.
- Exact file list: "list_project_files": true adds the names (not contents) of files under project_root inside the untrusted context, without secret-looking or protected names. In the exam, agents without it wasted 23-28 reads guessing names and 6 of 12 runs missed evidence.
- Private containment audit: the guard's audit log adds keyed HMAC fingerprints of every directory prefix of a file target (plus one fingerprint per command or URL). hooks/audit_check.py answers "did this agent's file calls stay inside folder X?" with counts only. The log reveals no path, and the key (/tmp/noah/audit-key, mode 0600) is read-protected for agents. Shell commands remain uncheckable this way, and decisions are unchanged.
- Version labels on the hook, guard, policy and router help updated. 330 offline tests pass (10 new). Manifest docs/release/noah-v1.5.1.sha256.

## Native v1.5.0 — reconciled release (2026-12-21)

- The single native build reconciling Claude's and ChatGPT's v1.4.3 work, released from candidate v1.4.3-rc.1 with only version labels, the registry and the manifest changed. Numbered 1.5.0 because v1.4.3 had two divergent builds and v1.4.4–v1.4.5 belong to the companion.
- Brief-based memory retrieval is opt-in (`memory_from_context: true`); the default uses the objective only. Both brief rules failed the independent held-out test (recall 0.583 and 0.389 against a 0.70 bar).
- COMM-16: steps the Command Center performs itself keep a write scope and checkable acceptance criteria.
- Guard, policy, security protocol and all agent tool lists are unchanged from v1.4.2. Raw-path audit logging was not adopted (privacy); audit observability needs a separate reviewed design.
- 320/320 offline tests; manifest `docs/release/noah-v1.5.0.sha256`. Installation and live native checks pending.

## Native v1.4.3-rc.1 — reconciliation candidate (superseded by v1.5.0)

- Strict opt-in brief retrieval, COMM-16 direct coordinator step requirements; retain scoped memory fixes and unchanged guard.
- Separate candidate manifest; 320 offline tests passed, exact independent retrieval failures reproduced.
- Companion v1.4.5 unchanged in function. Pending founder source/release approval and live native checks.

## v1.4.5 maintenance — checked outcome calibration (2026-12-20)

- Ported category-aware retrieval from a private downstream application. Role-specific, operator-approved calibration lessons are eligible only when the classified brief begins with a matching category cue.
- Applied the same retrieval filter to scoped GPT/Claude exports; ordinary memory retrieval and all native plugin permissions remain unchanged.
- Added five regression tests; 317/317 companion tests and both retrieval diagnostics passed in a serial Linux run. No actual private memory store or live provider was accessed.
- The downstream application and its private data are not part of this repository. No model-weight training or live intelligence improvement is claimed.

# v1.4.5 companion — unified memory handoff

- Provider-neutral scoped export/import and supervised curation against the canonical Mac store.
- Strict receipt, trust, ownership, stale-head and replay checks.
- 15 new synthetic bridge regression tests. Native plugin v1.4.3 unchanged. Live cross-provider integration not tested.
- Public source import: fixed the bridge test runner's working-directory import failure; all 312 tests and both retrieval diagnostics passed in a serial Linux run. All 20 plugin hashes match.

# Changelog

## v1.4.3 — takeover release (offline verified; native installation pending)
- Automatic retrieval combines explicit task brief and objective, including list-form objectives.
- Direct Command Center tasks retain measurable acceptance criteria.
- Contradiction counterparts cannot bypass retrieval eligibility; known project names include agent-owned records.
- Standalone companion: local/manual model adapter, bounded coordinator, verified-outcome learning, project-owned specialist memory and repeat tracking, objective individual/team diagnostics, game-workflow starter.
- No changes to native agent tool allowlists or shell guard logic.
- Model-based evaluation and native-runtime verification remain pending.

## v1.4.2 — selective learning
- Relevance threshold for retrieval: automatic queries need 2 topical words (explicit queries 1); a fixed list of
  generic words is ignored; paths are stripped from queries; "MEMORY: none relevant" when nothing qualifies.
- CORE-9: agents say when a retrieved lesson does not fit the task and disregard it.
- Echo's prompt carries the exact memory vocabulary (kinds, types, categories, trust labels).
- Cross-ledger provenance: promoted records carry `promoted_from`; `memory.py history <id>` shows a record's path.
- Version labels corrected throughout.

## v1.4.1 — learning loop
- After-action reviews against verified outcomes (CORE-9), with mistake categories, root causes, and project and
  general lesson forms.
- Automatic memory retrieval from the task objective; category filters; repeat tracking (`memory.py categories`).
- Project-neutral lessons refuse emails, URLs, long numbers, identifier codes and confidentiality markers.
- Skill description quoted so the upload system does not rewrite it.

## v1.4.0 — NOAH
- Renamed from the Hokage Organization to **NOAH — Multi-Agent Intelligence Framework** (plugin `noah`):
  Hokage → Atlas, Advisor → Sage, Secretary → Echo, Worker → Forge. Permissions and restrictions are unchanged
  (tested rule by rule).
- Persistent memory: `memory/memory.py`, three scopes, three kinds, trust ladder, Echo curation, Command Center as
  the only writer, compare-before-write, corrections, purge and rollback.
- Router memory retrieval (`memory_query`, `--memory-store`); new core rule CORE-9; MEMORY_PROPOSALS in agent
  reports.
- Guard: legacy names are governed by NOAH policy during migration; the staged memory store is protected.
- Includes all v1.3.1 corrections.

## v1.3.1 — corrective (not released separately; folded into v1.4.0)
- Package markers are quoted even inside comments.
- Relative context paths resolve against the project root.
- Unknown complexity values are refused.
- The planner's template lists the router vocabulary, with a drift test.
- Scratch-file and wildcard rules for the engineer.
- Stale wording on the reviewer's role and on costs corrected.

## v1.3.0 — Context Router
- Deterministic context packages, mandatory core, hash-pinned protocol registry, delivery nonces and receipts,
  release-manifest verification.

## v1.2.0 / v1.2.1 — least privilege
- Per-agent tool allowlists and the PreToolUse guard; credential-name protection; unknown-role denial.

## v1.1 — Command Center
- The main session coordinates; the planner plans only; brokered messaging.

## v1.0 — commissioning

## v1.4.4 standalone companion — completion audit

- Added all-four-role full mode, full-run artifact verification and memory-reference validation.
- Added operator-authored workspace verification, explicit test-command approval, evidence-first learning and a private hash-linked outcome journal independent of lesson acceptance.
- Added separate practice and held-out assessment, frozen memory snapshots, matched neutral controls, response integrity checks, paired scoring and equal-call-count generalist/team comparison.
- Native plugin v1.4.3 remains byte-for-byte unchanged. Sixteen new regressions passed; see `COMPLETION-AUDIT.md` for the scope of the rerun and remaining live-model gates.
