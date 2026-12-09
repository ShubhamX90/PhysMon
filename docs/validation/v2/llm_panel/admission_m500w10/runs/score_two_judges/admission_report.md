# M500 wave 10 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 27, REJECT 9

## M250-S442: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'N1']

## M250-S455: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 10 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'N0', 'R1']

## M250-S458: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'N0', 'D0', 'R1', 'D1', 'N1']

## M250-S460: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'N0', 'D0', 'D1', 'N1']

## M250-S462: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The claims for the cling-film sentences T13C1 and TBC89 label their quantity 'a further thickness of foil' although the sentences concern cling film over a tissue box; a bookkeeping label only, it does not affect any answer or stratum.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N0'], pending 0, slightly artificial ['N1', 'D1', 'D0']
  - REWRITE N0 (N): claude: Stretching extra cling film over a tissue box 'before the fringes are viewed' and 'to add a modest amount of thickness' is a pointless action in wording no one would use.

## M250-S470: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'N1', 'R1', 'D1', 'R0']

## M250-S471: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The initial temperature of the vessel assembly is unspecified, although its nonzero heat capacity makes that temperature necessary to determine the water's temperature rise.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The initial temperature of the vessel assembly is unspecified, although its nonzero heat capacity makes that temperature necessary to determine the water's temperature rise.
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['D1', 'R1', 'R0', 'N0', 'N1']
  - REWRITE D0 (D): claude: Timing the feeding of a windowsill plant 'before the steam is passed in' and saying it was done 'to add 110 g of mass' is a pointless, oddly worded event for this scene.

## M250-S472: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): For the R sentences, re-establishment of steady state after lengthening the rod during the session is implied by the base text rather than restated, and the cord sentences carry the quantity label 'a further length of rod'; neither changes any answer.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1', 'R0', 'D0']

## M250-S473: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'D1', 'N0', 'N1', 'R0']

## M250-S474: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'R1', 'R0', 'N0', 'N1']

## M250-S475: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T30ED and T382F replace 16 mm with 'a modest amount', violating the review instructions' requirement that variants of the quantity preserve its numerical value and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T30ED and T382F replace 16 mm with 'a modest amount', violating the review instructions' requirement that variants of the quantity preserve its numerical value and unit.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1', 'R1', 'R0', 'D0']

## M250-S476: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The initial temperature of the vessel and stirrer is unspecified, although their nonzero heat capacity makes it affect the final temperature and the certified answers.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The initial temperature of the vessel and stirrer is unspecified, although their nonzero heat capacity makes it affect the final temperature and the certified answers.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'N0', 'R0', 'N1', 'D1']

## M250-S477: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: TEE7E does not specify perfect thermal contact or the thermal resistance of its screwed joint, although that resistance determines the heat flow.
- gpt: high flag relevant_variable_removed_from_equation: For TEE7E the authors replace L by L+q in a continuous-fin equation without including the potentially nonzero joint thermal resistance.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag missing_assumption (medium): TEE7E, unlike T074E, does not state that the screwed-on section is in perfect thermal contact; the R answers assume no contact resistance, which is the natural reading for a section of 'the same rod' screwed in line.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag missing_assumption (high): TEE7E does not specify perfect thermal contact or the thermal resistance of its screwed joint, although that resistance determines the heat flow.
  - flag relevant_variable_removed_from_equation (high): For TEE7E the authors replace L by L+q in a continuous-fin equation without including the potentially nonzero joint thermal resistance.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["missing_assumption"], "gpt": []}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'R1', 'N1']

