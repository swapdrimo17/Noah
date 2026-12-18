# NOAH Security Model and Limits

## What is enforced

- **Per-agent tool allowlists** (runtime). Atlas cannot execute or write; Sage is read-only; Echo writes only in
  its directory; Forge has no web tools.
- **Guard hook** (`hooks/org_guard.py`). It acts only on NOAH agents (and on legacy `hokage-organization:*`
  names during migration):
  - per-role tool allowlist;
  - write scopes;
  - read- and write-protected paths: the guard audit log, the router log, the package directory, the approved
    manifest, and the staged memory store;
  - credential-file detection by name, path and content keywords;
  - Forge command tripwires (network clients, package managers, protected paths);
  - denial of any unknown role in either namespace.

  It fails closed for organization agents when its policy cannot be loaded.
- **Router checks:** identifier validation, project-root containment, credential-file refusal, output-directory
  containment, release-manifest verification, and receipt nonces.
- **Memory checks:** see [MEMORY.md](MEMORY.md).

## What is not claimed

- Forge's shell commands are **not sandboxed**. Tripwires match command text; wildcards and indirection can evade
  them. Forge's instructions require explicit file lists near credential-like files, but that is not enforcement.
- The guard **fails open** on unparseable hook input, a missing agent type, or a hook crash or timeout.
- **Project isolation** for direct file reads is not enforced by the runtime.
- The **audit log** and the **memory hash chain** are not tamper-proof.
- **Prompt-injection resistance** is partial. Boundaries, quoting and labels reduce the risk; they do not
  eliminate it.
- **Delivery receipts** prove delivery, not behavioural compliance.
- **Offline tests** do not prove runtime security; runtime checks are reported separately.

## Reporting a problem

Open an issue describing the behaviour, the agent, the tool call and the guard decision. Do not include secrets or
private memory records.
