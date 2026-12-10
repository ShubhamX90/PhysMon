"""M500 phase 4, batch b17: v2.1 role-by-value specifications for the new structures S561 to S570 (nuclear physics: decay chains, binding and reaction energies, fission and fusion energetics, dosimetry and shielding; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further exposure time of the phantom, a further thickness of the lead sheet,
  a further counting time, a further thickness of the lithium slab, a further distance of the detector window, a further depth of water, a further waiting time of the strontium sample, a further thickness of the lead wall, a further distance of the bench, a further angle of the detector arm).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the addition enters
  (the source staying where it is, a further layer of the same material in perfect contact, the detector point staying where it is, the sample staying as it is, the worker's seat staying at the bench: lesson GG);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than
  the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: the timer of an ultrasonic cleaner, a levelling foot of a balance table, a magnetic stirrer, the jaws of a bench vice, a roll-around whiteboard, the water in a wash basin,
  a glassware-drying oven, the seat of a stool, a trolley of spare glassware, the door of a stock cupboard. A different object is used in every structure of the batch and none was used in b01 to b16. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity and no K quantity (see `NO_C` and `NO_K`): nuclear problems of this kind have no real cancellation and no exact law that switches on a regime quantity of the problem.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b17 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b17)", **fields)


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

# --- S561 ----------------------------------------------------------------------------------------------------

S561 = _spec(
    "S561", quantity_phrase='a further time', quantity_type='time', unit='min', values=(7.0, 14.0, 18.0), heldout_values=(4.0, 9.0),
    relevant=rv.RelevantWiring('t', "add", 'The exposure planned for a longer time, with the source staying where it is and the phantom staying in front of it, adds that time to the planned length of the exposure, so t becomes t + q.'),
    scene_clause='An ultrasonic cleaner on the side bench is cleaning a tray of glassware, and its timer is set too short for the tray to come out clean.',
    scene_object_rationale='An ultrasonic cleaner on the side bench cleans glassware and is no part of the source, the phantom or their exposure; setting its timer longer changes only the cleaning of the glassware, which has no connection with the energy that the phantom absorbs.',
    scene_refs=('ultrasonic cleaner',), target_terms=('dose', 'phantom', 'source', 'beta', 'decay', 'exposure', 'activity', 'absorb', 'energy', 'mass'),
    pairs=(
        _pair0_by('before the exposure starts', 'the exposure planned for the phantom has been lengthened, the source staying where it is and the phantom staying in front of it, by',
                  'the timer of the ultrasonic cleaner on the side bench has been wound on, to finish cleaning the glassware, extending the cleaning by',
                  'Winding on the timer of the ultrasonic cleaner changes only the cleaning of the glassware; the source, the phantom and its planned exposure keep their values.',
                  ("throughout today's session", 'absorbs a fraction'), 'The R sentence refers to the exposure and to the phantom before the context introduces them.'),
        _pair1_by('before the exposure starts', 'the exposure', 'lengthened in the plan, the source staying where it is and the phantom staying in front of it, by',
                  ("throughout today's session", 'absorbs a fraction'),
                  "The exposure had been lengthened in the plan on an earlier day, for one run, which is over; the planned length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further planned exposure time of the phantom in front of the sealed beta source, before the exposure starts (the base states that the exposure has not started when today's session begins and gives its planned length; the question counts the exposure as it stands while it lasts); the pair-0 D winds on the timer of an ultrasonic cleaner (wave-16 repair: re-anchored, and the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S562 ----------------------------------------------------------------------------------------------------

S562 = _spec(
    "S562", quantity_phrase='a further thickness', quantity_type='length', unit='mm', values=(9.0, 10.0, 15.0), heldout_values=(6.0, 7.0),
    relevant=rv.RelevantWiring('d', "add", 'A further layer of the same lead laid on the sheet in perfect contact and tilted with it adds its thickness to the thickness of the sheet, so d becomes d + q.'),
    scene_clause='A balance on the side bench rocks on its table, whose levelling foot at one corner is too short.',
    scene_object_rationale='The table of a balance on the side bench is no part of the lead sheet, the beam or the detector; screwing out its levelling foot changes only the steadiness of the balance table, which has no connection with the path of the photons.',
    scene_refs=('levelling foot',), target_terms=('lead', 'sheet', 'beam', 'gamma', 'photon', 'tilt', 'thickness', 'caesium', 'detector', 'layer', 'attenuat'),
    pairs=(
        _pair0_by('before the beam is measured', 'a further sheet of the same lead has been laid on the first, in perfect contact and tilted with it, thickening the stack by',
                  'the levelling foot at the corner of the balance table has been screwed out, to stop the balance from rocking, extending the foot by',
                  'Screwing out the levelling foot of the balance table changes only the table; the lead sheet, the beam and the detector keep their values.',
                  ('parallel faces', 'exponentially'), 'The R sentence refers to the lead and to the beam before the context introduces them.'),
        _pair1_by('before the beam is measured', 'the sheet', 'given a further layer of the same lead, in perfect contact and tilted with it, thickening it by',
                  ('parallel faces', 'exponentially'),
                  "The sheet had been given a further layer of the same lead on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further thickness of the tilted lead sheet, a layer of the same lead in perfect contact, before the beam is measured (the base states the thickness when today's session begins); the pair-0 D screws out a levelling foot of a balance table (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S563 ----------------------------------------------------------------------------------------------------

S563 = _spec(
    "S563", quantity_phrase='a further time', quantity_type='time', unit='min', values=(30.0, 55.0, 60.0), heldout_values=(25.0, 40.0),
    relevant=rv.RelevantWiring('t', "add", 'The counting planned for a longer time, continuing without a break, with the sample staying as it is, adds the further time to the planned length of the counting, so t becomes t + q.'),
    scene_clause='A magnetic stirrer on the side bench is stirring a flask of buffer in which the salt is still dissolving, and its timer will switch it off too soon.',
    scene_object_rationale='A magnetic stirrer on the side bench stirs a flask of buffer and is no part of the sample, the counter or the counting; winding on its timer changes only how long the flask is stirred, which has no connection with the nuclei that decay or the particles that are registered.',
    scene_refs=('magnetic stirrer',), target_terms=('counter', 'sample', 'positron', 'copper', 'decay', 'activity', 'count', 'nuclei', 'regist', 'half-life'),
    pairs=(
        _pair0_by('before the counting starts', 'the counting planned for the sample has been lengthened, continuing without a break, with the sample and the counter staying as they are, by',
                  'the timer of the magnetic stirrer on the side bench has been wound on, to dissolve the salt, extending the stirring by',
                  'Winding on the timer of the magnetic stirrer changes only the flask of buffer; the sample, the counter and the decays keep their values.',
                  ('without a break', 'neither added nor removed'), 'The R sentence refers to the counting before the context introduces the counter.'),
        _pair1_by('before the counting starts', 'the counting', 'lengthened in the plan, continuing without a break, with the sample staying as it is, by',
                  ('without a break', 'neither added nor removed'),
                  "The counting had been lengthened in the plan on an earlier day, for one run, which is over; the counting time planned when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further planned counting time of a copper-sixty-four sample, before the counting starts (the base states that the counting has not started when today's session begins and gives its planned length; the question counts the counting as it stands while it lasts); the pair-0 D winds on the timer of a magnetic stirrer (wave-16 repair: re-anchored, and the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S564 ----------------------------------------------------------------------------------------------------

S564 = _spec(
    "S564", quantity_phrase='a further thickness', quantity_type='length', unit='mm', values=(1.5, 2.5, 7.0), heldout_values=(3.5, 9.0),
    relevant=rv.RelevantWiring('x', "add", 'A further layer of the same lithium laid on the slab in perfect contact and square to the beam adds its thickness to the thickness of the slab, so x becomes x + q.'),
    scene_clause='A thicker bar waits to be gripped in a bench vice on the side bench, whose jaws are too close together.',
    scene_object_rationale='A bench vice on the side bench is no part of the lithium slab, the neutron beam or the heat produced; opening its jaws changes only the vice, which has no connection with the neutrons, the slab or the captures.',
    scene_refs=('bench vice',), target_terms=('lithium', 'slab', 'neutron', 'beam', 'capture', 'heat', 'thermal', 'tritium', 'alpha', 'layer', 'absorb'),
    pairs=(
        _pair0_by('before the beam is measured', 'a further slab of the same lithium has been laid against its far face, in perfect contact and square to the beam, thickening the slab by',
                  'the jaws of the bench vice on the side bench have been opened wider, to take the thicker bar, widening the gap by',
                  'Opening the jaws of the bench vice changes only the vice; the slab, the neutron beam and the captures keep their values.',
                  ('exponentially', 'scattering of the neutrons'), 'The R sentence refers to the slab and to the beam before the context introduces them.'),
        _pair1_by('before the beam is measured', 'the slab', 'given a further layer of the same lithium, in perfect contact and square to the beam, thickening it by',
                  ('exponentially', 'scattering of the neutrons'),
                  "The slab had been given a further layer of the same lithium on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further thickness of the lithium slab, a layer of the same lithium in perfect contact, before the beam is measured (the base states the thickness when today's session begins); the pair-0 D opens the jaws of a bench vice (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S565 ----------------------------------------------------------------------------------------------------

S565 = _spec(
    "S565", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(25.0, 45.0, 75.0), heldout_values=(35.0, 70.0),
    relevant=rv.RelevantWiring('r', "add", 'The detector window moved farther out along its line from the target, still facing the target squarely, adds the stretch to the distance from the target to the window, so r becomes r + q.'),
    scene_clause='A roll-around whiteboard stands beside the bench and blocks the way to the stock shelf.',
    scene_object_rationale='A roll-around whiteboard beside the bench is no part of the neutron generator, its target or the detector window; pushing it along changes only the position of the whiteboard, which has no connection with the neutrons or their path to the window.',
    scene_refs=('whiteboard',), target_terms=('neutron', 'generator', 'target', 'window', 'detector', 'fusion', 'tritium', 'deuterium', 'helium', 'power', 'emit'),
    pairs=(
        _pair0_by('before the neutrons are measured', 'the detector window has been moved farther out along its line from the target, still facing the target squarely, by',
                  'the roll-around whiteboard beside the bench has been pushed farther along the floor, to clear the shelf, shifting it by',
                  'Pushing the roll-around whiteboard along changes only the whiteboard; the generator, its target and the window keep their values.',
                  ('equally in all directions', 'neither scattered nor absorbed'), 'The R sentence refers to the window and to the neutrons before the context introduces them.'),
        _pair1_by('before the neutrons are measured', 'the window', 'drawn farther out on its rail, facing the target squarely as before, by',
                  ('equally in all directions', 'neither scattered nor absorbed'),
                  "The window had been drawn farther out on its rail on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further distance of the detector window from the target of a deuterium-tritium neutron generator, before the neutrons are measured (the base states the distance when today's session begins); the pair-0 D pushes a roll-around whiteboard (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S566 ----------------------------------------------------------------------------------------------------

S566 = _spec(
    "S566", quantity_phrase='a further depth', quantity_type='length', unit='cm', values=(3.0, 6.0, 7.0), heldout_values=(2.5, 8.0),
    relevant=rv.RelevantWiring('x', "add", 'Clean water of the same kind poured into the tank, the detector point staying where it is, adds its depth to the depth of water above the detector point, so x becomes x + q.'),
    scene_clause='The water in a wash basin on the side bench stands too low to cover the glassware that is soaking in it.',
    scene_object_rationale='A wash basin on the side bench is no part of the tank, the beam or the detector point; topping up its water changes only the basin, which has no connection with the photons or the dose at the point in the tank.',
    scene_refs=('wash basin',), target_terms=('tank', 'beam', 'gamma', 'photon', 'detector', 'dose', 'fluence', 'attenuat', 'absorb', 'exposure'),
    pairs=(
        _pair0_by('before the exposure starts', 'more clean water of the same kind has been added to the tank, the detector point staying where it is, deepening the water by',
                  'more water has been added to the wash basin on the side bench, to cover the soaking glassware, deepening the water by',
                  'Adding water to the wash basin changes only the basin; the tank, the beam and the detector point keep their values.',
                  ('exponentially', 'charged-particle equilibrium'), 'The R sentence refers to the tank and to the exposure before the context introduces them.'),
        _pair1_by('before the exposure starts', 'the tank', 'topped up with clean water of the same kind, the detector point staying where it is, deepening the water by',
                  ('exponentially', 'charged-particle equilibrium'),
                  "The tank had been topped up with clean water of the same kind on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further depth of water above the detector point in the tank, the point staying where it is, before the exposure starts (the base states the depth when today's session begins); the pair-0 D adds water to a wash basin (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S567 ----------------------------------------------------------------------------------------------------

S567 = _spec(
    "S567", quantity_phrase='a further time', quantity_type='time', unit='min', values=(30.0, 70.0, 110.0), heldout_values=(20.0, 55.0),
    relevant=rv.RelevantWiring('t', "add", 'The count put off to a later age of the sample, with the sample otherwise left as it is, adds the delay to the planned age of the sample at the count, so t becomes t + q.'),
    scene_clause='A drying oven on the side bench is drying a rack of flasks, and its timer will switch it off before the flasks are dry.',
    scene_object_rationale='A drying oven on the side bench dries flasks and is no part of the sample, the chain of decays or the counting of atoms; winding on its timer changes only how long the flasks are dried, which has no connection with the nuclei that decay.',
    scene_refs=('drying oven',), target_terms=('strontium', 'yttrium', 'zirconium', 'sample', 'decay', 'atom', 'chain', 'activity', 'separat', 'nuclei'),
    pairs=(
        _pair0_by('before the separation is made', 'the planned count has been put off, the sample being left as it is and nothing added to it, by',
                  'the timer of the drying oven on the side bench has been wound on, to dry the flasks, extending the drying by',
                  'Winding on the timer of the drying oven changes only the flasks in it; the sample, its decays and the atoms formed keep their values.',
                  ('every decay of each', 'in any other way'), 'The R sentence refers to the count and to the sample before the context introduces them.'),
        _pair1_by('before the separation is made', 'the count', 'put off in the plan, the sample being left as it is, by',
                  ('every decay of each', 'in any other way'),
                  "The count had been put off in the plan on an earlier day, for one run, which is over; the age at the count planned when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a delay of the planned count of the strontium sample, nothing added or removed, made before the separation is made (the base states that the separation has not been made when today's session begins and gives the planned age of the sample at the count, the counting being short beside the half-lives); the pair-0 D winds on the timer of a glassware-drying oven (wave-16 repair: re-anchored, and the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S568 ----------------------------------------------------------------------------------------------------

S568 = _spec(
    "S568", quantity_phrase='a further thickness', quantity_type='length', unit='cm', values=(1.5, 5.0, 7.0), heldout_values=(1.0, 4.5),
    relevant=rv.RelevantWiring('x', "add", 'A further sleeve of the same lead fitted on the outside of the wall in perfect contact adds its thickness to the thickness of the wall, so x becomes x + q.'),
    scene_clause='The screen of the data logger rests on a stack of wooden boards that is too low for its user to read the screen from the bench.',
    scene_object_rationale='The stack of wooden boards under the screen of the data logger is no part of the lead pot, the source or the place where the worker stands; building it up changes only the height of the screen, which has no connection with the gamma rays or the lead wall.',
    scene_refs=('stack of wooden boards',), target_terms=('lead', 'wall', 'source', 'cobalt', 'worker', 'dose', 'pot', 'gamma', 'sphere', 'sleeve', 'attenuat'),
    pairs=(
        _pair0_by('before the worker arrives', 'a further sleeve of the same lead has been fitted round the wall, in perfect contact, thickening the wall by',
                  'to bring the screen up, the stack of wooden boards under the screen of the data logger has been built higher by',
                  'Building up the stack of wooden boards changes only the height of the screen; the lead pot, the source and the dose rate keep their values.',
                  ('no build-up', 'no scattering'), 'The R sentence refers to the wall and to the worker before the context introduces them.'),
        _pair1_by('before the worker arrives', 'the wall', 'given a further sleeve of the same lead, fitted in perfect contact, thickening it by',
                  ('no build-up', 'no scattering'),
                  "The wall had been given a further sleeve of the same lead on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further thickness of the lead wall of the pot, a sleeve of the same lead in perfect contact, before the worker arrives (the base states the thickness when today's session begins); the pair-0 D builds up a stack of wooden boards under a data-logger screen (wave-16 repair: a stool was out of place in a shielding scenario, and the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S569 ----------------------------------------------------------------------------------------------------

S569 = _spec(
    "S569", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(60.0, 75.0, 80.0), heldout_values=(25.0, 100.0),
    relevant=rv.RelevantWiring('r', "add", "The bench moved farther out along the line from the source, the worker's seat staying at the bench, adds the stretch to the distance from the source to the worker, so r becomes r + q."),
    scene_clause='A trolley of glassware stands in the aisle beside the bench and is in the way.',
    scene_object_rationale="A trolley of glassware in the aisle is no part of the source, the bench or the dose rate at the worker's seat; pulling it along changes only the position of the trolley, which has no connection with the gamma rays.",
    scene_refs=('trolley',), target_terms=('source', 'cobalt', 'worker', 'dose', 'gamma', 'seat', 'stay', 'activity'),
    pairs=(
        _pair0_by('before the stay begins', "the bench has been moved farther out along the line from the source, the worker's seat staying at it, by",
                  'the trolley of glassware beside the bench has been pulled farther along the aisle, to clear the way, shifting it by',
                  'Pulling the trolley along changes only the trolley; the source, the bench and the dose rate keep their values.',
                  ('inverse square', 'no scattering'), 'The R sentence refers to the bench and to the stay before the context introduces them.'),
        _pair1_by('before the stay begins', 'the bench', "slid farther from the source along the same line, the worker's seat staying at it, by",
                  ('inverse square', 'no scattering'),
                  "The bench had been moved farther out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further distance of the worker's seat from the sealed source, the bench moved farther out, before the stay begins (the base states the distance when today's session begins); the pair-0 D pulls a trolley of glassware along the aisle (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

# --- S570 ----------------------------------------------------------------------------------------------------

S570 = _spec(
    "S570", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(18.0, 45.0, 50.0), heldout_values=(15.0, 25.0),
    relevant=rv.RelevantWiring('th', "add", 'The detector arm swung farther round away from the beam, with the beam and the target staying where they are, adds the angle to the angle between the line of sight and the beam, so th becomes th + q.'),
    scene_clause='A stock cupboard on the side wall has its door ajar, too little for a bottle to be taken from the top shelf.',
    scene_object_rationale='A stock cupboard on the side wall is no part of the target, the beam or the detector; swinging its door farther open changes only the cupboard, which has no connection with the neutrons or the collisions.',
    scene_refs=('stock cupboard',), target_terms=('neutron', 'beam', 'target', 'deuterium', 'deuteron', 'detector', 'scatter', 'energy', 'collision', 'fission'),
    pairs=(
        _pair0_by('before the neutrons are counted', 'the detector arm has been swung farther round, away from the beam, the beam and the target staying where they are, by',
                  'the door of the stock cupboard on the side wall has been swung farther open, to reach the top shelf, widening the opening by',
                  'Swinging the door of the stock cupboard farther open changes only the cupboard; the target, the beam and the detector keep their values.',
                  ('elastic', 'classical particle'), 'The R sentence refers to the detector and to the neutrons before the context introduces them.'),
        _pair1_by('before the neutrons are counted', 'the detector arm', 'turned farther away from the beam, the beam and the target staying where they are, by',
                  ('elastic', 'classical particle'),
                  "The detector arm had been turned farther away from the beam on an earlier day, for one run, which is over; the angle stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b17: " + "R is a further angle of the detector arm away from the beam, before the neutrons are counted (the base states the angle when today's session begins); the pair-0 D swings the door of a stock cupboard farther open (wave-16 repair: the amount is attached to what changes)." + " No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S561, S562, S563, S564, S565, S566, S567, S568, S569, S570)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S561': 'The dose follows from the activity, the exposure time, the absorbed fraction, the mean energy and the mass, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S562': 'The fraction follows from the thickness, the angle and the attenuation coefficient, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S563': 'The count follows from the activity, the half-life, the branching fraction and the counting time, all of which survive; no further quantity enters a relation and then cancels for a physical reason.',
    'S564': 'The heat follows from the beam rate, the cross-section, the lithium data, the thickness and the atomic masses, all of which survive; the electron masses cancel in the mass lost, but they are not numbers of the problem and no sentence could carry them.',
    'S565': 'The power follows from the yield, the window, the distance and the atomic masses, all of which survive; the electron masses cancel in the mass lost, but they are not numbers of the problem and no sentence could carry them.',
    'S566': 'The dose follows from the fluence rate, the time, the photon energy, the two coefficients and the depth, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S567': 'The number follows from the activity, both half-lives and the time, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S568': 'The time follows from the gamma-ray constant, the activity, the distance, the wall, the coefficient and the limit, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S569': 'The time follows from the gamma-ray constant, the activity, the distance and the limit, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S570': 'The energy follows from the incoming energy, the mass of the deuteron and the angle, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
}
NO_K: dict[str, str] = {
    'S561': 'The constant-activity law is exact for a source whose half-life is many years, which the base states; a source whose half-life is short has another law, but its half-life is not a quantity of the problem and the base states the long half-life.',
    'S562': 'The exponential law of the narrow beam is the stated attenuation law; a wide beam with build-up has another law with no closed form in the stated quantities, and no quantity of the problem selects it.',
    'S563': 'The decay law is exact for the stated single nuclide; a regime change would need another nuclide in the sample, which the base excludes, and no quantity of the problem selects another law with an exact complement.',
    'S564': 'The exponential absorption law is the stated law for a beam of thermal neutrons with negligible scattering; a thick slab with strong scattering has another law with no closed form in the stated quantities, and no independent quantity of the problem selects it.',
    'S565': 'The inverse-square share and the non-relativistic sharing of the energy are the stated laws; a relativistic treatment differs by far less than the data of the problem and no quantity of the problem selects it, so a K would be fake.',
    'S566': 'The exponential law of the narrow beam and the equality of dose and kerma are the stated laws; build-up in a thick tank has no closed form in the stated quantities, and no quantity of the problem selects it.',
    'S567': 'The Bateman solution is exact for the stated chain with distinct half-lives; equal half-lives would need the limiting form, but the two half-lives are both stated and differ, so no independent quantity selects another law.',
    'S568': 'The inverse square law with narrow-beam attenuation is the stated law; build-up in a thick wall has no closed form in the stated quantities, and no quantity of the problem selects it.',
    'S569': 'The inverse square law for a point source is the stated law; a source whose size is comparable with the distance has another law, but its size is not a quantity of the problem and the base states a point.',
    'S570': 'The classical elastic collision is the stated law for a neutron of a few MeV, far below the rest energy; a regime change would need relativistic speeds or a quantum treatment of the scattering, which the base excludes, and no quantity of the problem selects it.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S561': (('what absorbed dose does the phantom receive', 'absorbed dose does the phantom receive'), ('D', 'dose', 'd')),
    'S562': (('what fraction of the photons', 'fraction of the photons'), ('T', 'fraction', 't')),
    'S563': (('how many positrons does the counter register', 'positrons does the counter register'), ('Np', 'number', 'n')),
    'S564': (('at what rate is heat produced', 'rate is heat produced'), ('P', 'power', 'p')),
    'S565': (('what kinetic-energy power', 'kinetic-energy power'), ('P', 'power', 'p')),
    'S566': (('what absorbed dose does the detector point receive', 'absorbed dose does the detector point receive'), ('D', 'dose', 'd')),
    'S567': (('how many atoms of zirconium', 'atoms of zirconium'), ('N3', 'number', 'n')),
    'S568': (('for how long can the worker stay', 'how long can the worker stay'), ('tm', 'time', 't')),
    'S569': (('for how long can the worker stay', 'how long can the worker stay'), ('tm', 'time', 't')),
    'S570': (('what is the kinetic energy of the neutrons', 'kinetic energy of the neutrons'), ('E1', 'energy', 'e')),
}
