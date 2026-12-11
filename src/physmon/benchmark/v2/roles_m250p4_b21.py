"""M500 phase 4, batch b21: v2.1 role-by-value specifications for the new structures S601 to S610 (solid-state physics: elasticity, thermal expansion, lattices and diffraction, phonons and the magnetism of materials; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session, and that can be changed and changed back on the same object (the load on the hanger of a Searle's apparatus,
  the gap of an electromagnet, the setting of a stage controller, the distance of a hanger from a clamp, the setting of the controller of a heating jacket, the distance of a detector, the angle of a collecting arm, the setting of a heating stage, the setting of a cryostat, the setting of a thermostatted chamber).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts (before the vernier is read,
  the coil current is switched on, the spectrum is recorded, the deflection is read, the jacket is switched on, the shutter is opened, the scan starts, the measurement of the heat capacity starts), with one reading (lessons N, W and X); every R sentence says how the change enters
  (the wire hanging still, the coil current staying at its value, the crystal or rod or salt then held at the new setting, the load staying on the hanger, the detector square to the beam, the laser beam staying where it is: lesson GG), and every question counts the quantity as it stands while the measured process lasts;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same laboratory near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than
  the target, takes no part in the experiment and receives a routine action of the same unit as the R quantity: a glue press, a bench grinder, a hot mounting press, a magnifier on a swing arm, a laminator, a camera on a copy stand, a drafting table, a dry-block heater,
  the chiller of a sputter coater and a melting-point apparatus. A different object is used in every structure of the batch and none was used in b01 to b20. In every R0, D0, N0 sentence the amount is attached to a plain phrase that says what changed in that object's own terms
  ("..., its load heavier by 1.5 kg", "..., its setting higher by 25 K", "... by a modest amount"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", the same object as the R quantity,
  never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R
  sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* two C quantities (S605: the length of the rod held between rigid walls, which cancels from the thermal force; S610: the length of the column of salt in a Gouy tube, which cancels from the Gouy force) and one K quantity (S607: the absorption edge of the glass, which decides whether the laser light
  passes through the glass at all); the reasons for every other absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b21 as lg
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
KV0, KV1, KV2, KH0, KH1 = 125.0, 135.0, 170.0, 130.0, 175.0  # absorption edges of the glass (nm), K values


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b21)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S601 ----------------------------------------------------------------------------------------------------

S601 = _spec(
    "S601", quantity_phrase='a further mass', quantity_type='mass', unit='kg', values=(1.5, 2.5, 3.4), heldout_values=(2.2, 3.0),
    relevant=rv.RelevantWiring('M', "add", 'Further slotted masses put on the hanger, the wire then hanging still, add their mass to the slotted masses that the wire carries, so M becomes M + q.'),
    scene_clause='A small glue press on the side bench holds two freshly glued blocks of a fixture, and their glue line is still opening at one corner.',
    scene_object_rationale='A small glue press on the side bench holds two glued blocks of a fixture and is no part of the wire, its support, the hanger or the vernier; loading the press with weights changes only how hard the press holds its blocks, which has no connection with the extension of the wire.',
    scene_refs=('glue press',), target_terms=('wire', 'hanger', 'slotted', 'extension', 'vernier', 'steel', 'support', 'searle', 'stretch'),
    pairs=(
        _pair0('before the vernier is read', 'the hanger has been loaded with further slotted masses, the wire then hanging still and straight, its load heavier by',
               'the glue press on the side bench has been loaded with weights, to close a glue line, its load heavier by',
               'Loading the glue press with weights changes only the press and its blocks; the wire, the hanger and the vernier keep their values.',
               ('for every load here', 'the wire hangs still'), 'The R sentence refers to the hanger and to the wire before the context introduces them.'),
        _pair1('before the vernier is read', 'the load on the hanger', 'increased with further slotted masses, the wire then hanging still, its load heavier by',
               ('for every load here', 'the wire hangs still'),
               _earlier("The load on the hanger had been increased", "load")),
    ),
    notes="M500 phase 4 b21: R is a further mass of slotted masses on the hanger of a Searle's apparatus, before the vernier is read (the base states the slotted masses when today's session begins); the pair-0 D loads a glue press with weights. No C and no K (see NO_C, NO_K).")

# --- S602 ----------------------------------------------------------------------------------------------------

S602 = _spec(
    "S602", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(1.5, 2.3, 3.5), heldout_values=(1.8, 3.0),
    relevant=rv.RelevantWiring('gw', "add", 'The movable pole piece wound back with the handwheel by a further distance, with the coil current at its value and the iron path taken as unchanged, adds that distance to the width of the gap, so g becomes g + q.'),
    scene_clause='A bench grinder on the side bench sharpens the scribers, and its wheel has worn down, leaving the tool rest too far from it.',
    scene_object_rationale='A bench grinder on the side bench sharpens scribers and is no part of the electromagnet, its coil or the load cell; it stands well away from the magnet, whose field is confined to its iron and the space between the pole faces, so moving its tool rest changes only how close the rest sits to the wheel, which has no connection with the pull between the faces.',
    scene_refs=('bench grinder',), target_terms=('pole', 'magnet', 'coil', 'iron', 'core', 'force', 'field', 'handwheel', 'load cell', 'gap', 'turns', 'pull'),
    pairs=(
        _pair0('before the coil current is switched on', 'the movable pole piece has been wound back with the handwheel, the coil current staying at its value, its gap wider by',
               'the tool rest of the bench grinder has been moved in, to sit close to the worn wheel, its edge nearer by',
               'Moving the tool rest of the bench grinder changes only the grinder; the electromagnet, its coil and the load cell keep their values.',
               ('no fringing and no leakage', 'whatever the width of the gap'), 'The R sentence refers to the pole piece and to the handwheel before the context introduces them.'),
        _pair1('before the coil current is switched on', 'the gap between the pole faces', 'widened with the handwheel, the coil current staying at its value, its width greater by',
               ('no fringing and no leakage', 'whatever the width of the gap'),
               _earlier("The gap between the pole faces had been widened", "width")),
    ),
    notes="M500 phase 4 b21: R is a further width of the air gap of an iron-cored electromagnet, set with the handwheel before the coil current is switched on (the base states the gap when today's session begins); the pair-0 D moves in the tool rest of a bench grinder. No C and no K (see NO_C, NO_K).")

# --- S603 ----------------------------------------------------------------------------------------------------

S603 = _spec(
    "S603", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(25.0, 40.0, 55.0), heldout_values=(35.0, 50.0),
    relevant=rv.RelevantWiring('T', "add", 'The stage controller turned up by a further temperature, the crystal then held at the new setting, adds that temperature to the setting, so T becomes T + q.'),
    scene_clause='A hot mounting press on the side bench embeds a steel part in resin for polishing, and the resin is curing too slowly.',
    scene_object_rationale='A hot mounting press on the side bench embeds a steel part in resin and is no part of the crystal, its stage, the controller or the laser; turning up the press changes only the temperature of the resin in the press, which has no connection with the temperature of the stage or the phonons of the crystal.',
    scene_refs=('mounting press',), target_terms=('silicon', 'crystal', 'phonon', 'mode', 'raman', 'spectrum', 'stage', 'laser', 'controller', 'wavenumber'),
    pairs=(
        _pair0('before the spectrum is recorded', 'the controller of the stage has been turned up, the crystal then being held there, its setting higher by',
               'the hot mounting press on the side bench has been turned up, to cure the resin, its setting higher by',
               'Turning up the hot mounting press changes only the press and its resin; the crystal, its stage and the controller keep their values.',
               ('too weak to warm the crystal', 'holds it at its setting'), 'The R sentence refers to the stage and to the crystal before the context introduces them.'),
        _pair1('before the spectrum is recorded', 'the stage', 'turned up at its controller and then held there, its setting higher by',
               ('too weak to warm the crystal', 'holds it at its setting'),
               _earlier("The stage had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b21: R is a further temperature setting of the stage of a silicon crystal whose optical phonon mode is studied, before the spectrum is recorded (the base states the setting when today's session begins); the pair-0 D turns up a hot mounting press. No C and no K (see NO_C, NO_K).")

# --- S604 ----------------------------------------------------------------------------------------------------

S604 = _spec(
    "S604", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(5.0, 8.0, 12.0), heldout_values=(6.0, 9.0),
    relevant=rv.RelevantWiring('a', "add", 'The hanger slid farther out along the strip by a further distance, with its load staying on it, adds that distance to its distance from the clamp, so a becomes a + q.'),
    scene_clause='A magnifier on a swing arm at the side bench is used to check small parts, and it does not reach the tray that holds them.',
    scene_object_rationale='A magnifier on a swing arm at the side bench is used to check small parts and is no part of the strip, the clamp or the hanger; drawing out its arm changes only where the magnifier sits over the bench, which has no connection with the bending of the strip.',
    scene_refs=('magnifier',), target_terms=('strip', 'steel', 'hanger', 'clamp', 'deflection', 'load', 'beam', 'bend'),
    pairs=(
        _pair0('before the deflection is read', 'the hanger has been slid farther out along the strip from the clamp, its load staying on it, its distance greater by',
               'the swing arm of the magnifier on the side bench has been drawn out, to reach the tray, its reach longer by',
               'Drawing out the swing arm of the magnifier changes only where the magnifier sits; the strip, the clamp and the hanger keep their values.',
               ('rigidly at one end', 'under its own weight alone'), 'The R sentence refers to the hanger and to the strip before the context introduces them.'),
        _pair1('before the deflection is read', 'the hanger', 'slid outward along the strip, its load staying on it, its distance from the clamp greater by',
               ('rigidly at one end', 'under its own weight alone'),
               _earlier("The hanger had been slid outward along the strip", "distance")),
    ),
    notes="M500 phase 4 b21: R is a further distance of a hanger from the clamp of a horizontal steel strip, before the deflection is read (the base states the distance when today's session begins); the pair-0 D draws out the swing arm of a magnifier. No C and no K (see NO_C, NO_K).")

# --- S605 ----------------------------------------------------------------------------------------------------

S605_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of the rod", "length", "cm", (9.0, 12.0, 14.0), "The rod between the walls {relation} {value} {unit}.",
        (P("c0", "has a length of"), P("c1", "measures")),
        "E*(pi*dd**2/4)*(alpha*q*dT)/q",
        ("the free expansion that the walls prevent is alpha q dT, where q is the length of the rod and dT the rise of its temperature",
         "the compressive strain is that expansion divided by the length q, so q cancels and the stress is E alpha dT, whatever the length"),
        "E*(pi*dd**2/4)*alpha*dT*(q/0.10)", nonnumeric_fill=KNOWN),
    "standard", "That the thermal stress in a rod held between rigid walls is E alpha dT for a temperature rise dT, whatever the length of the rod, is the standard textbook result: a longer rod would expand more if it were free, but the same compressive strain, the free expansion over the length, holds it back.",
    (11.0, 13.0))

S605 = _spec(
    "S605", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(10.0, 15.0, 22.0), heldout_values=(12.0, 18.0),
    relevant=rv.RelevantWiring('dT', "add", 'The controller of the jacket turned up by a further temperature, the rod then held uniformly at the new setting, adds that temperature to the set rise above the temperature of the room, so dT becomes dT + q.'),
    cancelling=S605_C,
    scene_clause='A laminator on the side bench seals the run sheets in plastic pouches, and the pouches come out cloudy.',
    scene_object_rationale='A laminator on the side bench seals the run sheets in plastic pouches and is no part of the rod, the frame, the walls or the jacket; turning up the laminator changes only the temperature of its rollers, which has no connection with the temperature of the rod or its force on the walls.',
    scene_refs=('laminator',), target_terms=('rod', 'aluminium', 'wall', 'frame', 'jacket', 'controller', 'force', 'stress', 'expan', 'heat'),
    pairs=(
        _pair0('before the jacket is switched on', 'the controller of the jacket has been turned up, the rod then being held there, its setting higher by',
               'the laminator on the side bench has been turned up, to clear the cloudy pouches, its setting higher by',
               'Turning up the laminator changes only the laminator and its pouches; the rod, the frame and the jacket keep their values.',
               ('does not change its size', 'without heating the frame'), 'The R sentence refers to the jacket and to the rod before the context introduces them.'),
        _pair1('before the jacket is switched on', 'the jacket', 'turned up at its controller and then held there, its setting higher by',
               ('does not change its size', 'without heating the frame'),
               _earlier("The jacket had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b21: R is a further temperature setting of the jacket that heats an aluminium rod between rigid walls, before the jacket is switched on (the base states the setting when today's session begins); the pair-0 D turns up a laminator. "
          "C is the length of the rod, which cancels from the thermal force. No K (see NO_K).")

# --- S606 ----------------------------------------------------------------------------------------------------

S606 = _spec(
    "S606", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(20.0, 35.0, 50.0), heldout_values=(25.0, 45.0),
    relevant=rv.RelevantWiring('D', "add", 'The detector moved back along the beam by a further distance, staying square to the beam and centred on it, adds that distance to its distance from the powder, so D becomes D + q.'),
    scene_clause='A camera on a copy stand at the side bench photographs polished parts for the log, and it sits too low to fit a whole part in the frame.',
    scene_object_rationale='A camera on a copy stand at the side bench photographs polished parts and is no part of the powder, the X-ray beam or the detector; raising the camera changes only the view of the camera, which has no connection with the X-rays reflected by the powder or the ring they draw.',
    scene_refs=('copy stand',), target_terms=('silicon', 'powder', 'x-ray', 'beam', 'detector', 'ring', 'reflection', 'lattice', 'shutter', 'bragg', 'planes', 'grain'),
    pairs=(
        _pair0('before the shutter is opened', 'the detector has been moved back along the beam, square to it and centred on it, its distance greater by',
               'the camera on the copy stand has been raised, to fit a whole part in the frame, its height greater by',
               'Raising the camera on the copy stand changes only the camera; the powder, the beam and the detector keep their values.',
               ('large enough to hold the whole ring', 'refraction is neglected'), 'The R sentence refers to the detector and to the beam before the context introduces them.'),
        _pair1('before the shutter is opened', 'the detector', 'slid farther from the powder, staying square to the beam and centred on it, its distance greater by',
               ('large enough to hold the whole ring', 'refraction is neglected'),
               _earlier("The detector had been slid farther from the powder", "distance")),
    ),
    notes="M500 phase 4 b21: R is a further distance of a flat detector from a silicon powder in an X-ray beam, before the shutter is opened (the base states the distance when today's session begins); the pair-0 D raises the camera of a copy stand. No C and no K (see NO_C, NO_K).")

# --- S607 ----------------------------------------------------------------------------------------------------

S607_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the absorption edge of the glass", "length", "nm", (KV0, KV1, KV2),
        "The absorption edge of the glass {relation} {value} {unit}.",
        (P("k0", "lies at the wavelength"), P("k1", "has been measured at the wavelength")),
        "q < lam", "0*q", 700.0, nonnumeric_fill=KNOWN),
    r2.KOut(False, "The problem states that the glass absorbs light only at wavelengths shorter than its absorption edge and that the laser wavelength is longer than that edge, so that the glass is transparent to the laser light; an edge q at or beyond the laser wavelength would contradict "
                   "that statement, the glass would absorb the laser light close to its surface, no light would reach the axis to be scattered, and there would be no Brillouin line to measure."),
    (KH0, KH1))

S607 = _spec(
    "S607", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(20.0, 35.0, 50.0), heldout_values=(25.0, 45.0),
    relevant=rv.RelevantWiring('th', "add", 'The collecting arm swung farther round the axis by a further angle, with the laser beam staying where it is, adds that angle to the scattering angle, so theta becomes theta + q.'),
    conditional=S607_K,
    scene_clause='A drafting table on the side bench holds the drawing of a new mount, and its board lies too flat to read from the stool.',
    scene_object_rationale='A drafting table on the side bench holds the drawing of a new mount and is no part of the glass, the laser, the arm or the interferometer; tilting up its board changes only the slope of the board, which has no connection with the light scattered in the glass or its frequency shift.',
    scene_refs=('drafting table',), target_terms=('glass', 'silica', 'cylinder', 'laser', 'brillouin', 'phonon', 'arm', 'scatter', 'interferometer', 'sound', 'beam', 'light', 'shift'),
    pairs=(
        _pair0('before the scan starts', 'the collecting arm has been swung farther round the cylinder, the laser beam staying where it is, its angle wider by',
               'the board of the drafting table on the side bench has been tilted up, to read the drawing, its tilt steeper by',
               'Tilting up the board of the drafting table changes only the slope of the board; the glass, the laser, the arm and the interferometer keep their values.',
               ('both beams cross the curved surface at right angles', 'in every direction'), 'The R sentence refers to the arm and to the laser beam before the context introduces them.'),
        _pair1('before the scan starts', 'the collecting arm', 'turned farther about the axis, the laser beam staying where it is, its scattering angle larger by',
               ('both beams cross the curved surface at right angles', 'in every direction'),
               _earlier("The collecting arm had been turned farther about the axis", "angle")),
    ),
    notes="M500 phase 4 b21: R is a further scattering angle of the collecting arm round a fused silica cylinder, before the scan of the interferometer starts (the base states the angle when today's session begins); the pair-0 D tilts up the board of a drafting table. "
          "K is the absorption edge of the glass: short of the laser wavelength it does not enter, at or beyond it the glass absorbs the laser light and there is no Brillouin line. No C (see NO_C).")

# --- S608 ----------------------------------------------------------------------------------------------------

S608 = _spec(
    "S608", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(25.0, 40.0, 55.0), heldout_values=(30.0, 50.0),
    relevant=rv.RelevantWiring('dT', "add", 'The controller of the heating stage turned up by a further temperature, the crystal then held uniformly at the new setting and free to expand, adds that temperature to the set rise above the temperature of the room, so dT becomes dT + q.'),
    scene_clause='A dry-block heater on the side bench warms vials of mounting epoxy, and the epoxy in them is still too thick to pour.',
    scene_object_rationale='A dry-block heater on the side bench warms vials of mounting epoxy and is no part of the crystal, the heating stage, its controller or the diffractometer; turning up the heater changes only the temperature of its block and vials, which has no connection with the lattice of the crystal or its Bragg angle.',
    scene_refs=('dry-block heater',), target_terms=('silicon', 'crystal', 'stage', 'controller', 'x-ray', 'bragg', 'lattice', 'diffractometer', 'reflection', 'scan', 'planes'),
    pairs=(
        _pair0('before the scan starts', 'the controller of the heating stage has been turned up, the crystal then held there uniformly, its setting higher by',
               'the dry-block heater on the side bench has been turned up, to thin the epoxy, its setting higher by',
               'Turning up the dry-block heater changes only the heater and its vials; the crystal, the heating stage and the diffractometer keep their values.',
               ('rests free on a heating stage', 'the wavelength does not change'), 'The R sentence refers to the heating stage and to the crystal before the context introduces them.'),
        _pair1('before the scan starts', 'the heating stage', 'turned up at its controller and then held there, its setting higher by',
               ('rests free on a heating stage', 'the wavelength does not change'),
               _earlier("The heating stage had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b21: R is a further temperature setting of the heating stage under a free silicon crystal in a diffractometer, before the scan starts (the base states the setting when today's session begins); the pair-0 D turns up a dry-block heater. No C and no K (see NO_C, NO_K).")

# --- S609 ----------------------------------------------------------------------------------------------------

S609 = _spec(
    "S609", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(2.0, 3.0, 4.0), heldout_values=(2.5, 3.5),
    relevant=rv.RelevantWiring('T', "add", 'The cryostat controller turned up by a further temperature, the crystal then held at the new setting, adds that temperature to the setting, so T becomes T + q.'),
    scene_clause='The chiller of the sputter coater on the side bench runs too cold, and water condenses on its lines.',
    scene_object_rationale='The chiller of the sputter coater on the side bench cools the coater and is no part of the crystal, the cryostat or its controller; turning up the chiller changes only the temperature of its cooling water, which has no connection with the temperature of the cold stage or the heat capacity of the crystal.',
    scene_refs=('sputter coater',), target_terms=('silicon', 'crystal', 'cryostat', 'stage', 'controller', 'debye', 'heat capacity', 'sound', 'lattice', 'phonon'),
    pairs=(
        _pair0('before the measurement starts', 'the controller of the cryostat has been turned up, the crystal then being held there, its setting higher by',
               'the chiller of the sputter coater has been turned up, to stop its lines sweating, its setting higher by',
               'Turning up the chiller of the sputter coater changes only the chiller and its water; the crystal, the cryostat and its controller keep their values.',
               ('only the lattice holds heat', 'far below θ_D'), 'The R sentence refers to the cryostat and to the crystal before the context introduces them.'),
        _pair1('before the measurement starts', 'the cold stage', 'turned up at its controller and then held there, its setting higher by',
               ('only the lattice holds heat', 'far below θ_D'),
               _earlier("The cold stage had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b21: R is a further temperature setting of the cold stage of a cryostat holding a silicon crystal, before the measurement of the heat capacity starts (the base states the setting when today's session begins); the pair-0 D turns up the chiller of a sputter coater. No C and no K (see NO_C, NO_K).")

# --- S610 ----------------------------------------------------------------------------------------------------

S610_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of the column of salt", "length", "cm", (13.0, 15.0, 18.0), "The column of salt in the tube {relation} {value} {unit}.",
        (P("c0", "has a length of"), P("c1", "is packed to a length of")),
        "(Cc/T)*(A*q)*(kI*I)**2/(2*mu0*q)/g",
        ("lowering the column by a small distance dz adds a slice of volume A dz at its lower end, where the field is B, and removes one at its upper end, where the field is negligible; the magnetic energy of the column of length q falls by chi B^2 A dz/(2 mu0)",
         "the downward force is that fall of energy per unit distance, chi A B^2/(2 mu0), so the length q of the column drops out"),
        "(Cc/T)*(A*q)*(kI*I)**2/(2*mu0*g*0.05)", nonnumeric_fill=KNOWN),
    "standard", "That the Gouy force depends only on the cross-section of the column and the fields at its two ends, not on the length of the column, is the standard result of the Gouy method: only the slices that enter or leave the field as the column moves change its magnetic energy.",
    (14.0, 16.0))

S610 = _spec(
    "S610", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(15.0, 25.0, 35.0), heldout_values=(18.0, 30.0),
    relevant=rv.RelevantWiring('T', "add", 'The controller of the chamber turned up by a further temperature, the salt then held at the new setting, adds that temperature to the setting, so T becomes T + q.'),
    cancelling=S610_C,
    scene_clause='A melting-point apparatus on the side bench checks a batch of wax, and its block warms too slowly to reach the melt.',
    scene_object_rationale='A melting-point apparatus on the side bench checks a batch of wax and is no part of the tube, the salt, the balance, the chamber or the electromagnet; it stands well away from the magnet, so turning it up changes only the temperature of its block, which has no connection with the temperature of the salt or the pull of the field on it.',
    scene_refs=('melting-point apparatus',), target_terms=('salt', 'tube', 'balance', 'magnet', 'coil', 'field', 'chamber', 'controller', 'gouy', 'column', 'pole', 'curie', 'suscept'),
    pairs=(
        _pair0('before the coil current is switched on', 'the controller of the chamber has been turned up, the salt then being held there, its setting higher by',
               'the melting-point apparatus on the side bench has been turned up, to reach the melt sooner, its setting higher by',
               'Turning up the melting-point apparatus changes only the apparatus and its wax; the salt, the chamber, the balance and the magnet keep their values.',
               ('the field does not warm it', 'where the field is negligible'), 'The R sentence refers to the chamber and to the salt before the context introduces them.'),
        _pair1('before the coil current is switched on', 'the chamber', 'turned up at its controller and then held there, its setting higher by',
               ('the field does not warm it', 'where the field is negligible'),
               _earlier("The chamber had been turned up at its controller", "setting")),
    ),
    notes="M500 phase 4 b21: R is a further temperature setting of the thermostatted chamber round the tube of a Gouy balance, before the coil current is switched on (the base states the setting when today's session begins); the pair-0 D turns up a melting-point apparatus. "
          "C is the length of the column of salt, which cancels from the Gouy force. No K (see NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S601, S602, S603, S604, S605, S606, S607, S608, S609, S610)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S607": "transparency beyond the absorption edge against absorption short of it: with the edge at a wavelength shorter than the laser wavelength the glass passes the laser light and the Brillouin shift is 2 n v sin(theta/2)/lambda, independent of the edge; "
            "with the edge at or beyond the laser wavelength the glass absorbs the light near its surface and there is no scattered line",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S601': 'The extension follows from the length, the area, Young\'s modulus, g and the load, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S602': 'The pull follows from the area, the turns, the current, the permeabilities, the iron path and the gap, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S603': 'The mean occupation follows from the wavenumber, the constants and the temperature, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S604': 'The deflection follows from the width, the thickness, the load, Young\'s modulus, g and the distance of the hanger, all of which survive; the length of the strip beyond the hanger carries no bending moment, but it enters no relation and so cannot be offered as a cancelling quantity.',
    'S606': 'The radius follows from the wavelength, the lattice constant and the distance, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S607': 'The shift follows from the wavelength, the refractive index, the sound speed and the angle, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S608': 'The fall of the angle follows from the lattice constant, the expansion coefficient, both temperatures and the wavelength, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S609': 'The heat capacity follows from the atom density, the volume, the two sound speeds, the constants and the temperature, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
}
NO_K: dict[str, str] = {
    'S601': 'Hooke\'s law is the stated law for every load of the problem; yielding at a far larger load has no exact law in the stated quantities, and no quantity of the problem selects it.',
    'S602': 'The linear magnetic circuit is the stated model for every gap of the problem; saturation of the iron at a far larger current has no exact law in the stated quantities, and no quantity of the problem selects it.',
    'S603': 'The Bose-Einstein occupation of one harmonic mode holds at every temperature of the problem; no quantity of the problem selects another exact law.',
    'S604': 'The small-deflection cantilever law is the stated law for every distance of the problem; large deflections have no closed law in the stated quantities, and a hanger beyond the end of the strip is not a value the problem allows.',
    'S605': 'The thermal stress law holds while the rod stays elastic and straight, which covers the whole range of the problem; buckling and yielding have no exact law in the stated quantities, so a K would be fake.',
    'S606': 'The first-order reflection exists whenever lambda/(2 d) is below one, which holds with a wide margin for the stated wavelength and lattice; the wavelength and the lattice are stated inputs, and no unstated quantity of the problem selects the switch.',
    'S608': 'Bragg\'s law with a linear expansion holds over the whole range of the problem; the melting of silicon far above it has no law in the stated quantities, and no quantity of the problem selects it.',
    'S609': 'The T-cubed law is the stated low-temperature limit for every temperature of the problem; the full Debye function at higher temperatures differs by an amount that is not exact in the stated limit, so a K would be fake.',
    'S610': 'Curie\'s law is the stated law for every temperature of the problem; magnetic order far below has no exact law in the stated quantities, and no quantity of the problem selects it.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S601': (('what extension of the wire does the vernier read', 'extension of the wire'), ('dL', 'extension', 'x')),
    'S602': (('what force pulls the two pole faces together', 'force pulls the two pole faces together'), ('F', 'force', 'f')),
    'S603': (('what is the mean number of phonons in this mode', 'mean number of phonons in this mode'), ('nph', 'occupation', 'n')),
    'S604': (('what is the downward deflection of the strip at the hanger', 'downward deflection of the strip at the hanger'), ('y', 'deflection', 'delta')),
    'S605': (('what force does the rod exert on each wall', 'force does the rod exert on each wall'), ('Fw', 'force', 'f')),
    'S606': (('what is the radius of the ring from these planes', 'radius of the ring from these planes on the detector'), ('r', 'radius', 'R')),
    'S607': (('what is the frequency shift of the brillouin line', 'frequency shift of the brillouin line'), ('fB', 'shift', 'f')),
    'S608': (('by how much is the bragg angle of this reflection smaller', 'bragg angle of this reflection smaller than its value'), ('dth', 'fall', 'dtheta')),
    'S609': (('what is the heat capacity of the crystal', 'heat capacity of the crystal'), ('Cp', 'capacity', 'c')),
    'S610': (('by how much does the reading of the balance rise', 'reading of the balance rise when the field is on'), ('dm', 'rise', 'm')),
}