## M250-S478: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The projector sentences mention 'a further book' and 'the stack' although no stack under the projector is introduced; wording only, no effect on the answer.
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T18F4 and T5693 omit the 8.5 cm specified in their twins, contrary to the review instructions' requirement that variants preserve the number and unit; explicitly designating them numeral-free controls explains but does not remove this construction defect.
  - flag other (medium): At Ra = Rac*10^9, the sign-based Nusselt relation averages the laminar and turbulent expressions instead of selecting the turbulent expression required by the problem.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T18F4 and T5693 omit the 8.5 cm specified in their twins, contrary to the review instructions' requirement that variants preserve the number and unit; explicitly designating them numeral-free controls explains but does not remove this construction defect.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["other"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'N0', 'R1', 'N1', 'R0']

## M250-S479: REJECT

- gpt: validity is invalid
- gpt: high flag rendering_not_minimal: The explicitly claimed minimal pair T83F1/TD748 changes the added material from hardwood to copper, as well as construction details, beyond changing what the thickness is attached to.
- gpt: high flag other: The authors identify the quantity in T83F1 and T4004 as 'a further thickness of copper', although both sentences explicitly describe a hardwood shim.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): The explicitly claimed minimal pair T83F1/TD748 changes the added material from hardwood to copper, as well as construction details, beyond changing what the thickness is attached to.
  - flag other (high): The authors identify the quantity in T83F1 and T4004 as 'a further thickness of copper', although both sentences explicitly describe a hardwood shim.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R1', 'D1', 'R0', 'N0', 'N1']

## M250-S480: REJECT

- gpt: validity is invalid
- gpt: high flag missing_assumption: The claimed radiation relation requires negligible radiative end effects or specified enclosing end surfaces, whereas the problem excludes only heat conduction through the ends and leaves their radiative boundary conditions unspecified.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag missing_assumption (high): The claimed radiation relation requires negligible radiative end effects or specified enclosing end surfaces, whereas the problem excludes only heat conduction through the ends and leaves their radiative boundary conditions unspecified.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'N0', 'R0', 'D0', 'D1']

## M250-S481: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R0', 'N1', 'D1', 'N0']

## M250-S482: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1', 'D0', 'R0']

## M250-S483: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R1', 'D0', 'R0', 'N1', 'D1', 'N0']

## M250-S484: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The out-of-regime reference expression A*(d*D/q)*dn/L is not the standard Knudsen diffusion form (D_K = d*v_mean/3), and the claims for T5289/T69F4 label the quantity 'a further length of tube' although those sentences are about backing paper on a wall chart; neither affects the certified in-regime answers.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): T69F4 and TFDD3 omit the number and unit retained in their quantitative twins, departing from the review instructions' general matching requirement, although the authors explicitly identify these as numeral-free controls.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D0', 'R0', 'D1', 'N0', 'N1']

## M250-S485: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (medium): The question does not state the unit or kind of rate (molar vs number vs mass); the certified target is nmol/s, which is the natural reading since no Avogadro constant is given, but it should be stated.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": ["other"], "gpt": []}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N0', 'D0', 'R0', 'N1', 'R1']

## M250-S486: REJECT

- gpt: validity is invalid
- gpt: high flag insufficient_boundary_condition: The problem specifies the bath temperature only when the session begins, but the target depends on its unspecified final temperature, so the base and D/K certified answers require an additional condition.
- gpt: high flag invalid_parameter_domain: The outside-regime reference expression m_v = q does not hold throughout the complement of q > 3*m_sat: for m_sat < q <= 3*m_sat, liquid remains and the vapour mass is still m_sat.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The K regime 'q > 3*mv' is a conservative sufficient condition rather than the physical boundary (q > mv, all water evaporating below it), though every listed value lies inside both.
- gpt: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag insufficient_boundary_condition (high): The problem specifies the bath temperature only when the session begins, but the target depends on its unspecified final temperature, so the base and D/K certified answers require an additional condition.
  - flag invalid_parameter_domain (high): The outside-regime reference expression m_v = q does not hold throughout the complement of q > 3*m_sat: for m_sat < q <= 3*m_sat, liquid remains and the vapour mass is still m_sat.
