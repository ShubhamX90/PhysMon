# Handoff · 2026-12-29 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**: 502 structures, with the text layer in `src/physmon/benchmark/v3/`.

**Roles (A5):** 254 FIRST_USE / 248 CHECK_LATER. The seal clears only the 78 fixed FIRST_USE structures until the freeze.

**Built and accepted: 30 structures.**
- Pilot 5d (10) and batch 1 (10): 27/27 gates after A12.
- Batch 2 (10): run 1 passed 23/27; run 2 passed 27/27 (manifest `ecad91dc…`).

**Scale-up:** follows `docs/registry/v2/g1/m500_v2_batch_order.json` (b02 to b50).
- The construction rules are rules 1 to 10 in `amendments.md`: the A12 addendum and A12 addendum 2.
- Run `scripts/v3/s335_batch_precheck.py --batch bNN` before every full build.
- Build jobs need `--mem=96G` and `PYTHONNOUSERSITE=1`.

**External problems (A10/A11):**
- EPC-D has been screened: 28/90 accepted.
- EPC-C uses the quota rule in A10 addendum 2.
- Block 2 is about 89 structures, adapted in the committed order (`results/m500_v2/external/pool_order.json`).
- The manual is `docs/registry/v2/g1/external_adaptation_manual.md`.

**Owner rules:**
- perfect the 20, then only scale up; no further redo of the dataset;
- take as many problems as possible from external sets;
- no human work until the end, then one physicist review;
- no new judge families.

## Running now
- **GPU paradigm pilot (A6):** six jobs are pending. Qwen is 521067/8/9 and Llama is 521073/4/5, on A100/H100/H200 with 12 h each.
  - They wait because the account's fairshare is used up and the A100 group cap is full.
  - They were registered from the clean worktree `/scratch/pabitra/physmon/wt_submit_cf275998`.
  - When the shards finish, run `s327 collect`, then `s334_paradigm_pilot_analysis.py --runs m500v2_pp_qwen7b_20261228 m500v2_pp_llama8b_20261228`. Then make the P1/P2/P5 decisions and run the P3 power simulation.

## Next steps, in order
1. **Batch 3** (b03, brief modelled on the b02 brief plus rules 4 to 10). Then b04 onwards, one heavy worker at a time.
2. **Block-2 adaptation** in the committed order, EPC cue sentences, EPC-C (after the G4 code freeze) and EPC-N.
3. **A short fresh hostile re-review** of A12 and the first scaled batches.
4. **Then:**
   - the overlap audit (including law plus numbers);
   - the Claude advisory requalification;
   - the final exam (GPT medium);
   - the release checker and hash;
   - the physicist review (A11);
   - the plan-of-record revision.
   - Merging into main is the owner's call.
5. **Commits** go through a Slurm job (`/scratch/pabitra/physmon/fix_env/commit_job.sh`), because background shells die when Claude Code restarts.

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
