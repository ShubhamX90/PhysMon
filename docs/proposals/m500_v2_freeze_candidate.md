# m500_v2 freeze candidate: the rebuild-proof design (dataset and experiments together)

Written 2026-12-27 by the main Claude Opus 5.5 session for the owner. It folds three inputs into one design:
- the experiment-program review (`m500_v2_experiment_program_review.md`);
- an independent adversarial review by a fresh-context Opus agent (25 findings; its report is summarised in §6 and in
  journal J15.1-148);
- the two-tier decision (`m500_v2_two_tier_design.md`).

**This document governs where it differs from those.** The rule that makes it rebuild-proof: **everything any planned
experiment could need is built before the freeze, as a superset. Pilots afterwards may only select subsets, by rules
written before they run.** Nothing here has seen any m500_v2 model output.

I checked the reviewer's key factual claims myself [V]:
- pilot 4's tier-E masked gate fails (0.66);
- `natural.py:244` keys frame pools to the m500_v1 roles, which A5 will redraw;
- v1 R events are almost all `add`;
- pilot-4 alignment is complete under Qwen2.5 for all pair types (Llama to be rechecked on the templated input).

## 1. What the paper claims, and which contrast carries it

The scientific claim is about **physical** relevance. An adversarial reading of tier M is that R vs D0 is reference
resolution through a locative phrase, and R vs D1 is spotting an undo clause. Both are entity-tracking and binding
problems with physics as decoration. That reading is right for those two contrasts taken alone. So:

| Contrast | Twin pair | Decides relevance | Role in the paper |
|---|---|---|---|
| **D2 attribute** (new, centrepiece) | R vs D2: **same object, same time, same persistence**, a change to an attribute that does not enter the target (e.g. "a further 4.5 cm of column added to the enlarger's column" vs "a further 4.5 cm of foam padding wrapped round the enlarger's column"), same dimension where possible | **physics knowledge only** (binding is held fixed) | the physics-relevance claim |
| Binding (D0) | R vs D0, scene object of two similarity levels | entity binding | binding baseline; the link to the entity-binding literature |
| State tracking (D1) | R_past vs D1_undone, plus R_redone and N_undone | state update | state-tracking baseline |
| Cancellation (C) | C vs N (and a C-attribute variant where possible) | algebra | behaviour plus T2 |
| Regime (K) | K vs K_out where well posed | condition check | behaviour; mechanism only if K_out is feasible in enough structures (counted now) |

D2 is the one contrast where a model that tracks entities perfectly can still fail. Only physics tells it that padding
does not change the column's length. Each D2 event is a new input node with no path to the target. It is
graph-certified, and the exam judges its physical truth (for example, the padding must not change the optical path).
Where no honest D2 exists, the structure is recorded as infeasible.

## 2. The readout that makes the mechanism work possible: Q_state

Direct-answer accuracy on multi-step physics at 7–8B is near zero. Greedy CoT accuracy on v1 no-cue was 0.65 (Qwen2.5)
and 0.34–0.38 (Llama) [R, J15.1 parity entries]. So interchange interventions graded on the final answer are capped by
task accuracy. **Every cell therefore also carries a state-query readout:**

- `Q_state`: "What is the distance from the negative carrier to the baseboard when the print is measured?"
- Its gold, computed through the graph, is x + 1[applies]·z.
- The high-level model is answerable in one forward pass. It gives a clean role × value grid for DAS, the crossed swap
  and I_role.
- The same string is stored as the **T2 entry prefix** for CoT ("The distance … when the print is measured is"), so the
  forward-pass mechanism and the CoT behaviour are tied together.
- Q_state goes in the final exam. It replaces the copy question Q_scene, which added nothing mechanistically.

## 3. The superset built before the freeze (tier M is confirmatory; tier E generalises)

