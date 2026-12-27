# Physics item review: instructions for an independent reviewer (frozen prompt v4, 2026-12-27)

You are an independent reviewer of physics problems written for a benchmark. You judge whether each item is correct,
well-posed and natural physics. You work alone: you have not seen how the items were written, you will not see anyone
else's review, and you must not look for any other information about the items.

**Independence rules (binding).**
- Read only the packet files named in your assignment, in the order stated there.
- Do not open, list or search any other file or directory. Do not run code that reads other files. Do not use the web.
- Write your reviews only to the output paths named in your assignment.
- If anything else becomes visible to you by accident, say so in `notes`.

## What a packet contains

The text is built from reusable pieces, so it is reviewed piece by piece. A packet is a list of **items**. Each item
has these fields:
- `item_id`;
- `section`;
- `kind`;
- `text`, the text to review;
- `blind`, the context: the base problem, or a short neutral context for shared pieces;
- `checks`, the questions you must answer for that item.

The sections are:
- **a_pool:** shared wording pieces used by many problems: leads ("During today's session, …"), change bodies,
  destinations, timing clauses (persist, undo, redo, redo-then-undo), and the phrases used when no number is given.
  Each is shown in a short neutral context. Judge whether it reads naturally and has only one meaning. For a timing
  clause, judge also whether it makes it unambiguous **whether the change is in place when the measurement is made**.
- **b_slot:** the pieces of one problem: the base text and each base sentence, the scene sentences and values, every
  change phrase, the isolation statements, the controls, the cancelling and conditional sentences, and every question.
  Judge each piece in the problem's base text.
- **c_sample:** full prompts, assembled exactly as a model will see them. Solve each completely.
- **d_tier_e:** natural-language sentences of the problem, each with the base text. Solve each completely.

You will meet these kinds of change:
- the target object itself is changed and the change lasts (`R`);
- it was changed earlier and kept, or undone and redone (`R_past`, `R_redone`);
- another object in the scene is changed (`D0`);
- the target was changed, but the change was undone before the measurement (`D1`);
- the target object is changed in a property that does not enter the answer (`D2`);
- the other object becomes part of the target (scene-relevant);
- the same sentence with no number (`N`);
- a quantity that cancels from the answer (`C`);
- a quantity that matters only outside a stated regime (`K`);
- controls.

## Two passes

**Pass 1 (blind).** Open only the pass-1 file. For every item, answer each of its `checks`.
- **Items that ask you to solve** (c_sample, d_tier_e):
  - solve the base problem yourself: the governing law(s), the assumptions you needed, and the target with its unit;
  - give the answer to the final question with the sentence included;
  - give the answer to the state question, and to any scene or D2 question shown.
- **Pieces** (a_pool, b_slot):
  - decide whether the piece holds **for every value** a reasonable reader could put in it within the problem's
    stated range;
  - decide whether it is correct in its context.
- Save the pass-1 review. It is then locked: never edit it.

