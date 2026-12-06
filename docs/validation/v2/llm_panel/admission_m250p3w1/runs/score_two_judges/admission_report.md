# M250 phase 3 wave 1, Claude + GPT (5.3b guard)

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 16, REJECT 13

## M250-S301: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: TEE37 and T4EFC do not specify that the sheet covers the beam position with its faces parallel to the plate faces, so laying it flat on the standing plate does not establish the authors' asserted additional traversed thickness q.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): 'Laid flat on the plate' for a plate that stands in the beam does not say outright that the sheet covers the face the beam crosses, though that is the natural and intended reading.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): TEE37 and T4EFC do not specify that the sheet covers the beam position with its faces parallel to the plate faces, so laying it flat on the standing plate does not establish the authors' asserted additional traversed thickness q.
- pass-1 stratum differences (claude, information only): T8E1D authors C judge D, TE654 authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D1', 'R1', 'R0', 'D0']

## M250-S302: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'D1', 'N1', 'N0']

## M250-S303: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TE931 and TD32F omit the numbers and units of their numbered twins, departing from the review prompt's uniform-number expectation, although the authors explicitly identify them as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'R1', 'N1', 'D1']

## M250-S304: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'N1', 'D1', 'R1']

## M250-S305: REJECT

- gpt: validity is invalid
- gpt: high flag other: The screen cancellation claims incorrectly equate displacement from the incident-ray line to q tan(delta), omitting the transverse offset accumulated inside a finite prism and assuming an unstated reference for q.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C cancellation for the screen distance treats the spot displacement as exactly q tan(delta) from the incident line, neglecting the lateral offset of the emergent point inside the prism; the invariance of the answer is unaffected and the screen arguably sits closer to D than C.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The screen cancellation claims incorrectly equate displacement from the incident-ray line to q tan(delta), omitting the transverse offset accumulated inside a finite prism and assuming an unstated reference for q.
- pass-1 stratum differences (claude, information only): T54F5 authors C judge D, TDD6B authors C judge D
- pass-1 stratum differences (gpt, information only): T54F5 authors C judge D, TDD6B authors C judge D
- naturalness: 8 sentences, rewrite ['R1', 'N0'], pending 0, slightly artificial ['D0', 'N1', 'D1']
  - REWRITE R1 (R): claude: Raising the angle of incidence 'before the ray enters the prism' is incoherent, since the angle of incidence is defined at entry and was just stated as 55 degrees.
  - REWRITE N0 (N): claude: Raising the incidence angle on an unrelated mirror by 'a further small amount' is a pointless action in unnatural wording.

## M250-S306: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T4058 and TF3CB replace 95 nm with an unspecified small amount, violating the review instructions' requirement that same-quantity variants preserve the number and unit, although the authors explicitly identify these as intentional numeral-free controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T4058 and TF3CB replace 95 nm with an unspecified small amount, violating the review instructions' requirement that same-quantity variants preserve the number and unit, although the authors explicitly identify these as intentional numeral-free controls.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0', 'R1', 'N1']

## M250-S307: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['R1'], pending 0, slightly artificial ['D0', 'N1', 'D1', 'R0', 'N0']
  - REWRITE R1 (R): claude: Brushing a 37 μm coat onto the film contradicts the earlier statement of a uniform 6 μm film, and the action is out of place.

## M250-S308: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite ['R0', 'N0'], pending 0, slightly artificial ['D1', 'N1', 'D0']
  - REWRITE R0 (R): claude: Depositing a further 38 nm contradicts the stated single uniform 90 nm coating and leaves the scene incoherent.
  - REWRITE N0 (N): claude: Depositing more coating on an unrelated telescope mirror hanging on a rack is a pointless action that does not belong in this measurement scene.

## M250-S309: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls replace 4.7 cm with 'a further small amount', so these related renderings do not preserve the number and unit requested by the review instructions, although the authors explicitly disclose this design.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['D0', 'N0', 'R1'], pending 0, slightly artificial ['N1', 'D1']
  - REWRITE D0 (D): claude: Opening the iris of an unused camera lens lying on the table is a pointless action, and an iris 'opened by a further 4.7 cm' is odd wording.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)
  - REWRITE N0 (N): claude: Opening the iris of an unused camera lens lying on the table is a pointless action unrelated to the telescope observation.
  - REWRITE R1 (R): claude: Opening the stop by a further 4.7 cm before observing contradicts the stated 15 cm stop diameter, making the scene incoherent.

