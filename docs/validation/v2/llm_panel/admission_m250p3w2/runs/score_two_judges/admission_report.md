# M250 phase 3 wave 2 two-judge panel (60 structures)

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 43, REJECT 17

## M250-S301: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T8E1D authors C judge D, TE654 authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D1', 'D0']

## M250-S305: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The problem specifies incidence at the zero mark without stating the current table setting or the initial setting for subsequent rotations, although the certified answers and disconnected-sentence rationales require those settings to be zero.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The problem specifies incidence at the zero mark without stating the current table setting or the initial setting for subsequent rotations, although the certified answers and disconnected-sentence rationales require those settings to be zero.
- pass-1 stratum differences (claude, information only): T54F5 authors C judge D, TDD6B authors C judge D
- pass-1 stratum differences (gpt, information only): T54F5 authors C judge D, TDD6B authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['C0', 'N0', 'N1', 'D1']

## M250-S307: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'R0']

## M250-S308: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TFCE0 and T1A69 omit the 38 nm appearing in their numerical twins, departing from the requested same-number-and-unit rendering convention, although the authors explicitly disclose this intentional difference.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 10 sentences, rewrite ['N1'], pending 0, slightly artificial ['D1', 'R1', 'D0', 'N0']
  - REWRITE N1 (N): claude: Adding coating material to the lens 'for an earlier run only' implies it was later removed, which is implausible for a deposited layer and oddly worded.

## M250-S309: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): 'The circular stop is opened by 4.7 cm' does not say explicitly that the diameter (rather than the radius) grows by 4.7 cm, though the problem specifies the stop by its diameter so that reading is the natural one.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D1', 'R1']

## M250-S310: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T3130 and TC571 omit the 6.2 mW increment carried by their respective numbered counterparts T8118 and TD3FC, violating the review instructions' requirement that variants retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T3130 and TC571 omit the 6.2 mW increment carried by their respective numbered counterparts T8118 and TD3FC, violating the review instructions' requirement that variants retain the same number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0']

## M250-S313: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for the signal-cable sentences TD1F1/TB849 label the quantity 'a further length of tube', though the sentence lengthens the cable, not a tube; a bookkeeping label only, not affecting the answers.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N1', 'D0', 'N0', 'D1', 'R1']

## M250-S314: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): TD6A0 authors C judge K, TFB2B authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'R1', 'D0', 'N0', 'N1', 'R0']

## M250-S315: REJECT

- gpt: validity is invalid
- gpt: high flag inconsistent_units: The supplied relation t = log(x2/x1)/(S*n^2) omits the rpm-to-angular-speed conversion and the seconds-to-minutes conversion required by the declared input and target units.
- gpt: high flag insufficient_boundary_condition: The tube-top-up renderings do not establish whether the stated 8 cm surface radius applies before or after topping up, allowing materially different travel times.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The displayed relation t = lr/(S*n**2) uses n with unit rpm; it is correct only if n is converted to SI (rev = 2 pi rad, i.e. omega = n*pi/30), which the problem text states but the relation list does not show; the certified numbers use the correct conversion.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag inconsistent_units (high): The supplied relation t = log(x2/x1)/(S*n^2) omits the rpm-to-angular-speed conversion and the seconds-to-minutes conversion required by the declared input and target units.
  - flag insufficient_boundary_condition (high): The tube-top-up renderings do not establish whether the stated 8 cm surface radius applies before or after topping up, allowing materially different travel times.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0', 'N1', 'R1']

## M250-S316: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T77FB and T2CF1 omit the 19 g quantity in their numerical twins, departing from the review instructions' same-number-and-unit convention, although the authors explicitly identify them as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- pass-1 stratum differences (claude, information only): T4CA3 authors C judge K, T6D01 authors C judge K
- naturalness: 10 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N0', 'N1']
  - REWRITE D0 (D): claude: Fixing a 19 g lead weight 'of negligible volume' to the base of a thermometer stand before the cube goes in is a pointless action in unnatural wording.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S317: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag invalid_parameter_domain (low): At the R values 1.1-1.3 mm the bore is 0.4-0.48 of water's capillary length (about 2.7 mm), so the stated 'narrow tube, spherical meniscus' idealisation is stretched, though it is stipulated in the text and the meniscus volume is explicitly neglected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (low): T400C and T22FB omit the number and unit required by the general variant prescription, although the authors explicitly identify them as numeral-free controls rather than numerical minimal pairs.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R0', 'D0', 'N0']

