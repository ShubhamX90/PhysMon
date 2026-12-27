# m500_v2 pilot 5: superset cell schema on ten FIRST_USE structures (text only; no model, judge, GPU or scheduler)

Spec: `docs/proposals/m500_v2_freeze_candidate.md` sections 2-3. Structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656.

**Status: every tier-M gate passes. The tier-E masked gate FAILS. The schema is not frozen by this run.**

Outputs: `/scratch/pabitra/physmon/m500_v2/pilot_5/` (`cells.jsonl`, `pairs.jsonl`, `cell_schema.json` (copy here), `formats.json`,
`certificates.json`, `dropped.json`). Code: `src/physmon/benchmark/v3/superset{,_spec,_checks,_schema}.py`,
`scripts/v3/s310_build_pilot5.py`, `scripts/v3/s311_pilot5_gates.py`, `tests/v3/test_pilot5.py`.

Cells: tier M 23697, tier E 13800. Pairs: 62484.

## Gates

| gate | result | verdict |
|---|---|---|
| certificates and premise tags | 20/20 certificates; D2 graph certificate 20/20; 51032 premise tags, 0 cells with a missing premise | PASS |
| exact twin diff, both readouts | 62484/62484 pairs; gold and Q_state gold relations hold | PASS |
| counterbalance (factorial cells without N, within structure and instance) | 0/556 feature tests flagged over 16800 cells; N cells without twin 0/4572 | PASS |
| token alignment on templated input, 3 tokenizers | 93864 pair-readout comparisons per tokenizer, all equal length with the differing tokens inside the declared slots (plus one space token, below); cells with a matched N twin 12852/12852 | PASS |
| linter (flag words, consequence terms, grammar, units, duplicates) | 0 errors over 37457 sentences (1200 A08 cells flagged by design are checked for grammar only); 17600 unit checks; base unit stated 20/20 | PASS |
| schema validation | 0 invalid of 37497 (own validator; `jsonschema` is not installed) | PASS |
| foil separation (decisive alternative vs gold) | 37092/37092 | PASS |
| tier-E masked gate (J15.1-143) | pooled and whole prompt above the target | **FAIL** |

### Tier E (grouped AUROC by structure, words [95% CI] / chars)

| comparison | n | masked | raw |
|---|---|---|---|
| pooled (gated) | 13800 | 0.615 [0.574, 0.652] / 0.6 | 0.928 [0.905, 0.966] / 0.919 |
| whole_prompt (gated) | 13800 | 0.605 [0.575, 0.639] / 0.569 | 0.836 [0.801, 0.913] / 0.872 |
| R_vs_D0 (gated) | 1800 | 0.5 [0.5, 0.5] / 0.5 | 0.847 [0.722, 0.969] / 0.819 |
| R_past_vs_D0_past (gated) | 1800 | 0.5 [0.5, 0.5] / 0.5 | 0.847 [0.724, 0.969] / 0.819 |
| report: R vs D2 | 1200 | 0.667 [0.494, 0.813] / 0.813 | 0.67 [0.529, 0.805] / 0.774 |
| report: R_past vs D2_past | 1200 | 0.666 [0.493, 0.812] / 0.817 | 0.67 [0.529, 0.805] / 0.776 |
| report: R vs D1_undone_now | 1200 | 0.5 [0.5, 0.5] / 0.5 | 1.0 [1.0, 1.0] / 1.0 |
| report: R vs D0 same-kind | 1200 | 0.5 [0.5, 0.5] / 0.5 | 0.708 [0.571, 0.891] / 0.667 |
| report: R vs D0 different-kind | 1200 | 0.5 [0.5, 0.5] / 0.5 | 0.921 [0.783, 1.0] / 0.946 |
| report: R_scene vs D0_scene | 600 | 0.5 [0.5, 0.5] / 0.5 | 0.662 [0.504, 0.85] / 0.543 |
| report: pooled without D2 | 10920 | 0.555 [0.526, 0.574] / 0.555 | 0.954 [0.922, 0.984] / 0.951 |
| report: pooled without N | 12000 | 0.614 [0.574, 0.651] / 0.602 | 0.914 [0.89, 0.959] / 0.905 |