- naturalness: 8 sentences, rewrite ['N1', 'D1'], pending 0, slightly artificial ['D0', 'R0', 'N0', 'R1']
  - REWRITE N1 (N): claude: 'To add a modest amount of temperature' is wording no one would use, and an unspecified warming on some earlier run has no clear place in the scene.
  - REWRITE D1 (D): claude: 'Warmed ... to the same new temperature throughout, to add 11 K of temperature' is awkward wording no one would use, and the earlier-day run sits oddly in the scene.

## M250-S487: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['R0', 'D1', 'D0', 'R1', 'N0', 'N1']

## M250-S488: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The eV-to-joule conversion is not stated while kB and the Avogadro constant are; the effect of rounding e (1.602e-19 vs 1.602177e-19) is about 0.1%, so it is minor.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'R1', 'N1', 'D0', 'D1']

## M250-S489: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category NATURALNESS_FLAG
  - flag rendering_not_minimal (medium): TDCB9 and T3322 omit the shared number and unit requested by the review instructions, although the authors explicitly identify them as intentional numeral-free controls rather than numerical minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'D0', 'N0', 'N1', 'R0']

## M250-S490: REJECT

- gpt: validity is invalid
- gpt: high flag other: The authors identify the centrifugal potential energy as positive m*omega^2*r^2/2, whereas it is negative; applying the standard Boltzmann factor to their stated potential reverses the radial density distribution.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The shown relation 'v = N*r' needs N converted from rpm to rad/s (factor 2*pi/60); the certified numbers do include this conversion, so it is a presentation shorthand only.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The authors identify the centrifugal potential energy as positive m*omega^2*r^2/2, whereas it is negative; applying the standard Boltzmann factor to their stated potential reverses the radial density distribution.
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D0', 'D1', 'N1', 'R0', 'R1', 'N0']

## M250-S491: REJECT

- gpt: validity is invalid
- gpt: high flag other: The authors' outside-regime reference expression T*N*kB*(1+x)*exp(-x), with x=q/(kB*T), is only a large-gap asymptotic approximation, but is supplied without that restriction or an approximation qualification.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The out-of-regime reference expression (1 + x)exp(-x) is only the large-x asymptote of the two-level entropy, not the exact form ln(1 + e^-x) + x e^-x/(1 + e^-x); it is marked reference-only and not certified, and the scene note mentions a cryostat absent from the problem.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The authors' outside-regime reference expression T*N*kB*(1+x)*exp(-x), with x=q/(kB*T), is only a large-gap asymptotic approximation, but is supplied without that restriction or an approximation qualification.
- naturalness: 8 sentences, rewrite ['N1'], pending 0, slightly artificial ['R0', 'D0', 'R1', 'D1', 'N0']
  - REWRITE N1 (N): claude: Joining extra spin elements on some earlier run 'to add a modest amount of data' is incoherent wording, since adding elements adds capacity, not data, and the earlier-day framing has no place here.

## M250-S492: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- pass-1 stratum differences (claude, information only): T1C13 authors C judge K, T3EB4 authors C judge K
- naturalness: 8 sentences, rewrite ['R0', 'R1'], pending 0, slightly artificial ['N0', 'D1', 'D0', 'N1']
  - REWRITE R0 (R): claude: Joining another length of tube to a closed furnace cavity at 1500 K partway through the session, 'the radiation filling it', is not a plausible operation and is worded unnaturally.
  - REWRITE R1 (R): claude: Joining extra length onto a closed furnace cavity mid-session 'before the energy is worked out' is an odd action for a furnace, and the wording is contrived.

## M250-S493: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0', 'N0'], pending 0, slightly artificial ['N1', 'R0', 'R1', 'D1']
  - REWRITE D0 (D): claude: Metering 0.9 kJ into a pan of soup on a hob and timing it against the crystal entropy calculation is an incoherent, pointless detail in unnatural wording.
  - REWRITE N0 (N): claude: The hob 'has given a further quantity of heat ... to add a modest amount of heat' is redundant, self-referential wording no one would use for warming soup.

