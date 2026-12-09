# M500 phase 4: new structures S401-S680 toward 500 (2026-12-07). This file is binding for every phase-4 worker.

Goal (amendment A3): 500 structures in total, all used in the experiments. 236 are ready. Phase 4 drafts 280 structures in 28 batches
of 10, expecting some to be dropped. Read these files in this order; where they conflict, the later file wins:
1. `/scratch/pabitra/physmon/new_m250_p3/BRIEF_1_base.md`
2. `/scratch/pabitra/physmon/new_m250_p3/BRIEF_2_updates.md`
3. `/scratch/pabitra/physmon/new_m250_p3/RULES_1_5.md` and `RULES_6_8.md`
4. `/scratch/pabitra/physmon/new_m250_p3/BRIEF_3_phase3.md` (lessons A-V)
5. this file.

## Files and gate (these replace the phase-3 names)
* Create ONLY `src/physmon/benchmark/v2/lib_m250p4_<batch>.py`, `src/physmon/benchmark/v2/roles_m250p4_<batch>.py`, and
  `tests/v2/test_m250p4_<batch>.py`. `<batch>` is `b01`..`b28`, as given in your task. The builder already lists them. Do not edit any
  other file. Do not commit, push, or run git commands that change state.
* The best models to copy are the phase-3 modules `lib_m250p3_*.py` / `roles_m250p3_*.py` / `tests/v2/test_m250p3_*.py`, which both
  judges admitted after repair. Read `roles_m250p3_grav.py`, `roles_m250p3_thermostat.py` and one more before writing. Their `notes=`
  fields record what the judges rejected and how it was fixed.
* Gate: `PYTHONNOUSERSITE=1 PYTHONPATH=src ~/.conda/envs/physmon/bin/python scripts/v2/s198_build_m250_exploration.py --round p4 --only S4xx,...
  --out /scratch/pabitra/physmon/new_m250_p4/checks/<batch>_<n>` (use a NEW `<n>` each time). Run it in the FOREGROUND with a long
  timeout (about 30 s per structure). Do not leave background work running when you report. Exit status 1 caused by other batches'
  modules not existing yet is expected. Every one of your structures must be MACHINE_ADMITTED in `admission/<sid>.json`.
* Tests: `PYTHONNOUSERSITE=1 PYTHONPATH=src ~/.conda/envs/physmon/bin/python -m pytest -q tests/v2/test_m250p4_<batch>.py tests/v2/test_m250_n_fill_grammar.py`
  and `~/.conda/envs/physmon/bin/ruff check` on your three files. Both must be clean.

## Difficulty range (required per batch, the user's goal)
In each batch of 10 structures:
* 3 introductory: one or two computed relations, first-year textbook level.
* 3 intermediate: introductory or upper-university, three computed relations.
* 4 upper-university: four or more computed relations, or a closed form beyond first year.
Record the level in `LEVELS`. Every structure has at least 4 instances.

## Lessons from phase-3 panel waves 3-5 (binding, in addition to A-V)
W. **The problem text must contain everything the gold needs, and the question must name exactly what the gold computes after the R
   change.** If R adds a sheet, plate or length, the question asks about the whole thing (for example "the two sheets together", or
   "the whole tube, including any piece joined on"), never "the sheet" alone (S385, S388). A condition that the gold uses but only an
   `Assumption` states is a rejection (S398: the voltmeter-reading convention).
X. **An R that adds to a quantity the base names as a total is a contradiction.** If the base says "a satellite of total mass 1200 kg", an R
   that docks 430 kg more before orbit contradicts it. If the base says only "1200 kg", it is ambiguous whether that is the bus or the
   total (S377, dropped after two repairs). The quantity that R increases must be one the base gives for a NAMED PART: "the bare frame",
   "the cable as made, before any splice" (S372, admitted). Otherwise choose a different R.
Y. **Scene-clause wording.** The marker list rejects "separate", "on its own", "only", "also", "left there", and similar words. An R
   sentence never uses "after". A D sentence never uses a target term (S374: "extension cable" failed because "cable" names the target).
   Fix such failures by rewording, never by weakening a check.
