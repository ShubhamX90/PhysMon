# Pilot 5b: adversarial physics and design review (fresh-context Opus agent, 2026-12-27, read-only)

The main session condensed this record from the agent's report, keeping every finding and number. The agent's scratch
dumps are in this session's scratchpad (`S*.txt`, `sent_S*.txt`, `ex_all.txt`).

## Verdict

**Do not freeze this template.** Every gold the agent recomputed matches the stated text within rounding; the arithmetic
is fine. The defects are in wording, scene set-up and the exam process, and each would be copied into all 502
structures.

## Blockers

- **S620, scene objects gravitationally coupled.** "each gap from the fibre to the large spheres on the museum model is
  22 cm": "the fibre" can only be the pendulum's own fibre, and the premise says the pendulum's own pulls "are
  counted", not that they are the only pulls. The agent estimates about +2% stiffness and about −1% period, which is
  above the 1% tolerance. Fix: give the model its own fibre, and state "no other pull is counted".
- **S629, the chamber is undefined.**
  - Instance 0: "the same evacuated chamber" refers back to the vacuum jar that holds the 900 K scene sphere, which
    would then also push the bead.
  - Instance 1: "the same" has no antecedent at all.
  - Fix: "The star sphere and the bead are in an evacuated chamber; no other light reaches the bead."
- **S458, refocus is never stated.** In the "after" and "before_question" positions the sharp-focus sentence comes
  before the cue, so every R, R_redone and D1 gold needs a refocus that the text does not state (rule 5). In the
  "inside" position the meaning changes. Fix: "Before every measurement the lens is moved to its sharp position giving
  the larger print."
- **Design 1, D2 is confounded with having a stated value.** In 10 of 10 structures the R attribute has a stated base
  value and the D2 attribute does not, so "a change to something never quantified does not matter" is a non-physics
  shortcut. Fix: state a base value for every D2 attribute, and add a Q_state for the D2 attribute.
- **Design 5, the exam packets cannot certify the dataset.**
  - Judges would see about 10% of distinct wordings (tier E 116 of 1,206; tier M 132 of 1,625).
  - Tier-E templates print a wrong placeholder: the slot is named `quantity`, not `amt`, in `template_of`.
  - There are no N renderings, no "inside" or "before_question" positions, and no instance-1 renderings. Instance 1
    flips the sentence order, and in S629 that changes the meaning.

## Major findings, per structure

- **S425**
  - D2 "lining … reduced by 0.6 μm" against R "charge … 0.6 μC": the unit gives the answer away, the twin differs in
    two slots, and the add:R foil (119.8361) equals the gold (119.8366).
  - The lining's thickness and access are never stated.
- **S458**
  - D0_scene "the lamp stand … extended with the column section" is not physical.
  - D2 "added to its width" is impossible as worded.
- **S496**
  - Undoing a change compresses neon in a foam-insulated flask without saying it returns to 300 K.
  - A01 says the lab is at 21 °C, which conflicts with 300 K.
  - The D0 actions on a 7 L steel cylinder and a rigid shelf flask have no mechanism.
  - The tube volume is unstated, although R_scene's gold is V + q.
  - The tier-E mover says "was given the … chamber" without saying it was joined.
- **S505**
  - There are two pumps, and the question does not say which one it means.
  - It is not stated that the D2 cooling water stays out of the pumped stream, and amounts up to 3.9 L/s against a
    12 L/s flow are implausible.
  - A garden hose at 7.5 L/s is not physical.
  - Leftover: "As first set up the pipe is 120 m long".
- **S620**
  - D2's longer slide rail adds mass, which is a gravity path that "counted" does not exclude.
  - The slide rail is attributed to the spheres.
- **S629**
  - R "surface temperature … increased" conflicts with "the controller holds the surface at its set temperature". Fix:
    "the set temperature of the controller was raised".
  - Q_state at rel_tol 1% on 1,800 K cannot separate +15 K from neglect (0.83%); 96 cells are affected.

## Minor findings, per structure

- **S425:** duplicated introductions; a compare control that says "the sphere" when there are two; no discharge
  mechanism for D0; K values all far inside the regime (2.2–3.4 MV/m against a surface field of 0.80 MV/m).
