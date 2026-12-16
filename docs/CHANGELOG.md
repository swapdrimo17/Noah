# Changelog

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