Z. **The pair-0 D action must be purposeful and in proportion.** The blind rater rejected "splicing 490 m of wire onto an aerial lead" and
   "laying 3100 km more fibre between two centres that are already linked". A D action that matches the size of the R value must be what
   one does with that object: lower an instrument on a longer line, lay a line to a SECOND centre, or extend a survey traverse. If no
   object of matching scale exists, choose a smaller R unit or a different structure.

C quantities: only genuine physical cancellations (lesson S); at most 3 famous. K quantities: aim for at least 4 per batch, but only where
the physics itself changes law (lesson I). Write the reason for every absence in `NO_C` / `NO_K`.

## Batch assignments (ids, domain, topics). Stay inside your topics; check overlap against every `lib_*` module
| batch | ids | domain label | topics |
|---|---|---|---|
| b01 | S401-S410 | mechanics | rigid-body rotation, rolling, gyroscopes, moments of inertia, angular impulse |
| b02 | S411-S420 | electromagnetism | magnetostatics, forces on currents, induction, inductance, eddy-current braking |
| b03 | S421-S430 | electromagnetism | electrostatics, conductors, dielectrics, capacitance of real geometries, energy |
| b04 | S431-S440 | circuits | AC circuits, resonance, filters, transformers, power factor |
| b05 | S441-S450 | circuits | transients, networks (Thevenin, bridges), ideal diodes and op-amps, measurement loading |
| b06 | S451-S460 | optics | geometric optics: thick lenses, mirrors, instruments, prisms, fibres, aberration estimates |
| b07 | S461-S470 | optics | wave optics: interference, thin films, diffraction, gratings, polarization, coherence |
| b08 | S471-S480 | thermodynamics | conduction, convection laws, radiation, calorimetry, phase change |
| b09 | S481-S490 | statistical physics | kinetic theory, Maxwell-Boltzmann, Boltzmann factors, mean free path, effusion, diffusion |
| b10 | S491-S500 | statistical physics | entropy and information, two-level systems, blackbody, Bose and Fermi gases, specific heats |
| b11 | S501-S510 | fluids | viscous flow, Poiseuille, Stokes drag, pipes and pumps, open channels |
| b12 | S511-S520 | fluids | hydrostatics, buoyancy, surface tension, capillarity, manometers |
| b13 | S521-S530 | waves | strings, standing waves, wave speed in media, dispersion, group velocity, energy transport |
| b14 | S531-S540 | acoustics | intensity and decibels, Doppler, pipes and resonators, beats, absorption |
| b15 | S541-S550 | quantum mechanics | wells, barriers and tunnelling, harmonic oscillator, uncertainty estimates |
| b16 | S551-S560 | quantum mechanics | angular momentum, spin, hydrogen-like atoms, two-state systems, simple perturbation |
| b17 | S561-S570 | nuclear physics | decay chains, binding energy, fission and fusion energetics, dosimetry, shielding |
| b18 | S571-S580 | particle physics | relativistic kinematics, thresholds, decays, cross-sections and rates, detectors |
| b19 | S581-S590 | atomic physics | spectra, fine structure, Zeeman effect, X-rays, Moseley's law |
| b20 | S591-S600 | solid state | band gaps, semiconductors, carrier densities, Hall effect, conduction |
| b21 | S601-S610 | solid state | elasticity, thermal expansion, lattices and diffraction, phonons, magnetism of materials |
| b22 | S611-S620 | gravitation | orbits and transfers, tides, escape, Kepler's laws, Roche limit |
| b23 | S621-S630 | astrophysics | stellar luminosity, radiation pressure, Eddington limit, hydrostatic stars, Doppler redshift |
| b24 | S631-S640 | special relativity | time dilation, length contraction, relativistic Doppler, energy-momentum, collisions |
| b25 | S641-S650 | mechanics | oscillations, damping, driven and coupled oscillators, pendulums of real shape |
| b26 | S651-S660 | modern physics | photoelectric effect, Compton scattering, de Broglie, pair production, medical physics |
| b27 | S661-S670 | atomic physics | lasers, optical pumping, atom traps, quantum optics at textbook level |
| b28 | S671-S680 | thermodynamics | engines and refrigerators, real cycles, composite walls, humidity, heat exchangers |

