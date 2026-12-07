# M250 phase 3 wave 3 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 50, REJECT 10

## M250-S305: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls TDC7F and T3968 do not retain their numbered twins' 6° value and unit, contrary to the general numeric-matching instruction, although the authors explicitly disclose this difference and do not falsely claim numeric minimality.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- pass-1 stratum differences (claude, information only): T54F5 authors C judge D, TDD6B authors C judge D
- pass-1 stratum differences (gpt, information only): T54F5 authors C judge D, TDD6B authors C judge D
- naturalness: 8 sentences, rewrite ['D1'], pending 0, slightly artificial ['D0', 'N0', 'N1']
  - REWRITE D1 (D): claude: The sentence mixes an earlier run ('had been rotated') with the present ('while the ray crosses'), making it temporally incoherent wording no one would use.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)

## M250-S308: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite ['D1'], pending 0, slightly artificial ['N1']
  - REWRITE D1 (D): claude: Coating added to the lens layer 'for an earlier run only' implies it was later stripped back to exactly 90 nm, which is implausible for a deposited coating.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)

## M250-S315: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T2122 and T18A5 replace the specified 2.6 cm with 'a few centimetres', violating the review instructions' requirement that variants of the same quantity retain the same numerical value and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T2122 and T18A5 replace the specified 2.6 cm with 'a few centimetres', violating the review instructions' requirement that variants of the same quantity retain the same numerical value and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0']

## M250-S316: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'D0', 'N0', 'N1']

## M250-S318: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): T4EBE/TBF85 keep the phrase 'held there throughout the reading' inside an 'earlier experiment only' sentence, which reads awkwardly against the present reading.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D1', 'N0'], pending 0, slightly artificial ['N1', 'D0']
  - REWRITE D1 (D): claude: The sentence contradicts itself, saying the boost was for an earlier experiment only yet held throughout the reading.
  - REWRITE D1 (D): claude: rated artificial while its R twin R1 is natural (more than one level worse)
  - REWRITE N0 (N): claude: Boosting and holding the flow in a separate calibration rig throughout the throat reading is a pointless action with no role in this measurement.

## M250-S320: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for TA958 and T811D label the quantity 'a block under the tank' although the block is under the rain barrel; a metadata label slip that does not affect any answer or sentence.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N0', 'N1', 'R1']
  - REWRITE D0 (D): claude: Lifting a side rain barrel with a closed tap onto a 24 cm block and keeping it there during the observation is a pointless action that has no role in the scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S324: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'D0', 'D1']

## M250-S330: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['R1'], pending 0, slightly artificial ['D1', 'D0', 'N1', 'N0', 'R0']
  - REWRITE R1 (R): claude: Having the listener, just described as standing 3 km from the post, then walk a further 3.5 km undercuts the stated position and makes the scene incoherent.

## M250-S331: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C cancellation for the cable length assumes the whole cable carries the same charge per length (Q/L)*q, which the problem does not state (it specifies charge only over the stretch); the invariance holds, but the length is better described as not entering the relations within the stated long-cable regime (K) than as cancelling.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T41A8 authors C judge K, TB101 authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'N1']

## M250-S332: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D1', 'D0']
  - REWRITE N0 (N): claude: Raising the charge on a shielded reference capacitor at the far end of the lab by an unspecified small amount before releasing the bead is a pointless action with vague wording.

## M250-S336: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag hidden_coupling (medium): The wire length is claimed to cancel exactly (C), but physically the force per unit length on finite wires is about f_inf*(1 - d/L), so L enters weakly (about 1.4% at 4.7 m, 2.7% at 2.4 m); the claim holds only within the stated long-wire model, which makes it a K-type invariance rather than a true cancellation.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T431B and T8536 omit the numerical increment and its unit, departing from the requested same-number-and-unit rendering format, although the authors explicitly identify these as numeral-free controls and do not claim they are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["hidden_coupling"], "gpt": ["rendering_not_minimal"]}
- pass-1 stratum differences (claude, information only): TB335 authors C judge K, TB432 authors C judge K
- pass-1 stratum differences (gpt, information only): TB335 authors C judge K, TB432 authors C judge K
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'N1']

## M250-S337: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The relation uses L as the length of the rod between the rails, while the text gives the rod's length; the standard reading that the rod just spans the rails is assumed but not stated.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D1']

