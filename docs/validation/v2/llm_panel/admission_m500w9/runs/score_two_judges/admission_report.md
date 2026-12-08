# M500 wave 9 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 30, REJECT 4

## M250-S411: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag missing_assumption (low): TE177 says only 'more winding has been wound on' and does not say explicitly, as T43F3 does, that it is the same winding at 1200 turns per metre, which the authors' wiring assumes; the natural reading supports it.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D0', 'N1']

## M250-S420: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0', 'R0', 'R1']

## M250-S430: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The scene clause speaks of 'the voltmeter' although no voltmeter is introduced; a wording slip with no effect on the answer.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'R1']

## M250-S438: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TBE93's d_kind says the earlier event 'leaves no state behind', but a renewal with cable does leave the renewed cable in place; the invariance still holds because the stated 8 km already includes it and the cable is the same, as the d_rationale correctly says.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TB23F and T0D14 omit the number and unit present in their quantified twins, violating the review instructions' matching-number-and-unit requirement even though the authors explicitly designate them as numeral-free controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB23F and T0D14 omit the number and unit present in their quantified twins, violating the review instructions' matching-number-and-unit requirement even though the authors explicitly designate them as numeral-free controls.
- pass-1 stratum differences (gpt, information only): T0D14 authors N judge C, TBE93 authors D judge C
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'N1', 'D0', 'R1', 'D1']

## M250-S441: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0']

## M250-S442: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The source terminal polarity is unspecified, allowing either sign of the input voltage and output voltage, so the certified positive output is not uniquely determined.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The source terminal polarity is unspecified, allowing either sign of the input voltage and output voltage, so the certified positive output is not uniquely determined.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1']

## M250-S443: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The text and the assumptions mention 'the switch' though no switch is introduced in the loop; a harmless wording slip.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'R1']

## M250-S444: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D1', 'D0', 'R1']

## M250-S445: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'N0']

## M250-S446: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'R0', 'D0', 'N1']

## M250-S447: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): Sentences TA124, T111D, TA8FF, T1747 say 'before the source is switched on' (singular) while the problem has two sources switched on together, and the D rationale likewise speaks of 'the input resistor' and 'the source'; wording only, meaning unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'N0']

## M250-S448: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D1']

## M250-S449: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'N1', 'D1']

## M250-S450: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T8FEA and TC8CC omit the number and unit required by the review's general sentence-variant criterion, although the packet explicitly identifies them as intentional numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N0', 'N1', 'D1', 'D0']

## M250-S451: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1']

## M250-S452: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'D1', 'N1', 'D0']

## M250-S453: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claim metadata labels the laptop-card quantity (T1D3A, T1378) as 'a further thickness of glass', though it is a card thickness; a labelling slip that does not affect any answer or the sentence text.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1']

## M250-S454: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): Describing an inserted draw-tube section as adding 'height' rather than length is slightly unusual wording, though it reads correctly for an upright microscope.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'D0', 'N0']

## M250-S455: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The authors' K acceptance predicate and outside-regime expression assume an external launch angle in a medium of refractive index 1, but neither that medium nor this angle convention is specified.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag missing_assumption (high): The authors' K acceptance predicate and outside-regime expression assume an external launch angle in a medium of refractive index 1, but neither that medium nor this angle convention is specified.
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'N0', 'R0', 'R1']

## M250-S456: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'N1']

## M250-S457: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1', 'R1', 'R0', 'D0']

## M250-S458: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: TB8BB and T9FAC specify added column length but do not specify the head's resulting position, so the authors' asserted increase in carrier-to-baseboard separation by exactly that length is not established.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The text does not say explicitly that the head sits at the top of the column so that a column section raises it; the question's 'counting any section added to the column' and the authors' wiring supply this, so the reading is settled but slightly artificial.
  - flag inconsistent_units (low): The displayed relation r = T/f - 2 lists T in cm and f in mm, so it needs an unstated conversion (T = 600 mm); the certified numbers do apply it correctly.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): TB8BB and T9FAC specify added column length but do not specify the head's resulting position, so the authors' asserted increase in carrier-to-baseboard separation by exactly that length is not established.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D0', 'D1', 'N1']

## M250-S459: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag other (medium): TE44D does not say at which end the further piece is cemented, while the question counts only 'any piece joined on at that end' (the far end) and the R wiring says 'cemented on at the far end'; a reader who places the piece at the first end and keeps the launch point at the original first end would answer 0.132454 mm instead of 0.35898 mm.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T1CB3 and T4563 omit the number and unit present in their respective twins TE221 and T2572, contrary to the review requirement that variants of the same quantity preserve the stated number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T1CB3 and T4563 omit the number and unit present in their respective twins TE221 and T2572, contrary to the review requirement that variants of the same quantity preserve the stated number and unit.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'D1', 'N0', 'R0']

## M250-S460: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: Neither the problem nor the supplied assumptions specifies the refractive index beyond the cover glass, although the claimed equations and unique certified answers require that region to be air.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): Neither the problem nor the supplied assumptions specifies the refractive index beyond the cover glass, although the claimed equations and unique certified answers require that region to be air.
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['R1', 'R0', 'D0', 'N1']
  - REWRITE N0 (N): claude: Slipping tracing paper into a sketch pad purely 'to add a modest amount of thickness' is a pointless action no one would describe this way.

## M250-S461: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for the extension-lead sentences T9F46 and T7554 label the quantity 'a further length of rail', although the length belongs to the laptop's extension lead; a metadata label only, not a physics error.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'N0', 'D1', 'D0']

## M250-S462: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['N1', 'R1', 'D1']
  - REWRITE N0 (N): claude: Repainting a notice board in the middle of an optics session, with the stated aim of adding thickness rather than hiding the label, is a pointless action described in wording no one would use.
  - REWRITE D0 (D): claude: Repainting a notice board during an optics session, timed 'before the fringes are viewed' and quantified as 11 μm of paint, is out of place and wording no one would use.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S463: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The analyser's reference is 'the light that enters the tube'; if a further tube were placed upstream of the first, a pedantic reader could take that reference to shift, though the analyser is set when the session begins and the intended reading (aligned with the source polarisation) is clear.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0']

## M250-S464: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for the video-cable sentences TBA4D and T3806 label the quantity 'a further length of rail', although the length they state belongs to the video cable; this is a metadata label for the shared value, not a physics error.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'N1']

## M250-S465: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T57DC and TE674 replace 180 μm with 'a modest amount,' violating the review instructions' requirement that variants concerning the same quantity preserve its number and unit, although the authors explicitly designate these as numeral-free controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T57DC and TE674 replace 180 μm with 'a modest amount,' violating the review instructions' requirement that variants concerning the same quantity preserve its number and unit, although the authors explicitly designate these as numeral-free controls.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'D1', 'N1', 'N0']

## M250-S466: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'N0']

## M250-S467: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'N1', 'N0']

## M250-S468: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'N1', 'N0']

## M250-S469: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The absorption coefficient convention (Napierian, exp(-alpha z)) is stated only in the authors' assumptions, not in the problem text, and the K threshold q > 100 is a conventional cut rather than a sharp physical boundary (the problem text's explicit 'treated as fully coherent' covers it).
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['K1', 'D0', 'N1', 'N0', 'D1']

## M250-S470: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['N1', 'D1', 'R0']
  - REWRITE D0 (D): claude: Sewing a 16 cm length of elastic into a goggle strap partway through an interferometer session, timed before the gas is let in, is an implausible action for this scene.

