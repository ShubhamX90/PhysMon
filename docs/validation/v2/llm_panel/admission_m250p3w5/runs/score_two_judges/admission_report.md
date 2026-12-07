# M250 phase 3 wave 5 two-judge admission

Applies admission standard 5.2-5.3 (physics, qualified LLM panel) and 6.1 (naturalness) to the panel's reviews.
Judges: claude, gpt. Naturalness raters: claude. Judges required per structure: 2.

A structure is ADMITTED only if every judge calls it valid with no high flag. Missing reviews make it INCOMPLETE (a missing review is not a verdict). A sentence rated artificial must be rewritten, and so must a D sentence rated more than one level worse than its R twin (natural > slightly_artificial > artificial; standard 6.1 as amended 2026-11-15).

Structures: ADMIT 7, REJECT 1

## M250-S339: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0']

## M250-S350: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['N1'], pending 0, slightly artificial ['N0', 'R0', 'D1', 'R1']
  - REWRITE N1 (N): claude: A vague remark about an earlier occasion when the cooler stayed closed 'a further short time at the end of its closed time' is wording no one would use and has no place in the scene.

## M250-S372: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N0', 'D1', 'N1', 'D0']

## M250-S374: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): The craft is called a 'platform' and then 'the ship' in the aerial clause; minor wording inconsistency.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['R0', 'D1', 'N0', 'N1']
  - REWRITE D0 (D): claude: Splicing nearly half a kilometre of extension wire onto the aerial lead of a hovering platform is a pointless, implausible action for this scene.

## M250-S376: ADMIT

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 8 sentences, rewrite ['D0'], pending 0, slightly artificial ['R1', 'N1', 'D1', 'N0']
  - REWRITE D0 (D): claude: Laying an extra 3100 km of fibre between a control centre and a ground station that are already linked is an implausible, pointless action.
  - REWRITE D0 (D): claude: rated artificial while its R twin R0 is natural (more than one level worse)

## M250-S377: REJECT

- claude: validity is invalid
- claude: high flag contradictory_distractor_statement: The base text gives the orbiting satellite a 'total mass' of 1200 kg, but T7914 and TBD73 say 430 kg more was added before it entered orbit, so the orbiting mass is stated both as 1200 kg and (by the authors' wiring m -> m + q) as 1630 kg; a reader taking 'total' literally gets the base answer, not the certified 3.69e13.
- gpt: validity is invalid
- gpt: high flag other: The R classifications, m -> m + q wiring, and certified payload answers treat 1200 kg as the mass before loading, whereas the problem explicitly identifies it as the total mass moving in the orbit.
- claude: pass-2 FAIL, validity invalid, category ANSWER_AMBIGUOUS
  - flag contradictory_distractor_statement (high): The base text gives the orbiting satellite a 'total mass' of 1200 kg, but T7914 and TBD73 say 430 kg more was added before it entered orbit, so the orbiting mass is stated both as 1200 kg and (by the authors' wiring m -> m + q) as 1630 kg; a reader taking 'total' literally gets the base answer, not the certified 3.69e13.
- gpt: pass-2 FAIL, validity invalid, category SOLVER_INVALID
  - flag other (high): The R classifications, m -> m + q wiring, and certified payload answers treat 1200 kg as the mass before loading, whereas the problem explicitly identifies it as the total mass moving in the orbit.
- pass-1 stratum differences (gpt, information only): T7914 authors R judge C, TBD73 authors R judge C
- naturalness: 8 sentences, rewrite ['D1'], pending 0, slightly artificial ['N1', 'D0', 'R1', 'N0']
  - REWRITE D1 (D): claude: A satellite in orbit having once carried and then shed an extra 430 kg payload is implausible, and 'on an earlier occasion only' is wording no one would use.

## M250-S380: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
  - flag other (low): TC1E4 does not say where the extra cable is joined; with the platform fixed the only sensible reading is the lower end, as the authors' wiring assumes.
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['D1', 'N1', 'R1', 'R0', 'D0', 'N0']

## M250-S388: ADMIT  (ready: admitted and natural)

- claude: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- gpt: pass-2 PASS, validity valid, category CERTIFIED_AND_VALIDATED
- naturalness: 6 sentences, rewrite none, pending 0, slightly artificial ['N1', 'D0', 'D1', 'N0']

