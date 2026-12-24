# Start here — NOAH (native Claude plugin v1.5.2, standalone companion v1.4.5)

For GPT + Claude using one canonical memory store, follow [docs/SHARED-MEMORY.md](docs/SHARED-MEMORY.md). The native Claude plugin is v1.5.2 (see docs/INSTALL.md).


You do not need Claude API credits for the standalone workflow.

1. Extract or clone the repository. Run `./install.sh`, follow its PATH instruction if needed, and run `noah setup`. The original `python3 -m runtime.noah --help` also works from the repository root.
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

The native Claude plugin is retained in `plugin/`. Native v1.5.2 is installed and was used for the Echo and Forge examinations (its audit fingerprints worked in live runs); 335 offline tests pass. The standalone runtime is a preview and never executes or deploys generated code automatically.
