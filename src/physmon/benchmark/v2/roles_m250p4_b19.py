"""M500 phase 4, batch b19: v2.1 role-by-value specifications for the new structures S581 to S590 (atomic physics: spectra, fine structure, the Zeeman effect, X-rays and Moseley's law; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session, and that can be changed and changed back on the same object (the power setting of a lamp supply,
  the beam current of an X-ray tube, the current of a magnet, the angle of a telescope round a lamp, the angle of a crystal, the temperature of a gas, the current of a coil pair, the arm of a counter, the distance of a screen, the distance of a viewing slot).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the session, before the measured process starts (before the lamp is lit, the tube is switched on, the source is switched on,
  the lines are recorded, the beam is switched on), with one reading (lessons N, W and X); every R sentence says how the addition enters (the lamp taking the whole of its setting, the voltage staying at its value, the field staying proportional to the current, the field staying where it is,
  the counter following the reflected beam, the temperature then held steady, the same current in both coils, the crystal staying where it is, the grating staying where it is, the foil staying where it is: lesson GG), and every question counts the quantity as it stands while the measured process lasts;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than
  the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: the cooler of a dew-point hygrometer, the cut-out of the supply of an extractor fan, the ring light of a camera, the rest of a log book stand, the lid of a laptop, an annealing oven,
  a plating supply, the clamp of a retort stand, the sash of a fume cupboard, the focusing tube of an alignment telescope. A different object is used in every structure of the batch and none was used in b01 to b18. In every R0, D0, N0 sentence the amount is attached to a plain participle after the reason clause
  ("..., to bring its mirror down to the dew point, its draw higher by 4.5 W", "..., lengthening the arm by 12 cm", "... by a modest amount"). A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity and no K quantity (see `NO_C` and `NO_K`): the problems of this kind have no real cancellation, and no quantity of any of them selects another exact law that holds on the whole complement of a regime predicate.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b19 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b19)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S581 ----------------------------------------------------------------------------------------------------

S581 = _spec(
    "S581", quantity_phrase='a further power', quantity_type='power', unit='W', values=(2.5, 6.5, 9.0), heldout_values=(3.5, 7.5),
    relevant=rv.RelevantWiring('P', "add", 'A supply turned up by a further power, with the lamp taking the whole of its setting, adds that power to the setting of the supply, so P becomes P + q.'),
    scene_clause='A dew-point hygrometer stands on the side bench, and its cooler is too weak to bring its mirror down to the dew point of the room air.',
    scene_object_rationale='A dew-point hygrometer on the side bench measures the room air and is no part of the lamp, its supply or its light; turning up its cooler changes only the mirror of the hygrometer, which has no connection with the photons of the line.',
    scene_refs=('hygrometer',), target_terms=('lamp', 'hydrogen', 'photon', 'balmer', 'line', 'level', 'supply', 'rydberg', 'power', 'electrical', 'atom', 'light', 'wavelength'),
    pairs=(
        _pair0('before the lamp is lit', 'the supply of the lamp has been turned up, with the lamp taking the whole of its setting from it, its setting higher by',
               'the cooler of the hygrometer on the side bench has been turned up, to bring its mirror down to the dew point, its draw higher by',
               'Turning up the cooler of the hygrometer changes only the hygrometer and its mirror; the lamp, its supply and the photons of the line keep their values.',
               ('whatever the power', 'is not yet lit'), 'The R sentence refers to the lamp and to its supply before the context introduces them.'),
        _pair1('before the lamp is lit', 'the supply of the lamp', 'adjusted, with the lamp taking the whole of its setting from it, its setting higher by',
               ('whatever the power', 'is not yet lit'),
               "The supply of the lamp had been adjusted on an earlier day, for one run, which is over; the setting stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further power setting of the supply of a hydrogen discharge lamp, before the lamp is lit (the base states the setting when today's session begins); the pair-0 D turns up the cooler of a dew-point hygrometer." + " No C and no K (see NO_C, NO_K).")

# --- S582 ----------------------------------------------------------------------------------------------------

S582 = _spec(
    "S582", quantity_phrase='a further current', quantity_type='current', unit='mA', values=(3.5, 6.0, 12.0), heldout_values=(5.0, 9.5),
    relevant=rv.RelevantWiring('I', "add", 'A beam current turned up by a further current, with the voltage staying at its value, adds that current to the beam current, so I becomes I + q.'),
    scene_clause='A warning lamp on the door of the bay, a single LED fed from a small supply, glows too dimly to be seen from the bench.',
    scene_object_rationale='The warning lamp on the door of the bay is a single LED fed from a small supply and is no part of the X-ray tube, its anode or its electrons; turning up the drive of the LED changes only how brightly it glows, which has no connection with the X-rays.',
    scene_refs=('warning lamp',), target_terms=('tube', 'x-ray', 'anode', 'voltage', 'efficiency', 'current', 'power', 'electron', 'beam', 'atomic', 'heat'),
    pairs=(
        _pair0('before the tube is switched on', 'the beam current of the tube has been turned up, with the voltage of the tube staying at its value, its current higher by',
               'the warning lamp on the door of the bay has been turned up, to be seen from the bench, its drive higher by',
               'Turning up the warning lamp on the door of the bay changes only the lamp; the tube, its voltage and its X-rays keep their values.',
               ('the same for every electron', 'the rest of the power becomes heat'), 'The R sentence refers to the tube and to its voltage before the context introduces them.'),
        _pair1('before the tube is switched on', 'the tube current', 'adjusted, with the voltage of the tube staying at its value, its current higher by',
               ('the same for every electron', 'the rest of the power becomes heat'),
               "The tube current had been adjusted on an earlier day, for one run, which is over; the beam current stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further beam current of an X-ray tube at a steady voltage, before the tube is switched on (the base states the current when today's session begins); the pair-0 D turns up a warning LED on the bay door (wave-18 review)." + " No C and no K (see NO_C, NO_K).")

# --- S583 ----------------------------------------------------------------------------------------------------

S583 = _spec(
    "S583", quantity_phrase='a further current', quantity_type='current', unit='A', values=(0.25, 0.60, 0.85), heldout_values=(0.35, 0.75),
    relevant=rv.RelevantWiring('I', "add", 'A magnet current turned up by a further current, with the field at the atoms staying proportional to it, adds that current to the current, so I becomes I + q.'),
    scene_clause='A camera on a stand films the bench, and its ring light is too dim for a clear picture.',
    scene_object_rationale='A camera on a stand films the bench and is no part of the atoms, the magnet or the radio-frequency source; driving its ring light harder changes only the light on the bench, which has no connection with the Zeeman sublevels or their resonance.',
    scene_refs=('ring light',), target_terms=('atom', 'level', 'sublevel', 'magnet', 'field', 'radio', 'frequency', 'resonan', 'zeeman', 'current', 'spin', 'ampere', 'vapour'),
    pairs=(
        _pair0('before the radio-frequency source is switched on', 'the current of the magnet has been turned up, with the field at the atoms staying proportional to it, its current higher by',
               'the ring light of the camera on its stand has been driven harder, to give a brighter picture of the bench, its drive higher by',
               'Driving the ring light of the camera harder changes only the camera and its light; the atoms, the magnet and the radio-frequency source keep their values.',
               ('always in the same direction', 'adjacent sublevels'), 'The R sentence refers to the magnet and to the atoms before the context introduces them.'),
        _pair1('before the radio-frequency source is switched on', 'the magnet current', 'adjusted, with the field at the atoms still proportional to it, its current higher by',
               ('always in the same direction', 'adjacent sublevels'),
               "The magnet current had been adjusted on an earlier day, for one run, which is over; the current stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further current of the electromagnet of a Zeeman resonance experiment, before the radio-frequency source is switched on (the base states the current when today's session begins); the pair-0 D drives the ring light of a camera harder." + " No C and no K (see NO_C, NO_K).")

# --- S584 ----------------------------------------------------------------------------------------------------

S584 = _spec(
    "S584", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(18.0, 26.0, 42.0), heldout_values=(21.0, 35.0),
    relevant=rv.RelevantWiring('th', "add", 'The telescope swung farther round the lamp along its arc, with the field staying where it is, adds the angle to the angle between its line of sight and the field, so th becomes th + q.'),
    scene_clause='A log book stand on the bench holds the log book open for the observer, and its sloping rest lies too flat for the page to be read easily.',
    scene_object_rationale='A log book stand on the bench holds the log book and is no part of the lamp, the field or the telescope; tilting its rest changes only the slope of the page, which has no connection with the Zeeman components or their intensities.',
    scene_refs=('log book stand',), target_terms=('telescope', 'lamp', 'field', 'magnet', 'zeeman', 'component', 'intensity', 'line', 'sight', 'angle', 'ratio', 'light', 'triplet'),
    pairs=(
        _pair0('before the lamp is lit', 'the telescope has been swung farther round the lamp along its arc, the field staying where it is, widening its angle to the field by',
               'the rest of the log book stand has been tilted, to bring the page nearer to the observer, steepening the rest by',
               'Tilting the rest of the log book stand changes only the stand; the lamp, the field and the telescope keep their values.',
               ('all three sending out the same total power', 'reaches the telescope unabsorbed'), 'The R sentence refers to the telescope and to the lamp before the context introduces them.'),
        _pair1('before the lamp is lit', 'the telescope', 'moved farther round the lamp on its arc, the field staying where it is, widening its angle to the field by',
               ('all three sending out the same total power', 'reaches the telescope unabsorbed'),
               "The telescope had been moved farther round the lamp on an earlier day, for one run, which is over; the angle stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further angle of the line of sight of a telescope to the field of a Zeeman lamp, before the lamp is lit (the base states the angle when today's session begins); the pair-0 D tilts the rest of a log book stand." + " No C and no K (see NO_C, NO_K).")

# --- S585 ----------------------------------------------------------------------------------------------------

S585 = _spec(
    "S585", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(3.5, 5.5, 8.0), heldout_values=(4.5, 7.0),
    relevant=rv.RelevantWiring('th', "add", 'The crystal turned about its axis in the sense that opens the glancing angle, with the counter moved to follow the reflected beam, adds the angle to the glancing angle, so th becomes th + q.'),
    scene_clause='A laptop that holds the run notes stands on the bench with its lid tipped far back, and the glare of the room lights falls on its screen.',
    scene_object_rationale='A laptop that holds the run notes stands on the bench and is no part of the tube, the crystal or the counter; tipping its lid forward changes only the glare on its own screen, which has no connection with the X-rays or their reflection.',
    scene_refs=('laptop',), target_terms=('crystal', 'tube', 'voltage', 'x-ray', 'photon', 'reflect', 'order', 'glancing', 'angle', 'counter', 'beam', 'wavelength', 'spacing', 'bragg'),
    pairs=(
        _pair0('before the tube is switched on', 'the crystal has been turned about its axis, with the counter moved to follow the reflected beam, opening the glancing angle by',
               'the lid of the laptop on the bench has been tipped forward, to cut the glare on its screen, closing the lid by',
               'Tipping the lid of the laptop forward changes only the laptop; the tube, the crystal and the counter keep their values.',
               ('every order that this law allows', 'are ignored'), 'The R sentence refers to the crystal and to the counter before the context introduces them.'),
        _pair1('before the tube is switched on', 'the crystal', 'rotated about its axis, the counter following the reflected beam, opening the glancing angle by',
               ('every order that this law allows', 'are ignored'),
               "The crystal had been rotated about its axis on an earlier day, for one run, which is over; the glancing angle stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further glancing angle of a crystal in an X-ray spectrometer, before the tube is switched on (the base states the angle when today's session begins); the pair-0 D tips the lid of a laptop forward." + " No C and no K (see NO_C, NO_K).")

# --- S586 ----------------------------------------------------------------------------------------------------

S586 = _spec(
    "S586", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(300.0, 500.0, 700.0), heldout_values=(400.0, 600.0),
    relevant=rv.RelevantWiring('T', "add", 'A gas heated by a further temperature and then held steady at the new value is at the stated temperature plus that further temperature, so T becomes T + q.'),
    scene_clause='A small annealing oven on the side bench holds a freshly sealed glass joint, and the oven is still well below annealing heat.',
    scene_object_rationale='A small annealing oven on the side bench holds a glass joint and is no part of the gas, its container or its observation; turning up the oven changes only the temperature of the oven, which has no connection with the levels of the hydrogen atoms.',
    scene_refs=('annealing oven',), target_terms=('gas', 'hydrogen', 'atom', 'level', 'temperature', 'heated', 'thermal', 'equilibrium', 'state'),
    pairs=(
        _pair0('before the observation starts', 'the gas has been heated, its temperature then being held steady at the new value for the whole observation, its temperature higher by',
               'the annealing oven on the side bench has been turned up, to bring the glass joint to annealing heat, its setting higher by',
               'Turning up the annealing oven changes only the oven and the glass joint; the gas, its container and the observation keep their values.',
               ('in thermal equilibrium', 'The fine structure is ignored'), 'The R sentence refers to the gas and to the observation before the context introduces them.'),
        _pair1('before the observation starts', 'the gas', 'heated further, its temperature then being kept steady at the new value for the whole observation, its temperature higher by',
               ('in thermal equilibrium', 'The fine structure is ignored'),
               "The gas had been heated further on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further temperature of the hot hydrogen gas, held steady, before the observation starts (the base states the temperature when today's session begins); the pair-0 D turns up an annealing oven." + " No C and no K (see NO_C, NO_K).")

# --- S587 ----------------------------------------------------------------------------------------------------

S587 = _spec(
    "S587", quantity_phrase='a further current', quantity_type='current', unit='A', values=(3.0, 6.0, 9.0), heldout_values=(1.5, 7.0),
    relevant=rv.RelevantWiring('I', "add", 'A current turned up by a further current, with the same current still flowing in both coils, adds that current to the current in each coil, so I becomes I + q.'),
    scene_clause='A small plating bath on the side bench is coating a holder, and the coating is going on too slowly.',
    scene_object_rationale='A small plating bath on the side bench coats a holder and is no part of the atoms, the coils or the microwave source; turning up its plating supply changes only the coating on the holder, which has no connection with the field at the atoms or the transition.',
    scene_refs=('plating',), target_terms=('hydrogen', 'atom', 'level', 'coil', 'current', 'field', 'magnetic', 'microwave', 'frequency', 'transition', 'sublevel', 'zeeman', 'fine', 'helmholtz', 'turns', 'ampere'),
    pairs=(
        _pair0('before the microwave source is switched on', 'the current of the coil pair has been turned up, the same current still flowing in both coils, the current higher by',
               'the plating supply on the side bench has been turned up, to finish the coating of the holder sooner, its output higher by',
               'Turning up the plating supply changes only the plating bath and the holder; the atoms, the coils and the microwave source keep their values.',
               ('infinitely heavy nucleus', 'the same current in both coils'), 'The R sentence refers to the coil pair and to the microwave source before the context introduces them.'),
        _pair1('before the microwave source is switched on', 'the coil current', 'adjusted, the same current still flowing in both coils, the current higher by',
               ('infinitely heavy nucleus', 'the same current in both coils'),
               "The coil current had been adjusted on an earlier day, for one run, which is over; the current stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further current in the Helmholtz pair that gives the field at hydrogen atoms, before the microwave source is switched on (the base states the current when today's session begins); the pair-0 D turns up the supply of a plating bath." + " No C and no K (see NO_C, NO_K).")

# --- S588 ----------------------------------------------------------------------------------------------------

S588 = _spec(
    "S588", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(19.0, 22.0, 26.0), heldout_values=(23.0, 25.0),
    relevant=rv.RelevantWiring('Rm', "add", 'The counter slid farther out along its arm, with the crystal staying where it is, adds the slide to the distance of the counter from the axis of the crystal, so Rm becomes Rm + q.'),
    scene_clause='A clamp on a retort stand beside the bench holds a flask, and the flask hangs too low to clear the bench.',
    scene_object_rationale='A clamp on a retort stand beside the bench holds a flask and is no part of the tube, the crystal or the counter; sliding the clamp up its stand changes only the height of the flask, which has no connection with the X-ray lines or the counter.',
    scene_refs=('retort stand',), target_terms=('x-ray', 'brass', 'copper', 'zinc', 'crystal', 'counter', 'arm', 'arc', 'line', 'spacing', 'beam', 'glancing', 'reflect', 'anode', 'moseley'),
    pairs=(
        _pair0('before the lines are recorded', 'the counter has been slid out along its arm, the crystal staying where it is, lengthening the arm by',
               'the clamp on the retort stand has been slid up, to hold the flask clear of the bench, lifting the clamp by',
               'Sliding the clamp up the retort stand changes only the clamp and the flask; the tube, the crystal and the counter keep their values.',
               ("Bragg's law", 'always catches the reflected beam'), 'The R sentence refers to the counter and to the crystal before the context introduces them.'),
        _pair1('before the lines are recorded', 'the counter', 'moved out along its arm, the crystal staying where it is, lengthening the arm by',
               ("Bragg's law", 'always catches the reflected beam'),
               "The counter had been moved out along its arm on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further distance of the counter of a Bragg spectrometer from the axis of the crystal, before the lines are recorded (the base states the distance when today's session begins); the pair-0 D slides the clamp of a retort stand up." + " No C and no K (see NO_C, NO_K).")

# --- S589 ----------------------------------------------------------------------------------------------------

S589 = _spec(
    "S589", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(45.0, 75.0, 130.0), heldout_values=(60.0, 95.0),
    relevant=rv.RelevantWiring('L', "add", 'The screen moved farther out along the axis, with the grating staying where it is, adds the stretch to the distance from the grating to the screen, so L becomes L + q.'),
    scene_clause='The sash of the fume cupboard beside the bench is set low, and a tall flask will not go in.',
    scene_object_rationale='The sash of the fume cupboard beside the bench is no part of the lamp, the grating or the screen; pulling it up changes only the opening of the cupboard, which has no connection with the spectrum or its spots.',
    scene_refs=('fume cupboard',), target_terms=('lamp', 'grating', 'screen', 'helium', 'hydrogen', 'line', 'spot', 'distance', 'light', 'spacing', 'order', 'wavelength', 'balmer', 'spectrum'),
    pairs=(
        _pair0('before the lamp is lit', 'the screen has been moved farther out along the axis, the grating staying where it is, lengthening the distance by',
               'the sash of the fume cupboard has been pulled up, to fit the tall flask in, opening the sash by',
               'Pulling up the sash of the fume cupboard changes only the cupboard; the lamp, the grating and the screen keep their values.',
               ('The refractive index of the air is taken as one', 'in first order'), 'The R sentence refers to the screen and to the grating before the context introduces them.'),
        _pair1('before the lamp is lit', 'the screen', 'drawn farther out along the axis, the grating staying where it is, lengthening the distance by',
               ('The refractive index of the air is taken as one', 'in first order'),
               "The screen had been drawn farther out along the axis on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further distance of the screen from the grating, before the lamp is lit (the base states the distance when today's session begins); the pair-0 D pulls up the sash of a fume cupboard." + " No C and no K (see NO_C, NO_K).")

# --- S590 ----------------------------------------------------------------------------------------------------

S590 = _spec(
    "S590", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(1.8, 2.1, 4.3), heldout_values=(0.7, 4.2),
    relevant=rv.RelevantWiring('x', "add", 'The viewing slot moved farther downstream along the beam, with the foil staying where it is, adds the stretch to the distance of the slot from the foil, so x becomes x + q.'),
    scene_clause='An alignment telescope stands on a stand beside the bench, and its cross-hairs are out of focus.',
    scene_object_rationale='The alignment telescope on its stand beside the bench is no part of the foil, the ions or the viewing slot; drawing out its focusing tube changes only the focus of the telescope, which has no connection with the beat of the light.',
    scene_refs=('alignment telescope',), target_terms=('ion', 'foil', 'beam', 'beat', 'cycle', 'level', 'slot', 'fine', 'structure', 'phase', 'splitting', 'distance', 'flight', 'hydrogen'),
    pairs=(
        _pair0('before the beam is switched on', 'the viewing slot has been moved farther downstream along the beam, the foil staying where it is, lengthening the flight by',
               'the focusing tube of the alignment telescope beside the bench has been drawn out, to bring its cross-hairs into focus, lengthening it by',
               'Drawing out the focusing tube of the alignment telescope changes only the telescope; the foil, the ions and the viewing slot keep their values.',
               ('infinitely heavy nuclei', 'with no force on them'), 'The R sentence refers to the viewing slot and to the foil before the context introduces them.'),
        _pair1('before the beam is switched on', 'the viewing slot', 'shifted farther downstream along the beam, the foil staying where it is, lengthening the flight by',
               ('infinitely heavy nuclei', 'with no force on them'),
               "The viewing slot had been shifted farther downstream on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b19: " + "R is a further distance of the viewing slot from the foil in a beam-foil experiment, before the beam is switched on (the base states the distance when today's session begins); the pair-0 D draws out the focusing tube of an alignment telescope (wave-18 review; base now states the flight path is free of any electric or magnetic field)." + " No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S581, S582, S583, S584, S585, S586, S587, S588, S589, S590)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S581': 'The photon rate follows from the line, the fraction of the power sent out as light and the setting of the supply, all of which survive; the Planck constant and the speed of light enter the photon energy and do not cancel, and no quantity cancels for a physical reason.',
    'S582': 'The X-ray power follows from the atomic number, the voltage, the beam current and the constant of the efficiency law, all of which survive; the voltage enters both the efficiency and the beam power, so that it appears squared and does not cancel.',
    'S583': 'The frequency follows from the quantum numbers of the level, the field for each ampere, the current, the Bohr magneton and the Planck constant, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S584': 'The ratio follows from the angle alone; the common constant of proportionality of the three components cancels in the ratio, but it is not a quantity of the problem, so no quantity can be offered as a cancelling one.',
    'S585': 'The voltage follows from the spacing, the glancing angle and the constants h, c and e, all of which survive; the order two is a fixed number and no quantity cancels for a physical reason.',
    'S586': 'The ratio follows from the temperature, the Rydberg energy and the Boltzmann constant, all of which survive; the number of atoms in the lowest level is the reference of the ratio, not a quantity that cancels.',
    'S587': 'The frequency follows from the field of the pair, the quantum numbers and the constants of the fine structure and of the Zeeman effect, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S588': 'The arc follows from the atomic number, the Rydberg energy, the product h c, the plane spacing and the radius of the counter, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S589': 'The distance between the spots follows from the level, the constants of the Rydberg formula, the masses, the line spacing of the grating and the distance of the screen, all of which survive; the mass of the electron does not cancel, since it enters through the reduced mass of each atom.',
    'S590': 'The number of cycles follows from the nuclear charge, the quantum numbers, the constants, the speed of the ions and the distance of the slot, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
}
NO_K: dict[str, str] = {
    'S581': 'The Rydberg formula for hydrogen and the stated fraction of the power are the laws used; no quantity of the problem selects another exact law on the whole complement of a regime.',
    'S582': 'The efficiency law of the tube is an empirical law with a stated constant; a tube at a far higher voltage has another law, but it has no closed form in the stated quantities, and no quantity of the problem selects it.',
    'S583': 'The linear Zeeman law holds when the Zeeman energy is far below the fine-structure splitting; the Paschen-Back regime beyond it has other energies, but they are not given by one exact law on the whole complement of the weak-field condition, so a K would be fake.',
    'S584': 'The angular distributions of the components are exact for the dipole radiation of the transition at every angle; no quantity of the problem selects another exact law.',
    'S585': 'Bragg reflection in second order and the law of the shortest wavelength are exact for every angle of the problem; no quantity selects another exact law.',
    'S586': 'The Boltzmann law of the populations holds for every temperature of the problem, and the ionisation of the atoms at higher temperatures is outside the question, which compares two levels; no quantity selects another exact law.',
    'S587': 'The weak-field law of the Zeeman shifts is the stated law, and the stronger fields have energies with no single exact law on the whole complement of the weak-field condition, so a K would be fake.',
    'S588': 'Moseley\'s law with the screening constant one and Bragg\'s law are the stated laws; every line of the batch is reflected in first order, and no quantity of the problem selects another exact law.',
    'S589': 'The Rydberg formula with the reduced mass and the grating equation in first order are exact for the stated lines; a line beyond the first order is not a regime of any quantity, so no K is claimed.',
    'S590': 'The splitting formula and the constant speed of the ions are the stated laws; no quantity of the problem selects another exact law.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S581': (('how many photons does the lamp send out', 'photons does the lamp send out'), ('N', 'number', 'n')),
    'S582': (('what power does the tube send out as x-rays', 'power does the tube send out'), ('Px', 'power', 'p')),
    'S583': (('at what frequency does the radio-frequency radiation resonate', 'frequency does the radio-frequency radiation resonate'), ('f', 'frequency')),
    'S584': (('what is the ratio of the intensity of the π component', 'ratio of the intensity of the π component'), ('rt', 'ratio', 'r')),
    'S585': (('what is the lowest tube voltage', 'lowest tube voltage'), ('Vm', 'voltage', 'v')),
    'S586': (('how many atoms are in the level of number two', 'atoms are in the level of number two'), ('ra', 'number', 'n')),
    'S587': (('by what percentage does the field of the coils raise the frequency', 'percentage does the field of the coils raise the frequency'), ('pc', 'percentage', 'p')),
    'S588': (('what distance along its circle does the counter move', 'distance along its circle does the counter move'), ('s', 'distance')),
    'S589': (('what is the distance on the screen between', 'distance on the screen between'), ('dy', 'distance', 'd')),
    'S590': (('through how many cycles has the phase of the beat gone', 'how many cycles has the phase of the beat gone'), ('Nc', 'number', 'n')),
}
