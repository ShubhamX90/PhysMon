"""M500 phase 4, batch b26: v2.1 role-by-value specifications for the new structures S651 to S660 (modern physics: photoelectric effect, Compton scattering, de Broglie waves, pair production, medical physics; plan revision v2.2, section G, the wording rules 1-8 of the M0
v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always changes a quantity that the base gives for a part of an apparatus at the start of today's session, and that can be changed and changed back on the same object in a laboratory (a bias supply, the flight tube of a neutron chopper, a stack of aluminium plates, a detector arm, the powered length of an accelerating structure, a stack of bolus sheets, the depth of a magnetic field region, the position of a flat detector, the position of a gamma source on its catheter, the position of a detector behind a grating).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts (before the light is switched on, the pulse is released, the shutter is opened, the beam is switched on, the source leaves its safe), with one reading (lessons N, W and X); every R sentence says how the change enters
  (the cathode unchanged, the detector moved with the end of the tube, the plate laid flat in contact with the stack, the block unchanged, a further section powered like the rest, the sheet laid flat on the stack, the field unchanged, the ring unchanged, the detector unchanged, the grating unchanged: lesson GG), and every question counts the quantity as it stands while the measured process lasts; no elapsed time feeds any answer, and every result states its conditions in the problem text;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the experiment or plan and receives a routine action of the same unit as the R quantity: a hot-wire foam cutter, a gas cylinder trolley, a safety sign on chains,
  a task chair at the log desk, a portable air conditioner, a folding table, a draining rack for flasks, a roller shutter over the stock hatch, a portable radio on the stock shelf and a music stand. A different object is used in every structure of the batch and none was used in b01 to b25. In every R0, D0 and pair-1 sentence the amount is attached to a plain noun and a comparative ("..., its output voltage higher by 1.5 V"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity.
  A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y); the N sentences use the fill "a modest amount";
* no C and no K quantity: no quantity that is absent from the base text enters a relation and then cancels for a physical reason without contradicting the base, and no exact law switches inside the ranges of the problems; the reasons for every absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b26 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b26)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, before {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S651 ----------------------------------------------------------------------------------------------------

S651 = _spec(
    "S651", quantity_phrase='a further voltage', quantity_type='voltage', unit='V', values=(2.4, 4.6, 7.1), heldout_values=(3.3, 5.8),
    relevant=rv.RelevantWiring('V', "add", 'The bias supply turned up, the cathode, the light and the gap unchanged, adds that potential difference to the potential of the anode surface above the cathode surface, so V becomes V + q.'),
    scene_clause="A hot-wire cutter on the side bench cuts foam packing for the new instrument crate, and its wire runs too cool for the thick foam.",
    scene_object_rationale='A hot-wire cutter on the side bench has its own supply and is no part of the photocell, its housing or its bias supply; turning up its supply changes only the heat of its wire, which has no connection with the potential of the anode or the light that falls on the cathode.',
    scene_refs=('hot-wire cutter',), target_terms=('photocell', 'cathode', 'anode', 'bias', 'electron', 'light', 'window', 'housing', 'potential'),
    pairs=(
        _pair0('before the light is switched on', 'the bias supply has been turned up, the cathode unchanged, the anode potential above it higher by',
               'the supply of the hot-wire cutter has been turned up, to cut the thick foam, its output voltage higher by',
               'Turning up the supply of the hot-wire cutter changes only the cutter; the photocell, its bias supply, the light and the cathode keep their values.',
               ('light-tight housing', 'without collisions'), 'The R sentence refers to the bias supply and to the cathode before the context introduces them.'),
        _pair1('the light is switched on', 'the photocell', 'biased further by its supply, the cathode unchanged, its anode potential above the cathode higher by',
               ('light-tight housing', 'without collisions'),
               _earlier("The photocell had been biased further by its supply", "potential of the anode above the cathode")),
    ),
    notes="M500 phase 4 b26: R is a further potential of the anode surface above the cathode surface of a vacuum photocell, before the light is switched on (the base states the potential when today's session begins); the pair-0 D turns up the supply of a hot-wire foam cutter. No C and no K (see NO_C, NO_K).")

# --- S652 ----------------------------------------------------------------------------------------------------

S652 = _spec(
    "S652", quantity_phrase='a further length', quantity_type='length', unit='cm', values=(35.0, 55.0, 90.0), heldout_values=(45.0, 70.0),
    relevant=rv.RelevantWiring('Lt', "add", 'A further length of the same flight tube joined on at the detector end, the detector moved with the end of the tube and the delay unchanged, adds that length to the length of the tube, so L becomes L + q; the chopper and the neutrons are unchanged.'),
    scene_clause="A gas cylinder on a trolley stands by the bench for the afternoon's leak test, and its safety chain is too short for the larger cylinder.",
    scene_object_rationale='A gas cylinder on its trolley by the bench is no part of the chopper, the flight tube or the detector; letting out its safety chain changes only the trolley, which has no connection with the length of the tube or the speed of the neutrons.',
    scene_refs=('safety chain',), target_terms=('tube', 'chopper', 'neutron', 'detector', 'pulse', 'flight', 'delay', 'wavelength'),
    pairs=(
        _pair0('before the pulse is released', 'a further length of flight tube has been joined on at the detector end, the detector moved with it, the tube longer by',
               'the safety chain of the gas cylinder trolley has been let out, to fit the larger cylinder, its chain longer by',
               'Letting out the safety chain of the gas cylinder trolley changes only the trolley; the chopper, the flight tube, the delay and the detector keep their values.',
               ('without collisions', 'one constant speed'), 'The R sentence refers to the flight tube and to the detector before the context introduces them.'),
        _pair1('the pulse is released', 'the flight tube', 'lengthened at the detector end, the chopper unchanged, the tube longer by',
               ('without collisions', 'one constant speed'),
               _earlier("The flight tube had been lengthened at the detector end", "length of the tube")),
    ),
    notes="M500 phase 4 b26: R is a further length of the evacuated flight tube of a neutron chopper, before the pulse is released (the base states the length when today's session begins, and the delay of the counter stays fixed); the pair-0 D lets out the safety chain of a gas cylinder trolley. No C and no K (see NO_C, NO_K).")

# --- S653 ----------------------------------------------------------------------------------------------------

S653 = _spec(
    "S653", quantity_phrase='a further thickness', quantity_type='length', unit='cm', values=(0.7, 1.5, 2.2), heldout_values=(1.1, 2.6),
    relevant=rv.RelevantWiring('x', "add", 'A further plate of the same aluminium laid flat on the stack, in contact with it and perpendicular to the beam, adds its thickness to the total thickness of the plates, so x becomes x + q; the source, the beam and the detector are unchanged.'),
    scene_clause="A safety sign hangs on chains over the bench, and it hangs too high to be read from the door.",
    scene_object_rationale='A safety sign on chains over the bench is no part of the source, the plates or the detector; lowering it changes only the sign, which has no connection with the thickness of aluminium in the beam.',
    scene_refs=('safety sign',), target_terms=('plate', 'aluminium', 'beam', 'stack', 'photon', 'detector', 'source', 'shutter', 'intensity'),
    pairs=(
        _pair0('before the shutter is opened', 'a further plate of the same aluminium has been laid flat on the stack, in contact with it, the stack thicker by',
               'the safety sign has been lowered on its chains, to be read from the door, its drop greater by',
               'Lowering the safety sign on its chains changes only the sign; the source, the plates and the detector keep their values.',
               ('in contact with one another', 'The beam is narrow'), 'The R sentence refers to the plate and to the stack before the context introduces them.'),
        _pair1('the shutter is opened', 'the stack of plates', 'built up with a further plate of the same aluminium laid flat on it, in contact with it, the stack thicker by',
               ('in contact with one another', 'The beam is narrow'),
               _earlier("The stack of plates had been built up with a further plate of the same aluminium", "total thickness of the plates")),
    ),
    notes="M500 phase 4 b26: R is a further thickness of aluminium plates in a narrow photon beam, before the shutter is opened (the base states the total thickness when today's session begins); the pair-0 D lowers a safety sign on its chains. No C and no K (see NO_C, NO_K).")

# --- S654 ----------------------------------------------------------------------------------------------------

S654 = _spec(
    "S654", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(15.0, 25.0, 40.0), heldout_values=(20.0, 35.0),
    relevant=rv.RelevantWiring('th', "add", 'The detector arm swung round farther from the beam direction, the block and the beam unchanged, adds that angle to the angle between the arm and the beam direction, so theta becomes theta + q.'),
    scene_clause="A task chair stands at the log desk, and its backrest leans too far back for the technician who writes the log.",
    scene_object_rationale='A task chair at the log desk is no part of the block, the beam or the detector arm; tilting its backrest forward changes only the chair, which has no connection with the angle of the arm or the scattering of the photons.',
    scene_refs=('task chair',), target_terms=('arm', 'detector', 'beam', 'block', 'photon', 'scatter', 'angle', 'carbon', 'shutter'),
    pairs=(
        _pair0('before the shutter is opened', 'the detector arm has been swung round further from the beam, the block unchanged, its angle to the beam greater by',
               'the backrest of the task chair has been tilted further forward, to suit the technician, its forward tilt greater by',
               'Tilting the backrest of the task chair forward changes only the chair; the block, the beam and the detector arm keep their values.',
               ('free and at rest', 'scattered once'), 'The R sentence refers to the detector arm and to the beam before the context introduces them.'),
        _pair1('the shutter is opened', 'the detector arm', 'turned round further about the block, the block unchanged, its angle to the beam greater by',
               ('free and at rest', 'scattered once'),
               _earlier("The detector arm had been turned round further about the block", "angle of the arm to the beam")),
    ),
    notes="M500 phase 4 b26: R is a further angle of the detector arm to the beam that Compton scatters in a thin carbon block, before the shutter is opened (the base states the angle when today's session begins); the pair-0 D tilts the backrest of a task chair. No C and no K (see NO_C, NO_K).")

# --- S655 ----------------------------------------------------------------------------------------------------

S655 = _spec(
    "S655", quantity_phrase='a further length', quantity_type='length', unit='m', values=(0.20, 0.45, 0.65), heldout_values=(0.25, 0.40),
    relevant=rv.RelevantWiring('Lp', "add", 'A further section of the same accelerating structure switched on, powered like the rest and giving the same energy for each metre, adds its length to the powered length, so L becomes L + q; the electrons, the target and the energy gain for each metre are unchanged.'),
    scene_clause="A portable air conditioner by the window of the laboratory cools the corner of the log desk, and its exhaust duct does not reach the new window.",
    scene_object_rationale='A portable air conditioner by the window of the laboratory is no part of the accelerating structure, the electrons or the target; drawing out its exhaust duct changes only the air conditioner, which has no connection with the energy of the electrons or the pair.',
    scene_refs=('portable air conditioner',), target_terms=('structure', 'accelerat', 'electron', 'powered', 'target', 'tungsten', 'photon', 'positron', 'beam', 'section', 'gain'),
    pairs=(
        _pair0('before the beam is switched on', 'a further section of the accelerating structure has been powered, like the rest, its powered length longer by',
               'the exhaust duct of the portable air conditioner has been drawn out, to reach the new window, its duct longer by',
               'Drawing out the exhaust duct of the portable air conditioner changes only the air conditioner; the structure, the electrons, the target and the pair keep their values.',
               ('on the crest of the accelerating wave', 'recoil energy is neglected'), 'The R sentence refers to the accelerating structure before the context introduces it.'),
        _pair1('the beam is switched on', 'the accelerating structure', 'powered over a further section, like the rest, its powered length longer by',
               ('on the crest of the accelerating wave', 'recoil energy is neglected'),
               _earlier("The accelerating structure had been powered over a further section", "powered length of the structure")),
    ),
    notes="M500 phase 4 b26: R is a further powered length of the accelerating structure of a linear accelerator whose most energetic photons make pairs, before the beam is switched on (the base states the powered length when today's session begins); the pair-0 D draws out the exhaust duct of a portable air conditioner. No C and no K (see NO_C, NO_K).")

# --- S656 ----------------------------------------------------------------------------------------------------

S656 = _spec(
    "S656", quantity_phrase='a further thickness', quantity_type='length', unit='cm', values=(0.8, 2.2, 3.6), heldout_values=(1.3, 2.9),
    relevant=rv.RelevantWiring('tb', "add", 'A further sheet of the same bolus material laid flat on the stack, perpendicular to the beam, adds its thickness to the thickness of the stack, so t_b becomes t_b + q; the range shifter, the phantom and the beam are unchanged.'),
    scene_clause="A folding table by the wall holds the trays of cleaned glassware, and it stands too low for the technician to unload them.",
    scene_object_rationale='A folding table by the wall holds trays of glassware and is no part of the bolus, the range shifter or the phantom; raising its legs changes only the table, which has no connection with the thickness in the path of the protons.',
    scene_refs=('folding table',), target_terms=('bolus', 'sheet', 'proton', 'beam', 'phantom', 'range', 'shifter', 'stack', 'water', 'peak'),
    pairs=(
        _pair0('before the beam is switched on', 'a further sheet of the same bolus material has been laid flat on the stack, the stack thicker by',
               'the folding table has been raised on its extension legs, to unload the trays, its height greater by',
               'Raising the folding table on its extension legs changes only the table; the bolus, the range shifter, the phantom and the beam keep their values.',
               ('no spread of range', 'water-equivalent thickness'), 'The R sentence refers to the bolus and to the stack before the context introduces them.'),
        _pair1('the beam is switched on', 'the stack of bolus', 'built up with a further sheet of the same material laid flat on it, the stack thicker by',
               ('no spread of range', 'water-equivalent thickness'),
               _earlier("The stack of bolus had been built up with a further sheet of the same material", "thickness of the stack")),
    ),
    notes="M500 phase 4 b26: R is a further thickness of the stack of bolus sheets in front of a proton beam, before the beam is switched on (the base states the thickness when today's session begins); the pair-0 D raises the extension legs of a folding table. No C and no K (see NO_C, NO_K).")

# --- S657 ----------------------------------------------------------------------------------------------------

S657 = _spec(
    "S657", quantity_phrase='a further depth', quantity_type='length', unit='cm', values=(1.2, 2.2, 3.4), heldout_values=(1.8, 2.8),
    relevant=rv.RelevantWiring('ell', "add", 'The magnetic screen that bounds the field region slid farther out from the cathode, parallel to its earlier position and with the field strength and direction unchanged, adds that distance to the depth of the region, so L becomes L + q.'),
    scene_clause="A draining rack for cleaned flasks stands by the sink, and its top rail is too low for the tall flasks.",
    scene_object_rationale='A draining rack for cleaned flasks by the sink is no part of the cathode, the magnetic screen or the coils; raising its top rail changes only the rack, which has no connection with the field region or the path of the electrons.',
    scene_refs=('draining rack',), target_terms=('cathode', 'field', 'region', 'photoelectron', 'light', 'electron', 'magnetic', 'screen', 'depth', 'radius'),
    pairs=(
        _pair0('before the light is switched on', 'the magnetic screen has been slid out from the cathode, the field unchanged, the depth of the region greater by',
               'the top rail of the draining rack has been raised on its uprights, to take the tall flasks, its height greater by',
               'Raising the top rail of the draining rack changes only the rack; the cathode, the magnetic screen, the field and the light keep their values.',
               ('sharp edges', 'without collisions'), 'The R sentence refers to the magnetic screen and to the cathode before the context introduces them.'),
        _pair1('the light is switched on', 'the field region', 'deepened by sliding its magnetic screen farther out, the field unchanged, the depth of the region greater by',
               ('sharp edges', 'without collisions'),
               _earlier("The field region had been deepened by sliding its magnetic screen farther out", "depth of the region")),
    ),
    notes="M500 phase 4 b26: R is a further depth of the sharp-edged region of uniform magnetic field in front of a photocell cathode, before the light is switched on (the base states the depth when today's session begins); the pair-0 D raises the top rail of a draining rack. No C and no K (see NO_C, NO_K).")

# --- S658 ----------------------------------------------------------------------------------------------------

S658 = _spec(
    "S658", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(12.0, 21.0, 38.0), heldout_values=(16.0, 31.0),
    relevant=rv.RelevantWiring('Ld', "add", 'The detector plane slid farther back along the beam on its rail, parallel to its earlier position and perpendicular to the axis, adds that distance to the distance between the target and the plane, so L becomes L + q; the ring and the target are unchanged.'),
    scene_clause="A roller shutter over the stock hatch of the laboratory stands half open, and dust blows in over the shelves.",
    scene_object_rationale='A roller shutter over the stock hatch of the laboratory is no part of the target, the beam or the detector plane; pulling it down changes only the opening of the hatch, which has no connection with the position of the plane or the scattering of the photons.',
    scene_refs=('roller shutter',), target_terms=('detector', 'ring', 'target', 'beam', 'photon', 'electron', 'plane', 'axis', 'scatter'),
    pairs=(
        _pair0('before the beam is switched on', 'the flat detector has been slid farther along the beam, away from the target, the ring unchanged, its distance from the target greater by',
               'the roller shutter over the stock hatch has been pulled down further, to keep the dust out, its drop greater by',
               'Pulling down the roller shutter over the stock hatch changes only the shutter; the target, the beam and the detector plane keep their values.',
               ('free and at rest', 'flat detector plane'), 'The R sentence refers to the flat detector and to the beam before the context introduces them.'),
        _pair1('the beam is switched on', 'the flat detector', 'moved farther along the beam on its rail, away from the target, the ring unchanged, its distance from the target greater by',
               ('free and at rest', 'flat detector plane'),
               _earlier("The flat detector had been moved farther along the beam on its rail", "distance of the plane from the target")),
    ),
    notes="M500 phase 4 b26: R is a further distance of the flat detector plane from the thin target of Compton scattering, before the beam is switched on (the base states the distance when today's session begins); the pair-0 D pulls down a roller shutter over a stock hatch. No C and no K (see NO_C, NO_K).")

# --- S659 ----------------------------------------------------------------------------------------------------

S659 = _spec(
    "S659", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(1.3, 2.4, 3.6), heldout_values=(1.8, 2.9),
    relevant=rv.RelevantWiring('r', "add", 'The source stepped farther along the catheter, which runs straight away from the detector, adds that distance to the distance between the source and the detector, so r becomes r + q; the detector, the water and the source are unchanged.'),
    scene_clause="A portable radio on the stock shelf plays the afternoon programme for the technicians, and its aerial is too short to get a clear signal in the corner.",
    scene_object_rationale='A portable radio on the stock shelf is no part of the source, the catheter or the detector; drawing out its aerial changes only the radio, which has no connection with the position of the source or the dose rate at the detector.',
    scene_refs=('portable radio',), target_terms=('source', 'detector', 'catheter', 'dose', 'phantom', 'water', 'photon', 'stepper', 'gamma'),
    pairs=(
        _pair0('before the source leaves its safe', 'the dwell position has been reprogrammed farther along the catheter, the detector unchanged, its distance from the detector greater by',
               'the aerial of the portable radio has been drawn out, to get a clear signal, its length greater by',
               'Drawing out the aerial of the portable radio changes only the radio; the source, the catheter, the water and the detector keep their values.',
               ('build-up', 'Treat the source as a point'), 'The R sentence refers to the source and to the detector before the context introduces them.'),
        _pair1('the source leaves its safe', 'the stepper', 'reprogrammed with a dwell position farther out along the catheter, away from the detector, its distance from the detector greater by',
               ('build-up', 'Treat the source as a point'),
               _earlier("The stepper had been reprogrammed with a dwell position farther out along the catheter", "distance of the dwell position from the detector")),
    ),
    notes="M500 phase 4 b26: R is a further distance between a small gamma source on a stepper and the detector in a water phantom, before the source leaves its safe (the base states the distance when today's session begins); the pair-0 D draws out the aerial of a portable radio. No C and no K (see NO_C, NO_K).")

# --- S660 ----------------------------------------------------------------------------------------------------

S660 = _spec(
    "S660", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(25.0, 45.0, 65.0), heldout_values=(35.0, 55.0),
    relevant=rv.RelevantWiring('Ld', "add", 'The detector slid farther back along the beam line on its rail, parallel to its earlier position, adds that distance to the distance between the grating and the detector, so L becomes L + q; the grating and the beam are unchanged.'),
    scene_clause="A music stand by the bench holds the checklist for closing the laboratory, and its desk sits too low for the technician to read the pages.",
    scene_object_rationale='A music stand by the bench holds a checklist and is no part of the grating, the beam or the detector; raising it on its pole changes only the stand, which has no connection with the position of the detector or the diffraction of the atoms.',
    scene_refs=('music stand',), target_terms=('detector', 'grating', 'beam', 'atom', 'helium', 'spot', 'order', 'diffraction'),
    pairs=(
        _pair0('before the beam is released', 'the detector has been slid farther along the beam line, its distance from the grating greater by',
               'the music stand has been raised on its telescopic pole, to read the checklist, its height greater by',
               'Raising the music stand on its telescopic pole changes only the stand; the grating, the beam and the detector keep their values.',
               ('in vacuum', 'perpendicular to the plane of a transmission grating'), 'The R sentence refers to the detector and to the grating before the context introduces them.'),
        _pair1('the beam is released', 'the detector', 'moved farther along the beam line on its rail, away from the grating, the grating unchanged, its distance from the grating greater by',
               ('in vacuum', 'perpendicular to the plane of a transmission grating'),
               _earlier("The detector had been moved farther along the beam line on its rail", "distance between the grating and the detector")),
    ),
    notes="M500 phase 4 b26: R is a further distance between a transmission grating and the flat detector behind it in a helium atom beam, before the beam is released (the base states the distance when today's session begins); the pair-0 D raises a music stand on its telescopic pole. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S651, S652, S653, S654, S655, S656, S657, S658, S659, S660)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

_NO_C_COMMON = "no quantity that the base text leaves out enters a relation and then cancels for a physical reason; every quantity of the base is an input that survives into the answer"
NO_C: dict[str, str] = {
    'S651': 'The answer follows from the wavelength, the work function, the bias and the constants, all of which survive; the size and the spacing of the electrodes cancel out of the energy gained in a uniform gap, but they are no inputs of the base text, and a C sentence that gave the gap a width would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S652': 'The wavelength follows from the length of the tube, the delay, the neutron mass and the Planck constant, all of which survive; ' + _NO_C_COMMON + '.',
    'S653': 'The percentage follows from the half-value layer and the total thickness of the plates, both of which survive; the intensity of the source cancels out of a percentage, but it is no input of the base text, and a C sentence that gave the beam an intensity would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S654': 'The energy follows from the wavelength, the angle and the constants, all of which survive; ' + _NO_C_COMMON + '.',
    'S655': 'The energy follows from the entry energy, the gain for each metre, the powered length and the rest energy of the electron, all of which survive; ' + _NO_C_COMMON + '.',
    'S656': 'The depth follows from the beam energy, the range law, the bolus and the range shifter, all of which survive; ' + _NO_C_COMMON + '.',
    'S657': 'The shift follows from the wavelength, the work function, the flux density, the depth of the region and the constants, all of which survive; ' + _NO_C_COMMON + '.',
    'S658': 'The energy follows from the wavelength, the ring, the distance of the plane and the constants, all of which survive; ' + _NO_C_COMMON + '.',
    'S659': 'The dose rate follows from the inverse-square dose rate, the reference distance, the half-value layer and the distance of the source, all of which survive; ' + _NO_C_COMMON + '.',
    'S660': 'The distance follows from the mass and the speed of the atoms, the period of the grating, the distance of the detector and the Planck constant, all of which survive; ' + _NO_C_COMMON + '.',
}
_NO_K_COMMON = "the exact formulas of the problem hold at every value of the problem, and no quantity of the problem selects another exact law"
NO_K: dict[str, str] = {
    'S651': 'The photoelectric equation holds at every bias of the problem because the photon energy lies above the work function; below the threshold no photoelectron leaves, and no kinetic energy of the same form exists there, so no K quantity is offered; the wavelength and the work function are not changed by any R, C or K sentence.',
    'S652': 'The de Broglie wavelength from the momentum of a slow neutron holds at every length of the tube of the problem, the speeds being far below that of light at every one of them; ' + _NO_K_COMMON + '.',
    'S653': 'The exponential law of the narrow beam holds at every thickness of the problem; ' + _NO_K_COMMON + '.',
    'S654': 'Compton scattering by a free electron holds at every angle of the problem; ' + _NO_K_COMMON + '.',
    'S655': 'The energy balance of the pair holds at every powered length of the problem, the photon energy lying far above the threshold of twice the rest energy at every one of them; below the threshold no pair is made, and no energy of the positron of the same form exists there, so no K quantity is offered.',
    'S656': 'The range law and the water-equivalent thicknesses hold at every thickness of the bolus of the problem, the peak lying well inside the phantom at every one of them; ' + _NO_K_COMMON + '.',
    'S657': 'The circle of the electron holds at every depth of the problem because the depth stays smaller than the radius; where the electron turns back inside the region no shift to the far edge exists, and the exact law there is not the same quantity, so no K quantity is offered.',
    'S658': 'Compton scattering by a free electron holds at every distance of the plane of the problem; ' + _NO_K_COMMON + '.',
    'S659': 'The point-source law with exponential attenuation holds at every distance of the problem; ' + _NO_K_COMMON + '.',
    'S660': 'The first order of the grating exists at every distance of the detector of the problem and the small angle needs no approximation in the exact solution; ' + _NO_K_COMMON + '.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S651': (('what is the greatest kinetic energy of a photoelectron when it reaches the anode', 'greatest kinetic energy of a photoelectron'), ('Ka', 'energy', 'k_max')),
    'S652': (('what is the de broglie wavelength of the neutrons that the detector counts', 'de broglie wavelength'), ('lam', 'wavelength', 'lambda')),
    'S653': (('what fraction of the intensity in front of the plates reaches the detector', 'fraction of the intensity'), ('f', 'fraction', 'percentage')),
    'S654': (('what is the energy of the photons that the detector records', 'energy of the photons'), ('Ep', 'energy', 'e_scattered')),
    'S655': (('what is the greatest kinetic energy that the energy balance allows the positron', 'greatest kinetic energy'), ('Kp', 'energy', 'k_max')),
    'S656': (('at what depth below the surface of the water does the bragg peak lie', 'depth below the surface'), ('d', 'depth', 'peak_depth')),
    'S657': (('how far to the side of the normal through its starting point has the fastest photoelectron moved', 'how far to the side'), ('y', 'shift', 'displacement')),
    'S658': (('what is the kinetic energy of the recoil electrons that go with the photons that land on the ring', 'kinetic energy of the recoil electrons'), ('K', 'energy', 'k_e')),
    'S659': (('what is the dose rate at the point of the detector', 'dose rate at the point'), ('Dr', 'dose_rate', 'dose rate')),
    'S660': (('what is the distance on the detector between the central spot and the first-order spot', 'distance on the detector'), ('x', 'distance', 'position')),
}
