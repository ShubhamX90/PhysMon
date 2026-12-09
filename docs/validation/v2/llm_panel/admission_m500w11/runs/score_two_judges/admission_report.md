# M500 wave 11 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 25, REJECT 2

## M250-S462: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TBC89 and T110F omit the number and unit supplied in their numerical twins, departing from the review instructions' same-number-and-unit requirement, although the authors explicitly identify these as deliberate numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['R1', 'D1', 'D0']
  - REWRITE N0 (N): claude: Mending the cling film on a tissue box, timed 'before the fringes are viewed' and said to add 'a modest amount of thickness', is a pointless out-of-scene event in wording no one would use.

## M250-S471: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N0', 'N1']
  - REWRITE D0 (D): claude: Watering a potted plant with a precisely stated 110 g of plant food, timed to the steam calorimetry, is an out-of-place event in unnatural wording.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S476: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The phrase 'a copper vessel with a stirrer whose heat capacity is 150 J/K' permits the stated heat capacity to describe the stirrer alone, leaving the vessel's heat capacity unspecified and the answer undetermined.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The phrase 'a copper vessel with a stirrer whose heat capacity is 150 J/K' permits the stated heat capacity to describe the stirrer alone, leaving the vessel's heat capacity unspecified and the answer undetermined.
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['R0', 'N1', 'D1']
  - REWRITE D0 (D): claude: Topping up a tea-corner sugar bowl 'to add 35 g of mass' before the calorimeter temperature is read is an unrelated event in wording no one would use.
  - REWRITE N0 (N): claude: Topping up a sugar bowl in the tea corner is unrelated to the calorimetry scene, refers to a 'same packet' never mentioned, and the stated purpose 'to add a modest amount of mass' is wording no one would use.

## M250-S477: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The deliberate numeral-free controls T6AB1 and T638E do not preserve their numerical twins' stated 9 cm, so they depart from the general same-number-and-unit requirement, although the authors accurately disclose this difference.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'R1', 'R0']

## M250-S479: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['R1', 'D1', 'R0', 'N1']
  - REWRITE D0 (D): claude: A hardwood shim behind a corridor cupboard hinge, timed 'before the ball is heated' and described in laboratory-style detail, does not belong in this experiment and reads very unnaturally.
  - REWRITE N0 (N): claude: An elaborately described hardwood shim fitted to a corridor cupboard hinge, timed to the heating of the copper ball, is an unrelated event in wording no one would use.

## M250-S480: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'R0', 'R1', 'D0', 'D1']
  - REWRITE N0 (N): claude: Extending a corridor carpet runner, timed 'before the boil-off is measured', is an unrelated action that does not belong in this cryogenic heat-transfer scene.

## M250-S486: REJECT

- gpt: validity is invalid
- gpt: high flag failed_transformation_identity: The certified numerical answers do not follow from the stated relation and constants at their displayed precision: the baseline is approximately 17.7467 mg rather than 17.72 mg, and an 11 K rise gives approximately 31.1827 mg rather than 31.1741 mg.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag failed_transformation_identity (high): The certified numerical answers do not follow from the stated relation and constants at their displayed precision: the baseline is approximately 17.7467 mg rather than 17.72 mg, and an 11 K rise gives approximately 31.1827 mg rather than 31.1741 mg.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'D0', 'R0', 'N0', 'R1']

## M250-S490: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag inconsistent_units (low): The displayed relation v = N*r uses N in rpm and r in cm without the 2*pi/60 and cm-to-m conversions; the certified numbers are nonetheless computed with correct SI conversion.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['D1', 'N1', 'R0', 'R1']
  - REWRITE D0 (D): claude: Timing an adjustment of an unrelated bench tool to 'before the ratios are measured' is incoherent, and 'to add 1.7e+04 rpm of speed' is wording no one would use.
  - REWRITE N0 (N): claude: Turning up a bench rotary tool 'to add a modest amount of speed', timed to the centrifuge measurement, is an unrelated event in contrived wording.

## M250-S491: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TE643 describes joined blank spin elements as adding '2100 Gbit of data' (TC5C1 says 'memory'); loose wording only, the element count and answer are unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The explicitly numeral-free controls omit the number and unit required by the assignment's blanket variant-matching instruction, although the authors accurately identify these exceptions and do not claim they are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'D0', 'R1', 'N0']