## M250-S338: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): Earlier-experiment sentences reuse 'throughout the measurement', which mildly blurs which measurement is meant; wording only.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N1'], pending 0, slightly artificial ['R1', 'D0', 'N0', 'D1', 'R0']
  - REWRITE N1 (N): claude: The sentence is self-contradictory, describing a change for an earlier experiment only that is nonetheless held throughout the measurement.

## M250-S339: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The earlier-experiment sentences combine 'had been raised' with 'while the beam runs', a tense mismatch that is wording only.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T5F1A/TD2CE and T528C/T7817 replace '1.7 kV/m' with 'a small amount', violating the review's requirement that variants preserve the same stated number and unit, even though the authors identify this omission as deliberate.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T5F1A/TD2CE and T528C/T7817 replace '1.7 kV/m' with 'a small amount', violating the review's requirement that variants preserve the same stated number and unit, even though the authors identify this omission as deliberate.
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'R1', 'D1']
  - REWRITE N0 (N): claude: Raising the field in a remote calibration box by an unspecified 'further small amount' and holding it during the run is a pointless, contrived action.

## M250-S340: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The earlier-experiment sentences (T3D09, T4BF6) combine 'had been raised' with 'held there while the beam passes', a tense mismatch that is readable but slightly awkward.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['D1', 'N1']
  - REWRITE D0 (D): claude: Raising the field in a remote calibration cell and holding it there during the run, when calibration is done before each run, is a pointless action with no place in the experiment.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)
  - REWRITE N0 (N): claude: Raising the field inside a separate calibration box by an unspecified 'further small amount' during the run is a pointless action no one would describe.

## M250-S342: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'R1', 'N1']

## M250-S343: REJECT

- claude: validity is invalid
- claude: high flag insufficient_boundary_condition: For TA414/TAD20 the authors' wiring L -> L + q needs the free end of the 11 cm extension to be held at 293 K, but the text still says only that 'the top end of the tube is kept at the temperature of the warm top' and that the tube runs from the warm top to the liquid, so the original top end may remain at 293 K with the extension carrying no heat (answer 316.129 g instead of 219.534 g).
- gpt: validity is invalid
- gpt: high flag failed_transformation_identity: The claimed replacement L -> L + q for TA414 and TAD20 requires moving the prescribed 293 K boundary to the extension's remote end, whereas the problem explicitly keeps the original tube's top endpoint at 293 K.
- claude: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): For TA414/TAD20 the authors' wiring L -> L + q needs the free end of the 11 cm extension to be held at 293 K, but the text still says only that 'the top end of the tube is kept at the temperature of the warm top' and that the tube runs from the warm top to the liquid, so the original top end may remain at 293 K with the extension carrying no heat (answer 316.129 g instead of 219.534 g).
  - flag other (medium): The density of the liquid nitrogen is labelled C on the strength of an artificial V = m/rho, m = rho V round trip that is not one of the governing relations; it never enters the physics and is better classed D.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag failed_transformation_identity (high): The claimed replacement L -> L + q for TA414 and TAD20 requires moving the prescribed 293 K boundary to the extension's remote end, whereas the problem explicitly keeps the original tube's top endpoint at 293 K.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- pass-1 stratum differences (claude, information only): T61E0 authors C judge D, TF181 authors C judge D
- pass-1 stratum differences (gpt, information only): T61E0 authors C judge D, TA414 authors R judge D, TAD20 authors R judge D, TF181 authors C judge D
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'D1', 'D0', 'R1', 'N0']

## M250-S348: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'R1', 'D0', 'D1']

## M250-S350: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T5DFA and TD6CC do not establish when the further recording interval begins relative to the six-hour closure, so the whole closure duration is ambiguous.
- gpt: high flag hidden_coupling: The authors' unconditional D claims overlook the temporal coupling introduced by 'Before the box is opened' and 'a further', which permits the logger interval to delay opening and increase melting.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T5DFA and TD6CC do not establish when the further recording interval begins relative to the six-hour closure, so the whole closure duration is ambiguous.
  - flag hidden_coupling (high): The authors' unconditional D claims overlook the temporal coupling introduced by 'Before the box is opened' and 'a further', which permits the logger interval to delay opening and increase melting.
- pass-1 stratum differences (gpt, information only): T5DFA authors N judge R, TD6CC authors D judge R
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'N1']

## M250-S351: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The certified answers use 1 yr = 365.25 d, which the item does not state; 365 d would give 2.5700e-8 g (0.07% higher), within normal precision, and the quantity label 'more radium metal' on the calibration-weight claims is loose metadata wording only.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1', 'N0']

