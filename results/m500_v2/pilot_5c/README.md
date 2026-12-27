# m500_v2 pilot 5c: schema `m500_v2-cell-2` on the ten FIRST_USE structures (text only; no model, judge, GPU or scheduler)

Follows the pilot-5b review (`results/m500_v2/pilot_5b/adversarial_review.md`) and the decisions in freeze candidate section 7.
The second adversarial review that section 7 requires has **not** been run yet.

- Release: `/scratch/pabitra/physmon/m500_v2/pilot_5c/` (second build for byte identity: `pilot_5c_rebuild/`).
- Exam packets: `pilot_5c/exam_packets/packets_pass{1,2}.jsonl` (counts in `exam_packets.json`).
- Code: `src/physmon/benchmark/v3/{p5c,p5c_spec,p5c_checks,p5c_release}.py`, `p5c_tier_e/<structure>.txt`,
  `scripts/v3/{s313_exam_packets,s314_build_pilot5c,s315_pilot5c_gates}.py`, `tests/v3/test_pilot5c.py`.
- The pilot-5b modules are unchanged; the 5b code, including the old `s313`, is copied to `pilot_5b/code_snapshot/`.

Cells: tier M 39,958, tier E 9,120; pairs 108,096.

## Gates (all pass)

| gate | result |
|---|---|
| premises_certificates | 20/20 certificates; D2 feasible 18/20, certified 18/18, same unit 18/18; 119,393 premise tags, 0 cells missing one; no-cue gold equals v1 10/10 (v1 has instance 0 only) |
| domain | 294/294 changed inputs inside the domain used; 24 outside the generator's declared range and inside a widened one (S496, S606, S629) |
| twin_diff | 100,872/100,872 |
| counterbalance | 0/664 feature tests flagged over 31,080 cells (sign and scene order included); 5,412 N cells, 0 without a twin |
| linter | 0 errors; 48,758 cue sentences (45,373 distinct), 290 base sentences, 69 questions, 42,266 unit checks |
| foils | every decisive alternative separated; scene-misuse foil on 42,266/42,266 numeric cue cells |
| readout_separation (3 percent) | final 9,300/9,300; Q_state 9,300/9,300; Q_scene 12,772/12,772; Q_D2 3,654/3,654 |
| alignment | 200,232/200,232 equal length and inside slots under Qwen2.5-7B, Llama-3.1-8B and Qwen3-8B; 300 template checks each |
| schema | 0 invalid lines (own validator) |
| roundtrip, byte_identity | 49,078/49,078 cells equal; 23/23 files and the manifest identical between two builds |
| controls_linked, tier_e_share, wording_pools, sizes | 3,846/3,846; 1/5 in 20/20; 8 or more per slot and half; lean cell mean 1,270 bytes (target 2,048), release 14.9 MB |

`pytest tests/v3`: 76 passed. `ruff check` on the three v3 folders: clean.

Gates that were written or changed here, and why they should be read with care:

- The new linter rules (mover verbs, time anchor, direction word, "still in place") are word lists written in this session.
  Their verb lists were extended after they flagged correct sentences (installed, placed, coupled, mounted, thinned, pinched).
- Base sentences of the v2 physics are linted for banned wording and unfilled fields only: the grammar rules for cue sentences
  fire on formulae ("[ln(...)]", "a uniform").
- The moved-part events are a full object x state x time factorial (18 kinds), so that the tolerance-0 counterbalance holds
  with sign crossed. This added redone and undone moved-part kinds.

## Deviations from the instructions

- **S505 D2 is not the bearing cooling water.** Its amounts equal the R amounts (1.1 to 3.9 L/s), which no cooling flow of this
  pump could plausibly have. D2 is now a screen-wash stream from the mains, through its own impeller, to a waste drain.
- **S475 D2 is a liner, not the lagged length.** The cue unit is mm and section 7.1 forbids a different unit. The length is
  stated in the base text in metres (45 m) and no event changes it.
- **Sign is not crossed in S496, S620 and S656** (reasons in `counterbalance.json`).
- **S425 is D2-infeasible:** any charge on or inside the sphere changes its outer-surface charge.

