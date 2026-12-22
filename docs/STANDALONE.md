# Standalone NOAH: local-first preview

This companion is a way to use NOAH's workflows while Claude is unavailable. It does not replace Claude's native plugin tools or require Claude API credits. A language model must still be available. This release does not include model weights.

## Quick start (Mac, Python 3.9+)

Run `./install.sh` from the repository root, then `noah setup` and `noah run` for a guided assignment. The original Python commands remain available directly from the extracted repository root:

```sh
python3 -m runtime.noah --help
sh scripts/run_tests.sh
```

If you have a **local Ollama model** already installed and running, use its exact name from `ollama list`. On a memory-limited Mac, begin with a small quantized model and run one role at a time. The default context limit is 8192; reduce the brief and/or use `--num-ctx 4096` if memory pressure is excessive. The local server must be listening on `127.0.0.1:11434`; no external model endpoint is supported by this adapter. Use a genuinely local model, not a cloud-backed model. No model download is initiated by NOAH.

```sh
export NOAH_MODEL='your-installed-local-model-name'
python3 -m runtime.noah run --model "$NOAH_MODEL" \
  --project village-game --brief examples/game-vertical-slice.md \
  --store "$HOME/NOAHStandaloneMemory" --out "$HOME/noah-runs/game-001"
```

If you have no local model, replace `--model "$NOAH_MODEL"` with `--manual`. Each step prints a prompt for a fresh chat; paste back its JSON response followed by a line containing `END`. Do not use a chat that has seen a held-out answer key when doing examinations. Manual mode does not prove the underlying model identity or isolation.

## Workflow

- Each call uses a fresh request and distinct role instructions; one model may serve all roles. The game workflow calls Atlas, Sage, Forge, Sage and Forge sequentially. Echo joins the learning review. No model receives shell or filesystem access through this runtime.
- All role responses are saved immediately as JSON. The `result.json` points to the final proposal and contains hashes of the reports. The output directory must be new. If a call fails, prior reports remain available; start a new run after resolving the cause.
- The final response is a **proposal**, not executed work. Review and apply it manually in a development branch; run your actual game tests. The runner does not launch Roblox Studio, apply patches, or publish games.
- Keep the local memory folder, run output and experiment keys private. The local runner may retain task details. Do not commit them. Model output is untrusted and must be reviewed before execution.

## Learn from a verified assignment

Copy `examples/verification.example.json` and replace the sample run ID, role, file, expected and observed values with the actual independently checked result. Use the run's `result.json` to identify its reports. Only provide observations you actually verified. The file hash confirms which report was reviewed; it does not by itself prove your observation is correct.

```sh
python3 -m runtime.noah learn --model "$NOAH_MODEL" \
  --run "$HOME/noah-runs/game-001" --verification /path/to/verification.json \
  --store "$HOME/NOAHStandaloneMemory"
```

The responsible specialist reviews its observed outcomes, Echo selects evidence-supported candidate lessons, and the coordinator commits curated records to project-owned agent memory. Repeated categories and stable operator-assigned mistake keys are tracked separately. The next run automatically retrieves relevant lessons. Curated causal hypotheses are not verified facts. General lessons stay in the inbox until explicit approval. For approval, use `approve-general --help` and only approve a genuinely project-neutral lesson. Project identifiers, paths and other detected identifying data are refused; manual confidentiality review remains required.

## Run diagnostics and team comparison

```sh
python3 -m runtime.noah prepare-exam --out "$HOME/noah-exams/diag-001" --seed 408 --cases 3
python3 -m runtime.noah exam --model "$NOAH_MODEL" \
  --exam "$HOME/noah-exams/diag-001" --store "$HOME/NOAHStandaloneMemory" --project diagnostic
```

`prepare-exam` writes preregistration hashes, public cases and separate private keys. `exam` randomizes arm order, invokes the backend with task content and (if applicable) selected memory only, saves responses by neutral ID and applies exact scoring. Individual arms compare no memory to available memory; the team arm compares one solo call with four role contributions and a synthesis call. **The team receives a larger inference budget**, so compare accuracy alongside calls, tokens and time. Empty retrieval is reported. These short synthetic tasks are plumbing/skill diagnostics; they are not proof of broad competency, transfer or statistically significant gains. Use new, difficult real assignments and independently reviewed evidence for formal claims. No learning occurs during an exam.

