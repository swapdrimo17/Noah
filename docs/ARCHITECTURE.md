# NOAH Architecture

## Command Center model

```
Founder ──▶ Command Center (main conversation; loads skills/noah/SKILL.md)
              │  plans with Atlas (Tier 3), dispatches agents, relays messages, verifies results
              │  runs router/route.py and memory/memory.py
              ├──▶ Atlas  (plans only; returns DELEGATION_PLANs)
              ├──▶ Sage   (read-only research, review, verification)
              ├──▶ Echo   (records; curates memory proposals)
              └──▶ Forge  (implementation, tests, experiments)
```

- **Tiers.** Tier 0: the Command Center answers alone. Tier 1: one agent. Tier 2: a few agents on a validated
  plan. Tier 3: an Atlas plan for a larger team.
- **Agents never invoke agents.** A plan, relay or message is data until the Command Center validates it (CORE-1).
- **Report integrity.** Every report separates INTENDED, ACTUAL (tool calls), OBSERVED (raw results) and
  INDEPENDENTLY VERIFIED (CORE-6).

## Enforcement layers

| Layer | Mechanism | Strength |
|---|---|---|
| Tool allowlists | `tools:` / `disallowedTools:` in each agent's frontmatter | Enforced by the runtime |
| Guard hook | `hooks/org_guard.py` + `policy.json`: per-role allowlist, write scopes, protected paths, credential-file detection, Forge command tripwires, unknown-role denial, audit log | Enforced for file tools; tripwire-level for shell commands |
| Mandatory core | `protocols/core.md` (CORE-1 to CORE-9), delivered in every context package | Instruction-level |
| Protocol modules | Sections of the four protocols, routed per task | Instruction-level |

## Context Router

`router/route.py` turns a task spec into a **context package**: header fields, the mandatory core, the modules
selected by `rules.json` (by agent, category and flags), and the task's relevant context inside a randomly bounded
untrusted-data section.

- Every module is pinned by SHA-256 in `registry.json`. The release can be checked against an approved
  manifest (`--release-manifest`) or for internal consistency only.
- Each module carries a random delivery nonce. The agent's DELIVERY_RECEIPT must echo every nonce.
- Context paths must lie inside the project root. Credential files and output outside the package directory
  are refused. Budgets are estimates; modules are never silently dropped.
- Lines in context that resemble package structure are quoted, at line start or inside comments.

## Memory and retrieval

See [MEMORY.md](MEMORY.md). With `--memory-store`, the router searches the staged working copy of the persistent
store for the spec's project and agent, and adds labelled records inside the untrusted context boundary.

## Standalone companion (v1.4.3 preview)

The standalone coordinator does not call the Claude plugin runtime. It invokes a user-selected model serially through a loopback-only adapter or manual fresh-chat exchange. Atlas plans, Sage challenges the plan, Forge proposes implementation, Sage reviews, Forge revises. Echo curates lessons after a separately verified outcome. Every call is saved with a role, response, evidence limit and metrics. This is a text-only capability boundary; generated code is never executed. Memory uses the original Python engine under a cooperating local-process lock and project-owned specialist scopes. Individual diagnostics and team-versus-solo comparisons run with isolated request contexts and separate keys. They measure narrow skills and cannot establish general intelligence.
