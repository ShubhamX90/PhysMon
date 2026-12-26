# Handoff · 2026-12-24 20:45 IST · Claude Opus 5.5 main session (teammate Atharv, branch atharv/m500-b25)

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1-A4 in `docs/registry/v2/g1/freeze/amendments.md`). Goal (A3): 500 structures split
FIRST_USE / CHECK_LATER by seeded cluster-level randomization. **Ready: 502** (waves 24-26 added S637, S641-S665). Every phase-4 structure
S401-S665 is ready. Work since 2026-12-23 is on branch `atharv/m500-b25` (not yet merged to main). Journal up to J15.1-137. **m500_v1 built; roles drawn (251 FIRST_USE / 251 CHECK_LATER, `docs/registry/v2/g1/m500_roles_v1.json`).**
Lessons for writers: `docs/status/m500_phase4_brief.md`, `/scratch/pabitra/physmon/new_m250_p4/BRIEF_4_phase4.md`, worker prompts in
`docs/status/worker_prompts/` (b27 is the last).

## Running now
Nothing.

## Next steps, in order
1. Enforce A3 rule 6: run registration and `collect` must refuse CHECK_LATER ids (seal list in `m500_roles_v1.json`); add tests. Required before ANY model run on m500_v1.
2. Run the cross-role overlap/near-duplicate check (A3) and record it.
3. Merge `atharv/m500-b25` into main when the owner agrees.
4. Then G2 step 3 calibration on FIRST_USE only; S281 human adjudication; B5.3 awaits the user.

## Open decisions
* Merge of the teammate branch (owner: Shubham).

## Do not
* Run, inspect or score any CHECK_LATER structure (251 ids) until G4 is frozen.
* Use `systemd-run --user` or nohup for long jobs: the account has Linger=no, so they die at logout. Use Slurm (compute QoS min 4 CPUs).
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*`, `data/v2/runs/*`, banks v3-v5;
  earlier-round spec modules.
* Log out of, or copy, the Codex login. Run more than 2 subagents at a time.

## Credentials and external state
* Codex: `CODEX_HOME=/scratch/pabitra/physmon/codex_home` (set in ~/.bashrc), re-logged in 2026-12-23 22:12. `codex login status` does NOT
  check the token; test with `codex exec --skip-git-repo-check "say ok"`.
* `envs/node` repaired 2026-12-23 (J15.1-131); its own npm is broken, use `envs/toolchain/node-v22.23.5-linux-x64/bin/npm`.

## Last journal entry and last commit
J15.1-131; see `git log -1`.
