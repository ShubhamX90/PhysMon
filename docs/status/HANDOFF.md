# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **320** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 (S301-S400 less dropped S350, S376, S377) + 83 phase-4
(waves 8, 9, 10: `admission_m500w8` 36, `admission_m500w9` 28, `admission_m500w10` 19). Written and committed but not yet judged:
b11 (S501-S510, fluids). Not ready after wave 10 (17): S462 (round 2), S471, S476, S477, S479, S480, S486, S490, S491, S494 (REJECT)
and S492, S493, S496, S497, S498, S499, S500 (sentences to rewrite). Lessons AA-HH in `docs/status/m500_phase4_brief.md`.
Journal up to J15.1-107.

## Running now
One Sonnet worker repairing the 17 (briefs `/scratch/pabitra/physmon/new_m250_p4/repair_w10/briefs`; gate dirs `repair_w10/check_<n>`).
Nothing committed from it yet.

## Next steps, in order
1. Review the repair (recheck any changed gold), commit; then write b12, b13 one Sonnet worker at a time (b11 prompt pattern).
2. Wave 11 panel: b11-b13 + the repairs (two-judge recipe as `admission_m500w10`: s198 build of the ids to `checks/w11_1`, s199 packets,
   s183 GPT kit + retry script as a user unit, Claude judges two at a time with agent ids in `/scratch/pabitra/physmon/judge/m500w11_agents.json`,
   s180/s184 audits, s190b score). If GPT stops for its usage limit, the retry script waits 30 min; restart the unit at once after a credit reset.
3. Continue b14-b28 in waves of about three batches; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 (script to write,
   seed 20261207, cluster-level, stratified).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
