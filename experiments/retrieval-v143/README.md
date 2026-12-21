# Frozen independent benchmark replication
Original synthetic dataset, preregistration, corpus, and evaluator are byte-identical to Claude's returned files (checked against DATA.sha256; data stored under frozen/data). Original JSON reports are preserved. The original external one-off adapters used host-specific paths and are not required; the portable reproduce.py adapter checks the frozen hashes and evaluates the original Claude candidate plus the actual reconciled router default and opt-in.

From the source package root:
```sh
python3 -B experiments/retrieval-v143/reproduce.py --claude-plugin /path/to/extracted/claude-return/1-claude-v1.4.3/plugin
```
The original Claude plugin tree is available in the private return package. It is historical and must not be installed. The adapter writes a temporary synthetic memory store only and deletes it after evaluation. It does not access real memory. Compare stdout to results-merged.json. No rule was tuned against the frozen held-out set. No genuine model quality claim follows.