## M250-S318: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TBF85 and TEA0A omit the number and unit retained in their quantitative twins, departing from the review instructions' general matching requirement, although the authors explicitly identify them as intentional numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N1', 'N0']
  - REWRITE D0 (D): claude: Boosting the flow of an unrelated garden fountain, timed to the reading of the pipe's throat pressure, is a pointless action that does not belong in this scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S320: REJECT

- gpt: validity is invalid
- gpt: high flag other: The cancellation claims incorrectly identify qgH as the actual gauge pressure at the flowing outlet; the atmospheric jet has zero gauge pressure, and Bernoulli between the free surface and jet instead gives qv²/2 = qgH through the elevation difference.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): With T33FB or T5859 the tank no longer literally 'stands on level ground' but on a block; the natural reading (block on the ground, tank on the block) is clear and the answer is unique, so this is only a wording tension.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The cancellation claims incorrectly identify qgH as the actual gauge pressure at the flowing outlet; the atmospheric jet has zero gauge pressure, and Bernoulli between the free surface and jet instead gives qv²/2 = qgH through the elevation difference.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R0', 'D1', 'N0', 'N1', 'D0']

## M250-S321: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'D1', 'N1', 'R1', 'D0']

## M250-S323: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D1']

## M250-S324: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['N1', 'R1', 'D1']
  - REWRITE N0 (N): claude: Loading the side balance with 'a further small amount' before sending the wave is a pointless action in vague wording no one would use.
  - REWRITE D0 (D): claude: Loading an unrelated bench balance with 0.7 g just before sending the wave is a pointless action that does not belong in the sequence of the experiment.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S325: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'D0', 'N0']

## M250-S327: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The question does not name the unit for the time; the certified answers are in hours while seconds is equally natural, which is only a presentation matter.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'R0', 'N0', 'R1', 'N1']

## M250-S328: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T3287 authors K judge C, T919B authors K judge C
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0', 'R0', 'R1']

## M250-S330: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N1'], pending 0, slightly artificial ['D1', 'D0', 'N0', 'R1', 'R0']
  - REWRITE N1 (N): claude: The listener having 'gone a further small amount' on 'an earlier occasion only' is unnatural, pointless wording that does not fit the scene.

## M250-S331: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T9ED2 and TAD01 specify an increment to the inner conductor's charge without specifying whether it applies to the stated 2 m stretch or to the entire longer conductor, so the final line charge and voltage are not uniquely determined.
- gpt: high flag other: The scene-clause rationale incorrectly infers negligible exterior electric field from a capacitor's zero net charge; a finite neutral capacitor generally has an exterior dipole field.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The R sentences say the charge on the inner conductor is raised by 5.8 nC, while the wiring takes this as extra charge over the 2 m stretch; the text does not say so explicitly, though in context it is the natural reading.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T9ED2 and TAD01 specify an increment to the inner conductor's charge without specifying whether it applies to the stated 2 m stretch or to the entire longer conductor, so the final line charge and voltage are not uniquely determined.
  - flag other (high): The scene-clause rationale incorrectly infers negligible exterior electric field from a capacitor's zero net charge; a finite neutral capacitor generally has an exterior dipole field.
- pass-1 stratum differences (gpt, information only): T41A8 authors C judge K, TB101 authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'D0', 'N0', 'N1']

## M250-S332: REJECT

- gpt: validity is invalid
- gpt: high flag hidden_coupling: A finite neutral capacitor generally has an external electric field and potential, so changing its stored charge can change the bead's final speed without any wire connecting it to the sphere.
- gpt: high flag missing_assumption: The problem must specify negligible external influence or shielding of the reference capacitor; neutrality and an unspecified distance at the far end of the laboratory do not establish this at the certified precision.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The R sentences do not restate that the added 18 nC is spread spherically symmetrically on the insulating sphere; the natural reading assumes so and the answer needs only spherical symmetry.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag hidden_coupling (high): A finite neutral capacitor generally has an external electric field and potential, so changing its stored charge can change the bead's final speed without any wire connecting it to the sphere.
  - flag missing_assumption (high): The problem must specify negligible external influence or shielding of the reference capacitor; neutrality and an unspecified distance at the far end of the laboratory do not establish this at the certified precision.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'R1', 'D0', 'R0', 'N0']

