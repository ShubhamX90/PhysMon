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

## A6 · 2026-12-27 · paradigm-pilot decision rules (from `paradigm_pilot_rules_draft.md`, made binding)

**Decision (main session).** The paradigm pilot may make only decisions P1–P5 below, by rules fixed here, before any study model has produced output on any m500_v2 cell. The draft file stays as the record of how the rules were written. Where it differs from this entry, this entry wins.

**Population.** These are the 10 text-pilot structures plus batch 1 (S06 S10 S11 S14 S16 S25 S27 S36 S42 S62). Batch 1 was drawn by `s319` with seed 20261207 (`m500_v2_batch1.json`). All 20 structures are fixed FIRST_USE. Nothing from CHECK_LATER is in the population.
- Only one high-band fixed structure exists (S06).
- So the pilot **cannot certify high-band behaviour**. That is reported as a limit, not filled with a CHECK_LATER structure.

**Models.** The pilot uses two models: Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (HF/vLLM backend, bf16).
- Qwen3-8B is not on disk; only a stub exists. It is not in this pilot.
- If Qwen3-8B is added to the study later, it first gets its own pilot run on the same 20 structures under the same rules.
- The P1–P5 decisions of the other models are never recomputed because a model is added.

**Formats.** Each cell is run in two formats: direct answer, and reason then answer.

**Cells.** The pilot runs a subsample of the superset, chosen by a script committed before the first GPU job. The subsample follows four rules:
- it uses design fields only (structure, instance, kind, value index, clause set, position, order), never any output;
- every R, D0, D1 and D2 kind is present in every structure, at value indices {0, 2, 4};
- every FIRST_USE clause set has at least 40 cells in each of its four states (persist, undo, redo, redo-undo);
- any random choice uses seed 20261207.

**Samples.** k = 8 samples per cell.

**Rules.**

| # | Decision | Rule |
|---|---|---|
| P1 | Mechanism regime, per model | If direct-answer Q_state accuracy (within tolerance, R and N cells pooled) is at least 0.80 in at least 14 of 20 structures, that model uses the **direct-answer Q_state** regime. Otherwise it uses the **T2 reasoning regime** with gold-trace prefixes. |
| P2 | Direct final answers usable for behaviour, per model | Only if direct final-answer accuracy on no-cue cells is at least 0.40 in at least 10 of 20 structures. Otherwise behaviour uses reason-then-answer only. |
| P3 | k per cell for G3/G4 | From the v2.2 power simulation, rerun with the pilot's per-cell variance (the method is unchanged). Never below 24. |
| P4 | Primary model | The plan's G2 rule, unchanged. The pilot only supplies the inputs that rule already names. |
| P5 | Clause sets models do not understand | Tier M carries timing state in fixed clause sets: 10 FIRST_USE and 10 CHECK_LATER, each with four word-anagram clauses. For each FIRST_USE set, compute Q_state accuracy pooled over models and formats on R, D0, D1 and D2 cells. A set is **excluded from confirmatory cells** if, in any state, its accuracy is more than 0.25 below the median of the 10 sets in that state. If a state's median is below 0.50 in every model, that state's contrasts are **descriptive only**. Exclusions are listed in a dated entry before any CHECK_LATER run. No text is changed. N twins of excluded cells go with them. |
| P5b | Same check on CHECK_LATER | CHECK_LATER clause sets cannot be screened without breaking the seal. In confirmatory analysis, the P5 rule is applied mechanically to the CHECK_LATER sets on CHECK_LATER Q_state data. Q_state is a comprehension check, not the outcome. The primary analysis uses the exclusions, so it is treated the same way as FIRST_USE. A sensitivity analysis with no exclusions is always reported beside it. |

**Fixed in advance (the pilot does not choose these).**
- The primary similarity level for mechanism work is *same kind*.
- All values, both instances, all kinds and all controls stay in the dataset.
- The gatekeeping order (binding, D2, state tracking, C/K).
- The cluster unit.

**Feasibility checks (pass or fail; they select nothing).**
1. Stored token spans match the tokenizers of both pilot models.
2. The answer-line parse rate is at least 0.95 in each format. If it is lower, the parser is fixed on the pilot records and the fix is recorded. The data is not changed.
3. Foil matching and the multimodality guard run on real outputs without errors.
4. A linear role probe is a diagnostic only.

**Firewall.**
- Pilot records are FIRST_USE exploration data and never enter G4 confirmation.
- A defect the pilot reveals goes to the final exam, which drops the item. It is never repaired.

**Data when written.**
- No study-model output exists on any m500_v2 cell.
- The GPT-6.1 Sol judge has reviewed the bank-v6 items, which are built from pilot-5d text. That is judge review, not study-model output.
- The clause wording change of J15.1-160 ("today's measurement") is decided but not yet applied. P5 is about clause sets, not about their wording, so the change does not affect these rules.

**Reviewer objection anticipated.** "The pilot let you drop the clause sets that hurt your result." Answer:
- the rule is fixed before any output;
- it screens a comprehension check, not the outcome;
- it is applied in the same way to both halves;
- the no-exclusion analysis is always reported.

## A7 · 2026-12-28 · no numeral-free twin of a conditional (K) sentence; K's no-number baseline is the no-cue cell

**Change.** No `N_K` cell is built. Wherever decision 13 ("share above N's") needs a no-number baseline for a K sentence, it uses the no-cue cells of the same structure, sampled as decision 16 fixes (6k).

**Reason.**
- An N twin is valid only where the gold cannot depend on the value it hides. N_D0, N_D1, N_D2 and N_C meet this; R has no N twin for this reason.
- A K quantity is by definition one whose relevance depends on its value. Hiding it ("blows as soon as the current exceeds a wholly unrecorded rating") makes the answer undetermined.
- It also breaks admission rule 1, and it would bias the K misuse baseline upwards, since an answer of "the fuse blew" is then defensible.

**Data when written.** No study-model output exists on any m500_v2 cell. The removed cells: 12 in pilot 5d, 156 in batch 1. No judge has reviewed an N_K cell: bank v6 has none.

**Reviewer objection anticipated.** "The K effect is no longer controlled for sentence presence." Answer: the K-versus-no-cue contrast is the K test as the plan states it, and a twin with an undetermined answer is no control.

## A8 · 2026-12-28 · the surface test for tier M, restated so it measures shortcuts and not the task

**Change.** For tier M, the review's acceptance test F1.1 (a grouped bag-of-words AUROC of at most 0.60 for changes vs stays) is replaced by two gates, computed per build and on the whole dataset. Both use the same classifier: TF-IDF of 1–2-grams, logistic regression, 5 folds grouped by structure. The cells are the factorial cells at the "after" position and value indices {0, 2, 4}.

1. **No shortcut in the object and change words.** On the change phrase plus the destination alone (the timing clause removed), the grouped AUROC is at most 0.60, and its 95% bootstrap CI includes 0.5.
2. **No signal beyond the order of events.** On the whole changed sentence, the grouped AUROC is at most the *state oracle* plus 0.03. The state oracle is the AUROC of a scorer that knows only the timing state (persist, undo, redo, redo-undo) and nothing else.

**Reason.** In tier M the timing clauses of a set are word-anagrams, so the state is carried by word order alone. Reading that order is the competence under test. A 2-gram classifier reads it, and so does any reader. The old test therefore fails by construction.
- The state oracle is 0.787 in pilot 5d and 0.786 in batch 1.
- What must be ruled out is a signal in the other words, which is what gate 1 measures, and any signal beyond the timing state, which is what gate 2 measures.

**Data when written.** No study-model output exists. Before the gate was written, these numbers were seen:
- whole sentence: pilot 5d 0.876, batch 1 0.788;
- change plus destination: pilot 5d 0.659, batch 1 0.551.

Pilot 5d fails both gates. The cause is that the scene objects sit on generic furniture ("shelf", "ledge", "cart", "by the …") while the targets are named by their apparatus. The pilot's destinations are rewritten before scale-up, so that place words occur for target and scene objects alike, as they already do in batch 1. Tier E keeps its own masked gate and stays descriptive.

**Reviewer objection anticipated.** "You changed the test because you failed it." Answer:
- the old test cannot be passed by any design in which the state is carried by word order;
- the new gates are stricter where it matters: no residual signal outside the order of events;
- pilot 5d fails the new gates too, and its text is fixed, not excused.

## A9 · 2026-12-28 · block 2: new structures for thin domains and for high-school level in CHECK_LATER, and how they get roles

