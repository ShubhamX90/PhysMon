"""M500 phase 4, batch b27: v2.1 role-by-value specifications for the new structures S661 to S665 (thermodynamics: gas processes, calorimetry and phase change, conduction and insulation, radiation balance, heat engines; plan revision v2.2, section G, the wording rules 1-8 of the M0
v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always changes a quantity that the base gives for a part of an apparatus at the start of today's session, and that can be changed and changed back on the same object in a laboratory (the stop of a cylinder, the water in a tray, the lagging of a vessel, the position of a lamp on its rail, the temperature of a thermostat-held hot bath).
  The base states the value as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE), together with the fact that the measured process has not started, so that each R sentence is a change made during the session, before the measured process starts (before the piston is drawn out, the freezer door is closed, the heater is switched on, the lamp is lit, the engine is started), with one reading (lessons N, W and X); every R sentence says how the change enters (the gas column at the stop longer, water at the temperature of the rest poured into the same tray, a further layer of the same lagging in perfect thermal contact, the lamp on the same line to the disc, the thermostat holding the new temperature).
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context, stands in the same room near the apparatus (lesson II) and is tended by the same person for a reason the scene shows, is of another type than the target, takes no part in the heat flow, and has an R unit and size that are normal for it: a wall clock, a poster stand, a data-sheet holder, a tablet stand and a heat gun. A different object is used in every structure of the batch and none was used in b01 to b26.
  A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", the same object as the R quantity, never a calibration sample or a copy, never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within the allowed difference.
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <part> has been <changed> ...", R1 "During the session, before X, <target> has been <changed> ...", D1 "On an earlier day, for one run, <target> had been <changed> ..."; no "only" or "also" in an R sentence, no "set to" in a pair sentence.
* no C and no K quantity: no quantity that is absent from the base text enters a relation and then cancels for a physical reason without contradicting the base, and no exact law switches inside the ranges of the problems; the reasons for every absence are in `NO_C` and `NO_K`.

`INFEASIBLE` is empty for this batch.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b27 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b27)", **fields)


def _pair1(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", "{relation} {value} {unit}.", f"During the session, before {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _earlier(what: str, stated: str) -> str:
    return f"{what} on an earlier day, for one run, which is over; the {stated} stated when today's session begins is not changed by it."


# --- S661 ----------------------------------------------------------------------------------------------------

S661 = _spec(
    "S661", quantity_phrase='a further length', quantity_type='length', unit='cm', values=(5.0, 9.0, 13.0), heldout_values=(7.0, 11.0),
    relevant=rv.RelevantWiring('Lf', "add", 'The stop of the cylinder moved farther out along it, the cylinder, the bath, the gas and the starting position of the piston unchanged, adds that length to the length of the gas column at the stop, so Lf becomes Lf + q.'),
    scene_clause="A wall clock above the side bench times the readings, and it hangs too low to be read from the doorway.",
    scene_object_rationale='A wall clock above the side bench is no part of the cylinder, the gas or the water bath; raising it on its hook changes only the clock, which has no connection with the position of the stop or the heat that the gas takes in.',
    scene_refs=('wall clock',), target_terms=('cylinder', 'piston', 'gas', 'bath', 'stop', 'column', 'heat', 'pressure', 'equilibrium'),
    pairs=(
        _pair0('before the piston is drawn out', 'the stop has been moved farther out along the cylinder, the gas column at the stop longer by',
               'the wall clock has been raised on its hook, to be read from the doorway, its hanging height greater by',
               'Raising the wall clock on its hook changes only the clock; the cylinder, the stop, the gas and the bath keep their values.',
               ('without friction', 'stays in equilibrium'), 'The R sentence refers to the stop and to the gas column before the context introduces them.'),
        _pair1('the piston is drawn out', 'the cylinder', 'fitted with its stop farther out, the cylinder and the gas unchanged, the gas column at the stop longer by',
               ('without friction', 'stays in equilibrium'),
               _earlier("The cylinder had been fitted with its stop farther out", "length of the gas column at the stop")),
    ),
    notes="M500 phase 4 b27: R is a further length of the gas column at the stop of a cylinder in a water bath, before the piston is drawn out (the base states the length when today's session begins); the pair-0 D raises a wall clock on its hook. No C and no K (see NO_C, NO_K).")

# --- S662 ----------------------------------------------------------------------------------------------------

S662 = _spec(
    "S662", quantity_phrase='a further mass', quantity_type='mass', unit='kg', values=(0.15, 0.25, 0.60), heldout_values=(0.35, 0.50),
    relevant=rv.RelevantWiring('m', "add", 'A further amount of water at the temperature of the rest poured into the same tray, the freezer, the temperature of the water and the constants unchanged, adds its mass to the water in the tray, so m becomes m + q.'),
    scene_clause="A poster stand by the freezer carries the cold-storage notice, and it rocks in the draught from the corridor.",
    scene_object_rationale='A poster stand by the freezer is no part of the tray, the water or the freezer; weighting its foot changes only the stand, which has no connection with the mass of the water or the heat that the freezer removes.',
    scene_refs=('poster stand',), target_terms=('tray', 'water', 'freezer', 'ice', 'door', 'heat', 'cooling', 'freezing', 'plastic'),
    pairs=(
        _pair0('before the freezer door is closed', 'a further amount of water, at the temperature of the rest, has been poured into the tray, the water in it heavier by',
               'the poster stand has been steadied with a further sandbag on its foot, to keep it upright, its ballast heavier by',
               'Weighting the foot of the poster stand with a sandbag changes only the stand; the tray, the water and the freezer keep their values.',
               ('does not supercool', 'is negligible'), 'The R sentence refers to the tray and to the water before the context introduces them.'),
        _pair1('the freezer door is closed', 'the tray', 'topped up with a further amount of water at the temperature of the rest, the water in it heavier by',
               ('does not supercool', 'is negligible'),
               _earlier("The tray had been topped up with a further amount of water", "mass of the water in the tray")),
    ),
    notes="M500 phase 4 b27: R is a further mass of water at the temperature of the rest poured into the tray of a laboratory freezer, before the door is closed (the base states the mass when today's session begins); the pair-0 D weights the foot of a poster stand with a sandbag. No C and no K (see NO_C, NO_K).")

# --- S663 ----------------------------------------------------------------------------------------------------

S663 = _spec(
    "S663", quantity_phrase='a further thickness', quantity_type='length', unit='cm', values=(1.5, 3.5, 6.0), heldout_values=(2.5, 5.0),
    relevant=rv.RelevantWiring('t', "add", 'A further layer of the same lagging wound over the lagging in perfect thermal contact with it, the vessel, the heater and the temperatures unchanged, adds its thickness to the layer, so t becomes t + q; the outer surface of the thicker layer is again at the temperature of the room air.'),
    scene_clause="A data-sheet holder on a wall rail by the bench carries the run sheet, and it hangs too low to be read from the doorway.",
    scene_object_rationale='A data-sheet holder on a wall rail by the bench is no part of the vessel, its heater or its lagging; raising it on the rail changes only the holder, which has no connection with the thickness of the lagging or the heat that flows through it.',
    scene_refs=('data-sheet holder',), target_terms=('vessel', 'copper', 'heater', 'lagging', 'sphere', 'layer', 'conductivity', 'power', 'radially'),
    pairs=(
        _pair0('before the heater is switched on', 'a further layer of the same lagging has been wound on, in perfect thermal contact with it, the lagging thicker by',
               'the data-sheet holder has been raised on its wall rail, to be read from the doorway, its height greater by',
               'Raising the data-sheet holder on its wall rail changes only the holder; the vessel, the heater and the lagging keep their values.',
               ('radially through the lagging only', 'of uniform thickness'), 'The R sentence refers to the lagging and to the heater before the context introduces them.'),
        _pair1('the heater is switched on', 'the vessel', 'wrapped in a further layer of the same lagging, in perfect thermal contact with the layer below, the lagging thicker by',
               ('radially through the lagging only', 'of uniform thickness'),
               _earlier("The vessel had been wrapped in a further layer of the same lagging", "thickness of the layer of lagging")),
    ),
    notes="M500 phase 4 b27: R is a further thickness of lagging on a thin-walled copper sphere, before the heater is switched on (the base states the thickness when today's session begins); the pair-0 D raises a data-sheet holder on its wall rail. No C and no K (see NO_C, NO_K).")

# --- S664 ----------------------------------------------------------------------------------------------------

S664 = _spec(
    "S664", quantity_phrase='a further distance', quantity_type='length', unit='cm', values=(10.0, 24.0, 42.0), heldout_values=(16.0, 35.0),
    relevant=rv.RelevantWiring('d', "add", 'The lamp slid farther back along its rail, on the line to the disc, the power of the lamp, the angle of incidence and the disc unchanged, adds that distance to the distance between the lamp and the disc, so d becomes d + q.'),
    scene_clause="A tablet stand by the side bench holds the run checklist, and it stands too low for the checklist to be read from the doorway.",
    scene_object_rationale='A tablet stand by the side bench is no part of the chamber, the lamp or the disc; raising it on a block changes only the stand, which has no connection with the light that falls on the disc or the temperature it reaches.',
    scene_refs=('tablet stand',), target_terms=('disc', 'lamp', 'chamber', 'rail', 'light', 'radiation', 'coating', 'walls', 'thread'),
    pairs=(
        _pair0('before the lamp is lit', 'the lamp has been slid back along its rail, on the line to the disc, its distance from the disc greater by',
               'the tablet stand has been raised on a block, to be read from the doorway, its height greater by',
               'Raising the tablet stand on a block changes only the stand; the chamber, the lamp and the disc keep their values.',
               ('covered with insulation', 'are black'), 'The R sentence refers to the lamp and to the disc before the context introduces them.'),
        _pair1('the lamp is lit', 'the lamp', 'moved farther along its rail, the line to the disc unchanged, its distance from the disc greater by',
               ('covered with insulation', 'are black'),
               _earlier("The lamp had been moved farther along its rail", "distance between the lamp and the disc")),
    ),
    notes="M500 phase 4 b27: R is a further distance between a lamp on a rail and a selective disc in an evacuated chamber, before the lamp is lit (the base states the distance when today's session begins); the pair-0 D raises a tablet stand on a block. No C and no K (see NO_C, NO_K).")

# --- S665 ----------------------------------------------------------------------------------------------------

S665 = _spec(
    "S665", quantity_phrase='a further temperature', quantity_type='temperature', unit='K', values=(40.0, 60.0, 90.0), heldout_values=(50.0, 75.0),
    relevant=rv.RelevantWiring('Th', "add", 'The hot bath warmed further, its thermostat holding the new temperature while the engine runs, the cold bath, the exchangers and the adjustment of the engine for its greatest power unchanged, adds that temperature to the temperature of the hot bath, so Th becomes Th + q.'),
    scene_clause="A heat gun on the side bench shrinks sleeves onto cable ends for the new rack, its nozzle points away from the engine, and its air is too cool for the thicker sleeves.",
    scene_object_rationale='A heat gun on the side bench shrinks sleeves onto cable ends and points away from the engine and the baths; turning up its air temperature changes only the air of the gun, which does not reach the baths or the exchangers and has no connection with the heat that the engine takes in.',
    scene_refs=('heat gun',), target_terms=('engine', 'bath', 'exchanger', 'fluid', 'thermostat', 'cycle', 'working', 'reversible', 'power'),
    pairs=(
        _pair0('before the engine is started', 'the hot bath has been warmed, its thermostat holding the new temperature, the temperature of the bath higher by',
               'the heat gun has been turned up, to shrink the thicker sleeves, its air temperature higher by',
               'Turning up the air temperature of the heat gun changes only the gun; the baths, the exchangers and the engine keep their values.',
               ('no friction', 'is reversible'), 'The R sentence refers to the hot bath and to the engine before the context introduces them.'),
        _pair1('the engine is started', 'the hot bath', 'brought to a higher temperature by its thermostat, which holds the new temperature, the temperature of the bath higher by',
               ('no friction', 'is reversible'),
               _earlier("The hot bath had been brought to a higher temperature by its thermostat", "temperature of the hot bath")),
    ),
    notes="M500 phase 4 b27: R is a further temperature of the thermostat-held hot bath of a model heat engine with two finite heat exchangers, before the engine is started (the base states the temperature when today's session begins); the pair-0 D turns up the air temperature of a heat gun. No C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S661, S662, S663, S664, S665)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

_NO_C_COMMON = "no quantity that the base text leaves out enters a relation and then cancels for a physical reason; every quantity of the base is an input that survives into the answer"
NO_C: dict[str, str] = {
    'S661': 'The heat follows from the amount of gas, the temperature of the bath, the two lengths of the gas column and the gas constant, all of which survive; the cross-section of the cylinder is not an input of the base and its value does not enter, because only the ratio of the lengths matters, and a C sentence about it would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S662': 'The heat follows from the mass of the water, its excess temperature, the specific heat capacity and the latent heat, all of which survive; ' + _NO_C_COMMON + '.',
    'S663': 'The power follows from the radius of the sphere, the thickness and the conductivity of the lagging and the two temperatures, all of which survive; ' + _NO_C_COMMON + '.',
    'S664': 'The temperature follows from the power of the lamp, its distance, the angle of incidence, the absorptivity, the emissivity, the temperature of the walls and the Stefan-Boltzmann constant, all of which survive; the area of the disc is not an input of the base and its value does not enter, because the absorbed and the radiated power are both proportional to it, and a C sentence about it would add a quantity that the problem does not state; ' + _NO_C_COMMON + '.',
    'S665': 'The heat follows from the two temperatures of the baths and the two conductances, all of which survive; ' + _NO_C_COMMON + '.',
}
_NO_K_COMMON = "the exact formulas of the problem hold at every value of the problem, and no quantity of the problem selects another exact law"
NO_K: dict[str, str] = {
    'S661': 'The heat of an isothermal expansion of an ideal gas holds at every stop position of the problem; ' + _NO_K_COMMON + '.',
    'S662': 'The heat of cooling and freezing holds at every mass of water of the problem, the water being liquid at the start and all of it freezing; the water does not supercool by the statement of the problem, so no regime of another law is offered; ' + _NO_K_COMMON + '.',
    'S663': 'The conduction through the spherical layer holds at every thickness of the problem, the outer surface of the lagging being at the room temperature at every one of them, so that no critical radius arises; ' + _NO_K_COMMON + '.',
    'S664': 'The balance of absorbed light and net thermal radiation holds at every distance of the problem; ' + _NO_K_COMMON + '.',
    'S665': 'The engine runs as an engine at every temperature of the hot bath of the problem because the hot bath is warmer than the cold bath at every one of them; below the temperature of the cold bath the same device would be a refrigerator and the heat taken in from the hot bath would not be the same quantity, so no K quantity is offered; the conductances and the temperature of the cold bath are not changed by any R, C or K sentence.',
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    'S661': (('how much heat does the gas take in', 'heat does the gas take in'), ('Q', 'heat', 'q_in')),
    'S662': (('how much heat must the freezer remove', 'heat must the freezer remove'), ('Q', 'heat', 'q_removed')),
    'S663': (('what electric power must the heater supply', 'electric power'), ('P', 'power', 'heater_power')),
    'S664': (('what temperature does the disc reach', 'temperature does the disc reach'), ('T', 'temperature', 't_disc')),
    'S665': (('how much heat does the engine take in', 'heat does the engine take in'), ('Qh', 'heat', 'q_hot')),
}