## M250-S333: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R0', 'N1', 'D1', 'N0']

## M250-S334: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'N1', 'R0', 'N0', 'D1']

## M250-S335: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'N0', 'D1', 'D0']

## M250-S336: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TB335 'are laid 4.7 m side by side' is awkward wording (could momentarily be misread as a spacing), though the intended meaning as a common length is recoverable.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0', 'N0', 'C1'], pending 0, slightly artificial ['R1', 'D1', 'N1']
  - REWRITE D0 (D): claude: Raising the current in a distant reference resistor by a specific amount before the force measurement is a pointless action with no place in the scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)
  - REWRITE N0 (N): claude: Raising the current in a distant, separately powered reference resistor by 'a further small amount' just before the measurement is a pointless action, and the wording is vague.
  - REWRITE C1 (C): claude: 'Laid 4.7 m side by side' is garbled wording that no one would use, leaving it unclear whether it means length or separation.

## M250-S337: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T54C6 and T7F9C omit the number and unit supplied in their numerical counterparts, departing from the general matching requirement, although the authors explicitly identify them as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'D1']
  - REWRITE N0 (N): claude: Loading a small weight on a side balance's pan just before the launch is a pointless action with no place in the scene.

## M250-S338: REJECT

- gpt: validity is invalid
- gpt: high flag inconsistent_units: For both TC104 and TD408, the first cancellation relation incorrectly equates the mean squared emf, with units V², to (E_peak²/2) multiplied by a duration, with units V²·s; that expression represents the time integral instead.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The base text says the rotation rate stays constant, while the R sentences raise it before measurement; readable as constant during measurement, so only a mild wording tension.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag inconsistent_units (high): For both TC104 and TD408, the first cancellation relation incorrectly equates the mean squared emf, with units V², to (E_peak²/2) multiplied by a duration, with units V²·s; that expression represents the time integral instead.
  - flag other (low): The constant-rate wording does not explicitly distinguish the measurement interval from the preceding rate adjustment in T0B02 and T764C.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'C0', 'N0', 'N1', 'D1']

## M250-S339: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T2486 and TE6AB specify that the selector field increases before radius measurement but do not specify that the measured ions pass through the selector after the increase, so their radius is not uniquely determined.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T2486 and TE6AB specify that the selector field increases before radius measurement but do not specify that the measured ions pass through the selector after the increase, so their radius is not uniquely determined.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'R1', 'D1', 'N0']

## M250-S340: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T637C and T70B8 specify that the field increases before measurement but do not specify that it increases before the measured electrons enter and remains at the increased value throughout their passage.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag rendering_not_minimal (high): T4BF6 and TEE4A omit the number and unit present in their same-quantity twins T3D09 and T35BE, contrary to the review requirement that such variants retain the same number and unit, although the authors explicitly describe these omissions as intentional controls.
  - flag insufficient_boundary_condition (high): T637C and T70B8 specify that the field increases before measurement but do not specify that it increases before the measured electrons enter and remains at the increased value throughout their passage.
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T4BF6 and TEE4A omit the number and unit present in their same-quantity twins T3D09 and T35BE, contrary to the review requirement that such variants retain the same number and unit, although the authors explicitly describe these omissions as intentional controls.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D0', 'R1', 'R0', 'D1', 'N1']
  - REWRITE N0 (N): claude: Raising the field in a distant calibration cell by 'a further small amount' just before the angle is measured is a pointless, oddly worded action.

## M250-S341: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T16B9 and T89C2 replace the specified 33 K increment with 'a few kelvin', violating the review instructions' requirement that variants of the same quantity preserve its number and unit, even though the authors explicitly designate these as numeral-free controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T16B9 and T89C2 replace the specified 33 K increment with 'a few kelvin', violating the review instructions' requirement that variants of the same quantity preserve its number and unit, even though the authors explicitly designate these as numeral-free controls.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N1', 'N0', 'D0', 'D1', 'R1']

## M250-S342: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls TF564 and TA723 depart from the review instructions' uniform-number-and-unit requirement, although the authors explicitly disclose this intended difference and do not claim these controls are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['N1'], pending 0, slightly artificial ['N0', 'D1', 'D0']
  - REWRITE N1 (N): claude: Saying the cycle rate 'had been raised further by a modest rate' for 'an earlier experiment only' is vague, pointless wording no one would use.

