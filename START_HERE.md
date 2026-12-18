# Start here — NOAH v1.4.5 unified memory companion

For GPT + Claude using one canonical memory store, follow [docs/SHARED-MEMORY.md](docs/SHARED-MEMORY.md). The native Claude plugin is unchanged.


You do not need Claude API credits for the standalone workflow.

1. Extract this archive. From the extracted directory, run `python3 -m runtime.noah --help`.
2. If you have a local Ollama model installed, use `--model` with its exact local name. If you do not have a model, use `--manual` and supply fresh-chat responses. See `docs/STANDALONE.md`.
3. Adapt `examples/game-vertical-slice.md` to your actual game, then run:

```sh
python3 -m runtime.noah run --manual --project village-game \
  --brief examples/game-vertical-slice.md \
  --mode full --out "$HOME/noah-runs/game-001" --store "$HOME/NOAHStandaloneMemory"
```

4. Inspect the six reports and final proposed implementation. Apply reviewed code in a separate game branch and run actual editor tests.
5. Use `learn` with independently verified outcomes, or `verify-learn` with operator-authored workspace checks (see `examples/workspace-checks.example.json`). General lessons require explicit approval.
6. For individual and collective diagnostics, use the separate practice and held-out procedures in `docs/STANDALONE.md`. Read `docs/COMPLETION-AUDIT.md` for the remaining gates. No live model examination is included in the offline results.

The native Claude plugin is retained in `plugin/`. Its new v1.4.3 source is offline tested, not installed in your account. The standalone runtime is a preview and never executes or deploys generated code automatically.
