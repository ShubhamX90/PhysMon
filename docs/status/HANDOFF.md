# Handoff · 2026-12-27 06:40 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 (502 ready, 251/251 roles) is FROZEN as a record (tag `m500_v1-frozen`, J15.1-138). No model may run on it.
The hostile review (`docs/reviews/m500_v1_hostile_review_and_fix_plan.md`) found blockers: surface shortcuts, a non-independent panel, and self-flagging controls.
The fixed dataset is **m500_v2**, built in the new text layer `src/physmon/benchmark/v3/`. The physics layer (graphs, golds) is unchanged.
The teammate's pilots 1-3c (J15.1-139..144) were all on 10 FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656.
**Decision J15.1-145: two tiers** (`docs/proposals/m500_v2_two_tier_design.md`). Tier M = token-aligned minimal twins (mechanism); tier E = natural sentences (behaviour). Instance 1 for all structures.
New judge families and the human study are PARKED (owner, 2026-12-27); the human study is done at the very end. Journal up to J15.1-145.

## Running now
Pilot 4 (see next steps), once started; check the journal.

## Next steps, in order
1. Pilot 4 on the same 10 structures: tier M generator plus gates (exact twin diff, counterbalance, token alignment under Qwen2.5-7B
   `/scratch/pabitra/physmon/hf_cache` and Llama-3.1-8B `/scratch/pabitra/models/Llama-3.1-8B-Instruct`, span-only baseline), tier E per pilot 3b
   under the masked frame gate, and instance 1.
2. Scale up in batches of 10 (F5 formulas and F13 C/K top-ups per batch).
3. Final exam (GPT votes, Claude advisory, fresh instances, no repairs after it).
4. F15 overlap audit, then F12 re-draw (amendment A5), then F10 release and CHECK_LATER guard. Only then any model run.

## Open decisions
* Merge of `atharv/m500-b25` into main (owner).

## Do not
* Run any model on m500_v1 or m500_v2, or inspect CHECK_LATER results (none exist).
* Use `systemd-run --user` or nohup for long jobs (Linger=no). Use Slurm (compute QoS min 4 CPUs).
* Modify frozen files (`g1_frozen_files_sha256.json`), committed `data/v2/dataset/*`, `data/v2/runs/*`, banks v3-v5, or earlier spec modules.
* Log out of, or copy, the Codex login. Run more than 2 subagents at a time. Propose new judge families or humans now (parked).

## Credentials and external state
* Codex: `CODEX_HOME=/scratch/pabitra/physmon/codex_home` (in ~/.bashrc), re-logged in 2026-12-23 22:12. Test with
  `codex exec --skip-git-repo-check "say ok"`; `codex login status` does not check the token.
* `envs/node` repaired 2026-12-23; use `envs/toolchain/node-v22.23.5-linux-x64/bin/npm`.

## Last journal entry and last commit
J15.1-145; see `git log -1`.