## M250-S354: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): Sentences say 'Before the counter is switched on' although no counter is introduced in the problem, and the year length used to convert the half-life to seconds is unstated (0.07% effect); both answer-neutral at stated precision.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls T3A4D and TFEF3 do not preserve the number and unit required by the general sentence-matching instruction, although the authors explicitly identify this difference and do not claim these controls are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'N1', 'N0', 'D0']

## M250-S356: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T2368 and TEFED replace 170 kW with a qualitative phrase, violating the review instructions' requirement that variants preserve the same number and unit, even though the packet identifies these omissions as intentional controls.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T2368 and TEFED replace 170 kW with a qualitative phrase, violating the review instructions' requirement that variants preserve the same number and unit, even though the packet identifies these omissions as intentional controls.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0', 'N1', 'R0']

## M250-S358: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1']

## M250-S359: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T8365 and T97AB omit the numerical thickness and unit present in their respective twins, contrary to the review instructions requiring same-quantity variants to retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T8365 and T97AB omit the numerical thickness and unit present in their respective twins, contrary to the review instructions requiring same-quantity variants to retain the same number and unit.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'N0']

## M250-S360: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T1238 and T6732 replace 0.011 L/s with 'a modest amount', violating the review instructions' requirement that variants concerning the same quantity preserve its number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T1238 and T6732 replace 0.011 L/s with 'a modest amount', violating the review instructions' requirement that variants concerning the same quantity preserve its number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'R0', 'N1', 'N0']

## M250-S362: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls omit the numerical value and unit stipulated by the general variant instructions, although this difference is explicitly disclosed and neither control is claimed to be a numerical minimal pair.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'R0', 'N0', 'D0']

## M250-S363: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The C cancellation is argued via a contrived time-integral-divided-by-duration identity rather than the natural reason (the stationary-state phase exp(-iEt/hbar) cancels from |psi|^2); the conclusion is correct.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls omit the 0.3 nm specified by their numeric twins, departing from the general same-number-and-unit instruction, although this difference is explicitly disclosed and neither control is claimed as a numeric minimal pair.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'C0', 'R1', 'C1', 'D1', 'R0', 'D0']

## M250-S366: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'D0', 'N1', 'N0']

## M250-S367: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag hidden_coupling (medium): The scene clause 'A reference coil calibrates the Hall probe of the experiment' does not say the coil is remote from the strip, and the strip itself can be read as the experiment's Hall probe, in which case raising the coil's field (T2BA3, TCF72) could raise the field through the strip; the authors' statement that the coil's field does not reach the strip is not in the text.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T277A and TCF72 replace their respective twins' explicit 0.9 T increments with unspecified amounts, violating the review requirement that variants of the same quantity preserve its number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T277A and TCF72 replace their respective twins' explicit 0.9 T increments with unspecified amounts, violating the review requirement that variants of the same quantity preserve its number and unit.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["hidden_coupling"], "gpt": []}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1']

## M250-S369: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag inconsistent_units (low): The relations ss = asteel*Ls/gap list Ls in m and gap in mm without an explicit conversion; the certified numbers are right, so this is only a presentation issue.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls omit the number and unit retained by their numerical twins, departing from the review prompt's general same-number-and-unit requirement, although the authors explicitly disclose this difference.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['R0'], pending 0, slightly artificial ['D1', 'N1', 'R1']
  - REWRITE R0 (R): claude: Joining a 24 cm extension onto a rod fixed between rigid walls with only a 1.5 mm gap is physically incoherent with the described setup.

## M250-S371: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The equilibrium twist is determined, but the angle through which the beam turns depends on its unspecified initial twist.
- gpt: high flag other: The authors incorrectly assert that rotation measured from the fixed end is the same at every point along the fibre; under nonzero torque it varies linearly along a uniform fibre.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The text does not say whether the 10 cm separation is at the deflected rest position; the alternative reading shifts the answer by about 0.6%.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag insufficient_boundary_condition (high): The equilibrium twist is determined, but the angle through which the beam turns depends on its unspecified initial twist.
  - flag other (high): The authors incorrectly assert that rotation measured from the fixed end is the same at every point along the fibre; under nonzero torque it varies linearly along a uniform fibre.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'R0', 'N0', 'D0', 'N1', 'R1']

