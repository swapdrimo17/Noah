# NOAH

**Multi-Agent Intelligence Framework**

NOAH is an experimental Claude plugin that investigates how specialized AI agents can collaborate, retain verified experiences, and improve their performance across projects.

## Meet the agents

| Agent | Specialization | Source |
| --- | --- | --- |
| Atlas | Strategy, architecture and planning | [Agent definition](agents/atlas.md) |
| Sage | Research, reasoning and independent review | [Agent definition](agents/sage.md) |
| Echo | Memory curation and knowledge management | [Agent definition](agents/echo.md) |
| Forge | Engineering, implementation and testing | [Agent definition](agents/forge.md) |

The main session acts as Command Center, dispatching specialists according to task complexity. Atlas plans; the Command Center executes delegation. Independent review is used for higher-risk assignments.

## Architecture

```mermaid
flowchart TD
    U[User] --> C[Command Center]
    C --> R[Context Router]
    R --> A[Atlas]
    R --> S[Sage]
    R --> E[Echo]
    R --> F[Forge]
    A --> C
    S --> C
    E --> C
    F --> C
    C --> M[Verified memory ledger]
    M --> R
```

- **Least-privilege tools:** role-specific allowlists and a Python PreToolUse guard.
- **Selective context:** deterministic routing of mandatory and task-specific protocols.
- **Persistent knowledge:** local, hash-chained memory ledgers with organizational, agent and project scopes.
- **Retrieval:** BM25 with metadata filters, no required vector database or paid embedding API.
- **Continual learning:** collect evidence-backed lessons, retrieve relevant prior mistakes and evaluate whether future work improves. Behavioral improvement is a research objective, not a demonstrated result or model-weight update.

## Evaluation

| Experiment | Reported result |
| --- | --- |
| Four-agent zero-tool context, v1.1 vs v1.2.1 | 220,437 to 39,435 tokens (82.1% reduction) |
| v1.4.0 offline verification | 244/244 tests passed |
| BM25 with light stemming | Recall@5 0.951; MRR 0.946 |
| Local persistence | Synthetic records read and written across independent conversations |

These are development-report measurements, not independently replicated production benchmarks. Token counts represent reported context, not billing. Retrieval was evaluated on 40 synthetic records and 24 queries; the stemming method was assessed on that same small dataset.

## Source navigation

- [Agent definitions](agents/)
- [Memory engine](memory/memory.py)
- [Master orchestration skill](skills/noah/SKILL.md)
- [Historical security implementation and patches](history/)
- [Historical regression tests](tests/legacy/)

## Release status

**v1.4.0:** built and offline-tested; installation and runtime validation pending at the time of the development report. This repository is being populated from the release artifacts and is not yet a complete installable distribution.

## Security limitations

The shell guard is a tripwire, not a sandbox. Direct filesystem isolation is not guaranteed, and the guard has fail-open conditions. Context separation and memory integrity checks do not eliminate prompt injection or malicious modification. Memory cannot grant new permissions. Private ledgers and raw runtime logs are not published.

## Roadmap

1. Complete the public release source import and runtime verification.
2. Measure experience-based learning against a no-memory control.
3. Evaluate transfer of generalized lessons across unrelated projects.
4. Develop and assess each specialist's competencies.
5. Compare collective performance against a single-agent baseline.
