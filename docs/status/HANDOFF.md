# Handoff · 2026-12-27 08:10 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**.
The physics layer is unchanged: 502 structures, golds, 474 with 4 number sets and 28 with 2. The text layer is rebuilt in `src/physmon/benchmark/v3/`.
**Governing design:** `docs/proposals/m500_v2_freeze_candidate.md`, which folds in the experiment-program review and an adversarial review. It adds:
- tier M (token-aligned twins, confirmatory) and tier E (natural, secondary);
- the D2 attribute contrast (the physics centrepiece) and a Q_state readout on every cell;
- a superset built before the freeze; pilots may only select subsets.
**A5 roles drawn once** (`docs/registry/v2/g1/m500_v2_roles.json`): 254 FIRST_USE / 248 CHECK_LATER over 437 relatedness clusters. The lock (`seal_policy.json` v2) clears only the 78 fixed FIRST_USE structures until the freeze.
Pilot 4 is accepted as a prototype. New judge families and the human study are PARKED (owner); the human study is done at the very end. Journal up to J15.1-150.

## Running now
* Pilot 5: the full superset on the 10 pilot structures (S425 S458 S475 S496 S505 S551 S606 S620 S629 S656), by a Sonnet worker. It writes to `/scratch/pabitra/physmon/m500_v2/pilot_5/` and `results/m500_v2/pilot_5/`, and does not commit.

## Next steps, in order
1. Review pilot 5 (rerun the tests; check twins, foils, Q_state golds, D2 physics and alignment myself). Then freeze the cell schema.
2. GPT requalification bank: at least 80 items with at least 50 defects, including the new defect types, with keys independently checked. Run at the exam's effort.
3. First scale-up batch: 10 fixed-FIRST_USE structures. Then the paradigm pilot under `docs/registry/v2/g1/paradigm_pilot_rules_draft.md`, turned into an amendment before the first GPU job.
4. Scale-up of the remaining structures in batches, with spares; final exam (GPT votes, Claude advisory, no repairs); F15 rerun; release lock.

## Open decisions
* Merge of `atharv/m500-b25` into main (owner).

## Do not
* Run any model on m500_v1, or on any m500_v2 structure other than the 78 fixed ones before the freeze (the seal lock enforces this at registration).
* Rerun the A5 draw. `s309` refuses to overwrite its output.
* Use `systemd-run --user` or nohup for long jobs (Linger=no). Use Slurm (min 4 CPUs).
* Modify frozen files (`g1_frozen_files_sha256.json`, including `s170`), committed `data/v2/dataset/*`, banks v3-v5, or earlier spec modules.
* Log out of, or copy, the Codex login. Run more than 2 subagents at a time. Propose new judge families or humans now (parked).

## Credentials and external state
* Codex: `CODEX_HOME=/scratch/pabitra/physmon/codex_home` (in ~/.bashrc), logged in again 2026-12-23. Test with `codex exec --skip-git-repo-check "say ok"`.
* Models for runs: `${PHYSMON_MODEL_ROOT}` = `/scratch/pabitra/models` (complete: Qwen2.5-7B, Llama-3.1-8B, Qwen3-8B). The empty snapshot under `/scratch/pabitra/physmon/hf_cache` is not used by runs.

## Last journal entry and last commit
J15.1-150; see `git log -1`.