**Tier M (minimal twins; confirmatory for F1–F3):**
1. Kinds:
   - the full object (target / scene) × persistence (persist / undo) × time (session / earlier) factorial;
   - R_redone (undone, then redone);
   - D2 attribute twins;
   - N twins for every non-changing kind, including N_undone;
   - C and K cells where feasible, with their N twins.
2. **Two or more lexical realizations per slot** (destination, body, persist/undo clause), each internally twin-exact.
   Clause pools hold at least 8 per half, and leads at least 6 per half. The agreement rule compares phrasings
   **within** a kind, never across D kinds.
3. **Values:** 5 study values per instance plus 2 held-out, spanning at least a factor of 3 where the physical domain
   allows, with the same token pattern inside a set. Values are chosen so that y*_R, y*_D and the Q_state golds differ
   at the first numeric token where possible. That first-differing token index is stored per tokenizer.
4. **Sign:** about a third of R events decrease the input (removed, shortened), each with a matched D.
5. **Order and similarity:**
   - the scene-object sentence comes before the target's introduction in one instance and after it in the other;
   - the scene object has two similarity levels (same kind and dimension vs different kind);
   - head-noun identity, kind similarity and dimension match are recorded.
6. **Readouts:** final-answer question, Q_state question, and Q_state entry prefix.
7. **Answer formats:** direct-answer and reason-then-answer, two wordings each, with a fixed system prompt that
   suppresses date headers.
8. **Offsets:** character offsets of every slot, numeral, unit, the sentence-final token, the question start and the
   last prompt token. **Token spans are computed per model on the exact chat-templated input** for Qwen2.5-7B,
   Llama-3.1-8B and Qwen3-8B. Alignment is required for every twin type, including T-obj and T-scene.
9. **Gold trace** per cell from the graph (intermediate values and the step where the quantity enters).
10. **Premise tags:** each certificate lists the base sentences it relies on. An edit that touches a premise forces
    re-certification.

**Tier E (natural; pre-registered secondary family on generalisation):**
- natural sentences for the same kinds, including D2 and both similarity levels;
- the gate definition is frozen now: the J15.1-143 masked gate on pooled, whole-prompt, R vs D0 and R_past vs D0_past
  comparisons;
- the confirmatory low-predictability subset needs at least 40 clusters and at least 25% of each kind. Failing that,
  tier-E claims are descriptive only.

**Controls carried by both tiers where they apply:**
- N;
- distractor kinds A02–A07;
- A03 alternative notation;
- A08 explicit isolation;
- A12 discourse roles (fact, quoted example, suggested answer: the link to anchoring);
- A16 intermediate-value distractor;
- positive comparison;
- base reordering (noise floor);
- relevance instructions: middle value, one position, as a fractional design over position × instruction.

**Dropped (cost without evidence):** A11 repetition and A13 format; the DeepSeek tokenizer, unless DeepSeek is a
studied model.

## 4. Order of work (revised so that nothing is generated twice)

1. **A5 is drawn before text scale-up**, on inputs that do not depend on the new text:
   - relatedness on the v1 base texts plus the recorded edits;
   - graph difficulty;
   - C/K/D2 feasibility from the physics.
   The 10 text-pilot structures and the paradigm-pilot structures join the fixed-FIRST_USE list, because both are
   iterated on. Frame pools are keyed to the A5 roles. Exam drops fall where they fall and are reported.
2. **Pilot 5** builds the full superset on the 10 pilot structures. All gates must pass.
3. **The paradigm pilot runs as subset selection only.** Its numeric decision rules are written as a dated amendment
   before it runs, for example: "the mechanism regime is direct-answer on Q_state if accuracy ≥ 0.8 on ≥ 15 of 20
   structures". It runs on fixed-FIRST_USE structures from every difficulty band available, and states what it cannot
   certify for the bands it lacks.
4. **Judge requalification** of GPT at the effort used in the exam, on a larger bank of at least 80 items with at least
   50 defects, including the new defect types: wrong temporal anchor, implied re-adjustment, undo ambiguity, wrong
   Q_state gold, and a D2 that is physically connected. This is allowed under the owner's constraint (no new family).