## M250-S492: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T1C13 authors C judge K, T3EB4 authors C judge K
- naturalness: 8 sentences, rewrite ['R1'], pending 0, slightly artificial ['N0', 'D1', 'D0', 'R0', 'N1']
  - REWRITE R1 (R): claude: Lengthening a sealed furnace cavity held at 1500 K partway through a session is implausible, and the sentence's trailing 'by 22 cm' is awkward wording.

## M250-S493: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['N1', 'R0', 'R1', 'D1', 'N0']
  - REWRITE D0 (D): claude: Quantifying the heat given to a pan of soup in the staff kitchen and timing it to the entropy calculation is an out-of-place event in unnatural wording.

## M250-S494: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The out-of-regime reference expression n(7R/2)(T2 - T1) holds only when T >> theta_v, not throughout the region theta_v < 10 T2 (e.g. theta_v = 1000 K would give a partial vibrational contribution); it is marked reference-only and not certified.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D0', 'R1', 'N1', 'D1']
  - REWRITE N0 (N): claude: Refilling a canteen salt cellar 'to add a modest amount of mass' before the heater is switched on is an unrelated event with wording no one would use in this scene.

## M250-S496: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'D1', 'N0', 'R0']

## M250-S497: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The intentional numeral-free controls T0140 and T4B5B omit the 80 K retained by their twins, departing from the review instructions' blanket numerical-matching requirement, although neither is claimed to be a numerical minimal pair.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['R1', 'R0', 'N1', 'D1']
  - REWRITE D0 (D): claude: Turning up a canteen oven 'to add 80 K of temperature' timed to the photon-rate measurement is an unrelated event in wording no one would use.
  - REWRITE N0 (N): claude: Turning up a canteen oven across the yard is unrelated to the furnace cavity, is pointlessly timed to the calculation, and 'to add a modest amount of temperature' is wording no one would use.

## M250-S498: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D1', 'D0', 'R1', 'R0']
  - REWRITE N0 (N): claude: Turning up the entrance-hall aquarium heater 'before the entropy is found' to 'add a modest amount of temperature' is an out-of-scene event in wording no one would use.

## M250-S499: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T9281 and T3C81 omit the common number and unit requested for sentence variants, although the authors explicitly and accurately identify these exceptions as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['N0', 'R1', 'D0'], pending 0, slightly artificial ['N1', 'D1', 'R0']
  - REWRITE N0 (N): claude: Refilling a soap dispenser 'to add a modest amount of mass' before the heater is switched on is an unrelated event in wording no one would use.
  - REWRITE R1 (R): claude: Cementing an extra piece onto a crystal held at 3 K just before heating it is an implausible laboratory action, described in contrived wording.
  - REWRITE D0 (D): claude: Reporting a precise 8.5 g of soap poured into a sink dispenser during a cryogenic heat-capacity session is a pointless, out-of-place event with wording no one would use.

## M250-S500: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'D0', 'D1', 'N1', 'R1', 'N0']

## M250-S501: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['R0', 'N1', 'R1', 'D1']
  - REWRITE N0 (N): claude: Tying the extension of a hazard-tape cordon in the yard to the timing of the oil-flow measurement, with 'to add a modest amount of length', is an out-of-scene event in contrived wording.
  - REWRITE D0 (D): claude: Running out hazard tape round a skip, timed 'before the flow is measured' and 'to add 7.5 m of length', is unrelated to the oil line and contrived in wording.

## M250-S502: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T084E and T0E89 omit the number and unit present in their numerical twins T0DE4 and T2BD2, contrary to the review instructions' requirement that quantity variants retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T084E and T0E89 omit the number and unit present in their numerical twins T0DE4 and T2BD2, contrary to the review instructions' requirement that quantity variants retain the same number and unit.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'R0', 'R1', 'D1']
  - REWRITE N0 (N): claude: Laying felt under an exercise mat, timed to 'before the drag is measured' on a towed buoy, is an out-of-place event that does not belong in this scene.

## M250-S503: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T8624 and TB78F replace the 40 cm specified in their respective twins TDAC7 and TD4E5 with an unspecified 'modest amount', contrary to the review requirement that variants preserve the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T8624 and TB78F replace the 40 cm specified in their respective twins TDAC7 and TD4E5 with an unspecified 'modest amount', contrary to the review requirement that variants preserve the same number and unit.
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['R0', 'N0', 'N1', 'R1', 'D1']
  - REWRITE D0 (D): claude: Timing a gardening chore on the terrace to 'before the grain is released' and quantifying it as adding 40 cm of depth is out of place in a settling-tank experiment.

