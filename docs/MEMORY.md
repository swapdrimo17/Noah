# NOAH Persistent Memory

## Model

| Concept | Values |
|---|---|
| Scopes | `org` (project-neutral), `agent:<role>` (owned by a project or `general`), `project:<id>` |
| Kinds | episodic, factual, procedural |
| Types | strategy_success, approach_failed, research_finding, engineering_solution, mistake, founder_feedback, exam_result, identity |
| Trust ladder | proposed → curated → verified / founder_confirmed (or rejected) |
| Status | active, disputed, deprecated, retracted |

**Who writes.**
- Agents only propose records, through MEMORY_PROPOSALS in their reports.
- Echo curates the proposals.
- The Command Center verifies, commits and retrieves. It is the only writer of the store.

**Founder gates.**
- founder_feedback and identity records need the founder's quoted confirmation.
- Org records, and project-neutral (`general`) agent records, need founder approval to be promoted.
- Purge and rollback need founder approval.

## Storage

The store is JSON Lines, append-only. Each line is one version of one record, and the latest version of an ID
wins. Lines are SHA-256 hash-chained per ledger. The persistent store lives in a folder on the founder's computer.
The Command Center stages it into a working copy, runs `memory.py`, and commits changed ledgers back.

**Concurrency is compare-before-write:**
- every write names the ledger head it expects (`--expect-head` / `--heads`);
- the device commit refuses any file that changed since it was staged;
- on refusal, re-stage and retry, and never force.

## Safeguards (enforced by `memory.py`)

- **Unknown fields are refused,** so records cannot carry permission, authority or trust fields.
- **Text is screened.** Text that resembles a permission, authority or protocol change, a package marker, or a
  secret is refused.
- **Org and `general` records** may not contain file paths or names of known projects.
- **Retrieval excludes proposals** and anything below `curated`. Disputed records are shown with their
  counterpart. Every record is labelled with trust and status.
- **Retrieval refuses any ledger whose hash chain fails verification.**
- **Cross-project retrieval** needs the other project ID and an explicit authorization, which is recorded in the
  package manifest.
- **Corrections:** supersede, dispute and resolve, retract, purge, rollback.
  - Purge scrubs the content from every ledger and every backup in the store.
  - Rollback keeps a backup and logs a checkpoint.

## Retrieval

BM25 over title, content and tags, with light deterministic suffix stemming. Filters: project, agent role, trust
floor, status, type, kind. Small boosts for verified and founder-confirmed records. No embeddings, vector
database or network service. Benchmark: [BENCHMARKS.md](BENCHMARKS.md).

## Limits

- Boundaries are enforced by procedure and by `memory.py`. The Command Center can read every ledger.
- The hash chain detects edits but is not tamper-proof. Computer backups may retain purged text.
- "Verified" means checked once against evidence, not permanently true.

## v1.4.3 learning and query changes

Supply `task_brief` (explicit assignment content) to the native router in addition to `objective`. In native v1.5.0, automatic queries use the objective by default; only memory_from_context: true interleaves distinct words from both (300-character cap). Explicit memory_query takes precedence. The independent benchmark failed the brief-default acceptance gate. It does not search arbitrary project files to build the query. The brief is delivered as untrusted context. Contradiction links do not bypass scope, trust, status or requested filters.

The standalone `learn` command binds operator-supplied observations to hashes of the saved reports, obtains an after-action review from the responsible specialist, asks Echo to curate, and saves project-owned agent lessons as curated, not verified causal facts. Generalized proposals require explicit approval before retrieval. A stable operator-assigned mistake key tracks exact repeated categories separately from broad category recurrence. No model can set its own permissions.

Use a separate local store for the standalone runner until its synchronization with the desktop workflow is deliberately reviewed. Its local lock is not a distributed lock; do not let Claude and the local runner write the same ledger concurrently.

## Library view (v1.5.3)
`memory.py library --out <store>/library` writes an organized, read-only view of every active lesson: one folder per agent, a `shared/` folder for org lessons and founder preferences, and one folder per project. Each holds the same shelves by kind of work, so a lesson is always in a predictable place. The ledgers remain the source of truth; the library is rebuilt from them after each save and should never be edited by hand.