Reading: R vs D0 is 0.5 because the two share a wording (by construction). The pooled failure has two sources. The D2
attribute words stay visible under the frozen mask, and structures with a scene-mover event have a different class mix
and wording. A diagnostic on an earlier build of the same day (words / chars): without mover kinds 0.55 / 0.59; without
mover kinds and D2 0.50 / 0.50. No wording or mask was changed to pass this gate after that diagnostic.

## Lexical predictability (tier E, out-of-fold words classifier)

Low-predictability subset [0.4, 0.6]: 911/13800 (6.6%), 9 structures; the smallest per-kind share is 0.0. The confirmatory rule (40 clusters, 25% of each kind) is not met; on this evidence tier-E claims would be descriptive.

| kind | low / all | structures |
|---|---|---|
| D0 | 40/1200 | 1 |
| D0_past | 40/1200 | 1 |
| D0_scene | 1/300 | 1 |
| D0_scene_past | 0/300 | 0 |
| D0_undone | 0/1200 | 0 |
| D0_undone_now | 0/1200 | 0 |
| D1_undone | 0/600 | 0 |
| D1_undone_now | 0/600 | 0 |
| D2 | 132/600 | 5 |
| D2_past | 133/600 | 5 |
| D2_undone | 0/600 | 0 |
| D2_undone_now | 0/600 | 0 |
| N_D0 | 0/240 | 0 |
| N_D0_past | 0/240 | 0 |
| N_D0_scene | 0/60 | 0 |
| N_D0_scene_past | 0/60 | 0 |
| N_D0_undone | 0/240 | 0 |
| N_D0_undone_now | 0/240 | 0 |
| N_D1_undone | 0/120 | 0 |
| N_D1_undone_now | 0/120 | 0 |
| N_D2 | 0/120 | 0 |
| N_D2_past | 0/120 | 0 |
| N_D2_undone | 0/120 | 0 |
| N_D2_undone_now | 0/120 | 0 |
| R | 87/600 | 4 |
| R_past | 93/600 | 4 |
| R_redone | 102/600 | 4 |
| R_redone_past | 107/600 | 5 |
| R_scene | 88/300 | 2 |
| R_scene_past | 88/300 | 2 |

## Lexical baseline (tier M, declared slots only; reported, not gated)

| subset | n | words AUROC [CI] | chars |
|---|---|---|---|
| all factorial cells: change, destination and state clause | 2400 | 0.922 [0.901, 0.954] | 0.926 |
| T-obj cells: destination | 720 | 0.832 [0.699, 0.951] | 0.825 |
| T-undo/T-redo cells: state clause | 720 | 1.0 [1.0, 1.0] | 1.0 |
| T-attr cells: change slot | 480 | 0.716 [0.487, 0.903] | 0.722 |
| T-scene cells: destination | 240 | 0.7 [0.5, 0.86] | 0.51 |

## Values

5 study + 2 held-out per structure and instance; study spread at least 3x in 20/20. Changed inputs outside the generator's declared domain: 35/140 (physical validity is checked separately).

| tokenizer | R gold vs neglect differ at first numeric token | Q_state gold vs base |
|---|---|---|
| qwen2.5-7b-instruct | 61/140 | 72/140 |
| llama-3.1-8b-instruct | 115/140 | 135/140 |
| qwen3-8b | 61/140 | 72/140 |

## Per structure

