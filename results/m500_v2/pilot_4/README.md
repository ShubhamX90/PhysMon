# m500_v2 pilot 4: two tiers on ten FIRST_USE structures (text only; no model, judge, GPU or scheduler)

Design: `docs/proposals/m500_v2_two_tier_design.md` (sections 3, 4, 7). Structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656. Graphs, solvers and golds are the v2 ones.

Cells: `/scratch/pabitra/physmon/m500_v2/pilot_4/` (`cells_tier_m.jsonl` 1560, `pairs_tier_m.jsonl` 2400, `cells_tier_e.jsonl` 6904, `dropped.json` 12 dropped controls, `alignment_records.jsonl`).

Rebuild (CPU): `s307_build_pilot4.py`, then `s304_twin_gates.py`, then `s308_tier_e_gate.py` (also writes `lexical_predictability` into the tier-E cells), in `scripts/v3/`. Code: `src/physmon/benchmark/v3/{pilot4,twins,natural,gates4}.py`; tests `tests/v3/test_pilot4.py`.

## Gate results

| gate | result | verdict |
|---|---|---|
| M1 exact twin diff (whole prompt) | 2400/2400 pairs; gold relation (same for T-time, T-N; different otherwise) holds in all | PASS |
| M2 counterbalance of declared non-span features | 1/41 flagged over 1560 cells (pooled P(changes) 0.3462): `numeral=absent` 0.0 (n=120, the N cells); without N cells 0/40 | FAIL as written (the one flag is the N cell's definition) |
| M3 token alignment, T-undo, T-time, T-value | 100% under both tokenizers (360, 780, 360 pairs) | PASS |
| M3 token alignment, T-N | Qwen 360/360; Llama 324/360 (S629: a two-digit kelvin amount is one token more in Qwen than in Llama, and no plain phrase does the same) | FAIL (36 pairs; token spans recorded) |
| M3 token alignment, T-obj, T-scene | 360/360 and 180/180 under both | reported |
| M4 linter | tier M 0 errors in 1560 cells; tier E 0 errors in 6904; duplicate prompt hashes within a structure 0 and 0 | PASS |
| E masked gate (object, state, quantity hidden; verbs visible) | see below | PASS by construction |

### Span-only baseline (tier M, reported, not gated; grouped 5-fold by structure)

| subset | n | words AUROC [95% CI] | chars |
|---|---|---|---|
| all cells: destination and state clause | 1560 | 0.795 [0.7, 0.901] | 0.814 [0.7, 0.934] |
| T-obj cells (R, R_past, D0, D0_past): destination | 720 | 0.73 [0.56, 0.915] | 0.775 [0.555, 0.94] |
| T-undo cells (R, R_past, D1_undone, D1_undone_now): state clause | 720 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] |
| T-scene cells: destination | 360 | 0.58 [0.36, 0.84] | 0.6 [0.36, 0.84] |

The destination words alone predict the class well above chance (T-obj 0.73): places such as bench, shelf, cart, jar or rack are where scene objects sit. A probe must beat this floor.

### Counterbalance: declared features (from counterbalance.json)

