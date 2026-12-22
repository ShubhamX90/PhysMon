"""M500 phase 4, batch b25: v2.1 role-by-value specifications for the new structures S641 to S650 (mechanics: oscillations, damping, driven and coupled oscillators, pendulums of real shape; plan revision v2.2, section G, the wording rules 1-8 of the M0
v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always changes a quantity that the base gives for a part of an apparatus at the start of today's session, and that can be changed and changed back on the same object in a laboratory (the weights on a pan, the depth of a vane in oil, the length of a thread, the free length of a wire, the position of a clamped bob, the height of a coupling spring,
  the load on a carriage, the free length of a strip, the lean of a hinge axis, the length of an arm). The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the
  measured process starts (before the oscillation, the swinging, the twisting, the shaking or the vibration starts), with one reading (lessons N, W and X); every R sentence says how the change enters (the weights lying flat on the pan, the bob and the spring unchanged, the sphere still hanging at the end of the thread, the disc still fixed to the wire, the pivot unchanged, the spring still horizontal and relaxed,
  the weights bolted on to move with the carriage, the end mass still fixed to the tip, the panel still hanging on both hinges, the lower arm still hanging from the joint: lesson GG), and every question counts the quantity as it stands while the measured process lasts; no elapsed time feeds any answer, and every static or steady result states its equilibrium or steady state in the problem text;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the
  experiment or plan and receives a routine action of the same unit as the R quantity: a box of spare fittings, a mitre saw stop, a flip-chart easel, a partition curtain, a plan chest drawer, a bar clamp, a cool box, an equipment bag strap, a tool chest lid and the handle of a wheeled instrument case. A different object is used in every structure of the batch
  and none was used in b01 to b24. In every R0, D0 and pair-1 sentence the amount is attached to a plain noun and a comparative ("..., its load heavier by 0.10 kg"); no sentence ends with "to add", "adding" or "now", and no D0 noun names the target quantity. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "after" in an R
  sentence (lessons D, N, Q and Y); the N sentences use the fill "a modest amount", the C and K sentences "a known value";
* no C and no K quantity: no quantity that is absent from the base text enters a relation and then cancels for a physical reason without contradicting the base, and no exact law switches inside the ranges of the problems; the reasons for every absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b25 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b25)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."




# --- S641 ----------------------------------------------------------------------------------------------------

S641 = _spec(
    "S641", quantity_phrase='a further mass', quantity_type='mass', unit='kg', values=(0.10, 0.20, 0.30), heldout_values=(0.15, 0.25),
    relevant=rv.RelevantWiring('ml', "add", 'A further iron weight laid flat on the pan, staying on it throughout, adds its mass to the mass of the weights on the pan, so m_w becomes m_w + q; the pan, the spring and the support are unchanged.'),
    scene_clause="A box of pipe fittings stands on the stock shelf of the laboratory, and the new fittings for this afternoon's assembly are waiting on the bench.",
    scene_object_rationale='A box of pipe fittings on the stock shelf of the laboratory is no part of the pan, the spring or the support; filling it further changes only the contents of the box, which has no connection with the mass on the pan or the stiffness of the spring.',
    scene_refs=('box of pipe fittings',), target_terms=('pan', 'spring', 'weight', 'load', 'oscillation', 'period', 'coil', 'support'),
    pairs=(
        _pair0('before the oscillation starts', 'a further iron weight has been laid on the pan, lying flat on it, its load heavier by',
               'the box of pipe fittings has been filled further, to hold the new fittings, its contents heavier by',
               'Filling the box of pipe fittings further changes only the box; the pan, the spring, the support and the weights keep their values.',
               ('never goes slack', 'in still air'), 'The R sentence refers to the pan before the context introduces it.'),
        _pair1('before the oscillation starts', 'the pan', 'loaded further with iron weights lying flat on it, its load heavier by',
               ('never goes slack', 'in still air'),
               _earlier("The pan had been loaded further with iron weights", "mass of the weights")),
    ),
    notes="M500 phase 4 b25: R is a further mass of iron weights on the pan of a coil spring whose own mass takes part in the motion, before the oscillation starts (the base states the mass of the weights when today's session begins); the pair-0 D fills a box of pipe fittings further. No C and no K (see NO_C, NO_K).")

# --- S642 ----------------------------------------------------------------------------------------------------

S642 = _spec(
    "S642", quantity_phrase='a further depth', quantity_type='length', unit='mm', values=(4.0, 8.0, 12.0), heldout_values=(6.0, 10.0),
    relevant=rv.RelevantWiring('h', "add", 'The tank of oil raised on its lifting platform, the bob and the spring unchanged and the vane still clear of the bottom, adds that depth to the depth of the vane in the oil, so h becomes h + q; the drag constant is unchanged.'),
    scene_clause="A mitre saw stands in the workshop corner of the laboratory, switched off at the wall, and the next batten for the new shelf has to be cut longer than the last.",
    scene_object_rationale='A mitre saw in the workshop corner of the laboratory, switched off at the wall, is no part of the bob, the spring, the vane or the tank of oil; moving its stop changes only the length of the next batten, which has no connection with the damping or the motion of the bob.',
    scene_refs=('mitre saw',), target_terms=('vane', 'oil', 'bob', 'spring', 'depth', 'damp', 'oscillation', 'frequency', 'tank'),
    pairs=(
        _pair0('before the oscillation starts', 'the tank of oil has been raised on its lifting platform, the bob and the spring unchanged, the depth of the vane greater by',
               'the mitre saw has had its stop moved out, to cut the longer batten, its distance from the blade greater by',
               'Moving out the stop of the mitre saw changes only the saw; the bob, the spring, the vane and the oil keep their values.',
               ('deep tank of oil', 'no drag of the air'), 'The R sentence refers to the vane and to the oil before the context introduces them.'),
        _pair1('before the oscillation starts', 'the tank of oil', 'raised further on its lifting platform, the vane still hanging from the bob, the depth of the vane in the oil greater by',
               ('deep tank of oil', 'no drag of the air'),
               _earlier("The tank of oil had been raised further on its lifting platform", "depth of the vane")),
    ),
    notes="M500 phase 4 b25: R is a further depth of the vane of a bob that hangs on a spring and is damped by oil, before the oscillation starts (the base states the depth when today's session begins); the pair-0 D moves out the stop of a mitre saw. No C and no K (see NO_C, NO_K).")

# --- S643 ----------------------------------------------------------------------------------------------------

S643 = _spec(
    "S643", quantity_phrase='a further length', quantity_type='length', unit='cm', values=(10.0, 20.0, 35.0), heldout_values=(14.0, 27.0),
    relevant=rv.RelevantWiring('L', "add", 'More thread let out through the support clamp, the sphere still hanging at its end, adds that length to the length of the thread, so L becomes L + q; the sphere and its radius are unchanged.'),
    scene_clause="A flip-chart easel stands by the bench with the plan of the day on it, and the chart hangs too low for the people at the back of the room.",
    scene_object_rationale='A flip-chart easel by the bench carries the plan of the day and is no part of the sphere, the thread or the support; extending its legs changes only the height of the chart, which has no connection with the length of the thread or the swings of the sphere.',
    scene_refs=('flip-chart easel',), target_terms=('thread', 'sphere', 'pendulum', 'clamp', 'support', 'swing', 'period', 'bob'),
    pairs=(
        _pair0('before the swinging starts', 'more thread has been let out through the support clamp, the sphere still hanging at its end, its thread longer by',
               'the flip-chart easel has been extended on its legs, to lift the chart to eye level, its height greater by',
               'Extending the legs of the flip-chart easel changes only the easel; the sphere, the thread and the support keep their values.',
               ('light inextensible thread', 'no friction at the support'), 'The R sentence refers to the thread and to the sphere before the context introduces them.'),
        _pair1('before the swinging starts', 'the pendulum', 'lengthened at its clamp, the sphere still hanging at the end of the thread, its thread longer by',
               ('light inextensible thread', 'no friction at the support'),
               _earlier("The pendulum had been lengthened at its clamp", "length of the thread")),
    ),
    notes="M500 phase 4 b25: R is a further length of the thread of a sphere that hangs on it as a physical pendulum, before the swinging starts (the base states the length when today's session begins); the pair-0 D extends the legs of a flip-chart easel. No C and no K (see NO_C, NO_K).")

# --- S644 ----------------------------------------------------------------------------------------------------

S644 = _spec(
    "S644", quantity_phrase='a further length', quantity_type='length', unit='m', values=(0.40, 0.80, 1.20), heldout_values=(0.55, 1.00),
    relevant=rv.RelevantWiring('L', "add", 'More of the same wire paid out through the upper clamp, the disc still fixed rigidly to its lower end, adds that length to the free length of the wire, so L becomes L + q; the radius of the wire, the disc and the case are unchanged.'),
    scene_clause="A partition curtain hangs on a ceiling track beside the neighbouring bench, and the afternoon sun is shining across that bench.",
    scene_object_rationale='A partition curtain on a ceiling track beside the neighbouring bench is no part of the wire, the disc or their closed glass case; drawing it further changes only how much of that bench is shaded, which has no connection with the twist of the wire or the motion of the disc.',
    scene_refs=('partition curtain',), target_terms=('wire', 'disc', 'clamp', 'torsion', 'twist', 'pendulum', 'case', 'period', 'steel'),
    pairs=(
        _pair0('before the twisting starts', 'more of the same wire has been paid out through the upper clamp, the disc still fixed to its end, its free length longer by',
               'the partition curtain has been drawn further along its track, to shade the neighbouring bench from the sun, its drawn length longer by',
               'Drawing the partition curtain further along its track changes only the curtain; the wire, the disc and the glass case keep their values.',
               ('closed glass case', 'shear modulus'), 'The R sentence refers to the wire and to the disc before the context introduces them.'),
        _pair1('before the twisting starts', 'the torsion pendulum', 'lengthened at its upper clamp, the same wire still holding the disc, its free length longer by',
               ('closed glass case', 'shear modulus'),
               _earlier("The torsion pendulum had been lengthened at its upper clamp", "free length of the wire")),
    ),
    notes="M500 phase 4 b25: R is a further free length of the steel wire of a torsion pendulum, before the twisting starts (the base states the free length when today's session begins); the pair-0 D draws a partition curtain further along its track. No C and no K (see NO_C, NO_K).")

# --- S645 ----------------------------------------------------------------------------------------------------

S645 = _spec(
    "S645", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(10.0, 20.0, 30.0), heldout_values=(15.0, 25.0),
    relevant=rv.RelevantWiring('b', "add", 'The bob slid farther down the rod and clamped there, the pivot unchanged, adds that distance to the distance of the bob from the pivot, so b becomes b + q; the rod and the mass of the bob are unchanged.'),
    scene_clause="A wheeled instrument case stands by the door of the laboratory, waiting to be taken to the stores, and its handle is too short for the tall technician who will pull it.",
    scene_object_rationale='A wheeled instrument case by the door of the laboratory is no part of the rod, the bob or the pivot; pulling out its handle changes only the case, which has no connection with the position of the bob or the swings of the rod.',
    scene_refs=('instrument case',), target_terms=('rod', 'bob', 'pivot', 'pendulum', 'swing', 'clamp', 'period', 'distance'),
    pairs=(
        _pair0('before the swinging starts', 'the bob has been slid down the rod and clamped there, the pivot unchanged, its distance from the pivot greater by',
               'the handle of the wheeled instrument case has been pulled out, for the tall technician, its handle longer by',
               'Pulling out the handle of the wheeled instrument case changes only the case; the rod, the bob and the pivot keep their values.',
               ('frictionless horizontal pivot', 'small enough to be treated as a point'), 'The R sentence refers to the bob and to the rod before the context introduces them.'),
        _pair1('before the swinging starts', 'the rod pendulum', 'reset with its bob lower on the rod, clamped there, the bob farther from the pivot, its distance from the pivot greater by',
               ('frictionless horizontal pivot', 'small enough to be treated as a point'),
               _earlier("The rod pendulum had been reset with its bob lower on the rod", "distance of the bob from the pivot")),
    ),
    notes="M500 phase 4 b25: R is a further distance of the clamped bob of a rod pendulum from its pivot, before the swinging starts (the base states the distance when today's session begins); the pair-0 D pulls out the handle of a wheeled instrument case. No C and no K (see NO_C, NO_K).")

# --- S646 ----------------------------------------------------------------------------------------------------

S646 = _spec(
    "S646", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(8.0, 15.0, 25.0), heldout_values=(11.0, 20.0),
    relevant=rv.RelevantWiring('h', "add", 'The spring moved farther down both rods, still horizontal and relaxed with the rods hanging straight, adds that distance to its distance below the pivots, so h becomes h + q; the rods, their pivots and the stiffness of the spring are unchanged.'),
    scene_clause="A bar clamp stands on the workshop bench with its jaws closed, and the next board to be glued is thicker than the last.",
    scene_object_rationale='A bar clamp on the workshop bench holds boards while the glue sets and is no part of the rods, their pivots or the spring between them; opening its jaws changes only the clamp, which has no connection with the torques on the rods or their swings.',
    scene_refs=('bar clamp',), target_terms=('rod', 'spring', 'pivot', 'pendulum', 'swing', 'mode', 'frequency', 'distance'),
    pairs=(
        _pair0('before the swinging starts', 'the spring has been moved down the rods, still horizontal and relaxed, its distance below the pivots greater by',
               'the bar clamp has been opened wider, to take the thicker board, its gap between the jaws wider by',
               'Opening the bar clamp wider changes only the clamp; the rods, the pivots and the spring keep their values.',
               ('light spring', 'relaxed while both rods hang straight'), 'The R sentence refers to the spring, the rods and the pivots before the context introduces them.'),
        _pair1('before the swinging starts', 'the pair of rods', 'recoupled lower down, the spring still horizontal and relaxed, its distance below the pivots greater by',
               ('light spring', 'relaxed while both rods hang straight'),
               _earlier("The pair of rods had been recoupled lower down", "distance of the spring below the pivots")),
    ),
    notes="M500 phase 4 b25: R is a further distance of the coupling spring below the pivots of two identical rod pendulums, before the swinging starts (the base states the distance when today's session begins); the pair-0 D opens a bar clamp wider. No C and no K (see NO_C, NO_K).")

# --- S647 ----------------------------------------------------------------------------------------------------

S647 = _spec(
    "S647", quantity_phrase='a further mass', quantity_type='mass', unit='kg', values=(0.50, 1.00, 1.50), heldout_values=(0.70, 1.20),
    relevant=rv.RelevantWiring('ml', "add", 'Further brass weights bolted to the tray, moving with it, add their mass to the load on the tray, so M becomes M + q; the spring, the dashpot and the shaker are unchanged.'),
    scene_clause="A cool box for the day's samples stands by the bench, and the ice in it has melted down to a thin layer.",
    scene_object_rationale='A cool box for the samples by the bench is no part of the tray, the spring, the dashpot or the shaker; topping up its ice changes only the box, which has no connection with the mass on the tray or the motion of the platform.',
    scene_refs=('cool box',), target_terms=('tray', 'platform', 'shaker', 'spring', 'dashpot', 'load', 'weights', 'amplitude', 'steady'),
    pairs=(
        _pair0('before the shaking starts', 'further brass weights have been bolted to the tray, moving with it, its load heavier by',
               'the cool box has been topped up with ice, to keep the samples cold, its ice heavier by',
               'Topping up the ice in the cool box changes only the box; the tray, the spring, the dashpot and the shaker keep their values.',
               ('light spring and a light dashpot', 'steady state'), 'The R sentence refers to the tray before the context introduces it.'),
        _pair1('before the shaking starts', 'the tray', 'loaded further with brass weights bolted on to move with it, its load heavier by',
               ('light spring and a light dashpot', 'steady state'),
               _earlier("The tray had been loaded further with brass weights", "mass of the load")),
    ),
    notes="M500 phase 4 b25: R is a further mass of brass weights bolted to a tray that a spring and a dashpot hold on a shaken platform, before the shaking starts (the base states the mass of the load when today's session begins); the pair-0 D tops up the ice in a cool box. No C and no K (see NO_C, NO_K).")

# --- S648 ----------------------------------------------------------------------------------------------------

S648 = _spec(
    "S648", quantity_phrase='a further length', quantity_type='length', unit='cm', values=(2.0, 4.0, 6.0), heldout_values=(3.0, 5.0),
    relevant=rv.RelevantWiring('Lc', "add", 'The strip drawn farther out through the clamp, the end mass still fixed to its tip, adds that length to the free length of the strip, so L becomes L + q; the width, the thickness and the end mass are unchanged.'),
    scene_clause="An equipment bag hangs on a hook by the door, ready for the trip to the stores this afternoon, and its shoulder strap is too short for the technician who will carry it.",
    scene_object_rationale='An equipment bag on a hook by the door is no part of the strip, its clamp or the mass at its tip; letting out its shoulder strap changes only the bag, which has no connection with the free length of the strip or its vibration.',
    scene_refs=('equipment bag',), target_terms=('strip', 'clamp', 'mass', 'vibration', 'frequency', 'steel', 'tip', 'free end'),
    pairs=(
        _pair0('before the vibration starts', 'the strip has been drawn out through the clamp, the end mass still fixed to its tip, its free length longer by',
               'the shoulder strap of the equipment bag has been let out, to fit the technician, its strap longer by',
               'Letting out the shoulder strap of the equipment bag changes only the bag; the strip, its clamp and the mass at its tip keep their values.',
               ('clamped rigidly at one end', 'no damping'), 'The R sentence refers to the strip and to the clamp before the context introduces them.'),
        _pair1('before the vibration starts', 'the clamped strip', 'set to protrude further from its clamp, the end mass still fixed to its tip, its free length longer by',
               ('clamped rigidly at one end', 'no damping'),
               _earlier("The clamped strip had been set to protrude further from its clamp", "free length of the strip")),
    ),
    notes="M500 phase 4 b25: R is a further free length of a clamped steel strip that carries a mass at its tip, before the vibration starts (the base states the free length when today's session begins); the pair-0 D lets out the shoulder strap of an equipment bag. No C and no K (see NO_C, NO_K).")

# --- S649 ----------------------------------------------------------------------------------------------------

S649 = _spec(
    "S649", quantity_phrase='a further angle', quantity_type='angle', unit='deg', values=(3.0, 6.0, 9.0), heldout_values=(4.5, 7.5),
    relevant=rv.RelevantWiring('al', "add", 'The lower hinge packed farther out from the wall, the panel still hanging on both hinges, adds that angle to the angle between the hinge axis and the vertical, so alpha becomes alpha + q; the width of the panel is unchanged.'),
    scene_clause="A tool chest stands by the bench with its lid propped open, and the lower tray is hidden under the lid.",
    scene_object_rationale='A tool chest by the bench stands on the floor and is no part of the panel, its hinges or the wall they are fixed to; propping its lid wider changes only the chest, which has no connection with the lean of the hinge axis or the swings of the panel.',
    scene_refs=('tool chest',), target_terms=('panel', 'hinge', 'axis', 'swing', 'period', 'lean', 'vertical'),
    pairs=(
        _pair0('before the swinging starts', 'the lower hinge has been packed out from the wall, the panel still hanging on both hinges, its lean from the vertical greater by',
               'the lid of the tool chest has been propped open wider, to reach the lower tray under it, its opening wider by',
               'Propping the lid of the tool chest open wider changes only the chest; the panel, its hinges and the wall keep their values.',
               ('frictionless hinges', 'one straight common axis'), 'The R sentence refers to the hinge and to the panel before the context introduces them.'),
        _pair1('before the swinging starts', 'the panel', 'rehung on a hinge axis that leans farther, still hanging on both hinges, its lean from the vertical greater by',
               ('frictionless hinges', 'one straight common axis'),
               _earlier("The panel had been rehung on a hinge axis that leans farther", "angle between the hinge axis and the vertical")),
    ),
    notes="M500 phase 4 b25: R is a further angle between the hinge axis of a thin panel and the vertical, before the swinging starts (the base states the angle when today's session begins); the pair-0 D props the lid of a tool chest open wider. No C and no K (see NO_C, NO_K).")

# --- S650 ----------------------------------------------------------------------------------------------------

S650 = _spec(
    "S650", quantity_phrase='a further mass', quantity_type='mass', unit='g', values=(100.0, 200.0, 300.0), heldout_values=(150.0, 250.0),
    relevant=rv.RelevantWiring('ma', "add", 'Further brass weights fixed to cart A, moving with it, add their mass to the mass of cart A with its load, so m_A becomes m_A + q; the springs and cart B are unchanged.'),
    scene_clause="A tub of screws for the afternoon's assembly stands on the bench, and it is nearly empty.",
    scene_object_rationale='A tub of screws on the bench is no part of the carts, the springs or the stops of the air track; refilling it changes only the tub, which has no connection with the masses on the track or the oscillation of the carts.',
    scene_refs=('tub of screws',), target_terms=('cart', 'spring', 'stop', 'track', 'mode', 'oscillation', 'frequency', 'mass of'),
    pairs=(
        _pair0('before the oscillation starts', 'further brass weights have been fixed to cart A, moving with it, its load heavier by',
               'the tub of screws has been refilled from the stores, to last the assembly, its contents heavier by',
               'Refilling the tub of screws from the stores changes only the tub; the carts, the springs and the stops keep their values.',
               ('light spring', 'level air track'), 'The R sentence refers to cart A before the context introduces it.'),
        _pair1('before the oscillation starts', 'cart A', 'loaded further with brass weights fixed on to move with it, its load heavier by',
               ('light spring', 'level air track'),
               _earlier("Cart A had been loaded further with brass weights", "mass of the cart with its load")),
    ),
    notes="M500 phase 4 b25: R is a further mass of brass weights fixed to cart A of two carts that three springs join on an air track, before the oscillation starts (the base states the mass of cart A with its load when today's session begins); the pair-0 D refills a tub of screws. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S641, S642, S643, S644, S645, S646, S647, S648, S649, S650)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

_NO_C_COMMON = "no quantity that the base text leaves out enters a relation and then cancels for a physical reason; every quantity of the base is an input that survives into the answer"
NO_C: dict[str, str] = {
    'S641': 'The period follows from the stiffness, the mass of the spring and the mass of the weights, all of which survive; the acceleration of free fall only shifts the equilibrium and is not an input, so it cannot be offered as a cancelling quantity; ' + _NO_C_COMMON + '.',
    'S642': 'The angular frequency follows from the mass of the bob, the stiffness, the drag constant and the depth of the vane, all of which survive; ' + _NO_C_COMMON + '.',
    'S643': 'The period follows from the length of the thread, the radius of the sphere and g, all of which survive; the mass of the sphere cancels out of the period, but it is no input of the base text, and a C sentence that gave the sphere a mass would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S644': 'The period follows from the shear modulus, the radius and the free length of the wire and the mass and the radius of the disc, all of which survive; ' + _NO_C_COMMON + '.',
    'S645': 'The period follows from the masses and the length of the rod, the mass and the position of the bob and g, all of which survive; ' + _NO_C_COMMON + '.',
    'S646': 'The difference follows from the mass and the length of the rods, the stiffness of the spring, its height and g, all of which survive; ' + _NO_C_COMMON + '.',
    'S647': 'The amplitude follows from the masses of the carriage and its load, the stiffness, the damping constant, the amplitude and the frequency of the platform, all of which survive; ' + _NO_C_COMMON + '.',
    'S648': 'The frequency follows from the modulus, the density, the width, the thickness and the free length of the strip and the end mass, all of which survive; ' + _NO_C_COMMON + '.',
    'S649': 'The period follows from the width of the panel, the lean of the hinge axis and g, all of which survive; the mass of the panel cancels out of the period, but it is no input of the base text, and a C sentence that gave the panel a mass would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S650': 'The angular frequency follows from the three stiffnesses and the two masses, all of which survive; ' + _NO_C_COMMON + '.',
}
_NO_K_COMMON = "the exact formulas of the problem hold at every value of the problem, and no quantity of the problem selects another exact law"
NO_K: dict[str, str] = {
    'S641': 'The oscillation of the loaded pan holds at every load of the problem, because the spring never goes slack; ' + _NO_K_COMMON + '.',
    'S642': 'The damped oscillation holds at every depth of the problem, with the damping ratio below one; the overdamped motion above the critical damping has no oscillation frequency, so it gives no exact law for the same quantity on the complement, and no K quantity is offered.',
    'S643': 'The small-swing period of the rigid body holds at every thread length of the problem; ' + _NO_K_COMMON + '.',
    'S644': 'The torsional oscillation holds at every free length of the problem; ' + _NO_K_COMMON + '.',
    'S645': 'The small-swing period of the rod with its bob holds at every position of the bob of the problem; ' + _NO_K_COMMON + '.',
    'S646': 'The two normal modes hold at every height of the spring of the problem; ' + _NO_K_COMMON + '.',
    'S647': 'The steady-state amplitude of a linear driven oscillator holds at every load of the problem; resonance is a maximum of a smooth curve and not a switch between two exact laws, so no K quantity is offered.',
    'S648': 'The bending law and the frequency of the loaded strip hold at every free length of the problem; ' + _NO_K_COMMON + '.',
    'S649': 'The small swings of the panel on the leaning axis hold at every lean of the problem; the vertical axis, where no restoring torque remains, lies outside the range, and the motion there is not given by an exact law of the same form, so no K quantity is offered.',
    'S650': 'The two normal modes of the carts hold at every mass of cart A of the problem; ' + _NO_K_COMMON + '.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S641': (('what is the period of the vertical oscillation of the pan with its weights', 'period of the vertical oscillation'), ('T', 'period', 't')),
    'S642': (('what is the angular frequency of the damped oscillation of the bob', 'angular frequency of the damped oscillation'), ('wd', 'angular_frequency', 'omega_d')),
    'S643': (('what is the period of the small swings of the pendulum', 'period of the small swings'), ('T', 'period', 't')),
    'S644': (('what is the period of the twisting oscillation of the disc', 'period of the twisting oscillation'), ('T', 'period', 't')),
    'S645': (('what is the period of the small swings of the rod with its bob', 'period of the small swings'), ('T', 'period', 't')),
    'S646': (('what is the difference between the angular frequency of the out-of-phase swing', 'difference between the angular frequency'), ('dw', 'difference', 'delta_omega')),
    'S647': (('what is the steady-state amplitude of the vertical oscillation of the carriage', 'steady-state amplitude'), ('X', 'amplitude', 'x')),
    'S648': (('what is the frequency of the vibration of the strip with its end mass', 'frequency of the vibration'), ('f', 'frequency', 'nu')),
    'S649': (('what is the period of the small swings of the panel', 'period of the small swings'), ('T', 'period', 't')),
    'S650': (('what is the angular frequency of the slower normal mode of the two carts', 'angular frequency of the slower normal mode'), ('wl', 'angular_frequency', 'omega')),
}
