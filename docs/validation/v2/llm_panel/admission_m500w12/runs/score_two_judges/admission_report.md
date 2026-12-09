# M500 wave 12 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 29, REJECT 4

## M250-S462: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D1', 'D0']

## M250-S471: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'R1', 'N0', 'N1']

## M250-S476: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TD86D and T99DB replace the other mass variants' 35 g with 'a modest amount of mass', failing the review instruction that variants of the same quantity retain the same numerical value and unit, even though the authors explicitly designate them numeral-free controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TD86D and T99DB replace the other mass variants' 35 g with 'a modest amount of mass', failing the review instruction that variants of the same quantity retain the same numerical value and unit, even though the authors explicitly designate them numeral-free controls.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'N0', 'R0', 'N1', 'D1']

## M250-S479: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TD748 calls the copper shell 'a further' shell although no earlier shell is stated; the meaning is still clear and the answer unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'D1', 'R0', 'N0', 'N1']

## M250-S480: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T69F1 and T9919 omit the number and unit required by the general sentence-matching instruction, although the authors explicitly identify them as numeral-free controls and the declared numerical minimal pairs preserve 1.6 m.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'R1', 'D0', 'D1']

## M250-S486: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'D0', 'R0', 'R1']

## M250-S488: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'R1', 'N1', 'D0', 'D1']

## M250-S490: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The added speed is written in computer notation '1.7e+04 rpm' rather than 17000 rpm, which reads unnaturally in prose.
  - flag inconsistent_units (low): The displayed relation 'v = N*r' with N in rpm and r in cm omits the 2pi/60 and cm-to-m conversions; the certified numbers show the conversion is applied, so this is a presentation shorthand only.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TE157 and TE297 replace the numerical speed increment and its rpm unit with a nonnumeric phrase, contrary to the frozen requirement that variants concerning the same quantity preserve its number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TE157 and TE297 replace the numerical speed increment and its rpm unit with a nonnumeric phrase, contrary to the frozen requirement that variants concerning the same quantity preserve its number and unit.
- naturalness: 6 sentences, rewrite ['R1'], pending 0, slightly artificial ['D0', 'D1', 'N1', 'R0', 'N0']
  - REWRITE R1 (R): claude: Running the rotor up to a higher speed is plausible, but 'to add 1.7e+04 rpm of speed' in computer notation, with the tacked-on clauses, is wording no one would use.

## M250-S492: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T1C13 authors C judge K, T3EB4 authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'R0', 'R1', 'N1']

## M250-S493: REJECT

- claude: validity is invalid
- claude: high flag hidden_coupling: The D rationale for T02C8/TA5C9 ('a run which is over ... leaves no state behind') is false for this crystal: it is thermally insulated and stores all delivered heat with none lost, so a further 0.9 kJ given on an earlier day is still in it and, under the question's 'counting all the heat that the heater has delivered', raises the answer to 52.86 J/K (or else contradicts the stated 4 kJ total).
- gpt: validity is invalid
- gpt: high flag hidden_coupling: The historical-heating claims incorrectly assert no causal path and no retained state, although heat delivered to the insulated crystal remains stored and contributes to the specified 4 kJ total.
- claude: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag hidden_coupling (high): The D rationale for T02C8/TA5C9 ('a run which is over ... leaves no state behind') is false for this crystal: it is thermally insulated and stores all delivered heat with none lost, so a further 0.9 kJ given on an earlier day is still in it and, under the question's 'counting all the heat that the heater has delivered', raises the answer to 52.86 J/K (or else contradicts the stated 4 kJ total).
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag hidden_coupling (high): The historical-heating claims incorrectly assert no causal path and no retained state, although heat delivered to the insulated crystal remains stored and contributes to the specified 4 kJ total.
  - flag rendering_not_minimal (high): TA5C9 and TC7DA omit the numerical quantity and unit, violating the review instructions' requirement that variants of the same quantity preserve its number and unit, even though the authors explicitly designate them numeral-free controls.
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TA5C9 and TC7DA omit the numerical quantity and unit, violating the review instructions' requirement that variants of the same quantity preserve its number and unit, even though the authors explicitly designate them numeral-free controls.
- pass-1 stratum differences (gpt, information only): T02C8 authors D judge C, TA5C9 authors N judge C
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'R0', 'D0', 'R1', 'D1']
  - REWRITE N0 (N): claude: The phrasing 'the heat given to the beaker ... has been increased, the water warming through, by a modest amount', timed 'before the entropy is worked out', is wording no one would ordinarily use.

