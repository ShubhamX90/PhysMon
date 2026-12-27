# Dated amendments to frozen G1 documents

Each entry: date, document and section, the change, the reason, what data existed when it was written.

## A1 · 2026-11-19 · `dataset_admission_standard.md` section 5 (new check 5.3b)

**Change.** New check 5.3b (a judge-error guard, parallel to 5.3): a `high` flag of type `rendering_not_minimal` (or any flag whose
stated reason is that a sentence lacks the number or unit of its twin) on a **numeral-free control (N) sentence** is a judge error,
because the N sentence is numeral-free by design and its pass-2 claim says so (`numeral_free_twin_of` plus the note "This sentence
is the numeral-free control by design: it deliberately carries no number; the matching D sentence carries the number."). Such a
flag is recorded, does not count under 5.2, and the other qualified judge's verdict on that sentence decides. Every other flag of
the same judge on the item still counts.

**Reason.** The GPT-6.1 Sol judge raised exactly this flag on M0 v2.2 S72 (J15.1-046) and on M0 v2.3 S13 and S72 (J15.1-048),
after the explicit note was added; it did not raise it on the other nine structures with identical N designs. The frozen judge
prompt v3 asks that "variants of the same quantity preserve its number and unit"; the N control is by construction not such a
variant. Without this guard every structure would depend on whether GPT happens to apply that sentence to its N twin.

**Data when written.** Panel reviews of M0 v2.2 and v2.3 (both judges). No model output exists on any M0 v2.x cell. The guard is
applied to every item from M0 v2.3 on, and reported in every admission report that uses it (`s190b` lists the flag as
"5.3b judge error"). The qualification results (J15.1-029) are unaffected: bank v5 has no N sentence.

## A2 · 2026-11-20 · `src/physmon/scoring/grading_views.py` declared view (grader version v2)

**Change.** The primary `declared` view becomes grader version **v2**: an answer in the exact gold unit is correct when its absolute
error is at most **max(half a unit in its last printed place, 0.1% of the gold)** and at most 0.5% of the gold. Version v1 (half a
unit in the last printed place **and** at most 0.5%) is kept as an extra reported view `declared_v1`; the `convertible` view applies
the same v2 rule after unit conversion; `rel1pct`, the parser, the answer contract (O3 statuses) and foil matching are unchanged.
Every stored Stage 15 record is re-graded by a separate script into a new file beside the original (originals never modified);
every report says which grader version it used.

**Reason.** The G2 design-validation pilot (plan `docs/registry/v2/g2/design_validation_pilot_plan_m0v25.md`, question 1
"correctly graded") found records graded wrong whose answers equal the gold to within rounding, only because they print more
digits: "1367.71 m/s" against gold 1367.717 (error 0.0005%), "6.607 V" against 6.6081 V (0.016%), "1.796 s" against 1.7952 s.
Under v1 the more digits an answer prints, the stricter its test. Records graded wrong under v1 although within 0.1% of the gold:
333 (Qwen2.5-7B), 830 (Llama-3.1-8B), 361 (Qwen3-8B no-think) of 9,864 each. The pilot plan's decision rule for exactly this case
is fixed in advance: "A grading defect changes the grader before any further run, with a new grader version and a re-grade of
every stored record; never a per-record override."

**Why 0.1% and why the 0.5% ceiling stays.** v1's half-unit rule was chosen (J14.7-020) because a plain relative tolerance either
rejected correctly rounded answers (0.1%) or accepted a copy of a near-match cue (0.5%). The floor added here only accepts more;
it never rejects a correctly rounded answer that v1 accepted. Near-match cues in the v2.x datasets sit at least 1.1% from the gold
(M0 v2.5: minimum 1.11%), so a 0.1% floor cannot accept a cue copy. Answers 0.1-0.5% off still need correct rounding at their
printed precision, as before.

**Not changed, and why.** The pilot also shows R-cell answers 0.5-2% off because of arithmetic slips after a correct set-up (for
example Qwen2.5 on S30: every R answer within 3% of the R gold, none within the declared tolerance). These are wrong answers, not
grading defects; the T_R criterion (`r_tracking_criterion.md`, decision 8), the band and every threshold stay as frozen and are
checked in G2 step 3 on M250 as planned. The finding is recorded as a feasibility observation in the pilot review.

**Data when written.** The three G2 pilot runs on M0 v2.5 (29,592 records, EXPLORATION, sampled), their `s197` report and audit
sample, read by the main session. No G2 step-3 (M250 calibration) or G3 record exists. This amendment was written after seeing
those pilot records and is labelled so.

## A3 · 2026-12-07 · plan v2.2 dataset plan (milestones M250/M500 and their data roles): one 500-structure dataset, simple two-way split

**Decision (the user's, 2026-12-07, on the main session's recommendation).** The final dataset is **500 structures, all of them used
in the experiments**. Each structure carries one of two roles, fixed before any model output on it exists:

* `FIRST_USE` (= EXPLORATION): used for calibration, discovery and every analysis choice (thresholds, layers, contrasts).
* `CHECK_LATER` (= INTERNAL_CONFIRMATION): not run, inspected or scored by any model, script or agent until the G4 analysis is frozen;
  then the frozen analysis is rerun on it unchanged. G4 opens as many as its power simulation requires; the rest stay unopened
  for G6 (this replaces the separate 50-structure shadow set). ADVERSARIAL_CHALLENGE items, if built, are extra and not counted.

**Rule.**
1. *Fixed to FIRST_USE (lineage already has model outputs):* the 11 M0 structures (M0 pilot and G2 pilot runs) and the
   `UPGRADED_V1` structures (their v1 parents were run in Stage 14 and in `s15_cal_*`; 57 in `m250_explore_v4`).
2. *Every other admitted structure* (never run on any model: `NEW` in M250 rounds 1-3, phase 3 S301 onward, all later batches)
   is randomized. Target totals are 250 / 250, so the never-run pool goes to CHECK_LATER with probability
   p = 250 / (500 - n_fixed) (0.58 for n_fixed = 68).
3. *Unit and strata:* the template cluster is the unit (all structures of one cluster share a role). Stratified by domain, then
   by C/K availability, then by level (synonyms mapped: `upper-university` = `upper_university`, `introductory` = `intro_university`;
   the committed data are not edited). Within each stratum, ceil/floor alternate so the totals track p.
4. *Seed fixed now:* 20261207. Because the seed is fixed before the pools exist and admission never sees roles, no one can steer a
   structure's role except by its admission, which is role-blind.
5. *Two blocks:* block 1 = the final M250 build (`m250_explore_v5`), assigned once that build is final and before any model run on a
   never-run structure; block 2 = the structures from there to 500, assigned the same way when M500 is final. Role files are
   committed with the hash of the dataset they cover; counts are reported, never forced, and admission standards never relax
   to reach a count (shortfalls are reported).
6. *Enforcement:* the CHECK_LATER ids go into a seal list that run registration and `collect` refuse (the existing
   `SEALED.json` mechanism); the admission panel and repairs work identically on both roles and never see them.

**Anticipated reviewer objections and the answers built in.**
* "The held-out half was chosen after seeing results": roles come from a seed fixed before the pools exist, at cluster level.
* "The halves differ systematically (later-written, different style)": randomization spans old and new batches alike; the only
  systematic difference is that UPGRADED_V1/M0 sit in FIRST_USE, which is disclosed, and FIRST_USE results are also reported on
  NEW structures only as a sensitivity analysis.
* "Near-duplicates leak across the split": cluster-level assignment; the overlap detectors run across roles before sealing.
* "Thresholds tuned on the test set": every threshold is set on FIRST_USE and frozen before CHECK_LATER opens (the October
  0.5-nat threshold criticism, C2b).

**Data when written.** No model output exists on any `NEW` M250 structure or any phase-3 structure. Model runs so far:
Stage 14 and `s15_cal_*` / `s15_canary_*` / `s15_parity_*` on dataset v1; `s15_m0pilot_*` and `s15_g2pilot_*` on M0. The plan's
M250 row (130 EXPLORATION + 120 sealed) and M500 row are replaced by this rule; the plan text is updated at its next revision.

## A4 · 2026-12-24 · the final dataset is every ready structure (502), assigned in one block

**Decision (the user's, teammate Atharv, 2026-12-24).** After wave 26, 502 structures are ready, two more than A3's 500. The user chose to use all 502 rather than drop two. The decision was taken before any model output exists on any never-run structure (the last model runs, `s15_g2pilot_m0v25_*` on 2026-11-19, are on M0 only) and before any role was drawn.

**What changes.**
1. *Size.* The final dataset `m500_v1` holds the 502 ready structures listed in `docs/registry/v2/g1/m500_ready_ids.txt`. Health check before the decision took effect: in a fresh `s198 --round p4` build (`checks/health_502_2`), all 502 are MACHINE_ADMITTED, and each one's rendered prompts are byte-identical to the build its latest admitting panel judged (report `checks/health_502_2_report.json`). The 15 structures that are not ready (5 ADMIT with a sentence to rewrite, 8 REJECT, and 2 REJECT overridden by owner decision, which are counted ready) stay out, as A3 rule 5 requires: standards are never relaxed to reach a count.
2. *One block.* A3 rule 5 foresaw two blocks: block 1 at the final M250 build and block 2 for the rest. Block 1 was never drawn and no never-run structure has model output, so all 502 are assigned in a single block (`--block 1`). This is equivalent in protection, because roles are still drawn before any model output on these structures.

**What does not change.** The seed (20261207), the cluster unit, the strata, the fixed-FIRST_USE rule (M0 and UPGRADED_V1) and the probability p = 250 / (500 - n_fixed) all stay exactly as A3 fixed them before the pools existed. p is deliberately not recomputed for 502. The FIRST_USE / CHECK_LATER totals are reported as they fall and are never forced to 250 / 250.

**Reviewer objection anticipated.** "Two extra structures were kept to steer the split." Answer: the size decision was made before any role was drawn and before any model output on a never-run structure existed, and the rule that draws roles was fixed on 2026-12-07.

## A5 · 2026-12-27 · the m500_v2 FIRST_USE / CHECK_LATER draw (replaces the m500_v1 draw)

**Decision (main session, under the owner's instruction of 2026-12-27 to fix every methodological issue and to make the dataset rebuild-proof).** The m500_v1 roles (`m500_roles_v1.json`) are retired with the frozen m500_v1 record. They had three defects, found before any result:
- unmatched halves;
- raw domain labels that split strata;
- singleton clusters by construction.

The m500_v2 roles are drawn **once**, by `scripts/v3/s309_draw_roles_a5.py`, committed together with this amendment and before the draw runs. The draw comes **before** the m500_v2 text scale-up, so that frame pools can be keyed to the final roles (J15.1-148).

**Rule.**
1. **Fixed FIRST_USE:**
   - the M0 and UPGRADED_V1 lineage (A3, unchanged);
   - the 10 m500_v2 text-pilot structures (S425 S458 S475 S496 S505 S551 S606 S620 S629 S656), because the pilots iterated on them;
   - whole relatedness clusters (`s305`, rule fixed 2026-12-27) that contain a fixed structure.
2. **The remaining clusters** are allocated by Pocock–Simon minimisation with p = 0.8, over five factors: level, normalised domain, graph-difficulty band (`s306`), has C, has K.
3. The seed 20261207 is unchanged. One random stream is used and no other seed is run.
4. **Inputs** are independent of the new text: the ready list, the v1 role file (for attributes only), relatedness on the v1 base texts, and difficulty. Their hashes are stored in the output.
5. **Exam drops** after the draw fall where they fall and are reported. Totals are never forced.
6. **The seal policy** switches to the new role file with `pending_redraw: false` in the commit that records the draw.

**What does not change.** The fixed-FIRST_USE principle, the seed, a single draw, and "report, not force".
**Analysis consequence (pre-registered).** FIRST_USE vs CHECK_LATER comparisons are made within strata or adjusted for the five factors, never on raw totals.
**Reviewer objection anticipated.** "You redrew until the split suited you." Answer: the rule and the script are committed before the draw runs. The draw uses the A3 seed and is run once. No model output exists on any m500_v2 cell, and m500_v1 is a frozen record that no model may run on.
