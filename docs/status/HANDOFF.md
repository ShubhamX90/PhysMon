# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **324** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 + 87 phase-4 (waves 8-11; S488 withdrawn for re-judging
after a text fix). Repaired and re-gated, awaiting wave 12: the 22 not ready after wave 11 (S462 on its last round) + S488
(J15.1-110). Written, not yet judged: b12, b13 (pair-0 objects being reworked under lesson II), b14 (S531-S540). Role script
`scripts/v2/s208_assign_a3_roles.py` ready (synthetic tests only; never run during admission). Lessons AA-II in
`docs/status/m500_phase4_brief.md` (II: pair-0 objects in the laboratory; displayed constants equal used values). Journal up to J15.1-110.

## Running now
Two Sonnet workers: b12/b13 pair-0 rework (gate `new_m250_p4/checks/b1213_rework_<n>`) and b15 (S541-S550, quantum mechanics).

## Next steps, in order
1. Review the b12/b13 rework and b15 (recompute every gold by hand), commit.
2. Wave 12 panel: b12-b15 + the 22 wave-11 repairs + S488 (63 structures) (two-judge recipe as `admission_m500w10`: s198 build of the ids to `checks/w12_1`, s199 packets,
   s183 GPT kit + retry script as a user unit, Claude judges two at a time with agent ids in `/scratch/pabitra/physmon/judge/m500w12_agents.json`,
   s180/s184 audits, s190b score). If GPT stops for its usage limit, the retry script waits 30 min; restart the unit at once after a credit reset.
3. Continue b14-b28 in waves of about three batches; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 with `s208` (blocks per A3; block 1 must be drawn before any model run on a never-run structure;
   seed 20261207, cluster-level, stratified).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