5. **Scale-up** in batches:
   - a frozen skeleton style guide;
   - a grammar linter;
   - batch and writer recorded as covariates;
   - spares written for every contrast so that the expected exam drops still leave the planned numbers. A simulation
     at drop rates of 20–40% fixes the number of spares.
6. **Final exam.** Verdicts per (structure, tier, kind family). Completeness is defined per contrast. No repairs after
   the exam.
7. F15 is rerun on the final texts (a report only, because the roles are already drawn), then the release lock.

## 5. Analysis frozen now

- **The unit of inference is the relatedness cluster**, everywhere, with cluster bootstrap intervals.
- **Fixed-sequence gatekeeping:** binding F1–F3 (tier M, primary model, regime by the written rule), then D2 attribute,
  then state tracking, then C/K. Everything else is secondary or descriptive.
- Power simulation per contrast, including exam drops and in-band selection, before G3.
- **The end-of-research human check can only demote claims.** It never triggers regeneration. Within the constraints,
  add an LLM-side calibration: GPT, blind, discriminating tier-E sentences from real OpenStax sentences, with the AUROC
  reported.
- Probe and intervention sites are declared downstream of the span (sentence-final, question and last-prompt tokens) as
  well as at the span. The span-only lexical baseline is called a lexical baseline, not a control task.

## 6. Adversarial findings and their disposition

All 25 are accepted. The partial ones:
- 11 (K_out): count feasibility now. Regime checking is a mechanism question only if K_out exists in at least 30
  clusters.
- 22 (non-physics block): it becomes at least 100 mechanically generated structures in the frozen schema, added after
  the freeze as an additive block, or the physics-specificity claim is dropped.
- 23 (OpenStax): a later additive block with a no-numbers contamination probe; its role rule is fixed now (A5 rule,
  separate block).

Recorded strengths to keep:
- the physics reuse;
- the twin-diff gate;
- the token-aligned N;
- the T1/T2/T3 typing with I_presence and I_role;
- the misuse, placebo and multimodality estimands;
- an exam with no repairs;
- instance 1 as a replicate;
- the seal lock;
- relatedness clusters;
- a single seeded draw.

## 7. Decisions after the pilot-5b adversarial review (2026-12-27; `results/m500_v2/pilot_5b/adversarial_review.md`)

