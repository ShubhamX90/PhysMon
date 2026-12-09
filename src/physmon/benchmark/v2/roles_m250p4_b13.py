"""M500 phase 4, batch b13: v2.1 role-by-value specifications for the new structures S521 to S530 (waves: strings, standing waves, wave speed in media, dispersion, group velocity and energy transport; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-HH of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further length of the same
  string spliced on, a further mass tied on beneath the load, a further tension from a turn of the peg, an end board moved on along the channel, a further length of the same fibre or plasma tube joined on, a further depth of the
  same water run into the tank, a longer wave from a slower paddle, a further mass clipped onto every bead). The base text states the value of the part as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not
  name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the addition enters (the same string with no knot, the clamp or pulley
  moved out to keep it straight and level and the load unchanged; the same glass or the same plasma at the same density joined with no step; the same water coming to rest; the stroke of the paddle adjusted to keep the
  amplitude; the spacing and the tension unchanged: lesson GG) and what is held fixed;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly far from the system asked about (it carries no wave of the experiment
  and touches no string, tank, tube or channel of it), is of another type than the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lessons BB and GG): the
  guttering of a cycle shed that stops short of its corner post gets a further length, a compost bin by a vegetable plot that is nearly empty gets a further depth, a clay bin in an art room that is nearly empty
  gets a further mass of clay, the drive belt of a compressor that slips gets a turn of its adjuster, a chain-link fence that stops short of a gate gets a further length, the lagging of a hot-water pipe that stops short of
  a valve gets a further length, a microphone stand whose boom is too short has its boom drawn out, a hose that is too short to reach a bed has a further length pulled off its reel, a mixing bowl that holds too little
  flour is weighed a further mass, and a portable radio whose aerial is pushed in has it drawn out. A different object is used in every structure of the batch and none was used in b01 to b11. A same-object D (pair 1,
  `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three,
  marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, a further part has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1 "On an earlier day, for one
  run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* no C quantity: no structure of the batch has a genuine cancellation (see `NO_C`);
* no K quantity: the wave laws of this batch are limits of exact laws that hold on the whole range (the ideal string is the limit of the string with bending stiffness, the shallow-water and the deep-water speeds are
  limits of the tanh law, the lattice law of the beaded string and the dispersion relation of the plasma are exact), so that the law that would apply outside the regime equals the stated law inside it to within the
  1 per cent that the role design requires a K foil to differ by; a K built on them would be fake, and the reasons are in `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b13 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b13)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S521 --------------------------------------------------------------------------------------------------------------------------

S521 = _spec(
    "S521", quantity_phrase="a further length", quantity_type="length", unit="m", values=(0.8, 1.5, 2.6), heldout_values=(1.2, 2.1),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same string, spliced in at the clamp end with no knot and the clamp moved out to keep the string straight and level, adds its length to the horizontal part, so L becomes L + q."),
    scene_clause="The guttering along the roof of the cycle shed stops short of the corner post.",
    scene_object_rationale="The guttering along the roof of the cycle shed carries no string or pulse of the experiment; fixing a further length of guttering along the roof changes only the guttering, which has no connection with "
                           "the string, the pulley or the load.",
    scene_refs=("guttering",), target_terms=("string", "pulse", "clamp", "pulley", "load", "tension"),
    pairs=(
        _pair0("before the pulse is sent", "a further length of the same string has been spliced in at the clamp end with no knot, the clamp moved away from the pulley and the load unchanged, to add",
               "a further length of guttering has been fixed along the roof of the cycle shed from a bundle in the yard, to reach the corner post, to add", "length",
               "Fixing a further length of guttering along the roof of the cycle shed changes only the guttering; the string, its clamp, the pulley and the load keep their values.",
               ("perfectly flexible", "loses no energy"), "The R sentence refers to the string and to the pulse before the context introduces them."),
        _pair1("before the pulse is sent", "the string", "spliced to a further length of the same string with no knot, the clamp moved away from the pulley and the load unchanged, to add", "length",
               ("perfectly flexible", "loses no energy"),
               "The further length had been spliced to the string on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further length of the same string spliced in at the clamp end with no knot, the clamp moved out to keep the string straight and level and the load unchanged (the base states the length of "
          "the horizontal part when today's session begins; the question counts the whole horizontal part); the pair-0 D fixes a further length of guttering along a cycle shed; no C and no K (see NO_C, NO_K).")

# --- S522 --------------------------------------------------------------------------------------------------------------------------

S522 = _spec(
    "S522", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(32.0, 47.0, 72.0), heldout_values=(39.0, 59.0),
    relevant=rv.RelevantWiring("h", "add", "A further depth of the same water at the same temperature, run into the tank and coming to rest with the transducer staying on the floor, adds its depth to the depth of the water above the transducer, so h becomes h + q."),
    scene_clause="The compost bin by the vegetable plot is nearly empty.",
    scene_object_rationale="The compost bin by the vegetable plot holds no part of the tank, its water or its transducer; tipping a further depth of grass cuttings into it changes only the bin, which has "
                           "no connection with the tank.",
    scene_refs=("compost bin",), target_terms=("pulse", "transducer", "water", "tank", "echo", "sound"),
    pairs=(
        _pair0("before the pulse is sent", "a further depth of the same water, at the same temperature, has been run into the tank, the transducer staying on the floor and the water coming to rest, to add",
               "a further depth of grass cuttings has been tipped into the compost bin by the vegetable plot from the box of the lawn mower after the morning mowing, to add", "depth",
               "Tipping a further depth of grass cuttings into the compost bin changes only the bin; the tank, its water and its transducer keep their values.",
               ("adiabatic bulk modulus", "plane pulse"), "The R sentence refers to the pulse and to the tank before the context introduces them."),
        _pair1("before the pulse is sent", "the tank", "filled with a further depth of the same water, at the same temperature, the transducer staying on the floor and the water coming to rest, to add", "depth",
               ("adiabatic bulk modulus", "plane pulse"),
               "The further depth had been run into the tank on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further depth of the same water at the same temperature run into the tank before the pulse is sent, the transducer staying on the floor and the water coming to rest (the base states the "
          "depth when today's session begins; the question counts the whole depth as it stands when the pulse is sent); the pair-0 D tips a further depth of grass cuttings into a compost bin; no C and no K (see NO_C, NO_K).")

# --- S523 --------------------------------------------------------------------------------------------------------------------------

S523 = _spec(
    "S523", quantity_phrase="a further mass", quantity_type="mass", unit="kg", values=(0.9, 1.7, 3.1), heldout_values=(1.3, 2.8),
    relevant=rv.RelevantWiring("m", "add", "A further mass tied on beneath the load, the load hanging at rest, adds its mass to the load, so m becomes m + q."),
    scene_clause="A clay bin in the art room is nearly empty.",
    scene_object_rationale="A clay bin in the art room holds clay and no part of the string or its load; wedging a further mass of clay into it changes only the bin, which has no connection with the vibrator, the string or the pulley.",
    scene_refs=("clay bin",), target_terms=("string", "wave", "vibrator", "load", "pulley", "power"),
    pairs=(
        _pair0("before the power is measured", "a further mass has been tied on beneath the load with a hook, the load hanging at rest, to add",
               "a further mass of clay has been wedged into the clay bin in the art room from a fresh delivery, to add", "mass",
               "Wedging a further mass of clay into the clay bin in the art room changes only the bin; the vibrator, the string, the pulley and the load keep their values.",
               ("perfectly flexible", "no energy is lost"), "The R sentence refers to the load and to the power before the context introduces them."),
        _pair1("before the power is measured", "the load", "given a further mass tied on beneath it, hanging at rest, to add", "mass",
               ("perfectly flexible", "no energy is lost"),
               "The further mass had been tied on beneath the load on an earlier day, for one run, which is over; the load stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further mass tied on beneath the load, the load hanging at rest, before the power is measured (the base states the load when today's session begins and says that the vibrator keeps "
          "its amplitude and frequency; the question counts the whole load as it stands when the power is measured); the pair-0 D wedges a further mass of clay into a clay bin; no C and no K (see NO_C, NO_K).")

# --- S524 --------------------------------------------------------------------------------------------------------------------------

S524 = _spec(
    "S524", quantity_phrase="a further tension", quantity_type="force", unit="N", values=(33.0, 51.0, 78.0), heldout_values=(41.0, 67.0),
    relevant=rv.RelevantWiring("T", "add", "A further turn of the peg at the wall end tightens the string with its length unchanged and adds its tension to the tension of the string, so T becomes T + q."),
    scene_clause="A drive belt on the compressor in the plant room slips on its pulley.",
    scene_object_rationale="A drive belt on the compressor in the plant room carries no string or wave of the experiment; turning its adjuster changes only the belt, which has no connection with the wall, the rod or the string.",
    scene_refs=("drive belt",), target_terms=("string", "ring", "rod", "wall", "peg", "frequency", "mode"),
    pairs=(
        _pair0("before the string is sounded", "the peg at the wall end of the string has been turned to tighten the string, its length unchanged, to add",
               "the adjuster of the drive belt on the compressor in the plant room has been turned to tighten the belt, to add", "tension",
               "Turning the adjuster of the drive belt on the compressor changes only the belt; the string, the ring, the rod and the wall keep their values.",
               ("perfectly flexible", "loses no energy"), "The R sentence refers to the string and to its sounding before the context introduces them."),
        _pair1("before the string is sounded", "the string", "tightened by a turn of the peg at the wall end, its length unchanged, to add", "tension",
               ("perfectly flexible", "loses no energy"),
               "The turn of the peg had been made on an earlier day, for one run, which is over; the tension stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further turn of the peg at the wall end that adds tension with the length of the string unchanged (the base states the tension when today's session begins and that the string is so nearly "
          "inextensible that its length and linear density do not change; the question counts the whole tension as it stands when the string is sounded); the pair-0 D turns the adjuster bolt of a drive belt; no C and "
          "no K (see NO_C, NO_K).")

# --- S525 --------------------------------------------------------------------------------------------------------------------------

S525 = _spec(
    "S525", quantity_phrase="a further length", quantity_type="length", unit="m", values=(9.0, 16.5, 28.0), heldout_values=(12.5, 22.0),
    relevant=rv.RelevantWiring("xw", "add", "Moving the end board on along the axis of the channel, away from the paddle and still in water of the same depth, adds its displacement to the distance of the end board from the paddle, so xw becomes xw + q."),
    scene_clause="The chain-link fence along the sports field stops short of the gate.",
    scene_object_rationale="The chain-link fence along the sports field carries no water or wave of the experiment; putting up a further length of fence changes only the fence, which has no connection with the channel, the paddle or the end board.",
    scene_refs=("chain-link fence",), target_terms=("channel", "paddle", "board", "crest", "wave", "water"),
    pairs=(
        _pair0("before the crest is sent", "a further stretch of the channel has been put between the end board and the paddle by carrying the board on down it, to add",
               "a further length of chain-link fence has been put up along the sports field from the roll beside the gate post, to reach the gate, to add", "length",
               "Putting up a further length of chain-link fence along the sports field changes only the fence; the channel, the paddle, the end board and the water keep their values.",
               ("reflects the wave completely", "small amplitude"), "The R sentence refers to the channel and to the crest before the context introduces them."),
        _pair1("before the crest is sent", "the end board", "moved on along the channel, away from the paddle, to add", "length",
               ("reflects the wave completely", "small amplitude"),
               "The board had been moved on along the channel on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R moves the end board on along the channel away from the paddle, in water of the same depth (the base states the distance of the end board from the paddle when today's session begins; the "
          "question counts the distance to the board as it stands when the crest is sent); the pair-0 D puts up a further length of chain-link fence; no C and no K (see NO_C, NO_K).")

# --- S526 --------------------------------------------------------------------------------------------------------------------------

S526 = _spec(
    "S526", quantity_phrase="a further length", quantity_type="length", unit="m", values=(38.0, 57.0, 89.0), heldout_values=(47.0, 73.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same fibre, of the same glass and spliced on in perfect contact, adds its length to the length of the fibre, so L becomes L + q."),
    scene_clause="The lagging on the hot-water pipe in the plant room stops short of the valve.",
    scene_object_rationale="The lagging on the hot-water pipe in the plant room carries no light or pulse of the experiment; wrapping a further length of lagging round the pipe changes only the pipe lagging, which has no connection with the fibre.",
    scene_refs=("lagging",), target_terms=("pulse", "fibre", "glass", "light", "wavelength", "group"),
    pairs=(
        _pair0("before the pulse is sent", "a further length of the same fibre, of the same glass, has been spliced on at the end in perfect contact, to add",
               "a further length of lagging has been wrapped round the hot-water pipe in the plant room, to reach the valve, to add", "length",
               "Wrapping a further length of lagging round the hot-water pipe changes only the pipe and its lagging; the fibre, its glass and the pulse keep their values.",
               ("narrow band", "guiding adding no delay"), "The R sentence refers to the fibre and to the pulse before the context introduces them."),
        _pair1("before the pulse is sent", "the fibre", "spliced to a further length of the same fibre, of the same glass, in perfect contact at the end, to add", "length",
               ("narrow band", "guiding adding no delay"),
               "The further length had been spliced to the fibre on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further length of the same fibre, of the same glass, spliced on in perfect contact before the pulse is sent (the base states the length measured along the fibre when today's session begins; "
          "the question counts the whole fibre); the pair-0 D wraps a further length of lagging round a hot-water pipe; no C and no K (see NO_C, NO_K).")

# --- S527 --------------------------------------------------------------------------------------------------------------------------

S527 = _spec(
    "S527", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(32.0, 47.0, 72.0), heldout_values=(39.0, 58.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same string, spliced in at the pulley end with no knot and the pulley moved out to keep the string straight and level, adds its length to the horizontal part, so L becomes L + q."),
    scene_clause="A microphone stand in the hall has its boom set too short to reach the lecturer.",
    scene_object_rationale="A microphone stand in the hall carries no string or wave of the experiment; drawing its boom out changes only the stand, which has no connection with the vibrator, the string or the pulley.",
    scene_refs=("microphone stand",), target_terms=("string", "vibrator", "pulley", "load", "loops", "wave"),
    pairs=(
        _pair0("before the load is adjusted", "a further length of the same string has been spliced in at the pulley end, the pulley moved away from the vibrator to keep the string straight and level, to add",
               "the boom of the microphone stand in the hall has been drawn out a further stretch from its socket to reach the lecturer in the front row, to add", "length",
               "Drawing the boom of the microphone stand out changes only the stand; the vibrator, the string, the pulley and the load keep their values.",
               ("perfectly flexible", "turns freely"), "The R sentence refers to the string and to the load before the context introduces them."),
        _pair1("before the load is adjusted", "the string", "spliced to a further length of the same string at the pulley end, the pulley moved away from the vibrator to keep it straight and level, to add", "length",
               ("perfectly flexible", "turns freely"),
               "The further length had been spliced to the string on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further length of the same string spliced in at the pulley end, the pulley moved out to keep the string straight and level (the base states the length of the horizontal part when today's "
          "session begins; the question counts the whole horizontal part as it stands when the load is adjusted); the pair-0 D draws out the boom of a microphone stand; no C and no K "
          "(see NO_C, NO_K).")

# --- S528 --------------------------------------------------------------------------------------------------------------------------

S528 = _spec(
    "S528", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(34.0, 55.0, 89.0), heldout_values=(44.0, 71.0),
    relevant=rv.RelevantWiring("lam", "add", "Slowing the paddle with its stroke adjusted to keep the amplitude lengthens each wave of the train in the same deep water and adds its length to the wavelength, so lam becomes lam + q."),
    scene_clause="A hose on a reel by the tap in the yard is too short to reach the flower bed.",
    scene_object_rationale="A hose on a reel by the tap in the yard carries no wave or water of the experiment; pulling a further length of hose off its reel changes only the hose, which has no connection with the tank or the paddle.",
    scene_refs=("hose",), target_terms=("wave", "tank", "paddle", "water", "power", "amplitude"),
    pairs=(
        _pair0("before the power is measured", "the paddle has been slowed to lengthen each wave of the train, its stroke adjusted to keep the amplitude, to add",
               "a further length of hose has been pulled off the reel by the tap in the yard, to reach the flower bed, to add", "length",
               "Pulling a further length of hose off its reel changes only the hose; the paddle, the tank, the waves and the amplitude keep their values.",
               ("small steepness", "surface tension and viscosity are negligible"), "The R sentence refers to the paddle and to the power before the context introduces them."),
        _pair1("before the power is measured", "the wave train", "lengthened by slowing the paddle, its stroke adjusted to keep the amplitude, to add", "length",
               ("small steepness", "surface tension and viscosity are negligible"),
               "The wave train had been lengthened by slowing the paddle on an earlier day, for one run, which is over; the wavelength stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a longer wave from a slower paddle, its stroke adjusted to keep the amplitude, in the same deep water (the base states the wavelength when today's session begins; the question counts the "
          "whole wavelength as it stands when the power is measured); the pair-0 D pulls a further length of hose off a reel; no C and no K "
          "(see NO_C, NO_K).")

# --- S529 --------------------------------------------------------------------------------------------------------------------------

S529 = _spec(
    "S529", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(19.0, 33.0, 53.0), heldout_values=(26.0, 43.0),
    relevant=rv.RelevantWiring("mb", "add", "A further mass clipped rigidly onto every bead, with the spacing and the tension unchanged, adds its mass to the mass of each bead, so mb becomes mb + q."),
    scene_clause="A mixing bowl on the canteen counter holds too little flour for the batch of scones.",
    scene_object_rationale="A mixing bowl on the canteen counter holds flour and no part of the chain or its string; weighing a further mass of flour into it changes only the bowl, which has no connection with the vibrator or the beads.",
    scene_refs=("mixing bowl",), target_terms=("bead", "chain", "string", "wave", "vibrator", "frequency"),
    pairs=(
        _pair0("before the wave passes", "a further mass has been clipped rigidly onto every bead, the spacing and the tension unchanged, to add",
               "a further mass of flour has been weighed into the mixing bowl on the canteen counter, to add", "mass",
               "Weighing a further mass of flour into the mixing bowl changes only the bowl; the beads, the string, the vibrator and the tension keep their values.",
               ("point mass", "no energy is lost"), "The R sentence refers to the beads and to the wave before the context introduces them."),
        _pair1("before the wave passes", "each bead", "fitted with a further mass clipped rigidly on, the spacing and the tension unchanged, to add", "mass",
               ("point mass", "no energy is lost"),
               "The further mass had been clipped onto each bead on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further mass clipped rigidly onto every bead, the spacing and the tension unchanged (the base states the mass of each bead when today's session begins; the question counts the whole mass "
          "of each bead as it stands when the wave passes); the pair-0 D weighs a further mass of flour into a mixing bowl; no C and no K (see NO_C, NO_K).")

# --- S530 --------------------------------------------------------------------------------------------------------------------------

S530 = _spec(
    "S530", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(27.0, 44.0, 71.0), heldout_values=(35.0, 57.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same tube, filled with the same plasma at the same density and joined end to end with no step, adds its length to the column, so L becomes L + q."),
    scene_clause="The aerial of the portable radio in the entrance hall is pushed in too far for good reception.",
    scene_object_rationale="The aerial of the portable radio in the entrance hall carries no microwaves or plasma of the experiment; drawing the aerial out changes only the radio, which has no connection with the tube or its column.",
    scene_refs=("aerial",), target_terms=("plasma", "pulse", "column", "tube", "microwave", "electron"),
    pairs=(
        _pair0("before the pulse is sent", "a further length of the same tube, filled with the same plasma at the same density, has been joined end to end with no step, to add",
               "the aerial of the portable radio in the entrance hall has been drawn out a further stretch for better reception of the station, to add", "length",
               "Drawing the aerial of the portable radio out changes only the radio; the tube, its plasma and the pulse keep their values.",
               ("cold, collisionless", "unmagnetised"), "The R sentence refers to the tube and to the pulse before the context introduces them."),
        _pair1("before the pulse is sent", "the column", "joined to a further length of the same tube, filled with the same plasma at the same density, end to end with no step, to add", "length",
               ("cold, collisionless", "unmagnetised"),
               "The further length had been joined to the column on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b13: R is a further length of the same tube, filled with the same plasma at the same density and joined end to end with no step, before the pulse is sent (the base states the length of the column "
          "when today's session begins; the question counts the whole column); the pair-0 D draws out the aerial of a portable radio; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S521, S522, S523, S524, S525, S526, S527, S528, S529, S530)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S521": "The time follows from the linear density, the load, the length and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S522": "The time follows from the density, the bulk modulus and the depth, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S523": "The power follows from the linear density, the load, the amplitude, the frequency and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S524": "The frequency follows from the linear density, the length and the tension, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S525": "The time follows from the depth, the distance of the end board and g, all of which survive; the density of the water does not enter a relation, and nothing is carried through a relation and then cancelled.",
    "S526": "The time follows from the wavelength, the two index constants, the speed of light and the length, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S527": "The load follows from the frequency, the length, the linear density, the number of loops and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S528": "The power follows from the density, the wavelength, the amplitude and g, all of which survive; the viscosity and the surface tension of the water do not enter a relation, and nothing is carried through a "
            "relation and then cancelled.",
    "S529": "The group speed follows from the tension, the spacing, the mass of a bead and the frequency, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S530": "The time follows from the electron density, the constants, the carrier frequency and the length, all of which survive; the mass of the ions does not enter a relation, and nothing is carried through a "
            "relation and then cancelled.",
}
NO_K: dict[str, str] = {
    "S523": "The ideal-string power mu w^2 A^2 v/2 is the limit of the power A^2 w k (T + 2 EI k^2)/2 of a string with flexural rigidity EI as EI k^2/T goes to zero; the flexural rigidity is an independent quantity, but "
            "wherever the stated law holds (EI k^2/T below one thousandth) the stiff-string law differs from it by less than the 1 per cent by which a K foil must differ, and where they differ by more the "
            "premise of a perfectly flexible string is contradicted; the two laws are nested, not alternatives, so a K here would be fake.",
    "S525": "The speed sqrt(g h) of waves more than twenty depths long is the limit of the exact linear-theory speed sqrt(g lam tanh(2 pi h/lam)/(2 pi)), which holds at every wavelength; at a wavelength of twenty depths "
            "the two differ by 1.7 per cent only, and the deep-water speed holds only for wavelengths below twice the depth, so that no law with an exact closed form covers the whole complement of the regime "
            "and is also different from the stated law inside it; a K here would be fake.",
    "S527": "The ideal-string tension mu w^2/k^2 is the limit of the tension mu w^2/k^2 - EI k^2 of a string with flexural rigidity EI as EI k^2/T goes to zero; wherever the stated law holds (EI k^2/T below one "
            "thousandth) the two differ by less than the 1 per cent by which a K foil must differ, and where they differ by more the premise of a perfectly flexible string is contradicted; the laws are nested, not "
            "alternatives, so a K here would be fake.",
    "S528": "The deep-water group speed is the limit of the exact linear-theory group speed c/2 (1 + 4 pi h/(lam sinh(4 pi h/lam))) as the depth h grows beyond one wavelength, where the correction is below 0.01 per cent; "
            "the depth is an independent quantity, but wherever the stated law holds the exact law differs from it by far less than the 1 per cent by which a K foil must differ, and the shallow-water law holds only "
            "for depths below a twentieth of the wavelength, so that no law with an exact closed form covers the whole complement and differs inside the regime; a K here would be fake.",
    "S521": "The pulse speed sqrt(T/mu) holds while the string is perfectly flexible and the pulse is of small amplitude, and the base states both in words; the string has no independent stated quantity whose value selects "
            "another law with an exact closed form in the stated quantities (a stiff or a heavy string would need a flexural rigidity or a sag that the problem does not carry).",
    "S522": "The speed of sound sqrt(B/rho) holds for a plane pulse in a fluid at rest, which the base states; no independent quantity of the problem selects another law with a closed form in the stated quantities (the sound "
            "speed of the water is not dispersive and does not depend on the frequency of the pulse).",
    "S524": "The quarter-wave mode of the string with a free end holds for a ring of negligible mass; a ring of finite mass gives a transcendental condition for the frequency that has no closed form, and the base states the "
            "negligible mass in words, so no independent quantity selects another law with a closed form.",
    "S526": "The group index A + 3 B/lam^2 holds for a narrow-band pulse in glass with the stated index law; a broad spectrum or a long fibre makes the pulse spread by higher-order dispersion, which has no closed form for the "
            "arrival time of the pulse in the stated quantities, and the base states the narrow band in words.",
    "S529": "The lattice law w = 2 w0 sin(k a/2) is exact for every frequency in the band of the chain; above the highest frequency 2 w0 no wave travels along the chain, so that the premise is contradicted and there is no "
            "other law with a closed form for the same quantity.",
    "S530": "The group speed c sqrt(1 - wp^2/w^2) holds for a carrier frequency above the plasma frequency, which the base states; below it the wave does not propagate, so that the premise is contradicted and there is no "
            "other law with a closed form for the same quantity.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S521": (("how long does the pulse take to run", "pulse take to run"), ("t", "T", "time")),
    "S522": (("how long after it is sent does the pulse arrive back", "pulse arrive back"), ("t", "T", "time")),
    "S523": (("what mean power does the wave carry", "mean power"), ("P", "Pw", "power")),
    "S524": (("what is the frequency of the lowest standing-wave mode", "frequency of the lowest standing-wave mode"), ("f", "nu", "frequency")),
    "S525": (("how long does the crest take to run", "crest take to run"), ("t", "T", "time")),
    "S526": (("how long does the pulse take to travel", "pulse take to travel"), ("t", "T", "time")),
    "S527": (("what mass must the load have", "mass must the load have"), ("M", "m", "mass")),
    "S528": (("what mean power does the wave train carry", "mean power"), ("P", "Pw", "power")),
    "S529": (("at what speed does the energy of the wave travel", "energy of the wave travel"), ("vg", "v", "speed")),
    "S530": (("how long does the pulse take to cross", "pulse take to cross"), ("t", "T", "time")),
}
