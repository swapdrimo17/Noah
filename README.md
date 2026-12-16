# NOAH

Security-aware multi-agent intelligence framework for Claude.

NOAH coordinates four specialized agents through a central orchestration session: **Atlas** (strategy), **Sage** (research), **Echo** (memory and knowledge), and **Forge** (engineering).

## Status

Experimental project. The legacy v1.3.0 plugin has been runtime-tested within a synthetic environment; v1.3.1 contains proposed corrective changes. The NOAH namespace migration and persistent memory are planned for v1.4.0 and are not yet deployed.

## Architecture

- Role-specific tool permissions and a Python PreToolUse guard.
- Deterministic selective protocol routing and context budgets.
- Centralized delegation and independent review.
- Planned local persistent memory and BM25 retrieval.

## Evaluation

The legacy four-agent zero-tool benchmark reported 220,437 context tokens in v1.1 and 39,435 in v1.2.1 (82.1% reduction). These are reported context sizes, not billing measurements. Selective protocol loading was also evaluated in controlled synthetic tasks.

## Limitations

Worker shell execution is not sandboxed. The guard has fail-open conditions; direct filesystem project isolation is not enforced. Prompt-injection tests do not establish universal resistance. Persistent memory and improvements from experience remain to be demonstrated.

Historical versions use the original Hokage Organization identifiers. The new public project and agent names do not imply that the runtime migration is already complete.
