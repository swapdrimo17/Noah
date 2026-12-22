# NOAH

**A memory-first framework for AI-assisted engineering.**

[![Version 1.5.1](https://img.shields.io/badge/version-1.5.1-276749?style=flat)](docs/CHANGELOG.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)](docs/STANDALONE.md)
[![Core verification](https://github.com/swapdrimo17/Noah/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/swapdrimo17/Noah/actions/workflows/verify.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-555?style=flat)](LICENSE)

[Get started](#try-it) · [macOS checks](https://github.com/swapdrimo17/Noah/actions/workflows/macos.yml) · [Architecture](docs/ARCHITECTURE.md) · [Experiments](docs/BENCHMARKS.md) · [Memory setup](docs/SHARED-MEMORY.md)

Most AI-assisted development sessions end with useful knowledge trapped in a conversation. Start a new session, and you often have to explain the same constraints, rediscover the same bugs, or repeat the same tests.

I'm building NOAH to explore a different approach: give specialized AI roles their own responsibilities, retain useful experience outside the model, and make improvement something we can actually measure.

NOAH is a **local-first, model-independent engineering framework**, not a language model. Today's implementation includes a native Claude plugin and a Python companion that can use a local model or manually supplied responses from ChatGPT or Claude.

---

## The four roles

| Role | Responsibility | Implementation |
| :--- | :--- | :--- |
| **Atlas** | Break down the problem, plan the work, define acceptance criteria. | [atlas.md](plugin/agents/atlas.md) |
| **Sage** | Challenge assumptions, research and independently review the proposal. | [sage.md](plugin/agents/sage.md) |
| **Echo** | Retrieve relevant experience and curate candidate lessons. | [echo.md](plugin/agents/echo.md) |
| **Forge** | Design the implementation, propose changes and tests, revise after review. | [forge.md](plugin/agents/forge.md) |

A coordinating session decides what work to delegate. The native plugin has role-specific tool allowlists; the standalone companion instead exchanges text with a selected model. It does not automatically execute generated code.

## How experience becomes useful

```text
  TASK ──► ROUTE ──► SPECIALISTS ──► REVIEW ──► PROPOSAL
                 ▲                               │
                 │                         actual verification
                 │                               │
          relevant retrieval ◄── CURATED ◄── EVIDENCE
                                   MEMORY      (pass/fail)
```

The interesting part isn't simply saving previous chats. NOAH separates proposed lessons from accepted knowledge, distinguishes project-specific experience from approved general lessons, and retrieves only relevant records. Its memory uses append-only, hash-chained JSONL ledgers with BM25 retrieval and metadata filters. There's no required vector database or paid embedding service.

- **Context routing:** deterministic selection of the protocols and prior experience relevant to a task.
- **Long-term memory:** organization, role and project scopes, record provenance, trust labels, corrections and retractions.
- **Continual learning:** record independently checked outcomes, review failure patterns, and feed curated lessons into later work.
- **Evaluation:** compare individual roles and team strategies against controls, including same-call-count comparisons.

Read [the memory design](docs/MEMORY.md) and [the security model](docs/SECURITY.md) for the implementation details and boundaries. This is learning through stored experience, not model-weight training. The latest companion maintenance also filters category-specific calibration lessons from downstream applications; see [the Guidebook](docs/GUIDEBOOK.md#learning-from-external-projects-2026-12-20).

## Try it

Requires Git and Python 3.9+. No sudo, package manager, API key or model download is required to install the CLI.

```bash
git clone https://github.com/swapdrimo17/Noah.git && cd Noah && ./install.sh
```

Follow the printed PATH instruction if needed, then:

```bash
noah doctor        # verify release files and prerequisites
noah setup         # choose manual chat, local Ollama or native Claude
noah status        # read-only local memory integrity summary
noah run           # guided standalone assignment
```

For native Claude, `noah plugin` prepares the verified uploadable plugin; installation in Claude itself is manual. The CLI does not install or download language models. Keep this checkout in place (the installer links to it). See [installation](docs/INSTALL.md) for details or run directly with `python3 -m runtime.noah --help` from the repository root.

Choose the workflow that fits how you work:

| Environment | Start here |
| --- | --- |
| ChatGPT or Claude, using existing chat access | [Scoped memory handoff](docs/SHARED-MEMORY.md) or [manual companion](docs/STANDALONE.md) |
| Local model via Ollama | [Standalone runner](docs/STANDALONE.md) |
| Native Claude plugin | [Installation and integrity verification](docs/INSTALL.md) |

For a supervised full-team run without a paid model API, edit [the example game brief](examples/game-vertical-slice.md) to match your actual assignment and run:

```bash
python3 -m runtime.noah run --manual \
  --project village-game \
  --brief examples/game-vertical-slice.md \
  --mode full \
  --store "$HOME/NOAHStandaloneMemory" \
  --out "$HOME/noah-runs/game-001"
```

Manual mode asks you to supply fresh chat responses. Review the resulting proposal, test the implementation in your real project and then record checked outcomes via the learning commands. [Game development workflow](docs/GAME-WORKFLOW.md).

### One memory, different models

v1.4.5 adds a provider-neutral bridge around a canonical local store. Export a scoped packet for one provider, complete the assignment, import its proposed lessons and explicitly review them. The next provider can retrieve approved experiences from the same store.

```bash
python3 -m runtime.bridge --help
```

The bridge does **not** require a running language model on your laptop, but completing model-based tasks still requires a model or chat session. It doesn't expose a network service. Automatic cross-provider syncing is planned, not shipped. See [the setup guide](docs/SHARED-MEMORY.md).

## Results so far

| Check | Observed result |
| --- | --- |
| Offline regression suite | 335/335 tests passed (v1.5.1 + installer) |
| Plugin source integrity | 21/21 native v1.5.1 manifest hashes matched |
| Selective context vs full protocol loading | ~64% less reported context in the historical pilot |
| BM25 + light stemming | 0.951 recall@5 on 40 synthetic records and 24 queries |
| HKF learning experiment | Both memory and control reached 25/25 hidden tests; no accuracy difference |
| Shared-memory bridge | Synthetic GPT/Claude round-trips and scope, tamper, stale-packet and replay checks |
| Outcome calibration | Five regression tests for approved, role- and category-matched lessons and provider exports |
| Live individual GPT-host pilots | Sage, Echo and Forge: memory-note and neutral-control arms tied at ceiling |
| Native Claude examinations (2026-12-21) | Sage 92%, Echo 95.5%, Forge 93% on blind-graded trap exams, zero critical failures; all near ceiling |
| Sage held-out, memory vs control | No demonstrated improvement under the pre-registered rule; the targeted lesson fixed its weakness in 3/3 runs where it was delivered vs 0/3 controls |

These measurements come from development experiments and software tests, not production workloads. The retrieval dataset was small and the stemming method was assessed on that same dataset. HKF's accuracy ceiling is an important negative result, not something to hide.

The full experiment notes, limitations and datasets/specifications available for inspection are in [benchmarks](docs/BENCHMARKS.md), [experiments/](experiments/), [the completion audit](docs/COMPLETION-AUDIT.md) and [the individual competency pilot](experiments/competency/2026-12-18-pilot.md).

## Inside the repository

| Path | What to look at |
| --- | --- |
| [plugin/](plugin/) | Native Claude plugin (v1.5.1): agents, protocols, context router, memory engine and guard |
| [runtime/](runtime/) | Standalone coordinator, learning, verification, assessment and provider bridge (v1.4.5) |
| [tests/](tests/) | Regression suites, security-guard checks and retrieval diagnostics |
| [experiments/](experiments/) | Historical research specifications and recorded results |
| [examples/](examples/) | Example task brief and verification manifests |
| [docs/](docs/) | Technical documentation and development history |
| [history/](history/) · [legacy/](legacy/) | Earlier releases and migration baselines |

The root-level `agents/`, `memory/` and `skills/` directories are preserved older snapshots; use `plugin/` and `runtime/` for current code.

## Development roadmap

- [x] Four roles, selective context routing and scoped persistent memory.
- [x] Supervised continual-learning workflow and repeat-mistake tracking.
- [x] Individual and collective evaluation harnesses.
- [x] Scoped GPT/Claude memory exchange.
- [ ] Live cross-provider handoff against a real canonical memory store.
- [ ] Practical game integration and fresh held-out model assessments.
- [ ] Optional authenticated shared-memory service.

Current status: **research preview**. Native v1.5.1 is released; each installation requires live runtime checks (agent permissions, audit entries, memory readback, rollback); the companion has offline and fixture-based verification. Live model competency, generalization and collective intelligence gains remain research questions. The native shell guard is a tripwire, not a sandbox. Don't commit private memory stores, credentials, or hidden evaluation keys.

---

Built by [Swapnanil Das](https://github.com/swapdrimo17). Licensed under [Apache 2.0](LICENSE).