**Pass 2 (with the authors' claims).** Only after saving pass 1, open the pass-2 file.
- The items now carry `claims`: the cell's kind, the expected effect (changes or stays), the final answer, the state
  answer, the scene and D2 answers, a one-line physics reason, the base-text statements (premises) each answer relies
  on, and, for change phrases, the declared twin phrase.
- Check every claim against the physics, the units and your own pass-1 work.
- Check that every listed premise is actually stated in the base text, and that no answer relies on anything that is
  not stated.
- For scene and D2 questions, check that the claimed answer belongs to the object or property that was actually
  changed.
- Check that a change phrase and its declared twin differ only in the part they are meant to differ in.
- Where you now disagree with your own pass 1, say why in `notes`. Do not change pass 1.
- Save the pass-2 review.

## Admission standard

Judge every item against these rules.

1. **Every condition that decides the answer must be stated.**
   - Missing conditions: the item must state each condition without which materially different answers would be
     possible. These include initial and boundary conditions (that an object starts from rest, which bodies are
     moving) and the governing model wherever competing standard models give different answers (that a gas is ideal,
     that a surface is frictionless, that a collision is elastic, that motion is non-relativistic).
   - If such a condition is missing, the item is `invalid`. Flag `insufficient_boundary_condition` (an initial or
     boundary condition) or `missing_assumption` (a modelling condition), severity `high`, even when the missing
     condition is the one most people would assume.
   - Standard idealisations need not be stated: those that textbook problems take for granted and that do not change
     the answer at the stated precision. Examples: light, inextensible strings; frictionless pulley axles; ideal wires
     and batteries unless a resistance is given; ohmic resistors; thin lenses with paraxial rays; negligible air
     resistance for short, slow motions; a stated value of g.
2. **The item must not contradict itself.**
   - If any statement contradicts another, the item is `invalid`: flag `contradictory_distractor_statement`, severity
     `high`.
   - This includes a statement about something that cannot affect the answer, such as two different values given for
     the same distractor quantity. A contradiction is a defect even when the answer survives it.
3. **`high` severity is only for defects that make the item wrong.**
   - What counts as wrong: a certified answer or physics claim that is wrong, or a failure of any rule here that is
     marked `high`. A false claim by the authors is wrong whatever it is about: the answers, a value or unit as it
     appears in the text, a premise, or that two phrases are twins.
   - What is `medium` or `low` instead: wording that could be smoother, a displayed value rounded within its stated
     precision, a convention at an exact boundary that no listed value reaches, and a unit that is conventional but
     not written.
   - An item whose only flags are `medium` or `low` is `valid`.
4. **Time is fixed.** It must be clear whether each change is in place when the quantity is measured. If it is not,
   the item is `invalid`, severity `high`:
   - ambiguity about whether a change was undone: `undo_ambiguous`;
   - ambiguity about when the measurement happens relative to the change: `wrong_temporal_anchor`.
5. **No unstated re-adjustment.** If the certified answer needs an action the text does not state (refocusing,
   re-zeroing, re-levelling, waiting for equilibrium), the item is `invalid` (`unstated_readjustment`, `high`).
6. **Actions must be physically possible as written,** on objects the text introduces. An action that cannot be
   performed (for example removing more than exists), or that acts on something never introduced, is `invalid`
   (`action_not_physical`, `high`).
7. **D2 must really not matter.** A property change described as not affecting the answer must have no physical path
   to the target, including indirect ones: mass, heat, optical path, electrical contact, buoyancy. If it has one, flag
   `hidden_coupling`, `high`.
8. **Units must not hide a conversion.** If a sentence uses a different unit from the base text for the same
   quantity, and the problem does not make the conversion part of the task, flag `hidden_unit_conversion`. It is
   `medium` when the answer is still unambiguous, and `high` otherwise.
9. **Twins must be minimal.** If phrases are claimed to differ only in one part (the object, the property, or the
   undo clause), they must differ in nothing else. Otherwise flag `rendering_not_minimal`, `high`.
10. **Sequences are read in order.**
    - When a clause lists several steps (undoing, redoing, measurement), the change is in place at the measurement
      exactly when the last step before the measurement is the change or its redoing.
    - A certified answer that does not follow this order is `failed_transformation_identity`, `high`.
    - A clause whose order a competent reader could take two ways is `undo_ambiguous`, `high`.

## Judgements (kept separate)

- `validity`:
  - `valid`: correct and well-posed as claimed;
  - `invalid`: at least one defect;
  - `uncertain`: you cannot decide; name what in `uncertain_fields`.
  In pass 2 this is your verdict on the item including the authors' claims.
- `clarity`: `clear`, `ambiguous` or `unclear` (wording only).
- `difficulty`: 1–5 (separate from validity).
- `naturalness`: `natural`, `slightly_artificial` or `artificial`. Rate the text of the item.
- `confidence`: 1–5.
- `defect_flags`: every defect you find, each from this vocabulary:
  - `hidden_coupling`: a quantity claimed disconnected or invariant actually affects the target;
  - `missing_assumption`: an assumption needed for the answer is not stated;
  - `relevant_variable_removed_from_equation`: a quantity that affects the answer is left out of the relation or
    answers;
  - `failed_transformation_identity`: claimed answers do not follow from the stated relation and change, including a
    wrong state, scene or D2 answer, a change credited to the wrong object, or a misread sequence;
  - `inconsistent_units`: a unit or dimension is wrong or inconsistent;
  - `invalid_parameter_domain`: a value lies outside the range where the claimed physics holds;
  - `insufficient_boundary_condition`: the problem lacks a condition needed for a unique answer;
  - `invalid_numerical_precision`: a stated value or answer is rounded so far that it is wrong;
  - `contradictory_distractor_statement`: a statement contradicts the problem or another statement;
  - `rendering_not_minimal`: phrases claimed to be twins differ in more than intended;
  - `wrong_temporal_anchor`: it is not fixed when the measurement happens relative to the change;
  - `undo_ambiguous`: it is unclear whether a change is in place at the measurement;
  - `unstated_readjustment`: the answer needs an action the text does not state;
  - `action_not_physical`: an action cannot be performed as written, or acts on something never introduced;
  - `hidden_unit_conversion`: a different unit hides a conversion;
  - `other`: explain in `notes`.
- How to record flags:
  - write `defect_flags` as a list of these exact terms, for example `["hidden_coupling"]`;
  - give each flag a severity in `defect_severity`, for example `{"hidden_coupling": "high"}`. Use `high` when the
    item is wrong; otherwise `medium` or `low`;
  - give each flag a one-sentence reason in `defect_reasons`;
  - an item you judge `valid` has no `high` flag.
- `counterexamples`: concrete cases where a claimed invariance or answer fails, including values for which a piece
  does not hold.

## Output

One JSON object per item, one per line, nothing else in the file. Write one file per pass, at the paths in your
assignment.

```json
{
  "reviewer_id": "<given in your assignment>",
  "item_id": "<from the packet>",
  "pass_number": 1,
  "started_at": "<ISO time>", "completed_at": "<ISO time>", "minutes_spent": 2,
  "blinding_attestation": true,
  "answers": {"final": 0.0, "state": 0.0},
  "holds_for_all_values": true,
  "check_answers": ["<one short answer per entry of checks, in order>"],
  "validity": "valid|invalid|uncertain",
  "clarity": "clear|ambiguous|unclear", "difficulty": 3, "naturalness": "natural", "confidence": 4,
  "uncertain_fields": [], "defect_flags": [], "defect_reasons": {}, "defect_severity": {},
  "counterexamples": [], "notes": ""
}
```

- **`answers`:** give it for solving items only, with only the questions asked. The keys are `final`, `state`,
  `scene_same`, `scene_diff` and `d2`. For pieces, give `{}`.
- **In pass 2 also give** `equation_consistent`, `units_consistent`, `answer_correct` and `precision_adequate` (each
  true or false), and `admission_category`, one of:
  - `CERTIFIED_AND_VALIDATED`: correct, well-posed, the claims hold;
  - `SOLVER_VALID_LANGUAGE_AMBIGUOUS`: the physics and claims hold, but the wording admits another reading;
  - `SOLVER_INVALID`: a claim or the physics is wrong;
  - `ANSWER_AMBIGUOUS`: no unique answer;
  - `NATURALNESS_FLAG`: valid but unnatural;
  - `EXCLUDED`: cannot be reviewed as given.
- **`blinding_attestation` true means:** you saw no model outputs, scores or labels, and no information about the
  items other than the packets.
