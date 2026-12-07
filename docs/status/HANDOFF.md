# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **236** = 143 in `data/v2/dataset/m250_explore_v4` + 93 phase-3 (S301-S400, modules `lib/roles_m250p3_<batch>`, builder
`s198 --round p3`, latest build `/scratch/pabitra/physmon/new_m250_p3/checks/p3_full_3`). Phase-3 panels waves 1-5 done
(`docs/validation/v2/llm_panel/admission_m250p3w{1..5}`). Not ready: S350 N1, S374 D0, S376 D0 (one sentence each to rewrite);
S377 dropped (J15.1-094). Journal J15.1-094.

## Running now
Phase 4 (plan `docs/status/m500_phase4_brief.md`; S401-S680, batches b01-b28, builder `--round p4`): b01 accepted (J15.1-095);
b02 worker running (one Sonnet worker at a time). Full p3 rebuild `checks/p3_full_4` (systemd unit physmon-p3-full4) running.

## Next steps, in order
1. Check `p3_full_4`: all 96 structures MACHINE_ADMITTED; prompt hashes changed only in S350, S374, S376.
2. Phase-4 batches one at a time; review each (recompute some golds by hand); commit per batch.
3. Panel waves of about 30 structures (three batches) + S350/S374/S376 in the first wave; same two-judge recipe as `admission_m250p3w5`.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 (script to write).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
