# M500 wave 15 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 10, REJECT 2

## M250-S512: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T0018 and T1A27 replace 3500 kg with 'a modest amount', violating the review instructions' requirement that variants concerning the same quantity preserve its stated number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T0018 and T1A27 replace 3500 kg with 'a modest amount', violating the review instructions' requirement that variants concerning the same quantity preserve its stated number and unit.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0', 'R0', 'R1']

## M250-S513: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'N1', 'R1', 'R0', 'D0']
  - REWRITE N0 (N): claude: The stacked purpose clauses 'to steady the hot crucibles, to add a modest amount' with no stated quantity are wording no one would use.

## M250-S515: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'N1', 'N0', 'R0', 'C1', 'D0']

## M250-S516: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
  - flag rendering_not_minimal (medium): T9E1B and T3737 omit the number and unit required by the general rendering convention, although the authors explicitly identify them as intentional numeral-free controls rather than numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'D0', 'R1', 'R0', 'N0']

## M250-S518: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'D0', 'R1', 'N1', 'N0', 'D1']

## M250-S519: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T830E and TC5DB replace the numerical variants' 25 cm with 'a modest amount', violating the review instructions' requirement that variants preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T830E and TC5DB replace the numerical variants' 25 cm with 'a modest amount', violating the review instructions' requirement that variants preserve the number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'N0', 'D1', 'R0']

## M250-S528: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1', 'N0', 'R1']

## M250-S530: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'N0', 'D1', 'R0', 'N1']

## M250-S541: REJECT

- gpt: validity is invalid
- gpt: high flag other: TB67B is falsely described as another event of the target object leaving no state behind: its text concerns a separate calibration wafer, and the earlier deposition is not stated to have been removed.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TB67B's d_kind says 'another event of the target object', but the sentence concerns a separate calibration wafer, i.e. another object; the D stratum and the answer are unaffected.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): TB67B is falsely described as another event of the target object leaving no state behind: its text concerns a separate calibration wafer, and the earlier deposition is not stated to have been removed.
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'D0', 'N1', 'R0', 'R1']
  - REWRITE N0 (N): claude: Two stacked purpose clauses ('to make the slide reflect, to add a modest amount') with no stated quantity is wording no one would use, and the side-bench aluminising does not belong in this quantum-well scene.

## M250-S543: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'D1']
  - REWRITE N0 (N): claude: The clause 'to correct its rate, to add a modest amount' leaves unclear what is being added to a clock trimmer, which is wording no one would use.

## M250-S548: REJECT

- gpt: validity is invalid
- gpt: high flag other: T0257's claimed d_kind identifies an earlier event of the target object, but its sentence explicitly describes a separate calibration sample, so the authors' object-identity claim is false.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): For T0257 the d_kind label 'another event of the target object' is loose: the earlier annealing was of a separate calibration sample, not of this dot; the D stratum and answers are unaffected.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): T0257's claimed d_kind identifies an earlier event of the target object, but its sentence explicitly describes a separate calibration sample, so the authors' object-identity claim is false.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'R1', 'R0', 'N1', 'D0']

## M250-S549: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The two numeral-free controls depart from the review instructions' blanket same-number-and-unit requirement, although the packet explicitly identifies them as controls and every explicitly claimed minimal pair preserves 42 ms.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N1', 'N0', 'D1', 'D0', 'R1']