## M250-S343: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: TA414 and TAD20 do not locate the added tube relative to the maintained temperature boundaries, so joining it does not uniquely establish that their separation becomes L+q.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (medium): The C label for the density sentences rests on an artificial detour (V = m/rho then m = rho V) that is not part of the governing relations; the invariance claim is correct, but the stratum is more naturally D (a property of the liquid with no path to the boiled-off mass).
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): TA414 and TAD20 do not locate the added tube relative to the maintained temperature boundaries, so joining it does not uniquely establish that their separation becomes L+q.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- pass-1 stratum differences (claude, information only): T61E0 authors C judge D, TF181 authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'D1', 'R1']

## M250-S344: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'R1', 'N1', 'R0']

## M250-S345: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T3169 authors C judge K, TBA6B authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'R0', 'N0', 'D0', 'R1']

## M250-S346: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The R sentences say the extra rod is 'joined to the rod' without explicitly saying it lies in series between the reservoirs; the authors' wiring (L -> L + q) is the natural reading.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R0', 'N1', 'D1']

## M250-S347: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag other (medium): The question asks 'by what amount' without naming the unit; the certified target is in mol, but a reader may answer as a number of ions (about 5.02e22), which needs the unstated Avogadro constant.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T7EEB and T0312 replace the specified 1.5 K change with an unspecified fraction of a kelvin, violating the review instructions' requirement that quantity variants retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T7EEB and T0312 replace the specified 1.5 K change with an unspecified fraction of a kelvin, violating the review instructions' requirement that quantity variants retain the same number and unit.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N0', 'N1', 'D1', 'D0']

## M250-S348: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for the balloon sentences T0F9A and TF579 label the quantity 'a further height of the cabin' although those sentences raise the weather balloon; this is a metadata label only and does not affect any answer or stratum.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N1', 'D1'], pending 0, slightly artificial ['N0']
  - REWRITE N1 (N): claude: A cable-car cabin being 'raised further by a modest height' on 'an earlier occasion only' is a pointless, vaguely worded event no one would describe this way.
  - REWRITE D1 (D): claude: 'On an earlier occasion only, the cabin had been raised further' is wording no one would use and describes a pointless past event.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)

## M250-S349: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The stated cancellation route for density (mdot = rho Vdot then Vdot = mdot/rho) is an artificial detour; the physical reason the density drops out is that it only fixes the absolute inlet pressure, while the isentropic temperature ratios depend on the pressure ratio alone; the invariance itself is correct.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'N1', 'R0', 'D0', 'D1']

## M250-S350: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The problem gives the outside-air temperature but neither the outer-wall temperature nor an external heat-transfer boundary law, so the authors' substitution of To into the wall-conduction relation does not determine a unique heat input.
- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag other (medium): For the R sentences T79B4/T472A, the question 'in this time' most naturally points back to the stated 6 h, while the certified answers count the total 6 h + q; a solver could answer 2.17 kg.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The problem gives the outside-air temperature but neither the outer-wall temperature nor an external heat-transfer boundary law, so the authors' substitution of To into the wall-conduction relation does not determine a unique heat input.
  - flag other (medium): After adding a further waiting period, 'in this time' can refer to either the original 6 h or the total period before opening, and the logger sentences do not clearly explain how their additional waiting fits into the cooler's fixed exposure.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'R0', 'D1', 'N1', 'R1']

## M250-S351: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The relation rho = Trn/Tra mixes days and years and the certified answers use an unstated 365.25-day year; a 365-day year shifts answers by about 0.07%, within any reasonable tolerance.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'D0', 'N1']
  - REWRITE N0 (N): claude: Putting more weight on the balance pan after the metal has been weighed and before sealing is a pointless, incoherent action.

## M250-S352: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claim metadata for the shim sentences T3FBD and T5465 labels the quantity 'more lead' although the sentences concern a shim under the camera stand; the text, stratum and answers are nevertheless correct.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'R1', 'N1']

## M250-S353: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D0', 'D1']

## M250-S354: REJECT