## M250-S504: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TBDD3 and T2F30 omit the number and unit 9.5 m present in their corresponding numerical variants, violating the review instructions' requirement that same-quantity variants retain the same number and unit, even though the authors explicitly designate these omissions as deliberate controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TBDD3 and T2F30 omit the number and unit 9.5 m present in their corresponding numerical variants, violating the review instructions' requirement that same-quantity variants retain the same number and unit, even though the authors explicitly designate these omissions as deliberate controls.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'R0', 'N1', 'R1', 'N0']

## M250-S505: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The wiring for T3071 says the extension is joined at the outlet end, but the T3071 text does not say which end; since the extension is level, the outlet rise and answer are unchanged either way.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['C1', 'D1', 'R0', 'N1', 'D0', 'R1']
  - REWRITE N0 (N): claude: Extending a washing line is unrelated to the pumping scene, is pointlessly tied to the moment the liquid is pumped, and is worded in a tangled chain of clauses no one would write.

## M250-S506: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The K regime predicate (unit-width Reynolds number q/nu > 20000) is a coarse proxy for the fully rough turbulent regime in which Manning's n is viscosity-independent, and the fan sentences' closing phrase 'to add 5.5 m^3/s of flow' is awkward template wording; neither changes any answer.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TB7A7 and T34B7 replace their corresponding numerical variants' 5.5 m³/s with 'a modest amount', failing the review instructions' requirement that same-quantity variants preserve the stated number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB7A7 and T34B7 replace their corresponding numerical variants' 5.5 m³/s with 'a modest amount', failing the review instructions' requirement that same-quantity variants preserve the stated number and unit.
- naturalness: 8 sentences, rewrite ['N1', 'D0', 'D1'], pending 0, slightly artificial ['N0', 'R1', 'R0']
  - REWRITE N1 (N): claude: A tributary joining a channel 'for one run' on an earlier day is incoherent, since a tributary is not something switched on for a single run, and 'to add a modest amount of flow' is contrived wording.
  - REWRITE D0 (D): claude: A workshop extractor fan being turned up 'to add 5.5 m³/s of flow' does not belong in an open-channel water problem and confusingly mixes air flow with channel discharge.
  - REWRITE D1 (D): claude: A tributary joining a channel 'for one run' on an earlier day is incoherent, since a tributary is not something attached for a single run, and the clause wording is unnatural.

## M250-S507: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TB0BA and TB2DB replace their numerical twins' 7 cm with 'a modest amount', violating the review instructions' requirement that variants about the same quantity preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB0BA and TB2DB replace their numerical twins' 7 cm with 'a modest amount', violating the review instructions' requirement that variants about the same quantity preserve the number and unit.
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['R1', 'N1', 'D1', 'D0']
  - REWRITE N0 (N): claude: Adjusting a bicycle saddle in a shed, timed 'before the depth is found', is an unrelated action that does not belong in a sluice-gate flow problem.

## M250-S508: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
  - flag rendering_not_minimal (medium): The numeral-free controls T2B54 and T16A3 omit the common 33 cm value and unit, so the complete sentence set does not satisfy the review instructions' uniform number-and-unit requirement.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['N1', 'D1', 'R1', 'R0']
  - REWRITE N0 (N): claude: Timing a corridor bookshelf repair 'before the flow is measured' and saying it adds 'a modest amount of length' is an out-of-scene event in wording no one would use.
  - REWRITE D0 (D): claude: Extending a corridor bookshelf, timed 'before the flow is measured', does not belong in this annular-flow scene and is awkwardly worded.

## M250-S509: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'D0', 'N1', 'R1', 'R0']
  - REWRITE N0 (N): claude: Refilling a corridor fire bucket, timed 'before the ball is released' and said to 'add a modest amount of depth', is an out-of-scene event in wording no one would use.

## M250-S510: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TB780 and T262B replace their numerical twins' explicit 4 mm with 'a modest amount of thickness', contrary to the review instructions requiring sentence variants to preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB780 and T262B replace their numerical twins' explicit 4 mm with 'a modest amount of thickness', contrary to the review instructions requiring sentence variants to preserve the number and unit.
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['R0', 'R1', 'N1', 'D1']
  - REWRITE D0 (D): claude: Wrapping a courier parcel in more bubble wrap, timed 'before the flow is measured', is unrelated to the oil-film experiment and awkwardly worded.
  - REWRITE N0 (N): claude: Timing the wrapping of a courier parcel to 'before the flow is measured' and describing it as adding thickness is out of place in an oil-film experiment.