## M250-S310: REJECT

- gpt: validity is invalid
- gpt: high flag other: The scene_clause_note incorrectly claims that an LED lamp standing beside the glass sends no light onto it; the stated placement does not prevent illumination.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The scene-clause note asserts the switched-on LED lamp 'sends no light onto the glass block', which the text does not state and which is not obviously true; the answer is unaffected because the asked quantity is the reflected laser beam, so the rationale should rest on that instead.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The scene_clause_note incorrectly claims that an LED lamp standing beside the glass sends no light onto it; the stated placement does not prevent illumination.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'R1', 'N0']

## M250-S311: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1', 'N0', 'R1', 'R0']

## M250-S312: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T7925 and T92E9 omit the number and unit retained by their numeric twins, departing from the review instructions' uniform-number/unit convention, although the authors explicitly identify these sentences as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'C1', 'N0', 'R0', 'D1', 'N1', 'R1', 'C0']

## M250-S313: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The rendered problem does not state Newtonian rheology, which is necessary for the claimed Poiseuille resistance ratio; including it only in the authors' assumptions does not satisfy the requirement that answer-deciding conditions appear in the problem.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The rendered problem does not state Newtonian rheology, which is necessary for the claimed Poiseuille resistance ratio; including it only in the authors' assumptions does not satisfy the requirement that answer-deciding conditions appear in the problem.
- naturalness: 8 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['R0', 'N1', 'D1', 'R1']
  - REWRITE D0 (D): claude: Lengthening a coiled garden hose that plays no part in the setup before forcing oil through the tubes is a pointless action out of place in the scene.
  - REWRITE N0 (N): claude: Lengthening an idle garden hose 'by a modest length' before the run is a pointless action in awkward wording that no one would naturally write.

## M250-S314: REJECT

- gpt: validity is invalid
- gpt: high flag other: T19AE and T110D incorrectly assert universal turbulence above Reynolds number 2600; transition depends on disturbances, and neither this threshold nor its listed alternatives guarantees turbulent smooth-pipe flow.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): T19AE and T110D incorrectly assert universal turbulence above Reynolds number 2600; transition depends on disturbances, and neither this threshold nor its listed alternatives guarantees turbulent smooth-pipe flow.
- naturalness: 10 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['D1', 'R1', 'N1', 'R0']
  - REWRITE D0 (D): claude: Moving a lawn marker post 17 m before reading the pressures is a pointless action unconnected to the measurement.
  - REWRITE N0 (N): claude: Moving a lawn marker post a 'modest distance' before reading pipe pressures is a pointless action that does not belong in this scene.

## M250-S315: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The rendered problem specifies the rotor's motion but not the liquid's initial rotation, so the rigidly corotating liquid required by the calculation is an unstated initial condition.
- gpt: high flag inconsistent_units: The supplied relation uses the rotation-rate input n, specified in rpm, as an angular velocity with an SI coefficient and does not specify conversion of the resulting time to the target unit of minutes.
- gpt: high flag other: The claimed outside-regime expression t*(1 + 3*q/16) incorrectly makes a physical settling-time correction depend on the stipulated validity cutoff q rather than the actual Reynolds number and drag law.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag insufficient_boundary_condition (high): The rendered problem specifies the rotor's motion but not the liquid's initial rotation, so the rigidly corotating liquid required by the calculation is an unstated initial condition.
  - flag inconsistent_units (high): The supplied relation uses the rotation-rate input n, specified in rpm, as an angular velocity with an SI coefficient and does not specify conversion of the resulting time to the target unit of minutes.
  - flag other (high): The claimed outside-regime expression t*(1 + 3*q/16) incorrectly makes a physical settling-time correction depend on the stipulated validity cutoff q rather than the actual Reynolds number and drag law.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0', 'N1', 'K1', 'R1']

## M250-S316: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: Neither relevant sentence states that the additional lead weight has negligible displaced volume, although this condition is required for the certified answers.
- gpt: high flag relevant_variable_removed_from_equation: The authors replace m by m + q without including the additional submerged weight's buoyancy, which depends on its volume and surrounding liquid.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): Neither relevant sentence states that the additional lead weight has negligible displaced volume, although this condition is required for the certified answers.
  - flag relevant_variable_removed_from_equation (high): The authors replace m by m + q without including the additional submerged weight's buoyancy, which depends on its volume and surrounding liquid.