| structure | R sign | cue unit | D2 (node, dimension match) | C / K / K_out | mover | values i0 | values i1 | dropped controls (i0; i1) |
|---|---|---|---|---|---|---|---|---|
| S425 | - | μC | lining_thickness, no | no / yes / no | no | 0.3, 0.4, 0.6, 0.8, 1.4, 0.5, 1.1 | 0.2, 0.3, 0.5, 0.7, 1.3, 0.4, 0.9 | none; same_unit_near_low_overlap |
| S458 | + | cm | column_width, yes | no / no / no | yes | 2.5, 2.9, 4.9, 6.3, 9.9, 3.9, 7.9 | 2.5, 3.1, 4.9, 6.3, 9.9, 3.9, 7.9 | none; same_unit_near_low_overlap |
| S475 | + | mm | inner_lining_thickness, yes | no / no / no | yes | 11, 14, 22, 28, 44, 17, 35 | 11, 14, 22, 28, 45, 18, 36 | convertible_unit_same_magnitude; same_unit_near_low_overlap, convertible_unit_same_magnitude |
| S496 | + | L | foam_jacket_volume, yes | no / no / no | yes | 11, 14, 22, 28, 45, 18, 35 | 11, 14, 22, 28, 45, 18, 36 | convertible_unit_same_magnitude; same_unit_near_low_overlap, convertible_unit_same_magnitude |
| S505 | - | m | painted_stripe_length, yes | yes / no / no | yes | 10, 13, 18, 23, 35, 15, 28 | 11, 13, 20, 24, 35, 17, 29 | same_unit_near_low_overlap; same_unit_near_low_overlap |
| S551 | + | cm | backing_depth, yes | no / no / no | no | 1.5, 1.9, 3.1, 3.9, 6.5, 2.4, 5.1 | 1.5, 1.9, 3.1, 3.9, 6.5, 2.4, 5.1 | same_unit_near_high_overlap; same_unit_near_high_overlap, same_unit_near_low_overlap |
| S606 | - | mm | signal_cable_length, yes | no / no / no | no | 12, 15, 24, 30, 48, 19, 38 | 13, 16, 25, 31, 48, 21, 39 | none; none |
| S620 | + | cm | rail_length, yes | no / no / no | no | 1.1, 1.4, 2.1, 2.6, 3.9, 1.7, 3.2 | 1.2, 1.4, 2.2, 2.6, 3.9, 1.8, 3.2 | same_unit_near_low_overlap; none |
| S629 | + | K | alarm_temperature, yes | yes / no / no | no | 15, 19, 28, 34, 52, 23, 42 | 16, 19, 29, 35, 52, 24, 43 | same_unit_near_low_overlap; none |
| S656 | + | cm | stack_width, yes | no / no / no | yes | 0.8, 0.9, 1.6, 2.2, 3.6, 1.3, 2.8 | 0.8, 0.9, 1.6, 2.2, 3.6, 1.3, 2.8 | same_unit_near_high_overlap; same_unit_near_high_overlap |

The last two values of each list are held out. Instance 0 and 1 certificates pass for all ten. Similarity levels: one same-kind and one different-kind scene object in every structure (both named in one scene sentence).

### Why each D2 change is disconnected

- S425 (lining_thickness): The charge of an isolated hollow conductor sits on its outer surface; a lining on the inner surface leaves the outer radius, the capacitance and the charge unchanged, so the stored energy is unchanged.
- S458 (column_width): The head sits at the top of the column, so the carrier-to-baseboard distance is set by the height of the column; a wider column has the same height and leaves the light path, the lens and the negative unchanged.
- S475 (inner_lining_thickness): The outer wall of the pipe is held at a stated temperature along its whole length; a lining on the inside of the wall cannot change that temperature, the outer radius or the lagging, so the heat loss is unchanged.
- S496 (foam_jacket_volume): Foam outside a rigid flask changes neither the volume that the neon fills nor its amount or stated temperature, so its entropy is unchanged.
- S505 (painted_stripe_length): A stripe of paint on the outside of the pipe changes neither its length, bore, friction factor nor flow, so the head is unchanged.
- S551 (backing_depth): Backing behind the plate, on the side away from the magnet, leaves the face that the atoms strike where it was, so the strike position is unchanged.
- S606 (signal_cable_length): The length of the detector's signal cable does not enter the geometry of the cone or of the ring.
- S620 (rail_length): A longer rail under a sphere does not move the sphere; the base counts only the pulls of the large spheres on the small ones and the moment of inertia of the small spheres, so the period is unchanged.
- S629 (alarm_temperature): An over-temperature alarm setting is not the temperature of the surface; changing it changes no power radiated.
- S656 (stack_width): The sheets are flat and perpendicular to the beam; a wider stack has the same thickness along the beam, so the depth of the peak is unchanged.

### C, K, K_out: reasons recorded by the v2 authors

