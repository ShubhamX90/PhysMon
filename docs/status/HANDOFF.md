# Handoff · 2026-12-08 IST · Claude Opus 5.5 main session (user: Shubham Mishra)

Format and rules: `skills/physmon-journaling/SKILL.md`. Overwrite at every checkpoint.

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1, A2, A3 in `docs/registry/v2/g1/freeze/amendments.md`). **Goal (A3): 500 structures,
all used in experiments, split FIRST_USE / CHECK_LATER by a seeded cluster-level randomization (M0 + UPGRADED_V1 fixed FIRST_USE).**
Ready: **273** = 143 in `data/v2/dataset/m250_explore_v4` + 94 phase-3 (S301-S400 less dropped S350, S376, S377) + 36 phase-4 from
wave 8 (`admission_m500w8`; S401-S440 less S411, S420, S430, S438). Those four had their third and last repair (commit 82dbc0af) and are
judged with the next new batches; drop any that fail again. Lessons AA-FF in `docs/status/m500_phase4_brief.md` (EE: "When today's
session begins" / "During the session, before ..." / "On an earlier day, for one run, ..."; FF: every assumption in the problem text).
Journal up to J15.1-105.

## Running now
Batch b05 (S441-S450, circuits: transients, networks, diodes, op-amps) being written by one Sonnet worker (brief
`/scratch/pabitra/physmon/new_m250_p4/BRIEF_4_phase4.md`; models: repaired b01-b04).

## Next steps, in order
1. Review b05 (recompute some golds by hand), commit; then b06, b07 the same way, one worker at a time.
2. Wave 9 panel: b05-b07 + S411, S420, S430, S438 (two-judge recipe as `admission_m500w8`: s199 packets, s183 GPT kit + retry script,
   Claude judges two at a time with agent ids in `/scratch/pabitra/physmon/judge/m500w9_agents.json`, s180/s184 audits, s190b score).
3. Continue b08-b28 in waves of about three batches; repair at most three rounds per structure.
4. When all batches are judged: build `m500_v1` (`s198 --round p4`), then assign FIRST_USE / CHECK_LATER per A3 (script to write,
   seed 20261207, cluster-level, stratified).
5. Later: G2 step 3 calibration on FIRST_USE; S281 human adjudication; B5.3 awaits the user.

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*` (incl. m250_explore_v1..v4),
  `data/v2/runs/*`, banks v3-v5; earlier-round spec modules (`roles_m250_*`, `roles_m250n_*`, `roles_m250r{1,2,3}*`).
* Reactivate `s15_g2pilot_m0v22_*` (superseded). Log out of or copy the Codex login (`CODEX_HOME=/scratch/pabitra/physmon/codex_home`).
* Run more than 2 subagents at a time (1 for heavy workers) — 5-hour usage limit.
