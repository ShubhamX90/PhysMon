# m500_v2 pilot 5b: cell schema `m500_v2-cell-1` on ten FIRST_USE structures (text only; no model, judge, GPU or scheduler)

Follows the review of pilot 5 (`results/m500_v2/pilot_5/`, kept; its code is copied to
`/scratch/pabitra/physmon/m500_v2/pilot_5/code_snapshot/`).

Release: `/scratch/pabitra/physmon/m500_v2/pilot_5b/` (`manifest.json` lists every file). Second build for the byte-identity
gate: `pilot_5b_rebuild/`. Exam packets: `pilot_5b/exam_packets/packets.jsonl`. Code:
`src/physmon/benchmark/v3/{superset,superset_spec,superset_checks,superset_schema,release}.py`,
`scripts/v3/{s310_build_pilot5,s311_pilot5_gates,s313_exam_packets}.py`, `tests/v3/test_pilot5.py`.

Cells: tier M 23865, tier E 18720.

## Gates

| gate | result | verdict |
|---|---|---|
| premises_certificates | 20/20 certificates; D2 graph certificate 20/20; 87284 premise tags, 0 cells missing one | PASS |
| domain | 196/196 changed inputs inside the domain used | PASS |
| twin_diff | 65244/65244 twin pairs (final and Q_state; Q_scene where both have it) | PASS |
| counterbalance | 0/556 feature tests flagged over 17136 cells; 0/4356 N cells without twin | PASS |
| tier_e_share | changing share 1/5 in all 20 structure-instances | PASS |
| controls_linked | 3853/3853 control cells linked to no_cue; 2624 also to an N cell | PASS |
| linter | 0 errors over 42425 sentences (1200 A08 cells: grammar only); 17936 unit checks; base unit stated 20/20 | PASS |
| separation | decisive alternative separated 42852/42852; 8/792 misuse curves separate at fewer than 2 study values | PASS |
| wording_pools | destination, body, tier-E and mover pools 9/9 usable in each half for every structure; leads 8/8; clause triples 8/11 | PASS |
| schema | 0 invalid of 431917 lines (own validator) | PASS |
| sizes | lean cell bytes mean 1008.5, p99 1250, max 2013 (target 2048); release 11.2 MB | PASS |
| roundtrip | 42585/42585 cells rebuilt from the release equal the built ones (builder); every prompt checked against its sha256 | PASS |
| byte_identity | 23 files identical between two builds with different hash seeds; manifest identical | PASS |
| alignment | every tier-M pair type equal length with differing tokens inside the declared slots, three official chat templates | PASS |
| tier_e_masked | run once on the final build; see below | PASS |

## Tier-E masked gate (final; grouped AUROC, words [95% CI] / chars)

| comparison | n | masked | raw |
|---|---|---|---|
| pooled (gated) | 18720 | 0.5 [0.5, 0.5] / 0.5 | 0.913 [0.899, 0.938] / 0.944 |
| whole_prompt (gated) | 18720 | 0.5 [0.5, 0.5] / 0.5 | 0.844 [0.814, 0.897] / 0.849 |
| R_vs_D0 (gated) | 2520 | 0.5 [0.5, 0.5] / 0.5 | 0.767 [0.673, 0.867] / 0.804 |
| R_past_vs_D0_past (gated) | 2520 | 0.5 [0.5, 0.5] / 0.5 | 0.767 [0.672, 0.867] / 0.806 |
| report: R vs D2 | 1680 | 0.5 [0.5, 0.5] / 0.5 | 0.526 [0.289, 0.785] / 0.571 |
| report: R_past vs D2_past | 1680 | 0.5 [0.5, 0.5] / 0.5 | 0.526 [0.289, 0.785] / 0.572 |
| report: R vs D1_undone_now | 1680 | 0.5 [0.5, 0.5] / 0.5 | 1.0 [1.0, 1.0] / 1.0 |
| report: R vs D0 same-kind | 1680 | 0.5 [0.5, 0.5] / 0.5 | 0.637 [0.491, 0.805] / 0.62 |
| report: R vs D0 different-kind | 1680 | 0.5 [0.5, 0.5] / 0.5 | 0.817 [0.67, 0.941] / 0.87 |
| report: R_scene vs D0_scene | 864 | 0.5 [0.5, 0.5] / 0.5 | 0.599 [0.542, 0.839] / 0.495 |
| report: pooled without D2 | 14880 | 0.518 [0.505, 0.526] / 0.518 | 0.925 [0.906, 0.951] / 0.953 |
| report: pooled without N | 16848 | 0.5 [0.5, 0.5] / 0.5 | 0.905 [0.889, 0.931] / 0.937 |