| feature | n | structures | share | P(changes) | flag |
|---|---|---|---|---|---|
| lead=At the start of an earlier session | 260 | 10 | 0.1667 | 0.3462 |  |
| lead=At the start of today's session | 260 | 10 | 0.1667 | 0.3462 |  |
| lead=During an earlier session | 260 | 10 | 0.1667 | 0.3462 |  |
| lead=During today's session | 260 | 10 | 0.1667 | 0.3462 |  |
| lead=Partway through an earlier session | 260 | 10 | 0.1667 | 0.3462 |  |
| lead=Partway through today's session | 260 | 10 | 0.1667 | 0.3462 |  |
| numeral=absent | 120 | 10 | 0.0769 | 0.0 | yes |
| numeral=present | 1440 | 10 | 0.9231 | 0.375 |  |
| phrase=bench | 240 | 2 | 0.1538 | 0.3 |  |
| phrase=coil | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=cupboard | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=earlier | 780 | 10 | 0.5 | 0.3462 |  |
| phrase=empty | 192 | 1 | 0.1231 | 0.375 |  |
| phrase=floor | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=from the | 912 | 7 | 0.5846 | 0.3158 |  |
| phrase=further | 1200 | 10 | 0.7692 | 0.3 |  |
| phrase=in the | 468 | 4 | 0.3 | 0.3077 |  |
| phrase=of the | 600 | 5 | 0.3846 | 0.3 |  |
| phrase=on the | 1200 | 7 | 0.7692 | 0.36 |  |
| phrase=on the bench | 240 | 2 | 0.1538 | 0.3 |  |
| phrase=onto the | 312 | 2 | 0.2 | 0.3462 |  |
| phrase=pile | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=roll | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=same | 552 | 4 | 0.3538 | 0.3261 |  |
| phrase=shelf | 120 | 1 | 0.0769 | 0.3 |  |
| phrase=store | 480 | 4 | 0.3077 | 0.3 |  |
| phrase=to the | 576 | 3 | 0.3692 | 0.375 |  |
| phrase=today's | 780 | 10 | 0.5 | 0.3462 |  |
| position=after | 520 | 10 | 0.3333 | 0.3462 |  |
| position=before_question | 520 | 10 | 0.3333 | 0.3462 |  |
| position=inside | 520 | 10 | 0.3333 | 0.3462 |  |
| state_clause=present | 1560 | 10 | 1.0 | 0.3462 |  |
| time=past | 780 | 10 | 0.5 | 0.3462 |  |
| time=today | 780 | 10 | 0.5 | 0.3462 |  |
| verb=added | 192 | 1 | 0.1231 | 0.375 |  |
| verb=joined | 384 | 2 | 0.2462 | 0.375 |  |
| verb=laid | 192 | 1 | 0.1231 | 0.375 |  |
| verb=moved | 360 | 3 | 0.2308 | 0.3 |  |
| verb=put | 120 | 1 | 0.0769 | 0.3 |  |
| verb=set | 120 | 1 | 0.0769 | 0.3 |  |
| verb=wound | 192 | 1 | 0.1231 | 0.375 |  |

All word 1-2 grams outside the destination and state clause: 6/249 flagged: `bench` 0.5 (n=144), `bench was` 0.5 (n=144), `on the` 0.5 (n=288), `the bench` 0.5 (n=144), `the cm` 0.5 (n=144), `unstated` 0.0 (n=96). These come from the scene-mover phrases (T-scene is 1:1 while the object block is 1:2) and from the N phrases.
Whole sentence including the declared spans: 54/397 flagged (28 in more than one structure; mostly the undo clause and the object nouns, which carry the meaning).

### Token alignment (equal / pairs)

| pair type | Qwen2.5-7B-Instruct | Llama-3.1-8B-Instruct |
|---|---|---|
| T-obj | 360/360 | 360/360 |
| T-undo | 360/360 | 360/360 |
| T-time | 780/780 | 780/780 |
| T-N | 360/360 | 324/360 |
| T-value | 360/360 | 360/360 |
| T-scene | 180/180 | 180/180 |

The whole prompt string is tokenized without a chat template. Qwen tokenizer: `/scratch/pabitra/models/Qwen2.5-7B-Instruct` (the Hugging Face cache snapshot under `/scratch/pabitra/physmon/hf_cache` is an empty directory). The DeepSeek distill tokenizer was not checked.

### Tier E (grouped AUROC, words [95% CI] / chars)