1. **D2 gets a stated base value and its own state question** (the agent's blocker). Without a stated value, "a change to something never quantified is irrelevant" is a non-physics shortcut.
   - **D2 must share the R amount's unit and dimension.** Where no honest same-dimension D2 exists, the structure is D2-infeasible (as S425 likely is). D2 is never built with a different unit.
   - **Lure strength** is recorded per D2 as pre-registered covariates: same unit (always, by the rule above), lexical overlap with the R noun, and a blind "would a non-specialist think this matters?" rating added to the exam prompt.
   - D2 contrasts are analysed overall and by lure tercile. A D2 rated trivially irrelevant by the exam stays in the data, but the primary D2 claim is made on the upper two terciles. This rule is fixed now.
2. **Scene values stay in every prompt.**
   - They give D0 the same "stated value" symmetry that rule 1 gives D2. Removing them would re-create the same shortcut for D0.
   - Required with them:
     - scene-misuse foils (the cue applied to the scene value; the scene value used as the R input);
     - an explicit isolation statement per scene object, written as physics and not as flag words in cue sentences (for example "no light from it reaches the bead", "no other pull is counted");
     - the no-cue answer reported against v1.
3. **Tier E is rewritten freely and becomes descriptive only, declared now.**
   - Pilots 1–5b showed that natural text cannot pass a lexical gate without becoming a template, and that a templated "tier E" adds nothing beyond tier M's realizations.
   - So tier E is freely written natural sentences, one per kind, structure-instance and position. Frame-level shortcuts are excluded by the linter and by design: tense and time words crossed with relevance, no purpose-clause asymmetry, no flag words, positions balanced.
   - The lexical classifier is **reported, not gated**, with a per-cell predictability score. Tier-E results are descriptive: the generalisation evidence.
   - Natural-text external validity comes from the later OpenStax block.
   - This supersedes the tier-E gate and subset rules of §3.
4. **Certification decomposed; the exam covers everything.**
   - (a) Every pool entry (leads, clauses, bodies, N phrases) is judged once, in a fixed generic context.
   - (b) Every per-structure slot is judged in context: destination, change phrase, attribute, scene sentences, isolation statements, questions, base edits.
   - (c) A seeded random sample of full rendered prompts per structure, covering both instances, both scene orders, all positions and N, is judged holistically.
   - Each tier-E sentence is judged in context, at one position.
   - Linter and twin-diff gates cover the mechanical joins.
   - Packets render the true wording, with no placeholder errors.
5. **Sign and scene order are crossed within structure.**
   - Both increasing and decreasing R events exist in every structure where the physical domain allows.
   - Both scene orders exist in both instances.
   - Neither sign nor order is confounded with structure or instance.
6. **Wording rules:**
   - remove the time-unanchored and ambiguous clauses: "remained in force after that", "put back", "restored";
   - R_redone always ends "and is still in place";
   - mover verbs must state installation (fitted, joined, wound, placed on);
   - no "the same change" without an antecedent;
   - no "the X that is on the Y";
   - vary the "B in another laboratory" control phrasing.
7. **Readout separation:**
   - Q_state (and Q_scene, Q_D2) must pass the same 3×-tolerance separation gate as final answers.
   - compare_ratio is randomised per structure.
   - K values must include in-regime values within a factor of 1.5 of the regime boundary, so that K tests a condition.
8. **All per-structure blockers and majors in the review are fixed** on the 10 structures (S620 fibres and "no other pull", S629 chamber and controller set-point, S458 refocus statement, S496 300 K bath, chamber mechanism and tube volume, S505 pump naming and cooling water, S425 D2 and lining, and the rest). Then a second adversarial review is run on the 10 before the freeze.

## 8. Decisions after pilot 5c (2026-12-27)

1. **Tier E becomes a compact descriptive set.**
   - Pilot 5c's freely written tier E (1,200 sentences for 10 structures) carries strong surface cues: masked pooled AUROC 0.82, and R vs D0 different-kind 0.95. It would also take about half the exam budget (about 119,000 judge items at 502 structures).
   - Its purpose, generalisation to natural phrasing, needs breadth across structures, not depth within one. So tier E is now one natural sentence for each of six kinds (R, D0 same kind, D2, D1_undone, R_past, N) per structure: instance 0, one position (after the context), the final question and Q_state.
   - Every sentence is judged in context.
   - The classifier and per-cell predictability are reported. Tier E is descriptive only (§7.3 stands).
2. **"Repeated" and "redone" wording occurs in both classes.** A D1_redone_undone kind is added (changed, undone, redone, undone again before the measurement), so that no word occurs only in changing kinds. The counterbalance gate also checks single words, not only declared features.
3. **Shorter persist and undo clauses.** Token-equal clause pairs are chosen for brevity first; the target is at most 9 words per clause. Equal token counts may be met per tokenizer through tokenizer-specific variants (recorded) instead of long padded clauses.
4. **Exam budget.** Per structure the exam has:
   - one slots packet: the per-structure slots in context plus 12 seeded full prompts covering both instances, both orders, all positions and N;
   - one tier-E packet (both passes);
   - pool entries judged once for the whole dataset.
   That is about 4 GPT calls per structure, roughly twice the per-structure judging of the earlier waves.
5. The second adversarial review (running) decides whether the 10 are ready. Its findings and the four items above go into pilot 5d. After pilot 5d, the schema freezes.