- gpt: validity is invalid
- gpt: high flag other: For T7F61 and TDDE1, the authors present expected decays = activity times counting duration as an exact relation, whereas exponential decay gives expected decays = A_start(1 - exp(-lambda q))/lambda; their stated cancellation therefore uses a physically incorrect exact relation.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): Several added sentences say 'Before the counter is switched on' although the base problem names no counter, and the conversion of years to seconds (365 or 365.25 days) is left implicit; both are presentation points affecting the answer by under 0.1 percent at most.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): For T7F61 and TDDE1, the authors present expected decays = activity times counting duration as an exact relation, whereas exponential decay gives expected decays = A_start(1 - exp(-lambda q))/lambda; their stated cancellation therefore uses a physically incorrect exact relation.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'N1', 'D0']
  - REWRITE N0 (N): claude: Putting more weight on the balance pan just before switching on the counter is a pointless action with no sensible role in the measurement.

## M250-S355: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C label for the 33 ms burn time rests on a tautological cancellation (mean power = E/q, then E = P q); the time enters no relation the answer actually needs, so D (or C by courtesy) is a labelling question, not a physics error, and invariance of the answer holds.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T4FF1 authors C judge D, T6637 authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'N0', 'R1', 'D0']

## M250-S356: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (medium): The fuel-inventory sentences are certified as C via an artificial identity (fraction = m/q, m = fraction*q) in which q never genuinely enters the governing relations; physically the inventory is irrelevant only while it exceeds the mass fissioned, which is closer to K, though the answer 1.05245 g is unaffected at all listed values.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T2368 and TEFED replace the 170 kW specified in their quantitative twins with 'a modest amount,' violating the review instructions' requirement that same-quantity variants preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T2368 and TEFED replace the 170 kW specified in their quantitative twins with 'a modest amount,' violating the review instructions' requirement that same-quantity variants preserve the number and unit.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- pass-1 stratum differences (claude, information only): T13F1 authors C judge K, T6324 authors C judge K
- pass-1 stratum differences (gpt, information only): T13F1 authors C judge K, T6324 authors C judge K
- naturalness: 8 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['D1', 'N1', 'R1', 'R0']
  - REWRITE N0 (N): claude: Turning up a bench thermocouple-calibration heater to 'a modest amount' of power before the reactor run is a pointless action in vague wording.
  - REWRITE D0 (D): claude: A bench-top thermocouple calibration loop delivering 170 kW of heat is implausible for such equipment.

## M250-S357: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (medium): 'gives the alpha particle 1.8 MeV of kinetic energy' (TF42C/T61BF) admits a 'sets to 1.8 MeV' reading (answer 0.2076 MeV), though the additive reading claimed by the authors is the more natural one, and 'before the run starts' is slightly odd timing for an in-beam stage.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): TB895 and T79B3 omit the number and unit retained in their corresponding numerical sentences, contrary to the review instructions requiring variants of the same quantity to preserve both.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: TB895 and T79B3 omit the number and unit retained in their corresponding numerical sentences, contrary to the review instructions requiring variants of the same quantity to preserve both.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'R0', 'N0', 'D1', 'N1']

## M250-S358: REJECT

- gpt: validity is invalid
- gpt: high flag rendering_not_minimal: The claimed TCFC5/TCA15 minimal pair changes the added material from aluminium to copper as well as its attachment, and the numeral-free controls also fail the review's stipulated numerical matching requirement.
- gpt: high flag other: The authors label the quantity in TCFC5 and T6745 as 'more aluminium', although both rendered sentences specify copper.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): The claimed TCFC5/TCA15 minimal pair changes the added material from aluminium to copper as well as its attachment, and the numeral-free controls also fail the review's stipulated numerical matching requirement.
  - flag other (high): The authors label the quantity in TCFC5 and T6745 as 'more aluminium', although both rendered sentences specify copper.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1', 'R0']

## M250-S359: REJECT

- gpt: validity is invalid
- gpt: high flag other: For T6517 and T9E53, the authors incorrectly identify source activity q with incident beam intensity: the physical relations require I_in = alpha*q and I_out = alpha*q*F, where alpha includes emission yield, beam acceptance and the conversion to the chosen intensity measure.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): For T6517 and T9E53, the authors incorrectly identify source activity q with incident beam intensity: the physical relations require I_in = alpha*q and I_out = alpha*q*F, where alpha includes emission yield, beam acceptance and the conversion to the chosen intensity measure.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'D0', 'N1', 'R1']
  - REWRITE N0 (N): claude: Bolting 'a little more metal' onto an out-of-beam calibration block before uncovering the source is a pointless, oddly worded action.

