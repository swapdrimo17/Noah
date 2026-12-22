# One NOAH, two intelligence providers (v1.4.5 companion)

The canonical memory store remains `~/NOAHMemory` on your Mac. No data migration is required for an intact v1.4.x store. The current native Claude plugin is v1.5.1. The new companion bridge does not require an API key or a local model, and does not call either provider. It exchanges scoped JSON packets with existing chat subscriptions. **This is a supervised handoff, not automatic cloud synchronization.**

## Setup (once)

Extract the release, open Terminal in its root (where `runtime/` exists). Python 3.9+ is required. The Mac is the only canonical writer. Close or pause any Claude sessions staging or writing the memory store before using the bridge; never commit a stale staged copy back afterwards. Local locks coordinate cooperating terminal processes, not Claude's device tools. Back up your private memory using your own secure local backup before first use; never upload raw ledgers or backups. If the canonical folder is missing, locate the original before creating an empty one.

```sh
python3 -m runtime.bridge status
```

Check `"ok": true`. The status command lists ledger metadata locally; do not upload its output wholesale. If integrity fails, stop and repair the store rather than resetting it.

## GPT → canonical memory → Claude

Write an actual game task brief into `brief.md` (do not include credentials). Use your existing project ID exactly; the example is `village-game`.

```sh
python3 -m runtime.bridge export --project village-game --provider gpt \
  --brief brief.md --out "$HOME/Desktop/noah-gpt-task.json"
```

Open the JSON and inspect for confidential information before uploading. Only selected role-specific and organizational memories relevant to the task are included. The full brief, inbox and raw evidence are not exported. Upload this packet and the task brief to ChatGPT; select the NOAH Shared Memory skill if installed, or paste `docs/PROVIDER-PROMPT.md`. Ask it to do the actual assignment. If the platform cannot create independent agents, it performs labelled role passes, not a genuine swarm. After running actual tests, provide the results and request the reply JSON. Save the returned file as `noah-gpt-reply.json` on Desktop.

```sh
python3 -m runtime.bridge import "$HOME/Desktop/noah-gpt-reply.json"
```

Import returns inbox IDs, not learned facts. Review proposed content and real test evidence (using the existing memory CLI or by inspecting the private inbox on your Mac). Only when you agree that an observation was independently checked and its lesson is useful:

```sh
python3 -m runtime.bridge review --id MEM-REPLACE-WITH-ACTUAL-ID \
  --checked-evidence 'Describe the actual check you performed'
```

The record becomes *curated*, not verified causal knowledge, and is scoped to the originating project and role. The native Claude memory engine can already read the same ledger. In a fresh Claude conversation, grant access to `~/NOAHMemory` and tell NOAH to stage current memory, never a previously cached copy. Or export a scoped packet for Claude instead:

```sh
python3 -m runtime.bridge export --project village-game --provider claude \
  --brief brief.md --out "$HOME/Desktop/noah-claude-task.json"
```

For the reverse direction either use native Claude's existing after-action workflow (then export a fresh GPT packet) or use the same JSON reply flow with a Claude-labelled export. The provider label is an operator selection, not proof of which model generated a reply. No extra model API charges are introduced by the bridge; subscription usage limits still apply.

## Across unrelated projects

Project-owned agent knowledge stays within the originating project. To reuse a carefully generalized lesson organization-wide, explicitly review the text, remove private details, and approve:

```sh
python3 -m runtime.bridge generalize --id MEM-REPLACE-WITH-ACTUAL-ID \
  --title 'Validate boundary conditions' \
  --lesson 'Check input boundaries and malformed cases before accepting a transaction.' \
  --founder-approval 'I approve this generalized lesson for NOAH.'
```

This is a founder-approved *curated* lesson, not independent verification of causality. Existing trust/retraction/purge mechanisms still apply. No provider can grant permissions or promote its own claims through a reply.

## Concurrency and privacy

- Never run two writers against the canonical folder concurrently. Export → work → import → review → next export. A stale packet is refused if a relevant ledger changed; re-export and reassess the candidate against the new context. Duplicate imports before promotion are idempotent.
- The local export receipt checks the packet ID, provider and checksum echoed by the reply; checksums detect accidental edits but do not authenticate the model. Provider replies are untrusted. One chat holding all role packets is not an enforced isolation boundary; for sensitive roles use `--roles forge` (or the appropriate role) and separate chats. Do not upload data that the provider is not permitted to process.
- No credentials, whole memory directory, raw audit log or private test material belongs in the public GitHub repository. Export files can still contain sensitive project text; inspect before sharing and remove old copies when no longer needed. Old copies already uploaded cannot be automatically recalled by a local purge.
- This bridge adds a single canonical store and portable exchange, not remote filesystem access or model-weight training. A future live sync requires a private authenticated service or a mutually accessible private storage connector, user authorization, and a concurrency design. This release does not expose a public network service.

## Verification

`python3 -m unittest discover -s tests -p test_bridge.py -v` exercises synthetic bidirectional handoffs, proposed-record exclusion, scoped retrieval, approved generalization, tamper and stale-head rejection, strict input, replay handling and idempotent review. No real GPT or Claude model was invoked for these tests. Actual live handoff still needs to be run with your local store.
