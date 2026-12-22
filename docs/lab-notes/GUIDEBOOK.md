# NOAH Project Guidebook

Practical guide for running NOAH and for running experiments with it. The Development Report records what happened; this guide records how to do it.

## Roles
- **Command Center** (the main session): the only party that dispatches or resumes agents and the only writer of persistent memory.
- **Atlas** plans (Read, WebSearch, WebFetch). **Sage** researches and reviews, read-only. **Echo** curates memory proposals and writes only to its scratch directory. **Forge** executes (Bash, Read, Write, Edit; no web).

## Everyday work
1. Build a context package with the router (`--release-manifest` against the approved manifest; `--memory-store` for retrieval).
2. Dispatch by file: copy the package into the run's folder and give the agent the exact path and sha256. Never send a placeholder or a wildcard.
3. Save every agent report to disk as soon as it arrives.
4. Verify outcomes yourself, then resume the agent for an after-action review. Echo curates the lessons; the Command Center verifies them; general (project-neutral) lessons need the founder's approval.

## Experiment procedure
1. **Pre-register** the design, hypotheses, metrics and decision rule before any run. Seal the file (hash it, store it outside every agent's reach).
2. **Seal hidden material** (keys, rubrics, reference solutions, hidden tests) on the Mac under `_experiments/<name>/hidden/`. Verify hashes, delete local copies by name from outside the folder, then search for unique markers. Stage it back only for grading, and delete it again afterwards.
3. **Equivalent arms.** Both arms get the same instructions and the same retrieval rule. Only the memory store differs. Check retrieval coverage before running; fix any defect openly and record it as a deviation.
4. **Clean dispatch.** Spawned agents receive a summary of the coordinator's conversation. Dispatch experiment runs from a fresh conversation, using a runbook that forbids reading package contents, hidden material or past chats. Give runs neutral random codes so no package reveals its arm.
5. **Save on arrival.** Store each report verbatim at once, then commit the batch to the Mac.
6. **Blind grading.** Re-code the plans with a script that writes the map to a file without displaying it. Remove lines that would reveal the arm, silently and from every plan. Use two independent graders (for example Sage and a separate agent), each with quoted evidence per item.
7. **Reconcile.** Resolve disagreements against the text; if unresolved, the lower score stands.
8. **Unblind and apply the decision rule exactly.** Report negative and null results with the numbers. Never change the experiment to get a favourable result.
9. **Record.** Verified results go to the project ledger; lessons follow the learning loop above. Log every deviation.

## What NOAH does not claim
Forge is not sandboxed; the guard is not completely fail-closed; project isolation is not enforced; the audit log is not tamper-proof; offline tests do not prove runtime security; delivery receipts do not prove compliance; prompt-injection resistance is not perfect; no statistical significance; no model training.


## Chapter update: v1.4.3 takeover

**Technical:** the original plugin remains the native integration. The new standalone runner uses distinct role prompts through a chosen local model or manual fresh-chat exchange. It saves each report, supports an evidence-linked after-action review, commits curated project-owned agent lessons and requires approval for general lessons. It does not run generated scripts. The corrected router reads the actual task brief for retrieval. See `STANDALONE.md` and `GAME-WORKFLOW.md`.

**Plain-language story:** NOAH now has a notebook and a way to bring the right page to a new assignment. Instead of looking up only “complete assignment,” it reads what the assignment actually concerns. When a mistake is independently observed, the specialist proposes how to avoid it and Echo checks the lesson before it is saved. A mistake from one project can only become shared organizational knowledge after a review. The new coordinator makes it possible to run the team without spending Claude credits, provided a model is available. We can test the machinery today, but the team must still prove how well it thinks with the chosen model.

**Journal — Dec 17, 2026:** 265 inherited tests and 16 added regressions passed (timing tests rerun serially); 20 plugin hashes matched. Brief retrieval 6/6 on six relevant held-out cases versus 0/6 generic-objective queries, with 0/4 irrelevant injections. The results test software, not intelligence. Next: use a local model or fresh chat responses; run individual and team diagnostics and measure actual game-project outcomes.

## Unified provider memory (v1.4.5)
One canonical store on the Mac; export relevant role records, work in GPT or Claude, import candidate lessons, review and commit locally. Same-project lessons are available on the next export or native stage; generalized organization lessons require founder approval. 15 synthetic tests passed; no live model handoff or automatic sync demonstrated. See SHARED-MEMORY.md.


## Journal — December 18, 2026: Sage, Echo and Forge

The individual competency pilots now include actual GPT-host responses, rather than fixture-only model outputs. Sage reconciled evidence and completed a source-based research review; Echo curated synthetic records; Forge wrote pure functions tested independently. Both memory-note and neutral-control arms reached the same held-out scores in each pilot. The existing learning mechanism is useful infrastructure, but the test design still cannot show a gain. Lessons based on passed practice work are candidates, not committed knowledge. Do not reuse exposed keys and do not confuse manual context notes with canonical retrieval. Review the [pilot record](../../experiments/competency/2026-12-18-pilot.md) and the [native audit acceptance gate](../ATLAS-AUDIT-FOLLOWUP.md) before designing the next examination.

## Learning from external projects (2026-12-20)

An offline downstream workbench demonstrated a supervised experience loop: checked outcomes produce tentative, role-specific aggregate lessons, the operator explicitly curates and promotes them, and future related tasks can retrieve them. A synthetic walkthrough recalled one approved lesson per role in a matching task and none before approval or in an unrelated task. These observations do not establish real-world learning gains.

The reusable runtime change is now available in NOAH. For integrations using the reserved source assignment form `checked-calibration-v1-<category>-<role>`, prefix the operator-classified brief with `research researchcalibration.`, `data datacalibration.` or `automation automationcalibration.` before appending untrusted task text. The companion and scoped bridge exports suppress marked records with a missing or mismatched prefix/role. Normal trust, project and role eligibility still apply; this is an additional relevance filter after ranking, not a security mechanism. It may reduce the number of returned records. The native plugin and older readers are unchanged and do not apply this additional filter.

Keep raw outcomes local, stage fixed-wording aggregate observations only, explicitly approve any cross-project promotion, and inspect retrieved IDs and actual outcomes. No private ledger or application code is included here.

## Dec 21 native reconciliation
For native v1.5.0, memory_from_context is false by default; true includes the explicit task_brief, and memory_query overrides. Keep task_brief as untrusted context. The frozen held-out set failed acceptance; do not tune to it. COMM-16 requires direct Command Center steps to have write scope and acceptance criteria. Guard audit target logging remains deliberately excluded. The Sage native baseline can run on installed v1.4.2, using the sealed runbook and blinded scoring. See DEVELOPMENT-REPORT.md and experiments/retrieval-v143.

## Sage baseline lessons (2026-12-21)
- An exam that scores above 90% at baseline cannot show much improvement. Report it as near ceiling, and keep the registered design rather than making it harder after seeing the results.
- Before a memory-versus-control round, check which lessons retrieval actually delivers to each test package. A lesson that never reaches the package cannot be tested. Never reword lessons to fit the test material.
- Keep newly approved lessons out of the live store until the control runs are finished, so the control arm cannot reach them.
- When the original runs cannot be resumed, after-action reviews written by the coordinator must be labelled as coordinator-authored.
- Briefs should name evidence filenames exactly, or the agent should have a listing tool. Otherwise runs waste reads guessing names, and citation errors become more likely.

## Command Center rules added after the voided Sage round (2026-12-21)
- Fix a known defect before any run that costs tokens. Never record it as a limitation and proceed.
- Before any batch of agent runs, dispatch one smoke run and check its report for missing evidence or broken setup. Release the rest of the batch only after it passes.

## Lessons from the examination phase (2026-12-21)
- Synthetic exams with planted traps saturated quickly. All four agents scored above 90%, including on an exam designed for 60-80%. Measure capability on real, checked work once a synthetic baseline is above 90%.
- Set improvement thresholds relative to the room left below the maximum, never as a fixed number of points.
- A lesson that is not delivered cannot work. Lessons the founder approves for a role are now pinned to every task for that role.
- Mark lessons recurring (seen at least twice) or provisional (a single incident) when they are approved, and never present a provisional lesson as validated.