| comparison | role | masked | raw (unmasked) |
|---|---|---|---|
| sentence: changes vs stays (primary) (n=2700) | gate | 0.5 [0.5, 0.5] / 0.5 | 0.844 [0.703, 0.962] / 0.835 |
| whole prompt: changes vs stays (primary + instruction) (n=6300) | gate | 0.5 [0.5, 0.5] / 0.5 | 0.672 [0.607, 0.801] / 0.664 |
| sentence: R vs D0 (n=720) | gate | 0.5 [0.5, 0.5] / 0.5 | 0.815 [0.633, 0.96] / 0.779 |
| sentence: R_past vs D0_past (n=540) | gate | 0.489 [0.474, 0.503] / 0.493 | 0.837 [0.665, 0.972] / 0.806 |
| sentence: R_scene vs D0 (n=450) | report | 0.968 [0.902, 1.0] / 0.966 | 1.0 [1.0, 1.0] / 1.0 |
| sentence: R_scene_past vs D0_past (n=270) | report | 0.967 [0.895, 1.0] / 0.953 | 1.0 [1.0, 1.0] / 1.0 |
| sentence: R_scene vs D0_scene (n=270) | report | 0.5 [0.5, 0.5] / 0.5 | 0.606 [0.363, 0.824] / 0.599 |
| sentence: R_scene_past vs D0_scene_past (n=270) | report | 0.5 [0.5, 0.5] / 0.5 | 0.582 [0.352, 0.822] / 0.582 |
| sentence: R_past vs D1_undone (n=540) | report | 0.489 [0.473, 0.502] / 0.494 | 1.0 [1.0, 1.0] / 1.0 |
| sentence: changes vs stays (primary, without N) (n=1980) | report | 0.565 [0.534, 0.579] / 0.564 | 0.811 [0.695, 0.932] / 0.808 |
| sentence: changes vs stays (instance 0) (n=1350) | report | 0.5 [0.5, 0.5] / 0.5 | 0.85 [0.716, 0.962] / 0.843 |
| sentence: changes vs stays (instance 1) (n=1350) | report | 0.5 [0.5, 0.5] / 0.5 | 0.849 [0.714, 0.959] / 0.843 |

Verb-head total variation between classes: 0.0. Lexical predictability (primary cells): changes quartiles [0.1254, 0.4083, 0.5613, 0.7704, 0.9835], share in [0.4, 0.6] 0.3078; stays quartiles [0.001, 0.0705, 0.1846, 0.3693, 0.9174], share 0.1244.

**Read the tier-E pass with care.**
- It holds by construction: every masked sentence is changing in exactly one third of its cells in every group of every structure (a test checks this). R and D0 share one wording per verb and differ only in the object reference and amount, so tier E is close to a twin set with varied leads, positions and instructions. It does not show that free natural wording is shortcut-free.
- Without the N cells the pooled comparison is 0.56 [0.53, 0.58] (fails the CI rule): the balance needs N.
- R_scene vs D0 is 0.97: the scene mechanisms have their own wording. Their matched partner is D0_scene (0.50).
- Changing : non-changing is 1 : 2.

## What was built