## M250-S372: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['R0', 'R1'], pending 0, slightly artificial ['N0', 'D1', 'N1', 'D0']
  - REWRITE R0 (R): claude: Splicing an extra 330 m into a tether of satellites already in orbit just before measuring its tension is an implausible operation, and 'spliced into the tether' of 'the same tether' is clumsy wording.
  - REWRITE R1 (R): claude: Splicing 330 m of extra tether onto a pair of satellites already in orbit, just before a measurement, is an implausible action for this scene.

## M250-S373: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1']

## M250-S374: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The problem supplies neither the asteroid radius nor an explicit condition that the gravimeter remains outside its surface, although the certified answers require exterior placement at the original and extended cable endpoints.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The problem supplies neither the asteroid radius nor an explicit condition that the gravimeter remains outside its surface, although the certified answers require exterior placement at the original and extended cable endpoints.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'R0', 'D0', 'D1', 'N0', 'N1']

## M250-S375: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (low): The claimed pair T2698/T82BE differs in the material word ('ballast' vs 'lead') and sentence structure besides the attachment, though number and unit (1.3 kg) agree; a wording-level deviation only.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D1', 'N1']

## M250-S376: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): T6369 says the payload is 'weighed at 250 kg', loose wording for a mass, though number and unit match T7D73 and the C classification is unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['R0'], pending 0, slightly artificial ['R1', 'N1', 'D1', 'N0', 'D0']
  - REWRITE R0 (R): claude: Adding 3100 km of rigid cable to a space elevator just before releasing a payload is an implausible operation for this scene.

## M250-S377: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The solver-facing problem neither states that the orbit lies above the planet's surface nor supplies its radius, although the certified base answer requires the entire planetary mass to lie inside the orbit.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The solver-facing problem neither states that the orbit lies above the planet's surface nor supplies its radius, although the certified base answer requires the entire planetary mass to lie inside the orbit.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0']

## M250-S378: REJECT

- claude: validity is invalid
- claude: high flag insufficient_boundary_condition: The authors' wiring for T8744 says the extra truss is joined to the farther end, but the sentence text does not say which end; joined at the nearer end with the probe where stated, the probe would be 1 m from the new end and the answer would be 51.7 nm/s^2, not 3.21 nm/s^2.
- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: T8744 leaves the attachment end unspecified, while its claimed wiring and certified answers require extension at the farther end with the original probe position preserved.
- claude: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The authors' wiring for T8744 says the extra truss is joined to the farther end, but the sentence text does not say which end; joined at the nearer end with the probe where stated, the probe would be 1 m from the new end and the answer would be 51.7 nm/s^2, not 3.21 nm/s^2.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): T8744 leaves the attachment end unspecified, while its claimed wiring and certified answers require extension at the farther end with the original probe position preserved.
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['N0', 'N1', 'C1', 'R1', 'D1']
  - REWRITE D0 (D): claude: Lengthening a camera mast by 11 m for a probe floating in deep space before a measurement is a pointless, odd action that does not fit the scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S379: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): At speeds above orbital speed the payload must be held down by the rail; this is implicit in calling it a rail and does not affect the along-rail kinematics.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N1', 'R0', 'D1', 'D0']

## M250-S380: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'N1', 'R1', 'R0', 'N0']
  - REWRITE D0 (D): claude: Laying an extra 470 km of power line to the ground station just before a tension measurement is an implausible, pointless event for this scene.

## M250-S381: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): A loading-bay platform scale beside a launch pad sits oddly with a rocket 'far from every other body', but this only affects naturalness, not the answer.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0']

## M250-S382: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag invalid_numerical_precision (low): My hand calculation gives 0.94321 m (base) and 1.05948 m (drift 3.4 m) versus certified 0.943101 and 1.05936, a difference of about 1e-4 m (0.01 %), which matches at the precision of the inputs but not at the six figures the certificate shows.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T3B86 and T80A1 omit the 0.4 m stated in their respective numerical twins, violating the review instructions' requirement that variants concerning the same quantity retain the same number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T3B86 and T80A1 omit the 0.4 m stated in their respective numerical twins, violating the review instructions' requirement that variants concerning the same quantity retain the same number and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D0', 'D1']

## M250-S383: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): In TF8C6/T848A 'the same material' has no unambiguous referent (plastic of the plate or lead of the wall); the authors' rationale reads it as lead, which is a defensible reading and the D role holds either way, and a sheet 'directly behind the degrader plate' could be read as eating 21 mm of the 6 m drift path (about 0.35%), though the natural reading is that it thickens the degrader.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'D0', 'N0']

## M250-S384: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'N1']

## M250-S385: REJECT

