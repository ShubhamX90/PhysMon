# Handoff · 2026-12-28 17:15 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**: 502 structures, with the text layer rebuilt in `src/physmon/benchmark/v3/`.

**Roles (A5):** 254 FIRST_USE / 248 CHECK_LATER. The seal (`seal_policy.json` v2, `seal.py`) clears only the 78 fixed FIRST_USE structures until the freeze.

**Built:** 20 structures, pilot 5d (10) and batch 1 (10). They carry every fix from four hostile reviews, the last being A12 (J15.1-165): 27 of 27 gates in both builds, 112 tests passing, golds checked cell by cell.
- **The construction rules for the other 482** are in the A12 addendum in `amendments.md`: lexical uniqueness of place and scene nouns, one participle per structure, K_out considered for every K structure, gates run once per batch.

**External problems (A10/A11):**
- Block 2 is about 89 structures, drawn from OpenStax, UGPhysics and PHYSICS-Verified in the committed order (`results/m500_v2/external/pool_order.json`).
- EPC has three parts: EPC-D (development, 90 candidates in `epc_d_sample.json`), EPC-C (after the G4 code freeze, firewalled) and EPC-N (written blind).
- The manual is `docs/registry/v2/g1/external_adaptation_manual.md`.

**Owner rules:**
- perfect the 20, then only scale up; no further redo of the dataset;
- take as many problems as possible from external sets;
- no human work until the end, then one physicist review;
- no new judge families.

## Running now
- **EPC-D screening worker** (Sonnet), with the brief `epcd_brief.md` in the session scratchpad. Its outputs are `src/physmon/benchmark/v3/epc_d_specs.py`, `scripts/v3/s331_epc_d_screen.py`, `results/m500_v2/external/epc_d_{records.json,yield.md}`, `tests/v3/test_epc_d.py`, and the status file `/scratch/pabitra/physmon/m500_v2/epc_d/STATUS.md`. It does not commit.
- **Pilot plans** (s327 plan, job 520630): run ids `m500v2_pp_qwen7b_20261228` and `m500v2_pp_llama8b_20261228`, written to `data/v2/runs/<id>/`.

## Next steps, in order
1. **Commit and push** the A12 rebuild and the pilot plans. Pre-commit lint takes about 24 min, so run it in the background. Leave out `activations/` and `results/infrastructure/model_smoke/...`, which are not ours.
2. **Register both runs and submit the GPU pilot:**
   - `s173 register --run-id <id> --runner scripts/v3/s327_m500v2_run.py`;
   - `s173 submit-run`, which needs a clean worktree with HEAD pushed.
   - Check free GPUs first (memory: check free GPUs).
   - Then `s327 collect`, and the A6 analysis (parse rate ≥ 0.95, the paradigm decision).
3. **Review the EPC-D report**, fix the EPC-C draw size, and commit.
4. **Block-2 adaptation** in the committed order, then scale up the other 482 in batches of 10 under the A12 rules. Then a short fresh re-review of the first scaled batch.
5. Then:
   - the overlap audit;
   - the final exam (GPT medium, after the Claude advisory requalification);
   - the release checker and hash;
   - the physicist review (A11);
   - a dated revision of the plan of record.
   - Merging into main is the owner's call.

## Do not
- Run any model on m500_v1, or on any m500_v2 structure other than the 78 fixed ones before the freeze.
- Rerun the A5 draw or the s325 order (any change needs an amendment).
- Use `systemd-run --user` or nohup for long jobs (Linger=no). Use Slurm (min 4 CPUs, always pass `--time`).
- Modify frozen files (`g1_frozen_files_sha256.json`), `data/v2/dataset/*`, banks v3–v6, or earlier spec modules. The cell schema is frozen: fields may only be added.
- Log out of, or copy, the Codex login.
- Run more than 2 subagents at a time, or 1 when a heavy worker is running.
- Read external candidates out of the committed order.
- Install big environments into home. Home is at 36.7 of 40 GB.

## Credentials and external state
- **Codex:** `CODEX_HOME=/scratch/pabitra/physmon/codex_home`. Test with `codex exec --skip-git-repo-check --sandbox read-only "say ok"`.
- **vLLM env:** `/scratch/pabitra/physmon/envs/physmon-vllm` (rebuilt 2026-12-28: vLLM 0.33.0, torch 2.14.0+cu130). Scratch is purged from time to time; check it before each GPU run.
- **Models:** `/scratch/pabitra/models` has Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, complete and verified against their manifests on 2026-12-28. If a purge deletes files, restore them with `scripts/v3/s332_restore_model_files.py`; Llama needs `HF_TOKEN_PATH=~/.cache/huggingface/token`. Qwen3-8B is a stub; download it before any Qwen3 run.
- **External snapshots:** `/scratch/pabitra/physmon/external_sources/` (not in git; hashes are in the manifest).
- **Ruff:** `~/.conda/envs/physmon/bin/ruff`.

## Last journal entry and last commit
J15.1-165; last commit 9d10e48b (the J15.1-165 work is not yet committed).