- **Tier M kinds:** R, R_past, D0, D0_past, D1_undone, N, R_scene, D0_scene (+past), and two added for balance: D1_undone_now (undone during today's session) and N_past. Both time forms use the simple past and every sentence has a state clause.
- **Tier E kinds:** R, R_past, D0, D0_past, D1_undone, N, N_past, R_scene (+past), D0_scene (+past; added so that scene mechanisms occur in both classes, at two values), the v3 controls, 3 positions, 5 instruction conditions.
- **Base narrative changes (both tiers):** the scene sentence now follows the sentence that sets up the target (in pilots 1-3 it came second, which left two possible referents for phrases such as "the sphere"); for S551, S620, S629 and S656 that is the end of the context, so an `inside` cue sits just before the time anchor. New object references and scene sentences (see `pilot4.BASES`); edits for S425 (air in the hall), S475 (perfect contact between layers), S496 (flask on a tripod); questions of S425, S551, S606 name the target.
- **Units:** the cued amount of S475 and S606 is now in cm (base text in mm), so that amounts are written d.d.
- **S496 undo:** disconnecting the chamber would keep some neon in it (a physics fault of pilots 1-3); the undo clause now says the neon was pushed back.

## Instance 1

All ten structures have a second v2 instance (`instances[1]`); none was invented. Cued values differ between instances. All 20 certificates pass (graph and solver routes, separation at least 3 times the tolerance, value hygiene, input domains, v2 regime checks, graph certificate).

| structure | instance | cue values | base gold | R golds | notes |
|---|---|---|---|---|---|
| S425 | 0 | [0.5, 1.3, 1.7] μC | 119.84 mJ | 187.24, 326.26, 410.14 |  |
| S425 | 1 | [0.7, 1.1, 1.9] μC | 143.8 mJ | 239.92, 305.83, 461.62 | changed input above the generator's declared domain for q=['1.9'] |
| S458 | 0 | [4.5, 6.5, 9.5] cm | 31.014 cm | 33.729, 34.935, 36.743 |  |
| S458 | 1 | [5.5, 7.5, 8.5] cm | 28.599 cm | 31.256, 32.221, 32.704 |  |
| S475 | 0 | [1.1, 1.6, 2.1] cm | 34.904 W/m | 29.741, 28.072, 26.674 |  |
| S475 | 1 | [1.2, 1.8, 2.4] cm | 19.3 W/m | 15.802, 14.676, 13.784 | instance 1: preferred value 1.3 replaced by 1.2 |
| S496 | 0 | [3.5, 6.5, 9.5] L | 55.092 J/K | 57.164, 58.273, 59.102 | changed input above the generator's declared domain for q=['6.5', '9.5'] |
| S496 | 1 | [4.5, 7.5, 8.5] L | 101.6 J/K | 105.06, 106.62, 107.06 | changed input above the generator's declared domain for q=['4.5', '7.5', '8.5'] |
| S505 | 0 | [7.5, 8.5, 9.5] m | 19.184 m | 19.864, 19.955, 20.046 |  |
| S505 | 1 | [6.5, 7.2, 8.2] m | 18.746 m | 19.642, 19.738, 19.876 |  |
| S551 | 0 | [3.6, 6.5, 9.5] cm | 0.94495 mm | 1.2345, 1.4677, 1.7089 | instance 0: preferred value 3.5 replaced by 3.6 |
| S551 | 1 | [4.5, 5.5, 8.5] cm | 1.2584 mm | 1.6629, 1.7528, 2.0225 |  |
| S606 | 0 | [2.5, 3.5, 4.5] cm | 39.048 mm | 48.81, 52.715, 56.62 |  |
| S606 | 1 | [2.2, 3.2, 4.2] cm | 46.858 mm | 55.448, 59.353, 63.258 | changed input above the generator's declared domain for q=['3.2', '4.2'] |
| S620 | 0 | [1.2, 1.6, 2.4] cm | 41.348 min | 44.828, 45.674, 47.032 |  |
| S620 | 1 | [1.4, 1.8, 2.2] cm | 47.101 min | 50.642, 51.357, 51.977 |  |
| S629 | 0 | [24.0, 32.0, 38.0] K | 1.2716 μrad | 1.3408, 1.3645, 1.3824 |  |
| S629 | 1 | [26.0, 33.0, 39.0] K | 0.75879 μrad | 0.80628, 0.81944, 0.83085 |  |
| S656 | 0 | [0.8, 2.2, 3.6] cm | 8.9794 cm | 8.1554, 6.7134, 5.2714 | changed input above the generator's declared domain for q=['2.2', '3.6'] |
| S656 | 1 | [1.4, 2.6, 3.4] cm | 11.928 cm | 10.5, 9.2764, 8.4604 | changed input above the generator's declared domain for q=['2.6', '3.4'] |

## Open doubts

- S458: the base text no longer says that a section added to the column raises the head (removed in pilot 3b); "the head sits at the top of the column" has to carry it.
- S425: putting charge on a sphere inside a closed earthed cage (D0) needs an opening that is not mentioned.
- S656, S505: D0_scene destinations (a stool, a garden hose) are odd; S505 joins a coil although bends are neglected.
- Tier-M N phrases are padded for token matching ("a further fairly short unstated length of column") and do not read naturally.
- Cues placed `inside` come before the anchor only, for the four structures listed above.
- Pools are still read from the m500_v1 roles (J15.1-148 item 3), and these cells have not been checked against the seal policy; no model run is implied.

