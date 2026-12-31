# Handoff · 2026-12-31 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**: 502 structures, with the text layer in `src/physmon/benchmark/v3/`.

**Roles (A5):** 254 FIRST_USE / 248 CHECK_LATER. The seal clears only the 78 fixed FIRST_USE structures until the freeze.

**Built and accepted: 60 structures (pilot 5d and b01 to b05).**
- **The renamed `_r2` builds are the current versions** (A12 addenda 7, 11 and 12), with manifests in addendum 12. They include the A03 exact-notation fix found by the stated-inputs check s339.
  - The old builds are kept on disk and reproduce from commit 829fc296.
  - s339 is a standing check: the only allowed violations are the no-cue comparison twins.
- The current tree builds the `_r2` versions.
- **Pooled first-60 check (s336):** A8.2 passes. A8.1 is borderline on one text (sentence without lead); see addendum 12.
  - The remaining signal is words inside attribute names with fixed roles. **Rule 18** balances them through future batches, using their deficit roles.
  - The binding check is the pooled check on the release, run every 5 batches.

**Construction rules:** rules 1 to 18 in `amendments.md` (the A12 addendum and addenda 2 to 11).
- Rule 17: textbook units.
- Rule 18: every content word inside attribute names is role-balanced. The deficit table is `/scratch/pabitra/physmon/m500_v2/rename/deficit_table.json`.
- Run `scripts/v3/s335_batch_precheck.py --batch bNN` before every full build. Build jobs need `--mem=96G` and `PYTHONNOUSERSITE=1`.

**Paradigm pilot (A6): DONE, decisions recorded (A6 decision entry).**
- Both models (Qwen2.5-7B, Llama-3.1-8B), 232,160 records each, graded with parser v2 (`graded_records_v2.jsonl.gz`).
- **Decisions:**
  - T2 reasoning regime for both models.
  - Direct finals are not usable.
  - k = 24.
  - No clause set is excluded; redo_undone is descriptive only.
  - P4 is decided by the G2 rule.
- **Check 2:**
  - Qwen reasoning passes (0.970).
  - Llama reasoning fails (0.699) because outputs run out of budget. G2/G3 must give Llama a longer budget, or report it failing.
- **No-cue comparison twins are unanswerable by construction.** They are excluded from every no-cue pool by `src/physmon/benchmark/v3/pools.py`; G2 band selection must use `pools.answerable_no_cue`.
- **Pilot-5d structures are near 0 accuracy for both models.** In-band: Qwen 7/20, Llama 5/20.
- **G3/G4 grading contract to-dos (A6 addendum 2):**
  - accept any convertible unit;
  - a v3 normaliser wrapper (μ spacing, `^\circ` newline swallow);
  - a clearer format reminder.

**External problems (A10/A11):**
- EPC-D: 28/90 accepted.
- EPC-C: quota rule in A10 addendum 2.
- Block 2: about 89 structures, in the committed order (`results/m500_v2/external/pool_order.json`).
- Manual: `docs/registry/v2/g1/external_adaptation_manual.md`.

**Owner rules:**
- Perfect first, then only scale up; no further redo of the dataset.
- Take as many problems as possible from external sets.
- No human work until the end, then one physicist review.
- No new judge families.

## Running now
- **Llama reasoning-budget probe** `m500v2_bp_llama8b_20261231` (A6 addendum 4):
  - H200 job 523909, with H100 (523911) and A100 (523913) copies pending. The spec is on branch `probe/bp-llama-20261231` (6dfbc60d) in worktree `/scratch/pabitra/physmon/wt_submit_cf275998`.
  - **When it is done:**
    1. Collect it from that worktree, as the pilot was.
    2. Run s338 for parser v2.
    3. Compute the parse rate at B in {1536, 2048, 3072, 4096}, from n_generated_tokens ≤ B and COMPLETE.
    4. Apply the rule and record the budget.
    5. Copy the run dir to this branch.

## Next steps, in order
1. **b06** (`order[40:50]`). The brief is `/scratch/pabitra/physmon/m500_v2/b06/brief.md` and includes rules 17 and 18. Then b07 onwards, one heavy worker at a time, with a pooled check after every 5 batches (next after b10).
2. **G2 preparation:**
   - Qwen3-8B is downloaded and verified (job 523800).
   - Set a reasoning budget so that Llama passes check 2.
   - Band selection uses `pools.answerable_no_cue`.
   - Count how many structures are in band once enough batches exist.
3. **Block-2 adaptation** in the committed order, EPC cue sentences, EPC-C (after the G4 code freeze) and EPC-N.
4. **A short fresh hostile re-review** of A12 and the first scaled batches.
5. **Then:**
   - overlap audit;
   - Claude advisory requalification;
   - final exam (GPT medium);
   - release checker and hash;
   - physicist review (A11), which also covers the list in addenda 10 and 11 (S228 "W/m²K", D2 names, S212);
   - plan-of-record revision.
   - Merge into main is the owner's call.
6. **Commits** go through a Slurm job (`/scratch/pabitra/physmon/fix_env/commit_job.sh`, message in `commit_msg.txt`). The lint takes about 25 minutes.

## Do not
- Run any model on m500_v1, or on any m500_v2 structure other than the 78 fixed ones before the freeze.
- Rerun the A5 draw or the s325 order; any change needs an amendment.
- Use `systemd-run --user` or nohup (Linger=no). Use Slurm (min 4 CPUs, always pass `--time`).
- Modify frozen files (`g1_frozen_files_sha256.json`), `data/v2/dataset/*`, banks v3–v6, `reasoning_contract_v2.py` or earlier spec modules. The cell schema is frozen: fields may only be added.
- Log out of, or copy, the Codex login.
- Run more than 2 subagents at a time, or 1 when a heavy worker is running.
- Read external candidates out of the committed order.
- Install big environments into home (36.7 of 40 GB used).

## Known open issue
- `tests/v2/test_count_units_and_dry_run.py::...[m0_v2]` fails only inside the full tests/v2 suite, on HEAD and on cf275998 alike. It passes alone, so this is pre-existing test pollution. A separate task was suggested.

## Credentials and external state
- **Codex:** `CODEX_HOME=/scratch/pabitra/physmon/codex_home`. Test with `codex exec --skip-git-repo-check --sandbox read-only "say ok"`.
- **vLLM env:** `/scratch/pabitra/physmon/envs/physmon-vllm` (vLLM 0.33.0, torch 2.14.0+cu130). Scratch is purged from time to time; check before each GPU run.
- **Models:** `/scratch/pabitra/models` has Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct. Restore them with `scripts/v3/s332_restore_model_files.py`. Qwen3-8B is complete (verified 2026-12-31).
- **GPU:** gpunode7 is the only H200 node and is flaky. H200 QoS allows at most 2 submitted jobs per user.
- **External snapshots:** `/scratch/pabitra/physmon/external_sources/`.
- **Ruff:** `~/.conda/envs/physmon/bin/ruff`.

## Last journal entry and last commit
J15.1-184. The commit is the one that carries this handoff; the last earlier one is 7f785772.
