# Installing NOAH

## Requirements

- The Claude app with plugin support. Persistent memory additionally needs the **Claude desktop app** with a
  connected local folder.
- Python 3.9+ (standard library only) in the environment where the Command Center runs the router and memory
  scripts.

## 1. Build and verify the plugin

```sh
cd plugin
shasum -a 256 -c ../docs/release/noah-v1.4.3.sha256     # all 20 files must report OK
zip -r ../noah-v1.4.3.plugin . -x "*/__pycache__/*"
```

Upload `noah-v1.4.3.plugin` in the Claude app as a plugin. The plugin name is `noah`, and its agents register as
`noah:atlas`, `noah:sage`, `noah:echo` and `noah:forge`.

## 2. Migrating from `hokage-organization`

The new name installs as a **separate plugin**, not as an update.

1. Install `noah` and verify it (hashes, agents, a short fresh-conversation test).
2. Do not dispatch agents from both plugins. During the overlap, the NOAH guard applies NOAH policy to legacy
   `hokage-organization:*` agent names as a safeguard.
3. Uninstall `hokage-organization`.

## 3. Persistent memory (optional)

1. Create an empty folder in your home directory, for example `~/NOAHMemory`. Avoid iCloud-synced folders.
2. In a desktop-app conversation, connect that folder when the Command Center asks for access.
3. The store is created on first use:

```
NOAHMemory/
  org/ledger.jsonl                     shared organizational knowledge
  agents/<role>/ledger.jsonl           individual agent memory (each record owned by a project)
  projects/<project_id>/ledger.jsonl   project memory
  inbox/ledger.jsonl                   proposals (never retrieved)
  checkpoints.jsonl                    chain heads, purges, rollbacks
```

Memory is available only in conversations linked to that folder, while that computer and the desktop app are
online.

## 4. Run the tests

```sh
sh scripts/run_tests.sh
```

The script runs every suite in `tests/` and then the retrieval benchmark. Tests use temporary directories only.

## No Claude credits?

See [STANDALONE.md](STANDALONE.md) for the companion runtime, which can use a separately installed local model or manual fresh-chat responses. It does not require Claude APIs.