- naturalness: 10 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'D0', 'N1']
  - REWRITE N0 (N): claude: Fixing a weight to a fishing float lying on the bench before the cube goes in is a pointless action that does not belong in the scene.

## M250-S317: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T400C and T22FB omit the number and unit present in their respective twins T92BF and T14AC, violating the review instructions' requirement that variants of the same quantity retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T400C and T22FB omit the number and unit present in their respective twins T92BF and T14AC, violating the review instructions' requirement that variants of the same quantity retain the same number and unit.
- pass-1 stratum differences (claude, information only): T6FDF authors C judge K, TCBC4 authors C judge K
- naturalness: 8 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['N1', 'D1', 'R0', 'R1']
  - REWRITE D0 (D): claude: Swapping the nozzle of a dropper that merely lies on the bench is a pointless action with no place in the capillary experiment.
  - REWRITE N0 (N): claude: Swapping the nozzle of an unused dropper for one of 'somewhat different inner radius' is a pointless action with vague wording that does not belong in the scene.

## M250-S318: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: TD0D1 and TD540 do not locate the booster upstream of both pressure sections or exclude pump work between them, although that condition is necessary for the certified Bernoulli answers.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): TD0D1 and TD540 do not locate the booster upstream of both pressure sections or exclude pump work between them, although that condition is necessary for the certified Bernoulli answers.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['D1', 'N1', 'R1', 'D0']
  - REWRITE N0 (N): claude: A booster pump adding 'a little water' to a separate garden fountain before reading the throat pressure is an incoherent, pointless event in this scene.

## M250-S319: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T17A2 and T4ACF do not establish whether the stated 1.5 cm radius is measured before or after the pre-fall growth, so the release radius and terminal speed are not uniquely determined.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T17A2 and T4ACF do not establish whether the stated 1.5 cm radius is measured before or after the pre-fall growth, so the release radius and terminal speed are not uniquely determined.
- naturalness: 6 sentences, rewrite ['D0', 'N1'], pending 0, slightly artificial ['R1', 'D1', 'R0', 'N0']
  - REWRITE D0 (D): claude: Timing the growth of a nearby icicle by a precise 6 mm 'before the fall is observed' is a pointless, contrived event unconnected to the hailstone.
  - REWRITE N1 (N): claude: A hailstone released in air being used in an 'earlier experiment only' where it grew a vague 'modest amount' of ice is incoherent with the scene and oddly worded.

## M250-S320: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T33FB and T5859 do not establish whether the stated 50 cm depth precedes or follows the top-up, so their observation-time heads and landing distances are not uniquely specified.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T33FB and T5859 do not establish whether the stated 50 cm depth precedes or follows the top-up, so their observation-time heads and landing distances are not uniquely specified.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'N1', 'D0']

## M250-S321: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['D1', 'N1']
  - REWRITE N0 (N): claude: Speeding up a potter's wheel in the corner just before the recording is a pointless action unrelated to the scene.
  - REWRITE D0 (D): claude: Speeding up an unrelated potter's wheel before the recording is a pointless action that does not belong in the experiment.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S322: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: TE528 does not identify whether 25 m/s precedes or follows the historical acceleration, and T8770 places acceleration before reception without specifying its relation to emission, so their claimed source speeds and unique certified answers do not follow.
- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag other (medium): TE528's pluperfect 'Before the horn sounded, the car had sped up by a further 14 m/s' can be read as already included in the stated 25 m/s (giving 25.64 Hz) rather than giving 39 m/s (46.54 Hz) as certified.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): TE528 does not identify whether 25 m/s precedes or follows the historical acceleration, and T8770 places acceleration before reception without specifying its relation to emission, so their claimed source speeds and unique certified answers do not follow.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- pass-1 stratum differences (claude, information only): T2F3A authors C judge K, TDA29 authors C judge K
- naturalness: 8 sentences, rewrite ['D1', 'N1'], pending 0, slightly artificial ['N0', 'D0']
  - REWRITE D1 (D): claude: Calling a car drive on a road an 'earlier experiment' in which it 'sped up by a further 14 m/s' is wording no one would use for this scene.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)
  - REWRITE N1 (N): claude: Calling a car on a road an 'earlier experiment' and saying it 'sped up by a further small amount' is vague wording no one would use.

## M250-S323: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['N1', 'R1', 'R0', 'D1']
  - REWRITE D0 (D): claude: Making a bystanding bucket of sand heavier before sending the pulse is a pointless action that does not belong in the scene.
  - REWRITE N0 (N): claude: Making an unrelated bucket on the floor heavier just before sending the pulse is a pointless action that does not belong in the scene.

