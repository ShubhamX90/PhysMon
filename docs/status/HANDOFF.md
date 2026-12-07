# Handoff · 2026-12-07 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: 143 in `data/v2/dataset/m250_explore_v4` (two judges, natural). Phase 3 (S301-S400, modules `lib/roles_m250p3_<batch>`, builder
`s198 --round p3`): 97 candidates (S319, S322, S329 infeasible); ~50 admitted by both judges after waves 1-2; wave-2 rejects being
repaired one worker at a time (em, nucatom, qsolid, thermostat done; fluids, optics, acwaves next); grav/rel/circ unjudged.
Journal J15.1-083.

## Running now
Nothing committed-side; next worker: fluids w2 repair.

## Next steps, in order
1. w2 repairs: fluids (`/scratch/pabitra/physmon/new_m250_p3/repair_w2/briefs/roles_m250p3_fluids.md`), then optics + acwaves.
2. Lessons R-V check of grav, rel, circ; wave-3 two-judge panel (rejected 17 + rewrite 13 + grav/rel/circ 30), s190b.
3. Build `m250_explore_v5` (`s198 --round p3`), then assign block-1 roles per A3 (script to write: seeded, cluster-level, stratified).
4. Write ~260 more structures to 500 (mixed S401-S410 onward); raise K share (0.19 vs 0.30); same panel; block-2 roles.
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
