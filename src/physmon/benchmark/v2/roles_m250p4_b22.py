"""M500 phase 4, batch b22: v2.1 role-by-value specifications for the new structures S611 to S620 (gravitation: orbits and transfers, tides, escape and Kepler's laws; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel
review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session, and that can be changed and changed back on the same object (the turn in a burn plan, the height of a lift platform on a tower,
  the distance of a centrifuge's sample holder from its axis, the distance of a lead sphere on a jack, the height of a gradiometer's upper sensor, the compression of a launcher spring, the distance of the large spheres of a torsion balance, the pointing of a planned burn, the dry mass of a probe in the integration hall,
  the distance of the large spheres from the fibre of a torsion pendulum). The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts
  (before the burn starts, the timing starts, the centrifuge starts, the weighing starts, the recording starts, the canister is launched, the reading starts, the probe is fuelled), with one reading (lessons N, W and X); every R sentence says how the change enters (the speed still to be kept, the pendulum still on the platform,
  the holder clamped again, the lead sphere staying directly beneath, the sensor still directly above, the canister still seated, each large sphere still on its line, the size of the burn kept, the tanks still empty: lesson GG), and every question counts the quantity as it stands while the measured process lasts;
  no elapsed time feeds any answer;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room or hall near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the
  experiment or plan and receives a routine action of the same unit as the R quantity: a wall screen, a rope hoist, a cord reel, a sit-stand desk, a laser level on a tripod, an operator's footrest, a label printer, window blinds, a pallet scale and a hole punch. A different object is used in every structure of the batch and none
  was used in b01 to b21. In every R0, D0, N0 sentence the amount is attached to a plain phrase that says what changed in that object's own terms ("..., its height greater by 15 m", "..., its tilt steeper by 5°", "... by a modest amount"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity.
  A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three,
  marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "after" in an R
  sentence (lessons D, N, Q and Y);
* four C quantities (S612: the radius of the Earth, which cancels from the gain of the period of a pendulum on a tower; S613: the mass of the sample on a centrifuge arm; S615: the proof mass of the sensors of a gradiometer; S617: the mass of the small spheres of a torsion balance whose twist constant follows from
  its free period) and two K quantities (S611: the radius of the planet, which decides whether the orbit exists at all; S616: the tilt of the launcher from the vertical, which decides whether the canister leaves the asteroid or is fired into it); the reasons for every other absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b22 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b22)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S611 ----------------------------------------------------------------------------------------------------

S611_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the planet", "length", "km", (5200.0, 5500.0, 6100.0),
        "The radius of the planet {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q < r", "0*q", 8200.0, nonnumeric_fill=KNOWN),
    r2.KOut(False, "The problem states that the surface of the planet lies below the orbit; a radius q at or beyond the radius of the orbit would contradict that statement: the circle on which the probe is said to move would lie at or inside the surface of the planet, the probe could not move on it, "
                   "and there would be no orbit whose plane a burn could turn."),
    (5300.0, 5800.0))

S611 = _spec(
    "S611", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(3.0, 5.0, 8.0), heldout_values=(4.0, 6.0),
    relevant=rv.RelevantWiring('di', "add", 'The planned turn of the plane enlarged by a further angle, with the speed still to be kept unchanged, adds that angle to the turn, so di becomes di + q.'),
    conditional=S611_K,
    scene_clause='A large wall screen in the flight-dynamics room shows the ground track, and the glare of the ceiling lights washes it out.',
    scene_object_rationale='A large wall screen in the flight-dynamics room displays the ground track and is no part of the probe, its orbit or the plan of the burn; tilting the screen changes only the angle at which the room sees the picture, which has no connection with the speed of the probe or the change of velocity that the burn must give.',
    scene_refs=('wall screen',), target_terms=('probe', 'orbit', 'burn', 'plane', 'turn', 'planet', 'velocity', 'speed', 'plan'),
    pairs=(
        _pair0('before the burn starts', 'the planned turn of the plane has been enlarged, the speed still to be kept unchanged, its angle larger by',
               'the large wall screen of the room has been tilted down, to cut the glare, its tilt steeper by',
               'Tilting down the wall screen changes only the screen; the probe, its orbit and the plan of the burn keep their values.',
               ('keeping the speed unchanged', 'at a single point of the orbit'), 'The R sentence refers to the plane and to the planned turn before the context introduces them.'),
        _pair1('before the burn starts', 'the turn in the plan', 'widened at the request of the mission, the speed still to be kept unchanged, its angle greater by',
               ('keeping the speed unchanged', 'at a single point of the orbit'),
               _earlier("The turn in the plan had been widened", "turn")),
    ),
    notes="M500 phase 4 b22: R is a further angle of the planned turn of the plane of a circular orbit, before the burn starts (the base states the planned turn when today's session begins); the pair-0 D tilts down a wall screen in the flight-dynamics room. "
          "K is the radius of the planet: below the radius of the orbit it does not enter (the planet's mass is stated), at or beyond it there is no orbit. No C (see NO_C).")

# --- S612 ----------------------------------------------------------------------------------------------------

S612_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the radius of the Earth", "length", "km", (6357.0, 6371.0, 6378.0), "The radius of the Earth {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "is taken as")),
        "2*pi*sqrt(Lp/(G*M))*((q + h) - q)",
        ("the period of the pendulum at the distance r from the centre is 2 pi sqrt(L/(G M/r^2)) = 2 pi sqrt(L/(G M)) r, so at the ground, where r is the radius q, it is 2 pi sqrt(L/(G M)) q",
         "on the platform r = q + h, so the difference of the two periods is 2 pi sqrt(L/(G M)) h, from which the radius q drops out"),
        "pi*sqrt(Lp/9.81)*h/q", nonnumeric_fill=KNOWN),
    "uncommon", "That the gain of the period of a pendulum raised in an inverse-square field depends only on the height and not on the radius of the Earth follows because the period of a pendulum grows in proportion to the distance from the centre; textbooks usually state only the approximate gain T h / R.",
    (6365.0, 6375.0))

S612 = _spec(
    "S612", quantity_phrase='a further height', quantity_type='length', unit='m', values=(12.0, 19.0, 24.0), heldout_values=(22.0, 26.0),
    relevant=rv.RelevantWiring('h', "add", 'The platform carried higher up the tower by its lift by a further height, with the pendulum still on it, adds that height to the height of the platform above the ground, so h becomes h + q.'),
    cancelling=S612_C,
    scene_clause='A rope hoist at the rail hauls tool bags up from the ground, and a bag of fuses for the lamps waits below.',
    scene_object_rationale='A rope hoist at the rail hauls tool bags up from the ground and is no part of the pendulum, its frame or the lift; lowering its hook changes only where the hook hangs, and its pull is neglected like that of every other body, so it has no connection with the period of the swings.',
    scene_refs=('rope hoist',), target_terms=('pendulum', 'platform', 'tower', 'lift', 'bob', 'swing', 'period', 'gravimeter', 'string', 'timing', 'earth'),
    pairs=(
        _pair0('before the timing starts', 'the platform has been carried higher up the tower by its lift, the pendulum still standing on it, its height greater by',
               'the hook of the rope hoist at the rail has been lowered, to reach the bag of fuses, its drop longer by',
               'Lowering the hook of the rope hoist changes only the hoist; the pendulum, the platform and the lift keep their values.',
               ('does not rotate', 'at the height of the platform'), 'The R sentence refers to the platform and to the pendulum before the context introduces them.'),
        _pair1('before the timing starts', 'the platform', 'raised up the tower on its lift, the pendulum still on it, its height above the ground greater by',
               ('does not rotate', 'at the height of the platform'),
               _earlier("The platform had been raised up the tower", "height")),
    ),
    notes="M500 phase 4 b22: R is a further height of the lift platform that carries a pendulum gravimeter up a tower, before the timing starts (the base states the height when today's session begins); the pair-0 D lowers the hook of a rope hoist. "
          "C is the radius of the Earth, which cancels from the gain of the period. No K (see NO_K).")

# --- S613 ----------------------------------------------------------------------------------------------------

S613_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the sample", "mass", "g", (250.0, 400.0, 600.0), "The sample in the holder {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is a steel block of mass")),
        "sqrt((G*M*q/Rm**2)/(q*r))",
        ("the arm must pull the sample of mass q towards the axis with the force q omega^2 r, and on Mars the same sample would weigh q G M/R^2",
         "setting q omega^2 r equal to q G M/R^2, the mass q cancels and omega = sqrt(G M/(R^2 r))"),
        "sqrt(G*M/(Rm**2*r))*(q/0.2)", nonnumeric_fill=KNOWN),
    "standard", "That the spin rate at which a centrifuge reproduces a given acceleration does not depend on the mass of the sample is the standard result that every body on the arm has the same centripetal acceleration, as every body on Mars has the same free-fall acceleration.",
    (300.0, 500.0))

S613 = _spec(
    "S613", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(20.0, 35.0, 50.0), heldout_values=(25.0, 45.0),
    relevant=rv.RelevantWiring('r', "add", 'The holder moved out along the arm by a further distance and clamped again adds that distance to its distance from the axis, so r becomes r + q.'),
    cancelling=S613_C,
    scene_clause='A cord reel over the side bench feeds the socket strip, and its cord has wound back up out of reach.',
    scene_object_rationale='A cord reel over the side bench feeds a socket strip and is no part of the centrifuge, its arm, the holder or the sample; pulling down its cord changes only where the cord hangs over the bench, which has no connection with the rate at which the centrifuge must turn.',
    scene_refs=('reel',), target_terms=('centrifuge', 'arm', 'holder', 'sample', 'axis', 'spin', 'mars', 'rate', 'clamp'),
    pairs=(
        _pair0('before the centrifuge starts', 'the sample holder has been moved out along the arm and clamped again, its distance from the axis greater by',
               'the cord of the reel over the side bench has been pulled down, to reach the socket strip, its drop longer by',
               'Pulling down the cord of the reel changes only the reel; the centrifuge, its arm, the holder and the sample keep their values.',
               ('its rotation is ignored', 'turns about a vertical axis'), 'The R sentence refers to the holder and to the arm before the context introduces them.'),
        _pair1('before the centrifuge starts', 'the holder', 'slid outward along the arm and clamped there, its distance from the axis larger by',
               ('its rotation is ignored', 'turns about a vertical axis'),
               _earlier("The holder had been slid outward along the arm", "distance")),
    ),
    notes="M500 phase 4 b22: R is a further distance of the sample holder of a test centrifuge from its axis, before the centrifuge starts (the base states the distance when today's session begins); the pair-0 D pulls down the cord of a cord reel. "
          "C is the mass of the sample, which cancels when the centripetal acceleration is matched to the surface gravity of Mars. No K (see NO_K).")

# --- S614 ----------------------------------------------------------------------------------------------------

S614 = _spec(
    "S614", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(5.0, 8.0, 12.0), heldout_values=(6.0, 10.0),
    relevant=rv.RelevantWiring('d', "add", 'The jack lowered by a further distance, with the lead sphere still directly beneath the brass sphere, adds that distance to the distance between the centres, so d becomes d + q.'),
    scene_clause='A sit-stand desk by the wall holds the log book, and it stands too low for the person on duty.',
    scene_object_rationale='A sit-stand desk by the wall holds the log book and is no part of the balance, the wire, the brass sphere, the lead sphere or the jack; its pull, like that of every other body, is neglected, and raising its top changes only where the book lies, which has no connection with the pull of the lead sphere on the brass sphere.',
    scene_refs=('sit-stand desk',), target_terms=('lead', 'sphere', 'jack', 'balance', 'brass', 'wire', 'pan', 'pull', 'reading', 'weigh'),
    pairs=(
        _pair0('before the weighing starts', 'the jack under the lead sphere has been lowered, the sphere staying directly beneath, the distance between the centres greater by',
               'the sit-stand desk by the wall has been raised, to suit the person writing the log, its height greater by',
               'Raising the sit-stand desk changes only the desk; the balance, the two spheres and the jack keep their values.',
               ('directly beneath the brass sphere', 'only the pull of the lead sphere on the brass sphere is counted'), 'The R sentence refers to the jack and to the two spheres before the context introduces them.'),
        _pair1('before the weighing starts', 'the lead sphere', 'lowered on its jack, still directly beneath the brass sphere, its depth below it greater by',
               ('directly beneath the brass sphere', 'only the pull of the lead sphere on the brass sphere is counted'),
               _earlier("The lead sphere had been lowered on its jack", "distance")),
    ),
    notes="M500 phase 4 b22: R is a further distance through which the jack lowers a lead sphere beneath a brass sphere hanging from a beam balance, before the weighing starts (the base states the distance between the centres when today's session begins); the pair-0 D raises a sit-stand desk. No C and no K (see NO_C, NO_K).")

# --- S615 ----------------------------------------------------------------------------------------------------

S615_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the proof mass of each sensor", "mass", "g", (12.0, 33.0, 45.0), "The proof mass in each sensor {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "amounts to")),
        "(G*M*q/Re**2)*L*(2*Re + L)/(Re + L)**2/q",
        ("the pull of the Earth on a proof mass q at the distance r from its centre is G M q/r^2",
         "each sensor records that pull divided by q, the acceleration G M/r^2, so q cancels from both accelerations and from their difference"),
        "(G*M/Re**2)*L*(2*Re + L)/(Re + L)**2*(q/0.02)", nonnumeric_fill=KNOWN),
    "famous", "That the gravitational acceleration does not depend on the mass of the body that falls is Galileo's and Newton's result, the equivalence of gravitational and inertial mass; a sensor that measures acceleration therefore reads the same with any proof mass.",
    (18.0, 40.0))

S615 = _spec(
    "S615", quantity_phrase='a further height', quantity_type='length', unit='cm', values=(20.0, 40.0, 55.0), heldout_values=(45.0, 60.0),
    relevant=rv.RelevantWiring('L', "add", 'The upper sensor slid up the mast by a further height, still directly above the lower one, adds that height to the baseline, so L becomes L + q.'),
    cancelling=S615_C,
    scene_clause='A laser level on a tripod by the bench marks a line for a new shelf, and the bench edge blocks its beam.',
    scene_object_rationale='A laser level on a tripod by the bench marks a line for a new shelf and is no part of the gradiometer, its mast or its sensors; its pull, like that of the building and every other body, is neglected, and drawing up its tripod changes only the height of its beam, which has no connection with the field of the Earth at the two sensors.',
    scene_refs=('laser level',), target_terms=('sensor', 'mast', 'gradiometer', 'baseline', 'recording', 'acceleration', 'earth', 'gravit'),
    pairs=(
        _pair0('before the recording starts', 'the upper sensor has been slid up the mast, still directly above the lower one, the baseline longer by',
               'the tripod of the laser level has been drawn up, to clear the bench edge, its height greater by',
               'Drawing up the tripod of the laser level changes only the level; the gradiometer, its mast and its sensors keep their values.',
               ('does not rotate', 'directly above the lower one'), 'The R sentence refers to the sensors and to the mast before the context introduces them.'),
        _pair1('before the recording starts', 'the upper sensor', 'raised along the mast, staying directly above the lower one, its height above it greater by',
               ('does not rotate', 'directly above the lower one'),
               _earlier("The upper sensor had been raised along the mast", "height")),
    ),
    notes="M500 phase 4 b22: R is a further height of the upper sensor of a gravity gradiometer above the lower one, before the recording starts (the base states the height when today's session begins); the pair-0 D draws up the tripod of a laser level. "
          "C is the proof mass of each sensor, which cancels from the accelerations. No K (see NO_K).")

# --- S616 ----------------------------------------------------------------------------------------------------

S616_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the tilt of the launcher from the upward vertical", "angle", "deg", (15.0, 35.0, 70.0),
        "The launcher {relation} {value} {unit}.",
        (P("k0", "is tilted from the upward vertical by"), P("k1", "leans away from the upward vertical by")),
        "q < pi/2", "0*q", 120.0, nonnumeric_fill=KNOWN),
    r2.KOut(False, "The problem states that the launcher points above the local horizontal; a tilt q of ninety degrees or more from the upward vertical would contradict that statement: the launcher would point at or into the surface, the canister would strike the asteroid at once instead of moving away, "
                   "and there would be no speed far from the asteroid to find. Inside the regime the direction does not enter: the energy fixes the far speed, and a path that starts outward on an unbound orbit never comes back."),
    (25.0, 55.0))

S616 = _spec(
    "S616", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(26.0, 36.0, 48.0), heldout_values=(32.0, 42.0),
    relevant=rv.RelevantWiring('x', "add", 'The spring pressed in further by a further distance and held by its latch, with the canister still seated on it, adds that distance to the compression, so x becomes x + q.'),
    conditional=S616_K,
    scene_clause="A footrest under the operator's console in the control room is set for the night shift, and it sits too low for the operator on duty today.",
    scene_object_rationale="A footrest under the operator's console in the control room on the ground is no part of the lander, the launcher, the spring or the canister on the asteroid; raising it changes only where the operator's feet rest, which has no connection with the energy of the spring or the speed of the canister.",
    scene_refs=('footrest',), target_terms=('canister', 'spring', 'launcher', 'lander', 'asteroid', 'compression', 'launch', 'latch', 'sample'),
    pairs=(
        _pair0('before the canister is launched', 'the spring of the launcher has been pressed in further by its motor, the canister still on it, its compression greater by',
               "the footrest under the operator's console has been raised, to suit the operator on duty, its height greater by",
               'Raising the footrest in the control room changes only the footrest; the lander, the launcher, the spring and the canister keep their values.',
               ('above the local horizontal', 'does not rotate'), 'The R sentence refers to the spring and to the canister before the context introduces them.'),
        _pair1('before the canister is launched', 'the spring', 'pressed in further by the launcher motor, the canister still seated on it, its compression larger by',
               ('above the local horizontal', 'does not rotate'),
               _earlier("The spring had been pressed in further", "compression")),
    ),
    notes="M500 phase 4 b22: R is a further compression of the spring of a launcher on a lander anchored to an asteroid, before the canister is launched (the base states the compression when today's session begins); the pair-0 D raises the operator's footrest in the control room. "
          "K is the tilt of the launcher from the upward vertical: below ninety degrees it does not enter the far speed, at or beyond ninety degrees the canister is fired into the surface. No C (see NO_C).")

# --- S617 ----------------------------------------------------------------------------------------------------

S617_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of each small sphere", "mass", "g", (20.0, 32.0, 75.0), "Each small sphere {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is a lead ball of mass")),
        "G*M*q*L*(1/d**2 - d/(d**2 + L**2)**(3/2))/(2*pi**2*q*L**2/T**2)",
        ("the torque of the pulls on the two small spheres, each of mass q, is G M q L (1/d^2 - d/(d^2 + L^2)^(3/2))",
         "the twist constant from the free period is 4 pi^2 I/T^2 with I = q L^2/2, which also carries q, so q cancels from the angle, the torque over the twist constant"),
        "2*(a1 - a2)/(w2*L)*(q/0.015)", nonnumeric_fill=KNOWN),
    "standard", "That the deflection of a torsion balance whose twist constant is found from its free period does not depend on the mass of the small spheres is the standard result of the Cavendish experiment: the same mass sets the gravitational torque and the moment of inertia.",
    (25.0, 60.0))

S617 = _spec(
    "S617", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(12.0, 18.0, 25.0), heldout_values=(14.0, 21.0),
    relevant=rv.RelevantWiring('d', "add", 'Both large spheres slid outward along their slides by a further distance, each still on its line, add that distance to the distance from each large sphere to its nearer small sphere, so d becomes d + q.'),
    cancelling=S617_C,
    scene_clause="A label printer on the side bench marks the sample boxes, and today's label roll is wider than its paper guide.",
    scene_object_rationale='A label printer on the side bench marks the sample boxes and is no part of the balance, its fibre, the arm or the spheres; its pull, like that of every other body, is not counted, and widening its paper guide changes only the width of the printer\'s guide, which has no connection with the pull of the large spheres.',
    scene_refs=('label printer',), target_terms=('sphere', 'arm', 'fibre', 'slide', 'balance', 'torsion', 'deflect', 'lead', 'twist', 'swing', 'period'),
    pairs=(
        _pair0('before the reading starts', 'both large spheres have been slid outward along their slides, each still on its line, the distance to the small spheres greater by',
               'the paper guide of the label printer has been widened, to take the wider label roll, its width greater by',
               'Widening the paper guide of the label printer changes only the printer; the balance, its fibre and the spheres keep their values.',
               ('the arm has come to rest', 'the pull of each large sphere on both small spheres is counted'), 'The R sentence refers to the large spheres and to their slides before the context introduces them.'),
        _pair1('before the reading starts', 'the pair of large spheres', 'moved out along their slides, each still on its line, their distance from the small spheres larger by',
               ('the arm has come to rest', 'the pull of each large sphere on both small spheres is counted'),
               _earlier("The pair of large spheres had been moved out along their slides", "distance")),
    ),
    notes="M500 phase 4 b22: R is a further distance of the large spheres of a torsion balance from the small spheres, before the reading starts (the base states the distance when today's session begins); the pair-0 D widens the paper guide of a label printer. "
          "C is the mass of the small spheres, which cancels when the twist constant follows from the free period. No K (see NO_K).")

# --- S618 ----------------------------------------------------------------------------------------------------

S618 = _spec(
    "S618", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(12.0, 25.0, 35.0), heldout_values=(22.0, 28.0),
    relevant=rv.RelevantWiring('phi', "add", 'The planned pointing of the burn swung farther from the direction of flight by a further angle, with the size of the burn kept, adds that angle to the angle of the burn, so phi becomes phi + q.'),
    scene_clause='The window blinds of the room stand open, and low sun falls across the console screens.',
    scene_object_rationale='The window blinds of the flight-dynamics room shade the console screens and are no part of the probe, its orbit, the moon or the plan of the burn; turning their slats changes only how much sun reaches the screens, which has no connection with the speed of the probe or the period of its orbit.',
    scene_refs=('window blinds',), target_terms=('probe', 'orbit', 'burn', 'moon', 'thrust', 'pointing', 'period', 'ellipse', 'flight'),
    pairs=(
        _pair0('before the burn starts', 'the planned pointing of the burn has been swung farther from the direction of flight, its size kept, its angle wider by',
               'the slats of the window blinds have been turned, to keep the sun off the screens, their tilt steeper by',
               'Turning the slats of the window blinds changes only the blinds; the probe, its orbit and the plan of the burn keep their values.',
               ('in the plane of the orbit', 'clears the surface of the moon'), 'The R sentence refers to the burn and to its pointing before the context introduces them.'),
        _pair1('before the burn starts', 'the pointing of the burn in the plan', 'turned farther from the direction of flight, the size of the burn kept, its angle greater by',
               ('in the plane of the orbit', 'clears the surface of the moon'),
               _earlier("The pointing of the burn in the plan had been turned farther", "pointing")),
    ),
    notes="M500 phase 4 b22: R is a further angle of the planned pointing of a burn away from the direction of flight, before the burn starts (the base states the pointing when today's session begins); the pair-0 D turns the slats of the window blinds. No C and no K (see NO_C, NO_K).")

# --- S619 ----------------------------------------------------------------------------------------------------

S619 = _spec(
    "S619", quantity_phrase='a further mass', quantity_type='mass', unit='kg', values=(40.0, 55.0, 75.0), heldout_values=(48.0, 65.0),
    relevant=rv.RelevantWiring('md', "add", 'A further instrument bolted onto the probe before it is fuelled, its tanks still empty, adds its mass to the dry mass, so md becomes md + q.'),
    scene_clause='A pallet scale by the hall door weighs the crate of ground equipment, which ships tomorrow and does not yet hold its cables.',
    scene_object_rationale='A pallet scale by the hall door weighs the crate of ground equipment, which ships separately and is no part of the probe, its tanks or its engine; packing cables into the crate changes only the load on the scale, which has no connection with the dry mass of the probe or the propellant its burn needs.',
    scene_refs=('pallet scale',), target_terms=('probe', 'instrument', 'propellant', 'tank', 'burn', 'orbit', 'engine', 'fuel', 'planet', 'dry mass', 'camera'),
    pairs=(
        _pair0('before the probe is fuelled', 'a further instrument has been bolted onto the probe, its tanks still empty, its dry mass heavier by',
               'the crate on the pallet scale has been packed with the cables, for shipping, its load heavier by',
               'Packing cables into the crate on the pallet scale changes only the crate; the probe, its tanks and its engine keep their values.',
               ('uses all the propellant loaded', 'with its tanks empty'), 'The R sentence refers to the probe and to its tanks before the context introduces them.'),
        _pair1('before the probe is fuelled', 'the probe', 'fitted with a further camera, its tanks still empty, its dry mass greater by',
               ('uses all the propellant loaded', 'with its tanks empty'),
               _earlier("The probe had been fitted with a further camera", "dry mass")),
    ),
    notes="M500 phase 4 b22: R is a further dry mass bolted onto a probe in the integration hall, before it is fuelled for its escape burn (the base states the dry mass when today's session begins); the pair-0 D packs cables into a crate on a pallet scale. No C and no K (see NO_C, NO_K).")

# --- S620 ----------------------------------------------------------------------------------------------------

S620 = _spec(
    "S620", quantity_phrase='a further distance', quantity_type='length', unit='mm', values=(4.0, 12.0, 20.0), heldout_values=(7.0, 16.0),
    relevant=rv.RelevantWiring('D', "add", 'Both large spheres slid outward along the line by a further distance, one on each side, add that distance to the distance of each from the fibre, so D becomes D + q.'),
    scene_clause="A hole punch on the side bench files the log sheets, and today's sheets are wider than its paper gauge is set for.",
    scene_object_rationale='A hole punch on the side bench files the log sheets and is no part of the pendulum, its fibre, the arm or the spheres; its pull, like that of every other body, is not counted, and sliding out its paper gauge changes only the punch, which has no connection with the stiffness of the fibre or the pulls of the spheres.',
    scene_refs=('hole punch',), target_terms=('sphere', 'arm', 'fibre', 'slide', 'pendulum', 'torsion', 'swing', 'period', 'lead', 'timing'),
    pairs=(
        _pair0('before the timing starts', 'both large spheres have been slid outward along the line, one on each side, their distance from the fibre greater by',
               'the paper gauge of the hole punch has been slid out, to punch the wider log sheets, its setting wider by',
               'Sliding out the paper gauge of the hole punch changes only the punch; the pendulum, its fibre and the spheres keep their values.',
               ('the arm and the fibre being light', 'with a small amplitude'), 'The R sentence refers to the large spheres and to the fibre before the context introduces them.'),
        _pair1('before the timing starts', 'the pair of large spheres', 'moved farther out along their slides, one on each side, their distance from the fibre larger by',
               ('the arm and the fibre being light', 'with a small amplitude'),
               _earlier("The pair of large spheres had been moved farther out along their slides", "distance")),
    ),
    notes="M500 phase 4 b22: R is a further distance of the two large spheres from the fibre of a torsion pendulum, on the line of its arm, before the timing starts (the base states the distance when today's session begins); the pair-0 D slides out the paper gauge of a hole punch. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S611, S612, S613, S614, S615, S616, S617, S618, S619, S620)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S611": "an orbit outside the planet against no orbit: with the radius of the planet below the radius of the orbit the speed change is 2 sqrt(G M/r) sin(di/2), independent of the radius of the planet, whose mass is stated; "
            "with the radius at or beyond the radius of the orbit the circle lies inside the planet and there is no orbit to turn",
    "S616": "escape along an outward path against a launch into the surface: with the launcher tilted less than ninety degrees from the upward vertical the far speed is sqrt(v0^2 - 2 G M/R), independent of the tilt, since the path of positive energy that starts outward never returns; "
            "at ninety degrees or more the launcher points into the asteroid and the canister strikes it at once",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    'S611': 'The speed change follows from G, the mass of the planet, the radius of the orbit and the turn, all of which survive; the mass of the probe never enters the circular speed, so it cannot be offered as a cancelling quantity.',
    'S614': 'The rise of the reading follows from G, the density and radius of the lead sphere, the mass of the brass sphere, g and the distance, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S616': 'The far speed follows from G, the mass and radius of the asteroid, the stiffness, the mass of the canister and the compression, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S618': 'The period follows from G, the mass of the moon, the radius of the orbit, the size of the burn and its pointing, all of which survive; the mass of the probe never enters, so it cannot be offered as a cancelling quantity.',
    'S619': 'The propellant follows from G, the mass of the planet, the parking radius, the far speed, the exhaust speed and the dry mass, all of which survive; no quantity enters a relation and then cancels for a physical reason.',
    'S620': 'The period follows from G, both masses, the arm, the twist constant and the distance of the large spheres, all of which survive; the mass of the small spheres does not cancel because the twist constant of the fibre is stated on its own.',
}
NO_K: dict[str, str] = {
    'S612': 'The inverse-square field and the small-amplitude period hold at every height of the problem; no quantity of the problem selects another exact law.',
    'S613': 'Matching the centripetal acceleration to the surface gravity holds at every distance of the problem; no quantity of the problem selects another exact law.',
    'S614': 'Newton\'s law between uniform spheres holds at every distance of the problem, where the spheres stay apart; touching spheres are not a value the problem allows, and no quantity selects another law.',
    'S615': 'The inverse-square field holds at every height of the problem; no quantity of the problem selects another exact law.',
    'S617': 'The torque balance with point-mass pulls holds at every distance of the problem; spheres touching the arm are not a value the problem allows, and no quantity selects another law.',
    'S618': 'Every orbit after the burn is a bound ellipse that clears the moon; escape would need a speed far above any value of the problem, and the pointing that is the R quantity cannot reach it, so a K would be fake.',
    'S619': 'The escape path and the rocket equation hold for every dry mass of the problem; no quantity of the problem selects another exact law.',
    'S620': 'The small-oscillation period holds at every distance of the problem; no quantity of the problem selects another exact law.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S611': (('what size of velocity change must the burn give the probe', 'velocity change must the burn give'), ('dv', 'change', 'delta_v')),
    'S612': (('by how much is the period of the pendulum longer', 'period of the pendulum longer than it would be at the ground'), ('dT', 'gain', 'delta_t')),
    'S613': (('at what steady angular speed, in radians per second, must the arm of the centrifuge turn', 'steady angular speed'), ('n', 'speed', 'omega')),
    'S614': (('by how much does the pull of the lead sphere raise the reading', 'raise the reading of the balance'), ('dm', 'rise', 'm')),
    'S615': (('what is the difference between the gravitational accelerations', 'difference between the gravitational accelerations'), ('dg', 'difference', 'delta_g')),
    'S616': (('what speed does the canister have when it is very far from the asteroid', 'speed does the canister have'), ('vf', 'speed', 'v')),
    'S617': (('through what angle has the arm turned', 'angle has the arm turned'), ('th', 'angle', 'theta')),
    'S618': (('what is the period of the orbit after the burn', 'period of the orbit after the burn'), ('P', 'period', 'T')),
    'S619': (('what mass of propellant must be loaded for the burn', 'mass of propellant'), ('mp', 'propellant', 'm')),
    'S620': (('what is the period of the small swings of the arm', 'period of the small swings of the arm'), ('P', 'period', 'T')),
}
