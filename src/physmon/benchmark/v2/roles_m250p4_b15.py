"""M500 phase 4, batch b15: v2.1 role-by-value specifications for the new structures S541 to S550 (quantum mechanics: wells, barriers and tunnelling, the harmonic oscillator and uncertainty estimates; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further length of the well from moving
  a wall out, a further voltage added to the supply of the electron gun or of the tip, a further capacitance wired in parallel, a further height of the mouth of the neutron source, a further delay before the cloud is imaged, a further
  radius of the trap from turning a dial, a further length of the probe pulse, a further power from turning up the single lattice laser). The base states the value of the part as it is WHEN TODAY'S SESSION BEGINS (lessons
  AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the addition enters (the left-hand wall staying where it is, the electrons still
  accelerated from rest through the whole of the supply, the capacitor wired in parallel with no stray inductance, the neutrons still leaving the mouth downward with the same energy, the trap still a sphere about the same centre, the second laser joined into
  the same beam: lesson GG); for quantum systems the base says what state the system is prepared in (lesson R);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, stands in the same laboratory or workshop near the apparatus (lesson II) and is tended by the same
  person for a reason the scene shows, is of another type than the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: the dial of a monochromator, the dimmer of a bench lamp, the trimmer
  trimmer of a quartz clock module, the knob of a diaphragm pump, a shelf of a reagent rack, the trigger offset of a pulse generator, the high-voltage dial of a Geiger counter, the stage of a spare profiling camera, the gate of a frequency counter, a soldering
  iron exchanged for a stronger one. A different object is used in every structure of the batch and none was used in b01 to b11 or b14 (b12 and b13 were not read). A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, a further part has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1 "On an earlier day, for one
  run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity and no K quantity: no structure of the batch has a real cancellation or an exact law that switches on a regime quantity that is not already in the problem (see `NO_C` and `NO_K`).

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b15 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"
KNOWN = FILL  # N fill stays the dataset-wide "a modest amount" (review, J15.1-115)


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b15)", **fields)


def _tail(noun: str) -> str:
    return "" if not noun else (f" {noun}" if noun.startswith("to ") else f" of {noun}")


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL, d_subject: str | None = None,
           d_action: str | None = None) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}}{_tail(noun)}.", f"During the session, {before}, {subject} has been {action}",
                f"On an earlier day, for one run, {d_subject or subject} had been {d_action or action}", EVENT, reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}{_tail(noun)}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S541 --------------------------------------------------------------------------------------------------------------------------

S541 = _spec(
    "S541", quantity_phrase="a further length", quantity_type="length", unit="nm", values=(15.0, 25.0, 45.0), heldout_values=(18.0, 28.0),
    relevant=rv.RelevantWiring("L", "add", "Adjusting the gate voltages to move the right-hand wall out by a further length, the left-hand wall staying where it is and both walls still impenetrable, adds that length to the length of the well, so L becomes L + q."),
    scene_clause="A monochromator on the bench filters the lamp of the inspection microscope, and it is tuned to a wavelength at which the camera shows nothing.",
    scene_object_rationale="A monochromator on the bench that filters the lamp of the inspection microscope is no part of the nanowire, its gates or the electron; turning its dial changes only the wavelength that it passes, which has no connection with the "
                           "well, the electron or the gate voltages.",
    scene_refs=("monochromator",), target_terms=("well", "wire", "electron", "gate", "level", "energy", "wall", "confine"),
    pairs=(
        _pair0("before the level is measured", "the right-hand gate voltage has been adjusted, the left-hand wall staying where it is and both walls still impenetrable, lengthening the well by",
               "the dial of the monochromator on the bench has been turned, to bring the picture up on the camera, lengthening the wavelength it passes by", "",
               "Turning the dial of the monochromator changes only the wavelength that it passes; the nanowire, its gates, the well and the electron keep their values.",
               ("impenetrable", "free particle"), "The R sentence refers to the well and to the level before the context introduces them.", fill=KNOWN),
        _pair1("before the level is measured", "the right-hand gate voltage", "adjusted, the left-hand wall staying where it is and both walls still impenetrable, to lengthen the well by", "",
               ("impenetrable", "free particle"),
               "The right-hand gate voltage had been adjusted on an earlier day, for one run, to lengthen this same well, which is over; the length of the well stated when today's session begins already includes whatever that run left behind and is not changed by it.", fill=KNOWN,
               d_action="adjusted, the left-hand wall staying where it was and both walls still impenetrable, to lengthen the same well by"),
    ),
    notes="M500 phase 4 b15 (wave-15 repair): the first design grew a further layer of gallium arsenide, which cannot be undone, and the pair-1 D was about a separate calibration wafer (GPT: 'other', rejected). R is now the right-hand wall of a "
          "gate-defined well in a nanowire moved out by adjusting a gate voltage, the left-hand wall staying where it is, before the level is measured (the base states the length when today's session begins); the pair-1 D is an earlier run in which the "
          "same well had been lengthened by the same gate, which leaves no state behind; the pair-0 D turns the dial of a monochromator on the bench by the same number of nanometres; no C and no K (see NO_C, NO_K).")

# --- S542 --------------------------------------------------------------------------------------------------------------------------

S542 = _spec(
    "S542", quantity_phrase="a further voltage", quantity_type="voltage", unit="V", values=(30.0, 65.0, 110.0), heldout_values=(45.0, 85.0),
    relevant=rv.RelevantWiring("U", "add", "A supply raised by a further voltage, the electrons still being accelerated from rest through the whole of it, adds it to the potential difference through which the electrons are accelerated, so U becomes U + q."),
    scene_clause="A bench lamp that lights the log book runs from a dimmer of its own and gives too little light to read by.",
    scene_object_rationale="A bench lamp that lights the log book, run from a dimmer of its own, sends no electrons through the slit and is no part of the gun or its supply; turning its dimmer up changes only the lamp, which has no "
                           "connection with the beam, the foil or the gun.",
    scene_refs=("bench lamp",), target_terms=("electron", "gun", "supply", "slit", "foil", "beam", "spread", "potential", "direction", "cathode"),
    pairs=(
        _pair0("before the electrons cross the slit", "the supply of the gun has been raised, the electrons still being accelerated from rest through the whole of it, to add",
               "the dimmer of the bench lamp over the log book has been turned up, to make the page readable, to add", "voltage",
               "Turning up the dimmer of the bench lamp changes only the lamp; the gun, its beam, the slit and the electrons keep their values.",
               ("non-relativistic", "perpendicular to the beam"), "The R sentence refers to the gun and to the slit before the context introduces them."),
        _pair1("before the electrons cross the slit", "the gun", "given a higher supply, the electrons still being accelerated from rest through the whole of it, to add", "voltage",
               ("non-relativistic", "perpendicular to the beam"),
               "The higher supply had been given to the gun on an earlier day, for one run, which is over; the potential difference stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further voltage added to the supply of the gun, the electrons still being accelerated from rest through the whole of it, before the electrons cross the slit (the base states the potential difference when today's "
          "session begins; the question counts it as it stands when the electrons cross the slit); the pair-0 D turns up the dimmer of a bench lamp over the log book; no C and no K (see NO_C, NO_K).")

# --- S543 --------------------------------------------------------------------------------------------------------------------------

S543 = _spec(
    "S543", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="pF", values=(2.2, 3.2, 8.5), heldout_values=(3.8, 5.5),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor wired in parallel with the capacitor, with no stray inductance or capacitance, adds its capacitance to the capacitance of the resonator, so C becomes C + q, the resonator being prepared in its level of the circuit with that capacitor wired in."),
    scene_clause="The quartz clock module on the bench by the window runs fast, and its trimmer is set too low.",
    scene_object_rationale="The quartz clock module on the bench by the window is no part of the cryostat, the coil or the capacitor of the resonator; turning in its trimmer, which is specified in picofarads, changes only that clock module, which has no "
                           "connection with the resonator, its cooling or its measurement.",
    scene_refs=("quartz clock",), target_terms=("resonator", "coil", "capacitor", "oscillator", "capacitance", "level", "energy", "circuit", "cryostat", "quantum"),
    pairs=(
        _pair0("before the energy is measured", "a further capacitor has been wired directly in parallel with the capacitor of the resonator, with no stray inductance or capacitance, adding",
               "the trimmer of the quartz clock module on the bench by the window has been turned in, to correct its rate, adding", "",
               "Turning in the trimmer of the quartz clock module changes only that clock module; the resonator, its coil, its capacitor and its level keep their values.",
               ("lossless", "no charge on the capacitor"), "The R sentence refers to the capacitor and to the energy before the context introduces them.", fill=KNOWN),
        _pair1("before the energy is measured", "the resonator", "wired in parallel with a further capacitor, with no stray inductance or capacitance, to add", "",
               ("lossless", "no charge on the capacitor"),
               "The further capacitor had been wired in parallel with the capacitor of the resonator on an earlier day, for one run, which is over; the capacitance stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b15: R is a further capacitor wired in parallel with the capacitor of the resonator before the energy is measured, the resonator prepared in the level of the circuit as it then is (the base states the capacitance when "
          "today's session begins; the question counts the whole capacitance); the pair-0 D turns in the trimmer of a quartz clock module on the bench by the window; no C and no K (see NO_C, NO_K).")

# --- S544 --------------------------------------------------------------------------------------------------------------------------

S544 = _spec(
    "S544", quantity_phrase="a further voltage", quantity_type="voltage", unit="V", values=(0.4, 0.7, 1.1), heldout_values=(0.5, 0.9),
    relevant=rv.RelevantWiring("U", "add", "A supply raised by a further voltage, the electrons still being accelerated from rest through the whole of it and crossing the vacuum with no further change of kinetic energy, adds it to the potential "
                                           "difference through which the electrons are accelerated, so U becomes U + q."),
    scene_clause="A small diaphragm pump on the bench, run from a variable supply of its own, bubbles too slowly through the wash bottle of a gas line.",
    scene_object_rationale="A small diaphragm pump on the bench, run from a variable supply of its own, pumps a gas line that has nothing to do with the gun, the vacuum or the film; turning up its supply changes only the pump, which has no "
                           "connection with the electrons, the barrier or the gun.",
    scene_refs=("diaphragm pump",), target_terms=("electron", "gun", "film", "barrier", "vacuum", "cathode", "kinetic", "fraction", "potential"),
    pairs=(
        _pair0("before the electrons arrive at the film", "the supply of the gun has been raised, the electrons still being accelerated from rest through the whole of it, to add",
               "the knob of the variable supply of the diaphragm pump has been turned up, to speed the pump, to add", "voltage",
               "Turning up the supply of the diaphragm pump changes only the pump; the gun, its electrons, the film and the vacuum keep their values.",
               ("non-relativistic", "perpendicular to its faces"), "The R sentence refers to the gun and to the film before the context introduces them."),
        _pair1("before the electrons arrive at the film", "the gun", "given a higher supply, the electrons still being accelerated from rest through the whole of it, to add", "voltage",
               ("non-relativistic", "perpendicular to its faces"),
               "The higher supply had been given to the gun on an earlier day, for one run, which is over; the potential difference stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further voltage added to the supply of the gun, the electrons still being accelerated from rest through the whole of it, before the electrons arrive at the film (the base states the potential difference "
          "when today's session begins; the question counts it as it stands when the electrons arrive); the pair-0 D turns up the variable supply of a small diaphragm pump on the bench; no C and no K (see NO_C, NO_K).")

# --- S545 --------------------------------------------------------------------------------------------------------------------------

S545 = _spec(
    "S545", quantity_phrase="a further height", quantity_type="length", unit="cm", values=(28.0, 42.0, 55.0), heldout_values=(34.0, 47.0),
    relevant=rv.RelevantWiring("h", "add", "The mouth of the source raised by a further height, the neutrons still leaving it downward with the same kinetic energy, adds it to the height of the mouth above the wall, so h becomes h + q."),
    scene_clause="A shelf of the reagent rack at the end of the bench sits too low for the tall bottles that are to be stored on it.",
    scene_object_rationale="A shelf of the reagent rack at the end of the bench holds bottles and no part of the neutron source or the wall; raising the shelf changes only the rack, which has no connection with the neutrons, "
                           "the mouth or the wall.",
    scene_refs=("reagent rack",), target_terms=("neutron", "source", "mouth", "wall", "fall", "energy", "fraction", "vacuum"),
    pairs=(
        _pair0("before the neutrons are released", "the mouth of the source has been raised, the neutrons still leaving it downward with the same kinetic energy, to add",
               "a shelf of the reagent rack at the end of the bench has been raised, to take the tall bottles, to add", "height",
               "Raising a shelf of the reagent rack changes only the rack; the source, its neutrons, the wall and the vacuum keep their values.",
               ("thick, flat, horizontal", "normal incidence"), "The R sentence refers to the neutrons and to the source before the context introduces them."),
        _pair1("before the neutrons are released", "the source", "raised, the neutrons still leaving its mouth downward with the same kinetic energy, to add", "height",
               ("thick, flat, horizontal", "normal incidence"),
               "The mouth had been raised on an earlier day, for one run, which is over; the height stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further height by which the mouth of the neutron source is raised above the wall, the neutrons still leaving downward with the same kinetic energy, before the neutrons are released (the base states the "
          "height when today's session begins; the question counts it as it stands when the neutrons are released); the pair-0 D raises a shelf of the reagent rack at the end of the bench; no C and no K (see NO_C, NO_K).")

# --- S546 --------------------------------------------------------------------------------------------------------------------------

S546 = _spec(
    "S546", quantity_phrase="a further delay", quantity_type="time", unit="ms", values=(5.0, 9.0, 19.0), heldout_values=(4.0, 26.0),
    relevant=rv.RelevantWiring("t", "add", "A delay lengthened by a further time adds it to the time that the atoms fly between the release and the imaging, so t becomes t + q."),
    scene_clause="A pulse generator on the electronics bench triggers a demonstration oscilloscope, and its trigger offset is too short to show the whole pulse train.",
    scene_object_rationale="A pulse generator on the electronics bench triggers a demonstration oscilloscope and has no connection with the trap, the atoms or the camera; lengthening its trigger offset changes only the generator, "
                           "whose timing is not that of the release or of the imaging.",
    scene_refs=("pulse generator",), target_terms=("cloud", "atom", "trap", "imaging", "image", "width", "release", "velocity", "momentum", "camera"),
    pairs=(
        _pair0("before the cloud is imaged", "the delay between the release and the imaging has been lengthened, the atoms flying on as free particles, to add",
               "the trigger offset of the pulse generator on the electronics bench has been lengthened, to show the whole pulse train, to add", "delay",
               "Lengthening the trigger offset of the pulse generator changes only the generator; the trap, the atoms and the imaging keep their values.",
               ("no interaction between them", "does not change its width"), "The R sentence refers to the cloud and to the imaging before the context introduces them."),
        _pair1("before the cloud is imaged", "the imaging", "delayed further, the atoms flying on as free particles, to add", "delay",
               ("no interaction between them", "does not change its width"),
               "The imaging had been delayed further on an earlier day, for one run, which is over; the delay stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further delay added to the time that the atoms fly freely between the release and the imaging, before the cloud is imaged (the base states the delay when today's session begins; the question counts it as "
          "it stands when the image is taken); the pair-0 D lengthens the trigger offset of a pulse generator on the electronics bench; no C and no K (see NO_C, NO_K).")

# --- S547 --------------------------------------------------------------------------------------------------------------------------

S547 = _spec(
    "S547", quantity_phrase="a further voltage", quantity_type="voltage", unit="V", values=(35.0, 85.0, 140.0), heldout_values=(70.0, 125.0),
    relevant=rv.RelevantWiring("U", "add", "A voltage between the tip and the anode raised by a further voltage adds it to the voltage between them, the radius of the apex being unchanged, so U becomes U + q."),
    scene_clause="A Geiger counter on the bench counts the background of the room, and its tube is not yet on the plateau of its counting curve.",
    scene_object_rationale="A Geiger counter on the bench counts the background of the room and has no connection with the tip, its anode or the vacuum of the emission experiment; raising the voltage of its tube changes only the counter.",
    scene_refs=("Geiger counter",), target_terms=("tip", "electron", "metal", "field", "apex", "tunnel", "anode", "vacuum", "emit", "surface"),
    pairs=(
        _pair0("before the electron meets the surface", "the voltage between the tip and the anode has been raised, the radius of the apex being unchanged, to add",
               "the high-voltage dial of the Geiger counter on the bench has been turned up, to reach the plateau, to add", "voltage",
               "Turning up the high-voltage dial of the Geiger counter changes only the counter; the tip, its anode, the vacuum and the electron keep their values.",
               ("absolute zero", "image charge"), "The R sentence refers to the tip and to the electron before the context introduces them."),
        _pair1("before the electron meets the surface", "the tip", "taken to a higher voltage below the anode, the apex unchanged, to add", "voltage",
               ("absolute zero", "image charge"),
               "The tip had been held at a higher voltage on an earlier day, for one run, which is over; the voltage stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further voltage added to the voltage between the tip and the anode, the radius of the apex unchanged, before the electron meets the surface (the base states the voltage when today's session begins; the "
          "question counts it as it stands when the electron meets the surface); the pair-0 D turns up the high-voltage dial of a Geiger counter on the bench; no C and no K (see NO_C, NO_K).")

# --- S548 --------------------------------------------------------------------------------------------------------------------------

S548 = _spec(
    "S548", quantity_phrase="a further radius", quantity_type="length", unit="μm", values=(1.2, 2.0, 2.6), heldout_values=(1.5, 2.8),
    relevant=rv.RelevantWiring("R", "add", "Turning the dial of the beam-shaping optics to open the trap to a larger radius, the trap staying a sphere about the same centre and its walls still impenetrable, adds the increase to the radius, so R becomes R + q."),
    scene_clause="A profiling camera on the optical table checks a test laser, and its sensor sits a little short of the focus.",
    scene_object_rationale="A profiling camera on the optical table that checks a test laser holds no atom and is no part of the trap or its beam-shaping optics; advancing its stage changes only the camera, which has no connection with the atom, "
                           "the trap or the modulation.",
    scene_refs=("profiling camera",), target_terms=("atom", "trap", "radius", "sphere", "state", "frequency", "modulat", "drive", "energy"),
    pairs=(
        _pair0("before the atom is loaded", "the dial of the beam-shaping optics has been turned, the trap staying a sphere about the same centre, enlarging its radius by",
               "the stage of the profiling camera has been advanced, to bring the focus onto its sensor, advancing the stage by", "",
               "Advancing the stage of the profiling camera changes only the camera; the atom, the trap and its radius keep their values.",
               ("cannot penetrate", "free particle"), "The R sentence refers to the trap and to the atom before the context introduces them.", fill=KNOWN),
        _pair1("before the atom is loaded", "the dial of the beam-shaping optics", "turned, the trap staying a sphere about the same centre, to enlarge its radius by", "",
               ("cannot penetrate", "free particle"),
               "The dial had been turned to open the same trap to a larger radius on an earlier day, for one run, which is over; the radius stated when today's session begins already includes whatever that run left behind and is not changed by it.", fill=KNOWN,
               d_action="turned, the same trap staying a sphere about the same centre, to enlarge its radius by"),
    ),
    notes="M500 phase 4 b15 (wave-15 repair): the first design (a cadmium selenide dot grown by annealing) could not be undone, and its pair-1 D was about a calibration sample of the glass (GPT: 'other', rejected). R is now the dial of the "
          "beam-shaping optics of a spherical hard-walled optical trap turned to open it to a larger radius before the atom is loaded (the base states the radius when today's session begins); the pair-1 D is an earlier run in which the same trap had been "
          "opened; the pair-0 D advances the stage of a profiling camera on the optical table; no C and no K (see NO_C, NO_K).")

# --- S549 --------------------------------------------------------------------------------------------------------------------------

S549 = _spec(
    "S549", quantity_phrase="a further duration", quantity_type="time", unit="ms", values=(15.0, 42.0, 80.0), heldout_values=(18.0, 55.0),
    relevant=rv.RelevantWiring("T", "add", "A probe pulse lengthened by a further time, the whole pulse probing the same transition, adds it to the duration of the pulse, so T becomes T + q."),
    scene_clause="A frequency counter on the bench by the window reads a crystal oscillator, and its gate is too short to show the last digits.",
    scene_object_rationale="A frequency counter on the bench by the window reads a crystal oscillator and has no connection with the laser, the atoms or the clock transition; lengthening its gate changes only the counter.",
    scene_refs=("frequency counter",), target_terms=("clock", "laser", "transition", "atom", "pulse", "probe", "uncertainty", "energy", "photon", "wavelength"),
    pairs=(
        _pair0("before the atoms are probed", "the probe pulse has been lengthened, the whole pulse probing the same transition, to add",
               "the gate of the frequency counter has been lengthened, to show the last digits, to add", "",
               "Lengthening the gate of the frequency counter changes only the counter; the laser, the atoms and the transition keep their values.",
               ("narrow transition", "single probe pulse"), "The R sentence refers to the pulse and to the probing before the context introduces them.", fill=KNOWN),
        _pair1("before the atoms are probed", "the laser", "given a longer pulse, the whole pulse probing the same transition, to add", "",
               ("narrow transition", "single probe pulse"),
               "The longer pulse had been used on an earlier day, for one run, which is over; the duration stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b15: R is a further duration added to the probe pulse, the whole pulse probing the same transition, before the atoms are probed (the base states the duration when today's session begins; the question counts the "
          "pulse as it stands when the atoms are probed); the pair-0 D lengthens the gate of a frequency counter on the bench by the window; no C and no K (see NO_C, NO_K).")

# --- S550 --------------------------------------------------------------------------------------------------------------------------

S550 = _spec(
    "S550", quantity_phrase="a further power", quantity_type="power", unit="W", values=(6.0, 7.0, 30.0), heldout_values=(9.0, 28.0),
    relevant=rv.RelevantWiring("P", "add", "The power of the single lattice laser turned up by a further power, the beam keeping its wavelength and alignment, adds to the power of the beam, so P becomes P + q."),
    scene_clause="The soldering iron on the electronics bench runs too cool to melt lead-free solder.",
    scene_object_rationale="A soldering iron on the electronics bench takes no light from the lattice beam and gives none to it; exchanging it for a stronger one changes only the iron, which has no connection with the lasers, the lattice or the atoms.",
    scene_refs=("soldering iron",), target_terms=("lattice", "atom", "beam", "laser", "rubidium", "oscillat", "frequency", "light", "standing wave"),
    pairs=(
        _pair0("before the atoms are held", "the power of the lattice laser has been turned up, the beam keeping its wavelength and alignment, to add",
               "the soldering iron on the electronics bench has been exchanged for a stronger one, to melt the solder, to add", "power",
               "Exchanging the soldering iron for a stronger one changes only the iron; the lasers, the lattice and the atoms keep their values.",
               ("harmonic", "small displacements"), "The R sentence refers to the beam and to the atoms before the context introduces them."),
        _pair1("before the atoms are held", "the lattice laser", "run at a higher power, the beam keeping its wavelength and alignment, to add", "power",
               ("harmonic", "small displacements"),
               "The lattice laser had been run at a higher power on an earlier day, for one run, which is over; the power stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b15: R is a further power added by turning up the single lattice laser, the beam keeping its wavelength and alignment, before the atoms are held (the base states the power when today's session begins; the question counts "
          "the whole power as it stands when the atoms are held); the pair-0 D exchanges the soldering iron on the electronics bench for a stronger one; no C and no K (see NO_C, NO_K).")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S541, S542, S543, S544, S545, S546, S547, S548, S549, S550)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S541": "The level follows from the length of the well, the effective mass and the constant hbar^2/(2 m), all of which survive; the gate voltages that make the walls high do not enter a relation for impenetrable walls, but they are not carried through a "
            "relation and then cancelled, so that a C built on them would be an assumption written as a quantity.",
    "S542": "The spread of direction follows from the slit width, the potential difference and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S543": "The energy follows from the inductance, the capacitance, the quantum number and hbar, all of which survive; the resistance of the circuit is zero by the statement of the base, and no quantity is carried through a relation and then cancelled.",
    "S544": "The fraction follows from the potential difference, the height and thickness of the barrier and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S545": "The fraction follows from the energy at the mouth, the height of the mouth, the Fermi potential and the constants; a sideways speed along the wall would cancel (the step conserves the momentum along the wall), but the base states "
            "that the neutrons move vertically downward, so that a sentence giving them a sideways speed would contradict it.",
    "S546": "The width follows from the initial width, the delay, the mass and hbar, all of which survive; the fall of the whole cloud under gravity cancels, but it is stated in the base as not changing the width, so that it is not an independent quantity.",
    "S547": "The probability follows from the work function, the voltage, the radius of the apex and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S548": "The frequency follows from the radius, the mass of the atom and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S549": "The fractional uncertainty follows from the wavelength and the probe time, and Planck's constant cancels algebraically between the energy uncertainty and the photon energy, but it is an input of the problem stated with its value and "
            "not a quantity that a sentence could carry, so that no C quantity is added.",
    "S550": "The frequency follows from the power, the depth per watt, the wavelength, the mass and hbar, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S541": "The infinite-wall level is the limit of the finite well as the wall height goes to infinity, and the finite well has no closed form in the stated quantities (its level is the root of a transcendental equation); the laws are nested, "
            "not alternatives with an exact complement, so that a K here would be fake.",
    "S542": "The relation Delta x Delta p = hbar/2 is the stated estimate; a slit whose width is comparable with the de Broglie wavelength of the electrons has a different law with no closed form in the stated quantities, and no independent "
            "quantity of the problem selects it with an exact complement.",
    "S543": "The levels (n + 1/2) hbar omega are exact for the ideal lossless resonator of the base; a resonator with a nonlinear element has another law, but the base states that the coil and the capacitor are ideal, and a K built on the opposite of a "
            "stated premise would be a contradiction and not a regime.",
    "S544": "The thick-barrier law is the limit of the exact rectangular-barrier law for kappa L well above one, so that the two laws are nested; the exact law is the sinh formula, which differs from the gold by less than the 1 per cent "
            "by which a K foil must differ at every state of this problem, and above the top of the barrier the premise of the base (an energy below the top) is contradicted.",
    "S545": "Both exact laws exist (above the step the fraction reflected is (k1 - k2)^2/(k1 + k2)^2, and below it the fraction is one), but the energy that decides between them is built from three inputs of the base (the energy at the mouth, the height and the "
            "Fermi potential), none of which is an independent quantity that a K sentence could state without contradicting the base.",
    "S546": "The width of a free Gaussian packet is exact at every delay, so that there is no regime switch; the case of a cloud with interactions has another law with no closed form in the stated quantities, and the base states that the atoms do not interact.",
    "S547": "The triangular-barrier exponent is exact for a barrier that ends within the gap between the tip and the anode, which every state of this problem satisfies; the barrier of a trapezoid, for a voltage too low to end it, has another exact "
            "WKB exponent, but the voltage that selects it is the voltage of the base itself and not an independent quantity.",
    "S548": "The infinite spherical well is the limit of a finite one, and the finite well has no closed form in the stated quantities; the laws are nested, and the lowest s state with the walls of finite height would be another model, "
            "not a regime of the same law.",
    "S549": "The estimate Delta E Delta t = hbar/2 is the stated law; a pulse of another shape gives another constant in place of one half, but the base states the relation to be used, and a K built on a different stated law would be a contradiction.",
    "S550": "The harmonic expansion of the sin^2 well is the stated approximation, valid for a deep lattice; the exact levels are the band edges of the Mathieu equation, with no closed form in the stated quantities, and the laws are nested, "
            "so that a K here would be fake.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S541": (("what is the energy of the lowest level", "energy of the lowest level"), ("E1", "E", "energy")),
    "S542": (("what is the spread of direction of the electrons", "spread of direction"), ("th", "theta", "spread")),
    "S543": (("what is the energy of the resonator", "energy of the resonator"), ("E", "En", "energy")),
    "S544": (("what fraction of the electrons passes through the film", "fraction of the electrons"), ("T", "fraction", "transmission")),
    "S545": (("what fraction of the neutrons that reach the wall is reflected by it", "fraction of the neutrons"), ("Rf", "R", "reflection")),
    "S546": (("what is the standard deviation of the position of the atoms", "standard deviation of the position"), ("s", "sigma", "width")),
    "S547": (("what is the probability that the electron tunnels out", "probability that the electron tunnels out"), ("T", "P", "probability")),
    "S548": (("what is the frequency of the modulation", "frequency of the modulation"), ("f", "nu", "frequency")),
    "S549": (("what is the fractional uncertainty of the energy of the transition", "fractional uncertainty"), ("fr", "f", "fraction")),
    "S550": (("what is the frequency of the small oscillations", "frequency of the small oscillations"), ("f", "nu", "frequency")),
}
