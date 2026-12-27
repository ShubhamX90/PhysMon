# Experiment program review: making the dataset and the experiments one coherent design

Written 2026-12-27 by the main Claude Opus 5.5 session for the owner. The owner's instructions were:
- "BOTH dataset and the experiments are coherent, meaningfully aligned and are towards the goal";
- "after this there should not be any redos";
- "think adversarially".

**Status:** draft for adversarial review, before any m500_v2 model output and before the cell schema is frozen. It
reads the plan of record (`PhysMon_Research_v2.tex`: question §5.1, strata §5.2, role-by-value §5.3, outcomes §5.5,
hypotheses §5.7, causal standard §5.8, gates §6.1, inventory §7), the hostile review of m500_v1, the two-tier design
(`m500_v2_two_tier_design.md`) and the four ICLR 2027 reviews.

---

## 1. The scientific question, stated so that every experiment can be checked against it

When a physics problem contains a quantity whose physical role is certified, does a language model's answer depend on
that quantity the way the physics requires? And which computation produces the dependence, or the failure?

The dataset manipulates role in four ways. They are **different computations**, and the mechanism work must treat
them as such:

| Contrast | What the model must do | Mechanism family it probes | Twin pair (tier M) |
|---|---|---|---|
| R vs D0 (co-present object) | bind the change to the right entity | entity binding (Feng & Steinhardt; Gur-Arieh, Geva & Geiger) | T-obj, T-scene |
| R_past vs D1_undone (same object, change undone) | track the object's state over events | state tracking / entity-state update | T-undo |
| C (cancels algebraically) | use the quantity in intermediate steps, then cancel it | multi-step computation | (no twin: C has no R twin by construction; uses N) |
| K (irrelevant inside a regime) | check a condition | condition evaluation | K vs K_out |

**Decision A (new).** Report and analyse the four contrasts as four separate questions:
- binding;
- state tracking;
- cancellation;
- regime checking.

The plan already forbids pooling strata. The new point is that within D, the co-present kind (binding) and the
other-event kind (state tracking) are also different mechanisms, not two phrasings of one role. They get separate
hypotheses and separate mechanism experiments.

## 2. Holes in the experiment program that the dataset must answer now

Each hole is written as the objection a reviewer would make, then the fix. "Dataset" marks fixes that change what must
exist before the freeze.

**E-1. Where does the computation happen? Free generation vs forward pass.**
- *Objection:* "You measure behaviour on sampled chain-of-thought answers (k = 24) and then patch prompt
  activations. With a reasoning trace in between, a prompt-position intervention's effect is mediated by generated
  text, so your patching result does not localise the role computation."
- The plan's T1/T2/T3 types handle this in principle, but at a cost the plan has not faced: T3 needs on-policy
  resampling of full traces for every intervention.
- *Fix:*
  - Add a **direct-answer regime** (the answer is the first generated tokens, no reasoning) as a declared
    population for mechanism work. There the role computation must happen in the forward pass, T3 is cheap (a short
    answer) and patching is clean.
  - It is used on structures where models can answer directly: the structural-difficulty low band (115 structures
    with 1–2 steps) and whatever the paradigm pilot (E-6) shows to be in band.
  - The reasoning regime keeps T1/T2 with the gold traces.
- *Dataset:* every cell carries both answer-format lines (direct answer; reason then answer). Two wordings of each give
  Y9cR's instruction-stability test. Gold traces are rendered from the graph (the plan requires them: "Every cell has a
  gold trace rendered from the graph"; the pilot layer has none).

**E-2. The centrepiece causal test should be a two-variable interchange, and the dataset must make it possible.**
- *Objection:* "Patching one component and seeing the answer move proves little (the head-11 lesson)."
- *Fix:* make the primary mechanism experiment a **causal-abstraction test with two high-level variables**:
  - ROLE (does the quantity attach to the target?) and VALUE (z);
  - high-level model: answer = y*(role, z).
- Interchange interventions between tier-M twins:
  - ROLE swap: patch from D0 into R at the same z; the prediction is that the answer becomes y*_D;
  - VALUE swap: patch from R at z′ into R at z; the prediction is y*_R(z′), and in D no change;
  - a **crossed** swap, which tests that the two variables are separable.
- DAS (pyvene) localises each variable, with interchange-intervention accuracy on held-out structures against random
  subspaces, plus the subspace-illusion check.
- This is checklist item 11 of the plan made central. It is the experiment that directly answers the question, and it
  is impossible without tier M.
- *Dataset:*
  - the 2 × 3 role-by-value grid within each tier-M twin set (R and D0 at all three z, same frame);
  - character offsets of the destination span, the numeral and the unit;
  - token alignment.

**E-3. Floor effect risk: models may simply ignore D0.**
- *Objection:* "Clean, explicit irrelevant-object sentences are easy; if models are already invariant there is no
  failure to explain, and 'correct selection' is a weaker paper."
- The plan accepts H6 (correct selection) as a legitimate outcome, but the study should be able to *find* a failure if
  one exists.
- *Fix:* add **confusability as a manipulated factor** in the binding contrast:
  - the scene object is either the same kind as the target (a second spring next to the spring) or a different kind
    (a stool);
  - binding interference should grow with similarity, which gives a dose-response for the binding mechanism (a
    strong mechanistic prediction) and moves models off the floor.
