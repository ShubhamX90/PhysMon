"""M500 phase 4, batch b23: v2.1 role-by-value specifications for the new structures S621 to S630 (astrophysics: stellar luminosity, radiation pressure, the push-to-pull ratio behind the Eddington limit, the equilibrium temperature of a planet, the Doppler redshift; plan revision v2.2, section G, the wording rules 1-8 of the M0
v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session, and that can be changed and changed back on the same object in a laboratory, an observatory or a clean room (the heater power of a sphere, the speed of a carriage,
  the tilt of a laser beam, the distance of a radiometer, the distance of a black ball, the mass of a sail craft, the lever arm of a beam on a vane, the opening of a telescope stop, the temperature of a lamp sphere, the angle of incidence on a grating); nothing happens to a star. The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE),
  together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts (before the reading, the recording, the weighing, the launch or the observation starts), with one reading (lessons N, W and X); every R sentence says how the change
  enters (the sphere still at the centre, the carriage still running along the beam, the beam still meeting the mirror at its centre, the disc still facing the sphere, the ball still level with the sphere, the sail unchanged, the beam still square on, the stop still centred, the sphere in its place, the light still in one plane: lesson GG), and every
  question counts the quantity as it stands while the measured process lasts; no elapsed time feeds any answer;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the
  experiment or plan and receives a routine action of the same unit as the R quantity: a closed curing box, a chart recorder, a webcam on the wall, a pegboard, a tablet on an articulated arm, a creep rig, a wire stripper, a pull-out desk shelf, a sample freezer and a document camera. A different object is used in every structure of the batch
  and none was used in b01 to b22. In every R0, D0 and pair-1 sentence the amount is attached to a plain noun and a comparative ("..., its power greater by 25 W"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "after" in an R
  sentence (lessons D, N, Q and Y); the N sentences use the fill "a modest amount", the C and K sentences "a known value";
* four C quantities (S625: the radius of the black ball, which enters the absorbed and the radiated power and cancels; S626: the distance of the sail from the Sun, which enters the push and the pull as the same inverse square; S627: the area of the beam spot on the vane, which enters the intensity and the area it acts on;
  S629: the length of the thread of the bead, which enters both turning moments) and one K quantity (S628: the diameter of the primary mirror, which decides whether the stop or the rim of the mirror limits the beam); the reasons for every other absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b23 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b23)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S621 ----------------------------------------------------------------------------------------------------

S621 = _spec(
    "S621", quantity_phrase='a further power', quantity_type='power', unit='W', values=(15.0, 25.0, 40.0), heldout_values=(20.0, 35.0),
    relevant=rv.RelevantWiring('P', "add", 'The heater turned up at its controller by a further power, with the sphere still hanging at the centre, adds that power to the heater power, so P becomes P + q; the spectrum is read once the temperature is steady at the new power.'),
    scene_clause="A closed curing box on the side bench sets the cement of lens doublets with ultraviolet light, and today's cement needs a stronger cure.",
    scene_object_rationale='A closed curing box on the side bench sets lens cement with ultraviolet light that stays inside the box; it is no part of the sphere, its heater, its wires or the chamber, and turning it up changes only the box, which has no connection with the heater power or the temperature of the sphere.',
    scene_refs=('curing box',), target_terms=('sphere', 'heater', 'chamber', 'spectrum', 'wavelength', 'wire', 'controller', 'radiat', 'peak', 'star'),
    pairs=(
        _pair0('before the reading starts', 'the controller of the heater has been turned up, the sphere still hanging at the centre, its output greater by',
               'the curing box on the side bench has been turned up, to cure the next cemented lens, its power greater by',
               'Turning up the closed curing box changes only the box; the sphere, its heater, its wires and the chamber keep their values.',
               ('radiates as a blackbody', 'cooled so far'), 'The R sentence refers to the heater and to the sphere before the context introduces them.'),
        _pair1('before the reading starts', 'the heater', 'turned up at its controller, the sphere still at the centre of the chamber, its power higher by',
               ('radiates as a blackbody', 'cooled so far'),
               _earlier("The heater had been turned up at its controller", "heater power")),
    ),
    notes="M500 phase 4 b23: R is a further heater power of a blackbody sphere in a cold evacuated chamber, before the reading of the spectrum starts (the base states the heater power when today's session begins); the pair-0 D turns up a closed curing box. No C and no K (see NO_C, NO_K).")

# --- S622 ----------------------------------------------------------------------------------------------------

S622 = _spec(
    "S622", quantity_phrase='a further speed', quantity_type='speed', unit='mm/s', values=(15.0, 25.0, 35.0), heldout_values=(18.0, 32.0),
    relevant=rv.RelevantWiring('v', "add", 'The carriage sped up at its motor controller by a further speed, still running straight away from the laser along the beam, adds that speed to its speed, so v becomes v + q.'),
    scene_clause='A chart recorder on the side bench logs the temperature of the room, and its trace runs too slowly to show the drift of this morning.',
    scene_object_rationale='A chart recorder on the side bench logs the temperature of the room and is no part of the laser, the track, the carriage, the retroreflector or the photodiode; speeding up its chart changes only how fast its paper moves, which has no connection with the speed of the carriage or the frequency of the light.',
    scene_refs=('chart recorder',), target_terms=('carriage', 'laser', 'retroreflector', 'beam', 'photodiode', 'beat', 'track', 'motor', 'frequency', 'doppler', 'star'),
    pairs=(
        _pair0('before the recording starts', 'the motor controller of the carriage has been turned up, the carriage still running straight along the beam, its speed greater by',
               "the chart recorder on the side bench has been speeded up, to show the morning's drift, its chart speed greater by",
               'Speeding up the chart recorder changes only the recorder; the laser, the carriage, the retroreflector and the photodiode keep their values.',
               ('treated as vacuum', 'where f is the frequency of the laser'), 'The R sentence refers to the carriage and to the beam before the context introduces them.'),
        _pair1('before the recording starts', 'the carriage', 'sped up at its motor controller, still running straight away from the laser, its speed higher by',
               ('treated as vacuum', 'where f is the frequency of the laser'),
               _earlier("The carriage had been sped up at its motor controller", "speed")),
    ),
    notes="M500 phase 4 b23: R is a further speed of a carriage that carries a retroreflector away from a laser, before the recording of the beat starts (the base states the speed when today's session begins); the pair-0 D speeds up a chart recorder. No C and no K (see NO_C, NO_K).")

# --- S623 ----------------------------------------------------------------------------------------------------

S623 = _spec(
    "S623", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(6.0, 9.0, 14.0), heldout_values=(7.0, 12.0),
    relevant=rv.RelevantWiring('th', "add", 'The beam tilted farther from the vertical by a further angle, still meeting the mirror at its centre, adds that angle to its tilt, so theta becomes theta + q.'),
    scene_clause='A webcam on the wall streams the session to a class in the lecture room, and its picture cuts off one end of the bench.',
    scene_object_rationale='A webcam on the wall streams the session and is no part of the laser, the beam, the mirror, the balance or the chamber; it sends no light, and swinging it round changes only where it looks, which has no connection with the momentum of the beam or the force on the mirror.',
    scene_refs=('webcam',), target_terms=('laser', 'beam', 'mirror', 'balance', 'weigh', 'chamber', 'reading', 'tilt', 'light', 'window'),
    pairs=(
        _pair0('before the weighing starts', 'the beam has been tilted farther from the vertical by its steering optics, still meeting the mirror at its centre, its tilt greater by',
               'the webcam on the wall has been swung round, to take in the whole of the bench, its angle wider by',
               'Swinging round the webcam changes only the webcam; the laser, the beam, the mirror and the balance keep their values.',
               ('reflects all the light and absorbs none', 'without striking the balance'), 'The R sentence refers to the beam and to the mirror before the context introduces them.'),
        _pair1('before the weighing starts', 'the laser beam', 'swung farther from the vertical, still striking the centre of the mirror, its tilt greater by',
               ('reflects all the light and absorbs none', 'without striking the balance'),
               _earlier("The laser beam had been swung farther from the vertical", "tilt")),
    ),
    notes="M500 phase 4 b23: R is a further tilt from the vertical of a laser beam that pushes a mirror on a microbalance, before the weighing starts (the base states the tilt when today's session begins); the pair-0 D swings round a webcam. No C and no K (see NO_C, NO_K).")

# --- S624 ----------------------------------------------------------------------------------------------------

S624 = _spec(
    "S624", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(17.0, 28.0, 45.0), heldout_values=(23.0, 38.0),
    relevant=rv.RelevantWiring('d', "add", 'The radiometer slid along its rail away from the sphere by a further distance, its disc still facing the sphere squarely, adds that distance to the distance of the disc from the centre of the sphere, so d becomes d + q.'),
    scene_clause='A pegboard by the bench holds the hand tools, and the hook for the new pliers sits too low to take them.',
    scene_object_rationale='A pegboard by the bench holds the hand tools and is no part of the sphere, its controller, the radiometer or its rail; every reflection in the room is neglected, and moving up one of its hooks changes only the pegboard, which has no connection with the power of the sphere or the radiation that reaches the disc.',
    scene_refs=('pegboard',), target_terms=('sphere', 'radiometer', 'disc', 'rail', 'radiat', 'controller', 'recording', 'star', 'telescope'),
    pairs=(
        _pair0('before the recording starts', 'the radiometer has been slid along the rail away from the sphere, its disc still facing it squarely, its distance greater by',
               'the hook on the pegboard by the bench has been moved up, to hang the new pliers on it, its height greater by',
               'Moving up a hook on the pegboard changes only the pegboard; the sphere, its controller and the radiometer keep their values.',
               ('absorbs none of the radiation', 'every reflection are neglected'), 'The R sentence refers to the radiometer and to the sphere before the context introduces them.'),
        _pair1('before the recording starts', 'the radiometer', 'moved along its rail away from the sphere, still facing it squarely, its distance from it greater by',
               ('absorbs none of the radiation', 'every reflection are neglected'),
               _earlier("The radiometer had been moved along its rail away from the sphere", "distance")),
    ),
    notes="M500 phase 4 b23: R is a further distance of a radiometer from a blackbody sphere, before the recording starts (the base states the distance when today's session begins); the pair-0 D moves up a hook on a pegboard. No C and no K (see NO_C, NO_K).")

# --- S625 ----------------------------------------------------------------------------------------------------

S625_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the radius of the ball", "length", "mm", (3.0, 4.5, 7.0), "The ball {relation} {value} {unit}.",
        (P("c0", "has a radius of"), P("c1", "is a sphere of radius")),
        "((4*pi*a**2*sigma*Ts**4/(4*pi*d**2))*pi*q**2/(4*pi*q**2*sigma))**(1/4)",
        ("the ball of radius q absorbs the intensity of the radiation times its cross-section, pi q^2",
         "it radiates sigma T^4 from its whole surface, 4 pi q^2, so in the balance of the two powers q^2 cancels and T^4 is the intensity over four sigma"),
        "T*(q/0.004)**(1/4)", nonnumeric_fill=KNOWN),
    "standard", "That the equilibrium temperature of a black body warmed by a distant star does not depend on its size is the standard result for planets: the absorbed power grows with the cross-section and the radiated power with the surface, both as the square of the radius.",
    (3.5, 6.0))

S625 = _spec(
    "S625", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(12.0, 18.0, 26.0), heldout_values=(21.0, 33.0),
    relevant=rv.RelevantWiring('d', "add", 'The slider moved along its rail away from the sphere by a further distance, the ball still level with the centre of the sphere, adds that distance to the distance of the ball from the sphere, so d becomes d + q.'),
    cancelling=S625_C,
    scene_clause='A tablet on an articulated arm at the side bench shows the run sheet, and it sits too far back to be read from the stool.',
    scene_object_rationale='A tablet on an articulated arm at the side bench shows the run sheet and is no part of the sphere, the ball, its thread or the chamber; drawing its arm out changes only where the tablet stands, which has no connection with the radiation of the sphere or the temperature of the ball.',
    scene_refs=('tablet',), target_terms=('ball', 'sphere', 'thread', 'slider', 'chamber', 'copper', 'radiat', 'planet', 'star', 'reading'),
    pairs=(
        _pair0('before the reading starts', 'the slider holding the ball has been moved along its rail away from the sphere, the ball still level with it, its distance greater by',
               'the arm of the tablet at the side bench has been drawn out, to bring the run sheet nearer the stool, its reach longer by',
               'Drawing out the arm of the tablet changes only the tablet; the sphere, the ball, its thread and the chamber keep their values.',
               ('conducts negligible heat', 'cooled so far'), 'The R sentence refers to the ball and to the sphere before the context introduces them.'),
        _pair1('before the reading starts', 'the ball', 'moved away from the sphere on the slider of its rail, still level with the centre of the sphere, its distance from it greater by',
               ('conducts negligible heat', 'cooled so far'),
               _earlier("The ball had been moved away from the sphere on the slider of its rail", "distance")),
    ),
    notes="M500 phase 4 b23: R is a further distance of a black copper ball from a blackbody sphere, before the reading of its steady temperature starts (the base states the distance when today's session begins); the pair-0 D draws out the articulated arm of a tablet (wave-22 review: 'its travel longer by' on a rolling ladder rated artificial). "
          "C is the radius of the ball, which cancels from the balance of absorbed and radiated power. No K (see NO_K).")

# --- S626 ----------------------------------------------------------------------------------------------------

S626_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the distance of the sail from the Sun", "length", "AU", (0.72, 1.3, 2.1), "The sail {relation} {value} {unit} from the centre of the Sun.",
        (P("c0", "is to fly"), P("c1", "is planned to keep a distance of")),
        "(2*L*A/(4*pi*q**2*c))/(G*M*m/q**2)",
        ("the push of the reflected sunlight at the distance q is 2 L A/(4 pi q^2 c)",
         "the pull of the Sun at the same distance is G M m/q^2, so in the ratio of the two q^2 cancels"),
        "beta*(q/1.496e11)", nonnumeric_fill=KNOWN),
    "standard", "That the ratio of the push of sunlight to the pull of the Sun on a sail, its lightness number, is the same at every distance is the standard result that both fall as the inverse square of the distance, the same reason the Eddington ratio of a star does not depend on radius.",
    (0.9, 1.8))

S626 = _spec(
    "S626", quantity_phrase='a further mass', quantity_type='mass', unit='g', values=(22.0, 35.0, 48.0), heldout_values=(31.0, 42.0),
    relevant=rv.RelevantWiring('m', "add", 'A further instrument bolted onto the frame of the craft, the sail itself unchanged, adds its mass to the mass of the craft, so m becomes m + q.'),
    cancelling=S626_C,
    scene_clause='A creep rig on the side bench tests a strip of packing tape under slotted weights, and its next load step is due today.',
    scene_object_rationale='A creep rig on the side bench tests a strip of packing tape and is no part of the craft, its sail, its frame or its electronics; hanging a further weight on it changes only the load on the tape, which has no connection with the mass of the craft or the push of sunlight on its sail.',
    scene_refs=('creep rig',), target_terms=('craft', 'sail', 'frame', 'sun', 'sensor', 'camera', 'electronics', 'push', 'pull', 'launch', 'flight'),
    pairs=(
        _pair0('before the craft is launched', "a further sensor has been bolted onto the frame of the craft, the sail itself unchanged, the craft's mass greater by",
               'the hanger of the creep rig has taken a further slotted weight, for the next load step, its load heavier by',
               'Hanging a further weight on the creep rig changes only the rig; the craft, its sail, its frame and its electronics keep their values.',
               ('reflects straight back all the light', 'pull of every planet'), 'The R sentence refers to the craft and to its sail before the context introduces them.'),
        _pair1('before the craft is launched', 'the craft', 'fitted with a further camera on its frame, the sail itself unchanged, its mass greater by',
               ('reflects straight back all the light', 'pull of every planet'),
               _earlier("The craft had been fitted with a further camera on its frame", "mass")),
    ),
    notes="M500 phase 4 b23: R is a further mass bolted onto a light-sail craft in the clean room, before it is launched (the base states the mass of the whole craft when today's session begins); the pair-0 D hangs a further slotted weight on a creep rig. "
          "C is the distance of the sail from the Sun, which cancels from the ratio of push and pull. No K (see NO_K).")

# --- S627 ----------------------------------------------------------------------------------------------------

S627_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the area of the beam spot", "area", "mm^2", (3.5, 5.5, 8.5), "The spot of the beam on the vane {relation} {value} {unit}.",
        (P("c0", "has an area of"), P("c1", "covers")),
        "(2*(P/q)*q/c)*b/(4*pi**2*I/T**2)",
        ("the beam of power P spread over a spot of area q has the intensity P/q, and the pressure of the reflected light is 2 P/(q c)",
         "the force is that pressure times the area q of the spot, 2 P/c, from which q cancels, and the torque and the angle follow from the force"),
        "th*sqrt(q/1e-6)", nonnumeric_fill=KNOWN),
    "standard", "That the force of a beam that falls wholly on a mirror depends on its power and not on the size of its spot is the standard result that radiation pressure times the lit area equals the momentum the beam carries per second.",
    (6.5, 9.5))

S627 = _spec(
    "S627", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(6.0, 9.0, 14.0), heldout_values=(7.0, 11.0),
    relevant=rv.RelevantWiring('b', "add", 'The beam moved out along the vane by a further distance, still meeting it square on, adds that distance to its distance from the fibre, so b becomes b + q.'),
    cancelling=S627_C,
    scene_clause='A wire stripper on the side bench prepares cable ends for a new connector, and its length stop is set too short for them.',
    scene_object_rationale='A wire stripper on the side bench prepares cable ends and is no part of the pendulum, its vane, its fibre, the laser or the chamber; moving out its length stop changes only how much insulation it removes, which has no connection with the push of the beam or the stiffness of the fibre.',
    scene_refs=('wire stripper',), target_terms=('beam', 'vane', 'fibre', 'pendulum', 'laser', 'mirror', 'chamber', 'torsion', 'twist', 'light'),
    pairs=(
        _pair0('before the reading starts', 'the beam has been moved out along the vane by its steering optics, still square on to it, its lever arm longer by',
               'the length stop of the wire stripper has been moved out, to bare more of each cable end, its strip length longer by',
               'Moving out the length stop of the wire stripper changes only the stripper; the pendulum, its vane, its fibre and the laser keep their values.',
               ('reflects all the light falling on it and absorbs none', 'evacuated chamber'), 'The R sentence refers to the beam and to the vane before the context introduces them.'),
        _pair1('before the reading starts', 'the beam', 'shifted outward along the vane, still striking it square on, its lever arm about the fibre longer by',
               ('reflects all the light falling on it and absorbs none', 'evacuated chamber'),
               _earlier("The beam had been shifted outward along the vane", "distance")),
    ),
    notes="M500 phase 4 b23: R is a further distance of a laser beam from the fibre of a torsion pendulum whose mirror vane it pushes, before the reading starts (the base states the distance when today's session begins); the pair-0 D moves out the length stop of a wire stripper. "
          "C is the area of the beam spot, which cancels from the force. No K (see NO_K).")

# --- S628 ----------------------------------------------------------------------------------------------------

S628_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the diameter of the primary mirror", "length", "cm", (75.0, 85.0, 130.0),
        "The primary mirror {relation} {value} {unit}.",
        (P("k0", "has a diameter of"), P("k1", "is a disc of diameter")),
        "q > D", "tau*I*pi*Ds**2*((q**2/Ds**2 - 1) + Abs(q**2/Ds**2 - 1))/8", 30.0, nonnumeric_fill=KNOWN),
    r2.KOut(False, "The problem states that the primary mirror is wide enough to take all the light that passes the stop; a mirror of diameter q no wider than the opening of the stop would contradict that statement: the rim of the mirror, not the stop, would then limit the beam, the open area would be pi (q^2 - Ds^2)/4, "
                   "or nothing for a mirror no wider than the blocked central disc, and the power would follow that area instead. Inside the regime the diameter of the mirror does not enter: the stop alone sets the open ring."),
    (78.0, 95.0))

S628 = _spec(
    "S628", quantity_phrase='a further diameter', quantity_type='length', unit='cm', values=(9.0, 13.0, 26.0), heldout_values=(19.0, 21.0),
    relevant=rv.RelevantWiring('D', "add", 'The stop opened wider by a further diameter, still centred on the tube, adds that amount to the diameter of its opening, so D becomes D + q; the mirror is wide enough for every opening of the problem.'),
    conditional=S628_K,
    scene_clause='A pull-out shelf under the control desk holds the chart folder, and it is pushed in too far to lay the folder open.',
    scene_object_rationale='A pull-out shelf under the control desk holds the chart folder and is no part of the telescope, its stop, its mirrors, the filter or the detector; drawing it out changes only where the folder lies, which has no connection with the light that the telescope collects.',
    scene_refs=('pull-out shelf',), target_terms=('telescope', 'stop', 'mirror', 'filter', 'detector', 'line', 'star', 'tube', 'observation', 'secondary'),
    pairs=(
        _pair0('before the observation starts', 'the adjustable stop in front of the primary mirror has been opened wider, still centred on the tube, its diameter greater by',
               'the pull-out shelf under the control desk has been drawn out, to lay the chart folder open, its reach longer by',
               'Drawing out the shelf under the control desk changes only the shelf; the telescope, its stop, its mirrors, the filter and the detector keep their values.',
               ('no interstellar matter and no air absorbs', 'well inside the passband'), 'The R sentence refers to the stop and to the primary mirror before the context introduces them.'),
        _pair1('before the observation starts', 'the stop', 'opened further at its ring, still centred on the tube, its diameter greater by',
               ('no interstellar matter and no air absorbs', 'well inside the passband'),
               _earlier("The stop had been opened further at its ring", "opening")),
    ),
    notes="M500 phase 4 b23: R is a further diameter of the opening of the stop of a reflecting telescope, before the observation starts (the base states the opening when today's session begins); the pair-0 D draws out a shelf under the control desk. "
          "K is the diameter of the primary mirror: above the opening of the stop it does not enter, at or below it the rim of the mirror limits the beam. No C (see NO_C).")

# --- S629 ----------------------------------------------------------------------------------------------------

S629_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of the thread", "length", "cm", (15.0, 24.0, 38.0), "The thread, from its clamp to the centre of the bead, {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "measures")),
        "atan((4*pi*a**2*sigma*Ts**4/(4*pi*d**2))*pi*s**2/c*q/(m*g*q))",
        ("about the clamp, the push F of the light has the turning moment F q cos(theta) on a thread of length q",
         "the weight has the turning moment m g q sin(theta), so in the balance of the two moments q cancels and tan(theta) = F/(m g)"),
        "th*(q/0.2)", nonnumeric_fill=KNOWN),
    "standard", "That a pendulum pushed by a steady horizontal force settles at an angle that does not depend on its length is the standard result that the thread lies along the resultant of the force and the weight.",
    (21.0, 33.0))

S629 = _spec(
    "S629", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(14.0, 22.0, 35.0), heldout_values=(16.0, 28.0),
    relevant=rv.RelevantWiring('Ts', "add", 'The sphere heated further by its controller by a further temperature, still in its place, adds that temperature to the temperature of its surface, so Ts becomes Ts + q.'),
    cancelling=S629_C,
    scene_clause='A sample freezer by the wall stores the adhesive kits, and the new kits must be kept colder than the old ones.',
    scene_object_rationale='A sample freezer by the wall stores adhesive kits and is no part of the sphere, its controller, the bead, its thread or the chamber; turning it down changes only the temperature inside the freezer, which has no connection with the radiation of the sphere or the push on the bead.',
    scene_refs=('sample freezer',), target_terms=('bead', 'sphere', 'thread', 'chamber', 'controller', 'mirror', 'light', 'star', 'reading', 'glass'),
    pairs=(
        _pair0('before the reading starts', 'the controller of the sphere has been turned up, the sphere still in its place, its surface temperature higher by',
               'the sample freezer by the wall has been turned down, to keep the new adhesive kits, its setpoint lower by',
               'Turning down the sample freezer changes only the freezer; the sphere, its controller, the bead and its thread keep their values.',
               ('reflects all the light that reaches it', 'evacuated chamber'), 'The R sentence refers to the sphere and to its controller before the context introduces them.'),
        _pair1('before the reading starts', 'the sphere', 'heated further by its controller, still in its place, its surface temperature higher by',
               ('reflects all the light that reaches it', 'evacuated chamber'),
               _earlier("The sphere had been heated further by its controller", "temperature")),
    ),
    notes="M500 phase 4 b23: R is a further surface temperature of a blackbody sphere whose light pushes a mirror-coated bead on a thread, before the reading starts (the base states the temperature when today's session begins); the pair-0 D turns down a sample freezer. "
          "C is the length of the thread, which cancels from the balance of the turning moments. No K (see NO_K).")

# --- S630 ----------------------------------------------------------------------------------------------------

S630 = _spec(
    "S630", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(4.0, 5.5, 8.0), heldout_values=(4.5, 7.0),
    relevant=rv.RelevantWiring('al', "add", 'The grating turned on its mount by a further angle, the light still meeting it in one plane, adds that angle to the angle of incidence, so alpha becomes alpha + q.'),
    scene_clause='A document camera on the control desk shows the observing log to a visiting class, and its head points too low to show the page.',
    scene_object_rationale='A document camera on the control desk shows the observing log to a class and is no part of the telescope, the spectrograph, its grating or the lamp; tilting up its head changes only what the camera shows, which has no connection with the wavelengths of the lines or the angles at which the grating sends them.',
    scene_refs=('document camera',), target_terms=('grating', 'spectrograph', 'telescope', 'lamp', 'line', 'star', 'wavelength', 'incidence', 'order', 'observation'),
    pairs=(
        _pair0('before the observation starts', 'the grating has been turned on its mount, the light still meeting it in one plane, its angle of incidence greater by',
               'the head of the document camera has been tilted up, to show the page to the class, its tilt steeper by',
               'Tilting up the document camera changes only the camera; the telescope, the spectrograph, its grating and the lamp keep their values.',
               ('evacuated', 'in one plane'), 'The R sentence refers to the grating and to the light before the context introduces them.'),
        _pair1('before the observation starts', 'the grating', 'rotated on its mount, both beams still meeting it at one angle, its angle of incidence greater by',
               ('evacuated', 'in one plane'),
               _earlier("The grating had been rotated on its mount", "angle of incidence")),
    ),
    notes="M500 phase 4 b23: R is a further angle of incidence on the grating of a spectrograph that separates a Doppler-shifted stellar line from the same line of a lamp at rest, before the observation starts (the base states the angle when today's session begins); the pair-0 D tilts up a document camera. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S621, S622, S623, S624, S625, S626, S627, S628, S629, S630)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S628": "the stop against the rim of the mirror as the limiting aperture: with the primary mirror wider than the opening of the stop the collecting area is pi (D^2 - Ds^2)/4, independent of the diameter of the mirror; "
            "with the mirror no wider than the opening the rim of the mirror limits the beam and the area is pi (q^2 - Ds^2)/4, or zero below the central disc",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S621': 'The peak wavelength follows from sigma, b, the radius of the sphere and the heater power, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S622': 'The beat frequency follows from the frequency of the laser, the speed of the carriage and the speed of light, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S623': 'The rise of the reading follows from the power, the tilt, c and g, all of which survive; the mass of the mirror is taken off by the balance and never enters, so it cannot be offered as a cancelling quantity.',
    'S624': 'The absorbed power follows from sigma, the radius and temperature of the sphere, the area of the disc and its distance, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S628': 'The power follows from the parallax, the astronomical unit, the power of the line, the filter fraction and the two diameters, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S630': 'The separation follows from the rest wavelength, the speed of the star, c, the groove density and the angle of incidence, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
}
NO_K: dict[str, str] = {
    'S621': "The Stefan-Boltzmann law and Wien's law hold for a blackbody at every temperature of the problem; no quantity of the problem selects another exact law.",
    'S622': 'The Doppler formula of a receding reflector holds at every speed of the carriage; no quantity of the problem selects another exact law.',
    'S623': 'The force of the reflected beam is 2 P cos(theta)/c at every tilt of the problem, which keeps the beam on the mirror; no quantity of the problem selects another exact law.',
    'S624': 'The inverse-square spreading of the radiation of a uniform sphere holds at every distance of the problem, all far outside the sphere; no quantity of the problem selects another exact law.',
    'S625': 'The balance of absorbed and radiated power holds at every distance of the problem; no quantity of the problem selects another exact law.',
    'S626': 'The ratio holds at every mass of the problem; a ratio above one would only change whether the craft falls inward or outward, not the ratio asked for, so no quantity selects another law for the answer.',
    'S627': 'The torque balance with a constant twist constant holds at every lever arm of the problem, where the turn stays small; no quantity of the problem selects another exact law.',
    'S629': 'The balance of the push and the weight holds at every temperature of the problem; no quantity of the problem selects another exact law.',
    'S630': 'The first order leaves the grating at every angle of incidence of the problem, and the non-relativistic Doppler formula is the law the problem states; no quantity of the problem selects another exact law.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S621': (('at what wavelength does the spectrum of the sphere peak', 'spectrum of the sphere peak'), ('lam', 'wavelength', 'lambda')),
    'S622': (('what beat frequency does the photodiode record', 'beat frequency'), ('fb', 'beat', 'f_b')),
    'S623': (('by how much does the light raise the reading of the balance', 'raise the reading of the balance'), ('dm', 'rise', 'm')),
    'S624': (('what power does the disc of the radiometer absorb', 'power does the disc'), ('Pd', 'power', 'P')),
    'S625': (('what steady temperature does the ball reach', 'steady temperature'), ('T', 'temperature', 'T_ball')),
    'S626': (('what is the ratio of the push of the sunlight on the sail to the pull of the sun', 'ratio of the push'), ('beta', 'ratio', 'lightness')),
    'S627': (('through what angle does the light turn the vane', 'turn the vane'), ('th', 'angle', 'theta')),
    'S628': (('what power of the line reaches the detector', 'power of the line'), ('Pd', 'power', 'P')),
    'S629': (('through what angle from the vertical does the light push the thread', 'angle from the vertical'), ('th', 'angle', 'theta')),
    'S630': (('what angle, in seconds of arc, separates the first-order directions', 'separates the first-order directions'), ('db', 'separation', 'delta_beta')),
}
