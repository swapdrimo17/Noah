# Example assignment — playable village prototype

Adapt this to the actual project before running. Assume a small 3D Roblox-style multiplayer prototype on modest hardware, with simple art rather than expensive rendering. Do not assume any existing source files or claim engine tests have run.

Design a bounded first playable loop: player enters a village, receives one quest, explores a small area, completes an interaction and receives one reward. Propose a modular implementation and a testing plan. Defer the wider world, optional cinematics, elaborate progression and large art pipelines.

Requirements:
- Choose a minimal client/server architecture. The server owns quest completion and rewards; client UI only displays state or sends requests.
- A completion request can be duplicated, delayed, invalid or made by an unrelated player. No duplicate rewards or cross-player state changes.
- Keep the first prototype small enough to profile on target hardware. Identify an observable performance target and how to measure it rather than promising a frame rate.
- Write explicit acceptance checks for every planned task, including direct work. Include a failure/retry and rollback path.
- Propose file changes or code as text, with clear assumptions. Do not claim to have created files, launched the editor or published the game.

Deliver: prioritized milestone plan, proposed modules, trust boundaries, concrete code/tests or pseudocode where appropriate, and verification steps. Note any decision requiring the project owner's input.
