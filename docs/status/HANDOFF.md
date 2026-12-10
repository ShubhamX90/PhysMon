# Handoff · 2026-12-10 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **384** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 + 147 phase-4 (waves 8-15). Wave 15 (J15.1-117): ADMIT 10,
REJECT 2, ready 8. Written up to b17 (S570). Role script `scripts/v2/s208_assign_a3_roles.py` ready (synthetic tests only; never run
during admission). Lessons AA-II in `docs/status/m500_phase4_brief.md`; pair 1 must always be the SAME object (no "calibration
sample" stand-ins), events anchored before the measured process starts, N fill always "a modest amount" attached to a plain verb.
Journal up to J15.1-117.

## Running now
* Sonnet worker: wave-15 repairs (S513, S543 N0 wording; S541, S548 redesigned around reversible confinement), gate
  `new_m250_p4/repair_w15/check_<n>`, prompt `repair_w15_prompt.txt` in the session scratchpad.
* Sonnet worker: b18 (S571-S580, particle physics), prompt `b18_prompt.txt`.
* GPT unit `physmon-gpt-m500w16` (wave 16 = 9 wave-14 repairs + b17, packets `admission_m500w16`, build `checks/w16_1`).
  Claude judges for wave 16 not started yet (5 admission + 6 naturalness batches).

## Next steps, in order
1. Wave-16 Claude judges two at a time (ids in `/scratch/pabitra/physmon/judge/m500w16_agents.json`), audit (s180/s184), score (s190b
   --min-judges 2 --guard-53b), repair briefs (s207).
2. Review the wave-15 repairs (recompute the two new golds), full rebuild of b12/b15 and compare prompt hashes with judged builds
   (only the 4 repaired may change), commit; review b18; wave 17 = wave-15 + wave-16 repairs + b18.
3. Continue b19-b28 in waves; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 with `s208`.
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