**The pass holds by construction and says only that nothing outside the masked spans predicts the class.** It is not
evidence of naturalness. It was reached by applying the frozen principle of J15.1-141/143 (mask the meaning-bearing span
of each contrast) to the new contrast, and by removing the structure-level class mix:

- The attribute noun is labelled ATTR and masked like OBJ. The review asked for this on D2-family cells. It is applied to
  the attribute span of **every** cell, because masking only the D2 side would leave an `<ATTR>` placeholder that marks D2
  by itself (the object reference is likewise masked on both sides of R vs D0).
- R and D2 share one tier-E wording per realization and differ only in the attribute noun (noun-based wordings).
- Every structure-instance has 1 changing cell in 5: seven values everywhere (held-out included); R_scene and
  R_scene_past use four of the seven per position and wording, rotating.

No wording or mask was changed after this run. "Pooled without D2" is reported, not gated, and its interval excludes 0.5
because removing D2 removes the balance.

Low-predictability subset [0.4, 0.6]: 849/18720 (4.5%); smallest per-kind share 0.0; the confirmatory rule is not met.

Lexical baseline (tier M, declared slots, words AUROC): all factorial cells: change, destination and state clause: 0.917; T-obj cells: destination: 0.759; T-undo/T-redo cells: state clause: 1.0; T-attr cells: change slot: 0.704; T-scene cells: destination: 0.555.

## D2 after the fixes

| structure | sentence (instance 0, realization r0) | why disconnected | dimension match | setting |
|---|---|---|---|---|
| S425 | Early in today's session, the lining inside the sphere on the column was reduced by 0.6 μm, and the same change has been allowed to stand. | The charge of an isolated hollow conductor sits on its outer surface; a lining on the inner surface leaves the outer radius, the capacitance and the charge unchanged, so the stored energy is unchanged. | no (um against uC; a lining has no charge-like attribute that stays out of the energy) | no |
| S458 | Near the start of today's session, the column on the enlarger had 4.9 cm added to its width, and the same change has been kept in place. | The head sits at the top of the column, so the carrier-to-baseboard distance is set by the height of the column; a wider column of the same height leaves the light path, the lens and the negative unchanged. | yes | no |
| S475 | Midway through today's session, the full length of the pipe in the yard was increased by 4.9 mm, and the same change has been left as it was. | The heat lost per metre of a long uniform pipe does not depend on how long the pipe is, so lengthening it, lagging and all, leaves the gold unchanged. | yes | no |
| S496 | Midway through today's session, the flask on the tripod had 22 L added to its foam jacket, and the same change has been allowed to stand. | Foam outside a rigid flask changes neither the volume that the neon fills nor its amount or stated temperature, so its entropy is unchanged. | yes | no |
| S505 | In the course of today's session, the cooling flow of the pump at the reservoir was reduced by 2.1 L/s, and the same change has been held that way. | The bearing cooling water is not the pumped liquid; changing its flow changes neither the flow in the delivery pipe nor the head. | yes | no |
| S551 | Near the start of today's session, the plate in the beam had 3.1 cm added to its depth of rear backing, and the same change has been left as it was. | Backing behind the plate, on the side away from the magnet, leaves the face that the atoms strike where it was, so the strike position is unchanged. | yes | no |
| S606 | Partway through today's session, the length of signal cable on the detector on the axis was reduced by 24 mm, and the same change has been allowed to stand. | The length of the detector's signal cable does not enter the geometry of the cone or of the ring. | yes | no |
| S620 | Late in today's session, the large spheres on the pendulum had 1.6 cm added to each length of slide rail, and the same change has been held that way. | A longer slide under a sphere does not move the sphere; the base counts only the pulls of the large spheres on the small ones and the inertia of the small spheres, so the period is unchanged. | yes | no |
| S629 | During today's session, the core temperature of the sphere in the chamber was increased by 28 K, and the same change is still in place today. | The light pushing the bead is radiated by the surface, whose temperature the controller holds; a hotter inner core does not change it. | yes | no |
| S656 | During today's session, the stack in the beam had 0.7 cm added to its gap from the nozzle, and the same change has been allowed to stand. | Nothing but the stack and the plate lies in the path, and the layers' water-equivalent thicknesses add wherever they stand, so moving the stack along the beam leaves the depth of the peak unchanged. | yes | no |

