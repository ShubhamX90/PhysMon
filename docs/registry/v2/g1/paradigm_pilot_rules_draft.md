# Paradigm pilot: decision rules written before it runs (draft; SUPERSEDED by amendment A6 in freeze/amendments.md, 2026-12-27)

Written 2026-12-27, before any m500_v2 model output exists. This follows freeze candidate §4 step 3. The pilot exists
so that the frozen design is shown to produce measurable behaviour in the models under study before 502 structures are
built and judged. It may only **select subsets of the superset** by the rules below. It never changes what is built.

## Population (cleared by the seal lock; nothing from CHECK_LATER)

- The 10 text-pilot structures (pilot 5 superset).
- 10 further fixed-FIRST_USE structures (M0 / UPGRADED_V1 lineage). They are built as the first scale-up batch, chosen
  by seed 20261207 within difficulty bands so that the 20 cover low / mid / high as far as the fixed set allows.
- What the pilot cannot certify: high-band behaviour if fewer than 3 high-band structures are available, and anything
  about CHECK_LATER.

## Models and runs

- Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (HF backend, bf16, study dtype); Qwen3-8B (thinking off) if time
  allows.
- Direct-answer and reason-then-answer formats; k = 8 samples per cell; middle value plus the two extreme values.

## Decisions the pilot may make, and only these

| # | Decision | Rule (fixed now) |
|---|---|---|
| P1 | Mechanism regime per model | **Direct-answer Q_state** if Q_state accuracy (within tolerance, R and N cells pooled) is ≥ 0.80 in ≥ 14 of 20 structures; otherwise the **T2 reasoning regime** with gold-trace prefixes |
| P2 | Final-answer direct regime usable for behaviour | Only if direct final-answer accuracy on no-cue is ≥ 0.40 in ≥ 10 of 20 structures; otherwise behaviour uses reason-then-answer only |
| P3 | Samples per cell k for G3/G4 | From the power simulation rerun with the pilot's per-cell variance (rule of the plan's v2.2 simulation, unchanged); never below 24 |
| P4 | Primary model | The plan's G2 primary-model rule, unchanged; the pilot only supplies the inputs that rule already names |
| P5 | Clause sets that models do not understand (added 2026-12-27, after pilot 5d, before any model output) | Tier M carries timing state in 50 fixed clause sets. Some are terse, e.g. "the change saw undoing, redoing, undoing, then measurement". For each clause set with at least 40 pilot cells, compute Q_state accuracy pooled over models and formats on R, D0, D1 and D2 cells. A set is **excluded from confirmatory cells** if its accuracy is more than 0.25 below the median of the sets with the same state (persist, undo, redo, redo-undo). If the median of a whole state is below 0.50 in every model, that state's contrast is reported as descriptive only. The excluded sets are listed in the amendment before any CHECK_LATER run. No text is changed, and N twins of excluded sets are excluded with them. |

## Fixed a priori (the pilot does NOT choose these)

- The primary similarity level for mechanism work is **same kind**, the harder level (a hypothesis-driven choice). Both
  levels are kept for behaviour.
- All 5 + 2 values, both instances, all kinds and all controls stay in the dataset.
- The gatekeeping order (binding, D2, state tracking, C/K) and the cluster unit.

## Feasibility checks (pass/fail, no selection)

1. Every templated prompt's token spans match the stored spans (all three tokenizers).
2. Parse rate of the answer line ≥ 0.95 in each format. If it is lower, the parser is fixed on the pilot records and
   the fix is recorded. The data is not changed.
3. Foil matching and the multimodality guard run on real outputs without errors.
4. A linear probe for role on tier-M twins (last prompt token, Qwen, 5 layers) is reported as a diagnostic. It decides
   nothing.

## Firewall

- Pilot records are FIRST_USE exploration data. They never enter G4 confirmation.
- The dataset text is not edited because of pilot behaviour. A defect the pilot reveals, such as a physics error found
  in an output, goes to the final exam, which drops the item. It is never repaired.
