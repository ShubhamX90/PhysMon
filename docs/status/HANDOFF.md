# Handoff · 2026-12-11 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **465** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 + 228 phase-4 (waves 8-22; S563/S573 by owner decision,
`admission_m500w17/runs/owner_decisions.json`). Every phase-4 structure S401-S630 is ready except S625 and S629 (repaired after wave 22, awaiting re-judge in
wave 23 with b24). Written and committed up to b23 (S630; b21 files landed in 36d8801b). Role script `scripts/v2/s208_assign_a3_roles.py` ready (synthetic tests only; never
run during admission). Lessons in `docs/status/m500_phase4_brief.md` and the worker prompt `b20_prompt.txt`/`b21_prompt.txt` (session
scratchpad): pair 1 always the SAME object, events before the measured process starts, N fill "a modest amount", pair endings
"<plain noun> higher/greater by <value>" (never "to add", bare "adding", or "now"), realistic D0 amounts. Journal up to J15.1-127.
Sonnet is at its weekly limit until 2026-12-14 04:30 IST; Opus workers are the fallback.

## Running now
* Opus worker: b21 (S601-S610, solid state II: elasticity, thermal expansion, lattices, phonons, magnetism), prompt `b21_prompt.txt`;
  files `lib/roles_m250p4_b21.py`, `tests/v2/test_m250p4_b21.py` uncommitted until reviewed; gates `new_m250_p4/checks/b21_<n>`.

## Next steps, in order
1. Review b21 (recompute every gold, wording rules, D0 amounts), commit; wave 20 = S596 + b21 (panel recipe as in waves 18-19:
   s198 build `checks/w20_1`, s199 packets, s183 GPT kit + `retry_m500w20.sh` unit, Claude judges one at a time beside a worker,
   ids in `/scratch/pabitra/physmon/judge/m500w20_agents.json`; audit s180/s184; score s190b --min-judges 2 --guard-53b).
2. About 64 more ready structures needed: b22-b28 (S611-S680) as needed, choosing domains to balance A3 coverage.
3. When 500 are ready: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 with `s208`.
4. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