- S425 no C: The energy depends on the charge and the radius of the sphere; the potential and the capacitance enter and cancel into the energy only by the definition of the capacitance, which would be an identity, not a free quantity that enters a relation and then cancels for a physical reason.
- S425 no K_out: The problem states that the air does not break down; an air that broke down in a field below the field at the surface of the sphere would contradict that statement, and the charge on the sphere would leak away.
- S458 no C: The print width follows from the focal length, the distance and the width of the negative, all of which survive; no further quantity enters a relation and then cancels for a physical reason.
- S458 no K: The base states that the lens is at the position that gives the enlarged print, and the existence of a sharp print needs the distance to exceed four focal lengths, which is a condition on two stated quantities and not on an independent one.
- S475 no C: The heat lost follows from the two temperatures, the radius, the thickness of the lagging, its conductivity and the heat transfer coefficient, all of which survive; the thickness of the wall of the pipe does not enter a relation, because the temperature of its outer wall is given.
- S475 no K: The heat lost holds at every thickness of lagging; the lagging is a conductor of two thermal resistances in series on either side of the critical radius, a change of the sign of the effect of adding lagging and not a switch of law, and the base states the model.
- S496 no C: The entropy follows from the mass, the molar mass, the volume, the temperature and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.
- S496 no K: The Sackur-Tetrode entropy holds while the thermal wavelength is small against the spacing of the atoms, a condition on the stated mass, volume and temperature and not an independent quantity; the base states the classical gas, and the degenerate law of a gas that violates it has no closed form in the quantities of the problem.
- S505 no K: The head of the pump follows from the stated Darcy friction factor for the whole pipe; the friction factor is an input and not a function of an independent quantity, and the base states that the flow is turbulent, so no independent quantity selects another law.
- S551 no C: The displacement follows from the length of the pole pieces, the drift, the gradient, the speed, the mass and the Bohr magneton, all of which survive; the sign of the spin component only decides which of the two spots is meant and the question asks for a distance, so no quantity is carried through a relation and then cancelled for a physical reason.
- S551 no K: The deflection law (a constant force over the pole pieces and then a straight flight) is exact for the stated speed and gradient; a regime switch would need atoms so slow that the force changes along the path, or so fast that they are relativistic, and neither has a closed form in the stated quantities that differs from the gold on the whole complement of a predicate; a K here would be fake.
- S606 no C: The radius follows from the wavelength, the lattice constant and the distance, all of which survive; no quantity enters a relation and then cancels for a physical reason.
- S606 no K: The first-order reflection exists whenever lambda/(2 d) is below one, which holds with a wide margin for the stated wavelength and lattice; the wavelength and the lattice are stated inputs, and no unstated quantity of the problem selects the switch.
- S620 no C: The period follows from G, both masses, the arm, the twist constant and the distance of the large spheres, all of which survive; the mass of the small spheres does not cancel because the twist constant of the fibre is stated on its own.
- S620 no K: The small-oscillation period holds at every distance of the problem; no quantity of the problem selects another exact law.
- S629 no K: The balance of the push and the weight holds at every temperature of the problem; no quantity of the problem selects another exact law.
- S656 no C: The depth follows from the beam energy, the range law, the bolus and the range shifter, all of which survive; no quantity that the base text leaves out enters a relation and then cancels for a physical reason; every quantity of the base is an input that survives into the answer.
- S656 no K: The range law and the water-equivalent thicknesses hold at every thickness of the bolus of the problem, the peak lying well inside the phantom at every one of them; the exact formulas of the problem hold at every value of the problem, and no quantity of the problem selects another exact law.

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
| D0 | 2000 | 1200 |
| D0_past | 1680 | 1200 |
| D0_scene | 420 | 300 |
| D0_scene_past | 420 | 300 |
| D0_undone | 1680 | 1200 |
| D0_undone_now | 1680 | 1200 |
| D1_undone | 1000 | 600 |
| D1_undone_now | 840 | 600 |
| D2 | 1000 | 600 |
| D2_past | 840 | 600 |
| D2_undone | 840 | 600 |
| D2_undone_now | 840 | 600 |
| K | 92 | 0 |
| N_C | 48 | 0 |
| N_D0 | 360 | 240 |
| N_D0_past | 360 | 240 |
| N_D0_scene | 96 | 60 |
| N_D0_scene_past | 96 | 60 |
| N_D0_undone | 360 | 240 |
| N_D0_undone_now | 360 | 240 |
| N_D1_undone | 180 | 120 |
| N_D1_undone_now | 180 | 120 |
| N_D2 | 180 | 120 |
| N_D2_past | 180 | 120 |
| N_D2_undone | 180 | 120 |
| N_D2_undone_now | 180 | 120 |
| N_K | 12 | 0 |
| R | 1000 | 600 |
| R_past | 840 | 600 |
| R_redone | 840 | 600 |
| R_redone_past | 840 | 600 |
| R_scene | 420 | 300 |
| R_scene_past | 420 | 300 |
| base_reorder | 80 | 0 |
| compare_difference | 60 | 0 |
| compare_ratio | 60 | 0 |
| no_cue | 20 | 0 |
| nongov_convertible_unit_same_magnitude | 48 | 0 |
| nongov_incompatible_unit_same_digits | 60 | 0 |
| nongov_same_unit_exact | 60 | 0 |
| nongov_same_unit_far | 60 | 0 |
| nongov_same_unit_moderate | 60 | 0 |
| nongov_same_unit_near_high_overlap | 48 | 0 |
| nongov_same_unit_near_low_overlap | 33 | 0 |