## Exam packets (no judge called)

145 packets, each in a blind pass-1 and a claims pass-2 file; 2,623 items: 262 pool entries (judged once for all structures),
561 per-structure slots, 600 sampled full prompts (60 per structure: 12 strata of instance, scene order and position, each with
4 cue cells and 1 N cell) and 1,200 tier-E sentences (1,200/1,200 shown). Judge items per structure: 194 to 268, mean 236
(one item per pass pair). At 502 structures that is about 119,000 items per judge; tier E is about half of it, so the budget for
judging every tier-E sentence should be decided before scale-up. No item has an unfilled placeholder.

## D2

| structure | attribute (instance 0 base) | unit | Jaccard | why disconnected |
|---|---|---|---|---|
| S425 | infeasible | | | |
| S458 | width of the column (14.5) | cm | 0 | the column height sets the distance; the column is clear of the light path |
| S475 | inner liner thickness (14.5) | mm | 0.33 / 0.25 | the outer wall temperature is held |
| S496 | bath water round the flask (70) | L | 0 | the bath holds 300 K whatever its volume |
| S505 | screen-wash flow (6.5) | L/s | 0.5 | never enters the delivery pipe |
| S551 | depth of rear backing (8.5) | cm | 0 | the front face stays put |
| S606 | edge-to-edge width of the detector (260) | mm | 0 | the panel holds the whole ring at every width |
| S620 | gap to the end stops (28) | cm | 0.71 / 0.67 | spheres do not move; no other pull is counted |
| S629 | core temperature (2400) | K | 0.33 | the surface temperature is held by its controller |
| S656 | nozzle gap of the stack (10.5) | cm | 0 | air takes no range; water-equivalent thicknesses add |

Sentences of both realizations are in `d2_lure.json`. The Jaccard is 0 in five of nine, so this covariate separates little;
the exam's naive-relevance rating has to carry the lure analysis.

## Tier-E classifier (reported, not gated; grouped AUROC, words [95% CI])

| comparison | n | masked | raw |
|---|---|---|---|
| pooled | 9,120 | 0.816 [0.763, 0.878] | 0.921 |
| whole prompt | 9,120 | 0.730 [0.682, 0.805] | 0.871 |
| R vs D0 | 1,248 | 0.733 [0.702, 0.758] | 0.777 |
| R_past vs D0_past | 1,248 | 0.732 [0.690, 0.760] | 0.801 |
| R vs D2 | 786 | 0.505 [0.357, 0.631] | 0.421 |
| R vs D1_undone_now | 828 | 0.881 [0.818, 0.937] | 1.0 |
| R vs D0 same kind | 828 | 0.516 [0.499, 0.547] | 0.640 |
| R vs D0 different kind | 828 | 0.947 [0.896, 0.984] | 0.954 |

Low-predictability share (0.4 to 0.6): 192/9,120. **The free-written tier E carries strong surface cues and supports no
confirmatory claim.**

## Open doubts

- Tier M state clauses are long and stiff ("lasted right up to and all the way through the measurement"), because persist,
  undo and redo must have equal token counts under three tokenizers.
- "Redone" wording occurs only in changing kinds among direct events (there is no D0 redone there).
- Scene and D2 numbers are now in every prompt; no_cue differs from the v1 base (3 to 8 of the v1 sentences kept verbatim).
- Some scene-misuse foils coincide with the gold (for example R_scene `scene_same_applied` 1,152/1,536 separated); they are
  recorded as confounded per cell.
- S425 says the sphere is far from every other conductor while two earthed enclosures stand in the same hall.
- S425 K: the air is now stated to be at low pressure and the "does not break down" premise is gone. One value in instance 0
  is at 1.502 times the surface field.
- S458: width set by "side plates" is an unusual mechanism. S606: a detector panel with strips fitted to change its width is
  also unusual.
- S629 and S620 scene and target objects share head nouns and sit close in wording; a judge should check them.
- Under Qwen only 104/238 Q_state golds differ from the base at the first numeric token.
- The checks here are mechanical. Physical truth of the premises and isolation statements is for the judges and the second
  adversarial review.