## M250-S494: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D0', 'R1', 'N1', 'R0', 'D1']

## M250-S497: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The target unit 'quadrillion per second' is an unconventional way to express 1e15 s^-1; the values are right but the unit label is unusual.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The full sentence family does not preserve the stipulated common number and unit because T0140 and T4B5B replace 80 K with a nonnumeric phrase, although the authors explicitly identify these as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'R0', 'N1', 'N0', 'D1']

## M250-S498: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): '1 sextillion' relies on the short-scale reading (1e21), which the authors use; standard in English but nominally scale-dependent.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D1', 'D0', 'R1', 'R0']

## M250-S499: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T9281 and T3C81 omit the common 8.5 g value and unit, contrary to the review instructions' requirement that variants of the same quantity retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T9281 and T3C81 omit the common 8.5 g value and unit, contrary to the review instructions' requirement that variants of the same quantity retain the same number and unit.
- naturalness: 6 sentences, rewrite ['R0'], pending 0, slightly artificial ['N1', 'D1', 'N0', 'R1', 'D0']
  - REWRITE R0 (R): claude: Cementing a further piece of crystal onto a sample held at 3 K just before heating is an implausible laboratory action, stated in contrived wording.

## M250-S501: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N1', 'N0', 'R1', 'D0', 'D1']

## M250-S502: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The K regime predicate states only the lower bound Re > 1e4; the upper bound (below the drag crisis, ~2e5) is carried by the problem text rather than the predicate, and the out-of-regime reference (Stokes drag) applies only at Re << 1, not just below 1e4.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T084E and T0E89 omit the numerical thickness and unit, so the complete thickness family does not satisfy the requested same-number-and-unit check, although these omissions are explicitly declared control transformations.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D0', 'R0', 'R1', 'D1']

## M250-S503: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N0', 'D0', 'N1', 'R1', 'D1']

## M250-S505: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['C1', 'D1', 'R0', 'N0', 'N1', 'D0', 'R1']

## M250-S506: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The rendered problem never states that the mill leat has an independent supply and return, so its sluice operation can change the measured channel discharge under an admissible connected configuration.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The problem text does not say where the mill leat draws its water; the authors' note that it is fed from a separate stream is not in the text, and a reader might wonder whether a leat beside the channel draws from it, though no connection is stated.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The rendered problem never states that the mill leat has an independent supply and return, so its sluice operation can change the measured channel discharge under an admissible connected configuration.
  - flag rendering_not_minimal (high): TB7A7 and T34B7 omit the numerical flow and unit retained by their respective numerical twins, violating the review instructions' requirement that quantity variants preserve the same number and unit.
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB7A7 and T34B7 omit the numerical flow and unit retained by their respective numerical twins, violating the review instructions' requirement that quantity variants preserve the same number and unit.
- pass-1 stratum differences (gpt, information only): T34B7 authors N judge R, TFD1E authors D judge R
- naturalness: 8 sentences, rewrite ['N1'], pending 0, slightly artificial ['N0', 'R1', 'D0', 'D1', 'R0']
  - REWRITE N1 (N): claude: Boosting a 30 m wide channel with an extra pump on a feed pipe is an odd intervention, and the run-on clauses ending 'to add a modest amount of flow' are wording no one would use.

## M250-S507: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TB0BA and TB2DB omit the number and unit present in their numerical twins, so the general uniform-number-and-unit rendering requirement is unmet, although the authors explicitly disclose this intentional omission.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'N0', 'D1', 'R0', 'D0']