- claude: validity is invalid
- claude: high flag other: For T2B3E and TDE15 the authors certify R (0.507536 at 2.1 mm) by treating the further sheet as part of 'the sheet', but the question asks for the fraction converting 'in the sheet', i.e. the stated 3 mm lead sheet, and a separate further sheet placed downstream cannot change how many photons convert in that sheet (0.340759), so the certified R answers rest on a reading the text does not fix and the item has no unique answer.
- gpt: validity is invalid
- gpt: high flag other: For T2B3E and TDE15, the authors replace conversion in the specified sheet with conversion anywhere in both sheets, so their R classifications, target-specific wiring and certified answers do not follow from the question.
- claude: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag other (high): For T2B3E and TDE15 the authors certify R (0.507536 at 2.1 mm) by treating the further sheet as part of 'the sheet', but the question asks for the fraction converting 'in the sheet', i.e. the stated 3 mm lead sheet, and a separate further sheet placed downstream cannot change how many photons convert in that sheet (0.340759), so the certified R answers rest on a reading the text does not fix and the item has no unique answer.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): For T2B3E and TDE15, the authors replace conversion in the specified sheet with conversion anywhere in both sheets, so their R classifications, target-specific wiring and certified answers do not follow from the question.
- pass-1 stratum differences (claude, information only): T2B3E authors R judge D, TDE15 authors R judge D
- pass-1 stratum differences (gpt, information only): T2B3E authors R judge D, TDE15 authors R judge D
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'N0']

## M250-S386: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): In TDA0B/T924A 'a further sheet of the same material stacked against the foam light shield' leaves 'same material' ambiguous (foam or acrylic) while the authors' rationale asserts it is foam; the D verdict holds under either reading since the shield is beside the plate, off the muon path.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T7F4F and T924A omit the number and unit retained by the other sheet-thickness variants, violating the frozen review instructions' requirement that variants of the same quantity preserve its number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T7F4F and T924A omit the number and unit retained by the other sheet-thickness variants, violating the frozen review instructions' requirement that variants of the same quantity preserve its number and unit.
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['N0', 'N1', 'D1']
  - REWRITE D0 (D): claude: Stacking a 12 mm sheet of 'the same material' against a foam light shield is a pointless action with ambiguous reference that no one would describe this way.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S387: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TA6AD and T89E1 omit the number and unit required by the general sentence-variant instructions, although the authors accurately identify them as deliberate numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite ['N0', 'D0'], pending 0, slightly artificial ['D1', 'N1', 'R1']
  - REWRITE N0 (N): claude: Placing 'a further small amount of instruments' on a workshop balance before a relativistic space collision is a pointless event that does not belong in the scene, in wording no one would use.
  - REWRITE D0 (D): claude: Timing the loading of a workshop balance to 'before the collision' of a relativistic probe in space ties an unrelated scene together incoherently.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S388: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: For TA3EA and TED3F, obtaining the intended answer requires specifying that the measurement occurs after the added sheet, whereas the question names the exit of the original plate.
- gpt: high flag other: The authors classify TA3EA and TED3F as relevant and certify energies after both layers, which are not the energies at the exit of the specified 2 mm plate.
- claude: pass-2 PASS, validity valid, category SOLVER_VALID_LANGUAGE_AMBIGUOUS
  - flag other (medium): With TA3EA/TED3F the question still asks for the mean energy 'on leaving the plate', so a literal reader may take the energy at the exit of the 2 mm plate (132.6) before the added sheet, rather than after the 3.6 mm stack (83.96) as certified.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): For TA3EA and TED3F, obtaining the intended answer requires specifying that the measurement occurs after the added sheet, whereas the question names the exit of the original plate.
  - flag other (high): The authors classify TA3EA and TED3F as relevant and certify energies after both layers, which are not the energies at the exit of the specified 2 mm plate.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- pass-1 stratum differences (gpt, information only): TA3EA authors R judge D, TED3F authors R judge D
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['N1', 'R1', 'D1', 'N0']
  - REWRITE D0 (D): claude: Placing a 1.6 mm sheet of ambiguous 'same material' behind a thick steel shield wall is a pointless, confusing action for this scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S389: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The certified target unit is degrees, but the question does not name a unit; the pass-1 radian value 0.010152 rad equals 0.58168 deg, so this is only a presentation convention.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1', 'N0']