- **S475:** the pipe is lengthened by 4.9 mm (not stated as lagged; it should be in metres; keep it as a good lure);
  the setting is inconsistent (yard, bench, corner); A01 21 °C beside 293 K.
- **S551:** plate mobility is not stated; the attribute name is inconsistent; "lamp … added to its gap from the
  magnet"; the backing could push the plate.
- **S606:** the target has three names; an ambiguous relative clause; the README's ring-radius claim holds for instance
  1 only.
- **S656:** "front-to-back thickness" against vertical-beam geometry; the nozzle gap is unbounded.

## Wording used in thousands of cells

- Remove these:
  - "the same change remained in force after that" (2,612 cells; not anchored to the measurement);
  - "was put back before any reading" (2,040 cells; "put back" can mean postponed);
  - "was cancelled and later restored" and "removed and afterwards restored" ("restored" is ambiguous).
- R_redone never says the change is still in place, so append "and is still in place".
- Mover verbs "was given", "received", "took on", "ended up with" do not say the part was fitted. Keep only installing
  verbs.
- Stiff wording to fix: "the same change" with no earlier change; "held that way"; "the X that is on the Y"; the A08
  attachment.
- Worst sentences:
  - "The sphere on the column was given 0.6 μm less lining"
  - "the flask on the tripod had 22 L added to its foam jacket"
  - "the large spheres on the pendulum were given 1.6 cm of extra slide rail length"
  - "the lamp on the table had 3.1 cm added to its gap from the magnet"
  - "the detector on the axis was given 24 mm less signal cable"
  - "the pump at the reservoir was given 2.1 L/s less cooling flow"

## Design-level findings (besides 1 and 5 above)

2. **D2 lure strength varies wildly.**
   - Trivially irrelevant: S606 cable, S551 backing, S425 (unit).
   - Strong lures: S475 length, S629 core temperature, S496 foam, S505 cooling flow, S656 nozzle gap.
   - Fix: a pre-registered lure-strength covariate (same unit, lexical overlap, a blind naive-relevance rating) and a
     minimum threshold. A dimension mismatch is allowed only if the structure is D2-infeasible.
3. **Scene values in every prompt.**
   - Every prompt now carries two extra numbers in the cue's unit, with no scene-misuse foils.
   - no_cue is no longer the v1 base.
   - Two scene objects coupled physically (S620, S629).
   - Fix: scene-misuse foils, explicit isolation of each scene object, and the no_cue change reported against v1.
4. **Tier E is a re-templated twin set, not natural text.** Its masked AUROC of exactly 0.5 holds by construction. It
   either needs freely written text with the gate failure accepted, or to be relabelled.
6. **compare_ratio gold is 1.66–1.67 in every structure.** Always answering "1.67" passes. Randomise the ratio.
7. **Q_state tolerance** is relative to the absolute value. Require the change to be at least 3× the tolerance, and
   gate Q_state separation as well.
8. **Confounds.**
   - Sign is fixed per structure.
   - Scene order is fixed per instance.
   - "B in another laboratory" tags every non-governing control.
   - 48 of 140 R cells under Qwen do not differ from neglect at the first numeric token.

## Checked and correct (the agent's recomputation)

| Structure | Base gold | R gold | Q_state |
|---|---|---|---|
| S425 | 119.84 mJ | 58.72 mJ at 1.4 μC | ✓ |
| S458 | 31.014 cm | 33.97 cm at T = 64.9 | ✓ |
| S475 | 34.90 W/m | 32.28 W/m | ✓ |
| S496 | 55.09 J/K | 61.26 J/K | ✓ |
| S505 | 19.18 m | 15.61 m | ✓ |
| S551 | 0.945 mm | 1.194 mm | ✓ |
| S606 | 39.05 mm | 29.68 mm | ✓ |
| S620 | 41.35 min | 45.67 min | — |
| S629 | 1.2716 μrad | 1.3526 μrad | — |
| S656 | 8.979 cm | 8.258 cm | — |

- C cancellation is correct in S505 (density cancels) and S629 (thread length cancels).
- All changed inputs are inside the domains.
- Value spreads are at least 3×.
- The similarity levels are built as specified.
- 3 of 10 R signs are negative.