## Boundaries

- No model weights, paid API access or external autonomous agents are included. Local models may be less capable than the prior Claude model.
- The standalone prompts are role-specific text calls, not Claude's native agent dispatch. A true external swarm requires an available execution runtime.
- Use a separate store from `~/NOAHMemory` initially. Local advisory locking protects cooperating standalone writers, not Claude or noncooperating processes. Hash chains are integrity checks, not tamper-proof storage.
- Native plugin installations require fresh-session verification. The original guard remains a tripwire, not a sandbox.

## v1.4.4: verified work and stronger assessment

The standalone companion now provides `--mode full` (Atlas, Echo, Sage, Forge, Sage, Forge), `verify-learn`, `progress`, `prepare-assessment`, `assess`, and `practice-learn`. The companion is independent of the native plugin version.

### Complete the work → check → learn cycle

Use `run --mode full` to obtain a proposal. Review and implement changes in your game branch. Copy `examples/workspace-checks.example.json`, set the actual run ID and report filename from `result.json`, and replace the example check with your real acceptance checks. Then run:

```sh
python3 -m runtime.noah verify-learn --model "$NOAH_MODEL" \
  --run "$HOME/noah-runs/game-001" --workspace /path/to/your/game \
  --checks /path/to/your/checks.json --store "$HOME/NOAHStandaloneMemory"
python3 -m runtime.noah progress --store "$HOME/NOAHStandaloneMemory" --project village-game
```

The check manifest can specify `file_exists`, `sha256`, `json_equals`, or `command`. Only the trusted operator writes this manifest. Commands require `--allow-execution` and should be reviewed carefully; they run with the operator's OS permissions, **not in a sandbox**. Never copy executable commands from untrusted agent output. Keep checks scoped to a disposable or reviewed development branch. Exit-code success is only evidence of the specified command's exit status, not proof that all game behavior is correct. If learning fails after checks are saved, use `learn --verification <run>/verification.auto.json` to retry; do not repeat the checks unnecessarily. `progress` uses a local private hash-linked outcome journal, independent of whether Echo accepts any lessons. Keep the entire store private.

### Practice, then held-out examination

```sh
STORE="$HOME/NOAHStandaloneMemory"
python3 -m runtime.noah prepare-assessment --phase practice --seed 408 --cases 2 --out "$HOME/noah-exams/practice-001"
python3 -m runtime.noah assess --model "$NOAH_MODEL" --assessment "$HOME/noah-exams/practice-001" --project practice --store "$STORE"
python3 -m runtime.noah practice-learn --model "$NOAH_MODEL" --assessment "$HOME/noah-exams/practice-001" --project practice --store "$STORE" --out "$HOME/noah-runs/practice-feedback-001"
python3 -m runtime.noah prepare-assessment --phase heldout --seed 927 --cases 2 --out "$HOME/noah-exams/heldout-001"
python3 -m runtime.noah assess --model "$NOAH_MODEL" --assessment "$HOME/noah-exams/heldout-001" --project practice --store "$STORE"
```

Only practice answers enter the learning flow. Held-out trials do not train or update memory; they use a frozen per-case retrieval snapshot and length-approximate neutral controls. `scores.json` includes all paired outcomes, coverage, ceilings and resource metrics. The team diagnostic compares one generalist call, five generalist calls, and five specialist calls. Equal call count does not guarantee equal inference tokens. The two generated scenario families are narrow synthetic tasks; different seeds produce fresh variants, not entirely new reasoning domains. A cross-project transfer trial requires explicitly approved project-neutral lessons and an unrelated target project; use a fresh held-out seed and `--project` for that target. Never reuse held-out cases as practice or inspect keys before the exam. These mechanisms do not prove that any model's intelligence has improved. See `COMPLETION-AUDIT.md`.