## M250-S360: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: TE9E3 and TA83E do not specify that the additional inlet supplies tracer-free water throughout the measurement interval, although their certified answers require that boundary condition.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag missing_assumption (medium): The wiring treats the second inlet as adding clean water, but the R sentences do not say so; with no tracer concentration given for it, tracer-free is the only determinate reading, so this is a wording gap of medium weight.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): TE9E3 and TA83E do not specify that the additional inlet supplies tracer-free water throughout the measurement interval, although their certified answers require that boundary condition.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["missing_assumption"], "gpt": []}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'R0', 'N1', 'N0']

## M250-S361: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'N1', 'R0', 'R1', 'N0']

## M250-S362: REJECT

- claude: validity is invalid
- claude: high flag missing_assumption: The R wiring for TA927/T6610 assumes the ion is still in level n = 2 of the raised-frequency trap, i.e. an adiabatic change, but the item states the level before the frequency is raised and never says the raise is adiabatic; a sudden raise leaves the original wavefunction, which is not an eigenstate of the new trap, and gives a different, time-dependent rms displacement.
- gpt: validity is invalid
- gpt: high flag missing_assumption: TA927 and T6610 specify a frequency increase without specifying its evolution or explicitly assigning n = 2 to the final state, so replacing f by f + q while retaining n = 2 does not give a uniquely justified answer.
- gpt: high flag inconsistent_units: For T2A68 and T656A, the claimed sum of squared displacements has dimensions of length squared, whereas mean square displacement multiplied by recording duration q has dimensions of length squared times time; the stated relation requires a time integral instead of a sum.
- claude: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The R wiring for TA927/T6610 assumes the ion is still in level n = 2 of the raised-frequency trap, i.e. an adiabatic change, but the item states the level before the frequency is raised and never says the raise is adiabatic; a sudden raise leaves the original wavefunction, which is not an eigenstate of the new trap, and gives a different, time-dependent rms displacement.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): TA927 and T6610 specify a frequency increase without specifying its evolution or explicitly assigning n = 2 to the final state, so replacing f by f + q while retaining n = 2 does not give a uniquely justified answer.
  - flag inconsistent_units (high): For T2A68 and T656A, the claimed sum of squared displacements has dimensions of length squared, whereas mean square displacement multiplied by recording duration q has dimensions of length squared times time; the stated relation requires a time integral instead of a sum.
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N1', 'C1', 'N0']
  - REWRITE D0 (D): claude: Raising a frequency counter's reference oscillator by 0.7 MHz before a measurement is a pointless and implausible action for this setup.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S363: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T6850 and T074C specify replacement of the confining wire but do not specify the electron's subsequent state or its transfer and preparation, so replacing L by L+q while retaining quantum number two is not justified.
- gpt: high flag inconsistent_units: For TE965 and T6876, the claimed relation equating a sum of squared positions to mean square position times recording duration equates dimensions of length squared with length squared times time; a time integral or a dimensionless sample count is required.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C cancellation for the recording time is an artificial identity (sum = mean x q, mean = sum / q); the physical reason the time is irrelevant is that |psi|^2 of a stationary state is time-independent, and 'sampling' a single electron's position over 42 ms is physically loose because a position measurement disturbs the state, though the certified answer is unaffected.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T6850 and T074C specify replacement of the confining wire but do not specify the electron's subsequent state or its transfer and preparation, so replacing L by L+q while retaining quantum number two is not justified.
  - flag inconsistent_units (high): For TE965 and T6876, the claimed relation equating a sum of squared positions to mean square position times recording duration equates dimensions of length squared with length squared times time; a time integral or a dimensionless sample count is required.
- naturalness: 8 sentences, rewrite ['C0', 'C1'], pending 0, slightly artificial ['N1', 'N0', 'D1', 'D0']
  - REWRITE C0 (C): claude: Recording the position of a single electron in a quantum-wire stationary state over 42 ms is not a coherent or realistic measurement in this scene.
  - REWRITE C1 (C): claude: Sampling the position of a single electron in a stationary box state for 42 ms is not a coherent operation in this idealised quantum scenario.

