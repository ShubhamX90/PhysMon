"""M500 phase 4, batch b24: v2.1 role-by-value specifications for the new structures S631 to S640 (special relativity: length contraction, time dilation, the relativistic Doppler effect, energy and momentum, collisions; plan revision v2.2, section G, the wording rules 1-8 of the M0
v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always changes a quantity that the base gives for a part of an apparatus at the start of today's session, and that can be changed and changed back on the same object in a laboratory (the distance of a scanner, a magnet current, a laser wavelength setting,
  an accelerating potential difference, a pulse current, the dipole current of a ring, the distance of a detector plane, the angle of a detector arm, the distance of a screen, the length of a flight tube). The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the
  measured process starts (before the pulse is fired, the recording starts, the run starts, the data taking starts, the observation starts, the measurement starts or the flight starts), with one reading (lessons N, W and X); every R sentence says how the change enters (the downstream scanner still on the axis, the slit still in its place, the beam still head-on, the electrons still flying straight, the electron energy unchanged,
  the orbit radius unchanged, the plane still square across the axis, the arm still looking at the same region, the screen still square across the axis, the new section in line with the tube: lesson GG), and every question counts the quantity as it stands while the measured process lasts; no elapsed time feeds any answer;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the
  experiment or plan and receives a routine action of the same unit as the R quantity: a floor cable protector, the battery charger of a cordless drill, a grating monochromator, an X-ray inspection cabinet, a bench power supply for an LED strip, a fan heater, a divider in a parts bin, a tablet stand, a bookend on a reference shelf and a strip of yellow floor tape. A different object is used in every structure of the batch
  and none was used in b01 to b23. In every R0, D0 and pair-1 sentence the amount is attached to a plain noun and a comparative ("..., its distance greater by 0.60 m"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "after" in an R
  sentence (lessons D, N, Q and Y); the N sentences use the fill "a modest amount", the C and K sentences "a known value";
* no C and no K quantity: no quantity that is absent from the base text enters a relation and then cancels for a physical reason without contradicting the base, and no exact law switches inside the ranges of the problems; the reasons for every absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b24 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b24)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S631 ----------------------------------------------------------------------------------------------------

S631 = _spec(
    "S631", quantity_phrase='a further distance', quantity_type='length', unit='m', values=(0.60, 0.90, 1.40), heldout_values=(0.75, 1.10),
    relevant=rv.RelevantWiring('d', "add", 'The downstream scanner slid farther down the line by a further distance, still on the axis, adds that distance to the distance between the scanners in the laboratory, so d becomes d + q; the electrons and their speed are unchanged.'),
    scene_clause="A floor cable protector in the aisle by the control desk covers the leads of the new instrument rack, and it stops short of the rack.",
    scene_object_rationale='A floor cable protector in the aisle by the control desk covers the leads of an instrument rack and is no part of the gun, the beam line or the scanners; lengthening it changes only the protector, which has no connection with the speed of the electrons or with the distance between the scanners.',
    scene_refs=('floor cable protector',), target_terms=('scanner', 'electron', 'beam', 'pulse', 'gun', 'flight', 'frame', 'distance', 'line', 'axis'),
    pairs=(
        _pair0('before the pulse is fired', 'the downstream scanner has been slid farther down the line, still on the axis, its distance from the upstream one greater by',
               'the floor cable protector in the aisle has been lengthened, to reach the new instrument rack, its cover longer by',
               'Lengthening the floor cable protector in the aisle changes only the protector; the gun, the line, the scanners and the electrons keep their values.',
               ('flies at a constant speed', 'at one instant of that frame'), 'The R sentence refers to the downstream scanner and to the line before the context introduces them.'),
        _pair1('before the pulse is fired', 'the downstream scanner', 'moved out along the line on its mount, still on the axis, its distance from the upstream one greater by',
               ('flies at a constant speed', 'at one instant of that frame'),
               _earlier("The downstream scanner had been moved out along the line", "distance")),
    ),
    notes="M500 phase 4 b24: R is a further distance of the downstream wire scanner from the upstream one on an electron beam line, before the pulse is fired (the base states the distance when today's session begins); the pair-0 D lengthens a floor cable protector. No C and no K (see NO_C, NO_K).")

# --- S632 ----------------------------------------------------------------------------------------------------

S632 = _spec(
    "S632", quantity_phrase='a further current', quantity_type='current', unit='A', values=(3.2, 5.0, 7.0), heldout_values=(3.8, 6.0),
    relevant=rv.RelevantWiring('I', "add", 'The coil of the bending magnet driven harder by a further current, the slit still in its place and the pions that pass it still following the same arc, adds that current to the coil current, so I becomes I + q.'),
    scene_clause="A battery charger for the cordless drill stands on the stock shelf of the laboratory, and the pack for this afternoon's mounting work is still low.",
    scene_object_rationale='A battery charger for a cordless drill on the stock shelf of the laboratory is no part of the pion beam, the bending magnet, its coil or the slit; moving it to a faster stage changes only how fast the drill pack is charged, which has no connection with the field of the magnet or the pions.',
    scene_refs=('battery charger',), target_terms=('pion', 'magnet', 'coil', 'slit', 'field', 'current', 'beam', 'arc', 'lifetime', 'run'),
    pairs=(
        _pair0('before the run starts', 'the supply of the bending magnet has been turned up, the slit still in its place, its coil current greater by',
               'the battery charger on the stock shelf has been moved to its fast stage, to fill the drill pack, its output greater by',
               'Moving the battery charger on the stock shelf to its fast stage changes only the charger; the magnet, its coil, the slit and the pions keep their values.',
               ('without any loss of energy', 'perpendicular to the beam'), 'The R sentence refers to the bending magnet and to the slit before the context introduces them.'),
        _pair1('before the run starts', 'the bending magnet', 'driven harder through its coil, the slit still in its place, its current greater by',
               ('without any loss of energy', 'perpendicular to the beam'),
               _earlier("The bending magnet had been driven harder through its coil", "coil current")),
    ),
    notes="M500 phase 4 b24: R is a further coil current of the bending magnet of a pion beam line with its slit fixed, before the run starts (the base states the current when today's session begins); the pair-0 D moves a drill battery charger to its fast stage. No C and no K (see NO_C, NO_K).")

# --- S633 ----------------------------------------------------------------------------------------------------

S633 = _spec(
    "S633", quantity_phrase='a further wavelength', quantity_type='length', unit='nm', values=(20.0, 35.0, 55.0), heldout_values=(28.0, 42.0),
    relevant=rv.RelevantWiring('lam', "add", 'The laser tuned to a longer wavelength by a further amount, its beam still head-on to the ions, adds that wavelength to the wavelength of the laser, so lambda becomes lambda + q.'),
    scene_clause="A grating monochromator on the side bench scans the spectrum of a lamp for a student, and its dial stands too low for the red line of the lamp.",
    scene_object_rationale='A grating monochromator on the side bench scans the spectrum of a lamp for a student and is no part of the laser, the ion beam or the beam line; winding up its dial changes only what it passes to its own detector, which has no connection with the laser light or the ions.',
    scene_refs=('grating monochromator',), target_terms=('laser', 'ion', 'beam line', 'axis', 'wavelength', 'light', 'absorption', 'measurement', 'source', 'frame'),
    pairs=(
        _pair0('before the measurement starts', 'the laser has been tuned longer, its beam still running head-on along the axis, its wavelength longer by',
               'the dial of the grating monochromator has been wound up, to find the red line, its reading higher by',
               'Winding up the dial of the grating monochromator changes only the monochromator; the laser, the ions and the line keep their values.',
               ('head-on to the light', 'at the constant speed'), 'The R sentence refers to the laser and to the ions before the context introduces them.'),
        _pair1('before the measurement starts', 'the laser', 'adjusted toward the red, its beam still head-on to the ions, its wavelength longer by',
               ('head-on to the light', 'at the constant speed'),
               _earlier("The laser had been adjusted toward the red", "wavelength")),
    ),
    notes="M500 phase 4 b24: R is a further vacuum wavelength of a laser whose beam meets a beam of ions head-on, before the measurement starts (the base states the wavelength when today's session begins); the pair-0 D winds up the dial of a grating monochromator. No C and no K (see NO_C, NO_K).")

# --- S634 ----------------------------------------------------------------------------------------------------

S634 = _spec(
    "S634", quantity_phrase='a further potential difference', quantity_type='voltage', unit='kV', values=(45.0, 70.0, 110.0), heldout_values=(55.0, 90.0),
    relevant=rv.RelevantWiring('U', "add", 'A further section of the accelerating column switched on behind the main one, the electrons still flying straight on into the undulator, adds its potential difference to that of the main section, so U becomes U + q.'),
    scene_clause="An X-ray inspection cabinet on the side bench checks solder joints on boards for the afternoon, and its tube potential is too low for the thick boards.",
    scene_object_rationale='A closed X-ray inspection cabinet on the side bench checks solder joints on boards and is no part of the gun, the accelerating column, the undulator or the electron beam; raising its tube potential changes only the cabinet, whose shielding keeps its radiation inside, and has no connection with the potential difference or the radiation of the beam.',
    scene_refs=('X-ray inspection cabinet',), target_terms=('electron', 'undulator', 'column', 'gun', 'beam', 'radiation', 'crest', 'wavelength', 'magnet', 'recording', 'period', 'axis'),
    pairs=(
        _pair0('before the recording starts', "a further section has been switched on behind the main one in the accelerating column, the electrons still flying straight on, the column's potential difference greater by",
               'the X-ray inspection cabinet on the side bench has been moved to a harder setting, to see through the thick boards, its tube potential greater by',
               'Moving the X-ray inspection cabinet to a harder setting changes only the cabinet; the gun, the column, the undulator and the electrons keep their values.',
               ('sideways motion of the electrons is negligible', 'in vacuum and without loss'), 'The R sentence refers to the accelerating column and to the electrons before the context introduces them.'),
        _pair1('before the recording starts', 'the accelerating column', 'given a further section, the electrons still flying straight on, its potential difference greater by',
               ('sideways motion of the electrons is negligible', 'in vacuum and without loss'),
               _earlier("The accelerating column had been given a further section", "potential difference")),
    ),
    notes="M500 phase 4 b24: R is a further potential difference of a second accelerating section behind the main section of the column of an electron gun that feeds a weak undulator, before the recording starts (the base states the potential difference of the main section when today's session begins and that no further section is on); "
          "the pair-0 D moves an X-ray inspection cabinet to a harder setting. No C and no K (see NO_C, NO_K).")

# --- S635 ----------------------------------------------------------------------------------------------------

S635 = _spec(
    "S635", quantity_phrase='a further current', quantity_type='current', unit='A', values=(0.25, 0.70, 1.10), heldout_values=(0.60, 0.85),
    relevant=rv.RelevantWiring('I', "add", 'The grid of the gun eased open by a further current, the electrons still gaining the same energy and the beam keeping the new current throughout the pulse, adds that current to the current of the beam, so I becomes I + q.'),
    scene_clause="A bench power supply under the log desk runs the LED strip that lights the desk, and the strip is too dim to read the log.",
    scene_object_rationale='A bench power supply under the log desk runs a strip of LEDs that lights the desk and is no part of the gun, the beam or the dump; turning it up changes only the brightness of the strip, which has no connection with the current of the electron beam or the momentum of its electrons.',
    scene_refs=('bench power supply',), target_terms=('beam', 'dump', 'electron', 'gun', 'pulse', 'current', 'force', 'grid', 'kilovolt'),
    pairs=(
        _pair0('before the pulse starts', 'the grid of the gun has been eased open, the electron energy unchanged, its beam current greater by',
               'the bench power supply under the log desk has been turned up, to brighten the LED strip, its output greater by',
               'Turning up the bench power supply under the log desk changes only the brightness of the strip; the gun, the beam and the dump keep their values.',
               ('in vacuum and without loss', 'none is scattered back'), 'The R sentence refers to the gun and to the beam before the context introduces them.'),
        _pair1('before the pulse starts', 'the gun', 'driven harder at its grid, the electrons still gaining the same energy, its beam current greater by',
               ('in vacuum and without loss', 'none is scattered back'),
               _earlier("The gun had been driven harder at its grid", "beam current")),
    ),
    notes="M500 phase 4 b24: R is a further beam current during a pulse of an electron gun whose beam is stopped in a dump, before the pulse starts (the base states the current when today's session begins); the pair-0 D turns up a bench power supply that runs an LED strip. No C and no K (see NO_C, NO_K).")

# --- S636 ----------------------------------------------------------------------------------------------------

S636 = _spec(
    "S636", quantity_phrase='a further current', quantity_type='current', unit='A', values=(2.5, 4.0, 6.0), heldout_values=(3.4, 5.5),
    relevant=rv.RelevantWiring('I', "add", 'The dipole magnets of the ring driven harder by a further current, the orbit of the muons keeping its radius, adds that current to the winding current, so I becomes I + q.'),
    scene_clause="A fan heater under the control desk warms the corner where the log books are kept, and it stands at too low a stage for the cold morning.",
    scene_object_rationale='A fan heater under the control desk warms the corner of the log books and is no part of the ring, its magnets, their windings or the muons; moving it to a higher stage changes only the air of the corner, which has no connection with the field of the magnets or the muons in the tube.',
    scene_refs=('fan heater',), target_terms=('muon', 'ring', 'dipole', 'magnet', 'winding', 'current', 'field', 'orbit', 'revolution', 'run'),
    pairs=(
        _pair0('before the run starts', 'the supply of the dipole magnets has been turned up, the orbit radius unchanged, the winding current greater by',
               'the fan heater under the control desk has been moved to a higher stage, to warm the corner, its draw greater by',
               'Moving the fan heater under the control desk to a higher stage changes only the heater; the ring, its magnets, their windings and the muons keep their values.',
               ('without any loss of energy', 'perpendicular to the velocity of the muons'), 'The R sentence refers to the dipole magnets and to the orbit before the context introduces them.'),
        _pair1('before the run starts', 'the ring', 'driven harder through its dipole windings, the orbit radius unchanged, its winding current greater by',
               ('without any loss of energy', 'perpendicular to the velocity of the muons'),
               _earlier("The ring had been driven harder through its dipole windings", "winding current")),
    ),
    notes="M500 phase 4 b24: R is a further winding current of the dipole magnets of a muon storage ring of fixed orbit radius, before the run starts (the base states the current when today's session begins); the pair-0 D moves a fan heater to a higher stage. No C and no K (see NO_C, NO_K).")

# --- S637 ----------------------------------------------------------------------------------------------------

S637 = _spec(
    "S637", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(1.5, 2.5, 4.0), heldout_values=(2.2, 3.2),
    relevant=rv.RelevantWiring('D', "add", 'The detector plane shifted outward along the axis by a further distance, still square across it, adds that distance to its distance from the collision point, so D becomes D + q.'),
    scene_clause="A divider in the parts bin of the bench holds the small connectors apart, and it leaves no room for the new connector strips.",
    scene_object_rationale='A divider in the parts bin of the bench holds small connectors apart and is no part of the collider, its beams, the particles or the detector plane; moving it over changes only the compartments of the bin, which has no connection with the energies of the beams or the flight of the particles.',
    scene_refs=('parts bin',), target_terms=('collider', 'positron', 'electron', 'particle', 'plane', 'detector', 'axis', 'beam', 'collision', 'decay', 'share', 'data'),
    pairs=(
        _pair0('before the data taking starts', 'the plane has been shifted outward on its mount, still square across the axis, its distance from the collision point greater by',
               'the divider in the parts bin has been moved over, to make room for the new strips, its compartment wider by',
               'Moving over the divider in the parts bin changes only the bin; the collider, its beams, the particles and the plane keep their values.',
               ('head-on collision', 'no momentum in the frame of the centre of momentum'), 'The R sentence refers to the plane and to the collision point before the context introduces them.'),
        _pair1('before the data taking starts', 'the detector plane', 'moved out along the beam axis, still square across it, its distance from the collision point greater by',
               ('head-on collision', 'no momentum in the frame of the centre of momentum'),
               _earlier("The detector plane had been moved out along the beam axis", "distance")),
    ),
    notes="M500 phase 4 b24: R is a further distance of a detector plane from the collision point of an asymmetric electron-positron collider, before the data taking starts (the base states the distance when today's session begins); the pair-0 D moves over the divider in a parts bin. No C and no K (see NO_C, NO_K).")

# --- S638 ----------------------------------------------------------------------------------------------------

S638 = _spec(
    "S638", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(10.0, 20.0, 35.0), heldout_values=(15.0, 25.0),
    relevant=rv.RelevantWiring('th', "add", 'The detector arm swung farther round from the beam direction by a further angle, still looking at the small region behind the cell, adds that angle to its angle, so theta becomes theta + q.'),
    scene_clause="A tablet stand on the control desk shows the run sheet to the shift, and it leans too far back for the sheet to be read.",
    scene_object_rationale='A tablet stand on the control desk shows the run sheet to the shift and is no part of the accelerator, the gas cell, the hydrogen beam or the detector arm; tilting it forward changes only what is read on the tablet, which has no connection with the light of the atoms or the wavelength that the detector records.',
    scene_refs=('tablet stand',), target_terms=('detector', 'arm', 'cell', 'beam', 'hydrogen', 'atom', 'light', 'wavelength', 'observation', 'proton'),
    pairs=(
        _pair0('before the observation starts', 'the detector arm has been swung farther round from the beam, still looking at the region behind the cell, its angle greater by',
               'the tablet stand on the control desk has been tilted forward, to make the sheet readable, its tilt steeper by',
               'Tilting the tablet stand on the control desk forward changes only the stand; the accelerator, the cell, the hydrogen beam and the detector arm keep their values.',
               ('in vacuum and without loss', 'leaves their speed'), 'The R sentence refers to the detector arm and to the cell before the context introduces them.'),
        _pair1('before the observation starts', 'the arm of the detector', 'turned away from the beam direction, still looking at the same region, its angle greater by',
               ('in vacuum and without loss', 'leaves their speed'),
               _earlier("The arm of the detector had been turned away from the beam direction", "angle")),
    ),
    notes="M500 phase 4 b24: R is a further angle of a detector arm that looks at the Lyman-alpha light of a fast hydrogen beam, before the observation starts (the base states the angle when today's session begins); the pair-0 D tilts forward a tablet stand. No C and no K (see NO_C, NO_K).")

# --- S639 ----------------------------------------------------------------------------------------------------

S639 = _spec(
    "S639", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(10.0, 15.0, 25.0), heldout_values=(12.0, 20.0),
    relevant=rv.RelevantWiring('L', "add", 'The screen slid farther out along the axis by a further distance, still square across it, adds that distance to its distance from the foil, so L becomes L + q.'),
    scene_clause="A bookend on the reference shelf by the control desk holds up the manuals, and it leaves no room for the new manual.",
    scene_object_rationale='A bookend on the reference shelf by the control desk holds up manuals and is no part of the gun, the foil, the electrons or the screen; moving it along the shelf changes only where the manuals stand, which has no connection with the paths of the electrons or the spots on the screen.',
    scene_refs=('reference shelf',), target_terms=('foil', 'screen', 'electron', 'beam', 'gun', 'collision', 'spot', 'pulse', 'axis'),
    pairs=(
        _pair0('before the pulse is fired', 'the screen has been slid farther out along the axis, still square across it, its distance from the foil greater by',
               'the bookend on the reference shelf has been moved along, to make room for the new manual, its row of manuals longer by',
               'Moving the bookend along the reference shelf changes only the shelf; the gun, the foil, the electrons and the screen keep their values.',
               ('treated as free and at rest', 'equal energies'), 'The R sentence refers to the screen and to the foil before the context introduces them.'),
        _pair1('before the pulse is fired', 'the screen', 'slid out from the foil on its rail, still square across the axis, its distance from it greater by',
               ('treated as free and at rest', 'equal energies'),
               _earlier("The screen had been slid out from the foil on its rail", "distance")),
    ),
    notes="M500 phase 4 b24: R is a further distance of a screen from a thin foil that scatters an electron beam elastically, before the pulse is fired (the base states the distance when today's session begins); the pair-0 D moves a bookend along a reference shelf. No C and no K (see NO_C, NO_K).")

# --- S640 ----------------------------------------------------------------------------------------------------

S640 = _spec(
    "S640", quantity_phrase='a further length', quantity_type='length', unit='m', values=(4.0, 6.0, 10.0), heldout_values=(5.0, 8.0),
    relevant=rv.RelevantWiring('L', "add", 'A further section of tube joined onto the downstream end, in line with the tube and under the same vacuum, adds its length to the length of the tube, so L becomes L + q.'),
    scene_clause="A strip of yellow tape marks the walkway across the laboratory floor to the control room, and it stops short of the new door.",
    scene_object_rationale='A strip of yellow tape marks the walkway across the laboratory floor and is no part of the muon source, the flight tube or its vacuum; laying it further changes only the marking of the floor, which has no connection with the speed of the muons or the length of the tube.',
    scene_refs=('strip of yellow tape',), target_terms=('muon', 'tube', 'clock', 'flight', 'bunch', 'speed', 'passage', 'vacuum'),
    pairs=(
        _pair0('before the flight starts', 'a further section has been joined onto the downstream end of the tube, in line with it, its length greater by',
               'the strip of yellow tape marking the walkway has been laid further, to reach the new door, its length longer by',
               'Laying the strip of yellow tape further changes only the marking of the floor; the muons, the flight tube and its vacuum keep their values.',
               ('straight along the axis', 'evacuated tube'), 'The R sentence refers to the tube before the context introduces it.'),
        _pair1('before the flight starts', 'the tube', 'given a further section at its downstream end, in line and under the same vacuum, its length greater by',
               ('straight along the axis', 'evacuated tube'),
               _earlier("The tube had been given a further section at its downstream end", "length")),
    ),
    notes="M500 phase 4 b24: R is a further length of a flight tube through which a bunch of muons flies at a fixed speed, before the flight starts (the base states the length when today's session begins); the pair-0 D lays a strip of yellow floor tape further. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S631, S632, S633, S634, S635, S636, S637, S638, S639, S640)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

_NO_C_COMMON = "no quantity that the base text leaves out enters a relation and then cancels for a physical reason; every quantity of the base is an input that survives into the answer"
NO_C: dict[str, str] = {
    'S631': 'The distance in the frame of the electrons follows from the gun voltage, the constants and the distance in the laboratory, all of which survive; ' + _NO_C_COMMON + '.',
    'S632': 'The lifetime follows from the field per ampere, the current, the arc radius, the rest mass and the rest lifetime, all of which survive; ' + _NO_C_COMMON + '.',
    'S633': 'The wavelength follows from the speed of the ions and the wavelength of the laser, both of which survive; ' + _NO_C_COMMON + '.',
    'S634': 'The wavelength follows from the gun voltage and the period of the undulator, both of which survive; ' + _NO_C_COMMON + '.',
    'S635': 'The force follows from the gun voltage and the beam current, both of which survive; ' + _NO_C_COMMON + '.',
    'S636': 'The number of revolutions equals e B tau_0/(2 pi m), so the orbit radius R drops out of it, but R is a stated input of the base text (the momentum of the muons is e B R), and a C sentence that gave the ring another radius would contradict the stated one; ' + _NO_C_COMMON + '.',
    'S637': 'The share follows from the two beam energies, the lifetime of the particle and the distance of the plane, all of which survive; the mass of the particle X is no input of the problem and cannot be offered as a cancelling quantity, because with no momentum in the centre-of-momentum frame the mass of a single particle X would be fixed by the energy of the pair.',
    'S638': 'The wavelength follows from the proton voltage, the rest wavelength and the angle of the arm, all of which survive; ' + _NO_C_COMMON + '.',
    'S639': 'The separation follows from the gun voltage and the distance of the screen, both of which survive; ' + _NO_C_COMMON + '.',
    'S640': 'The time on the clock follows from the speed of the muons and the length of the tube, both of which survive; ' + _NO_C_COMMON + '.',
}
_NO_K_COMMON = "the exact relativistic formulas of the problem hold at every value of the problem, and no quantity of the problem selects another exact law"
NO_K: dict[str, str] = {
    'S631': 'Length contraction by the factor 1/gamma holds at every speed of the problem; ' + _NO_K_COMMON + '.',
    'S632': 'Time dilation of the mean lifetime holds at every momentum of the problem; ' + _NO_K_COMMON + '.',
    'S633': 'The head-on Doppler factor holds at every speed of the problem; ' + _NO_K_COMMON + '.',
    'S634': 'The distance between neighbouring crests holds at every speed of the problem below the speed of light; ' + _NO_K_COMMON + '.',
    'S635': 'The relativistic momentum holds at every voltage of the problem; the classical momentum sqrt(2 m T) is only an approximation, not an exact law on a complement, so no K quantity is offered.',
    'S636': 'Time dilation and the exact orbit hold at every current of the problem; ' + _NO_K_COMMON + '.',
    'S637': 'The decay length beta gamma c tau holds at every energy of the problem; ' + _NO_K_COMMON + '.',
    'S638': 'The Doppler factor of a moving emitter holds at every angle of the problem; ' + _NO_K_COMMON + '.',
    'S639': 'The symmetric elastic collision holds at every voltage of the problem; the classical right angle between the outgoing electrons is only an approximation, not an exact law on a complement, so no K quantity is offered.',
    'S640': 'Time dilation holds at every speed of the problem; ' + _NO_K_COMMON + '.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S631': (('what is the distance between the two scanners in the frame in which the electrons are at rest', 'distance between the two scanners'), ('Lp', 'distance', 'L')),
    'S632': (('what is the mean lifetime in the laboratory frame of the pions', 'mean lifetime'), ('tau', 'lifetime', 'tau_lab')),
    'S633': (('what wavelength does the laser light have in the frame in which the ions are at rest', 'wavelength does the laser light have'), ('lamp', 'wavelength', 'lambda')),
    'S634': (('what is the wavelength of the radiation that the electrons send forward', 'wavelength of the radiation'), ('lam', 'wavelength', 'lambda')),
    'S635': (('what force does the beam exert on the dump', 'force does the beam exert'), ('F', 'force', 'f')),
    'S636': (('how many revolutions does a muon make in one mean lifetime', 'how many revolutions'), ('N', 'count', 'revolutions')),
    'S637': (('what share of the particles x decay before they reach the plane', 'share of the particles'), ('frac', 'share', 'fraction')),
    'S638': (('what wavelength does the detector record for the line', 'wavelength does the detector record'), ('lam', 'wavelength', 'lambda')),
    'S639': (('what is the distance between the two spots of one collision on the screen', 'distance between the two spots'), ('sep', 'separation', 'distance')),
    'S640': (('what time passes on the clock of a muon while it crosses the tube', 'time passes on the clock'), ('tp', 'time', 'proper_time')),
}