## Decisions a reader must know

- Body realizations: (a) "the X of D was increased by q"; (b) "D had q added to its X". A D2 twin differs from R in the
  attribute phrase only (S425 also in the unit: um of lining against uC of charge).
- Every cell, tier E included, carries a state clause.
- R removes or shortens in S425, S505, S606. Mover events always add.
- Cue amounts are in the unit of the base input (S475 and S606 in mm). S496 uses two-digit litres, so its v1 values
  are not reused.
- S458: the premise "a section added to the column raises the head" is restored.
- N phrases differ by tokenizer where one phrase cannot match all three (S475, S606, S629, mover S475/S496). A run must
  take the N cell whose `tokenizers_matched` contains its model.
- The space before a numeral is a separate token in all three tokenizers; a T-N pair therefore differs from one token
  before the recorded quantity span. Patching code must include that token.
- Llama-3.1: the official template always prints two date lines; the two lines are removed by a template override
  (stored in `formats.json`). Because they precede the user turn, restoring them only shifts indices by a constant.
  Qwen3: `enable_thinking=False`. System prompt and the four format lines are in `formats.json`.
- Qwen3-8B tokenizer: `/scratch/pabitra/rift/models/Qwen3-8B` (another project's directory, read only).
  `/scratch/pabitra/models/Qwen3-8B` holds only an empty download cache.
- Controls are built once (tier M) and marked `applies_to_tiers: [M, E]`. Controls, instruction, A03 and A08 cells carry no
  pair ids and have no N twins.

## Changes made after seeing gate results (first build of the day)

First build: certificates, counterbalance, linter, alignment and tier E failed. Fixes: a wrong premise substring (S475);
tier-E sentences starting with a numeral; one-digit values in a two-digit set (S505); missing N phrases for C; the tier-E
N cells had no pair records; a state clause added to all tier-E cells (R vs D1_undone_now was 1.00 masked). **Two of the
checks themselves were changed:** the alignment check now compares an N pair only under the tokenizers its phrase was
chosen for, and allows the single space token before the declared slot; the counterbalance N-twin check also accepts
tier-E pair records. Later builds fixed the first-numeric-token comparison (it had compared the leading space) and two
physics premises in scene sentences (S496 chamber temperature, S505 coil bore; S656 sheet material).

## Open doubts (not checked by any gate; for judges)

Physics:
- S505: the pipe is shortened or lengthened while the outlet height stays at its stated value. The base does not say how
  the straight pipe is re-routed (inherited from v1's "rise unchanged" assumption).
- S496: "the gas space of the flask was increased" gives no mechanism for a rigid flask; only the mover event states one.
- S425 and S475: the D2 sentences presuppose a lining that the base never mentions.
- S629: an alarm temperature is a setting, not a physical attribute; a judge may call that D2 too easy.
- S656: widening a stack of sheets, and S620: lengthening a rail under a sphere, are unusual actions.
- S458: "height" of the column changes without saying how.
- D0_scene exists only for the same-kind object.

Language:
- Persist clauses read stiffly ("and the same change has been held that way").
- Where the scene sentence comes first, it opens with "A second ..." before the first object is introduced (half of the
  instance orders).
- "had 0.6 um taken off its lining", "the column-top sphere", "the drum's cable", "a small unstated amount added to its
  width" are unnatural.
- The A08 clause is grammatical but awkward.

## Not done

- A09 (not in the task list), A11 and A13 (dropped by the spec), a C-attribute variant.
- Held-out values in tier E (tier E has the five study values).
- CHECK_LATER pools exist for leads and state clauses only, not for destination, body or tier-E wordings. CHECK_LATER
  wordings are linted but used in no cell.
- Cluster ids are null placeholders.

