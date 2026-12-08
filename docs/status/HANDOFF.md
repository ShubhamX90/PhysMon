# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **301** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 (S301-S400 less dropped S350, S376, S377) + 64 phase-4
(wave 8 `admission_m500w8`: 36; wave 9 `admission_m500w9`: 28, including the third-round repairs S411, S420, S430, S438).
Not yet ready from b05-b07: S442, S455, S458, S460 (REJECT, missing assumptions) and S462, S470 (sentences to rewrite); repair
round 1 under way. Lessons AA-FF in `docs/status/m500_phase4_brief.md`. Journal up to J15.1-106.

## Running now
One Sonnet worker repairing S442, S455, S458, S460, S462, S470 (briefs `/scratch/pabitra/physmon/new_m250_p4/repair_w9/briefs`;
gate dirs `repair_w9/check_<n>`). Nothing committed from it yet.

## Next steps, in order
1. Review the repair (recheck any changed gold), commit; then write b08, b09, b10 one Sonnet worker at a time (b07 prompt pattern).
2. Wave 10 panel: b08-b10 + the six repairs (two-judge recipe as `admission_m500w9`: s199 packets, s183 GPT kit + retry script,
   Claude judges two at a time with agent ids in `/scratch/pabitra/physmon/judge/m500w10_agents.json`, s180/s184 audits, s190b score).
3. Continue b11-b28 in waves of about three batches; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 (script to write,
   seed 20261207, cluster-level, stratified).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
