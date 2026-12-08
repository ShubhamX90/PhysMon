# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **242** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 (S301-S400 less dropped S350, S376, S377) + 5 phase-4 from
wave 6 (S402, S409, S413, S415, S416; four of these were later revised and are re-judged in wave 7). Phase-4 batches b01-b04
(S401-S440) written, judged in wave 6 (`admission_m500w6`), repaired per lessons AA-DD (`docs/status/m500_phase4_brief.md`).
Journal up to J15.1-103.

## Running now
Wave-7 two-judge panel on 39 structures (b01-b04 less S413): packets `docs/validation/v2/llm_panel/admission_m500w7`, build
`/scratch/pabitra/physmon/new_m250_p4/checks/w7_1`. GPT under systemd unit physmon-gpt-m500w7 (log
`/scratch/pabitra/physmon/judge/gpt_kits/run_m500w7.log`). Claude judges two at a time: 10 admission + 13 naturalness batches;
agent ids in `/scratch/pabitra/physmon/judge/m500w7_agents.json` (transcripts under the main session's `subagents/`).

## Next steps, in order
1. Finish wave-7 Claude judges; copy outputs to `runs/`; audit (s180, s184); score (s190b `--min-judges 2 --guard-53b`); journal J15.1-104.
2. Repair or drop per results (at most three repair rounds per structure); repair briefs with s207.
3. Write batches b05-b28 one at a time (one Sonnet worker; brief `/scratch/pabitra/physmon/new_m250_p3/BRIEF_4_phase4.md` + AA-DD);
   judge in waves of about three batches.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 (script to write,
   seed 20261207, cluster-level, stratified).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
