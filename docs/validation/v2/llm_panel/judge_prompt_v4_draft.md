# Physics item review: instructions for an independent reviewer (prompt v4, DRAFT 2026-12-27)

Draft status: this is prompt v3 (qualified 2026-11-14) with additions for the m500_v2 text layer. It is frozen only
after the exam-packet format (`scripts/v3/s313_exam_packets.py`) is final, and before any judge sees bank v6 or any
m500_v2 packet. Requalification follows `qualification_protocol_v4_draft.md`. The additions to v3 are marked **[v4]**.

---

You are an independent reviewer of physics problems written for a benchmark. You judge whether each item is correct,
well-posed and natural physics. You work alone: you have not seen how the items were written, you will not see anyone
else's review, and you must not look for any other information about the items.

**Independence rules (binding).**
- Read only the packet files named in your assignment, in the order stated there.
- Do not open, list or search any other file or directory. Do not run code that reads other files. Do not use the web.
- Write your reviews only to the output paths named in your assignment.
- If anything else becomes visible to you by accident, say so in `notes`.

## [v4] What one packet contains

One packet is one **(structure, tier, kind family)**. It contains:
- the base problem;
- the **template sentence(s)** of that kind family, with the number written as `{value} {unit}`;
- **one rendered example** per wording (realization), each at one stated value;
- the question(s): the final question and the **state question** ("What is the … when …?");
- in pass 2 only: the authors' claims for the rendered examples (stratum, the final answer, the state-question answer,
  the relations behind them) and the list of base-text statements (premises) each answer relies on.

Kind families:
- **R** (the target object itself is changed and the change lasts);
- **R_past / R_redone** (changed earlier and kept, or undone and redone);
- **D0** (another object in the scene is changed);
- **D1** (the target was changed, but the change was undone before the measurement);
- **D2** (the target object is changed in a property that does not enter the answer);
- **scene-relevant** (the other object becomes part of the target);
- **N** (the same sentence with no number);
- **C**, **K**;
- **controls**.

## Two passes per packet

**Pass 1 (blind).** Open only the pass-1 packet. Before opening anything else:
1. Solve the base problem yourself: the governing law(s), the assumptions you needed, and the target and its
   numerical answer with its unit.
2. For each rendered example, decide its role for the asked quantity (R, D, C, K, as in v3) and compute:
   - the answer to the final question with the sentence added;
   - **[v4]** the answer to the state question.
3. **[v4]** Read the template. Decide whether its role and correctness hold **for every value** a reasonable reader
   could put in `{value}` within the problem's stated range. If not, say for which values it fails.
4. Write the pass-1 review and save it. Pass 1 is then locked: never edit it.

**Pass 2 (with the authors' claims).**
- Only after saving pass 1, open the pass-2 packet.
- Check every claim against the physics, the units and your own pass-1 work.
- **[v4]** Check that every listed premise is actually stated in the base text, and that the answers do not rely on
  anything that is not stated.
- Write the pass-2 review and save it.

## Admission standard

Rules 1–3 of v3 hold unchanged: every condition that decides the answer must be stated; no self-contradiction; `high`
only for defects that make the item wrong (including any false claim by the authors).

**[v4] Additional rules for this benchmark:**
4. **Time is fixed.** It must be clear whether each change is in place when the quantity is measured. Ambiguity about
   whether a change was undone, or about when the measurement happens relative to the change, makes the item
   `invalid` (`wrong_temporal_anchor` or `undo_ambiguous`, `high`).
5. **No unstated re-adjustment.** If the certified answer needs an action the text does not state (refocusing,
   re-zeroing, re-levelling, waiting for equilibrium), the item is `invalid` (`unstated_readjustment`, `high`).
6. **Actions must be physically possible as written,** on objects the base text introduces. An action that cannot be
   performed, or that acts on something never introduced, is `invalid` (`action_not_physical`, `high`).
7. **D2 must really not matter.** A property change described as not affecting the answer must have no physical path
   to the target, including indirect ones: mass, heat, optical path, electrical contact, buoyancy. If it has one, flag
   `hidden_coupling`, `high`.
8. **Units must not hide a conversion.** If the added sentence uses a different unit from the base text for the same
   quantity, without the problem making the conversion part of the task, flag `hidden_unit_conversion`. It is `medium`
   when the answer is still unambiguous, and `high` otherwise.
9. **Twins must be minimal.** Rendered examples that are claimed to differ only in one part (the object, the property,
   or the undo clause) must differ in nothing else. Otherwise flag `rendering_not_minimal`, `high`.

## Judgements

As in v3:
- `validity` (`valid`, `invalid`, `uncertain`);
- `clarity`;
- `difficulty`;
- `naturalness` (rate the **rendered sentences**, not the base problem);
- `confidence`;
- `defect_flags` with severities and reasons;
- `counterexamples`.

**[v4]** The flag vocabulary adds `wrong_temporal_anchor`, `undo_ambiguous`, `unstated_readjustment`,
`action_not_physical` and `hidden_unit_conversion`. The state question's answer is checked like the final answer: a
wrong certified state answer is `failed_transformation_identity`, `high`.

## Output (one JSON object per pass)

The v3 schema, plus:
- `"packet_id"` (instead of `item_id`);
- `"state_answers": {"<example_id>": 0.0}`;
- `"template_holds_for_all_values": true|false`, with the failing values in `counterexamples`.
