# Handoff · 2026-12-27 15:00 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**.
The physics layer is unchanged: 502 structures, golds, 474 with 4 number sets and 28 with 2. The text layer is rebuilt in `src/physmon/benchmark/v3/`.
**Governing design:** `docs/proposals/m500_v2_freeze_candidate.md` (§1–6 design; §7 decisions after pilot 5b; §8 decisions after pilot 5c). It adds:
- tier M (token-aligned twins, confirmatory) and a compact tier E (descriptive only);
- the D2 attribute contrast (the physics centrepiece), a Q_state readout on every cell, and the 2×2 Q_scene/Q_D2 readouts (object changed × object asked);
- a superset built before the freeze; pilots may only select subsets.
**A5 roles drawn once** (`docs/registry/v2/g1/m500_v2_roles.json`): 254 FIRST_USE / 248 CHECK_LATER over 437 relatedness clusters. The lock (`seal_policy.json` v2) clears only the 78 fixed FIRST_USE structures until the freeze.
**Owner rule:** perfect everything on the 10 pilot structures, then only scale up. There will be no further redo of the dataset.
**Pilots on the 10 structures:**
- Pilots 5, 5b and 5c are committed, and two adversarial reviews are recorded.
- Pilot 5d (all fixes from review 2 and §8) is built: 69,934 tier-M cells and 60 tier-E cells; 15/15 gates pass. It is not yet committed.
- The spares simulation (J15.1-155) found that no spare structures are needed. The C/K top-up (F13) is required.
New judge families and the human study are PARKED (owner); the human study comes at the very end.

## Running now
* Pilot 5d worker (Sonnet): its final pytest is running. Outputs are in `/scratch/pabitra/physmon/m500_v2/pilot_5d/` and `results/m500_v2/pilot_5d/`. It does not commit.
* A third adversarial check (fresh Opus, read-only) of only the items fixed in 5d.

## Next steps, in order
1. Accept 5d: run my own pytest; apply any cheap fixes from the third check. Commit, then freeze the cell schema.
2. GPT requalification bank v6 (`docs/validation/v2/llm_panel/qualification_protocol_v4_draft.md`): at least 80 items, at least 50 defects, keys checked independently. Freeze judge prompt v4, then run at the exam's effort.
3. Turn `docs/registry/v2/g1/paradigm_pilot_rules_draft.md` into an amendment before the first GPU job.
4. First scale-up batch (10 fixed FIRST_USE structures), then the paradigm pilot (Qwen2.5-7B, Llama-3.1-8B) via Slurm.
5. Scale up the rest in batches of 10. This includes the F5 formula removal, the F13 C/K top-up (about 250 C and 150 K), and topping up thin domains to at least 20.
6. Final exam (GPT votes, Claude advisory, no repairs), the F15 rerun and the release lock.
7. A dated revision of the plan of record.

## Open decisions
* Merge of `atharv/m500-b25` into main (owner).

## Do not
* Run any model on m500_v1, or on any m500_v2 structure other than the 78 fixed ones before the freeze (the seal lock enforces this at registration).
* Rerun the A5 draw. `s309` refuses to overwrite its output.
* Use `systemd-run --user` or nohup for long jobs (Linger=no). Use Slurm (min 4 CPUs).
* Modify frozen files (`g1_frozen_files_sha256.json`, including `s170`), committed `data/v2/dataset/*`, banks v3-v5, or earlier spec modules.
* Log out of, or copy, the Codex login. Run more than 2 subagents at a time. Propose new judge families or humans now (parked).

## Credentials and external state
* Codex: `CODEX_HOME=/scratch/pabitra/physmon/codex_home` (in ~/.bashrc), logged in again 2026-12-23. Test with `codex exec --skip-git-repo-check --sandbox read-only "say ok"`.
* Models for runs: `${PHYSMON_MODEL_ROOT}` = `/scratch/pabitra/models`. Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct are complete (15 GB each).
  - **Qwen3-8B there is a 100 KB stub.** Download it before any Qwen3 run.
  - A full Qwen3-8B copy in `/scratch/pabitra/rift/models/Qwen3-8B` belongs to another project; read only its tokenizer.

## Last journal entry and last commit
J15.1-155; see `git log -1`.