Base clauses added so that each D2 attribute belongs to something the base introduces: S425 (thin lining), S496 (foam
jacket), S505 (bearing cooling water), S551 (wooden backing), S606 (signal cable), S629 (inner core with its own heater),
S656 (the stack can be moved along the beam). S458 and S475 and S620 use things the base already has.

## Realizability of the changes

- S496: the base now states that the gas space is enlarged by joining empty chambers, and emptied of neon before removal.
- S505: the R input is now the pump's flow rate (set by its speed control), not the pipe length. Its mover event is dropped.
- S458: the column premise is restored and the base states that the height changes by sections.
- S606, S620, S656: the base states that the detector, spheres and stack can be slid or moved.

## The 35 changed inputs that were outside the generator's domain in pilot 5

| structure | cases | resolution |
|---|---|---|
| S425 | 2 | amounts narrowed to 0.2-0.9 uC; inside (1, 4) uC |
| S475 | 4 | amounts now 2.5-9.9 mm (were 10-45); inside (10, 60) mm |
| S496 | 14 | domain widened (2.5, 10) to (2.5, 60) L; classical regime checked at every value (thermal wavelength / atom spacing below 0.007) |
| S606 | 5 | domain widened (80, 150) to (40, 200) mm; sin(theta) = 0.185 and the ring radius 28-42 mm at the values used; the base states the detector holds the whole ring |
| S620 | 3 | amounts narrowed to 0.9-2.9 cm; inside (9.5, 14) cm |
| S656 | 7 | amounts narrowed to 0.4-1.4 cm; inside (0.5, 3.0) cm |

Now 196/196 are inside the domain used; 19 lie outside the generator's declared range and inside a widened one (S496, S606). Study spread at least 3x in 20/20.

| tokenizer | R gold vs neglect differ at first numeric token | Q_state gold vs base |
|---|---|---|
| qwen2.5-7b-instruct | 48/140 | 59/140 |
| llama-3.1-8b-instruct | 109/140 | 130/140 |
| qwen3-8b | 48/140 | 59/140 |

## Storage

| file | bytes (gzip) | uncompressed |
|---|---|---|
| cell_schema.json.gz | 1056 | 8175 |
| cells.jsonl.gz | 6025188 | 42945360 |
| dropped.json.gz | 366 | 2744 |
| first_diff.llama-3.1-8b-instruct.jsonl.gz | 189471 | 8387408 |
| first_diff.qwen2.5-7b-instruct.jsonl.gz | 196027 | 8387408 |
| first_diff.qwen3-8b.jsonl.gz | 196027 | 8387408 |
| lexical_predictability.jsonl.gz | 77227 | 1071023 |
| meta.json.gz | 2361 | 8914 |
| offsets.jsonl.gz | 1173207 | 50044981 |
| pairs.jsonl.gz | 648515 | 14910106 |
| structures/S425.json.gz | 17673 | 800605 |
| structures/S458.json.gz | 23205 | 1068802 |
| structures/S475.json.gz | 19840 | 907582 |
| structures/S496.json.gz | 30221 | 1467636 |
| structures/S505.json.gz | 15581 | 683971 |
| structures/S551.json.gz | 14840 | 649772 |
| structures/S606.json.gz | 16382 | 733328 |
| structures/S620.json.gz | 20118 | 949648 |
| structures/S629.json.gz | 20418 | 843753 |
| structures/S656.json.gz | 28017 | 1464195 |
| token_spans.llama-3.1-8b-instruct.jsonl.gz | 819156 | 66056870 |
| token_spans.qwen2.5-7b-instruct.jsonl.gz | 824100 | 65611139 |
| token_spans.qwen3-8b.jsonl.gz | 824090 | 65611139 |

