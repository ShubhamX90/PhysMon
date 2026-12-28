# Handoff · 2026-12-28 08:00 IST · Claude Opus 5.5 main session (owner Shubham), branch atharv/m500-b25

## State in one paragraph
Stage 15, dataset step. m500_v1 is FROZEN as a record (tag `m500_v1-frozen`); no model may run on it. The fixed dataset is **m500_v2**: 502 structures, with the text layer rebuilt in `src/physmon/benchmark/v3/`.

**Roles (A5):** 254 FIRST_USE / 248 CHECK_LATER. The seal (`seal_policy.json` v2, `seal.py`) clears only the 78 fixed FIRST_USE structures until the freeze.

**Built so far:** 20 structures, pilot 5d (10) and batch 1 (10).
- Batch 1 was committed in c46360e6, with amendments A6–A9, the review status file and the release and seal plan.
- The **rebuild of the 20 with every review fix** (the `fix20` brief) is in progress. All 10 items are edited in source; the final builds, gates and tests are running as Slurm CPU jobs.

**Owner rules:**
- perfect the 20, then only scale up; no further redo of the dataset;
- take as many problems as possible from external sets;
- no human work until the end, then one physicist review;
- no new judge families.

**New on 2026-12-28 (J15.1-163):**
- **A10:** block 2 (about 89 structures: 29 thin-domain, 30 high-school, 30 hard), built on base problems drawn by seed from OpenStax, UGPhysics and PHYSICS-Verified, plus the external test set EPC (EPC-D / EPC-C / EPC-N). The committed order is in `results/m500_v2/external/pool_order.json`: 6,758 eligible candidates, metadata only. The manifest is `docs/registry/v2/g1/external_sources_manifest.json` and the manual is `docs/registry/v2/g1/external_adaptation_manual.md`.
- **A11:** human steps are replaced by firewalled agents and mechanical checks; one pre-registered physicist review comes at the end.
- **Pilot subsample selector:** `pilot_select.py` and `s326`, tested. On the current builds it picks 4,382 cells, with every clause-set state at 66 or more (the rule is 40). It must be rerun on the final builds and then committed.

## Running now
- Rebuild worker (Sonnet, agent a7ac7c7f5f37ba040). Builds, gates and pytest run as Slurm CPU jobs, with logs in `/scratch/pabitra/physmon/m500_v2/`. It does not commit.

## Next steps, in order
1. **Review the rebuild report:** the A8.1 and A8.2 numbers, the tier-E classifier, the three extra word changes (S496, S475, S606: place words only, golds unchanged), the cause of the twins-alignment test failure, and tests and ruff. Then commit in the background (pre-commit lint takes about 24 min), and push.
2. **Fresh hostile review of the 20** (Opus, read-only), with the brief `review4_brief.md` in the session scratchpad.
3. **Runner worker** (Sonnet), with the brief `runner_brief.md` in the scratchpad: s327 (m500_v2 runner, exact templated input), registration through the seal, and the recall probes (s329). Then the GPU paradigm pilot via Slurm (Qwen2.5-7B, Llama-3.1-8B).
4. **EPC-D feasibility** (30 candidates per source, in the committed order) and block-2 adaptation, under the manual.
5. Scale up the other 482 in batches of 10 (C/K top-up, F5, instance 1). Then the overlap audit, the final exam (GPT medium, after the Claude advisory requalification), and the release checker and hash.
6. A dated revision of the plan of record. Merging into main is the owner's call.

## Do not
- Run any model on m500_v1, or on any m500_v2 structure other than the 78 fixed ones before the freeze.
- Rerun the A5 draw or the s325 order (any change needs an amendment).
- Use `systemd-run --user` or nohup for long jobs (Linger=no). Use Slurm (min 4 CPUs).
- Modify frozen files (`g1_frozen_files_sha256.json`, including s170 and generation.py), `data/v2/dataset/*`, banks v3–v6, or earlier spec modules. The cell schema is frozen: fields may only be added.
- Log out of, or copy, the Codex login.
- Run more than 2 subagents at a time, or 1 when a heavy worker is running.
- Read external candidates out of the committed order.

## Credentials and external state
- **Codex:** `CODEX_HOME=/scratch/pabitra/physmon/codex_home`. Test with `codex exec --skip-git-repo-check --sandbox read-only "say ok"`.
- **Models:** `/scratch/pabitra/models` has Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct. Qwen3-8B there is a stub; download it before any Qwen3 run.
- **External snapshots:** `/scratch/pabitra/physmon/external_sources/` (not in git; hashes are in the manifest).
- **Ruff:** `~/.conda/envs/physmon/bin/ruff`.

## Last journal entry and last commit
J15.1-163; last commit c46360e6 (the J15.1-163 work is not yet committed).
