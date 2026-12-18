# Game development workflow

This is an initial development workflow, not a claim that NOAH has been installed in a game.

## Vertical slice first

Use one playable village as a bounded milestone. Write a short brief containing the chosen game engine, current files, target devices, story beat, player interaction, networking model and acceptance checks. Begin with [the example brief](../examples/game-vertical-slice.md), adapting it to your actual game. The supplied example is deliberately not a final game design.

1. Atlas proposes the smallest playable slice, separates client/server responsibilities and assigns measurable acceptance checks.
2. Sage challenges assumptions, identifies exploit paths, platform constraints and missing evidence. It should distinguish real engine knowledge from guesses.
3. Forge proposes implementation and tests; no generated script is executed automatically.
4. Sage reviews the proposal; Forge revises it. Apply the reviewed changes in a development branch and run tests in your own editor.
5. Record actual outcomes, including bugs, failed assumptions and corrections. Use the standalone `learn` command so the specialists can retrieve relevant lessons on the next task.

## First release gate

A prototype should have a complete small gameplay loop, a clear start and finish, working interactions, predictable failure/retry behavior and measured performance on target hardware. For multiplayer rewards, validate on the server and test duplicate events, replay, invalid inputs and cross-player state isolation. Do not publish generated code or grant cloud/editor permissions without review.

Keep general design lessons separate from private source, secrets, unreleased assets and player data. Approve generalized lessons only after checking the evidence. The standalone runner does not connect to Roblox or deploy anything automatically.