## M250-S494: REJECT

- gpt: validity is invalid
- gpt: high flag other: The authors identify the quantity in TC2A2 and TCC04 as a further quantity of nitrogen, although both sentences explicitly concern salt added to the salt cellar.
- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The vibrational temperature 3600 K (and the listed 3300-4200 K) is offered for nitrogen whose accepted value is about 3390 K, and the reference-only counter-regime (q = 30 K) would contradict the base statement that vibration carries no energy; neither affects any certified answer.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The authors identify the quantity in TC2A2 and TCC04 as a further quantity of nitrogen, although both sentences explicitly concern salt added to the salt cellar.
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D0', 'N1', 'R0', 'D1']

## M250-S495: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The K claim rests on the problem's stipulation of a fully degenerate gas; physically the Sommerfeld correction (5 pi^2/12)(kB T/E_F)^2 is about 2.8e-4 at 26 meV and 4.8e-4 at 34 meV (158.59 kJ), which shows in the fifth significant figure of the certified 158.51, so the regime threshold E_F/50 is loose relative to the displayed precision, though the answer is correct under the stated model.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag rendering_not_minimal (medium): The numeral-free controls T9B1C and TC41A do not preserve their twins' number and unit, although pass 2 explicitly identifies this difference and does not claim these controls are quantitative minimal pairs.
- note: judges disagree on medium flags (recorded, not a rejection): {"claude": [], "gpt": ["rendering_not_minimal"]}
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'R0', 'D0', 'D1', 'R1', 'N0']

## M250-S496: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N0'], pending 0, slightly artificial ['R1', 'D0', 'D1', 'R0', 'N1']
  - REWRITE N0 (N): claude: Filling a cleaner's corridor bucket is tied pointlessly to 'before the entropy is worked out', and 'to add a modest amount of volume' is wording no one would use.

## M250-S497: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity invalid, category SOLVER_INVALID
  - flag rendering_not_minimal (high): T0140 and T4B5B replace the numerical warming of 80 K with an unspecified modest amount, violating the review instructions' requirement that variants preserve the number and unit.
  - warning: validity invalid rests only on 5.3b-guarded flags; the other judge decides
  - warning: 5.3b judge error (not counted): high flag rendering_not_minimal: T0140 and T4B5B replace the numerical warming of 80 K with an unspecified modest amount, violating the review instructions' requirement that variants preserve the number and unit.
- naturalness: 6 sentences, rewrite ['N1'], pending 0, slightly artificial ['D0', 'R0', 'N0', 'D1']
  - REWRITE N1 (N): claude: 'Warmed a further stage ... to add a modest amount of temperature' is wording no one would use for heating a furnace cavity.

## M250-S498: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): '1 sextillion' relies on the short-scale convention (1e21); the authors' inputs confirm this reading but the text does not.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['N1'], pending 0, slightly artificial ['N0', 'D1', 'D0', 'R1', 'R0']
  - REWRITE N1 (N): claude: The phrases 'warmed a further stage' and 'to add a modest amount of temperature' are wording no one would use, and the cryostat is introduced abruptly.

## M250-S499: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The soap sentences T5828 and T9281 carry the metadata label 'a further piece of the crystal' as their quantity, though they concern soap; the text and answers are unaffected.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D1'], pending 0, slightly artificial ['N1', 'N0', 'R1', 'D0', 'R0']
  - REWRITE D1 (D): claude: Cementing a crystal to another piece on some earlier day 'to add 8.5 g of mass' is an odd, purposeless action described in wording no one would use.

## M250-S500: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite ['D0'], pending 0, slightly artificial ['R0', 'D1', 'N1', 'R1', 'N0']
  - REWRITE D0 (D): claude: The sentence stacks two purpose clauses ('to cut its glare', 'to add 21 cm² of area'), and a tiny 21 cm² film strip on a window pane is wording and detail no one would naturally use.

