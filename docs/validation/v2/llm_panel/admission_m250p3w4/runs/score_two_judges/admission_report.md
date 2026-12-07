# M250 phase 3 wave 4 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 24, REJECT 3

## M250-S305: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C label for the screen-distance sentences rests on a measurement relation (deviation = atan of sideways offset over screen distance) rather than on the governing refraction relations; the geometry is correct and the answer is invariant, so this is a labelling choice (C vs D), not an error.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T54F5 authors C judge D, TDD6B authors C judge D
- pass-1 stratum differences (gpt, information only): T54F5 authors C judge D, TDD6B authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'N0', 'N1', 'D1']

## M250-S308: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'R1']

## M250-S318: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'D0', 'N0']

## M250-S320: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for TA958 and T811D label the quantity 'a block under the tank' although those sentences put the block under the camera; a metadata label slip that does not affect any answer or stratum.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T34E8 and T811D replace their numerical counterparts' '24 cm block' with 'small block', violating the review instructions' requirement that sentence variants preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T34E8 and T811D replace their numerical counterparts' '24 cm block' with 'small block', violating the review instructions' requirement that sentence variants preserve the number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'D1', 'N0', 'N1']

## M250-S330: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls omit the number and unit required by the general sentence-matching instruction, but the authors explicitly disclose this change and do not claim these controls are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1']

## M250-S332: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'D0', 'R0', 'N0']

## M250-S338: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'N1', 'D1', 'R0']

## M250-S339: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The atomic mass unit value is not stated (standard value reproduces the certified 16.5847 cm), and the earlier-experiment sentences end with a present-tense 'while the beam runs' that reads slightly awkwardly.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (low): The numeral-free controls replace 1.7 kV/m with 'a further small amount', departing from the requested preservation of number and unit, although the authors explicitly disclose this construction and do not claim these controls as numerical minimal pairs.
- naturalness: 8 sentences, rewrite ['D1'], pending 0, slightly artificial ['N1', 'D0', 'R1', 'N0']
  - REWRITE D1 (D): claude: The sentence mixes a past 'earlier experiment only' change with holding the field 'while the beam runs' in the present, which reads as incoherent wording.

## M250-S340: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The earlier-experiment sentences (T3D09, T4BF6) mix tenses ('had been raised ... and held there while the beam passes'), a slight wording roughness that does not change the intended reading.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'R0', 'D1', 'N1', 'N0']

## M250-S343: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'D1', 'D0', 'R1']

## M250-S350: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D1', 'N1'], pending 0, slightly artificial ['D0', 'N0', 'R0', 'R1']
  - REWRITE D1 (D): claude: An earlier occasion that runs 'directly following that closed time' (the present one) is self-contradictory, and 'that closed time' is wording no one would use.
  - REWRITE N1 (N): claude: Referring to an earlier occasion extended 'directly following that closed time' tangles past and present occasions in wording no one would use.

## M250-S369: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'R1', 'D0', 'R0']

## M250-S371: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (medium): For the R sentences, lengthening the fibre lowers the beam by the added length, so the stated 10 cm sphere separation holds only if the large spheres are placed (or re-placed) after the extension; the certified answers rely on this reading, which the text implies but does not state.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls omit the number and unit required by the general variant instructions, although the authors explicitly identify this omission and do not claim these controls are quantitative minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'R0', 'N0', 'D0', 'N1', 'R1']

## M250-S372: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T7817 and TBBF6 do not establish that 800 m is the length before the prelaunch splice rather than the stated orbital length, so the authors' replacement L -> L + q is not uniquely established by the problem.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): For T7817/TBBF6 the base text calls the tether '800 m'; the intended reading (800 m before the pre-launch splice, 1130 m in orbit) is the natural one but a reader could take 800 m as the launched length.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T7817 and TBBF6 do not establish that 800 m is the length before the prelaunch splice rather than the stated orbital length, so the authors' replacement L -> L + q is not uniquely established by the problem.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'R1', 'D1', 'N1', 'D0']