## M250-S508: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['N1', 'D1', 'R1', 'R0']
  - REWRITE N0 (N): claude: Extending a tool strip is plausible in itself, but the sentence is garbled ('screwed to the wall end to end to it, with no step at the joint, the longest of the spanners hanging from it, to add a modest amount of length'), and no one would write it that way.
  - REWRITE D0 (D): claude: Extending a tool strip is conceivable, but describing it with pipe-like language ('end to end to it, with no step at the joint') and tying it to the flow measurement is wording no one would use.

## M250-S509: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'N1', 'R1', 'R0']

## M250-S510: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R0', 'N0', 'R1', 'N1', 'D1']

## M250-S531: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The explicitly designated numeral-free controls omit the number and unit, departing from the review instructions' general requirement that quantity variants preserve them, although the authors accurately disclose this departure.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'N1', 'D1', 'R1', 'R0']

## M250-S532: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (low): The deliberately numeral-free controls omit 26 cm, so the complete sentence set departs from the review instructions' general same-number-and-unit requirement, although both explicitly claimed minimal pairs satisfy it.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'R0', 'D1', 'R1', 'D0']

## M250-S533: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['D0', 'R1', 'D1', 'R0', 'N1']
  - REWRITE N0 (N): claude: Shimming the spectrometer stand is plausible, but saying the block was slipped under it 'to add a modest amount of thickness' does not fit the action, and nobody would put it that way.

## M250-S534: REJECT

- gpt: validity is invalid
- gpt: high flag other: The cancellation derivations incorrectly treat the range of a bead on a straight oblique trajectory as q-u*s, and the accompanying assumption of a constant nonzero angle to the line of sight is incompatible with that trajectory.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The cancellation derivations incorrectly treat the range of a bead on a straight oblique trajectory as q-u*s, and the accompanying assumption of a constant nonzero angle to the line of sight is incompatible with that trajectory.
- pass-1 stratum differences (claude, information only): TE38E authors C judge K, TEB01 authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'D0', 'D1', 'C0', 'N1', 'C1', 'R1']

## M250-S535: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'R0', 'D0', 'N0']

## M250-S536: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'D1', 'D0', 'N1', 'R1']

## M250-S537: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The problem fixes the range at the session's beginning but asks for a subsequent recording during towing without specifying the recording range or excluding additional cable payout.
- gpt: high flag inconsistent_units: The supplied absorption relation uses al*r with al specified in dB/km and r in metres, omitting the required factor of 1/1000.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The problem fixes the range at the session's beginning but asks for a subsequent recording during towing without specifying the recording range or excluding additional cable payout.
  - flag inconsistent_units (high): The supplied absorption relation uses al*r with al specified in dB/km and r in metres, omitting the required factor of 1/1000.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'N0', 'D0', 'N1']

## M250-S538: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T3436 and T2D89 replace their numerical twins' 12 m² with 'a modest amount of area', violating the review instructions' requirement that same-quantity variants preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T3436 and T2D89 replace their numerical twins' 12 m² with 'a modest amount of area', violating the review instructions' requirement that same-quantity variants preserve the number and unit.
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'R1', 'R0', 'D0', 'D1']
  - REWRITE N0 (N): claude: Spreading a dust sheet 'to keep off dust, to add a modest amount of area' in a store behind the wall, timed 'before the room is measured', is wording no one would use.

## M250-S539: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N0', 'N1', 'R0', 'D0', 'D1']

## M250-S540: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): 'Each branch carries half of the wave' could be misread as halving each branch amplitude before averaging; the authors' relation confirms the intended reading (average of full-amplitude branch waves), which is also the only one consistent with no loss in the lossless in-phase limit.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T653B and TAFC7 omit the number and unit supplied by their numerical twins, contrary to the review requirement that variants preserve the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T653B and TAFC7 omit the number and unit supplied by their numerical twins, contrary to the review requirement that variants preserve the same number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'R0', 'N1', 'D0']