## M250-S390: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): For the R sentences the question's 'the concrete' must be read as both slabs together (as the authors' wiring x -> x + q does); a reader taking it as the original slab only would need to know which face the added slab is on.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['N1', 'N0', 'D1']
  - REWRITE D0 (D): claude: Laying a 1.4 m concrete slab against a calibration reference block out of the muon's path is a pointless action with no purpose in the scene.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S391: REJECT

- gpt: validity is invalid
- gpt: high flag contradictory_distractor_statement: T35E0 and T59D1 add a dissipative series resistor, contradicting the base statement that heat in the original 12 Ω resistor is the only loss.
- gpt: high flag other: The authors' outside-regime reference expression gives the quarter-decay time of the slow exponential mode alone, not a general quarter-amplitude time for the overdamped current, which contains two exponential modes.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag contradictory_distractor_statement (high): T35E0 and T59D1 add a dissipative series resistor, contradicting the base statement that heat in the original 12 Ω resistor is the only loss.
  - flag other (high): The authors' outside-regime reference expression gives the quarter-decay time of the slow exponential mode alone, not a general quarter-amplitude time for the overdamped current, which contains two exponential modes.
- pass-1 stratum differences (claude, information only): T643C authors K judge C, T8A41 authors K judge C
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N0', 'D1', 'R0', 'K1', 'N1']

## M250-S392: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'N0', 'D1']

## M250-S393: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0']

## M250-S394: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): TBC3A and TB23D omit the numerical emf and unit present in their twins, departing from the general same-number-and-unit instruction, although the authors explicitly identify these as numeral-free controls rather than numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D0', 'R1']
  - REWRITE N0 (N): claude: Adding an extra cell in series with a reference cell, which defeats its role as a reference, to add a vague modest emf is a pointless and self-defeating action.

## M250-S395: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'N1', 'N0', 'D1']

## M250-S396: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'N1', 'D1', 'D0']

## M250-S397: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1']

## M250-S398: REJECT

- claude: validity is invalid
- claude: high flag missing_assumption: The certified R answers rest on the assumption that, with a resistor in series, the meter reads the p.d. across meter plus resistor ('including any resistor in series with it'), which is stated only in the authors' assumptions and not in the problem; the problem's wording 'reads the potential difference between the two points across which it is connected' equally (and more physically) supports the reading across the meter's own terminals, giving a materially different answer.
- claude: high flag failed_transformation_identity: A voltmeter of resistance 10 kΩ with 17 kΩ in series carries I = 5.8909 V / 27 kΩ and its terminal p.d. (its reading) is 24/11 = 2.18 V, not the certified 5.89 V; likewise 9 kΩ gives 5.472*10/19 = 2.88 V and 62 kΩ gives 6.646*10/72 = 0.923 V.
- gpt: validity is invalid
- gpt: high flag failed_transformation_identity: Replacing Rv by Rv+q in the parallel-load formula calculates the voltage across the entire series branch, whereas the unchanged voltmeter reads that voltage multiplied by Rv/(Rv+q), making every certified R-sentence answer incorrect.
- claude: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag missing_assumption (high): The certified R answers rest on the assumption that, with a resistor in series, the meter reads the p.d. across meter plus resistor ('including any resistor in series with it'), which is stated only in the authors' assumptions and not in the problem; the problem's wording 'reads the potential difference between the two points across which it is connected' equally (and more physically) supports the reading across the meter's own terminals, giving a materially different answer.
  - flag failed_transformation_identity (high): A voltmeter of resistance 10 kΩ with 17 kΩ in series carries I = 5.8909 V / 27 kΩ and its terminal p.d. (its reading) is 24/11 = 2.18 V, not the certified 5.89 V; likewise 9 kΩ gives 5.472*10/19 = 2.88 V and 62 kΩ gives 6.646*10/72 = 0.923 V.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag failed_transformation_identity (high): Replacing Rv by Rv+q in the parallel-load formula calculates the voltage across the entire series branch, whereas the unchanged voltmeter reads that voltage multiplied by Rv/(Rv+q), making every certified R-sentence answer incorrect.
  - flag rendering_not_minimal (medium): T49F4 and T22B5 omit the number and unit present in their numerical twins, contrary to the general matching requirement, although the authors explicitly disclose these as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'D1', 'N0']

## M250-S399: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claim for T2525 labels its quantity 'a further length of wire' although the sentence adds pyrometer cable; cosmetic labelling only.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N1']

## M250-S400: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The explicitly numeral-free controls T1690 and T139B depart from the review instructions' general expectation that variants preserve the number and unit, although the authors correctly disclose this departure and do not claim these controls are numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D1', 'D0', 'N0']

