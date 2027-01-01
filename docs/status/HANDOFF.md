# Handoff · 2027-01-01 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**: 502 structures, with the text layer in `src/physmon/benchmark/v3/`.

**Roles (A5):** 254 FIRST_USE / 248 CHECK_LATER. The seal clears only the 78 fixed FIRST_USE structures until the freeze.

**Built and accepted: 120 structures (pilot 5d, b01 to b05 as `_r2`, b06 run 2 `b5b93c8a…`, b07 to b11; registry `docs/registry/v2/g1/m500_v2_accepted_builds.json`, checked by `scripts/v3/s343_accepted_builds_check.py`).**
- **The renamed `_r2` builds are the current versions** (A12 addenda 7, 11 and 12), with manifests in addendum 12. They include the A03 exact-notation fix found by the stated-inputs check s339.
  - The old builds are kept on disk and reproduce from commit 829fc296.
  - s339 is a standing check: the only allowed violations are the no-cue comparison twins.
- The current tree builds the `_r2` versions.
- **Pooled first-110 check (s336, two-sided):** passes. A8.1 0.497 and 0.499, CIs include 0.5; A8.2 0.786 (limit 0.816). `results/m500_v2/pooled/first_110.json` (first_80.json kept).
  - The binding check is the pooled check on the release; next pooled run after b15.

**Construction rules:** rules 1 to 19 in `amendments.md` (the A12 addendum and addenda 2 to 18; rule 19: foils, printed-equals-read numerals and the K margin checked by s335 before any build).
- **Gate readings (A12 addendum 14):** `k_margin` reads a K that holds below its boundary on that side; A8.1 has a batch-level below-chance branch (role-flipping attribute words removed must give chance). The pooled s336 check runs with the branch off. Both recomputed byte-identically on all accepted builds.
- Rule 17: textbook units.
- Rule 18: every content word inside attribute names is role-balanced. Regenerate the deficit table and noun list for each batch (b11's: `/scratch/pabitra/physmon/m500_v2/b11/`). From b10: value windows at least 3× wide where margins and physics allow (addendum 16).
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
  - Llama reasoning fails at every budget (0.764 at 4,096; A6 addendum 5), so it is reported as failing check 2 for reasoning.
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
- Nothing. **Scale-up is paused (A12 addendum 18)** until rule 20 on scene-noun naturalness is written, tested on the accepted nouns and added to s335. Then b12 = order[100:110], brief from `b11/brief.md`. Identity rebuilds at most two at a time. Submit CPU jobs with `--partition=compute`.
- **Llama budget probe: DONE** (A6 addendum 5). Llama fails check 2 for reasoning at every budget (0.764 at 4,096), so it is reported as failing; its budget is 4,096 if it runs.

## Next steps, in order
1. **Rule 20 (scene-noun naturalness)**: word-frequency floor and object–place fit, measured on the 120 accepted structures, added to s335; then b12 onwards, one heavy worker at a time, with a pooled check after every 5 batches (next after b15). Physicist flagged items: `docs/registry/v2/g1/physicist_review_list.md`.
2. **G2 preparation:**
   - Qwen3-8B is downloaded and verified (job 523800).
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
J15.1-192. The commit is the one that carries this handoff; the last earlier one is 0c789fd8.
