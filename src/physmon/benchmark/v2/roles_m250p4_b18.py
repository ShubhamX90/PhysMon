"""M500 phase 4, batch b18: v2.1 role-by-value specifications for the new structures S571 to S580 (particle physics: relativistic kinematics, thresholds, decays, cross-sections and rates, detectors; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further planned time of data taking, a further pressure of the gas in the counter,
  a further length of the tube, a further length of the flight path, a further distance of the detector plane, a further thickness of the paddle, a further planned time of the exposure, a further length of the window, a further angle of the detector arm, a further distance of the calorimeter plane).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the session, before the measured process starts, with one reading (lessons N, W and X); every R sentence says how the addition
  enters (the luminosity staying at its value, more of the same gas at the same temperature, a further length of the same tube with the same gas and wire, the second counter moved to the new end, the radiator staying where it is, a plate of the same scintillator in perfect optical contact, the
  fissions and the detector unchanged, the opening of the window staying where it is, the beam and the target staying where they are, the decay point staying where it is: lesson GG), and every question counts the quantity as it stands while the measured process lasts;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than
  the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: the timer of a hotplate, the tyre of a hand truck, the cooling-water hose of a spare power supply, a cable tray, a monitor on a slide rail, the foam under a keyboard tray,
  a tray of plates in an incubator, the sweep of an oscilloscope, the lid of an equipment crate, a rope barrier. A different object is used in every structure of the batch and none was used in b01 to b17. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity and no K quantity (see `NO_C` and `NO_K`): the problems of this kind have no real cancellation, and no quantity of any of them selects another exact law that holds on the whole complement of a regime predicate.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b18 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b18)", **fields)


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

# --- S571 ----------------------------------------------------------------------------------------------------

S571 = _spec(
    "S571", quantity_phrase='a further time', quantity_type='time', unit='h', values=(5.5, 10.0, 12.0), heldout_values=(3.5, 5.0),
    relevant=rv.RelevantWiring('t', "add", 'The data taking planned to go on for a further time, with the luminosity staying at its constant value for the added time, adds that time to the planned length of the period of data taking, so t becomes t + q.'),
    scene_clause='A hotplate on the side bench is warming a beaker of agar, and its timer will switch it off too soon.',
    scene_object_rationale='A hotplate on the side bench warms a beaker of agar and is no part of the collider, its beams or the detector; winding its timer on changes only how long the agar is kept warm, which has no connection with the events that are produced or recorded.',
    scene_refs=('hotplate',), target_terms=('event', 'collid', 'luminosity', 'detector', 'cross-section', 'data', 'record', 'beam', 'efficien', 'produce'),
    pairs=(
        _pair0_by('before the data taking starts', 'the planned period of data taking has been lengthened, with the luminosity staying at its constant value for the added time, by',
                  'the timer of the hotplate on the side bench has been wound on, to keep the agar warm for longer, extending the warming by',
                  'Winding on the timer of the hotplate changes only the hotplate and the agar; the collider, the planned period of data taking and the events recorded keep their values.',
                  ('throughout the period of data taking', 'without a break'), 'The R sentence refers to the period of data taking and to the luminosity before the context introduces them.'),
        _pair1_by('before the data taking starts', 'the period of data taking', 'lengthened in the plan, with the luminosity staying at its constant value for the added time, by',
                  ('throughout the period of data taking', 'without a break'),
                  "The period of data taking had been lengthened in the plan on an earlier day, for one run, which is over; the length planned when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further planned time of data taking at constant luminosity, before the data taking starts (the base states the planned length when today's session begins); the pair-0 D winds on the timer of a hotplate (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S572 ----------------------------------------------------------------------------------------------------

S572 = _spec(
    "S572", quantity_phrase='a further pressure', quantity_type='pressure', unit='bar', values=(0.6, 0.8, 1.5), heldout_values=(1.0, 1.6),
    relevant=rv.RelevantWiring('P', "add", 'More of the same gas let into the counter at the same temperature and in the same volume raises the pressure of the gas by the added pressure, so P becomes P + q.'),
    scene_clause='A hand truck for equipment cases stands by the door of the bay, and its pneumatic tyre is soft.',
    scene_object_rationale='A hand truck by the door of the bay carries equipment cases and is no part of the counter, its gas or the beam of pions; pumping up its tyre changes only the hand truck, which has no connection with the refractive index of the gas or the light that pions give.',
    scene_refs=('hand truck',), target_terms=('gas', 'counter', 'pion', 'cherenkov', 'momentum', 'refractive', 'index', 'light', 'threshold', 'beam', 'carbon'),
    pairs=(
        _pair0_by('before the beam is switched on', 'more of the same gas has been let into the counter, the temperature and the volume staying as they are, bringing the pressure up by',
                  'the tyre of the hand truck by the door has been pumped up, to take the weight of the cases, bringing its pressure up by',
                  'Pumping up the tyre of the hand truck changes only the hand truck; the counter, its gas and the pions keep their values.',
                  ('at the same temperature throughout', 'n minus one is proportional'), 'The R sentence refers to the counter and to the beam before the context introduces them.'),
        _pair1_by('before the beam is switched on', 'the counter', 'topped up with more of the same gas, the temperature and the volume staying as they are, bringing the pressure up by',
                  ('at the same temperature throughout', 'n minus one is proportional'),
                  "The counter had been topped up with more of the same gas on an earlier day, for one run, which is over; the pressure stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further pressure of the gas in a Cherenkov counter, more of the same gas at the same temperature, before the beam is switched on (the base states the pressure when today's session begins); the pair-0 D pumps up the tyre of a hand truck (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S573 ----------------------------------------------------------------------------------------------------

S573 = _spec(
    "S573", quantity_phrase='a further length', quantity_type='length', unit='cm', values=(35.0, 55.0, 60.0), heldout_values=(18.0, 30.0),
    relevant=rv.RelevantWiring('x', "add", 'A further length of the same tube, with the same gas and the same wire, joined in line with the active length so that the particle crosses the whole, adds its length to the active length, so x becomes x + q.'),
    scene_clause='A cooling-water hose runs from the power supply on the bench to the tap, and it is too short to reach the tap.',
    scene_object_rationale='A cooling-water hose of a power supply is no part of the tube, its gas or its wire; lengthening it changes only the hose, which has no connection with the particle, the ionisation or the charge on the wire.',
    scene_refs=('cooling-water hose',), target_terms=('gas', 'tube', 'wire', 'track', 'particle', 'ionisation', 'charge', 'pair', 'gain', 'electron', 'beam'),
    pairs=(
        _pair0_by('before the beam is switched on', 'a further length of the same tube, with the same gas and wire, has been joined on in line, lengthening the tube by',
                  'the cooling-water hose of the power supply has been given a further piece, to reach the tap, lengthening the hose by',
                  'Lengthening the cooling-water hose of the power supply changes only the hose; the tube, its gas and its wire keep their values.',
                  ('through the whole active length', 'the same for every electron'), 'The R sentence refers to the tube and to the beam before the context introduces them.'),
        _pair1_by('before the beam is switched on', 'the tube', 'extended with a further piece, with the same gas and wire, joined in line, lengthening it by',
                  ('through the whole active length', 'the same for every electron'),
                  "The tube had been extended with a further piece on an earlier day, for one run, which is over; the active length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further length of the same gas tube joined in line, before the beam is switched on (the base states the active length when today's session begins); the pair-0 D lengthens the cooling-water hose of a power supply (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S574 ----------------------------------------------------------------------------------------------------

S574 = _spec(
    "S574", quantity_phrase='a further length', quantity_type='length', unit='m', values=(6.0, 11.0, 18.0), heldout_values=(8.0, 9.0),
    relevant=rv.RelevantWiring('L', "add", 'A further section of the same straight evacuated pipe joined on at the far end, with the second counter moved to the new far end, adds its length to the flight path, so L becomes L + q.'),
    scene_clause='A cable tray along the side wall of the hall carries the cables to the rack, and it stops short of the rack.',
    scene_object_rationale='A cable tray along the side wall of the hall is no part of the pipe, the counters or the beam; extending it changes only where the cables lie, which has no connection with the flight of the particles.',
    scene_refs=('cable tray',), target_terms=('pion', 'kaon', 'counter', 'beam', 'flight', 'pipe', 'momentum', 'particle', 'arrive', 'path', 'speed', 'time'),
    pairs=(
        _pair0_by('before the beam is switched on', 'a further section of the same pipe has been joined on at the far end, the second counter being moved to the new end, lengthening the path by',
                  'the cable tray along the side wall has been extended with a further section, to carry the cables up to the rack, lengthening the tray by',
                  'Extending the cable tray along the side wall changes only the tray; the pipe, the counters and the particles keep their values.',
                  ('straight evacuated pipe', 'neither is slowed, deflected or lost'), 'The R sentence refers to the pipe and to the beam before the context introduces them.'),
        _pair1_by('before the beam is switched on', 'the flight path', 'extended with a further section of the same straight pipe, the second counter being moved to the new end, lengthening it by',
                  ('straight evacuated pipe', 'neither is slowed, deflected or lost'),
                  "The flight path had been extended with a further section of pipe on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further length of the evacuated flight path, the second counter moved to the new end, before the beam is switched on (the base states the length when today's session begins); the pair-0 D extends a cable tray (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S575 ----------------------------------------------------------------------------------------------------

S575 = _spec(
    "S575", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(35.0, 55.0, 60.0), heldout_values=(18.0, 30.0),
    relevant=rv.RelevantWiring('d', "add", 'The detector plane moved back along the line of the pion, with the radiator staying where it is, adds the stretch to the distance from the radiator to the plane, so d becomes d + q.'),
    scene_clause="A monitor on a slide rail beside the bench shows the plots, but it sits too far from the operator's chair.",
    scene_object_rationale='A monitor on a slide rail beside the bench is no part of the radiator, the pion or the detector plane; drawing it along its rail changes only where the screen stands, which has no connection with the light or the ring.',
    scene_refs=('monitor',), target_terms=('pion', 'radiator', 'ring', 'plane', 'light', 'cherenkov', 'refractive', 'detector', 'beam', 'momentum', 'cone', 'radius'),
    pairs=(
        _pair0_by('before the beam is switched on', 'the detector plane has been moved farther out along the line of the pion, the radiator staying where it is, by',
                  'to put the plots within reach of the operator, the monitor on the slide rail has been drawn farther along it by',
                  'Drawing the monitor along its slide rail changes only the monitor; the radiator, the pion and the detector plane keep their values.',
                  ('goes on in a vacuum', 'perpendicular to the line of the pion'), 'The R sentence refers to the detector plane and to the beam before the context introduces them.'),
        _pair1_by('before the beam is switched on', 'the detector plane', 'drawn farther out along the line of the pion, the radiator staying where it is, by',
                  ('goes on in a vacuum', 'perpendicular to the line of the pion'),
                  "The detector plane had been drawn farther out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further distance of the detector plane from the radiator, the radiator staying where it is, before the beam is switched on (the base states the distance when today's session begins); the pair-0 D draws a monitor along its slide rail (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S576 ----------------------------------------------------------------------------------------------------

S576 = _spec(
    "S576", quantity_phrase='a further thickness', quantity_type='length', unit='mm', values=(1.5, 5.0, 6.0), heldout_values=(2.5, 4.5),
    relevant=rv.RelevantWiring('x', "add", 'A further plate of the same scintillator bonded on behind the paddle in perfect optical contact, crossed by the muon in the same way and with its light reaching the same photosensor with the same fraction, adds its thickness to the thickness of the paddle, so x becomes x + q.'),
    scene_clause='The keyboard tray of the readout computer rests on a foam pad that is too thin for the tray to sit level.',
    scene_object_rationale='The keyboard tray of the readout computer is no part of the paddle, the photosensor or the muons; adding foam under it changes only how the tray sits, which has no connection with the scintillation or the photoelectrons.',
    scene_refs=('keyboard tray',), target_terms=('muon', 'paddle', 'scintillator', 'photon', 'photoelectron', 'probability', 'plate', 'poisson', 'light', 'crossing'),
    pairs=(
        _pair0_by('before the muons start to arrive', 'a further plate of the same scintillator has been bonded on behind the paddle, in perfect optical contact with it, thickening the paddle by',
                  'a further sheet of foam has been laid under the keyboard tray of the readout computer, to bring the tray level, thickening the pad by',
                  'Laying a further sheet of foam under the keyboard tray changes only the tray; the paddle, the photosensor and the muons keep their values.',
                  ('at right angles to its faces', 'Poisson distribution'), 'The R sentence refers to the paddle and to the muons before the context introduces them.'),
        _pair1_by('before the muons start to arrive', 'the paddle', 'given a further plate of the same scintillator, bonded on behind it in perfect optical contact, thickening it by',
                  ('at right angles to its faces', 'Poisson distribution'),
                  "The paddle had been given a further plate on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further thickness of the scintillator paddle, a plate of the same scintillator bonded on behind it, before the muons start to arrive (the base states the thickness when today's session begins); the pair-0 D lays foam under a keyboard tray (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S577 ----------------------------------------------------------------------------------------------------

S577 = _spec(
    "S577", quantity_phrase='a further time', quantity_type='time', unit='d', values=(3.5, 4.0, 10.0), heldout_values=(1.0, 4.5),
    relevant=rv.RelevantWiring('t', "add", 'The exposure planned for a further time, with the fissions and the detector unchanged for the added time, adds that time to the planned length of the exposure, so t becomes t + q.'),
    scene_clause='A tray of agar plates in the incubator beside the bench is growing colonies that are still too small to be counted.',
    scene_object_rationale='A tray of agar plates in the incubator is no part of the reactor, the detector or the antineutrinos; keeping it in the incubator for longer changes only the colonies on the plates, which have no connection with the interactions in the scintillator.',
    scene_refs=('incubator',), target_terms=('antineutrino', 'reactor', 'core', 'detector', 'fission', 'scintillator', 'interaction', 'exposure', 'proton', 'flux', 'record'),
    pairs=(
        _pair0_by('before the exposure starts', 'the planned exposure has been lengthened, the fissions and the detector staying as they are, by',
                  'the timer of the incubator beside the bench has been wound on, extending the incubation by',
                  'Winding on the timer of the incubator changes only the plates in it; the reactor, the detector and the interactions keep their values.',
                  ('is planned to last', 'equally in all directions'), 'The R sentence refers to the exposure and to the detector before the context introduces them.'),
        _pair1_by('before the exposure starts', 'the exposure', 'lengthened in the plan, the fissions and the detector staying as they are, by',
                  ('is planned to last', 'equally in all directions'),
                  "The exposure had been lengthened in the plan on an earlier day, for one run, which is over; the length planned when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further planned time of the exposure of a reactor-antineutrino detector, before the exposure starts (the base states the planned length when today's session begins); the pair-0 D keeps a tray of agar plates in an incubator for longer (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S578 ----------------------------------------------------------------------------------------------------

S578 = _spec(
    "S578", quantity_phrase='a further time', quantity_type='time', unit='μs', values=(1.2, 3.5, 5.0), heldout_values=(1.8, 2.5),
    relevant=rv.RelevantWiring('w', "add", 'A later closing of the window, with its opening staying where it is, adds its time to the length of the window, so w becomes w + q.'),
    scene_clause='The oscilloscope on the side bench shows the trace of a test pulse, but its sweep is too short for the whole trace.',
    scene_object_rationale='The oscilloscope on the side bench shows a test pulse and is no part of the target, the muons or the detector that times their decays; lengthening its sweep changes only how much of the trace is shown, which has no connection with the decays registered.',
    scene_refs=('oscilloscope',), target_terms=('muon', 'decay', 'window', 'detector', 'target', 'run', 'stop', 'lifetime', 'register', 'opens', 'closing', 'efficien'),
    pairs=(
        _pair0_by('before the run starts', 'the closing of the window has been put later, its opening staying where it is, by',
                  'to show the whole trace, the sweep of the oscilloscope on the side bench has been lengthened by',
                  'Lengthening the sweep of the oscilloscope changes only the display; the target, the muons and the window keep their values.',
                  ('measured from its own stop', 'even if its decay comes after the end of the run'), 'The R sentence refers to the window and to the run before the context introduces them.'),
        _pair1_by('before the run starts', 'the window', 'made to close later, its opening staying where it is, by',
                  ('measured from its own stop', 'even if its decay comes after the end of the run'),
                  "The window had been made to close later on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further length of the time window for the decays of stopped muons, a later closing with the opening unchanged, before the run starts (the base states the length when today's session begins); the pair-0 D lengthens the sweep of an oscilloscope (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S579 ----------------------------------------------------------------------------------------------------

S579 = _spec(
    "S579", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(16.0, 24.0, 25.0), heldout_values=(10.0, 15.0),
    relevant=rv.RelevantWiring('th', "add", 'The detector arm swung farther away from the beam, with the beam and the target staying where they are, adds the angle to the angle between its line and the beam, so th becomes th + q.'),
    scene_clause='The lid of an equipment crate beside the bench stands barely open, too little for a cable drum to be lifted out.',
    scene_object_rationale='The lid of an equipment crate beside the bench is no part of the target, the beam or the detector arm; swinging it farther open changes only the crate, which has no connection with the protons or the scattering.',
    scene_refs=('equipment crate',), target_terms=('proton', 'beam', 'target', 'hydrogen', 'recoil', 'detector', 'arm', 'scatter', 'kinetic', 'elastic', 'energy'),
    pairs=(
        _pair0_by('before the beam is switched on', 'the detector arm has been swung farther away from the beam, the beam and the target staying where they are, by',
                  'to lift the cable drum out, the lid of the equipment crate beside the bench has been swung farther open by',
                  'Swinging the lid of the equipment crate farther open changes only the crate; the target, the beam and the detector arm keep their values.',
                  ('elastically from each other', 'in the plane of the scattering'), 'The R sentence refers to the detector arm and to the beam before the context introduces them.'),
        _pair1_by('before the beam is switched on', 'the detector arm', 'turned farther away from the beam, the beam and the target staying where they are, by',
                  ('elastically from each other', 'in the plane of the scattering'),
                  "The detector arm had been turned farther away from the beam on an earlier day, for one run, which is over; the angle stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further angle of the detector arm away from the beam, before the beam is switched on (the base states the angle when today's session begins); the pair-0 D swings the lid of an equipment crate farther open (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S580 ----------------------------------------------------------------------------------------------------

S580 = _spec(
    "S580", quantity_phrase='a further distance', quantity_type='length', unit='m', values=(2.5, 4.5, 5.0), heldout_values=(1.2, 2.2),
    relevant=rv.RelevantWiring('d', "add", 'The calorimeter plane moved farther back along the line of flight of the pion, with the decay point staying where it is, adds the stretch to the distance from the decay point to the plane, so d becomes d + q.'),
    scene_clause='A rope barrier in front of the experimental area stands too close to the shielding wall for the shift crew to pass.',
    scene_object_rationale='A rope barrier in front of the experimental area is no part of the pion, its decay or the calorimeter plane; moving its posts farther out changes only where the crew may walk, which has no connection with the photons or the showers.',
    scene_refs=('rope barrier',), target_terms=('pion', 'photon', 'calorimeter', 'shower', 'decay', 'plane', 'beam', 'energy', 'separation'),
    pairs=(
        _pair0_by('before the pion beam is switched on', 'the calorimeter plane has been moved farther out along the line of flight, the decay point staying where it is, by',
                  'to make room for the shift crew along the wall, the posts of the rope barrier have been moved farther out by',
                  'Moving the posts of the rope barrier farther out changes only the barrier; the pion, its decay and the calorimeter plane keep their values.',
                  ('on opposite sides of the line of flight', 'perpendicular to the line of flight'), 'The R sentence refers to the calorimeter plane and to the pion beam before the context introduces them.'),
        _pair1_by('before the pion beam is switched on', 'the calorimeter plane', 'drawn farther out along the line of flight, the decay point staying where it is, by',
                  ('on opposite sides of the line of flight', 'perpendicular to the line of flight'),
                  "The calorimeter plane had been drawn farther out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b18: " + "R is a further distance of the calorimeter plane from the decay point of a neutral pion, before the pion beam is switched on (the base states the distance when today's session begins); the pair-0 D moves the posts of a rope barrier farther out (wave-16 rewording: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S571, S572, S573, S574, S575, S576, S577, S578, S579, S580)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S571': 'The events recorded follow from the luminosity, the cross-section, the efficiency and the planned time, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S572': 'The threshold momentum follows from the pressure, the refractivity per bar and the rest energy of the pion, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S573': 'The charge follows from the energy loss per length, the energy per pair, the gain, the elementary charge and the active length, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S574': 'The delay follows from the momentum, the two rest energies, the path and the speed of light, all of which survive; the momentum and the rest energies do not cancel, since the delay depends on both, and no further quantity cancels for a physical reason.',
    'S575': 'The radius follows from the momentum, the rest energy, the refractive index and the distance, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S576': 'The probability follows from the energy loss per length, the thickness, the light yield and the fraction of photons that give a photoelectron, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S577': 'The count follows from the fission rate, the antineutrinos per fission, the distance, the cross-section, the mass of free protons, the efficiency and the exposure, all of which survive; the mass of the proton enters only through the number of protons and does not cancel.',
    'S578': 'The count follows from the stopping rate, the run, the mean lifetime, both times of the window and the efficiency, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S579': 'The recoil energy follows from the beam energy, the rest energy and the angle, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S580': 'The separation follows from the kinetic energy, the rest energy of the pion and the distance, all of which survive; the rest energy does not cancel against the energy, since the ratio of the two decides the angle.',
}
NO_K: dict[str, str] = {
    'S571': 'The production rate luminosity times cross-section is exact for a constant luminosity, which the base states; a falling luminosity has another law, but no quantity of the problem selects it and the base states the constant value.',
    'S572': 'The threshold law is exact for every pressure and the asked quantity is the threshold itself, so no quantity of the problem selects another law with an exact complement; the light and no light on the two sides of the threshold concern the speed of a pion, which is not a quantity of the problem.',
    'S573': 'The mean energy deposit and the gas gain are the stated laws; a gain that saturates at a high charge has another law with no closed form in the stated quantities, and no quantity of the problem selects it, so a K would be fake.',
    'S574': 'Relativistic mechanics is exact for every speed and the stated momenta are the same for both particles; a non-relativistic speed would differ from the gold by more than a few percent but the momenta of the problem are all high, and no quantity selects another exact law.',
    'S575': 'The cone angle exists only above the threshold speed, and below it there is no ring, but that makes the answer undefined rather than another exact law with a numerical value, and every state of the batch lies well above the threshold; no K is claimed.',
    'S576': 'The Poisson law of the photoelectrons is the stated law and is exact for the stated mean; no quantity of the problem selects another exact law.',
    'S577': 'The inverse-square flux and the unweakened beam are the stated laws; a core that is not small beside the distance has another law with no closed form in the stated quantities, and no quantity of the problem selects it.',
    'S578': 'The exponential law of decay is exact for the stated muons; the capture of negative muons would add a second decay constant, but the base states positive muons and no quantity of the problem selects that law.',
    'S579': 'The relativistic elastic law is exact for every beam energy; a non-relativistic treatment differs from it by a large factor at the stated energies, but it is not an exact law on any complement of the problem, so a K would be fake.',
    'S580': 'The two-photon kinematics is exact for every energy of the pion; no quantity of the problem selects another exact law, and the equal sharing of the energy of the photons is stated in the base.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S571': (('how many events does the detector record', 'events does the detector record'), ('Nr', 'number', 'n')),
    'S572': (('what is the lowest momentum', 'lowest momentum'), ('pc', 'momentum', 'p')),
    'S573': (('what mean charge does the wire collect', 'mean charge does the wire collect'), ('Q', 'charge', 'q')),
    'S574': (('by how much does the kaon arrive', 'how much does the kaon arrive'), ('dt', 'delay', 't')),
    'S575': (('what is the radius of the ring of light', 'radius of the ring of light'), ('r', 'radius')),
    'S576': (('what is the probability that the paddle gives no photoelectron', 'probability that the paddle gives no photoelectron'), ('P0', 'probability', 'p')),
    'S577': (('how many interactions does the detector record', 'interactions does the detector record'), ('Ne', 'number', 'n')),
    'S578': (('how many decays does the detector register', 'decays does the detector register'), ('Nd', 'number', 'n')),
    'S579': (('what is the kinetic energy of the recoil proton', 'kinetic energy of the recoil proton'), ('Tr', 'energy', 'e')),
    'S580': (('what is the separation of the two photon showers', 'separation of the two photon showers'), ('sp', 'separation', 's')),
}
