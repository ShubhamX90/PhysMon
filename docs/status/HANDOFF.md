# Handoff · 2026-12-10 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **348** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 + 111 phase-4 (waves 8-12). Wave 12 (J15.1-111): ADMIT 29,
REJECT 4, ready 24; 9 not ready under repair (briefs `new_m250_p4/repair_w12/briefs`; S462 is ready now). Written and gated, not yet
judged: b12, b13 (pair-0 reworked, `checks/b1213_rework_2`), b15 (S541-S550, `checks/b15_main2` for S543 + `b15_5`). Role script
`scripts/v2/s208_assign_a3_roles.py` ready (synthetic tests only; never run during admission). Lessons AA-II in
`docs/status/m500_phase4_brief.md`. Journal up to J15.1-111.

## Running now
Two Sonnet workers: wave-12 repairs (gate `new_m250_p4/repair_w12/check_<n>`) and b16 (S551-S560, quantum mechanics: angular
momentum, spin, hydrogen-like atoms, two-state systems, perturbation). Worker prompts in the session scratchpad (`repair_w12_prompt.txt`, `b16_prompt.txt`).

## Next steps, in order
1. Review the wave-12 repairs (recompute changed golds), full rebuild of the touched batches and compare prompt hashes against the judged
   builds (any changed ready structure is withdrawn until re-judged), commit.
2. Wave 13 panel: b12 + b13 + b15 + the 9 wave-12 repairs (two-judge recipe as `admission_m500w12`: s198 build to `checks/w13_1`, s199
   packets, s183 GPT kit + retry script as a user unit `physmon-gpt-m500w13`, Claude judges two at a time with agent ids in
   `/scratch/pabitra/physmon/judge/m500w13_agents.json`, s180/s184 audits, s190b score). A judge resumed after a restart must be checked
   for pass-2-before-pass-1; re-judge that item fresh if so.
3. Review b16, continue b17-b28 in waves of about three batches; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 with `s208`.
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