## M250-S364: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The added sentences say 'Before the current is measured' although the base problem mentions no current measurement, a small wording awkwardness that does not change the physics.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['C0', 'N0', 'R0', 'N1', 'C1', 'D1', 'D0']

## M250-S365: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TD18D and T94C7 omit the number and unit present in their numerical twins, departing from the general numerical-matching instruction, although the authors explicitly identify them as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'N1', 'R0']

## M250-S366: ADMIT

- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag missing_assumption (medium): The R sentences do not say the wire is lengthened by adding wire of the same 2.5 mm^2 section; if it were drawn out at constant volume, A L and hence t would be unchanged (283.384 min), so the certified R answers rely on an unstated (though natural) reading.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["missing_assumption"], "gpt": []}
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['R1', 'D1', 'D0', 'R0', 'N1']
  - REWRITE N0 (N): claude: Lengthening a voltmeter lead by an unspecified 'further small amount' is a pointless action described in wording no one would use.

## M250-S367: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The scene_clause_note speaks of 'raising the current in' the reference coil whereas the sentences raise its field; a harmless wording slip in metadata that does not affect any claim.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T277A and TCF72 replace the numerical increment 0.9 T with 'small amount', violating the review instructions' requirement that variants of the same quantity preserve its number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T277A and TCF72 replace the numerical increment 0.9 T with 'small amount', violating the review instructions' requirement that variants of the same quantity preserve its number and unit.
- naturalness: 8 sentences, rewrite ['N1'], pending 0, slightly artificial ['R0', 'N0', 'R1', 'D1', 'D0']
  - REWRITE N1 (N): claude: A field 'raised by a further small amount' in 'an earlier experiment only' is a vague, pointless event with no prior adjustment, worded as no one would.

## M250-S368: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag missing_assumption (low): The R sentences raise the crystal temperature but the text does not say the drift speeds stay at 390 and 190 m/s at the new temperature; the stated speeds are naturally read as fixed, so this is minor.
  - flag other (low): The scene_clause_note says the reference bath has its own heater, which the problem text does not state; the D rationale is unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R0', 'N1', 'D0', 'R1', 'D1']

## M250-S369: REJECT

- claude: validity is invalid
- claude: high flag missing_assumption: The R sentences T1824/T9B3F never say the 24 cm piece is brass, yet the wiring Lb -> Lb + q (with brass alpha) requires it; a steel piece would give 46.81 K at q = 24 cm.
- claude: high flag insufficient_boundary_condition: The base text fixes both far ends against rigid walls with a 1.5 mm gap; adding 24 cm to the brass rod is incompatible with that geometry unless the gap is re-established, and nothing states whether the 0.8 m length and 1.5 mm gap are before or after the extension (51.44 K vs 44.52 K).
- gpt: validity is invalid
- gpt: high flag contradictory_distractor_statement: T1824 and T9B3F add a 24 cm extension within fixed walls whose initial gap is only 1.5 mm, contradicting the stated straight, freely expanding geometry.
- gpt: high flag relevant_variable_removed_from_equation: The authors increase Lb by q while retaining the original gap, although fixed wall separation requires the remaining gap to become gap minus q.
- claude: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag missing_assumption (high): The R sentences T1824/T9B3F never say the 24 cm piece is brass, yet the wiring Lb -> Lb + q (with brass alpha) requires it; a steel piece would give 46.81 K at q = 24 cm.
  - flag insufficient_boundary_condition (high): The base text fixes both far ends against rigid walls with a 1.5 mm gap; adding 24 cm to the brass rod is incompatible with that geometry unless the gap is re-established, and nothing states whether the 0.8 m length and 1.5 mm gap are before or after the extension (51.44 K vs 44.52 K).
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag contradictory_distractor_statement (high): T1824 and T9B3F add a 24 cm extension within fixed walls whose initial gap is only 1.5 mm, contradicting the stated straight, freely expanding geometry.
  - flag relevant_variable_removed_from_equation (high): The authors increase Lb by q while retaining the original gap, although fixed wall separation requires the remaining gap to become gap minus q.
- naturalness: 6 sentences, rewrite ['R1'], pending 0, slightly artificial ['D1', 'N1', 'R0']
  - REWRITE R1 (R): claude: Joining a 24 cm piece onto a rod set between rigid walls with only a 1.5 mm gap is geometrically incoherent with the described setup.

## M250-S370: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'R1', 'D1', 'N1']

