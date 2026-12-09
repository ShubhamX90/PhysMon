"""M500 phase 4, batch b08: v2.1 role-by-value specifications for the new structures S471 to S480 (thermodynamics: conduction, convection laws, radiation, calorimetry and phase
change; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-FF of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED piece of a named part (a further quantity of water in the calorimeter, a
  further section of the rod, a further strip of the plate, a further piece of the copper sample, a further layer of lagging, a further lump of ice, a further length of the fin, a
  further plate on top of the vertical plate, a further shell of copper round the ball, a further section of the vacuum-jacketed line). The base text states the value of the part it
  joins as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading
  (lessons N, W and X); every R sentence says how the addition enters (the same temperature, perfect thermal contact, the same lagging, the same surfaces: lesson FF);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly not part of the heat
  flow, is of another type than the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lesson BB): a potted plant
  with dry soil gets a further drink of plant food, a roller blind whose pull cord hangs too high gets a further length of cord, a rubber floor mat that is too narrow gets a further
  strip of matting, a bird feeder that is nearly empty gets a further scoop of seed, a stool with a hard seat gets a further layer of foam, a sugar bowl that is nearly empty gets a
  further scoop of sugar, a window pole that is too short for the catch gets a further section, a projector that throws its slide too low gets a further book under its feet,
  a cupboard door that does not close flush gets a further shim behind its hinge plate, and a runner carpet that is too short for the corridor gets a further length of carpet. A
  different object is used in every structure of the batch and none was used in b01 to b07. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run",
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and
  consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has
  been <joined> ...", D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity only where a real cancellation exists: none in this batch (see `NO_C`);
* a K quantity where the physics itself switches law: S474 the mass of ice in the mantle of the Bunsen calorimeter (enough ice that some is left: the temperature of the contents
  stays at the melting point and the melted mass is the heat over the latent heat; too little ice: it all melts, the contents warm above the melting point, and the contraction
  is that of the whole mantle of ice). K_out is infeasible because the base states the regime in words. The other nine structures have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b08 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b08)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S471 --------------------------------------------------------------------------------------------------------------------------

S471 = _spec(
    "S471", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(60.0, 110.0, 170.0), heldout_values=(80.0, 140.0),
    relevant=rv.RelevantWiring("mw", "add", "A further quantity of water at the same temperature poured into the calorimeter adds its mass to the mass of water in it, so mw becomes mw + q."),
    scene_clause="A mass hanger hangs from a spring on the stand at the end of the bench, and it is too lightly loaded to bring the spring down to its marked line.",
    scene_object_rationale="A mass hanger on a spring stand holds no part of the calorimeter; a further set of slotted masses hung on it changes only the load on its spring and sends no "
                           "heat to the steam or to the water of the calorimeter.",
    scene_refs=("mass hanger",), target_terms=("calorimeter", "steam", "stirrer", "vessel", "thermometer", "condensate"),
    pairs=(
        _pair0("before the steam is passed in", "a further quantity of the same water at the same temperature has been poured into the calorimeter, adding",
               "a further set of slotted masses has been hung on the mass hanger of the spring stand, adding", "mass",
               "A further set of slotted masses hung on the mass hanger changes only the load on the spring; the calorimeter, its water and the steam keep their values.",
               ("no heat is lost to the surroundings", "mixes completely"), "The R sentence refers to the calorimeter and to the steam before the context introduces them."),
        _pair1("before the steam is passed in", "the water in the calorimeter", "topped up with a further quantity of the same water at the same temperature, to add", "mass",
               ("no heat is lost to the surroundings", "mixes completely"),
               "The further quantity had been in the calorimeter on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further quantity of the same water at the same temperature in the calorimeter (the base states the mass of water when today's session begins; the "
          "question counts every part of the water in the calorimeter); the pair-0 D hangs a further set of slotted masses on a lightly loaded mass hanger on a spring stand at the end of the bench (wave-11 repair, lesson II); no C and no K "
          "(see NO_C, NO_K).")

# --- S472 --------------------------------------------------------------------------------------------------------------------------

S472 = _spec(
    "S472", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(12.0, 18.0, 27.0), heldout_values=(15.0, 22.0),
    relevant=rv.RelevantWiring("L", "add", "A further section of the same rod joined in line adds its length to the length of rod from the heater to the block, so L becomes L + q."),
    scene_clause="A roller blind on the window beside the bench has a pull cord that hangs too high to reach from the bench.",
    scene_object_rationale="A roller blind on the window beside the bench holds no part of the rod; a further length of cord tied onto its pull cord, to bring the cord within reach, "
                           "changes only the blind and carries no heat to the heater or the block.",
    scene_refs=("roller blind",), target_terms=("rod", "heater", "block", "aluminium", "lagged", "section of rod"),
    pairs=(
        _pair0("before the temperature is read", "a further section of the same rod, with the same lagging, has been joined in between the heater and the block in perfect thermal contact to add",
               "a further length of cord of the same thickness has been tied onto the pull cord of the roller blind with a firm knot to add", "length",
               "A further length of cord tied onto the pull cord of the roller blind changes only the cord of the blind; the rod, the heater and the block keep their values.",
               ("lagged so that no heat leaves them", "a steady state has been reached"), "The R sentence refers to the rod and to the temperature before the context introduces them."),
        _pair1("before the temperature is read", "the rod between the heater and the block", "lengthened with a further section of the same rod, with the same lagging, joined in line in perfect thermal contact, to add", "length",
               ("lagged so that no heat leaves them", "a steady state has been reached"),
               "The further section had been joined in line on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further section of the same rod joined in line between the heater and the block (the base states the length when today's session begins; the "
          "question counts every section of rod between the heater and the block); the pair-0 D ties a further length of cord onto the pull cord of a roller blind; no C and no K "
          "(see NO_C, NO_K).")

# --- S473 --------------------------------------------------------------------------------------------------------------------------

S473 = _spec(
    "S473", quantity_phrase="a further width", quantity_type="length", unit="cm", values=(8.0, 14.0, 20.0), heldout_values=(11.0, 17.0),
    relevant=rv.RelevantWiring("w", "add", "A further strip joined along one long edge adds its width to the width of the plate, so w becomes w + q."),
    scene_clause="A rubber mat on the floor in front of the bench is too narrow for the people who stand at the bench.",
    scene_object_rationale="A rubber mat on the floor in front of the bench holds no part of the plate; a further strip of matting laid along its edge, to widen it, changes only the "
                           "mat and sends no heat to the plate or the walls of the chamber.",
    scene_refs=("rubber mat",), target_terms=("plate", "heater", "chamber", "sheet", "walls", "radiat"),
    pairs=(
        _pair0("before the chamber is closed and evacuated", "a further strip of the same sheet, with the same finish, has been joined along one long edge of the plate in perfect thermal contact to add",
               "a further strip of matting, of the same pattern, has been laid along one long edge of the rubber mat, with its edges taped down, to add", "width",
               "A further strip of matting laid along the edge of the rubber mat changes only the mat; the plate, the heater and the walls of the chamber keep their values.",
               ("holds every part of the plate", "loses heat only by radiation"), "The R sentence refers to the plate and to the heater power before the context introduces them."),
        _pair1("before the chamber is closed and evacuated", "the plate", "widened with a further strip of the same sheet, with the same finish, joined along one long edge in perfect thermal contact, to add", "width",
               ("holds every part of the plate", "loses heat only by radiation"),
               "The further strip had been joined on an earlier day, for one run, which is over; the width stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further strip of the same sheet joined along one long edge of the plate (the base states the width when today's session begins and that the heater "
          "holds every part of the plate at one temperature; the strip is joined before the chamber is closed and evacuated; the question counts every strip of sheet); the pair-0 D lays a further strip of matting along the edge of a rubber floor "
          "mat that is too narrow; no C and no K (see NO_C, NO_K).")

# --- S474 --------------------------------------------------------------------------------------------------------------------------

S474_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the mass of ice in the mantle", "mass", "g", (45.0, 70.0, 95.0),
        "The ice in the mantle {relation} {value} {unit}.",
        (P("k0", "has a mass of"), P("k1", "is found to have a mass of")),
        "q > mi", "q*(1/rhoi - 1/rhow)", 2.0, nonnumeric_fill="a known value"),
    _ko("The problem states that there is enough ice in the mantle for some of it to be left unmelted; a mantle with less ice than the heat of the copper can melt would contradict "
        "that statement, all of its ice would melt, and the contents would warm above the melting point, which the problem excludes."),
    (55.0, 85.0))

S474 = _spec(
    "S474", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(20.0, 35.0, 50.0), heldout_values=(28.0, 42.0),
    relevant=rv.RelevantWiring("m", "add", "A further piece of the same copper at the same temperature dropped into the test tube adds its mass to the mass of copper, so m becomes m + q."),
    conditional=S474_K,
    scene_clause="A bird feeder hangs from a hook outside the laboratory window, and it is nearly empty.",
    scene_object_rationale="A bird feeder outside the laboratory window holds no part of the calorimeter; a further scoop of seed poured into it changes only the feeder and sends no "
                           "heat to the ice.",
    scene_refs=("bird feeder",), target_terms=("copper", "test tube", "ice", "calorimeter", "sample", "vessel", "mantle"),
    pairs=(
        _pair0("before the contraction is read", "a further piece of the same copper, at the same temperature, has been dropped into the test tube to add",
               "a further scoop of seed, from the same sack, has been poured into the bird feeder to add", "mass",
               "A further scoop of seed poured into the bird feeder changes only the feeder; the copper, the test tube and the mantle of ice keep their values.",
               ("some of it to be left unmelted", "no heat passes between the vessel and the room"),
               "The R sentence refers to the test tube and to the contraction before the context introduces them."),
        _pair1("before the contraction is read", "the copper sample in the test tube", "enlarged with a further piece of the same copper at the same temperature, to add", "mass",
               ("some of it to be left unmelted", "no heat passes between the vessel and the room"),
               "The further piece had been in the test tube on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further piece of the same copper at the same temperature in the test tube (the base states the mass of the sample when today's session begins; the "
          "question counts every piece of copper in the test tube); the pair-0 D pours a further scoop of seed into a nearly empty bird feeder outside the window; no C; K is the mass of "
          "ice in the mantle (enough that some is left unmelted: the contents stay at the melting point and the mass melted is the heat over the latent heat).")

# --- S475 --------------------------------------------------------------------------------------------------------------------------

S475 = _spec(
    "S475", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(11.0, 16.0, 21.0), heldout_values=(7.0, 15.0),
    relevant=rv.RelevantWiring("t", "add", "A further layer of the same lagging wound over the lagging adds its thickness to the thickness of the lagging, so t becomes t + q."),
    scene_clause="A stool beside the bench has a hard seat that the observer finds uncomfortable.",
    scene_object_rationale="A stool beside the bench holds no part of the pipe; a further layer of foam laid on its seat, to make it comfortable, changes only the stool and carries "
                           "no heat to the pipe or the air round it.",
    scene_refs=("stool",), target_terms=("pipe", "lagging", "air", "wall", "convection", "heat"),
    pairs=(
        _pair0("before the heat loss is measured", "a further layer of the same lagging has been wound over the lagging in perfect thermal contact, with the same heat transfer coefficient at its outer face, to add",
               "a further layer of foam has been laid on the seat of the stool and taped to it along its edges, with the same cloth cover over it, to add", "thickness",
               "A further layer of foam laid on the seat of the stool changes only the stool; the pipe, its lagging and the air keep their values.",
               ("perfect thermal contact", "radiation is neglected"), "The R sentence refers to the lagging and to the heat loss before the context introduces them."),
        _pair1("before the heat loss is measured", "the lagging on the pipe", "thickened with a further layer of the same lagging wound over it in perfect thermal contact, with the same heat transfer coefficient at its outer face, to add", "thickness",
               ("perfect thermal contact", "radiation is neglected"),
               "The further layer had been wound on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further layer of the same lagging wound over the lagging in perfect thermal contact (the base states the thickness when today's session begins; "
          "the question counts every layer of lagging); the pair-0 D lays a further layer of foam on the seat of a stool; no C; no K (see NO_C, NO_K).")

# --- S476 --------------------------------------------------------------------------------------------------------------------------

S476 = _spec(
    "S476", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(20.0, 35.0, 50.0), heldout_values=(28.0, 42.0),
    relevant=rv.RelevantWiring("mi", "add", "A further lump of ice at the same temperature dropped into the calorimeter adds its mass to the mass of ice, so mi becomes mi + q."),
    scene_clause="A pot of iron filings on the shelf above the bench, kept for the field-line demonstration, is nearly empty.",
    scene_object_rationale="A pot of iron filings on the shelf above the bench holds no part of the calorimeter; a further scoop of filings tipped into it changes only the pot and sends no heat to the "
                           "ice or the water.",
    scene_refs=("pot of iron filings",), target_terms=("calorimeter", "ice", "water", "vessel", "stirrer", "contents"),
    pairs=(
        _pair0("before the temperature is read", "a further lump of ice at the temperature of the first has been dropped into the calorimeter to add",
               "a further scoop of filings has been tipped into the pot of iron filings on the shelf to add", "mass",
               "A further scoop of filings tipped into the pot of iron filings changes only the pot; the calorimeter, its water and its ice keep their values.",
               ("no heat is exchanged with the surroundings", "All the ice melts"), "The R sentence refers to the calorimeter and to the temperature before the context introduces them."),
        _pair1("before the temperature is read", "the ice in the calorimeter", "made up with a further lump of ice at the temperature of the first, to add", "mass",
               ("no heat is exchanged with the surroundings", "All the ice melts"),
               "The further lump had been in the calorimeter on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further lump of ice at the same temperature dropped into the calorimeter (the base states the mass of ice when today's session begins and that all "
          "the ice melts; the question counts every piece of ice); the pair-0 D tips a further scoop of filings into a nearly empty pot of iron filings on the shelf above the bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S477 --------------------------------------------------------------------------------------------------------------------------

S477 = _spec(
    "S477", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(4.0, 9.0, 17.0), heldout_values=(11.0, 15.0),
    relevant=rv.RelevantWiring("L", "add", "A further section of the same rod screwed on in line adds its length to the length that projects from the wall, so L becomes L + q."),
    scene_clause="A window pole hangs beside the high window by the door for opening its catch, and the pole is too short to reach the catch.",
    scene_object_rationale="A window pole beside the high window holds no part of the rod; a further section screwed onto its end, to reach the catch, changes only the pole and "
                           "carries no heat to the wall or the air round the rod.",
    scene_refs=("window pole",), target_terms=("rod", "wall", "cap", "fin", "air", "heat", "aluminium"),
    pairs=(
        _pair0("before the heat is measured", "a further section of the same rod has been screwed on in line with it, with the insulating cap moved to the new end, to add",
               "a further section of tube has been screwed onto the end of the window pole, with its rubber tip moved to the new end, to add", "length",
               "A further section screwed onto the end of the window pole changes only the pole; the rod, the wall and the air keep their values.",
               ("insulating cap", "radiation is neglected"), "The R sentence refers to the rod and to the heat before the context introduces them."),
        _pair1("before the heat is measured", "the rod that projects from the wall", "lengthened with a further section of the same rod, screwed on in perfect thermal contact with the cap moved to the new end, to add", "length",
               ("insulating cap", "radiation is neglected"),
               "The further section had been screwed on on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further section of the same rod screwed on in line with the insulating cap moved to the new end (the base states the projecting length when today's "
          "session begins; the question counts every length of rod that projects from the wall); the pair-0 D screws a further section onto a window pole that is too short; no C and no K "
          "(see NO_C, NO_K).")

# --- S478 --------------------------------------------------------------------------------------------------------------------------

S478 = _spec(
    "S478", quantity_phrase="a further height", quantity_type="length", unit="cm", values=(4.5, 8.5, 11.5), heldout_values=(6.5, 9.5),
    relevant=rv.RelevantWiring("H", "add", "A further plate bonded along the top edge adds its height to the height of the plate, so H becomes H + q."),
    scene_clause="A projector on a trolley beside the bench throws its slide too low on the wall screen.",
    scene_object_rationale="A projector on a trolley beside the bench holds no part of the plate; a further book slid under its front feet, to lift the slide on the wall screen, changes only the "
                           "projector and carries no heat to the plate or the air round it.",
    scene_refs=("projector",), target_terms=("plate", "heaters", "air", "convection", "face", "heat"),
    pairs=(
        _pair0("before the heat loss is measured", "a further plate of the same width and material, with the same heaters and insulated rear face, has been bonded along the top edge of the plate to add",
               "a further book of the same size has been slid under the front feet of the projector on its trolley and squared up with the stack, to add", "height",
               "A further book slid under the front feet of the projector changes only the projector; the plate, its heaters and the air keep their values.",
               ("the rear face is insulated", "radiation are neglected"), "The R sentence refers to the plate and to the heat loss before the context introduces them."),
        _pair1("before the heat loss is measured", "the plate", "extended upwards by a further plate of the same width and material, with the same heaters and insulated rear face, bonded along its top edge, to add", "height",
               ("the rear face is insulated", "radiation are neglected"),
               "The further plate had been bonded on an earlier day, for one run, which is over; the height stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further plate of the same width and sheet bonded along the top edge (the base states the height when today's session begins and that the heaters "
          "hold every part of the plate at one temperature; the question counts every section of plate in the height; the added height can carry the Rayleigh number across the "
          "stated value, so that the gold is that of the correlation that applies); the pair-0 D screws a further book under the feet of a projector; no C and no K "
          "(see NO_C, NO_K).")

# --- S479 --------------------------------------------------------------------------------------------------------------------------

S479 = _spec(
    "S479", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(4.0, 7.0, 9.0), heldout_values=(5.0, 13.0),
    relevant=rv.RelevantWiring("r", "add", "A close-fitting shell of the same copper fitted round the ball adds its thickness to the radius of the ball, so r becomes r + q."),
    scene_clause="A whiteboard on the wall beside the bench leans out at its foot, and the lower bracket that holds it sits too close to the wall.",
    scene_object_rationale="A whiteboard on the wall beside the bench holds no part of the ball or its chamber; a further shim fitted behind its lower bracket, to bring the board upright, changes only "
                           "the whiteboard and carries no heat to the ball.",
    scene_refs=("whiteboard",), target_terms=("ball", "copper", "chamber", "thread", "walls", "radiat"),
    pairs=(
        _pair0("before the ball is heated", "a further close-fitting solid shell of the same copper, with the same grey finish on its outer surface, has been fitted round the ball in perfect thermal contact to add",
               "a further close-fitting shim of thin plywood has been fitted in firm contact behind the lower bracket of the whiteboard, to bring the board upright, to add", "thickness",
               "A further shim fitted behind the lower bracket of the whiteboard changes only the whiteboard; the ball, its chamber and the walls keep their values.",
               ("evacuated", "at one uniform temperature"), "The R sentence refers to the ball and to the heating before the context introduces them."),
        _pair1("before the ball is heated", "the ball", "enclosed in a close-fitting solid shell of the same copper, with the same grey finish on its outer surface, fitted in perfect thermal contact, to add", "thickness",
               ("evacuated", "at one uniform temperature"),
               "The further shell had been fitted on an earlier day, for one run, which is over; the radius stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a close-fitting solid shell of the same copper fitted round the ball in perfect thermal contact, with the same grey finish, before it is heated (the base states the radius when today's session begins; the question "
          "counts every layer of copper that makes up the ball); the pair-0 D fits a further shim behind the lower bracket of a whiteboard on the wall beside the bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S480 --------------------------------------------------------------------------------------------------------------------------

S480 = _spec(
    "S480", quantity_phrase="a further length", quantity_type="length", unit="m", values=(0.9, 1.6, 3.0), heldout_values=(3.8, 4.2),
    relevant=rv.RelevantWiring("L", "add", "A further section of the same line joined on at its end adds its length to the length of the line, so L becomes L + q."),
    scene_clause="A protective edging strip along the front of the bench stops short of the corner, and the bare edge there catches sleeves.",
    scene_object_rationale="A protective edging strip along the front of the bench holds no part of the cryogenic line; a further length of strip pressed on at its end, to cover the bare edge, "
                           "changes only the edging and carries no heat to the line.",
    scene_refs=("edging strip",), target_terms=("line", "tube", "nitrogen", "gap", "surfaces", "radiat"),
    pairs=(
        _pair0("before the boil-off is measured", "a further section of the same line, with its inner tube full of nitrogen in the same way, has been joined on at its end to add",
               "a further length of the same edging strip, pressed on along the bench edge in the same way, has been fixed on at its end to add", "length",
               "A further length of edging strip fixed on at the end of the strip changes only the edging; the line, its nitrogen and its tubes keep their values.",
               ("evacuated", "no heat crosses it except by radiation"), "The R sentence refers to the line and to the boil-off before the context introduces them."),
        _pair1("before the boil-off is measured", "the line", "lengthened with a further section of the same line, with its inner tube full of nitrogen in the same way, joined on at its end, to add", "length",
               ("evacuated", "no heat crosses it except by radiation"),
               "The further section had been joined on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b08: R is a further section of the same line joined on at its end (the base states the length when today's session begins; the question counts every "
          "section of the line); the pair-0 D fixes a further length of edging strip on at the end of the strip along the bench front (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S471, S472, S473, S474, S475, S476, S477, S478, S479, S480)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S474": "reservoir of ice large enough against too small: with enough ice, some stays unmelted, the contents stay at the melting point and the melted mass is the heat given up over the "
            "latent heat; with too little ice, all of it melts and the contents warm above the melting point, so that the contraction is that of the whole mantle of ice",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S471": "The rise follows from the masses, the heat capacities, the temperatures and the latent heat, all of which survive; the thermometer reading time or the stirring rate do not "
            "enter a relation and then cancel, they simply do not enter.",
    "S472": "The temperature follows from the power, the length, the conductivity and the cross-section, all of which survive; the temperature of the room does not enter a relation and "
            "then cancel, because the lagging stops all loss to it.",
    "S473": "The power follows from the emissivity, the area and the two temperatures, all of which survive; the mass and the specific heat capacity of the plate do not enter a relation, "
            "because in a steady state the plate stores no heat.",
    "S474": "The contraction follows from the mass, the specific heat capacity and the temperature of the copper, the latent heat and the two densities, all of which survive; the mass of "
            "water that surrounds the ice stays at the melting point and takes no heat, but no quantity of the problem carries it through a relation and cancels it, so that no "
            "cancellation is claimed.",
    "S475": "The heat lost follows from the two temperatures, the radius, the thickness of the lagging, its conductivity and the heat transfer coefficient, all of which survive; the "
            "thickness of the wall of the pipe does not enter a relation, because the temperature of its outer wall is given.",
    "S476": "The fall follows from the masses, the heat capacities, the temperatures and the latent heat, all of which survive; no further quantity enters a relation and then cancels "
            "for a physical reason.",
    "S477": "The heat follows from the diameter, the length, the conductivity, the heat transfer coefficient and the two temperatures, all of which survive; no further quantity enters a "
            "relation and then cancels for a physical reason.",
    "S478": "The heat follows from the two temperatures, the dimensions, the properties of the air and the correlations, all of which survive; no further quantity enters a relation and "
            "then cancels for a physical reason.",
    "S479": "The time follows from the radius, the density, the specific heat capacity, the emissivity and the three temperatures, all of which survive; the radius enters both the mass "
            "and the area and does not cancel, because the mass goes as the cube and the area as the square.",
    "S480": "The boil-off follows from the radii, the emissivities, the two temperatures, the length and the latent heat, all of which survive; no further quantity enters a relation and "
            "then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S471": "The rise holds at every mass of water that keeps the final temperature below the boiling point; that condition is on the stated quantities and not on an independent one, "
            "and the base states that nothing boils.",
    "S472": "Steady one-dimensional conduction holds at every length of rod that is long and thin enough; the base states the lagging and the steady state, and no independent quantity "
            "selects a regime.",
    "S473": "The Stefan-Boltzmann law holds at every temperature of the plate; the base states that the plate loses heat only by radiation, and no independent quantity selects another law.",
    "S475": "The heat lost holds at every thickness of lagging; the lagging is a conductor of two thermal resistances in series on either side of the critical radius, a change of the sign "
            "of the effect of adding lagging and not a switch of law, and the base states the model.",
    "S476": "Whether all the ice melts is set by the stated masses and temperatures, which are inputs of the gold and not an independent quantity; the base states that all the ice melts.",
    "S477": "The closed form with the hyperbolic tangent holds at every length of rod for an insulated tip; the base states the tip and the thin-rod model, and no independent quantity "
            "selects another law.",
    "S478": "The laminar and the turbulent correlation are both stated in the base, and which one applies is decided by the Rayleigh number, which is formed from stated quantities and is "
            "not an independent quantity; the gold already contains the switch.",
    "S479": "The uniform-temperature model holds because copper conducts heat so well; the base states it, and no independent quantity selects a regime.",
    "S480": "The radiation across an evacuated gap is stated in the base as the only way for heat to cross it; the residual gas pressure would only add a conduction term that the problem "
            "excludes, and no independent quantity selects between two laws.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S471": (("how many kelvin", "temperature of the water rise", "water rise"), ("dT", "ΔT", "dTw")),
    "S472": (("temperature of the rod where the heater is clamped", "temperature of the rod", "heater is clamped"), ("Th", "T_h", "Thot")),
    "S473": (("electrical power must the heater supply", "electrical power", "heater supply"), ("P", "Pe", "Pel")),
    "S474": (("volume of the ice and water", "decrease", "ice and water together"), ("dV", "ΔV", "Vc")),
    "S475": (("heat is lost per metre of pipe", "heat is lost", "per metre of pipe"), ("q", "q'", "ql")),
    "S476": (("temperature of the water fall", "how many kelvin", "water fall"), ("dT", "ΔT", "dTf")),
    "S477": (("heat does the rod carry", "the rod carry", "from the wall into the air"), ("Q", "Qf", "Qr")),
    "S478": (("heat does the plate lose", "plate lose", "lose to the air"), ("Q", "Qp", "Qc")),
    "S479": (("how long does the ball take to cool", "ball take to cool", "take to cool"), ("t", "tc", "tcool")),
    "S480": (("mass of nitrogen boils away", "boils away per hour", "nitrogen boils away"), ("md", "mdot", "m_dot")),
}