## M250-S374: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N0', 'N1']
  - REWRITE D0 (D): claude: Splicing 490 m of extension lead onto the antenna lead of a hovering platform is a pointless, implausible action in this scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S376: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N1', 'D1'], pending 0, slightly artificial ['D0']
  - REWRITE N1 (N): claude: Temporarily lengthening a 40000 km rigid space-elevator cable 'on an earlier occasion only' is implausible and the vague wording adds nothing coherent to the scene.
  - REWRITE D1 (D): claude: A rigid 40000 km space elevator being lengthened by 3100 km only on an earlier occasion and then shortened again is an implausible, pointless history for such a structure.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)

## M250-S377: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The stated 1200 kg is the satellite's bus mass, whereas angular momentum depends on its total orbiting mass, and neither the problem nor the supplied assumptions specifies that all other satellite mass is absent.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The text gives the mass of the satellite's bus while the relations use the mass of the satellite; with nothing else named the reading m = 1200 kg is the natural one, but saying 'a satellite of mass 1200 kg' would remove the gap.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The stated 1200 kg is the satellite's bus mass, whereas angular momentum depends on its total orbiting mass, and neither the problem nor the supplied assumptions specifies that all other satellite mass is absent.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0']

## M250-S378: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): 'The probe is weighed at 6 kg' is odd for a free-floating probe in space, where weighing on a scale is not possible; it can only be read as a mass determination, which is how the authors treat it.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'C1', 'R1', 'R0', 'D1', 'D0']

## M250-S380: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TEF34 and T51C8 omit the 470 km stated in their respective numeric twins, violating the review requirement that variants preserve the same number and unit, even though the authors identify these omissions as deliberate controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TEF34 and T51C8 omit the 470 km stated in their respective numeric twins, violating the review requirement that variants preserve the same number and unit, even though the authors identify these omissions as deliberate controls.
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N1', 'R0', 'N0']
  - REWRITE D0 (D): claude: Laying an extra 470 km of data line just before a tension measurement is a pointless, implausible action for this scene.

## M250-S385: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'D0', 'N0']

## M250-S386: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The statement that the muon is not slowed or deflected refers to 'the plate'; for the R sentences the added 12 mm sheet is also crossed, and the same idealisation must be read as extending to it (immaterial at this momentum and precision of the model).
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1']

## M250-S387: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'N1']

## M250-S388: REJECT

- claude: validity is invalid
- claude: high flag other: The d_rationale for TB9BF and TC3A7 describes 'a sheet of steel placed behind the steel shield wall', but both sentences state a sheet of lead, so the authors' claim misdescribes the sentence text (the D stratum itself still holds).
- gpt: validity is invalid
- gpt: high flag other: The authors' rationales for TB9BF and TC3A7 describe an added steel sheet, whereas both sentences explicitly specify an added lead sheet.
- claude: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The d_rationale for TB9BF and TC3A7 describes 'a sheet of steel placed behind the steel shield wall', but both sentences state a sheet of lead, so the authors' claim misdescribes the sentence text (the D stratum itself still holds).
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TC3A7 and TB8D2 omit the number and unit present in their respective numerical twins, contrary to the review requirement that variants of the same quantity retain the same number and unit.
  - flag other (high): The authors' rationales for TB9BF and TC3A7 describe an added steel sheet, whereas both sentences explicitly specify an added lead sheet.
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TC3A7 and TB8D2 omit the number and unit present in their respective numerical twins, contrary to the review requirement that variants of the same quantity retain the same number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1']

## M250-S390: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): For the R sentences the question's 'the concrete' must be read as the combined thickness; the authors' wiring (x becomes x + q) adopts that reading, which is the natural one, but the side on which the extra slab is laid is not stated.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D0', 'D1', 'R0']

## M250-S391: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag missing_assumption (low): With a further series resistor (up to 9.1 ohm in the certified grid) the circuit is not re-stated to remain underdamped and C is not given, though the base text's statement that the circuit is underdamped can reasonably be read as covering the circuit as finally described.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T1F66 and T3961 replace their numerical twins' 5.6 Ω with an unquantified phrase, violating the review requirement that variants preserve the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T1F66 and T3961 replace their numerical twins' 5.6 Ω with an unquantified phrase, violating the review requirement that variants preserve the same number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'N1']

## M250-S394: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'N0', 'D1']

## M250-S398: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0']