## Lessons from the wave-6 panel (2026-12-08; 11 of 33 rejected). Binding
AA. **Never write "as made, before any extension" (or "as fitted, before any further resistor", "as wound, before any extra turns",
    "before any further charge", and so on).** It caused 8 rejections. If the base gives a length "as made, before any extension" and
    the pair-1 D says the object "had been lengthened on an earlier occasion only", nothing fixes whether that earlier extension is
    still there, so the D is not provably irrelevant. GPT flags `insufficient_boundary_condition` and `hidden_coupling`.
    Instead, state the value AS IT IS AT THE START OF THE PRESENT RUN: "At the start of the run, the winding is 60 cm long." or "When
    the experiment begins, the probe carries a charge of 20 nC." The R sentence is then a change made during the run, before the asked
    moment, and has one reading. The D sentence describes an earlier run, which cannot change the value stated for the start of this
    run. Pair-1 D: "For an earlier run only, <object> had been <changed> by <v>." Re-read every base against every R and D sentence.
BB. **The pair-0 action must be part of the routine of the measurement, at the bench, and done for a reason a reader sees at once.**
    The rater rejected actions on instruments that are boxed away or far off (charging a boxed electrometer, Faraday pail or
    electroscope; raising a boxed photomultiplier's voltage), and idle fiddling (pulling tape out of a tape measure, unfolding a
    folding rule, lowering a barometer or thermometer on a cord, tying cord onto a plumb line, winding out a microscope's travel).
    Good examples: a camera that films the run is moved back by v; a reference sample on the same bench gets the same treatment by v;
    a separate calibration circuit, explicitly not connected, gets the same component change by v. Keep lesson T (screened or
    non-conducting near fields).
CC. **Check every C and K claim with numbers before writing it.** S401's C claimed "q + I/R^2 = q" when I = qR^2 gives 2q. Friction
    K quantities must say that the static and kinetic coefficients are equal, or must not use a kinetic law at all. A word in the
    base that R contradicts ("bare" dumbbell, then plates added) is a rejection. Say "with no plates on it at the start of the run".
    Suspension geometry must be stated: vertical, parallel wires. A point-like probe must be stated as small and its own polarisation
    negligible. Claim labels must name the material of the sentence they describe.
DD. Pair-1 D sentences about building or lengthening an apparatus were rated "a pointless past event" when the event is odd for that
    object (a temporary 3100 km extension of a space-elevator cable). Choose R and D events that are ordinary for the object: adding
    a load, adding turns, adding a resistor, adding a layer, joining on a length of pipe or cable.

## Lessons from the wave-7 panel (2026-12-08; 13 of 39 rejected). Binding; EE replaces the wording advice in AA
EE. **"At the start of the run" is read as the moment of the measured event (release, strike, pull), so an R change made "before the
    pipe is released" then contradicts the stated start value** (S401, S402, S406, S407, S409, S410; S429 likewise with "joined to
    nothing and the charges stay on them" against an R that adds charge). Tie the base value to a moment that is clearly BEFORE the R
    change and clearly AFTER any earlier-run change, and put R explicitly inside that span:
    - Base: "When today's session begins, the ramp is 6 m long." / "When today's session begins, nothing else is fixed to the flywheel."
    - R: "During the session, before the pipe is released, 3.7 m more of the same ramp is built on at its lower end."
    - Pair-1 D: "On an earlier day, for one run, the ramp had been lengthened at its foot by 3.7 m." (an earlier day lies before the
      session start, so the stated start value already includes whatever it left behind).
    - Keep the question naming the whole thing after R (W). Remove every base word that R contradicts ("joined to nothing",
      "stays", "bare", "empty" without the session anchor). Keep R and R-twin sentences in the same tense.
FF. **State every assumption the gold uses in the problem text, not only in `Assumption`s** (S419: the rod at rest with vertical
    wires just before the pulse; S434: steady state, measured after transients have died away; S436: a sinusoidal source; S440: a
    sinusoidal motor current, so power factor equals displacement factor). Check physical feasibility of every stated geometry with
    numbers (S418: a single close layer of 0.5 mm^2 wire cannot give 3000 turns per metre). Claim labels must name what the sentence
    is about (S421: a microscope displacement is not "a further thickness of plating").

## Lessons from the wave-9 panel (2026-12-08; 6 of 34 not ready)

**GG. The hidden-assumption check is the main remaining cause of rejection.** All four wave-9 rejections were GPT high flags for an
assumption the gold needs but the text does not state: the polarity of a source (so the sign of the answer was not fixed), the medium
outside a fibre and the convention for the launch angle, whether adding a column section raises the part that matters (the head and
lens) while the baseboard stays, and the medium beyond a cover glass. Before gating, read the base problem as a hostile examiner and
list every quantity, medium, sign, reference direction, boundary and "stays put" fact the gold formula uses; each must be in the text.
For an R that adds something, the scene must say how the addition enters (bonded in perfect contact, same material and temperature,
raises which part, and so on).
Pair-0 objects rated artificial in wave 9: painting a notice board mid-session, sewing elastic into a goggle strap mid-session, and
slipping tracing paper into a pad "to add thickness". Use an action a technician would really do mid-session for a reason the scene
shows at once, for example an extension lead to reach a socket, a telescopic stand drawn out so the run sheet can be read, or a further
layer of cling film over a box against dust. Do not reuse an object already used in the same batch.

## Lessons from the wave-10 panel (2026-12-09; 17 of 36 not ready)

**HH. More hidden assumptions, and labels that must fit every sentence.** Wave-10 rejections were again GPT high flags:
- the starting temperature of a calorimeter vessel whose heat capacity enters the gold;
- the thermal resistance of a screwed or bolted joint when a section is added to a fin or rod (say "in perfect thermal contact");
- radiative (not only conductive) end effects of a finite coaxial line;
- a bath temperature stated only "when today's session begins" while the question asks about a later state (say it is held there
  throughout unless reset);
- the sign of a potential energy (the centrifugal potential is −m ω² r²/2);
- a K out-of-regime law that is only asymptotic, or that fails on part of the complement of the predicate (use the exact law and make
  the predicate the exact boundary).
The `quantity_phrase` is shown to the judges as the label of every pair sentence, including the pair-0 D about another object: keep
it generic ("a further thickness", "a further mass") unless the R material is also true of D. A pair-0 D sentence must parallel R0,
differing only in what the value is attached to; do not pad it with construction details to meet the word count.

## Lessons from the wave-11 panel (2026-12-09; 22 of 27 not ready, almost all for naturalness)

**II. The pair-0 event must belong to the scene of the experiment.** In wave 11 the blind rater called 32 of 178 sentences
artificial, nearly all pair-0 D/N sentences, with the same reason each time: an event in a canteen, corridor, tea corner, terrace,
yard or garden "does not belong in this scene", and timing it "before the flow is measured" makes it look planted. Rules from now on:
- Put the pair-0 object **in the same laboratory or workshop, near the apparatus, and tended by the same person as part of running
  the session** (the bench, the stand of a second, unrelated instrument, the note board, the bench lamp, the stock shelf of the lab,
  the cable tray), not in another room, outdoors or in a kitchen. Say in the scene clause why it needs attention today.
- The reason for the action must be a reason the experimenter has during the session (to reach, to read, to hold, to keep the bench
  tidy or safe), not a domestic chore.
- Avoid oddly exact domestic quantities (35 g of sugar, 110 g of plant food): choose objects for which the R unit and size are how
  people normally speak about them (a cable lengthened by a metre, a shelf raised by 5 cm, a stand drawn out by 20 cm).
- Pair-1 events must be things that are really done "for one run" (lesson DD): never a tributary, a building or a fixed installation.
**Also (S486):** every constant the gold uses must be shown with the value actually used: if the text shows 18.02 u, the solver
must use 18.02, not 18.015; and give any unit conversion the gold uses (1 eV = 1.602e-19 J). State heat capacities unambiguously
("the vessel and its stirrer together have a heat capacity of 150 J/K").