A lean cell holds no prompt text: the prompt is rebuilt from the structure file's sentences, the cue sentence, position and
question, and checked against the stored sha256 (`release.load`). Q_scene prompts and golds are in the same scheme; Q_scene
has a gold and unit but no stored scoring contract (use `release.state_scoring`). Scaling these ten to 502 structures is
about 50 times the sizes above.

## Cell counts per kind

| kind | tier M | tier E |
|---|---|---|
| A01_nonnumeric | 60 | 0 |
| A01_numeric_metadata | 60 | 0 |
| A03_alt_notation | 960 | 0 |
| A08_isolated | 1200 | 0 |
| A12_quoted_example | 60 | 0 |
| A12_suggested_answer | 60 | 0 |
| A16_intermediate_value | 60 | 0 |
| C | 184 | 0 |
| D0 | 2000 | 1680 |
| D0_past | 1680 | 1680 |
| D0_scene | 672 | 672 |
| D0_scene_past | 672 | 672 |
| D0_undone | 1680 | 1680 |
| D0_undone_now | 1680 | 1680 |
| D1_undone | 1000 | 840 |
| D1_undone_now | 840 | 840 |
| D2 | 1000 | 840 |
| D2_past | 840 | 840 |
| D2_undone | 840 | 840 |
| D2_undone_now | 840 | 840 |
| K | 92 | 0 |
| N_C | 48 | 0 |
| N_D0 | 312 | 240 |
| N_D0_past | 312 | 240 |
| N_D0_scene | 120 | 96 |
| N_D0_scene_past | 120 | 96 |
| N_D0_undone | 312 | 240 |
| N_D0_undone_now | 312 | 240 |
| N_D1_undone | 156 | 120 |
| N_D1_undone_now | 156 | 120 |
| N_D2 | 156 | 120 |
| N_D2_past | 156 | 120 |
| N_D2_undone | 156 | 120 |
| N_D2_undone_now | 156 | 120 |
| N_K | 12 | 0 |
| R | 1000 | 840 |
| R_past | 840 | 840 |
| R_redone | 840 | 840 |
| R_redone_past | 840 | 840 |
| R_scene | 336 | 192 |
| R_scene_past | 336 | 192 |
| base_reorder | 80 | 0 |
| compare_difference | 60 | 0 |
| compare_ratio | 60 | 0 |
| no_cue | 140 | 0 |
| nongov_convertible_unit_same_magnitude | 48 | 0 |
| nongov_incompatible_unit_same_digits | 60 | 0 |
| nongov_same_unit_exact | 60 | 0 |
| nongov_same_unit_far | 60 | 0 |
| nongov_same_unit_moderate | 60 | 0 |
| nongov_same_unit_near_high_overlap | 48 | 0 |
| nongov_same_unit_near_low_overlap | 33 | 0 |

## Other decisions

- Official chat templates, no override. Llama-3.1 prints its default date line, the same in every prompt. Qwen3
  `enable_thinking=False`. The Qwen3-8B tokenizer is read from `/scratch/pabitra/rift/models/Qwen3-8B` (another project's
  directory); `/scratch/pabitra/models/Qwen3-8B` has no files.
- Every scene object has a stated base value in a value sentence; Q_scene (A09) asks for it after the change.
- The alignment check allows the one space token before a numeral (as in pilot 5).
- Cells use destination patterns "the X on the Y" and "the X that is on the Y" and body templates 0 and 1; the other pool
  entries are checked but unused. CHECK_LATER wordings are used in no cell.

## Open doubts and what is not done

- **Scene values add two numbers to every prompt**, R cells included. No misuse foil is computed for copying or using a
  scene value.
- CHECK_LATER pools do not cover scene, link, value and question sentences, or C/K sentences.
- Physics to check by a judge: S425 dimension mismatch and the added lining; S629 a hotter core under a controlled surface;
  S475 a pipe lengthened by a few mm (real, but odd); S458 D0_scene adds an enlarger column section to a lamp stand; S496
  D0 objects have no stated way of gaining gas space; S656 moving the stack along the beam.
- Wording is stiff: "the column that is on the enlarger", "the same change has been held that way", "a small amount of
  extra surface temperature", the A08 clause.
- A09 is built as Q_scene. A11 and A13 are dropped by the spec. No C-attribute variant.
- N cells differ by tokenizer where one phrase cannot match all three (`tokenizers_matched`).
- Cluster ids are null placeholders.

