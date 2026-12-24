# NOAH — Multi-Agent Intelligence Framework (plugin `noah`, v1.5.2)

Founder: Swapnanil Das. Formerly the Hokage Organization (plugin `hokage-organization`, v1.0–v1.3.x).

## Agents

| Agent | Domain | Formerly | Tools (enforced) |
|---|---|---|---|
| `noah:atlas` | Strategy and Leadership: plans, architecture, delegation plans | Hokage | Read, WebSearch, WebFetch |
| `noah:sage` | Research and Reasoning: research, review, independent verification (read-only) | Advisor | Read, WebSearch, WebFetch, SendMessage, ToolSearch |
| `noah:echo` | Memory and Knowledge: records, coordination, memory curation | Secretary | Read, Write, Edit, SendMessage, ToolSearch (writes only in `/tmp/noah/echo/`) |
| `noah:forge` | Engineering and Execution: implementation, tests, experiments | Worker | Bash, Read, Write, Edit, SendMessage, ToolSearch (no web) |

The main session is the **NOAH Command Center**. It alone dispatches, resumes and relays between agents, and it is the only writer of persistent memory.

## Components

- `skills/noah/SKILL.md`: the master organizational skill (Command Center procedures).
- `agents/`: the four agent definitions.
- `protocols/`: mandatory core (CORE-1 to CORE-9) and the communication, security, memory and evaluation protocols.
- `router/`: the deterministic Context Router (context packages, hash-pinned protocol registry, delivery receipts, memory retrieval).
- `memory/memory.py`: persistent organizational memory (append-only hash-chained JSONL ledgers, trust ladder, BM25 retrieval). The store lives in `~/NOAHMemory` on the founder's Mac.
- `hooks/`: the PreToolUse guard (per-role tool allowlists, protected paths, Forge Bash tripwires). It also governs legacy `hokage-organization:*` agent names during migration.

## Honest limits

- Forge's Bash is not sandboxed; guard checks on commands are tripwires. The guard fails open on unparseable input, a missing agent type, or a hook crash or timeout.
- Project isolation is enforced by procedure and by `memory.py`, not by the runtime. The audit log and the memory hash chain detect changes but are not tamper-proof.
- Context boundaries and memory labels reduce prompt-injection risk; they do not prevent it. Delivery receipts prove delivery, not compliance.
- Memory is available only in conversations linked to `~/NOAHMemory`, while the Mac and the desktop app are online.
