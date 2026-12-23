# Handoff · 2026-12-23 22:30 IST · Claude Opus 5.5 main session (teammate Atharv, branch atharv/m500-b25)

## State in one paragraph
Stage 15, dataset step. G1 frozen (amendments A1-A3 in `docs/registry/v2/g1/freeze/amendments.md`). Goal (A3): 500 structures split
FIRST_USE / CHECK_LATER by seeded cluster-level randomization. **Ready: 487** (476 + wave 24: S637, S641-S650). Every phase-4 structure
S401-S650 is ready. Work since 2026-12-23 is on branch `atharv/m500-b25` (not yet merged to main). Journal up to J15.1-131.
Lessons for writers: `docs/status/m500_phase4_brief.md`, `/scratch/pabitra/physmon/new_m250_p4/BRIEF_4_phase4.md`, worker prompts in
`docs/status/worker_prompts/` (b26 prompt ready).

## Running now
Nothing.

## Next steps, in order
1. b26 (S651-S660) from `docs/status/worker_prompts/b26_prompt.txt`: Sonnet worker, then review every gold yourself, gate `checks/b26_<n>`.
2. 13 more ready needed: b26 + b27 (S661-S670) as needed, then a panel wave (recipe: J15.1-128..131; s198 build `checks/w25_1`,
   s199 packets, s183 kit + `gpt_kits/{run,retry}_m500w25.sh` (sed from w24) under `systemd-run --user`, Claude fresh Opus judges 2 at a
   time with ids in `/scratch/pabitra/physmon/judge/m500w25_agents.json`, audit s180/s184, score s190b --min-judges 2 --guard-53b).
3. At 500 ready: build `m500_v1` (`s198 --round p4`), assign roles with `s208`.
4. Merge `atharv/m500-b25` into main when the owner agrees.

## Open decisions
* Merge of the teammate branch (owner: Shubham).

## Do not
* Modify files in `g1_frozen_files_sha256.json` without a dated amendment; committed `data/v2/dataset/*`, `data/v2/runs/*`, banks v3-v5;
  earlier-round spec modules.
* Log out of, or copy, the Codex login. Run more than 2 subagents at a time.

## Credentials and external state
* Codex: `CODEX_HOME=/scratch/pabitra/physmon/codex_home` (set in ~/.bashrc), re-logged in 2026-12-23 22:12. `codex login status` does NOT
  check the token; test with `codex exec --skip-git-repo-check "say ok"`.
* `envs/node` repaired 2026-12-23 (J15.1-131); its own npm is broken, use `envs/toolchain/node-v22.23.5-linux-x64/bin/npm`.

## Last journal entry and last commit
J15.1-131; see `git log -1`.