- *Dataset:* a second D0 scene object of the other similarity level per structure (same twin rules, same values).

**E-4. Selective relevance vs global numeric suppression (catalogue A09).**
- *Objection:* "A model that ignores every added number looks like perfect D behaviour."
- R cells partly answer this, but R changes the target's own input, which a model might treat differently from a
  number in an added sentence.
- *Fix:* the same D0 sentence with a counterfactual question about the scene object ("By how much was the spare
  section lengthened?"). The model must use exactly the number it ignored a moment ago.
- *Dataset:* a `Q_scene` twin of every D0 cell (same prompt up to the question).

**E-5. Probe validity.**
- *Objection:* "A probe that decodes R vs D reads the words, not the role."
- *Fix:*
  - probes are trained on tier M only, where the twins differ in one span;
  - the **span-only lexical baseline** is the control task (Hewitt & Liang selectivity);
  - test on held-out relatedness clusters and held-out frames;
  - plus the plan's rule that probes are diagnostic only.
- *Dataset:* cluster ids, frame ids and pools, and span offsets in every cell.

**E-6. Paradigm pilot before the freeze (new, the main protection against another rebuild).**
- *Objection, from our own history:* "The design was frozen before anyone checked that it produces a measurable
  phenomenon in the models under study." That is how a dataset gets rebuilt twice.
- *Fix:* a **paradigm pilot** on structures models are already allowed to see:
  - the 68 A3-fixed FIRST_USE structures, M0 and UPGRADED_V1, cleared by the seal policy, because models have already
    run on that lineage;
  - build tier M and tier E for about 20 of them and run Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (GPU, Slurm).
- Fixed-in-advance questions:
  1. Do D effects exist above floor in either regime?
  2. Is direct-answer accuracy usable on the low band?
  3. Do the tier-M twins stay token-aligned in the real chat template?
  4. Is role decodable at all (a quick probe)?
  5. Do answer parsing and the misuse foils work on real outputs?
- The answers can change **only** factors declared now as pilot-dependent:
  - the similarity factor's levels;
  - which regime carries the mechanism work;
  - the number of values (3 or 5);
  - the sample count.
- Nothing is selected on CHECK_LATER, and nothing in the pilot is reused as confirmatory evidence.

**E-7. Reasoning-trace mediation (H4 readout contamination vs H3 selection failure).**
- *Fix (already in the plan, needs data):* gold traces per cell, with the certified intermediate values and the step
  where the quantity enters. This is required for T2 and for the H4 extractor.

**E-8. Is it physics, or any dependency problem? (plan §5.4, the GSM-DC-style control).**
- *Objection:* "The effect may be a generic word-problem phenomenon."
- *Fix:* the plan already asks for a small non-physics dependency control with the same role manipulation. It is not in
  any dataset yet.
- *Dataset (additive, small):* about 40 non-physics structures (money, recipes, schedules) with the same graph
  machinery and the same tier-M twins.

**E-9. External validity (catalogue B11, review F-b; parks nothing).**
- *Objection:* "All 434 new base problems were written by one model family."
- *Fix:* an external set of about 50 openly licensed, human-written textbook problems (OpenStax University Physics,
  CC BY 4.0). Each gets a graph and solver, plus tier-E cues. It tests whether the effects hold on problems we did not
  write.
- *Dataset (additive):* a separate block, assigned roles by the same A5 rule.

**E-10. Statistics: clusters as units.**
- With relatedness clusters (437) the unit is the cluster, not the structure. Every interval is a cluster bootstrap.
- Power simulations are rerun with clusters, the two regimes and the similarity factor before G3.

**E-11. Multiple comparisons.**
- Four contrasts, two regimes, three to five models, several endpoints.
- *Fix:* a pre-registered hierarchy: one primary family per contrast, the regime fixed by the pilot, everything else
  secondary or descriptive.

## 3. What this adds to the dataset completeness specification (two-tier design §9.3)

| Item | Needed by | Tier |
|---|---|---|
| Direct-answer and reason-then-answer format lines, two wordings each | E-1, C04, Y9cR | both |
| Gold trace per cell (rendered from the graph, with intermediate values and the entry step) | E-1, E-7, T1(i), T2, H4 | both |
| Full R × D0 × z grid within each twin set | E-2 | M |
| Second scene object of the other similarity level (same kind / different kind) | E-3 | M (E for a subset) |
| `Q_scene` counterfactual-question twin of each D0 cell | E-4 (A09) | M |
| Cluster ids, frame ids and pools, span offsets | E-5 | both |
| Non-physics dependency block (about 40 structures) | E-8 | additive block |
| External OpenStax block (about 50 problems) | E-9 | additive block |

Everything in §9.3 of the two-tier design stays (N, C, K, foils, A03, A08, A11, A12, A16, base reordering, offsets).

## 4. Revised order

1. Pilot 4 (running): tier-M and tier-E core, instance 1.
2. Pilot 5: the completeness items on the same 10 FIRST_USE structures.
3. **Adversarial review** of this program and the schema by fresh-context agents; findings folded in.
4. **Paradigm pilot** (E-6) on about 20 cleared structures, with the GPU runs.
5. Freeze the cell schema and the pilot-dependent factors. Amend the plan of record by a dated revision that records
   the experiment changes in this document.
6. Scale-up, final exam, F15, A5 re-draw, release lock.
7. G2 onward on the frozen dataset.