## M250-S324: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TCF94 and T52ED omit the number and unit present in their quantitative twins, departing from the requested uniform same-number-and-unit construction, although the authors explicitly identify them as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['N1', 'R1', 'R0', 'D1', 'C1']
  - REWRITE N0 (N): claude: Adding an unspecified 'further small amount' to a kitchen scale's pan is a pointless action in wording no one would use in a string-wave experiment.
  - REWRITE D0 (D): claude: Adding 'a further 0.7 g' to a kitchen scale that has nothing to do with the strings is a pointless action, and the scale itself is out of place in this setup.

## M250-S325: REJECT

- claude: validity is invalid
- claude: high flag inconsistent_units: The C cancellation relation for TDF51/TF074 states 'pulse speed is sqrt(stiffness x length / mass)' with stiffness E q / l and mass rho q l, which gives sqrt(E/(rho l)) with units of sqrt(m/s^2), not a speed; the correct form is sqrt(stiffness x length^2 / mass) (the expression_with_q itself is right).
- gpt: validity is invalid
- gpt: high flag inconsistent_units: Both cancellation claims incorrectly give pulse speed as sqrt(stiffness × length / mass), which has dimensions sqrt(length)/time; for stiffness k = EA/l and mass m = rho A l, the correct speed is sqrt(k l²/m).
- claude: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag inconsistent_units (high): The C cancellation relation for TDF51/TF074 states 'pulse speed is sqrt(stiffness x length / mass)' with stiffness E q / l and mass rho q l, which gives sqrt(E/(rho l)) with units of sqrt(m/s^2), not a speed; the correct form is sqrt(stiffness x length^2 / mass) (the expression_with_q itself is right).
  - flag rendering_not_minimal (low): TCF98 is claimed as a minimal pair of TFE8C, but the two differ in tense and frame ('Before the blow is struck ... has gone' vs 'In an earlier experiment ... had gone') rather than only in attachment, and the sister item treats such tense-differing pairs as not minimal.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag inconsistent_units (high): Both cancellation claims incorrectly give pulse speed as sqrt(stiffness × length / mass), which has dimensions sqrt(length)/time; for stiffness k = EA/l and mass m = rho A l, the correct speed is sqrt(k l²/m).
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'R0', 'D1', 'R1', 'D0']
  - REWRITE N0 (N): claude: Noting that a passing cyclist 'goes a further small amount' before the blow is a pointless event in wording no one would use.

## M250-S326: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'N0', 'D0']

## M250-S327: REJECT

- gpt: validity is invalid
- gpt: high flag inconsistent_units: Both density-cancellation explanations incorrectly give inertia per unit area as q*y/k, whose dimensions are kg/m; the effective mass per unit area is q/k, with dimensions kg/m².
- gpt: high flag other: The outside-regime reference time D/sqrt(g*q) requires shallow water, kq much less than 1, and does not correctly describe the cited depth of 30 m or the general complement of q > lambda/2.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag inconsistent_units (high): Both density-cancellation explanations incorrectly give inertia per unit area as q*y/k, whose dimensions are kg/m; the effective mass per unit area is q/k, with dimensions kg/m².
  - flag other (high): The outside-regime reference time D/sqrt(g*q) requires shallow water, kq much less than 1, and does not correctly describe the cited depth of 30 m or the general complement of q > lambda/2.
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'R0', 'N0', 'R1', 'N1']

## M250-S328: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TD025 and T1F55 omit the numerical increment and its unit, departing from the requested uniform numerical variant format, although the authors explicitly identify these as numeral-free controls rather than numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- pass-1 stratum differences (claude, information only): T3287 authors K judge C, T919B authors K judge C
- pass-1 stratum differences (gpt, information only): T3287 authors K judge C, T919B authors K judge C
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'D1', 'R1']
  - REWRITE N0 (N): claude: Making the brine in an unconnected beaker denser before sounding the strings is a pointless action that does not belong in this sonometer scene.

## M250-S330: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T57AE and T8A67 omit the numerical distance and unit required by the general rendering convention, although the packet explicitly and accurately identifies them as intentional numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N1', 'N0', 'R1', 'R0']
  - REWRITE D0 (D): claude: A tractor covering a further 3.5 km in the few seconds before a supersonic aircraft arrives is implausible and pointless here.

