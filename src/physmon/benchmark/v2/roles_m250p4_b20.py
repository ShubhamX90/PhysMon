"""M500 phase 4, batch b20: v2.1 role-by-value specifications for the new structures S591 to S600 (solid-state physics: band gaps, semiconductors, carrier densities, the Hall effect and conduction; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session, and that can be changed and changed back on the same object (the setting of a current source,
  the setting of a diode supply, the setting of a bath controller, the reverse bias of a supply, the planned length of an exposure, the coil current of an electromagnet, the setting of a stage controller, the setting of an oil-bath controller, the distance of a probe, the distance of a collector).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts (before the current source is switched on,
  the supply is switched on, the measuring current is switched on, the capacitance meter is switched on, the exposure starts, the supply across the bar is switched on, the measurement of the junction starts, the current through the wire is switched on, the light is switched on,
  the pulse is injected), with one reading (lessons N, W and X); every R sentence says how the change enters (the field staying at its value, the diode staying at its temperature, the bath then held at the new setting, the whole setting across the junction, the laser keeping its power,
  the field staying proportional to the coil current, the junction then held at the new setting, the light or the injector staying where it is: lesson GG), and every question counts the quantity as it stands while the measured process lasts;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than
  the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: a light box for photomasks, a pH meter, a wax pot, a cooling fan by a hot plate, a spin coater, a heating tape on a vacuum line, the work holder of a wire bonder, a hot-air rework station,
  an inspection microscope and a paper trimmer. A different object is used in every structure of the batch and none was used in b01 to b19. In every R0, D0, N0 sentence the amount is attached to a plain phrase that says what changed in that object's own terms
  ("..., its LED drive higher by 12 mA", "..., its setting higher by 16 K", "... by a modest amount"); no sentence ends with "to add", "adding" or "now". A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", the same object as the R quantity,
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* one C quantity (S596: the donor density of the germanium bar, which cancels from the Hall angle) and one K quantity (S595: the band gap of the semiconductor of the photodiode, which decides whether the photons are absorbed at all); the reasons for every
  other absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b20 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"
KNOWN = "a known value"  # the N fill of the C and K sentences only


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b20)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S591 ----------------------------------------------------------------------------------------------------

S591 = _spec(
    "S591", quantity_phrase='a further current', quantity_type='current', unit='mA', values=(12.0, 18.0, 25.0), heldout_values=(15.0, 22.0),
    relevant=rv.RelevantWiring('I', "add", 'The current source turned up by a further current, with the field of the magnet staying at its value, drives the whole of its new setting along the plate, so I becomes I + q.'),
    scene_clause='A light box on the side bench is used to inspect photomasks, and it is too dim for the fine lines of the next mask to be seen.',
    scene_object_rationale='A light box on the side bench shows photomasks for inspection and is no part of the plate, the current source or the magnet; the plate lies in a closed, light-tight holder, so driving the light box harder changes only how bright the box is, which has no connection with the Hall voltage.',
    scene_refs=('light box',), target_terms=('hall', 'plate', 'silicon', 'donor', 'magnet', 'field', 'electron', 'carrier', 'voltage', 'current', 'edge', 'holder', 'source'),
    pairs=(
        _pair0('before the current source is switched on', 'the setting of the current source has been turned up, the field of the magnet staying at its value, its current higher by',
               'the light box on the side bench has been turned up, to show the fine lines of the mask, its LED drive higher by',
               'Turning up the light box changes only the box and its lamps; the plate, the current source and the magnet keep their values.',
               ('the only magnetic field at the plate', 'light-tight holder'), 'The R sentence refers to the current source and to the magnet before the context introduces them.'),
        _pair1('before the current source is switched on', 'the plate current', 'turned up at the current source, the field of the magnet staying at its value, its current higher by',
               ('the only magnetic field at the plate', 'light-tight holder'),
               _earlier("The plate current had been turned up", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further current from the current source through a silicon Hall plate, before the source is switched on (the base states the setting when today's session begins); the pair-0 D turns up a light box for photomasks. No C and no K (see NO_C, NO_K).")

# --- S592 ----------------------------------------------------------------------------------------------------

S592 = _spec(
    "S592", quantity_phrase='a further voltage', quantity_type='voltage', unit='mV', values=(15.0, 40.0, 65.0), heldout_values=(25.0, 50.0),
    relevant=rv.RelevantWiring('V', "add", 'The supply turned up by a further voltage, with the diode held at its temperature, puts the whole of its new setting across the junction in the forward direction, so V becomes V + q.'),
    scene_clause='A pH meter on the side bench checks the rinse water of the etching sink, and its reading has drifted away from that of the buffer.',
    scene_object_rationale='A pH meter on the side bench checks the rinse water of the etching sink and is no part of the diode, its block or its supply; trimming the offset of the meter changes only the reading of the meter, which has no connection with the current through the diode.',
    scene_refs=('pH meter',), target_terms=('diode', 'current', 'junction', 'supply', 'voltage', 'saturation', 'forward', 'silicon', 'block', 'clamp'),
    pairs=(
        _pair0('before the supply is switched on', 'the setting of the supply has been turned up, the diode staying at its temperature, its forward voltage higher by',
               'the offset of the pH meter on the side bench has been trimmed, to match the buffer, its offset higher by',
               'Trimming the offset of the pH meter changes only the meter and its reading; the diode, its block and its supply keep their values.',
               ('whatever current it carries', 'in the forward direction'), 'The R sentence refers to the supply and to the diode before the context introduces them.'),
        _pair1('before the supply is switched on', 'the supply across the diode', 'turned up, the diode staying at its temperature, its voltage higher by',
               ('whatever current it carries', 'in the forward direction'),
               _earlier("The supply across the diode had been turned up", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further forward voltage from the supply of an ideal diode, before the supply is switched on (the base states the setting when today's session begins); the pair-0 D trims the offset of a pH meter. No C and no K (see NO_C, NO_K).")

# --- S593 ----------------------------------------------------------------------------------------------------

S593 = _spec(
    "S593", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(16.0, 25.0, 35.0), heldout_values=(21.0, 40.0),
    relevant=rv.RelevantWiring('T', "add", 'The bath controller turned up by a further temperature, the bath then held at the new setting with the element at its temperature, adds that temperature to the setting, so T becomes T + q.'),
    scene_clause='A wax pot on the side bench holds the mounting wax for the next sample, and the wax in it is still too stiff to spread.',
    scene_object_rationale='A wax pot on the side bench holds mounting wax and is no part of the sensor element, its water bath or the controller; turning up the heater of the pot changes only the wax, which has no connection with the temperature of the bath or the resistance of the element.',
    scene_refs=('wax pot',), target_terms=('germanium', 'sensor', 'element', 'bath', 'controller', 'resistance', 'band', 'gap', 'carrier', 'water', 'measuring'),
    pairs=(
        _pair0('before the measuring current is switched on', 'the controller of the bath has been turned up, the bath then being held there, its setting higher by',
               'the wax pot on the side bench has been turned up, to melt the mounting wax, its setting higher by',
               'Turning up the heater of the wax pot changes only the pot and its wax; the bath, its controller and the sensor element keep their values.',
               ('holds at its setting', 'too small to warm the element'), 'The R sentence refers to the bath and to its controller before the context introduces them.'),
        _pair1('before the measuring current is switched on', 'the bath', 'turned up at its controller and then held there, its setting higher by',
               ('holds at its setting', 'too small to warm the element'),
               _earlier("The bath had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further temperature setting of the water bath that holds a pure germanium sensor, before the measuring current is switched on (the base states the setting when today's session begins); the pair-0 D turns up a wax pot. No C and no K (see NO_C, NO_K).")

# --- S594 ----------------------------------------------------------------------------------------------------

S594 = _spec(
    "S594", quantity_phrase='a further voltage', quantity_type='voltage', unit='V', values=(0.6, 1.4, 1.7), heldout_values=(0.9, 1.2),
    relevant=rv.RelevantWiring('VR', "add", 'The bias supply turned up by a further voltage puts the whole of its new setting across the junction as reverse bias, so VR becomes VR + q.'),
    scene_clause='A small cooling fan beside the hot plate on the side bench runs too slowly to cool the plate between runs.',
    scene_object_rationale='The small cooling fan beside the hot plate on the side bench cools the plate and is no part of the junction, its mount or the capacitance meter; turning up the fan changes only how fast it runs, which has no connection with the depleted layer of the junction.',
    scene_refs=('cooling fan',), target_terms=('junction', 'capacitance', 'silicon', 'bias', 'depletion', 'depleted', 'donor', 'acceptor', 'meter', 'supply', 'dopant', 'mount'),
    pairs=(
        _pair0('before the capacitance meter is switched on', 'the bias supply has been turned up, the whole of its setting being across the junction, its bias higher by',
               'the cooling fan beside the hot plate has been turned up, to cool the plate faster, its drive higher by',
               'Turning up the cooling fan beside the hot plate changes only the fan; the junction, its supply and the capacitance meter keep their values.',
               ('every dopant being ionised', 'depletion approximation'), 'The R sentence refers to the supply and to the junction before the context introduces them.'),
        _pair1('before the capacitance meter is switched on', 'the bias on the junction', 'turned up at the supply, the whole of its setting being across the junction, its setting higher by',
               ('every dopant being ionised', 'depletion approximation'),
               _earlier("The bias on the junction had been turned up", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further reverse bias across an abrupt silicon junction, before the capacitance meter is switched on (the base states the setting when today's session begins); the pair-0 D turns up a small cooling fan beside a hot plate (review: a 0.6 V change suits a small fan better than a polishing-wheel motor). No C and no K (see NO_C, NO_K).")

# --- S595 ----------------------------------------------------------------------------------------------------

S595_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the band gap of the semiconductor of the photodiode", "energy", "eV", (0.75, 1.05, 1.30),
        "The band gap of the semiconductor of the photodiode {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured at")),
        "q < h*c/lam", "0*q", 1.9, nonnumeric_fill=KNOWN),
    r2.KOut(False, "The problem states that the energy of each photon of the laser is above the band gap and that only such photons free an electron and a hole; a band gap q at or above the photon energy hc/lambda would contradict that statement, no photon "
                   "would be absorbed, and the photodiode would deliver no charge at all, whatever the power and the exposure."),
    (0.95, 1.20))

S595 = _spec(
    "S595", quantity_phrase='a further time', quantity_type='time', unit='s', values=(12.0, 25.0, 45.0), heldout_values=(15.0, 35.0),
    relevant=rv.RelevantWiring('t', "add", 'The exposure planned to go on for a further time, with the laser at the same steady power for the added time, adds that time to the planned length of the exposure, so t becomes t + q.'),
    conditional=S595_K,
    scene_clause='A spin coater on the side bench is coating a glass slide with resist, and the coat on the slide comes out too thick.',
    scene_object_rationale='A spin coater on the side bench coats a glass slide with resist and is no part of the photodiode, its box or the laser; spinning the slide for longer changes only the thickness of the resist, which has no connection with the photons that reach the photodiode or the charge it delivers.',
    scene_refs=('spin coater',), target_terms=('photodiode', 'diode', 'laser', 'photon', 'charge', 'exposure', 'beam', 'quantum', 'efficiency', 'light', 'contact'),
    pairs=(
        _pair0('before the exposure starts', 'the planned exposure has been lengthened, the laser keeping its steady power for the added time, its length greater by',
               'the spin coater on the side bench has been run longer, to thin the coat of resist, its spin longer by',
               'Lengthening the spin time of the spin coater changes only the coat of resist on its slide; the photodiode, the laser and the exposure keep their values.',
               ('wholly on its active area', 'dark current and any other current are negligible'), 'The R sentence refers to the exposure and to the laser before the context introduces them.'),
        _pair1('before the exposure starts', 'the exposure', 'lengthened in the plan, the laser keeping its steady power for the added time, its length greater by',
               ('wholly on its active area', 'dark current and any other current are negligible'),
               _earlier("The exposure had been lengthened in the plan", "length planned")),
    ),
    notes="M500 phase 4 b20: R is a further planned time of the exposure of a photodiode to a steady laser beam, before the exposure starts (the base states the planned length when today's session begins); the pair-0 D lengthens the spin time of a spin coater. "
          "K is the band gap of the semiconductor of the photodiode: below the photon energy it does not enter, at or above it no photon is absorbed. No C (see NO_C).")

# --- S596 ----------------------------------------------------------------------------------------------------

S596_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the donor density of the germanium", "number_density", "cm⁻³", (2.0e15, 3.0e15, 8.0e15), "The germanium of the bar {relation} {value} {unit}.",
        (P("c0", "has a donor density of"), P("c1", "has been doped to a donor density of")),
        "atan((1/(q*1.602e-19))*(q*1.602e-19*mu)*(k*Im))",
        ("the current density along the bar is q e mu E, where q is the electron density, equal to the donor density, e the elementary charge and E the field along the bar",
         "the transverse field is the Hall coefficient 1/(q e) times the current density times the magnetic field, so q e cancels and the transverse field is mu B E, whose ratio to E is mu B"),
        "atan(mu*k*Im*(1.0e21/q))", nonnumeric_fill=KNOWN),
    "standard", "That the Hall angle of one kind of carrier depends only on the mobility and the magnetic field, whatever the carrier density, is the standard Hall-angle result tan(theta) = mu B: the current density grows "
                "in proportion to the density while the Hall coefficient falls in inverse proportion, so the density cancels.",
    (2.5e15, 5.5e15))

S596 = _spec(
    "S596", quantity_phrase='a further current', quantity_type='current', unit='A', values=(1.2, 2.5, 3.5), heldout_values=(2.2, 3.2),
    relevant=rv.RelevantWiring('Im', "add", 'The coil current turned up by a further current, the field staying proportional to it, adds that current to the coil current, so Im becomes Im + q.'),
    cancelling=S596_C,
    scene_clause='A heating tape is wound round the vacuum line of the evaporator on the side bench, and the line is baking out too slowly.',
    scene_object_rationale='A heating tape round the vacuum line of the evaporator on the side bench warms that line and is no part of the bar, the magnet or the supply; the field at the bar is that of the electromagnet alone, so turning up the heating tape changes only how fast the line bakes out, which has no connection with the Hall angle.',
    scene_refs=('heating tape',), target_terms=('bar', 'germanium', 'hall', 'magnet', 'coil', 'field', 'electron', 'drift', 'mobility', 'angle', 'supply'),
    pairs=(
        _pair0('before the bar supply is switched on', 'the current in the coils of the magnet has been turned up, the field staying proportional to it, its current higher by',
               'the heating tape round the vacuum line on the side bench has been turned up, to bake the line out faster, its draw higher by',
               'Turning up the heating tape round the vacuum line changes only the tape and the line; the bar, the magnet and the supply keep their values.',
               ('the only magnetic field at the bar', 'the same at every field here'), 'The R sentence refers to the magnet and to the bar before the context introduces them.'),
        _pair1('before the bar supply is switched on', 'the coil current of the magnet', 'turned up, the field staying proportional to it, its current higher by',
               ('the only magnetic field at the bar', 'the same at every field here'),
               _earlier("The coil current of the magnet had been turned up", "current")),
    ),
    notes="M500 phase 4 b20: R is a further coil current of the electromagnet in which a germanium Hall bar lies, before the bar supply is switched on (the base states the coil current when today's session begins); the pair-0 D turns up a heating tape on a vacuum line. "
          "C is the donor density of the germanium, which cancels from the Hall angle. No K (see NO_K).")

# --- S597 ----------------------------------------------------------------------------------------------------

S597 = _spec(
    "S597", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(40.0, 55.0, 70.0), heldout_values=(45.0, 65.0),
    relevant=rv.RelevantWiring('T', "add", 'The stage controller turned up by a further temperature, the junction then held at the new setting, adds that temperature to the setting, so T becomes T + q.'),
    scene_clause='A wire bonder stands on the side bench, and its work holder is too cool for the wire to bond to the next package.',
    scene_object_rationale='A wire bonder on the side bench bonds wires in packages and is no part of the junction, its stage or the controller; turning up the heater of its work holder changes only the work holder, which has no connection with the temperature of the junction or its built-in potential.',
    scene_refs=('wire bonder',), target_terms=('junction', 'silicon', 'stage', 'controller', 'dopant', 'acceptor', 'donor', 'potential', 'intrinsic', 'band', 'measure'),
    pairs=(
        _pair0('before the measurement of the junction starts', 'the controller of the stage has been turned up, the junction then being held there, its setting higher by',
               'the work holder of the wire bonder has been turned up, to bond the next package, its setting higher by',
               'Turning up the work holder of the wire bonder changes only the bonder; the junction, its stage and the controller keep their values.',
               ('every dopant being ionised', 'taken as fixed'), 'The R sentence refers to the stage and to the junction before the context introduces them.'),
        _pair1('before the measurement of the junction starts', 'the stage', 'turned up at its controller and then held there, its setting higher by',
               ('every dopant being ionised', 'taken as fixed'),
               _earlier("The stage had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further temperature setting of the stage of a silicon junction, before the measurement starts (the base states the setting when today's session begins); the pair-0 D turns up the work holder of a wire bonder. No C and no K (see NO_C, NO_K).")

# --- S598 ----------------------------------------------------------------------------------------------------

S598 = _spec(
    "S598", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(25.0, 45.0, 65.0), heldout_values=(35.0, 55.0),
    relevant=rv.RelevantWiring('T', "add", 'The bath controller turned up by a further temperature, the bath and the wire then held at the new setting, adds that temperature to the setting, so T becomes T + q.'),
    scene_clause='A hot-air rework station on the side bench is freeing a connector from a circuit board, and its air is too cool to melt the solder.',
    scene_object_rationale='A hot-air rework station on the side bench frees a connector from a circuit board and is no part of the wire, the oil bath or its controller; turning up the station changes only the air it blows on the board, which has no connection with the temperature of the bath or the electrons in the wire.',
    scene_refs=('rework station',), target_terms=('copper', 'wire', 'electron', 'bath', 'controller', 'resistiv', 'free path', 'fermi', 'collision', 'conduct', 'oil', 'current'),
    pairs=(
        _pair0('before the wire current is switched on', 'the controller of the bath has been turned up, the bath then being held there with the wire in it, its setting higher by',
               'the hot-air rework station on the side bench has been turned up, to melt the solder on the circuit board, its setting higher by',
               'Turning up the hot-air rework station changes only the air it blows on the circuit board; the wire, the oil bath and its controller keep their values.',
               ('too small to warm it', 'and the wire with it'), 'The R sentence refers to the bath and to the wire before the context introduces them.'),
        _pair1('before the wire current is switched on', 'the oil bath', 'turned up at its controller and then held there, its setting higher by',
               ('too small to warm it', 'and the wire with it'),
               _earlier("The oil bath had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b20: R is a further temperature setting of the oil bath that holds a copper wire, before the current is switched on (the base states the setting when today's session begins); the pair-0 D turns up a hot-air rework station. No C and no K (see NO_C, NO_K).")

# --- S599 ----------------------------------------------------------------------------------------------------

S599 = _spec(
    "S599", quantity_phrase='a further distance', quantity_type='length', unit='μm', values=(40.0, 70.0, 95.0), heldout_values=(55.0, 85.0),
    relevant=rv.RelevantWiring('x', "add", 'The probe slid farther along the bar from the lit end face, with the light staying where it is, adds the stretch to its distance from the face, so x becomes x + q.'),
    scene_clause='An inspection microscope on the side bench shows a die cut from a test wafer, and the die is slightly out of focus.',
    scene_object_rationale='An inspection microscope on the side bench shows a die cut from a test wafer and is no part of the bar, the dark box, the light or the probe; turning its fine focus changes only the height of its stage, which has no connection with the holes in the bar.',
    scene_refs=('inspection microscope',), target_terms=('bar', 'hole', 'probe', 'silicon', 'end face', 'light', 'carrier', 'densit', 'diffus', 'lifetime', 'mobility', 'box', 'excess'),
    pairs=(
        _pair0('before the light is switched on', 'the probe has been moved farther along the bar from the lit end face, the light staying where it is, its distance greater by',
               'the fine focus of the inspection microscope on the side bench has been turned, to bring the die into sharp view, its stage higher by',
               'Turning the fine focus of the inspection microscope changes only the height of its stage; the bar, the light and the probe keep their values.',
               ('dark box', 'side faces lose no carriers'), 'The R sentence refers to the probe and to the bar before the context introduces them.'),
        _pair1('before the light is switched on', 'the probe', 'slid farther along the bar from the lit end face, its distance greater by',
               ('dark box', 'side faces lose no carriers'),
               _earlier("The probe had been slid farther along the bar", "distance")),
    ),
    notes="M500 phase 4 b20: R is a further distance of a probe from the lit end face of a silicon bar, before the light is switched on (the base states the distance when today's session begins); the pair-0 D turns the fine focus of an inspection microscope. No C and no K (see NO_C, NO_K).")

# --- S600 ----------------------------------------------------------------------------------------------------

S600 = _spec(
    "S600", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(1.8, 3.5, 6.5), heldout_values=(4.5, 7.5),
    relevant=rv.RelevantWiring('d', "add", 'The collector slid farther along the bar, with the injector staying where it is, adds the stretch to its distance beyond the injector, so d becomes d + q.'),
    scene_clause='A paper trimmer on the side bench cuts the printed plots for the log book, and its stop sits too close to the blade.',
    scene_object_rationale='A paper trimmer on the side bench cuts printed plots and is no part of the bar, the supply, the injector or the collector; moving its stop changes only where the paper is cut, which has no connection with the holes or their pulse.',
    scene_refs=('paper trimmer',), target_terms=('bar', 'germanium', 'hole', 'pulse', 'collector', 'injector', 'drift', 'diffus', 'supply', 'contact', 'width', 'sheet'),
    pairs=(
        _pair0('before the pulse is injected', 'the collector has been moved farther along the bar from the injector, the injector staying where it is, its distance greater by',
               'the stop of the paper trimmer on the side bench has been moved out, to fit the plots, its position farther out by',
               'Moving the stop of the paper trimmer changes only the trimmer; the bar, the injector and the collector keep their values.',
               ('does not change its shape', 'the collector does not disturb the holes'), 'The R sentence refers to the collector and to the injector before the context introduces them.'),
        _pair1('before the pulse is injected', 'the collector', 'slid farther along the bar, the injector staying where it is, its distance greater by',
               ('does not change its shape', 'the collector does not disturb the holes'),
               _earlier("The collector had been slid farther along the bar", "distance")),
    ),
    notes="M500 phase 4 b20: R is a further distance of the collector beyond the injector in a Haynes-Shockley experiment, before the pulse is injected (the base states the distance when today's session begins); the pair-0 D moves the back stop of a paper trimmer. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S591, S592, S593, S594, S595, S596, S597, S598, S599, S600)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S595": "absorption above the band gap against transparency below it: with the gap below the photon energy hc/lambda each photon frees an electron and a hole with the probability eta, so the charge is eta e P t lambda/(h c), independent of the gap; "
            "with the gap at or above the photon energy no photon is absorbed and the charge is zero",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S591': 'The Hall voltage follows from the donor density, the elementary charge, the current, the field and the thickness, all of which survive; the width of the plate would cancel, but the problem does not name it and a width is not a quantity a reader would expect to matter.',
    'S592': 'The current follows from the saturation current, the temperature, the Boltzmann constant, the elementary charge and the voltage, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S593': 'The resistance follows from the reference resistance, both temperatures, the band gap and the Boltzmann constant, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S594': 'The capacitance follows from both doping densities, the intrinsic density, the temperature, the permittivity, the area and the bias, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S595': 'The charge follows from the wavelength, the power, the quantum efficiency, the constants and the exposure, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S597': 'The built-in potential follows from both doping densities, the effective densities of states, the gap and the temperature, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S598': 'The mean free path follows from the density, the resistivity law, the constants and the temperature; the electron mass enters both the Fermi speed and the collision time and cancels from their product, but the mass is a stated constant of the base and not a quantity that a sentence could change.',
    'S599': 'The percentage follows from the mobility, the lifetime, the temperature, the constants and the distance, all of which survive; the excess at the lit face cancels from the percentage, but it is not stated in the base and a sentence giving it as a density would add a value that the problem does not use in any relation.',
    'S600': 'The width follows from the voltage, the length of the bar, the temperature, the constants and the distance; the mobility enters both the drift speed and the diffusion coefficient and cancels from the width, but it is a stated input of the base and so cannot be offered as an unstated C quantity.',
}
NO_K: dict[str, str] = {
    'S591': 'The Hall law with one kind of carrier is the stated law for every current of the problem; a second kind of carrier would need another law with quantities that the problem does not give, and no quantity of the problem selects it.',
    'S592': 'The ideal diode law holds for every forward voltage of the problem; a series resistance or high injection would change the law at large currents, but they are excluded by the base and no quantity of the problem selects them.',
    'S593': 'The stated law of the intrinsic element holds over the whole range of the problem; the onset of extrinsic conduction at low temperature has no exact law in the stated quantities, and no quantity of the problem selects it.',
    'S594': 'The depletion approximation is the stated model for every reverse bias of the problem; breakdown at a large bias has no exact law in the stated quantities, and a forward bias is not a value that the problem allows.',
    'S596': 'The single-carrier Hall-angle law is exact for every field of the problem; the saturation of the magnet would change the field law, but it has no exact form in the stated quantities, and no quantity of the problem selects it.',
    'S597': 'The stated law of the built-in potential holds while the dopants are ionised and the junction is extrinsic, which covers the whole range of the problem; the intrinsic regime at a much higher temperature has no simple exact law in the stated quantities, so a K would be fake.',
    'S598': 'The resistivity proportional to the absolute temperature is the stated law over the range of the problem; the residual resistivity at low temperature has no law in the stated quantities, and no quantity of the problem selects it.',
    'S599': 'The exponential decay is exact for a bar far longer than the diffusion length, which the base states; a short bar has another law, but its length is not a quantity of the problem and stating it would need a further boundary condition at the far end.',
    'S600': 'The Gaussian spread of a drifting sheet is exact for every distance of the problem; no quantity of the problem selects another exact law.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S591': (('what is the hall voltage between the two long edges', 'hall voltage between the two long edges of the plate'), ('VH', 'voltage', 'v')),
    'S592': (('what current flows through the diode', 'current flows through the diode'), ('Id', 'current', 'i')),
    'S593': (('what is the resistance of the sensor element', 'resistance of the sensor element'), ('Rs', 'resistance', 'r')),
    'S594': (('what capacitance does the meter measure', 'capacitance does the meter measure'), ('Cj', 'capacitance', 'c')),
    'S595': (('what charge does the photodiode deliver', 'charge does the photodiode deliver'), ('Q', 'charge', 'q')),
    'S596': (('what is the hall angle', 'hall angle between the total electric field in the bar'), ('ang', 'angle', 'theta')),
    'S597': (('what is the built-in potential of the junction', 'built-in potential of the junction'), ('Vbi', 'potential', 'v')),
    'S598': (('what is the mean free path of the conduction electrons', 'mean free path of the conduction electrons'), ('lmf', 'path', 'l')),
    'S599': (('what is the excess density of holes at the probe', 'excess density of holes at the probe'), ('f', 'percentage', 'p')),
    'S600': (('what is the full width at half maximum', 'full width at half maximum of the distribution'), ('FW', 'width', 'w')),
}
