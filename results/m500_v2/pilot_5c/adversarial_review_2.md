# Pilot 5c: second adversarial review (fresh-context Opus agent, 2026-12-27, read-only)

The main session condensed this record from the agent's report, keeping every finding. The agent's working dumps are in this session's scratchpad (`r2/`).

## Verdict

**Do not freeze yet.**
- Every gold, Q_state, Q_scene and Q_D2 answer was recomputed by hand, and all match.
- Most of the first review's fixes landed: S620 fibres and "no other pull is counted", S629 chamber, S458 refocus, S496 bath and joining, S505 pump names and wash stream, D2 base values with Q_D2, a random compare_ratio, and K values near the boundary.
- Six problems remain. Each is cheap to fix, and each would be copied into all 502 structures.

## Blockers

1. **S475, the D2 liner is geometrically impossible.**
   - Instance 0: the outer radius is 20 mm and the liner is 14.5 mm, so increases of 5.5 mm or more fill the pipe.
   - Instance 1: the outer radius is 15 mm and the liner is 12.5 mm, so every increase fills it.
   - About 251 tier-M and 52 tier-E cells are affected.
   - The domain gate checks only R inputs.
   - Fix: state the bore and wall, choose a feasible D2 range, and bound-check every changed attribute (D2 and scene values included).
2. **S425, the probe cannot reach bodies inside closed earthed enclosures.** About 1,376 D0 cells and 192 N cells are affected. Fix: each enclosure has a small port, shut again at once.
3. **The redo clause is a word-level shortcut.**
   - Redo kinds exist only as R_redone (changes) and D0_scene_redone (stays).
   - A redo clause means "changes" in 69% of cells, against 24% for persist clauses.
   - In six structures, every redo cell is a "changes" cell.
   - Fix: add D0_redone(_past) and D2_redone(_past) with their N twins, and make "redo clause present" a counterbalance feature.

## Major findings

4. **S629, the core temperature has a heat path to the held surface.** A 2,400 K core under a 1,800 K surface radiating 748 W conducts kilowatts. Fix: the core is insulated from the shell and the controller can heat or cool the shell; otherwise replace D2.
5. **S425, the capacitor Q_scene is wrong as physics.** One probe on one plate gives Q + q/2, not Q + q (940 cells). Fix: replace the capacitor with a charged plate or a third sphere, or state equal and opposite changes on the plates.
6. **S620, wording.**
   - "the large spheres resting on the pendulum" (504 cells) is false: they rest on slides fixed to the bench.
   - The D2 still credits the stops' property to the spheres.
   - Fix: "the end stops on the pendulum's slides were each moved … farther from the fibre", and "the large spheres on the pendulum's slides".
7. **Design: Q_scene and Q_D2 are only ever asked about the object or attribute that was changed,** so they never test which object a change belongs to. Fix (no new text): ask Q_scene also on R, D1, D2 and other-object D0 cells, and Q_D2 also on R and D0 cells. That gives a 2×2 of object changed × object asked.
8. **S475, object names.** "Steam pipe" and "hot water tank" appear in 2,668 cells, and the base never mentions them.
9. **S551, D2 r0 is ungrammatical:** "had 1.1 cm added to its depth of rear backing".

## Minor findings

- **S425:**
  - a duplicated "A hollow metal sphere";
  - "far from every other conductor" against two enclosures;
  - a low-pressure hall at 0.25–0.3 atm with a person holding a probe;
  - the K cells never change the answer (to be stated in the paper);
  - R_past anchoring: "Before any session, the sphere carried 2 μC".
- **S458:** a tripod made longer with column sections is odd.
- **S496:** "topped up with water at 300 K".
- **S551:** an aluminium backing instead of wood in vacuum; the A01 "while the oven warms".
- **S606:**
  - in instance 0 the scene and D2 values coincide (260 mm);
  - the "square" detector is no longer square once strips are fitted;
  - "edge-to-edge" needs hyphens;
  - the X-ray isolation needs a shield.
- **S656:** sign can be crossed in instance 0 (largest value 1.3 cm against a 1.5 cm stack).
- **S505:** the C wording "weighed at a density of".
- **N wording:** "a value written down in the log", "a certain value". Fix: "an unrecorded density", and so on.
- **Labels:** 1,934 "stays" cells carry fam = R with class = control (A08, A03, base_reorder). Label fam by the event in the sentence.
- **Tier E:** ambiguous "that is still in place"; "swelled" with no mechanism; mover verbs given/received/took on in 439 cells.
- **Stiff tier-M sentences:**
  - "had 1.1 cm added to its depth of rear backing";
  - "the change lasted right up to and all the way through the measurement".

## First-review findings not fixed

- S620 attribution.
- S425 duplicate introduction and "every other conductor".
- "Redone" wording occurring only in changing kinds.
- S475's new impossibility.
- S656 sign (justified for S496 and S620, where decreases would make the spheres collide with 0.83 cm of clearance).
- The holistic exam sample is about 1.5% of cells; the joins between pieces are certified only by the linter.
