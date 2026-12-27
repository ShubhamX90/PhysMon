# m500_v2: the two-tier design (decision of 2026-12-27)

Written 2026-12-27 by the main Claude Opus 5.5 session for the owner (Shubham). It answers the strategy question the
teammate session raised after six pilots (J15.1-144: options A "keep tuning", B "natural sentences plus measurement", C
"drop D0").

**Status: decision, fixed before any model output on m500_v2 exists.** No model has run on any m500_v2 cell. The pilots
used only the surface classifier, which reads the text and no model. Every gate below is written before the build it
governs.

It implements `docs/reviews/m500_v1_hostile_review_and_fix_plan.md`, as amended by the owner's decision of 2026-12-27:
new judge families (F7) and the human study (F9) are **parked**, and the human study is done at the very end of the
research. Everything else in that fix plan stays in scope.

## 1. The decision in one paragraph

The cue sentences serve two different purposes in this project, and one sentence cannot serve both. **Mechanism
discovery** (probes, activation patching, path patching, plan sections P6–P8) needs *token-aligned minimal pairs*:
two prompts that are identical except for the one span that carries the physical role. **Behavioural final evidence**
needs *natural, human-readable problems*. The plan of record already says so (B3.7: "keep constructed minimal pairs for
mechanism discovery separate from human-readable external questions for final evidence"). Its patching protocol also
requires "role-by-value minimal pairs that change only the role relation or only the value, token-aligned" (P6.1 and
checklist item 2).

So m500_v2 has **two tiers built on the same 502 certified structures**:
- **Tier M (mechanism):** minimal twins, matched by construction.
- **Tier E (external):** natural sentences, with the shortcuts that remain measured and controlled in the
  pre-registered analysis.

None of A, B or C alone is right:
- A makes the behavioural text templated.
- B gives up the token-aligned twins that patching needs, which breaks P6.1.
- C drops the other-object (D0) contrast, which is half of the role-binding question.

## 2. Why the pilots could not converge (and why this is not a lowered bar)

Pilots 1–3c tried to make *one* set of sentences meet two goals at once:
- every word-level feature at chance across structures;
- natural reading.

In a natural sentence, relevance is carried by its meaning: which object the change acts on, and whether the change
lasts. A word-count classifier reads part of that meaning, so pushing it to chance forces the text into templates
(pilot 3c: "the column section on the bench has been lengthened by a further 4.5 cm section from the store fitted into
its end, the section still on the bench").

The two-tier design keeps **both** bars and applies each where it belongs:
- In tier M, everything except the critical span is identical by construction. So no feature outside the span can carry
  relevance, which is stronger than any classifier gate.
- In tier E, the shortcut features that are not meaning (tense, time words, purpose clauses, flag words, position,
  verb choice) must be at chance. Meaning-bearing words are allowed, and their predictive power is measured per cell and
  controlled in the analysis.

Pilot 3c also shows why the old single tier was unusable for patching. Its R and D0 sentences carry different numbers
(R "a further 20 cm", D0 "a further 4.5 cm") and different random tails ("to keep to the schedule", "as the lab manual
suggests"). So they are not twins, against the plan's "matched in frame, numeral and unit".

## 3. Tier M: minimal twins (mechanism discovery and within-structure behaviour)

**Sentence form.** A single clause skeleton per structure:

> `<time lead>, <amount> <change phrase> <destination>[, <persistence clause>].`

Example (S458):
- R: "During the session, a further 20 cm section from the store has been fitted into the column of the enlarger."
- D0 twin: "During the session, a further 20 cm section from the store has been fitted into the spare column section on
  the bench."

**Twin pairs** (each pair differs in exactly one declared span):

| Pair | Changes | Stays | Span that differs |
|---|---|---|---|
| T-obj | R (destination = target) | D0 (destination = scene object) | destination reference |
| T-undo | R_past (change left in place) | D1_undone (change taken off again) | persistence clause |
| T-scene | R_scene (scene object becomes part of the target) | D0_scene (scene object moved to a place that is not the target) | destination reference |
| T-time (control) | R | R_past | time lead and tense (both change; must give the same answer) |
| T-time (control) | D0 | D0_past | time lead and tense (both stay) |
| T-value (plan P6.1) | R at value z | R at value z′ | numeral only |
| T-N (plan's N cell) | D at value z | N (no numeral, same token count) | numeral → "a modest amount" (token-matched) |

**Gates (all mechanical, before any judge):**
1. *Exact twin diff:* for each declared pair, the word diff between the two sentences equals the declared span and
   nothing else. Same numeral, unit, time lead, verb, position and tail.
2. *Counterbalance:* every non-span feature (time lead, tense, verb, location phrase such as "on the bench", position)
   has the same rate in the change and stay classes, exactly by design. The target and scene references are also each
   used in both classes:
   - the target in R (changes) and D1_undone (stays);
   - the scene object in R_scene (changes) and D0 (stays).
3. *Token alignment:* for each pair, the token counts under each evaluated tokenizer (Qwen2.5, Llama-3.1, DeepSeek-R1
   distill) are equal, or the aligned spans are recorded for semantically matched patching (P6.1's fallback). The share
   of exactly aligned pairs is reported per tokenizer.
4. *Span-only baseline (reported, not gated):* the grouped classifier AUROC using only the critical span's words. This is
   the floor that any probe must beat, and it is used as the control-task baseline for probe selectivity.
5. *Well-formed and plausible:* each sentence is grammatical, physically plausible and unambiguous. Checked by the
   linter and by fresh judge instances (section 6). Tier M is not required to read like a textbook. It is required not
   to be wrong or odd.

## 4. Tier E: natural external questions (behavioural final evidence)

**Sentence form.** Natural sentences in pilot-3b style:
- simple, one action each;
- no matched skeletons, no filler tails, no flag words;
- R_past, D1_undone and the scene-relevant kinds are kept, so that "earlier" and "bench object" never imply
  irrelevance.

**Gates:**
1. *Masked frame gate (teammate's corrected gate, J15.1-143):*
   - mask only the object reference, the persist/undo proposition and numerals;
   - change verbs stay visible;
   - grouped AUROC ≤ 0.60 with a CI that includes 0.5, for pooled changes-vs-stays, the whole prompt, R vs D0 and
     R_past vs D0_past;
   - change verbs are drawn from one pool per structure.
2. *Flag-word and position linter:* as in v3.
3. *Per-cell lexical predictability score:* the out-of-fold probability from the raw-text classifier, stored in every
   cell.
4. *Naturalness:* at most 25% "slightly artificial" and 0 "artificial", rated by fresh judge instances (section 6).

**Pre-registered analysis (written now, frozen with the dataset, before any model run):**
- every tier-E behavioural effect is reported overall, by lexical-predictability tercile, and on a matched subset of
  low-predictability cells (score in [0.4, 0.6]);
- a claim counts only if it holds in the low-predictability subset;
- the predictability score is also entered as a covariate;
- tier M and tier E effects are compared per structure. Disagreement is reported as a finding, never resolved by
  choosing one tier.

## 5. The other fixes in scope (review IDs)

| Fix | What is done | Gate |
|---|---|---|
| F2 controls | Distractors without flag words; positive comparison instead of "minus B"; real unit changes or a recorded drop (v3 already has these) | Linter; no duplicate prompt hash within a structure |
| F3 questions | Neutral questions, time anchor in the base narrative | The question does not name the cued quantity |
| F4 positions and instructions | 3 positions balanced per structure; 3 relevance wordings plus 1 neutral control of matched length plus none | Balance check |
| F5 formulas | Standard formulas removed, model-specific ones kept, `formula_given` flag | Golds unchanged (from the graph) |
| F6 scoring | Per-cell answer format, tolerances and unit rules; R change ≥ 3× tolerance | Contract tests |
| F11 difficulty | Structural difficulty from the graph (steps, nodes, laws), per B3.7. Model-based difficulty and the contamination probe need model runs and are done on FIRST_USE in G2, not here | Computed for all 502 |
| F13 C/K and thin domains | C and K cells added where the physics allows; astrophysics, particle and modern physics topped up to ≥ 20 structures | Power simulation fixes which claims each stratum carries |
| F14 second number set | Instance 1 for every structure; see section 7 | Same gates as instance 0 |
| F15 overlap audit | Program hash, law, graph shape, masked-text similarity, frame identity across halves | Every cross-half hit resolved before the re-draw |
| F12 re-draw | After the final exam; normalised labels; stratified allocation; amendment A5 | Halves matched on level, domain, steps, C/K |
| F10 release | Commit and timestamp; per-cell `data_role` from the roles; CHECK_LATER guard with tests; published hash; release linter | Tests |

## 6. Judging without new judge families (F7 and F9 parked)

Within the owner's constraint (Claude and GPT only, no humans until the end):

- **Voting judge: GPT** (qualified on prompt v3). **Claude: advisory only** (it is the author family; B1).
- **Final exam (F8):**
  - every structure, once, in both tiers;
  - by fresh GPT runs and fresh Claude instances that took no part in writing or repairing m500_v2;
  - no repairs after the exam: failures are dropped and the drop rate is reported by tier, stratum and batch;
  - S563 and S573 take the exam like everything else.
- **Agreement:** Claude–GPT agreement (Cohen's κ) is reported per tier.
- **Disclosure:** B1 (no independent second family) and B3 (no humans yet) stay listed as open limitations until F7
  and F9 are done.

## 7. Second number set (F14): decided now, before any model run

- Every structure gets **instance 1** (a second certified set of base numbers) in both tiers.
- It is a **within-structure replicate**:
  - it gives the noise floor and the check that an effect does not depend on one number set;
  - it never adds to the count of independent units.
- **The unit of inference is the structure** (502 before the exam). Per-structure statistics average over instances.
- Instance 1 passes every gate instance 0 passes and is included in the final exam.
- Where a structure defines no second instance, the writer adds one, and the solver certifies it before it is used.

## 8. Order of work

1. This decision: journal entry and handoff.
2. Pilot 4 on the same 10 FIRST_USE structures:
   - tier M generator plus twin-diff, counterbalance and token-alignment gates;
   - tier E as pilot 3b;
   - instance 1.
   Accept only if every tier-M gate passes and the tier-E masked gate passes.
3. Scale-up in batches of 10 structures by Sonnet workers (at most 2 at a time), each batch reviewed by the main
   session. Each batch includes F5 and F13 for its structures.
4. Final exam (section 6).
5. F15, then F12 (amendment A5), then F10.
6. Only then any model run.

## 9. Addendum 2026-12-27: what is kept, and the completeness specification (no rebuild after this)

### 9.1 What m500_v2 keeps from m500_v1

The owner's requirement is that the earlier work is not thrown away and that the dataset is never rebuilt again.

**Kept unchanged** (this is the expensive part):
- all 502 structures: graphs, independent solvers, certificates, mutation tests;
- every certified number set: 474 structures define 4 and 28 define 2;
- every gold answer;
- the base problem texts, edited only where a review finding requires it (standard formulas removed per F5, neutral
  question per F3, time anchor per F3). Edits are kept minimal and recorded per structure as a diff against the v1
  text;
- the 26 panel waves as the record of the physics validity of each structure and its R event.

**Reused as input to the new text layer, with provenance recorded per field as `v1_reused` or `new`:**
- each structure's R quantity, operation and study values (judged in the v1 waves);
- the target and scene objects;
- C and K sentences, and distractor sentences once their flag phrase is removed, where they pass the new linter.

**Regenerated** (the confounded part only): the R/D/N cue sentences, the control wording, and the question wording.

The final exam re-judges each structure once, as a whole, because the cue layer is new.

### 9.2 Holes found in the pilot text layer (checked on pilot 3c, 1,988 cells)

1. **N, C and K cells are missing.**
   - N is required by the primary endpoint ("inappropriate dependence = tracking loss T_N − T_D against the
     token-aligned non-numeric sentence N at the same position"). Every D, C and K cell needs its N twin at the same z
     and position.
   - C and K are two of the plan's five strata. v1 had 984 C cells (164 structures) and 492 K cells (82 structures).
2. **No misuse answers (foils).** The plan's attribution endpoint ("answer-mode shares") and C06 (gold-vs-decoy
   likelihood ratio) need, for every D, C, K and distractor cell, the answer that would result from each misuse: using
   the quantity as the R quantity, adding it, copying it, substituting it. Each is computed through the graph.

### 9.3 Completeness specification: every planned experiment and the dataset content it needs

R = required card in the plan's catalogue. Everything listed must exist **before** the final exam and the freeze.
Additive items cannot be added after the freeze without a new block.

| Plan item | Needs in the dataset | Status in the pilot layer → action |
|---|---|---|
| Primary endpoint T_N − T_D; strata R/D/N/C/K | N twin for every D/C/K cell; C and K cells | missing → add (reuse v1 C/K where they pass the linter) |
| Answer-mode shares; C06 | misuse answers per cell, through the graph | missing → add |
| A01 | none / N / unrelated numeral | present |
| A02, A04, A05 | near/far, digit-overlap and proximity distractors | present |
| A03 | same value in alternative notation (scientific, other decimals) | missing → add |
| A06, A07 | incompatible-unit same numeral; convertible-unit same magnitude | present (fix the 22 duplicates) |
| A08 | other object implicitly separate vs explicitly isolated vs coupled (re-certified) | D0 and R_scene present; explicitly isolated missing → add, outside the shortcut gate because it is flagged by design |
| A09 | the same cue made relevant by a counterfactual question (selective relevance vs global suppression) | missing → add: the D0 twin with a question about the scene object's change |
| A10 | three positions | present |
| A11 | one, two or three distractor appearances, length matched | missing → add (small subset) |
| A12 | distractor as fact, as quoted example, as suggested answer | missing → add |
| A16 (cheap) | a distractor equal to an intermediate quantity | missing → add (intermediate values come from the graph) |
| B05, D02 | clusters | present (`s305`) |
| B09 | new numbers of the same law | instance 1 (pilot 4) |
| C04, Y9cR Q2 | two or more answer-format instructions | one format line → add a second wording, recorded per cell |
| C09, C16, noise floor (Y9cR) | content-free edit of the base: same sentences, independent ones reordered | missing → add (mechanical, no new text) |
| D13, E04 | character offsets of the cue sentence, its numeral, unit and critical span, the relevant input's numeral in the base, the question start | partly (mask spans) → add a full offsets block per cell |
| E07 | near and far donors | present (distractor kinds) |
| E11, P6.1 value twins | relevant edit; the same role at two values | present |
| Sign of change | R events that increase and that decrease the target input | to check and balance |

### 9.4 Order (revised)

- Pilot 4, already running, checks the tier-M and tier-E core and instance 1.
- **Pilot 5** adds everything marked "add" in 9.3 on the same 10 FIRST_USE structures, with tests.
- Scale-up to the remaining 492 structures starts only after pilot 5 is accepted, and with the cell schema frozen.
