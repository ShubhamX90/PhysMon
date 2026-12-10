"""M500 phase 4, batch b16: v2.1 role-by-value specifications for the new structures S551 to S560 (quantum mechanics: angular momentum, spin, hydrogen-like atoms, two-state systems and simple perturbation; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further distance of the detector plate beyond the pole pieces, a further
  detuning of the drive from the transition, a further voltage across the plates, a further distance of the viewing slit from the foil, a further temperature of the gas, a further length of the solenoid, a further power of the laser, a further angle of the second magnet,
  a further current of the coil, a further temperature of the discharge gas). The base states the value of the part as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one
  reading (lessons N, W and X); every R sentence says how the addition enters (the pole pieces staying where they are, the transition frequency and the Rabi frequency staying where they are, the plates staying where they are, the foil staying where it is, the gas coming to
  equilibrium at the new temperature, the same winding carrying the same field, the wavelength and the size of the beam staying the same, the second magnet turned in the same sense, the coil and the ring staying where they are: lesson GG); for quantum systems the base says
  what state the system is prepared in (lesson R);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of
  another type than the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: a pull-down projection screen drawn farther down, the dial of an audio oscillator turned up, the output dial of a variable transformer turned
  up, a lab jack under a small tank raised, a water bath warmed to free a stuck stopper, the telescopic stand of a microphone drawn out, the bulb of an infrared drying lamp exchanged for a stronger one, the book rest of a lectern tilted over, the current dial of a battery charger turned
  up, the heated bed of a plastic-part printer warmed. A different object is used in every structure of the batch and none was used in b01 to b15 (the objects of b12 and b13 were looked up in their scene clauses). A same-object D (pair 1, `same_object_other_event`: "On an earlier
  day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, a further part has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity and no K quantity: no structure of the batch has a real cancellation or an exact law that switches on a regime quantity that is not already in the problem (see `NO_C` and `NO_K`).

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b16 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b16)", **fields)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _pair0_by(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    """A pair-0 pair whose frame ends with the value and the unit (the attachments end with "by")."""

    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _pair1_by(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    """A pair-1 pair whose frame ends with the value and the unit (the action ends with "by")."""

    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


# --- S551 --------------------------------------------------------------------------------------------------------------------------

S551 = _spec(
    "S551", quantity_phrase="a further distance", quantity_type="length", unit="cm", values=(6.0, 7.0, 18.0), heldout_values=(4.0, 20.0),
    relevant=rv.RelevantWiring("D", "add", "The detector plate slid farther out along the beam, staying perpendicular to it with the pole pieces staying where they are, adds its stretch to the distance from the end of the pole pieces to the plate, so D becomes D + q."),
    scene_clause="A pull-down projection screen on the wall beside the bench hangs too short to cover the whole of the slide that is shown on it.",
    scene_object_rationale="A pull-down projection screen on the wall beside the bench holds no atoms and is no part of the magnet or the detector plate; drawing it farther down on its rollers changes only the screen, which has no connection with the beam, "
                           "the pole pieces or the plate on which the atoms land.",
    scene_refs=("projection screen",), target_terms=("atom", "silver", "beam", "magnet", "plate", "pole", "gradient", "detector", "deflect", "spin"),
    pairs=(
        _pair0_by("before the atoms reach the plate", "the detector plate has been slid farther down the beam on its rail, the pole pieces staying where they are, by",
                  "the pull-down projection screen on the wall beside the bench has been drawn farther down on its rollers by",
               "Drawing the projection screen farther down on its rollers changes only the screen; the atoms, the pole pieces and the plate keep their values.",
               ("perpendicular to the beam", "force on an atom"), "The R sentence refers to the plate and to the atoms before the context introduces them."),
        _pair1_by("before the atoms reach the plate", "the plate", "slid out along the beam, staying perpendicular to it, with the pole pieces staying where they are, moving it farther from the pole pieces by",
                  ("perpendicular to the beam", "force on an atom"),
               "The plate had been slid farther out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further distance of the detector plate beyond the pole pieces of the Stern-Gerlach magnet, before the atoms reach the plate (the base states the distance when today's session begins; the question counts the plate as it stands when the atoms arrive); "
          "the pair-0 D draws a pull-down projection screen farther down on its rollers by the amount (wave-16 repair: the amount is attached to what changes); no C and no K (see NO_C, NO_K).")

# --- S552 --------------------------------------------------------------------------------------------------------------------------

S552 = _spec(
    "S552", quantity_phrase="a further frequency", quantity_type="frequency", unit="kHz", values=(3.0, 7.0, 14.0), heldout_values=(5.0, 11.0),
    relevant=rv.RelevantWiring("d", "add", "The drive raised in frequency, with the transition frequency of the atoms and the Rabi frequency staying where they are, adds the rise to the excess of the drive frequency over the transition frequency, so d becomes d + q."),
    scene_clause="A lock-in amplifier on the next bench serves a different experiment, and its reference frequency is set too low for the signal that it is to pick out.",
    scene_object_rationale="A lock-in amplifier on the next bench serves a different experiment and is no part of the drive, the atoms or the pulse generator of this one; raising its reference frequency changes only what that amplifier picks out, which has no connection with the "
                           "frequency of the drive, the transition of the atoms or the pulse.",
    scene_refs=("lock-in amplifier",), target_terms=("atom", "drive", "pulse", "Rabi", "detuning", "probability", "upper level", "transition", "synthesiser"),
    pairs=(
        _pair0_by("before the pulse is applied", "with the Rabi frequency and the atoms' transition frequency unchanged, the synthesiser that sets the drive has been stepped up by",
               "the lock-in amplifier on the next bench, which serves a different experiment, has had its reference frequency raised by",
               "Raising the reference frequency of the lock-in amplifier changes only that amplifier; the drive, the atoms and their transition keep their values.",
               ("rotating-wave", "constant amplitude"), "The R sentence refers to the drive and to the pulse before the context introduces them."),
        _pair1_by("before the pulse is applied", "the drive", "retuned upward, the transition frequency of the atoms and the Rabi frequency staying where they are, its frequency higher by",
                  ("rotating-wave", "constant amplitude"),
               "The drive had been raised in frequency on an earlier day, for one run, which is over; the excess of the drive frequency stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further excess of the drive frequency over the transition frequency, the Rabi frequency and the transition frequency staying where they are, before the pulse is applied (the base states the excess when today's session begins; "
          "the question counts the drive as it stands when the pulse is applied); the pair-0 D raises the reference frequency of a lock-in amplifier on the next bench (wave-16 repair: the amount is attached to what changes, and an audio oscillator has no place in a cold-atom experiment); no C and no K (see NO_C, NO_K).")

# --- S553 --------------------------------------------------------------------------------------------------------------------------

S553 = _spec(
    "S553", quantity_phrase="a further voltage", quantity_type="voltage", unit="V", values=(50.0, 70.0, 170.0), heldout_values=(60.0, 150.0),
    relevant=rv.RelevantWiring("V", "add", "A supply raised by a further voltage across the plates, the plates staying where they are, adds it to the potential difference between the plates, so V becomes V + q."),
    scene_clause="A variable transformer on the side bench feeds a lamp that dries wet glassware, and the lamp glows too dimly.",
    scene_object_rationale="A variable transformer on the side bench feeds a lamp that dries glassware and is no part of the plates, their supply or the atoms between them; turning up its output dial changes only the lamp, which has no connection with the "
                           "field between the plates or the hydrogen.",
    scene_refs=("variable transformer",), target_terms=("hydrogen", "atom", "plate", "field", "level", "component", "Stark", "energy", "gap", "separation"),
    pairs=(
        _pair0("before the atoms pass between the plates", "the voltage across the plates has been stepped up, the plates themselves staying where they are, to add",
               "the dial of the variable transformer on the side bench has been turned up, to brighten the lamp, to add", "voltage",
               "Turning up the output dial of the variable transformer changes only the lamp that it feeds; the plates, their gap and the atoms keep their values.",
               ("fine structure", "uniform"), "The R sentence refers to the plates and to the atoms before the context introduces them."),
        _pair1("before the atoms pass between the plates", "the supply of the plates", "given a higher setting, the plates staying where they are, to add", "voltage",
               ("fine structure", "uniform"),
               "The supply of the plates had been given a higher setting on an earlier day, for one run, which is over; the potential difference stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further voltage across the plates, the plates staying where they are, before the atoms pass between them (the base states the potential difference when today's session begins; the question counts it as it stands when the atoms "
          "are between the plates); the pair-0 D turns up the output dial of a variable transformer that feeds a lamp; no C and no K (see NO_C, NO_K).")

# --- S554 --------------------------------------------------------------------------------------------------------------------------

S554 = _spec(
    "S554", quantity_phrase="a further distance", quantity_type="length", unit="cm", values=(0.6, 1.2, 2.4), heldout_values=(0.9, 1.5),
    relevant=rv.RelevantWiring("d", "add", "The viewing slit moved farther down the beam on its rail, the foil staying where it is, adds the stretch to the distance from the foil to the slit, so d becomes d + q."),
    scene_clause="A lab jack under a small tank on the side bench holds the tank too low for its outlet tube to reach the sink.",
    scene_object_rationale="A lab jack under a small tank on the side bench holds no atoms and is no part of the foil, the beam or the spectrometer; raising it changes only the height of the tank, which has no connection with the foil, "
                           "the viewing slit or the atoms that fly between them.",
    scene_refs=("lab jack",), target_terms=("atom", "proton", "foil", "slit", "beam", "level", "fraction", "hydrogen", "spectrometer", "decay"),
    pairs=(
        _pair0("before the atoms reach the slit", "the viewing slit has been moved farther down the beam on its rail, with the foil staying where it is, to add",
               "the lab jack under the small tank on the side bench has been raised, to bring the outlet to the sink, to add", "distance",
               "Raising the lab jack changes only the height of the small tank; the foil, the slit and the atoms keep their values.",
               ("straight line", "constant speed"), "The R sentence refers to the slit and to the atoms before the context introduces them."),
        _pair1("before the atoms reach the slit", "the slit", "slid downstream along the beam by a further stretch, the foil staying where it is, to add", "distance",
               ("straight line", "constant speed"),
               "The slit had been slid downstream on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further distance of the viewing slit from the foil, the foil staying where it is, before the atoms reach the slit (the base states the distance when today's session begins; the question counts the slit as it stands when the atoms "
          "arrive); the pair-0 D raises a lab jack under a small tank; no C and no K (see NO_C, NO_K).")

# --- S555 --------------------------------------------------------------------------------------------------------------------------

S555 = _spec(
    "S555", quantity_phrase="a further temperature", quantity_type="temperature_change", unit="K", values=(25.0, 45.0, 70.0), heldout_values=(35.0, 60.0),
    relevant=rv.RelevantWiring("T", "add", "A gas warmed by a further temperature, coming to equilibrium at the new temperature, adds the rise to the temperature of the gas, so T becomes T + q."),
    scene_clause="A water bath on the side bench holds a bottle whose glass stopper is stuck, and the water is too cool to free it.",
    scene_object_rationale="A water bath on the side bench warms a bottle and its stopper and is no part of the gas cell or its oven; warming the bath changes only the bath, which has no connection with the gas, its molecules or their levels.",
    scene_refs=("water bath",), target_terms=("gas", "molecule", "rotational", "level", "hydrogen", "deuteride", "ratio", "equilibrium", "oven"),
    pairs=(
        _pair0("before the molecules are counted", "the gas cell thermostat has been turned up, the gas coming to equilibrium at the new temperature, to add",
               "the water bath on the side bench has been warmed, to free the stuck stopper, to add", "temperature",
               "Warming the water bath changes only the bath and the bottle in it; the gas, its molecules and their levels keep their values.",
               ("thermal equilibrium", "rigid rotor"), "The R sentence refers to the gas and to the molecules before the context introduces them."),
        _pair1("before the molecules are counted", "the gas cell", "warmed by a turn of its thermostat, the gas coming to equilibrium at the new temperature, to add", "temperature",
               ("thermal equilibrium", "rigid rotor"),
               "The gas cell had been warmed by a turn of its thermostat on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further temperature of the gas, the gas coming to equilibrium at the new temperature, before the molecules are counted (the base states the temperature when today's session begins; the question counts the gas at the temperature "
          "it has when the molecules are counted); the pair-0 D warms a water bath that holds a bottle with a stuck stopper; no C and no K (see NO_C, NO_K).")

# --- S556 --------------------------------------------------------------------------------------------------------------------------

S556 = _spec(
    "S556", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(6.0, 12.0, 24.0), heldout_values=(9.0, 15.0),
    relevant=rv.RelevantWiring("L", "add", "A further section of the same solenoid winding joined on at the exit end, carrying the same field, adds its length to the part of the path that lies in the field, so L becomes L + q."),
    scene_clause="A microphone on a telescopic stand beside the bench records the observer's spoken notes, and the stand is set too low for the observer's voice to reach it.",
    scene_object_rationale="A microphone on a telescopic stand beside the bench records the observer's voice and is no part of the solenoid, its winding or the beam of neutrons; drawing its stand out changes only the microphone, which has no connection with the "
                           "field, the neutrons or their spins.",
    scene_refs=("telescopic stand",), target_terms=("neutron", "solenoid", "field", "spin", "angle", "winding", "precess", "beam", "path"),
    pairs=(
        _pair0_by("before the neutrons pass through the solenoid", "a further section of the same winding has been joined on at the exit end of the solenoid, carrying the same field, lengthening the solenoid by",
               "the telescopic stand of the microphone beside the bench has been drawn out, to bring the microphone up to the observer's mouth, by",
               "Drawing out the telescopic stand of the microphone changes only the microphone; the solenoid, its field and the neutrons keep their values.",
               ("uniform across the beam", "perpendicular to the field"), "The R sentence refers to the solenoid and to the neutrons before the context introduces them."),
        _pair1("before the neutrons pass through the solenoid", "the solenoid", "lengthened at its exit end by a further section of the same winding, carrying the same field, to add", "length",
               ("uniform across the beam", "perpendicular to the field"),
               "The further section of winding had been joined on to the solenoid on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further length of the same solenoid winding joined on at its exit end, carrying the same field, before the neutrons pass through (the base states the length of path in the field when today's session begins; the question counts the "
          "path as it stands when the neutrons pass through); the pair-0 D draws out the telescopic stand of a microphone (wave-14 repair: bending a gooseneck does not add length); no C and no K (see NO_C, NO_K).")

# --- S557 --------------------------------------------------------------------------------------------------------------------------

S557 = _spec(
    "S557", quantity_phrase="a further power", quantity_type="power", unit="W", values=(60.0, 125.0, 250.0), heldout_values=(75.0, 175.0),
    relevant=rv.RelevantWiring("P", "add", "The laser turned up by a further power, the wavelength and the size of the beam staying the same, adds it to the power of the beam, so P becomes P + q."),
    scene_clause="An infrared lamp on a stand over the side bench dries stained slides, and its bulb is too weak to dry them in time.",
    scene_object_rationale="An infrared lamp on a stand over the side bench dries slides and is no part of the laser, the beam or the plate; exchanging its bulb for a stronger one changes only the lamp, which has no connection with the light of the "
                           "beam, its polarisation or the plate.",
    scene_refs=("infrared lamp",), target_terms=("light", "beam", "plate", "laser", "torque", "photon", "helicity", "wavelength", "polaris"),
    pairs=(
        _pair0("before the light passes through the plate", "the output of the laser has been turned up, the wavelength and the size of the beam staying the same, to add",
               "the bulb of the infrared lamp over the side bench has been exchanged for a stronger one, to dry the slides, to add", "power",
               "Exchanging the bulb of the infrared lamp for a stronger one changes only the lamp; the laser, its beam and the plate keep their values.",
               ("normal incidence", "absorbs none of the light"), "The R sentence refers to the laser and to the plate before the context introduces them."),
        _pair1("before the light passes through the plate", "the laser", "run at a higher output, the wavelength and the size of the beam staying the same, to add", "power",
               ("normal incidence", "absorbs none of the light"),
               "The laser had been run at a higher output on an earlier day, for one run, which is over; the power stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further power of the laser, the wavelength and the beam keeping their values, before the light passes through the plate (the base states the power when today's session begins; the question counts the power as it stands when "
          "the light passes through); the pair-0 D exchanges the bulb of an infrared drying lamp for a stronger one; no C and no K (see NO_C, NO_K).")

# --- S558 --------------------------------------------------------------------------------------------------------------------------

S558 = _spec(
    "S558", quantity_phrase="a further angle", quantity_type="angle", unit="deg", values=(15.0, 35.0, 70.0), heldout_values=(25.0, 50.0),
    relevant=rv.RelevantWiring("th", "add", "The second magnet turned farther about the beam in the same sense adds the angle to the angle between the field axes, so th becomes th + q."),
    scene_clause="A lectern on the bench holds the run sheet, and its book rest is too upright for the sheet to be read from a chair.",
    scene_object_rationale="A lectern on the bench holds the run sheet and is no part of the magnets, the diaphragm or the beam of atoms; tilting its book rest over changes only the lectern, which has no connection with the field axes, "
                           "the spins or the atoms.",
    scene_refs=("lectern",), target_terms=("atom", "magnet", "spin", "beam", "axis", "rate", "diaphragm", "field"),
    pairs=(
        _pair0("before the atoms enter the second magnet", "the second magnet has been turned farther about the beam, in the sense of its turn from the first magnet, to add",
               "the book rest of the lectern on the bench has been tilted farther over, to make the run sheet readable, to add", "angle",
               "Tilting the book rest of the lectern over changes only the lectern; the magnets, the diaphragm and the atoms keep their values.",
               ("perpendicular to the beam", "no atoms are lost"), "The R sentence refers to the second magnet and to the atoms before the context introduces them."),
        _pair1("before the atoms enter the second magnet", "the second magnet", "rotated about the beam by a further stretch, in the sense of its turn from the first magnet, to add", "angle",
               ("perpendicular to the beam", "no atoms are lost"),
               "The second magnet had been rotated farther about the beam on an earlier day, for one run, which is over; the angle stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further angle of the second Stern-Gerlach magnet about the beam, in the same sense, before the atoms pass through it (the base states the angle between the field axes when today's session begins; the question counts the magnet as "
          "it stands when the atoms pass through); the pair-0 D tilts the book rest of a lectern over; no C and no K (see NO_C, NO_K).")

# --- S559 --------------------------------------------------------------------------------------------------------------------------

S559 = _spec(
    "S559", quantity_phrase="a further current", quantity_type="current", unit="mA", values=(150.0, 300.0, 700.0), heldout_values=(200.0, 400.0),
    relevant=rv.RelevantWiring("I", "add", "The coil current raised by a further current, the coil and the ring staying where they are and the field per ampere staying the same, adds it to the current in the coil, so I becomes I + q."),
    scene_clause="A battery charger on the side bench tops up the cell of the emergency lamp, and its charging current is set too low to finish by the end of the session.",
    scene_object_rationale="A battery charger on the side bench tops up the cell of an emergency lamp and is no part of the coil, the ring or their supply; turning its current dial up changes only the charger, which has no connection with the field at the ring, "
                           "its flux or the electron.",
    scene_refs=("battery charger",), target_terms=("electron", "ring", "coil", "flux", "level", "energy", "field", "radius"),
    pairs=(
        _pair0("before the energy is measured", "the current in the coil has been stepped up, the coil and the ring staying where they are, to add",
               "the current dial of the battery charger on the side bench has been turned up, to finish the charge in time, to add", "current",
               "Turning up the current dial of the battery charger changes only the charger and its cell; the coil, the ring and the electron keep their values.",
               ("perpendicular to its plane", "thin circular ring"), "The R sentence refers to the coil and to the energy before the context introduces them."),
        _pair1_by("before the energy is measured", "the coil", "run at a higher current, with the coil and the ring staying where they are, the current raised by",
                  ("perpendicular to its plane", "thin circular ring"),
               "The coil had been given a higher current on an earlier day, for one run, which is over; the current stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further current in the coil, the coil and the ring staying where they are, before the energy is measured (the base states the current when today's session begins; the question counts the current as it stands when the energy is "
          "measured); the pair-0 D turns up the current dial of a battery charger; no C and no K (see NO_C, NO_K).")

# --- S560 --------------------------------------------------------------------------------------------------------------------------

S560 = _spec(
    "S560", quantity_phrase="a further temperature", quantity_type="temperature_change", unit="K", values=(20.0, 45.0, 70.0), heldout_values=(35.0, 50.0),
    relevant=rv.RelevantWiring("T", "add", "A lamp run hotter by a further temperature, the gas staying in thermal equilibrium at the new temperature, adds the rise to the temperature of the gas, so T becomes T + q."),
    scene_clause="The heated bed of a plastic-part printer on the next bench is too cool for the first layer of a print to stick.",
    scene_object_rationale="The heated bed of a plastic-part printer on the next bench holds no hydrogen and is no part of the discharge lamp or its spectrometer; warming the bed changes only the bed, which has no connection with the gas in the lamp, "
                           "its atoms or the light that they give out.",
    scene_refs=("heated bed",), target_terms=("gas", "lamp", "hydrogen", "line", "width", "Balmer", "atom", "Doppler", "wavelength", "discharge"),
    pairs=(
        _pair0("before the line is observed", "the hydrogen gas in the lamp has been warmed, staying in thermal equilibrium at the new temperature, to add",
               "the heated bed of the printer on the next bench has been warmed, to make the first layer stick, to add", "temperature",
               "Warming the heated bed of the printer changes only the bed; the lamp, its gas and its atoms keep their values.",
               ("Maxwell-Boltzmann", "only broadening"), "The R sentence refers to the gas and to the line before the context introduces them."),
        _pair1("before the line is observed", "the lamp", "run hotter, the gas staying in thermal equilibrium at the new temperature, to add", "temperature",
               ("Maxwell-Boltzmann", "only broadening"),
               "The lamp had been run hotter on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b16: R is a further temperature of the hydrogen gas in the lamp, the gas staying in thermal equilibrium, before the line is observed (the base states the temperature when today's session begins; the question counts the gas at the "
          "temperature it has when the line is observed); the pair-0 D warms the heated bed of a plastic-part printer; no C and no K (see NO_C, NO_K).")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S551, S552, S553, S554, S555, S556, S557, S558, S559, S560)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S551": "The displacement follows from the length of the pole pieces, the drift, the gradient, the speed, the mass and the Bohr magneton, all of which survive; the sign of the spin component only decides which of the two spots is meant and the question asks for a "
            "distance, so no quantity is carried through a relation and then cancelled for a physical reason.",
    "S552": "The probability follows from the Rabi frequency, the detuning and the pulse length, all of which survive; the transition frequency cancels from the detuning, but it is not a number of the problem, so that no C sentence could carry it.",
    "S553": "The splitting follows from the voltage, the gap and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S554": "The fraction follows from the accelerating voltage, the distance, the mass, the charge and the transition rate, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S555": "The ratio follows from the temperature, the two masses, the bond length and the constants, all of which survive; the extra degeneracy of the nuclear spins cancels from the ratio, but the base states it as the same for every level and it is not a quantity "
            "that a sentence could carry with a number.",
    "S556": "The angle follows from the wavelength, the field, the length and the constants, all of which survive; the direction of the field against the beam does not enter the precession rate, but it is not a number and would only restate the base.",
    "S557": "The torque follows from the power and the wavelength, both of which survive; the constant hbar cancels between the energy of a photon and its angular momentum, but it is not shown in the problem and no sentence could carry it as a quantity.",
    "S558": "The rate follows from the entering rate and the angle between the axes, both of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S559": "The energy follows from the current, the field per ampere, the radius and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S560": "The width follows from the temperature and the constants, all of which survive; the electron mass enters only through the reduced mass of the line centre and the atomic mass, so that no quantity enters a relation and then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S551": "The deflection law (a constant force over the pole pieces and then a straight flight) is exact for the stated speed and gradient; a regime switch would need atoms so slow that the force changes along the path, or so fast that they are relativistic, and neither has a "
            "closed form in the stated quantities that differs from the gold on the whole complement of a predicate; a K here would be fake.",
    "S552": "The Rabi formula is the stated law of the rotating-wave model; beyond that approximation the corrections (the Bloch-Siegert shift) have no closed form in the stated quantities, and the base states the approximation and the two-level atom, so that a K built on "
            "their opposite would contradict the base.",
    "S553": "The linear Stark law is the stated first-order law for a field that is weak against the atomic fields; for a field so weak that the Stark energy lies below the fine-structure splitting the law is another, built on constants that the base does not give "
            "and neglects, and for a strong field the levels have no closed form in the stated quantities; the laws are nested, not alternatives with an exact complement.",
    "S554": "The exponential decay law is exact for a constant transition rate in a field-free vacuum, both stated in the base; the regimes in which the atoms meet a field or a gas have other laws with no closed form in the stated quantities, and no independent quantity of "
            "the problem selects them.",
    "S555": "The populations are exact for thermal equilibrium of the stated rigid rotor; at a temperature where the rotation is distorted or the vibration is excited the levels have another law with no closed form in the stated quantities, and the base states the rigid "
            "rotor and the lowest vibrational level.",
    "S556": "The precession angle gamma B t is exact for a spin that meets a uniform field suddenly and is perpendicular to it; the adiabatic regime, in which the spin follows a slowly turning field, is selected by how the field is entered, which is not a quantity of the problem.",
    "S557": "The torque 2P/omega is exact for a plate that reverses the helicity, which the base states; a plate that does not reverse it (another retardance) has another law, but its retardance is not a quantity of the problem and the base states the reversal.",
    "S558": "The probability cos^2(theta/2) is exact for ideal spin-one-half atoms with the stated axes; no quantity of the problem selects another law with an exact complement.",
    "S559": "For a flux above half a flux quantum the lowest level is another branch (m = 1, then m = 2 above one and a half quanta), so that the complement of the regime Phi/Phi0 < 1/2 is not one exact law, and the flux ratio is not an independent quantity of the problem "
            "but is built from the current, the field per ampere and the radius; a K here would be fake.",
    "S560": "The Doppler law is the stated only broadening; a lamp at high density or low temperature has pressure or natural broadening, which has no closed form in the stated quantities and is excluded by the base.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S551": (("what is the distance from the undeflected line", "distance from the undeflected line"), ("z", "d", "deflection")),
    "S552": (("what is the probability of finding an atom in its upper level", "probability of finding an atom"), ("P", "p", "probability")),
    "S553": (("what is the separation in energy of the two outermost components", "separation in energy"), ("dE", "dW", "separation")),
    "S554": (("what fraction of the atoms is still in the 2p level", "fraction of the atoms"), ("f", "frac", "fraction")),
    "S555": (("what is the ratio of the number of molecules in the j = 2 level", "ratio of the number of molecules"), ("R", "ratio", "r")),
    "S556": (("through what total angle has the direction of the spin turned", "total angle"), ("phi", "angle", "theta")),
    "S557": (("what is the magnitude of the torque on the plate", "torque on the plate"), ("tq", "tau", "torque")),
    "S558": (("at what rate do atoms leave the second magnet", "rate do atoms leave"), ("N", "rate", "n")),
    "S559": (("what is the energy of the lowest level of the electron on the ring", "energy of the lowest level"), ("E", "energy", "e")),
    "S560": (("what is the full width at half maximum of the doppler-broadened balmer-alpha line", "full width at half maximum"), ("dl", "dlam", "width")),
}