**Decision (main session, under the owner's instruction of 2026-12-28 to fix every open and partly fixed review item).**

**Why.**
- *Thin domains (review D3, F13).* Astrophysics has 10 structures, particle physics 13, modern physics 15, atomic physics 16 and waves 17. Per-domain results on these are noise.
- *High school (review D1).* High-school level is 31 / 0 between the halves, because all 31 high-school structures are earlier-used M0 / UPGRADED_V1 and so fixed FIRST_USE. The confirmatory half has no high-school structure at all, so no claim about that level can be confirmed.

**What is added: block 2, about 59 new structures.**
- 29 thin-domain structures: astrophysics +10, particle physics +7, modern physics +5, atomic physics +4, waves +3. These bring each domain to 20.
- 30 high-school structures spread over the large domains: mechanics, circuits, fluids, optics, thermodynamics, waves and electromagnetism.

**How they are built.**
- Block-2 structures are written in the m500_v2 text design from the start:
  - the same base-problem standards and admission gates as the 502;
  - formulas handled per F5;
  - C and K added where the physics allows;
  - instance 1;
  - the same tier-M and tier-E build, gates and wording pools.
- A failed structure is dropped, never forced. Counts are reported as they fall.

**Roles.**
- **When:** roles are drawn **once**, after every block-2 structure has passed its build gates, and before any model output on it and before the final exam.
- **Method:**
  - relatedness clusters are computed over all 502 + block 2;
  - a block-2 structure that is related to an existing structure joins that structure's cluster and takes its role;
  - the remaining block-2 clusters are allocated by the A5 method: Pocock–Simon minimisation, p = 0.8, over level, normalised domain, difficulty band, has C and has K.
  - The starting totals are the current A5 totals, so the method itself steers high-school structures into CHECK_LATER and thin-domain structures toward balance.
  - Randomness comes from a fresh `random.Random(20261207)`, consumed in sorted cluster-id order.
  - The script is committed before it runs.
- **Analysis consequence (pre-registered):**
  - block membership (original 502 vs block 2) is recorded per structure;
  - every FIRST_USE vs CHECK_LATER comparison is also reported with block as a stratum;
  - high-school confirmatory claims rest on block-2 structures and are labelled so.

**Also fixed here (review C1, C2).**
- **Empirical difficulty (C1):** the no-cue accuracy of each study model on each base problem.
  - Measured on FIRST_USE in the paradigm pilot and in G2, and on CHECK_LATER at confirmation.
  - Used as a stratum beside the structural band.
  - Reference models outside the study are parked with the other new-model items, and the paper says so.
- **Recall probe (C2):**
  - **Probe text:** for every structure and instance, a "no-numbers" version of the base problem. Every numeral and its unit is replaced by a letter name ("a mass m"), and the question is unchanged.
  - **Rule:** a numeric answer within the scoring tolerance of the gold is counted as recall. The guessing rate is estimated from the same models on the same probes with the gold of the *other* instance.
  - **Use:** structures with recall above that rate are reported as a stratum and excluded in a pre-registered sensitivity analysis.
  - **Build:** the probes are built as an additive dataset file, with the textbook-familiarity tag stored as a stratum.
  - The probes are run in the paradigm pilot on the 20 FIRST_USE structures, and on everything else together with the main runs.

**Data when written.** No study-model output exists on any m500_v2 cell. No block-2 structure exists yet.

**Reviewer objection anticipated.** "You put new problems into the confirmatory half by hand." Answer: they are not placed by hand. The same minimisation rule as A5, committed before the draw, allocates them, and block is a reported stratum.

## A10 · 2026-12-28 · problems from outside sources: block-2 base problems, a hard stratum, and the external test set (amends A9; replaces the 50-problem plan for review F-b)

**Decision (main session, owner's instruction of 2026-12-28: take as many problems from external sets as the research can use, directly or as inspiration).**

**Why.**
- *Who chose the physics (review C1, D3, F-b).* Every one of the 502 base problems was chosen and written by our own agents. A reviewer can say the set reflects what our writer finds easy to write. Base problems drawn by seed from sets other people wrote answer that.
- *Too easy (review C1).* Steps: 1 in 20 structures, 2 in 95, 3 in 209, 4 in 136, 5 or more in 42. Formulas were often handed over. Exam problems written by others need a formula to be chosen.
- *Natural text (review F-b).* A behaviour shown only on our controlled text may not hold on ordinary problems.

**Sources (checked 2026-12-28; snapshot files and sha256 in `docs/registry/v2/g1/external_sources_manifest.json`).**

| Source | Licence | Size | Usable pool after a mechanical filter |
|---|---|---|---|
| UGPhysics (HF `UGPhysics/ugphysics`, English) | CC BY-NC-SA 4.0 | 5,517 | 1,949 with one numeric answer and no figure word |
| PHYSICS-Verified (HF `yale-nlp/physics-verified`) | MIT, with a canary GUID | 1,034 | 347 text-only with at least one numeric answer |
| OpenStax *Astronomy 2e*, *University Physics* 1–3, *College Physics 2e* | CC BY-NC-SA 4.0 (per-book collection metadata) | numeric end-of-chapter problems: Astronomy 235 ("figuring for yourself"), University Physics 3,342 (problems and additional problems), College Physics 2,309 | after extraction, figure-free and single-answer filter |
| OpenStax *Physics* (high school) | CC BY 4.0 | 242 practice and end-of-chapter problems | as above |
| PhysReason, PRISM-Physics | MIT | 1,200 / DAG files | not yet inspected; optional |

**What follows from the licences.**
- Each derived item carries the licence and attribution of its source.
- The release is split by licence: items derived from NC-SA sources are released under CC BY-NC-SA 4.0.
- Items from PHYSICS-Verified carry its canary string.

**Use 1: block-2 base problems (amends A9's "how they are built").** Each block-2 structure is built on a base problem drawn from an external pool.

| Target (A9) | Pool |
|---|---|
| Astrophysics +10 | OpenStax *Astronomy 2e* |
| Particle physics +7 | OpenStax *University Physics* vol. 3, particle physics and cosmology chapter |
| Modern physics +5 | OpenStax quantum-physics and photons-and-matter-waves chapters |
| Atomic physics +4 | UGPhysics Atomic Physics; OpenStax atomic chapters (graduate-level items go to the hard stratum) |
| Waves +3 | OpenStax *University Physics* and *College Physics* waves and oscillations chapters |
| High school +30 | OpenStax *Physics* (high school) and *College Physics for AP Courses*; quotas: mechanics 6, circuits 5, thermodynamics 4, fluids 4, optics 4, electromagnetism 4, waves 3 |
| **Hard stratum +30 (new)** | PHYSICS-Verified and UGPhysics problems at levels "Laws Application" and "Practical Application"; the formula must not be given; at least 4 solver steps |

- **Draw order.**
  - Each pool is put in a fixed order: candidate ids sorted, then shuffled by `random.Random(20261207)`.
  - Candidates are taken in that order. Each one passes or fails the conversion checklist, which is B5.2 steps 1–7 plus our admission standard.
  - The first n that pass are used. Every rejection is logged with a reason code.
  - Nobody reads ahead in the order, and the order script is committed before it runs.
- **Source-agreement check.** Where the source publishes an answer, our solver graph, run on the source's original numbers, must reproduce it within the declared tolerance before any change. *Astronomy 2e* and the high-school *Physics* book publish no answers in their sources. For those, the check is recorded as not applicable and the other certification steps stand. A mismatch is a rejection (`SOURCE_DISAGREES`), logged with both values, whichever side is wrong.
- **Modes.**
  - *Adapted:* the source's setting, target and laws are kept, and the numbers and wording are ours. This is the default.
  - *Inspired:* a new problem on the same law and setting. Used only when a pool is exhausted, and flagged per structure.
- **Provenance fields** (added to the cell schema): `source`, `source_id`, `source_licence`, `adaptation_mode`.
- **Hard stratum.** Roles are drawn with the rest of block 2 (A9). If the study models' no-cue accuracy on it is below 0.50 in the paradigm pilot or G2, it is reported descriptively, by the rule A6 P5 uses for states.
- **Block 2 is now about 89 structures:** 29 thin-domain, 30 high-school and 30 hard.

**Use 2: the external test set EPC (replaces the 50-problem OpenStax plan; follows plan B5.3–B5.5).**
- **EPC-D (feasibility and development):**
  - a seeded sample of 30 candidates from each of UGPhysics, PHYSICS-Verified and OpenStax;
  - it measures yield, certification rate and baseline difficulty;
  - it may inform tooling and is never a test.
- **EPC-C (confirmation):**
  - **Sampling:** a seeded, domain-stratified sample, drawn after the G4 analysis code is frozen. Its size is fixed from the EPC-D yield to give at least 150 certified problems, and is written down before the draw.
  - **Building:** a firewalled adapter builds it (A11). It is opened once.
- **EPC-N (new problems, against contamination):** written blind (A11).
- **Cells per problem:**
  - the no-cue problem in the source's own wording;
  - R (a quantity that enters the answer changes);
  - D0 (another object's quantity changes);
  - D2 (an attribute of the same object that does not enter the answer), where the physics allows.
  - The cue sentences follow the tier-E rules, flag-word ban and premise rules. Golds are certified by the solver and the source-agreement check, then by the final exam.
- **No overlap.** A problem used as a block-2 base is removed from the EPC pools, and the reverse. The overlap audit (F15) covers both against the 502.

**Contamination.**
- The source problems are public and probably in pre-training data. The no-numbers recall probe (A9 C2) is run on each source original and on our adaptation, and reported as a stratum.
- Numbers are always changed in block 2. In EPC the no-cue cell keeps the source numbers, and a changed-number twin is added.

**The pools as built (s325, `results/m500_v2/external/pool_order.json`, metadata and text sha256 only).**
- 15,151 candidates; 6,758 eligible (OpenStax 4,687, UGPhysics 1,948, PHYSICS-Verified 123).
- Rejected mechanically: 1,249 with a figure, 5,114 not single-numeric, 2,638 duplicates across book editions.
- Available per pool (need): astrophysics 181 (10), particle 71 (7), modern 191 (5), atomic 488 (4), waves 134 (3); high school: mechanics 384 (6), circuits 240 (5), thermodynamics 223 (4), fluids 130 (4), optics 185 (4), electromagnetism 243 (4), waves 72 (3); hard 1,372 (30).
- The order file is byte-identical on a rebuild and reproduces from the snapshots (test).

**Data when written.**
- No model output exists on any external item.
- What was looked at: metadata counts after the mechanical filter above, and the first record of each source file, to learn its format. No problem was selected by its content.

**Reviewer objection anticipated.** "You picked the external problems that work." Answer: the order is fixed by a committed seed before any candidate is read, every rejection is logged with its reason, and yield is reported per source.

## A11 · 2026-12-28 · steps the plan gave to independent people, now done by firewalled agents and mechanical checks; one physicist review at the end of the whole dataset

**Decision (main session, owner's instruction of 2026-12-28).** No human work is available until the dataset is complete. At that point one physicist review is possible. Every step the plan assigns to an independent person is done as follows. The paper states the tier of each step and never calls an agent step expert validation (plan, tiers of validation).

| Plan step | Purpose | Done now by |
|---|---|---|
| B5.2(6) independent physics review of each adapted pair | catch wrong physics | (a) the source-agreement check (A10); (b) the solver certificate; (c) the qualified cross-family exam (GPT-6.1 Sol, medium); (d) a fresh-context adversarial Claude review per batch. A failure at any step drops the item. |
| B5.4(ii) EPC-C "by different staff after freeze" | the builder must not tune items to the claim | a *firewalled adapter*: a fresh Claude session started after the G4 analysis code is frozen. Its working folder holds only a frozen adaptation manual, the sampled source problems and the solver interface: none of our texts, wording pools, results or hypotheses. Its transcript is audited for any read outside that folder. Its output is hashed and committed before any model sees it. |
| B5.4(iii) EPC-N "new expert-authored problems" | problems that cannot be in any training data | a *blind novel set*: specifications (law × setting kind × level) are drawn by seed from a fixed table. A fresh author agent, firewalled as above, writes one problem per specification. A novelty audit follows: no shared 8-gram with any source pool or with our dataset, and the nearest-neighbour embedding similarity is reported. Then the full certification above. |
| P2 / B4 blind naturalness comparison | is our text as natural as other people's? | (a) a classifier that tries to tell our tier-E and EPC texts from the source originals (grouped AUROC, reported); (b) a fresh, blind agent rater given pairs in random order and asked which is the textbook original. Accuracy near 0.5 means our text cannot be told apart. |
| Blinded human solve time (difficulty) | difficulty not set by the writer | empirical difficulty from the study models' no-cue accuracy (A9 C1), plus the source's own level label where one exists |
| B4 human semantic validation; the "human study later" | an error rate measured by people | **the end-of-dataset physicist review** (below) |

**The end-of-dataset physicist review (pre-registered now).**
- **When:** after the whole dataset, block 2 and EPC are frozen. It may come after confirmation; the reviewer sees no model output.
- **What is reviewed:**
  - a stratified random sample of structures (domain group × half × block), drawn by seed;
  - every structure with any open flag;
  - a random sample of EPC items;
  - a random sample of exam rejections and acceptances, to estimate the judge's error rates.
- **Size:** set by the physicist time the owner can arrange. Proposed: 150 structures and 60 EPC items.
- **What it produces:** a defect rate with a 95% Clopper–Pearson interval, per stratum where the sample allows.
- **What happens to defects:**
  - every confirmed defect removes that item;
  - every analysis is reported on the certified set and, as a pre-registered sensitivity analysis, without the items the physicist rejected.
  - The data is not rebuilt.
- **Until then:** every claim is labelled at the panel tier. This resolves Gate B4 in the plan by the route the plan already gives: the panel as the interim tier, with the human study later.

**Honest limits (stated in the paper).**
- The adapters, authors and reviewers are Claude agents of the same family as the builders. Their independence is in context (firewall, fresh session, audited transcript), not in model family.
- The cross-family judge and the solver certificate are the independent checks. The final physicist review measures what is left.

## A12 · 2026-12-28 · findings of the fourth hostile review (fresh context, 20 structures), applied before scale-up

**Decision (main session, owner's instruction of 2026-12-28 to fix every finding in the data).**
- The review's verdict was FIX FIRST.
- The physics is clean: all 79,292 batch-1 final golds were recomputed with no mismatch, every K condition and C cancellation was checked, and all 50 timing clauses were read.
- What follows is applied to both builds before any structure beyond the 20 is built. No study-model output exists on any m500_v2 cell.

**Text fixes.**
1. **Participles fit the scene.** The shared r1 destination participle ("standing", "resting") contradicted the scene in 6,680 batch-1 cells. Examples: a load on a hook, a motor bolted to a beam, hanging rods, and cars "standing" while driving under cruise control.
   - Each structure declares the posture of each object (standing, resting, hanging, mounted, running), and the participle comes from that declaration.
   - A lint compares the participle with the verb of the object's scene sentence.
2. **Place words are balanced between roles by construction.**
   - In batch 1 every target was "on the …". All 4,112 in-force cells with a "by"/"in" destination were "unchanged", and some place nouns occurred only for scene objects.
   - Each preposition and each place noun used in a batch is assigned to target and scene objects in equal numbers across the batch's structures.
   - The 5 "by/in" scene destinations of batch 1 are rewritten accordingly.
3. **The R and D2 attributes are named equally often.**
   - A rule using only the timing state, the most-mentioned object and the most-mentioned attribute solved batch 1 at accuracy 1.0. The target was named 3–5 times against 2, and the R attribute 3–6 times against 1–3 for the D2 attribute.
   - The batch template now names the D2 attribute as often as the R attribute. Scene objects get stated D2 values in the scene-values sentence, and the link sentence names it.
   - Object salience is not changed: tracking which object changed is the task.
4. **S14's D2 is a same-object attribute.** The old D2 was the mass of the motor, another object. It is replaced by an attribute of the load that does not enter the target.
5. **Tier-E slips.**
   - All 10 batch-1 D0 lines used a relative clause ("…, which stayed …") while R and D2 used "and …". The continuation form is now balanced across kinds.
   - The ungrammatical N_D0 lines are rewritten: S06, S16, S10, S27, S62.
   - Three more lines are rewritten: S14 D0 ("when the load was weighed again", which implies a measurement), S42 D2 (no timing), and S27/S14 D2 (awkward).
6. **N stems read naturally.** No "nobody in the building ever wrote down", and no "weighed but unrecorded".
7. **Scene plausibility, place words only:**
   - S36: rods hang in frames on stands, not shelves;
   - S10: "leg block" is renamed;
   - S42: "6.5 V battery", not "battery cell";
   - S27: the deep tank stands in a pit.

**Design addition: K_out is built now where the physics allows** (admission standard 2.4: "K_out cells certified where feasible").
- **Why.** A K cell whose condition holds is always "unchanged", so on its own it only tests whether a threshold sentence is ignored. The K_out cell is the same sentence with a value past the threshold, so the regime switches and the gold changes. It tests whether the model checks the condition. Building it after scale-up would mean new text, which is ruled out.
- **What is built.**
  - Kind `K_out`, family `K`, effect "changes".
  - Values on the far side of the threshold, beyond the A12 margin rule below, at study value indices {0, 2, 4}.
  - The gold comes from the counter-regime branch of the graph: for example, a blown fuse gives zero current, and an open relief valve holds the setting pressure.
- **Infeasible cases** are recorded with a reason, never imputed.
- **Analysis.** The freeze candidate's rule stands: regime checking is a mechanism question only if K_out exists in at least 30 clusters. Otherwise it is behaviour only.
- **Margin rule.** Every K value and every K_out value is at least 20% away from its threshold, measured relative to the threshold. This keeps the condition check from turning into a precision test. The S06 fuse (0.55 A against 0.50 A) and the S16 fuse (0.65 A against 0.60 A) are widened.

**New gates (both builds, and on the whole dataset at the end).**
- **G-slot:** for each categorical slot feature alone, the timing oracle plus that feature has a grouped AUROC at most the oracle plus 0.01. The features are preposition, place noun × role, participle, body frame, lead and scene order. A8 gate 2 stays.
- **G-count:** the AUROC of the counting rule (timing state × most-mentioned object × most-mentioned attribute) is at most the oracle plus 0.03, computed with the attribute part only. The object part is reported, not gated.
- **G-posture:** the participle lint of fix 1.
- **G-margin:** the 20% rule.
- **G-d2-same-object:** the D2 attribute belongs to the target object.
- **`physically_valid` is per structure.** The bounds that were checked by hand (for example S36 offset < L/2, S11 cruising speed < top speed) become per-structure validity predicates in the spec, and a build fails if any cell violates one.

**Analysis rules fixed now.**
- N cells are always "unchanged" by design. They are analysed only paired with their numeric twins, never pooled with numeric cells in a classifier or accuracy table.
- Recall probes: a hit is read as recall only against the chance-match baseline of A9 C2. The probe fragments ("Take g.", "with c;") are rewritten as full phrases ("take g as the gravitational acceleration").

**Data when written.**
- No study-model output exists on any m500_v2 cell.
- The numbers above come from the review's own scripts on the builds of 2026-12-28, 08:09.

**Reviewer objection anticipated.** "You tuned the text to your own classifiers." Answer:
- every fix removes a cue that a fixed, simple rule could use, and none of the rules looks at model behaviour;
- the gates are written before the rebuild;
- the same gates apply to all 502 structures and to block 2.

**A10 addendum (2026-12-28): how block 2 and EPC stay disjoint.**
- Block 2 takes each pool's committed order from the front.
- EPC takes the committed order from the back: `external_pools.epc_order`.
- A candidate opened by either use is recorded in one shared decision log, and the other use skips it.
- **EPC-D sample** (`s330`, `results/m500_v2/external/epc_d_sample.json`): the last 30 candidates of each source in the committed order. No id falls in the first 3 × quota of any block-2 pool.

**A12 addendum (2026-12-28, 17:00): what the rebuild did beyond the plan, and the rules it fixes for the other 482.**
- **Applied:** all A12 items on the 20 structures. Both builds pass 27 of 27 gates and rebuild byte-identically. The before/after numbers are in J15.1-165.
- **Three gate runs, all kept** (`/scratch/pabitra/physmon/m500_v2/fix21/{run1,run2}`, `final_520548.log`). Run 1 failed A8.1 in batch 1 (shared place nouns became anti-predictive under leave-one-structure-out: 0.38, CI excluding 0.5). Run 2 failed A8.2 in batch 1 (0.825 against 0.816): "lamp" and "heater" only ever named unchanged scene objects. Run 3 passed.
- **Accepted, and turned into construction rules for every later batch, so no gate is passed by item-by-item renaming:**
  1. **Lexical uniqueness.** Within a batch, no place noun and no scene-only object noun is reused across structures. A noun that names a scene object in one structure may not name only scene objects elsewhere. S42 lamp -> bell and S06 heater -> fan follow this rule.
  2. **One participle per structure** where the three objects' postures differ: "located" (S14, S551, S606, S629). The participle cannot then separate target from scene.
  3. **K_out is considered for every structure with a K family.** Each infeasible case gets a written reason. On the 20 there are 3 feasible (S06, S25, S42) and 5 infeasible, each with a reason in the spec. The K_out mechanism question stays conditional on at least 30 clusters (A12), decided after the 482 are built, not before.
- **Gates on later batches are run once on the build as constructed.** A failure is reported with the batch, and any fix becomes a rule applied to every batch, recorded here.
- **Zero golds.** The S06 and S42 K_out golds are exactly 0 (a blown fuse). They are graded exactly: the absolute tolerance of 1e-9 covers only floating-point noise.
- **Pre-existing, unchanged:** `scripts/v2/s170_sampled_run.py` and `src/physmon/scoring/grading_views.py` differ from `g1_frozen_files_sha256.json`. Both were changed in recorded commits (A2 grader v2, commit 014bc977, and the vLLM start fix, dff5918d). Nothing in this session touched them. The frozen-hash file is left as it is, as the record of the G1 freeze.

**A10 addendum 2 (2026-12-28, 17:45): EPC-D result and the EPC-C sampling rule.**
- **EPC-D** (development only; `s331`, `results/m500_v2/external/epc_d_{records.json,yield.md}`): 90 candidates decided in order, 28 accepted.
  - Yield: OpenStax 8 of 30, UGPhysics 12 of 30, PHYSICS-Verified 8 of 30. Pooled 31% (Clopper–Pearson 22%–42%).
  - 34 items reached certification; all certify, and 244 of 244 planted errors were caught.
  - Values were written down blind, before any source answer was opened. I checked the final graph values against that list.
  - The screen was one agent, not firewalled. That is allowed for EPC-D, which is never a test.
- **Manual changes made from EPC-D**, before any EPC-C candidate is opened (section 2, steps 1 and 7, each dated in the manual):
  - a multi-part problem is kept as its first part;
  - multiple choice is rejected;
  - the outside-data rule;
  - a duplicate check on law and input values, because the 8-gram check missed the one real duplicate.
  - The manual's sha256 is recorded in the freeze record when the EPC-C adapter starts.
- **EPC-C sampling rule (replaces "size fixed from the EPC-D yield"):**
  - Per source, candidates are taken from the back of the committed order, skipping EPC-D ids and any id opened by block 2. Each is decided in turn, until the source's quota of accepted, certified items is reached or the pool runs out.
  - Quotas: OpenStax 75, UGPhysics 60, PHYSICS-Verified 15, so 150 in all.
  - PHYSICS-Verified is capped because only 123 are eligible: 30 went to EPC-D, and the block-2 hard stratum draws from the front.
  - Every opened candidate is recorded. The number opened per source is reported.
  - If a pool runs out, the shortfall is reported and no rule is relaxed.
  - The domain mix is reported, not forced: the order within each source is already a seeded shuffle.
- **Kept as the manual says, flagged for the physicist review:**
  - a source answer with one significant figure gets a tolerance from its precision (for example UGPhysics Wave Optics/5330: our 1.887 against "2");
  - 4 accepted OpenStax items have no published answer;
  - 4 accepted items rest on a convention the text leaves open (listed in the records).
- **Licences in the repository:** `epc_d_specs.py` holds source wording under CC BY-NC-SA 4.0 (OpenStax, UGPhysics) and MIT (PHYSICS-Verified, canary string kept in the file). The release stays split by licence (A10).

**A12 addendum 2 (2026-12-29, 03:30): batch 2 run 1 failed 4 of 27 gates; the fixes, as rules for every later batch.**
- **Run 1 (as constructed, job 521058 and its rerun):** 23 of 27 gates pass. Failed: linter (10 errors, 6 duplicate-prompt groups), foils (12 S213 C cells), alignment (672 S253 N cells on Qwen), mention_count (S303). The run-1 gate files are kept in `results/m500_v2/batch_02/run1/`. Pilot 5d and batch 1 manifests stayed byte-identical.
- **Rules, applied to batch 2 and to every later batch (none is an item-by-item escape from a gate):**
  4. **Wording uses only the linter's existing vocabulary.** Isolation notes and tier-E sentences may not use banned markers ("no part" in S566), and direction words come from the existing list ("warmer" in S52 is reworded). The lists are not widened after a failure: widening would loosen the check for batches already passed.
  5. **Short numerals by unit choice.** No displayed numeral may need digit grouping or be so long that no equal-length "nothing stated" phrase exists on all three tokenizers. The unit scale is chosen to keep it short (S361 wave number per nanometre; S253 intensities in mW/m²). The values themselves are unchanged.
  6. **Dimensionless outputs print no unit.** A display unit of "1" is a bug: it printed "0.0325 1." and made two control kinds identical in S545. Shared code is extended to print dimensionless quantities bare, and the spec validator rejects "1" as a display unit. Batch 1 and the pilot have no such output, so their builds must stay byte-identical.
  7. **No foil may equal the gold.** Study values are chosen so that no foil (wrong_law and the others) equals the gold within grading tolerance in any cell (S213 C: u = 28 is replaced).
  8. **Mention balance is met at construction** (S303: the wall distance gets the missing mention).
  9. **Formula markers are registered.** Every structure whose base text drops a standard formula (F5) registers its `STANDARD_FORMULA_MARKERS`, so the formulas gate actually checks it (S545, S566, S631 in batch 2).
  10. **A fast pre-check runs before every full build:** one instance per structure, covering the linter, mention counts, foil collisions, null-phrase length on all three tokenizers, single-token nouns and the unit rules above. It catches in minutes what the full build and gates find in about 75 minutes. It adds no new acceptance criterion; the 27 gates remain the test.
- **Run 2** is the build with rules 4 to 10 applied. Its gates run once, and both runs are reported.
- **Run 2 (job 521137, 2026-12-29):** 27 of 27 gates pass. Build manifest sha256 `ecad91dc5575f7930b05c92338b4b9921f5be6c36ffb6112327908e573a86d80`. Pilot 5d and batch 1 are byte-identical (`8b514582…`, `45a1a468…`). Batch 2 is accepted.
- **Rule 7, scope made precise (same day, before any model sees batch 2):** the rule as first written ("no foil equals the gold in any cell") is stronger than the frozen foil gate. It applies to the foils that gate tests, the family-decisive ones (for example wrong_law in C), and those are met. Incidental coincidences of the other foil types (scene-misuse, D2-misuse and the rest) are not removed: batch 2 has 11,714 of 1,337,190 and the accepted batch 1 has 25,666 of 1,779,253. Removing them would change values in batches already accepted. Instead, **any analysis that labels an answer as a foil match drops, per foil type, the cells where that foil equals the gold, and reports how many it dropped.** A foil equal to the gold cannot show misuse. The pilot analysis (s334) does not use foil matches.
- **Shared-code extensions in batch 2, all additive, earlier builds byte-identical:**
  - `p5d.py`: number patterns "0.0d" and "0.00d";
  - `batch_build.py`: rejects the display unit "1"; dimensionless outputs print bare;
  - `superset.py`: "mW/m²" added to the unit words;
  - `p5d_spec.py`;
  - `batch_specs/display_units.py` registers 1/nm and mW/m² at run time, because `dimensions.py` is frozen;
  - S545 drops its "convertible unit" control, with a recorded reason: a dimensionless target has no other unit.

**A12 addendum 3 (2026-12-29, 07:45): batch 3 run 1 failed 3 of 27 gates; diagnosis and rules 11 and 12.**
- **Run 1 (job 521179, as constructed):** 24 of 27 gates pass.
  - **A8.1 (change and destination) fails:** words AUROC 0.603, CI 0.556 to 0.634, so the CI excludes 0.5. Chars 0.680. The sentence without lead and state clause scores 0.607.
  - **A8.2 fails:** 0.832 against 0.816.
  - **posture fails:** 2 errors. S203's target evidence was declared as a string that does not match the base text. This is a declaration error; no prompt changes.
  - Batches 1 and 2 scored 0.52 on A8.1.
  - Pilot 5d, b01 and b02 stayed byte-identical. Run 1 is kept in `results/m500_v2/batch_03/run1/`.
- **Likely cause, to be confirmed from the classifier's fold weights before any change:** the attribute names split by role. Every length-unit changed attribute is a "... length" (S236, S13, S35), while four same-object attributes are "... height" (S516, S236, S13, S35). The word "height" then always means "stays", and a classifier trained on other structures carries that across.
- **Rule 11, attribute-name balance:** within a batch, no head noun of an attribute name ("height", "length", "mass", ...) may appear in three or more structures in only one role, changed (R) or same-object (D2). The pre-check s335 tests this. Values and physics are unchanged; only the choice of which measurement of the object is the D2 attribute, or its name, changes.
- **Rule 12, noun roles across batches:** a noun reused from an earlier batch keeps its role there (place, target object or scene object). In b03 "dish" was a b02 place, so S516's object is renamed.
- Run 2 follows with rules 11 and 12 and the posture declaration fixed. Its gates run once, and both runs are reported.
- **Run 2 (job 521295):** 27 of 27 gates pass. A8.1 words 0.518 (CI 0.480 to 0.558) and 0.530; A8.2 0.794 and 0.795. Build manifest `16e194b7…`. Pilot 5d, b01 and b02 are byte-identical. Batch 3 is accepted.
- **Diagnosis of run 1** (`/scratch/pabitra/physmon/m500_v2/b03/diagnosis_run1.md`): "height" is the largest weight and held-out effect. Removing it alone gives 0.566 and 0.815, so it is the main driver but not the whole excess.
- **Run-2 changes in batch 3:**
  - S516: "dish" became "basin"; D2 "wall height" became "handle length".
  - S13: "pivot height" became "pivot elevation".
  - S236: "floor height" became "floor clearance".
  - S203: posture evidence fixed.
- **Rule 12 on accepted batches:** b01 has one violation, "cart", a scene object there and a place in pilot 5d. Accepted batches are not changed. The case is recorded, and the pooled check below covers its effect.

**A12 addendum 4 (2026-12-29, 10:30): a pooled shortcut check across batches, written before its first result.**
- **Why:** batch 3's character-n-gram AUROC on A8.1 is 0.617 and 0.613 in run 2. Characters are reported but not gated by A8. The earlier builds sit between 0.486 and 0.520. With ten structures per batch, one fold is a tenth of the data, so a per-batch gate is noisy, and patterns that span batches are invisible to it. The final analyses pool batches.
- **Check (`scripts/v3/s336_pooled_shortcut.py`):** the unchanged A8.1 and A8.2 gate functions run on the rows of all accepted builds together, with folds grouped by structure. Words are held to the A8 limits. Characters are held to the same limits (0.60, and the oracle plus 0.03) as a release-level check.
- **When:** run now on the first 40 structures (pilot 5d and b01 to b03), then after every five batches and on the release.
- **If it fails:** the diagnosis is done the same way (fold weights first). The fix is a construction rule applied to every batch built from then on. Accepted batches are changed only if a pooled failure is traced to them, and then through a dated amendment.
- **The pooled check's first submission (job 521365) crashed before computing anything.** It loaded the batch builds with the pilot bundle (KeyError 'S06'). The script now loads each build with its own bundle (`--builds name=dir`), and the check is resubmitted unchanged in substance (job 521627).

**A12 addendum 5 (2026-12-29, 13:00): batch 4 run 1, and rule 13.**
- **Run 1 (as constructed):** 25 of 27 gates pass.
  - premises_certificates and domain fail for one reason: in S515 instance 1, a scene tank's depth (1.3 m) equals the target's base depth. This is a construction bug; the certificate gate caught it, and the pre-check missed it because it built instance 0 only.
  - A8.1 passes on words 0.512 and characters 0.516. A8.2 passes on words 0.796.
  - Earlier builds are byte-identical. Run 1 is kept in `results/m500_v2/batch_04/run1/`.
- **Rule 13:** the pre-check tests every instance for scene, D0 or D2 values equal to a target input, a study value or another declared value of the same unit.
- **Also fixed before run 2:** three awkward wordings the worker reported (S453 tier E, S252, S201). These are quality fixes. Run 2's gates test them.
- **Unit re-rendering (`RENDER_CHANGES`, new in b04):** a gold printed in another unit (S252 GJ/Mm, S201 g, S581 aJ·fs and nm/fs) must equal the certified v1 gold times the exact conversion factor in every cell. The worker checks every cell.
- **Physicist-review list:** S212 says "a voltage of" without "rms". The quantity cancels, so the answer does not depend on it, but the wording is checked.
- **Run 2 (2026-12-29):** 27 of 27 gates pass. Manifest `6f733b23…`. Earlier builds are byte-identical. Batch 4 is accepted.
  - Unit re-rendering: 20,929 of 20,929 cells match the v1 gold times the factor (largest relative difference 2.2e-16).
  - `p5d_spec.py` gains the posture "flying" (S252, "a satellite flying in a fleet"). The change is additive.

**Pooled check, first result (job 521627, first 40 structures; A12 addendum 4), reported as it came out:**
- **A8.1 fails on its CI criterion:**
  - words, change and destination: 0.547 (CI 0.503 to 0.584);
  - sentence without lead and state clause: 0.566 (CI 0.524 to 0.604).
  - Both are below 0.60, but neither CI includes 0.5.
- **A8.2 passes:** 0.798 and 0.810 against 0.816, with oracle 0.786.
- **Characters are within the limits:** A8.1 0.538 and 0.540; A8.2 0.615 and 0.725.
- **Reading:** with 40 structures the CI is narrower than in a batch of 10. A small cross-batch word signal (about 0.55) now shows that no single batch could. The CI criterion is kept as written, and the result counts as a failure.
- **Next, as pre-registered:**
  - diagnosis from fold weights (job 521836, `/scratch/pabitra/physmon/m500_v2/pooled/diagnosis_first_40.md`);
  - the pooled check on the first 50 (job 521837).
  - Any fix is a construction rule for batches built from now on. Accepted batches change only if the failure is traced to them, by a dated amendment.

**A12 addendum 6 (2026-12-29, 15:30): diagnosis of the pooled A8.1 failure, and rule 14.**
- **Diagnosis** (`/scratch/pabitra/physmon/m500_v2/pooled/diagnosis_first_40.md`): the signal comes from place and destination nouns reused across structures in a consistent role.
  - The largest held-out effect is "pad" (+0.058), then "counter", "water", "board", "table", "slab", "ledge", "bench", "rear", "edge", "desk" and "crate" (each 0.016 to 0.025).
  - A target's place noun appears in the changing cells; a scene's place noun appears only in non-changing ones. When the same noun keeps the same role in another structure, a classifier trained on one structure carries it to the other.
  - The signal is spread over many nouns. Removing the top 1, 3, 5 or 10 words does not bring the CI to include 0.5 on both texts. So no single rename fixes it.
  - Per batch: pilot 0.595, b03 0.588, b02 0.539, b01 0.504.
- **Rule 12 had made this worse:** it asked a reused noun to keep its role, target object versus scene object, and that is exactly what carries the signal. **Rule 12 is narrowed to the category only:** place versus object. A place noun is not reused as an object noun, and the reverse.
- **Rule 14, dataset-wide role balance of reused nouns:**
  - For every place or object noun used by two or more structures over all accepted builds, count its uses as target (or target's place) and as scene (or scene's place).
  - A new batch may use an already-used noun only in its deficit role, or in either role while the counts are equal. Otherwise it uses a new noun.
  - The imbalance of a noun therefore never grows, and the existing imbalance shrinks as batches are added.
  - The pre-check s335 computes the table from all accepted builds and fails a batch that breaks the rule.
- **Accepted batches are not changed now.** Rule 14 counterbalances them from the next batch on. The pooled check runs again after b09. If the pooled CI still excludes 0.5 then, and the diagnosis still points at nouns in accepted batches, those nouns are renamed by a dated amendment. A rename changes no value, gold or physics, and is followed by a full rebuild and re-gating of the batch.
- **Pooled check on the first 50 (job 521837, with b04), reported as it came out:**
  - **A8.1 fails:** 0.566 (CI 0.531 to 0.603) and 0.575 (0.544 to 0.611).
  - **A8.2 now also fails:** 0.816 and 0.819, against the limit 0.8159 (oracle 0.7859).
  - **Characters pass:** A8.1 0.575 and 0.580; A8.2 0.646 and 0.751.
  - **Reading:** the signal grows as batches are pooled. That fits reused nouns: each new batch adds more cross-structure matches.
  - **Next:** a diagnostic simulation (job 521845). Every content word used by 2 or more structures, but by no more than 20% or 40% of them, is made unique to its structure, and the unchanged gate functions run again. If that brings both gates within limits, renaming reused nouns is shown to be the right fix. The decision on accepted batches is then taken at once, not deferred to b09, because the failure is now on both gates.

**A12 addendum 7 (2026-12-29, 17:00): the simulation confirms the cause; reused nouns in accepted builds are renamed.**
- **Simulation (job 521845; `/scratch/pabitra/physmon/m500_v2/pooled/sim_unique_first_50.json`):** every content word used by 2 or more structures, but by at most 20% of them (69 to 88 words, depending on the text), was made unique to its structure. The unchanged gate functions then give:
  - A8.1: 0.502 (CI 0.495 to 0.510) and 0.506 (0.502 to 0.512);
  - A8.2: 0.787 and 0.788, against oracle 0.786.
  - The 40% threshold gives the same.
  - So the whole pooled excess is carried by reused content words. Nothing else in the texts carries it.
- **Decision (the "traced to accepted batches" case of addendum 4):**
  - **Rule 15, dataset-wide uniqueness of nouns.** Every place noun and every object noun (target, scene, D0 and destination nouns) is used by one structure only, across the whole dataset. Where a common surface or object word cannot be avoided, rule 14's role balance applies instead, and the word is listed. Rule 15 replaces rule 14 as the default; rule 14 remains the fallback. Attribute words such as "length" and "mass" stay under rule 11.
  - **Rename pass on pilot 5d and b01 to b04:** every reused noun is kept in the first structure that used it (build order: pilot 5d, b01, ...) and renamed in the others, to a new noun used nowhere else. Renames change no value, gold, unit or physics. Each build is rebuilt and re-gated in full (27 gates). The new manifests replace the old ones as the accepted builds, with the old builds and gates kept. The pooled check then reruns on all accepted builds and must pass.
  - b05 uses only nouns that no earlier build uses, so it needs no rename.
- **The GPU paradigm pilot (A6) keeps its registered texts** (the pre-rename pilot 5d and b01 subsample). It chooses the readout paradigm, and no result of it enters the final analyses. It is not re-planned, so it keeps its place in the queue. This is stated here so that nobody reads its texts as the released ones.

**A12 addendum 8 (2026-12-29, 19:00): batch 5 run 1, the attribute-word half of the same problem, rule 11 strengthened.**
- **Run 1 (as constructed, rule 15 nouns throughout):** 25 of 27 gates pass.
  - A8.1 fails on its CI: words 0.573 (CI 0.526 to 0.616) and 0.585.
  - A8.2 fails: 0.819 and 0.820, against 0.8157.
  - Characters pass. Run 1 is kept.
- **Diagnosis** (`results/m500_v2/pooled/diagnosis_b05.md`): with every noun new, the signal sits entirely in attribute words: "load" (+0.069), "length" (+0.043, a stays-word here) and "distance" (+0.039). Removing those three words gives exactly 0.5. Rule 11 allowed a head word to be one-role in up to two structures, and in a batch of ten that is enough to carry across.
- **Rule 11, strengthened:**
  - (a) Within a batch, an attribute head word used by two or more structures must be used in both roles, R and D2.
  - (b) Dataset-wide, the rule 14 logic applies to attribute head words: a word already used goes only in its deficit role, unless its counts are equal.
  - The pre-check tests both.
  - The rename pass on pilot 5d and b01 to b04 also brings their attribute head words to role balance where the physics allows another D2 measurement or name. Where it does not, the word is listed.
- **S51 keeps its K family.** Rule 6 forbids printing the unit "1", not dimensionless quantities. A dimensionless K threshold, here the compression-ratio limit, is printed bare like any other dimensionless value. The worker's reading, which dropped the only K in the batch, is corrected.

**A6 addendum (2026-12-30): the Llama pilot run, a scorer defect found by feasibility check 2, and the regrade.**
- **Run:** `m500v2_pp_llama8b_20261228` completed on H200 (job 521075, 2026-12-30 17:44 to 19:45, after the Sharanga outage): 228 of 228 shards, 232,160 records, collected with `s327 collect`. The Qwen run's first job (521069) died in the outage before finishing any shard. It is requeued, with more copies on H100 and A100, because gpunode7 (H200) is now drained by Slurm.
- **Defect.** The runner's completeness check reads "Answer: 0.5 A." as a complete answer, but `scoring.parse_answer_line` kept the closing period in the unit ("A.") and graded the answer wrong. 178,317 of the 210,913 complete answers end with a period. The runner's direct Q_state accuracy was 0.035; the declared-unit grading view, computed in the same records, gave 0.58.
- **Fix, as A6 check 2 prescribes (the parser is fixed on the pilot records, and the data is not changed):**
  - `scoring.parse_answer_line` drops one closing period from the unit, with a test in `tests/v3/test_scoring_period.py`.
  - `scripts/v3/s337_regrade_pilot.py` writes `graded_records.jsonl.gz` beside the untouched `raw_records.jsonl.gz`, and keeps the runner's grades as `correct_runner`.
  - **Transitions:** 89,259 wrong to correct; 0 correct to anything else; completion statuses unchanged.
  - The contract version string is unchanged: the contract is the same, and only its parser was wrong.
  - **Every pilot analysis uses the regraded file.** The Qwen run, registered at cf275998, will need the same regrade.
- **Check 2 itself (parse rate ≥ 0.95 per format):**
  - Direct answers: 1.000.
  - Reason-then-answer: 0.698, which **fails**.
  - The failure is not a parser failure. 20,618 of 70,256 reasoning samples hit the 1,536-token budget with no answer line. In about half of them, by a crude repetition test, the model is looping ("However, this is incorrect. ..."). Among reasoning samples that ended, the parse rate is 49,009 of 49,638 (0.987).
  - As fixed in advance, an unparsed sample counts as not correct. The failure is recorded as it is. What it implies for the G3/G4 reasoning budget is decided in the A6 decision entry, after Qwen. It is not decided from Llama alone.
- **Interim Llama-only numbers (s334 on the regraded file).** These are descriptive: P5's "every model" condition and P4 need Qwen.
  - P1: 6 of 20 structures ≥ 0.80, so the T2 reasoning regime for Llama.
  - P2: 0 of 20 structures ≥ 0.40. Direct final accuracy is 0.019, so direct finals are not usable for Llama.
  - Reason-then-answer final accuracy: 0.074.
  - Q_state medians by state: persist 0.494, undo 0.428, redo 0.527, redo-undo 0.494.
- **Research note for P4, recorded now:** a model that solves 2 to 7% of the base problems gives little behavioural signal on whether a cue changes its answer. This weighs on the primary-model choice, which the plan's G2 rule makes.

**A12 addendum 9 (2026-12-31): b05 run 2, and rule 16 (preposition balance).**
- **Run 2** (job 522827, after the outage) applies addendum 8: attribute words renamed to meet rule 11 (a) and (b), S51's K restored and printed bare, settings moved to new nouns.
  - The two run-1 failures pass: A8.1 0.489 (CI 0.457 to 0.500) and 0.495 (0.467 to 0.500); A8.2 0.785 and 0.785, against 0.8157.
  - **`slot_balance` fails,** which it did not in run 1: the pooled preposition feature is 0.800, against a limit of 0.7957 (oracle 0.7857 + 0.01).
  - **Cause:** moving S393's three places to "in" left one "on" in the batch, "the kit on the campus" (S596), and it is a target. A preposition used in only one role is a role clue.
  - The pre-check did not test slot features, so the build was the first place this showed.
  - Run 2 is kept as it is.
- **Rule 16, preposition balance:** the pre-check (s335) computes the slot features of the `slot_balance` gate on the batch spec before any build.
  - It fails if any slot feature would exceed its gate limit.
  - It also fails if a preposition is used in one role only across the batch.
  - Run 3 gives the S596 target a new noun that takes "in" (rule 15). Nothing else in S596 changes.
- **Run 3 is accepted (2026-12-31):** 27 of 27 gates (full build job 522912, identity job 522913). Manifest `c8233c72ef37b703eb0c003b3334f4db6586cf20503dae87c9da99d1d1913426`, the same in build and rebuild.
  - The S596 target is now "the kit in the wing" (rule 15); its physics and values are unchanged.
  - `slot_balance` 0.786 / 0.786; A8.1 0.500 / 0.500 (chars 0.505 / 0.518, CIs include 0.5); A8.2 0.786 / 0.786.
  - **The s335 rule-16 check** runs the gate's own `p5d_checks.slot_gate` on the batch's instance-0 cells, together with the one-role preposition test. It has a test with a deliberately failing case.
  - Pilot 5d and b01 to b04 rebuild to their accepted manifests; tests pass (26 for b05, 122 for the older builds).
  - Runs 1 and 2 are kept in `results/m500_v2/batch_05/run1/` and `run2/`.

**A12 addendum 10 (2026-12-31): rule 17, textbook units and notation (decided before the fix is built).**
- **Finding** (audit of every unit printed in pilot 5d and b01 to b05):
  - **The dataset convention for fixed constants is v1's e-notation,** e.g. "1.675e-27 kg", "6.626e-34 J". Pilot 5d, b01 and b02 print it, and so did m500_v1.
  - **b04 and b05 changed four structures' constants to units almost no physics text uses:** S581 (h in aJ fs), S654 and S658 (h in aJ fs, the electron mass in qg, "that is quectograms"), and S577 (fissions per attosecond, a cross-section in attobarns, the proton mass in yg). No recorded reason was found beyond rule 5. Rule 5 is about numerals that have no equal-length null phrase; it does not ask for this.
  - **Values and golds are right** (render checks pass).
  - **The risk:** a model's errors on such text would partly measure unfamiliar units, not the use of relevant quantities. A reviewer would rightly call it unnatural.
- **Rule 17.** Every printed unit is one a physics textbook or paper uses for that quantity.
  - A fixed constant is printed in the dataset's e-notation convention, or in a unit physicists commonly use for it (eV fs, eV nm, keV/c², MeV/c², barn, neV for ultracold neutrons, PHz in optics).
  - No SI prefix below yocto or above yotta appears anywhere, and no attosecond rates or attobarns. Another rare scale (aJ, yg) needs a written reason that a textbook uses it for that quantity.
  - Rule 5 still holds: every numeral needs an equal-length null phrase on all three tokenizers.
  - s335 gets a unit allowlist check over all printed units.
- **Fix:**
  - S581 is re-rendered in a new b04 revision. S654, S658 and S577 are re-rendered in a new b05 revision. Values and golds stay the same, checked cell by cell against the v1 gold times the factor.
  - The old builds are kept. The fix runs after the rename pass, so that each build changes once more at most.

**A6 addendum 2 (2026-12-31): the Qwen pilot run, and parser v2 for answer lines in markup. Written before any accuracy under v2 was computed.**
- **Run:** `m500v2_pp_qwen7b_20261228` completed on H200 (jobs 521069 and 522901 working one shared queue; 2026-12-31). 228 of 228 shards, 232,160 records, collected (job 523308). The four H100/A100 copies still pending were cancelled once the H200 copies were nearly done.
- **First regrade (s337, the period fix):** 32 records went wrong to correct and none correct to anything else.
- **Check 2:**
  - Direct answers: 1.000.
  - Reason-then-answer: **0.747, which fails.** 16,791 reasoning samples are UNPARSEABLE and only 974 BUDGET_EXHAUSTED.
- **The UNPARSEABLE samples ended normally** ("stop"). Counted by the form of their last line, they split as follows:
  - 12,249 have an `Answer:` line written in Markdown or LaTeX ("**Answer: 0.43 A**", "Answer: \(0.5 \, A\)").
  - 3,445 give only a `\boxed{…}` answer, with no `Answer:` label.
  - 1,059 have an `Answer:` label with no number on that line, mostly "Final Answer: Answer: 12 W", which the current pattern misses.
  - 38 have an `Answer:` line that is not the last line.
  - Llama's 627 UNPARSEABLE samples: 59 written in markup, 139 with a label but no number, and 429 with no answer marker at all.
- **Parser v2 (`answer_line_v2`), as check 2 prescribes. It is applied to every record of both runs and both formats.**
  1. The output is normalised with the frozen markup normaliser `reasoning_contract_v2.normalise_markup`, the same one the frozen O2 recovery rule uses.
  2. The last non-empty line, with a closing period removed, is read. Any leading labels "Final Answer:" and "Answer:" are stripped, in any order and any number. What remains must be `<number> [<unit>]`. A last line that is a bare `\boxed{<number> [<unit>]}` (or a line of display math containing only that box) also counts.
  3. A final answer must be explicitly marked: an `Answer:` or `Final Answer:` label, or a box. Any number elsewhere in the text is never read as the answer.
  4. Two or more marked answers that disagree make the sample MULTIPLE_CANDIDATES, as before.
  5. BUDGET_EXHAUSTED stays as it is.
- **Why boxes count:** `\boxed{}` is the standard final-answer marker these models are trained on, and it is unambiguous. The estimand is how the model uses relevant quantities, not whether it follows the answer format. Format compliance is still reported.
- **The strict v1 reading stays as the recorded sensitivity view,** and both are reported side by side.
- **Records:**
  - The raw records and the first regrade are untouched. v2 writes `graded_records_v2.jsonl.gz` and refuses to overwrite.
  - Every record keeps its v1 status and grade as fields.
  - Transitions are reported for both runs. Any record going from correct to wrong under v2 is listed one by one.
- **What a failure after v2 means:** if a format still parses below 0.95 under v2, the failure stands and is recorded. Its consequence for the G3/G4 prompt (a reminder of the format, the token budget) is decided in the A6 decision entry, not by loosening the parser further.
- **Result under parser v2 (s338, job 523409):**
  - **Parse rate:** Qwen reason-then-answer goes from 0.747 to **0.970, which passes check 2.** Llama goes from 0.698 to 0.699 and **still fails**, because 20,618 samples ran out of budget.
  - **Direct format:** unchanged in both runs.
  - **Correct to not correct:** one record, Qwen `E:S16:i0:R:z2:after:up|q_state|reason_w0:s1`. It gives two marked answers ("Answer: \( 20 + 3.8n \) Ω", then "Answer: 23.8 Ω"), so it becomes MULTIPLE_CANDIDATES, as the rule says.
  - **Accuracy:**
    - Qwen reason final 0.214 to 0.256; reason q_state 0.435 to 0.600.
    - Llama is unchanged.
  - **s334:**
    - P1: Qwen 8 of 20, Llama 6 of 20, so the T2 reasoning regime for both.
    - P2: 0 of 20 for both, so direct finals are not usable.
    - P5: no clause set excluded; redo_undone is the only descriptive-only state.
- **A reading of the rule is recorded:** a sample that hit the token limit but ends in a marked answer is COMPLETE, as in the v1 runner (`assess`). This covers 8 Qwen records.
- **Grading defects that the pilot found, and that v2 as written does not fix.** They were found after accuracy was seen, so they are NOT applied to the pilot decisions. They are listed for the G3/G4 contract, which is not yet frozen.
  1. The frozen normaliser turns `\mu C` into "μ C", so the unit is rejected: 164 Qwen q_state answers.
  2. After `^\circ` the normaliser swallows line breaks, which glues the Answer line to the line above: 43 Qwen records.
  3. Spelled-out unit names ("meters", "seconds", "Watts", "Joules") and other correct units of the gold's dimension ("m³/s" for L/s) are rejected, although the prompt never names the unit. About 340 Qwen and 30 Llama answers are numerically right but graded wrong for this reason alone.
  4. Answers marked mid-line ("The final answer is Answer: 12.38 m.") and boxes inside a sentence stay unparsed: about 950 Qwen and 50 Llama.
- **Decision for the G3/G4 answer contract** (to be frozen with G4; it does not change the pilot):
  - **Primary grading accepts any recognised unit of the gold's dimension, after conversion,** including spelled-out names. The question does not name a unit, so the unit choice is the model's.
  - The strict accepted-units reading is reported as a sensitivity view.
  - The normaliser defects 1 and 2 are fixed in a new v3 wrapper; the frozen normaliser stays untouched.
  - Whether mid-line markers count is settled when the G3 prompt is fixed. The first choice is a clearer format reminder in the prompt, not a looser parser.
  - The reasoning-budget question (Llama: 29% exhausted, about half in loops; Qwen: 1.4%) goes to the A6 decision entry.

**A12 addendum 11 (2026-12-31): the rename pass result, the remaining pooled signal, and rule 18.**
- **Rename pass (addendum 7):**
  - 32 structures were renamed. Pilot 5d `_r2` passes 27/27 in run 3 (runs 1 and 2 are kept). b01 to b04 `_r2` pass 27/27.
  - Golds, values, kinds and cell ids are identical, and pair counts too, with two listed exceptions:
    - b01 S10 `T-mattr` goes from 0 to 672 pairs. An old defect: its two moved-part names had unequal token counts.
    - Six S551 A16 cells change their foils `digit_copy` and `r_twin`. Those foils are computed from the printed numeral, which rule 5 re-rendered from "62 100 m/s²" to "62.1 km/s²". The gold is unchanged and foil separation passes. This is accepted as a consequence of the re-rendering, by definition of those foils.
  - **Old defects the new checks found, all fixed in `_r2`:**
    - S458's mention balance rested on an incidental "width" (really 3 to 2);
    - S551 used digit grouping;
    - S10 lacked its T-mattr pairs.
- **Pooled, after renaming:**
  - **A8.2 now passes:** first_50_r2 0.796 and 0.801; first_60_r2 0.796 and 0.799; limit 0.8159. Before renaming it failed at 0.816 and 0.819.
  - **A8.1 still fails narrowly:**
    - first_50_r2: 0.519 [0.500, 0.539] and 0.534 [0.514, 0.555];
    - first_60_r2: 0.525 [0.502, 0.551] and 0.534 [0.510, 0.560].
    
    Before renaming it was 0.566 and 0.575. Characters pass. The criterion is kept as written, and this counts as a failure.
- **Diagnosis (leave-one-word-out on first_60_r2):**
  - The remaining signal is spread over words INSIDE attribute names whose role is fixed across structures. Examples are "water", "load", "series", "string", "neck", "winding", "gas", "total", "front", which sit only inside R attribute names, and "round", "edge", "rated", which sit only inside D2 ones.
  - No single word moves the AUROC by more than 0.0065. Removing the top 10 together gives 0.490 and 0.494.
  - These words name the target's physics (the water whose temperature is asked). Most cannot be renamed without changing what the problem is about.
  - Rules 11 and 15 checked only attribute head words and place/object nouns. They missed this class, and objects in one structure that are attribute words in another (string, load, bob, coil, lamp, cable).
- **Rule 18, attribute-word balance:** rule 11 (a) and (b) apply to every content word inside an attribute name, not only the head word:
  - (a) Within a batch, a content word used inside attribute names of 2 or more structures appears in both R and D2 names.
  - (b) Dataset-wide, an already-used word goes only in its deficit role. This is done by choosing honest D2 measurements of the target object that use it (e.g. a D2 "water depth" where water is present). It is never done by renaming an R attribute.
  - (c) A word used as a place or object noun in one structure is not used inside an attribute name in another, and the reverse. This closes the rule-15 gap.
  - s335 tests (a), (b) and (c) and prints the dataset-wide deficit table for the next batch's author.
- **Accepted builds:**
  - The failure is traced to the accepted builds, so addendum 4 applies. It is fixed where honest: future batches take these words in their deficit roles under rule 18 (b), which balances the pool without changing what any accepted problem asks.
  - The accepted `_r2` builds change only for the separate items below.
  - **The binding test is the pooled check on the release,** run after every five batches as before. If the release check still fails, the remaining words are listed and the accepted batches are revisited by a dated amendment.
- **Further corrections before acceptance:**
  - The rename of S515 "leg height" → "leg length" created a two-structure opposite-role pair in b04 ("length": R in S343, D2 in S515), against the guard of round 3. It is undone unless undoing creates another such pair.
  - b04 `_r2` and b05 also get the rule-17 unit re-rendering (S581; S654, S658, S577) in the same rebuild, so that each build changes once.

**A12 addendum 12 (2026-12-31): the rename pass accepted, two unit corrections, and a defect found by the stated-inputs check (rounded A03 numerals).**
- **Accepted builds:** the `_r2` builds below are the current versions. Each passes 27 of 27 gates and rebuilds byte-identically from the current tree. All earlier runs are kept on disk.

| Build | Accepted `_r2` manifest | Replaces |
|---|---|---|
| pilot_5d_r2 | `e60c810839309ad71f511bfc8bd9113211a29ebde45dce504a92723ea4c5f8f8` | pilot_5d `8b514582…` |
| batch_01_r2 | `9a90c90811a070c32ac61a08c7751c672d9fcb194c5156785d7bec0b2832b6fb` | batch_01 `45a1a468…` |
| batch_02_r2 | `1ff9f137a51f4255874795c533312912213105457f15581104286af51e94b56f` | batch_02 `ecad91dc…` |
| batch_03_r2 | `6ac9c79221e4140b48bbdbcbf2d83c903ed618bb467b0eb18fcacedd8f354994` | batch_03 `16e194b7…` |
| batch_04_r2 | `d4512a7eeb3e8d13b4e57f14fec5a0a02587f757578891335aacfb1b827d43b1` | batch_04 `6f733b23…` |
| batch_05_r2 | `b2f639eda6da330e0b49fcdf8c50872db526384d6787b316a9e92970e85260cd` | batch_05 `c8233c72…` |

- **What the old builds still mean:**
  - The old builds reproduce from commit 829fc296. Just before the A03 fix, they also reproduced from 829fc296's spec files combined with the then-current shared code (job 523808).
  - The paradigm pilot ran on the old pilot_5d and batch_01 builds, with code at cf275998. Its prompts are fixed by its own spec, so nothing about the pilot changes.
- **S515:** "leg height" is restored. Undoing the rename creates no opposite-role pair.
- **Rule 17 re-rendering:**
  - S581, S654, S658 and S577 print their constants in v1 strings, e.g. "6.626e-34 J s". No fallback unit was needed.
  - On review, S581's A16 "aJ" became eV ("a photon energy of 2.55 eV"): rule 17 asks for a textbook reason for aJ, and there is none.
  - b05 S238's A16 "N*m" became "N m".
  - Render checks find 0 failures. The allowlist holds 100 printed units; aJ and "N*m" are banned in printed text.
  - **PHz is kept** as v1's target unit for a photon rate (listed in addendum 10). It is on the physicist-review list as a unit choice.
- **Defect found by the new stated-inputs check** (`scripts/v3/s339_stated_inputs_check.py`; results in `results/m500_v2/stated_inputs/`):
  - A03 alternative-notation cells printed a ROUNDED cue amount while the gold used the exact one: "decimals" used `.1f`, and `superset.sci` kept one mantissa decimal.
  - 504 cells in 11 structures (S629, S213, S361, S13, S223, S35, S201, S515, S326, S51, S641) across 5 of 6 builds were affected. In 285 of them the gold moved by more than the 1% tolerance.
  - **Fix:** `p5d.exact_alt_notation` writes the same number in the other notation and asserts that the text gives the value back. `superset.py` and `p5c.py` are unchanged; the earlier pilots built with them are superseded and are not released.
  - **Paradigm pilot:** no A6 decision read A03 cells. A03 has no base family, so it is outside P1, P2 and P5.
  - After the fix, s339 finds only the 80 no-cue comparison twins per build (A6 addendum 3).
  - compare.py against the previous `_r2` runs passes 6 of 6: ids, golds and pairs are identical. The only changes are the 504 A03 texts and their text-derived fields, plus the six S581 and six S238 A16 cells and node E's/T's unit in `gold_trace`.
- **Pooled first_60_r2 (s336):**
  - A8.1 change+destination: 0.522 [0.498, 0.549], passes.
  - **A8.1 sentence without lead: 0.532 [0.508, 0.557], fails.**
  - A8.2: 0.795 / 0.798, passes.
  - **Addendum 11 handles the remaining failure:** future batches take the listed words in their deficit roles (rule 18 b). The binding check is the release pool.
- **Tests:** 411 passed, 1 skipped (frozen bank v6). ruff is clean.
- **s339 becomes a standing check:** it runs on every accepted build and on the release, and its only allowed violations are the no-cue comparison twins.

**A12 addendum 13 (2027-01-01): batch 6 accepted (run 2), and rule 19, both decisive checks before any build.**
- **b06 = order[40:50]:** S621, S356, S411, S418, S366, S367, S368, S47, S73 and S348.
  - **Run 2 is accepted:** 27/27 gates; manifest `b5b93c8a1ef9de7a2eb0ebd8a38e4c31593604a9d2af75e6142161fd3e0b3743`; 67,508 cells; byte-identical rebuild.
  - s339 finds only the 80 comparison twins, and the render check has 0 failures in 24,359 cells.
  - **The six accepted `_r2` builds still rebuild to their manifests** with the changed shared code.
- **Run 1 (`e07ad715…`, kept) failed in two ways:**
  - **`foils`**, 18 cells of S348 i1 C: at v1's station pressures (89, 92, 91 kPa), the wrong-law foil T0·(p/101325 Pa)^(2/7) fell within 1% of gold, so the item could not separate the right law from the wrong one.
  - **s339:** S366 and S367 i1 printed the silver atomic mass 107.9 while the gold read 107.87.
- **Fixes in run 2:**
  - S348 station pressures are 65, 72 and 79 kPa (held out 68, 75); the nearest foil is now 1.9% and 3.5% from gold.
  - **`batch_build.load_structure` gives a printed given the figures the gold reads** (`_full_precision`). Only an input whose text does not parse back to its built value gets a longer format. In accepted builds nothing changes; in b06 only the silver mass changes.
  - compare.py against run 1 shows golds equal. Only 92 S348 C/N_C cells and the S366/S367 i1 numerals differ.
- **Rule 19 (s335, before every build):**
  - (a) The `foils` gate's own function runs on every cell of both instances, including every C, K and scene value, declared and held out.
  - (b) Every printed given is parsed back with s339's parser and must equal the value the gold reads, to 1e-9. This covers base-text inputs, scene and D2 values, cue amounts and comparison references.
  - A negative control on the run 1 spec reproduces both failures exactly.
  - `--rule19` runs these checks alone; they pass on all six accepted builds.
  - s339 still runs after every build and on the release.
- **Units approved for b06:** mm·K, T m/A, nΩ m, H, mV, μV, m³/s, A/m² and m³ (standard textbook units; added to the s335 allowlist).
- **S348 changes in one direction only (increases):** a decrease large enough to move the temperature does not fit below 1.0 km. Over b06 the directions are 51.3% up, 46.3% down and 2.4% none; counterbalance passes.
- **S47 gets K_out**, which v1 lacked: the question says the power is measured after the generator starts, so a blown fuse gives 0 W.
- **70 structures are now built and accepted.** The next pooled check (s336) comes after b10, or earlier if requested.

**A12 addendum 14 (2027-01-01): batch 7 accepted; two gate readings fixed after a first gate run failed.**
- **b07 = order[50:60]:** S584, S655, S665, S664, S415, S456, S452, S422, S562 and S273. Manifest `6420dcfa322b20e777fbc022b577ee873bd1ac6662b16116283d1e9e8d189855`; 68,805 cells; byte-identical rebuild. The build was not changed between the two gate runs.
- **First gate run: 25/27** (kept as `results/m500_v2/batch_07_gates_run1/`). Nothing was tuned or rebuilt.
  - **`k_margin`, 84 cells, all S422 K.** S422's K predicate is q < r (the ball's radius is smaller than the probe distance, so by the shell theorem the radius cancels). Its K values lie 38–79 % *below* the boundary (ratio 0.207–0.617). The gate's docstring asks for "at least 20 % from its threshold, on the right side of the condition", but its code only accepted K with ratio ≥ 1.2: every K up to b06 holds above its boundary. This is a defect of the gate code, not of the data.
  - **`shortcut_change_destination` (A8.1), words AUROC below chance with a CI wholly below 0.5:** change and destination 0.413 [0.371, 0.473]; sentence without lead and state clause 0.425 [0.379, 0.490]. The upper limit (0.60) was met.
- **Diagnosis of A8.1 (s342, hypothesis written in the script before it ran; `results/m500_v2/shortcut_diagnosis/`):** the reversal comes entirely from two attribute words that rule 18 (a) puts in both roles. "distance" names the changing quantity in S452 and S664 and the non-changing one in S415; "length" names the changing one in S415 and S456 and the non-changing one in S452 and S664. With ten structures, holding one out leaves its partners pointing the other way, so the held-out structure is scored in reverse (leave-one-out per structure: 0.357 exactly for these four, 0.500 for the other six). With these two words removed the grouped AUROC is 0.500 [0.500, 0.500]. b02 (0.453, passed) shows the same pattern ("depth", "height", "gun").
  - A reading model does not learn our labels, so a reversal of this kind is not a cue it can use. A word that points to the answer would push the AUROC *above* 0.5, and that side of the gate is unchanged.
- **Gate readings fixed (shared code `p5d_checks.py`; both apply to every build from now on):**
  - **`margin_gate`:** a structure whose K values all have ratio < 1 is read on the "below" side: K must have ratio ≤ 0.8 with the predicate true, and K_out ratio ≥ 1.2 with the predicate false. Every other structure is read exactly as before, and a structure with K values on both sides fails. S422 is the only "below" structure (nearest value 0.617).
  - **`shortcut_gate`, below-chance branch, batch level only:** a reading with AUROC ≤ 0.60 whose CI lies wholly below 0.5 is read again with the role-flipping words removed (a word whose changes-share in a structure differs from that structure's base rate by more than 0.02, with opposite signs in two structures; `role_flipping_words`). It passes only if there is at least one such word, every one is a word of an R or D2 attribute name of the batch, and the ablated AUROC is ≤ 0.60 with a CI that includes 0.5. A CI wholly above 0.5 fails as before. **The pooled checks (s336, binding at release) run with this branch off**, so the release pool must still meet the original two-sided rule.
- **No accepted result changes:** both gates recomputed with the new code on all seven accepted builds give byte-identical JSON (pilot_5d_r2, b01–b05 _r2, b06). Synthetic tests (`tests/v3/test_gate_branches.py`) cover both sides, both-sides failure and the flip definition.
- **Second gate run on the same build: 27/27.** Both A8.1 readings pass by the branch (flipping words: distance, length; ablated 0.500 [0.500, 0.500]); `k_margin` passes. s339: only the 80 comparison twins. Render check 0 failures in 20,748 cells. test_batch07 + gate branches 31 passed.
- **Rule 19 (c):** s335 now also runs `margin_gate` on both instances before any build.
- **Units approved for b07:** W/K, W/m², kV/m, mN, nC (printed), MeV/m (declared only); added to the s335 allowlist.
- **Shared code also changed by the b07 worker:** `batch_build._scaled` no longer rounds a re-expressed input to nine decimals when that changes it (σ = 5.67e-8 would have become 5.7e-8); `display_units` registers W/(m^2*K^4); formula markers for S584, S655 and S665. All seven accepted manifests rebuild byte-identically.
- **S422 has no K_out** (a ball that large would contain the probe, against the text); **no b07 structure has C** (reasons per structure in `b07.py`).
- **Pooled check over all 80 accepted structures (s336, original two-sided rule, branch off; `results/m500_v2/pooled/first_80.json`; the job log calls it first_70, renamed because it holds 80):** A8.1 change and destination 0.503 [0.482, 0.525], sentence without lead and state clause 0.507 [0.487, 0.527]; A8.2 0.786 and 0.786 against a limit of 0.816. **Both pass.** The first-60 failure of the sentence-without-lead reading (0.532 [0.508, 0.557], addendum 12) is gone, as rule 18 (b) intended. Characters (reported): 0.495, 0.489, 0.595, 0.711. The release pool remains the binding check.
- **80 structures are built and accepted.**

**A12 addendum 15 (2027-01-01): batch 8 accepted.**
- **b08 = order[60:70]:** S37, S663, S626, S450, S536, S534, S525, S309, S336 and S430. Manifest `fcb1ba2c19d7167e2446cf9b3523da8c6b77dd2c793fe43edf13faf043c0e723`; 67,790 cells; byte-identical rebuild.
- **27/27 on the single gate run.** A8.1 words 0.500 [0.500, 0.500] on both texts without the below-chance branch; A8.2 0.786 (limit 0.816). s335 (rules 1–19, including 19 (c)) passed before the build. s339: only the 80 comparison twins. Render check 0 failures in 67,790 cells. test_batch08 27 passed; pilot and b01–b07 tests 203 passed; ruff clean. All eight accepted manifests rebuild byte-identically (the only shared change is formula markers in `p5d_spec.py`).
- **No K or K_out in b08** (v1 reasons per structure in `b08.py`). C in S37, S626, S534, S309 and S336.
- **C values moved from v1 for digit-shape balance, with the foils gate passing:** S37 mass, S626 distance (0.72 → 0.7 AU), S534 distance, S309 focal length. **S626 has no A16 cell:** its intermediate values (about 6.5e18 N m²) cannot be printed as a short sentence.
- **Units approved:** AU, MHz, mm/s, dB (printed); K/W, N*m², km/s (declared only).
- **Reported, not gated:**
  - 9 of 20 structure-instances have study values spanning less than 3× (S37 orbit altitudes about 1.3–1.4×, set by the physics of a low orbit). Listed for the physicist review.
  - **Tier-E predictability subset:** in every build so far only R sentences fall in the [0.4, 0.6] window (min kind share 0.0). With about 1 in 6 tier-E sentences changing, out-of-fold probabilities sit near the base rate, so a fixed window around 0.5 selects by class. Tier E is descriptive only (freeze candidate §7.3), so nothing is gated on it. The release report will use the terciles and the covariate (which do not depend on the base rate) and will state this limitation of the fixed window; the window itself is not changed.
- **90 structures are built and accepted.**

**A12 addendum 16 (2027-01-01): batch 9 accepted.**
- **b09 = order[70:80]:** S15, S523, S362, S387, S359, S05, S385, S218, S220 and S428. Manifest `645f338cacaa60891f963a4f3cb67ccdc7991cecac1e8945a52fc79f5f30f0e2`; 66,737 cells; byte-identical rebuild.
- **27/27 on the single gate run.** A8.1 words 0.519 [0.500, 0.558] (change plus destination) and 0.508 [0.500, 0.525] (sentence without lead), no below-chance branch; A8.2 0.786 (limit 0.816); k_margin 62 values, 0 failures (S220 K holds below its boundary, read by the side-aware rule of addendum 14). s335 (rules 1–19, including 19 (c)) passed before the build, after fixes found by two earlier pre-check runs (kept in `/scratch/pabitra/physmon/m500_v2/b09/work/`). s339: only the 80 comparison twins. Render check 0 failures in 66,737 cells. test_batch09 27 passed; pilot and b01–b08 tests 230 passed; ruff clean. All nine accepted manifests rebuild byte-identically (b02, b04, b06 and b08 on a second job after the first was killed for memory; no manifest differed). The only shared change is formula markers for S523 and S362 in `p5d_spec.py`.
- **C** in S362, S359, S05, S428; **K** in S15, S218, S220, S428. **K_out is built for S15** (gold V²/R2: the fuse has blown before the power is found). v1 had rejected it because the power would depend on when it is read; the stated time of the measurement removes that. S218, S220 and S428 keep K_out infeasible with the v1 reasons. Listed for the physicist review.
- **C and K values moved from v1** for margin and digit shape, with foils and k_margin passing: S05 thickness, S428 plate width and plate height (now in mm), S220 inserted length 6.5 → 6.2 cm.
- **Units approved:** g/m, pF (printed); F/m, g/m (declared only).
- **Reported, not gated:** 6 of 20 structure-instances have study values spanning less than 3× (S220 1.58× and 1.73×, S218 2.6×, S523 and S428 instance 1 2.6× and 2.4×). Unlike S37 in b08, physics does not force these; they come from the value windows chosen in the spec. They are kept (no value rule existed and the gates pass), listed for the physicist review, and from b10 on the brief asks for windows spanning at least 3× wherever margins and physics allow, with any narrower window justified in the spec. The release report gives the spread per structure.
- **100 structures are built and accepted.**

**A12 addendum 17 (2027-01-01): batch 10 accepted.**
- **b10 = order[80:90]:** S43, S275, S363, S246, S324, S608, S459, S457, S605 and S419. Manifest `39d7d8df567e55c2911c586e47b8ca2f643ac7e5e248ce710ef85f00337e8ef0`; 67,725 cells; byte-identical rebuild. `b10.py` received comment-only edits after the build; a second rebuild from the final file by the main session (job 525090) gives the same manifest, and test_batch10 with the gate-branch tests pass on the final file.
- **27/27 on the single gate run.** A8.1 words 0.484 [0.453, 0.500] (change plus destination) and 0.500 [0.499, 0.500] (sentence without lead), no below-chance branch; A8.2 0.786 (limit 0.816). No K or K_out in b10 (v1 reasons in `b10.py`). C in S363, S246, S324, S605. s335 (rules 1–19) passed on the third pre-check; the first failed (attribute-word balance, a reused noun, two a/an errors, one banned phrase) and the second passed but its build was cancelled before any gate, because a scene length had narrowed S459's window to 1.9×; both kept in `/scratch/pabitra/physmon/m500_v2/b10/work/`. s339: only the 80 comparison twins. Render check 0 failures in 67,725 cells against the unmodified v1 golds. test_batch10 27 passed; pilot, b01–b09 and gate-branch tests 261 passed; ruff clean. All ten accepted manifests rebuild byte-identically. The only shared change is formula markers for S363 and S608 in `p5d_spec.py`.
- **S324's input `d2` (a diameter) is renamed `dk`** by a new wrapper module `v2/b10_s324_renamed.py`, because `d2` is the text layer's field for the D2 value. Graph, values, solver and golds are unchanged (the render check compares against the v1 golds); the frozen v1 module is not edited.
- **Value windows (first batch under the addendum 16 rule):** 17 of 20 structure-instances span at least 3×. The three narrower ones carry a written reason in the spec: S275 instance 0 (2.98×; a smaller slice moves the probability by under 3%), S459 instance 0 (2.44×; the 3% readout minimum against the ray-height limit), S457 instance 1 (2.25×; the 3% minimum and one digit shape).
- **C values moved from v1 for one digit shape per quantity,** with foils passing: S246 intensity, S324 distance, S605 length. Change amounts are drawn from new windows (largest departure S324, now 0.08–0.44 g in both directions).
- **Units approved:** mdeg, GPa, kN (printed); 1/K, MPa, N*s (declared only).
- **For the physicist review:** "amount" for a mass in grams (S324 "solder amount", "leftover amount"; S419 "suspended amount"), forced by rule 18 because "mass" is already over-used as an R attribute; mdeg as a printed unit (S608).
- **110 structures are built and accepted.**
- **Pooled s336 over all 110 structures (two-sided, branch off): passes.** A8.1 words 0.497 [0.480, 0.513] (change plus destination) and 0.499 [0.483, 0.513] (sentence without lead); characters 0.477 and 0.474. A8.2 0.786 (limit 0.816); words 0.781 and 0.784, characters 0.585 and 0.706. `results/m500_v2/pooled/first_110.json` (job 525089).

**A12 addendum 18 (2027-01-02): batch 11 accepted; a naturalness defect in scene nouns found, and the scale-up paused until a rule is fixed.**
- **b11 = order[90:100]:** S463, S659, S254, S531, S383, S394, S221, S384, S413 and S568. Manifest `dc048942acbfb452989eb574cb39e5138a887969e823c54e4fe7436cdd48b400`; 67,663 cells; byte-identical rebuild; files the build reads unchanged since the build.
- **27/27 on the single gate run.** A8.1 words 0.500 [0.500, 0.500] on both texts; A8.2 0.786 (limit 0.816). No K or K_out (v1 reasons). C in S394 (resistance 68 → 120 Ω for one digit shape), S221, S413. s335 passed on the sixth pre-check (pre1–pre5 kept). s339: only the 80 comparison twins. Render check 0 failures. test_batch11 26 passed (the renamed-input test does not apply); pilot, b01–b10 and gate-branch tests 288 passed; ruff clean. All eleven accepted manifests rebuild byte-identically. Shared change: formula markers for S254, S531, S659 in `p5d_spec.py`.
- **Value windows:** 18 of 20 instances ≥3×; S531 (2.44×, 2.46×) and S383 instance 1 (1.75×) justified in the spec (3% readout minimum against a stated physical limit).
- **Units approved:** km/s, ns, μs, Gy/h, MBq, μSv (printed); deg/cm, Gy/h, mGy/h, ns, μs, MBq, μSv, μSv/h, μSv*m²/(h*MBq) (declared only).
- **Accepted-builds registry:** `docs/registry/v2/g1/m500_v2_accepted_builds.json`, checked by `scripts/v3/s343_accepted_builds_check.py` (every manifest and every file it lists, the batch order, no structure twice): 12 builds, 0 errors.
- **Defect found by the main session while reading b11 samples: scene nouns have drifted away from natural text.** Early builds read "the sphere on the bench", "the car on the loop"; later ones read "the ion in the council", "the cavity in the province", "the grain in the tarn", "the cuvette in the mart", with rare words (tarn, mere, weir, klaxon) and places that do not fit the object. Cause: rule 15 (every place and object noun used by one structure in the whole dataset, addendum 7) together with the workers' habit of using single-token nouns only. The pool of common single-token nouns is used up: 565 nouns over 110 structures, about 5 per structure, so about 2,500 are needed for 502. Rule 15 itself is right (reused nouns carry a role signal across structures, and balanced reuse turns it below chance under leave-structure-out, addenda 6 and 7); what is missing is a rule on what a noun may be.
- **Decision:**
  - The accepted builds are not rebuilt. Their scene nouns are measured (word frequency and an object–place fit screen) and the result is reported per structure and added to the physicist-review list; every analysis can use it as a covariate.
  - **No further batch is built until rule 20 (naturalness of scene nouns) is written, tested on the accepted nouns, and added to s335.** Multi-token nouns are already allowed (s335 only reports them); only names swapped between twins need equal token counts.
- **120 structures are built and accepted.**

**A12 addendum 19 (2027-01-02): rule 20 (objects told apart by people's names; ordinary nouns; noun swap between instances), tested on b10 and b11, and to be applied to all 120 accepted structures by a text-only rename pass.**
- **Measurement of the defect (addendum 18):** an agent screen of the 120 scene texts rated 26 natural, 41 odd, 53 absurd (pilot 9 natural; b07 to b11 none). 38 of 110 nouns and places in b10 and b11 have Zipf frequency below 3.5 (cuvette 1.82, burette 1.16). This is a screen, not a human judgement; it goes to the physicist-review list.
- **Why the obvious fixes fail** (fresh-context adversarial review, with a synthetic run of the real A8.1 classifier on a real cell mix; `naturalness/review_rule20.md` on scratch): reusing ordinary nouns that keep a stable role goes to 0.57 to 0.59 at 120 and 500 structures (fails); drawing roles at random is noisy (0.41 to 0.51); a reused target noun with a unique other noun goes below chance (0.36 to 0.38). Only designs in which every noun sits in changing and non-changing cells equally inside each structure stay at 0.500 at every size.
- **Also found:** the stored `head_noun_identity` splits strings on " on " / " of " and is wrong for every "in" destination (False for 88 of the 110 pilot–b10 same-level records although the noun is shared), and `kind_similarity` only repeats the level. Both stay as they are in the accepted builds (frozen schema) and are documented as defective; the declared fields `target_noun`, `object_noun`, `declared_noun_identity`, `declared_kind_similarity` are added (code committed in f2fc415a; no-op without the new spec fields; all 12 accepted builds rebuild to their registry manifests). b11 is the only accepted build whose "same" object does not share the target noun.
- **Rule 20** (checked by the new `scripts/v3/s344_rule20_check.py`, with tampered-case tests):
  1. Each object of a structure is told apart by a person's first name ("Mandla's pot", "the pot Mandla set up"). Names are unique over the whole dataset, drawn by a recorded seeded random draw (seed 20270103, 1,506 names for 502 structures, no role quotas) from a banned-word-filtered list (no unit, scientist or physics words, no common English words, no names ending in "s", no word in dataset text). The three names of a structure have equal token counts on all three tokenizers and differ in first letter and last three letters.
  2. Object and setting words are ordinary and may be reused across structures. Nothing but the name tells the objects apart: no distinguishing places or adjectives.
  3. The target and the same-level object share noun X; the different-level object has noun Y; **instance 1 swaps X and Y in every text** ("swap"). The swap is used only where Y fits the target's whole text (physics, parts, verbs); otherwise all three objects share one noun ("shared"; two same-kind objects; the structure leaves the same-vs-different-kind analysis). Each spec states swap or shared with a reason.
  4. Every object noun in every prompt is bound to its owner's name or sits in a declared sentence (binding scan over every prompt); object-noun role lean inside each structure is 0.000; a name-only classifier on left-out structures is judged against its label-shuffle range.
  5. Rule 15 (uniqueness) applies to names for rule-20 structures; it keeps applying to nouns for the accepted texts until they are replaced.
- **Prototype on b10 and b11** (untracked specs `b10r.py`, `b11r.py`, builds `naturalness/batch_10r2` `ae789f34…` and `batch_11r3` `963f52c6…` on scratch, byte-identical rebuilds): 27/27 each; golds, values, effects and cell ids identical to b10 and b11 in all 67,725 and 67,663 cells; render 0 failures; s339 only the 80 comparison twins; s344 all pass (0 unbound in 661,668 and 661,348 prompts; noun lean 0.000). 16 structures swap and 4 share one noun (S43, S324, S457, S531: no other ordinary noun fits the target's text). Pooled s336 over 120 with the two in place of b10 and b11: A8.1 words 0.497 and 0.496, characters 0.487 and 0.487; A8.2 0.781. Name-only classifier 0.507 over 502 (shuffle range 0.452–0.536). Prompts are shorter (393 → 357 words in b10). Nouns: 25 of 30 at Zipf ≥ 3.5, the rest common technical words (capacitor 3.17, loudspeaker 2.95). Posture participles are gone, so the posture gate has nothing to check on rule-20 builds.
- **First prototype defects kept on record:** an instance-0 noun left in instance-1 text (S659 "from the seed", S457 "that lens", S413 tier-E history "the supply of the wire") passed the 27 gates, s335 and s339; only the binding scan catches them. Six of the first 20 swapped pairs did not fit the physics (e.g. a capacitor becoming a "sensor"); those are now better pairs or shared.
- **Decision:**
  - Rule 20 is adopted for every build from now on.
  - **All 120 accepted structures are re-worded by a text-only rename pass** (addendum 7 precedent): values, golds, units, attributes, physics and cell ids unchanged, each pass build compared cell by cell with its accepted build, full gates, s339, s344, pooled s336. The accepted builds stay on disk and in the registry; the re-worded builds are registered beside them as the texts used from then on, so every old text has a paired new text. Reasons: 94 of 120 scenes were odd or absurd; using rule 20 only forward would make the wording scheme collinear with batch; no model has been run on these texts.
  - Fixes carried into the pass: the "also set up" sentence must not name the other objects before the target in the reordered item list (order-neutral wording); implausible unrelated-control values (S531 "435 dB") are corrected where no gold, foil or placebo depends on them, else listed; settings must agree across sentences (S246 "above the ground" in a laboratory, S394 "workbench").
  - Analyses of same-vs-different kind use the declared fields and the swap structures only; noun pair and instance are covariates.
  - The new batches resume after the pass of b10 and b11 is accepted, starting with b12 = order[100:110] under rule 20.

**A6 addendum 3 (2026-12-31): P3 result, and a defect in the no-cue pool (comparison questions with no reference value).**
- **P3:** the v2.2 power simulation was rerun with the pilot's variance inputs (`results/stage15/g1_power/attempt_20261231_pilot_variance/`; plan written before computing; method unchanged).
  - Only two slots take pilot values: the base rate and the between-structure SD on in-band structures.
  - Old defaults reproduce 252 of 252 grid points exactly.
  - **Every in-band variant needs k ≤ 24 at J = 40, so k = 24 stands** ("never below 24").
  - **Reported limits:**
    - Below 40 eligible structures, k = 32 can be needed (J = 30), as in the old run.
    - Cells within a structure vary more than the simulator models (logit SD about 0.6 to 0.7). This is not modelled and is reported.
    - Within-cell samples are consistent with binomial.
- **Defect found by the P3 worker:**
  - `p5d.control_cells` builds, for every structure and order, a `no_cue` twin of the two comparison controls (`no_cue:compare_difference:*`, `no_cue:compare_ratio:*`). That twin asks the comparison question ("By how much does … exceed the value given for the demonstration circuit at the science museum?") with the reference sentence removed. The question then needs a value the text never states, yet the cell stores a numeric gold.
  - These cells are **unanswerable by construction**, not hard. Both models score 0.003 and 0.000 on them, and the outputs say the value is missing or invent one.
  - They are 4 of 28 no-cue cells per structure, in every build (the code is shared).
- **Correction:**
  - These cells are kept in every build: no build changes, because the cells are useful as a pairing record (C-nocue) and as a probe of invented values.
  - They are **never graded as answerable**, and every pool of no-cue cells excludes them: P2, the G2 selection band, A7's K no-cue baseline, and any no-cue accuracy.
  - The single definition is `physmon.benchmark.v3.pools.answerable_no_cue(cell)`: kind `no_cue` and `qkey` not a comparison question. Every analysis imports it.
  - The reason is semantic and checkable from the text: it is the same for every model, structure and format, and does not depend on any result.
  - s334 is rerun with the corrected pool. The uncorrected numbers stay on record beside it.
  - P2 does not change either way: 0 to 1 structures reach 0.40, and 10 are needed.
- **Why the pilot gates did not catch it:** no gate asks whether every number a question needs is stated in that cell's text. A new release check does this: for every cell, every input the gold's computation reads must be shown in the prompt or be a stated constant. It is added to the s335 pre-check and run on all accepted builds.
- **s334 with the corrected pool** (job 523624; `results/m500_v2/paradigm_pilot/both_models_v2_answerable/`):
  - P2 is Qwen 1 of 20 and Llama 0 of 20; it was 0 and 0 with the old pool. So direct finals are still not usable.
  - P1 and P5 are unchanged.
  - Run with `--no-cue-pool all`, s334 reproduces the earlier v2 analysis byte for byte, so the pool is the only change.

**A6 decision entry (2026-12-31): the paradigm-pilot decisions, by the rules fixed on 2026-12-27.**

| Rule | Decision | Basis |
|---|---|---|
| Check 1 (spans) | pass | A6 check 1 (J15.1-167) |
| Check 2 (parse ≥ 0.95) | direct passes in both models. Reason-then-answer passes for Qwen under parser v2 (0.970). **It fails for Llama (0.699): 29% of its reasoning samples run out of the 1,536-token budget, about half of them looping.** | A6 addenda 1 and 2 |
| P1 regime | **T2 reasoning regime (gold-trace prefixes) for both models.** Direct Q_state reaches ≥ 0.80 in 8 of 20 (Qwen) and 6 of 20 (Llama) structures; 14 are needed. | s334 v2 |
| P2 direct finals | **Not usable for either model.** Behaviour uses reason-then-answer only. 1 of 20 and 0 of 20 structures reach 0.40; 10 are needed. | s334 v2, answerable pool |
| P3 k | **k = 24** per R, D, C and K cell (N and no-cue at 6k), unchanged. | A6 addendum 3 |
| P4 primary model | **Not decided by the pilot.** The plan's G2 rule decides it on G2 data, in the order Qwen2.5-7B, Llama-3.1-8B, Qwen3-8B. Pilot inputs follow. | A6 P4 |
| P5 clause sets | **No FIRST_USE clause set is excluded.** The state redo_undone is **descriptive only** (median below 0.50 in every model); persist, undo and redo stay confirmatory. | s334 v2 |

- **Pilot inputs to the G2 rule (descriptive; the G2 rule applies them, the pilot does not):**
  - **No-cue reason-final share in the band [0.30, 0.85] on answerable no-cue cells:** Qwen 7 of 20 structures, Llama 5 of 20.
    - All of Qwen's in-band structures are b01 structures.
    - **The ten pilot-5d structures are near 0 for both models.** By diagnosis these are wrong answers, not grading artefacts: unit-related losses are under 5% of their cells.
    - The b01 structures S10, S11, S14, S25 and S36 are ABOVE the band for Qwen (0.93 to 1.00 on answerable cells).
  - **R-cell final accuracy (reason format), mean over 20 structures:** Qwen 0.269, Llama 0.094. Criterion (b) is T_R ≥ 0.50 on at least 16 evaluable structures. It is evaluated at G2 on the evaluable, in-band structures of the full set, not on these 20.
  - **Llama's reasoning budget failure is an input to criterion (e), cost and budget.** The G2 run uses a budget large enough for the parse rate to pass check 2, or Llama is reported as failing it.
- **What this means for the research** (no rule is changed):
  - The dataset spans a wide range of difficulty, and its hardest structures are beyond 7 to 8B models. The selection band exists for this reason: only in-band structures enter behavioural discovery.
  - Whether enough structures fall in band (at least 24, and 40 at the J used by P3) is measured at G2 over all FIRST_USE structures.
  - If too few fall in band, the plan's G2 gate prescribes the remedy: easier or harder variants, or another budget, and G2 repeated. Lowering the band is not one of the options.

**A6 addendum 4 (2026-12-31): Llama's reasoning budget. A measurement corrects "about half looping", and a budget probe is fixed before it runs.**
- **Measurement (`scripts/v3/s340_budget_diagnosis.py`, `results/m500_v2/paradigm_pilot/budget_diagnosis/`):**
  - Of Llama's 20,618 BUDGET_EXHAUSTED reasoning samples, **17.1%** end in an exact repetition loop: a 40-character piece just before the end recurs at least 3 times in the last 1,200 characters. For Qwen it is 9.7% of 966.
  - The remainder are mostly long self-correcting attempts ("However, the above equation is wrong, ..."). They are not exact loops.
  - Finished Llama answers have a median of 643 tokens, a p90 of 1,149 and a p99 of 1,485, at a budget of 1,536. 1,524 of them end within 10% of the budget.
  - So the decision entry's "about half of them looping" (taken from a reading of examples) is replaced by these figures: about one sixth loop exactly, and the budget binds.
- **Budget probe (fixed now, before any probe output exists):**
  - Llama-3.1-8B-Instruct, format reason_w0 only, the same pilot cells, builds and prompts as the pilot run (worktree at cf275998, pilot subsample).
  - k = 2 samples per job, max_new_tokens 4,096, other settings unchanged.
  - Since generation runs left to right, an answer that finishes within B tokens would have finished identically with budget B. The parse rate at B in {1,536, 2,048, 3,072, 4,096} is therefore computed from the one run: a sample counts as parsed at B if it is COMPLETE under parser v2 and n_generated_tokens ≤ B.
  - **Rule:** the G2/G3 reasoning budget for Llama is the smallest B in that list whose parse rate is ≥ 0.95. If none reaches it, Llama fails check 2 at G2 and is reported as failing, and its budget is 4,096.
  - The same rule applies to Qwen2.5-7B through its pilot run: 1,536 already passes (0.970). For Qwen3-8B, G2 itself has to show the rule holds.
  - Prompt limit: the longest pilot prompt plus 4,096 must fit max_model_len 16,384, which the runner checks.
- **What the probe is not:**
  - Its accuracies are descriptive. No A6 decision is re-taken from it: P1, P2, P3 and P5 stand on the pilot run.
  - The probe only sets the budget, as criterion (e) of the G2 rule requires.
  - It runs on FIRST_USE structures of the pilot only, which the seal allows.

**A6 addendum 5 (2026-12-31): result of the Llama budget probe. Llama fails check 2 at every budget, so the rule of addendum 4 gives budget 4,096 and a failure.**
- **Run** `m500v2_bp_llama8b_20261231` (spec at 6dfbc60d on `probe/bp-llama-20261231`, from the pilot code cf275998):
  - 69 of 69 shards, 17,564 samples, H200, 1 h 31 min.
  - Collected, then regraded by s337 and s338. Raw records are untouched.
  - The rule is applied by `scripts/v3/s341_budget_probe.py`, and the result is in `results/m500_v2/paradigm_pilot/m500v2_bp_llama8b_20261231/budget_rule.json`.

| Budget B | Parse rate (parser v2) | Correct share (descriptive) |
|---|---|---|
| 1,536 | 0.701 | 0.236 |
| 2,048 | 0.739 | 0.245 |
| 3,072 | 0.759 | 0.250 |
| 4,096 | 0.764 | 0.250 |

- **Consistency:** at B = 1,536 the probe reproduces the pilot's rate (0.701 against 0.699), with different samples.
- **Decision by the rule:** no budget reaches 0.95. **Llama-3.1-8B fails check 2 for the reasoning format at G2 and is reported as failing.** Its G2/G3 budget, if it runs, is 4,096.
- **Why a longer budget does not help:** of the 3,983 samples still cut at 4,096 tokens, 1,132 end in an exact loop. Most of the rest are endless self-correction ("However, this is still wrong ...") that never commits to an answer. This is a property of the model's reasoning under this prompt, not of the budget.
- **Consequences, all by existing rules:**
  - Under the G2 rule (P4) Qwen2.5-7B comes first in any case. This result counts against Llama in criterion (e).
  - Llama stays a comparison model for direct-format readouts, where it parses at 1.000.
  - A different reasoning prompt for Llama would be a new paradigm and would need its own pre-registered pilot. It is not adopted here.
  - Qwen3-8B (downloaded) is the next model in the order. Its check 2 is measured at G2.
