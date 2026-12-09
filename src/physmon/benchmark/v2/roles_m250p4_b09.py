"""M500 phase 4, batch b09: v2.1 role-by-value specifications for the new structures S481 to S490 (statistical physics: kinetic theory, the Maxwell-Boltzmann distribution, Boltzmann factors, the
mean free path, effusion and diffusion; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-GG of the two-judge review; admission standard
3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further
  mass of the same argon in the vessel, a further length of tether paid out, a further length of capillary or tube joined on, a further empty flask joined to the vessel, a further length of flight
  tube bolted on, a further depth of the pipette tip, a further rise of the temperature of the bath, a further speed of the rotor). The base text states the value of the part as it is WHEN TODAY'S
  SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the
  addition enters (the same gas at the same temperature, the same bore and the same water, a wide open tube so that the gas fills both flasks, the detector moved back to keep the gap, the speed held
  while the gas settles to equilibrium: lesson GG);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly far from the system asked about, is of
  another type than the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lessons BB and GG): a desiccator jar whose silica gel has
  turned pink gets a further quantity of fresh gel, a power cable that falls short of the control hut gets a further length of cable, a mechanical pencil that has run out of lead beyond its tip gets a
  further length of lead wound out, a wall chart that is too short to cover a patch of bare plaster gets a further strip of backing paper, a watering can that is nearly empty gets a further quantity of
  water, a corridor that is cold gets a thermostat turned up, a strip of bench paper that stops short of the end of the bench gets a further length rolled out, an electric kettle that holds too little
  water gets a further quantity of water, the hole of a wooden stand that is too shallow for the rod gets drilled deeper, and a rotary tool that cuts too slowly gets its speed dial turned up. A
  different object is used in every structure of the batch and none was used in b01 to b08. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied
  and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1
  "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity only where a real cancellation exists: none in this batch (see `NO_C`);
* a K quantity where the physics itself switches law: S484 the mean free path of the tracer molecules (ordinary diffusion in a tube that is wide compared with the mean free path; in a tube that is
  narrow compared with it the molecules hit the wall and not each other, and the diffusion coefficient is the Knudsen one, bore times mean speed over three); S485 the mean free path of the helium atoms
  (effusion through a hole that is small compared with the mean free path; with a mean free path that is small compared with the hole the gas leaves as a continuum, the isentropic choked flow of an
  ideal monatomic gas); S486 the total mass of water sealed in the flask (enough water for some liquid to remain: the saturated-vapour pressure holds and the mass of vapour is that of the Boltzmann
  law; too little water: it all evaporates and the mass of vapour is the mass sealed). K_out is infeasible in each case because the base states the regime in words. The other seven structures have no
  K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b09 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b09)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S481 --------------------------------------------------------------------------------------------------------------------------

S481 = _spec(
    "S481", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(0.30, 0.65, 1.10), heldout_values=(0.35, 0.85),
    relevant=rv.RelevantWiring("m", "add", "A further quantity of the same argon at the same temperature admitted into the vessel adds its mass to the mass of argon in it, so m becomes m + q."),
    scene_clause="A desiccator jar on the shelf beside the bench holds silica gel that has turned pink.",
    scene_object_rationale="A desiccator jar on the shelf beside the bench holds no part of the vessel; a further quantity of fresh silica gel added to it, to dry its contents, changes only the "
                           "jar and adds no gas to the vessel.",
    scene_refs=("desiccator jar",), target_terms=("vessel", "argon", "atoms", "gas", "mean free path", "collision"),
    pairs=(
        _pair0("before the mean free path is found", "a further quantity of the same argon at the same temperature has been admitted into the vessel to add",
               "a further quantity of fresh silica gel has been added to the desiccator jar on the shelf to add", "mass",
               "A further quantity of fresh silica gel added to the desiccator jar changes only the jar; the vessel, its argon and its temperature keep their values.",
               ("held at a constant temperature", "Maxwell-distributed speeds"), "The R sentence refers to the vessel and to the mean free path before the context introduces them."),
        _pair1("before the mean free path is found", "the argon in the vessel", "topped up with a further quantity of the same argon at the same temperature, to add", "mass",
               ("held at a constant temperature", "Maxwell-distributed speeds"),
               "The further quantity had been in the vessel on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further mass of the same argon admitted into the rigid vessel at the same temperature (the base states the mass of argon when today's session begins; the "
          "question counts all the argon in the vessel); the pair-0 D adds fresh silica gel to a desiccator jar; no C and no K (see NO_C, NO_K).")

# --- S482 --------------------------------------------------------------------------------------------------------------------------

S482 = _spec(
    "S482", quantity_phrase="a further length", quantity_type="length", unit="m", values=(210.0, 360.0, 600.0), heldout_values=(300.0, 450.0),
    relevant=rv.RelevantWiring("h", "add", "A further length of tether paid out from the winch, the balloon floating at the end of it, adds its length to the height of the balloon, so h becomes h + q."),
    scene_clause="A power cable that runs from the generator shed along the edge of the field to the control hut falls short of the hut.",
    scene_object_rationale="A power cable along the edge of the field holds no part of the balloon or the air; a further length of cable laid to reach the hut changes only the cable and "
                           "carries nothing to the sensor, which sends its reading by radio.",
    scene_refs=("power cable",), target_terms=("balloon", "tether", "winch", "sensor", "pressure", "air"),
    pairs=(
        _pair0("before the pressure is read", "a further length of tether has been paid out from the winch, the balloon floating at the end of it, to add",
               "a further length of the same power cable has been laid along the edge of the field to add", "length",
               "A further length of the same power cable laid along the edge of the field changes only the cable; the balloon, its tether and the air keep their values.",
               ("taut and vertical", "at the same temperature of"), "The R sentence refers to the tether and to the pressure before the context introduces them."),
        _pair1("before the pressure is read", "the tether of the balloon", "lengthened by paying out a further length from the winch, the balloon floating at the end of it, to add", "length",
               ("taut and vertical", "at the same temperature of"),
               "The further length had been paid out on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further length of tether paid out from the winch with the balloon at the end of it (the base states the length paid out when today's session begins; the "
          "question counts all the tether that has been paid out); the pair-0 D lays a further length of power cable to a control hut; no C and no K (see NO_C, NO_K).")

# --- S483 --------------------------------------------------------------------------------------------------------------------------

S483 = _spec(
    "S483", quantity_phrase="a further length", quantity_type="length", unit="mm", values=(1.2, 2.5, 3.7), heldout_values=(1.8, 3.2),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same capillary joined end to end, filled with the same water, adds its length to the length of the tube, so L becomes L + q."),
    scene_clause="A mechanical pencil beside the log book has run out of lead beyond its tip.",
    scene_object_rationale="A mechanical pencil beside the log book holds no part of the capillary or the water; a further length of lead wound out of its tip, to write with, changes only the "
                           "pencil and sends nothing to the molecule.",
    scene_refs=("mechanical pencil",), target_terms=("tube", "capillary", "water", "molecule", "diffusion"),
    pairs=(
        _pair0("before the time is worked out", "a further length of the same capillary, filled with the same water, has been joined to the tube to add",
               "a further length of lead has been wound out through the tip of the mechanical pencil beside the log book to add", "length",
               "A further length of lead wound out of the mechanical pencil changes only the pencil; the capillary, its water and the molecule keep their values.",
               ("Stokes's law with no slip", "do not alter it"), "The R sentence refers to the tube and to the time before the context introduces them."),
        _pair1("before the time is worked out", "the capillary tube", "lengthened with a further length of the same capillary, filled with the same water, joined to it, to add", "length",
               ("Stokes's law with no slip", "do not alter it"),
               "The further length had been joined to the tube on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further length of the same capillary joined end to end, filled with the same water (the base states the length when today's session begins; the question counts "
          "every length of tube that is filled with water); the pair-0 D winds a further length of lead out of a mechanical pencil; no C and no K (see NO_C, NO_K).")

# --- S484 --------------------------------------------------------------------------------------------------------------------------

S484_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the mean free path of the tracer molecules in the background gas", "length", "nm", (90.0, 120.0, 160.0),
        "The mean free path of the tracer molecules in the background gas {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q < d/10", "A*(d*D/q)*dn/L", 5.0e8, nonnumeric_fill="a known value"),
    _ko("The problem states that the tube is wide compared with the mean free path of the tracer molecules; a tube that is narrow compared with it would contradict that statement, the molecules "
        "would hit the wall and not one another, and the diffusion would be that of Knudsen, with the coefficient bore times mean speed over three."),
    (105.0, 150.0))

S484 = _spec(
    "S484", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(15.0, 25.0, 45.0), heldout_values=(22.0, 35.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same tube joined end to end adds its length to the length of the tube between the chambers, so L becomes L + q."),
    conditional=S484_K,
    scene_clause="A wall chart on the wall beside the door is too short to cover the patch of bare plaster below it.",
    scene_object_rationale="A wall chart beside the door holds no part of the chambers or the tube; a further strip of backing paper taped along its lower edge, to cover the plaster, changes only the "
                           "chart and sends no tracer to either chamber.",
    scene_refs=("wall chart",), target_terms=("tube", "tracer", "chamber", "gas", "molecule", "diffus"),
    pairs=(
        _pair0("before the rate is found", "a further length of the same tube, with no step in the bore, has been joined end to end to the tube to add",
               "a further strip of backing paper has been taped along the lower edge of the wall chart beside the door to add", "length",
               "A further strip of backing paper taped along the lower edge of the wall chart changes only the chart; the chambers, the tube and the tracer keep their values.",
               ("no bulk flow", "wide compared with the mean free path"), "The R sentence refers to the tube and to the rate before the context introduces them."),
        _pair1("before the rate is found", "the tube between the chambers", "lengthened with a further length of the same tube, with no step in the bore, joined end to end, to add", "length",
               ("no bulk flow", "wide compared with the mean free path"),
               "The further length had been joined to the tube on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further length of the same tube joined end to end (the base states the length when today's session begins; the question counts the whole length of tube between "
          "the chambers); the pair-0 D tapes a further strip of backing paper along the lower edge of a wall chart that is too short; no C; K is the mean free path of the tracer "
          "molecules (small against the bore: ordinary diffusion; large against the bore: Knudsen diffusion).")

# --- S485 --------------------------------------------------------------------------------------------------------------------------

S485_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the mean free path of the helium atoms in the vessel", "length", "μm", (320.0, 360.0, 450.0),
        "The mean free path of the helium atoms in the vessel {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > 10*d", "A*(n/V)*sqrt(5*R*T/(3*M))*(3/4)**2", 0.5, nonnumeric_fill="a known value"),
    _ko("The problem states that the hole is much smaller than the mean free path of the atoms; a mean free path that is small compared with the hole would contradict that statement, the atoms would "
        "collide on their way through and the gas would leave as a continuum, the isentropic choked flow of an ideal monatomic gas, not by effusion."),
    (380.0, 420.0))

S485 = _spec(
    "S485", quantity_phrase="a further volume", quantity_type="volume", unit="L", values=(1.4, 3.6, 5.9), heldout_values=(2.7, 4.8),
    relevant=rv.RelevantWiring("V", "add", "A further empty flask at the same temperature, joined to the vessel by a wide open tube, adds its volume to the volume that the helium fills, so V becomes V + q."),
    conditional=S485_K,
    scene_clause="A watering can by the door of the laboratory is nearly empty.",
    scene_object_rationale="A watering can by the door of the laboratory holds no part of the vessel; a further quantity of water poured into it, to fill it, changes only the can and "
                           "adds no gas to the vessel or the hole.",
    scene_refs=("watering can",), target_terms=("vessel", "helium", "hole", "flask", "gas", "vacuum", "atom"),
    pairs=(
        _pair0("before the hole is opened", "a further empty flask at the same temperature has been joined to the vessel by a wide tube, the helium filling both, to add",
               "a further quantity of water has been poured into the watering can by the door of the laboratory from the tap to add", "volume",
               "A further quantity of water poured into the watering can changes only the can; the vessel, the helium and the hole keep their values.",
               ("without a collision", "constant temperature"), "The R sentence refers to the vessel and to the hole before the context introduces them."),
        _pair1("before the hole is opened", "the vessel", "joined by a wide tube to a further empty flask at the same temperature, the helium filling both, to add", "volume",
               ("without a collision", "constant temperature"),
               "The further flask had been joined to the vessel on an earlier day, for one run, which is over; the volume stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further empty flask at the same temperature joined to the vessel by a wide open tube (the base states the volume that the helium fills when today's session "
          "begins; the question counts the whole volume that the helium fills); the pair-0 D pours a further quantity of water into a nearly empty watering can; no C; K is the mean free path of "
          "the helium atoms (large against the hole: effusion; small against the hole: continuum flow).")

# --- S486 --------------------------------------------------------------------------------------------------------------------------

S486_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the total mass of water sealed in the flask", "mass", "mg", (200.0, 300.0, 500.0),
        "The total mass of water sealed in the flask, liquid and vapour together, {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been weighed as")),
        "q > mv", "q", 4.0, nonnumeric_fill="a known value"),
    _ko("The problem states that there is enough liquid for some of it to remain; the regime is exactly that the total mass of water sealed in is greater than the mass of saturated vapour that the flask can hold, so that liquid remains. "
        "On the whole complement, a total mass no greater than the saturated vapour mass, all of the water would evaporate, the vapour would be unsaturated, and its mass would be the mass sealed in; that would contradict the "
        "statement, so the question is well posed only in the regime."),
    (250.0, 380.0))

S486 = _spec(
    "S486", quantity_phrase="a further rise of temperature", quantity_type="temperature_change", unit="K", values=(6.0, 11.0, 19.0), heldout_values=(8.0, 14.0),
    relevant=rv.RelevantWiring("T", "add", "A further warming of the bath, the flask following it, adds its rise to the temperature of the flask, so T becomes T + q."),
    conditional=S486_K,
    scene_clause="An incubator on the shelf above the bench keeps its culture plates too cool for quick growth.",
    scene_object_rationale="An incubator on the shelf above the bench holds no part of the flask or the bath; turning its temperature dial up, to speed the growth, changes only the "
                           "incubator and carries no heat to the water bath.",
    scene_refs=("incubator",), target_terms=("flask", "bath", "vapour", "water", "liquid", "pressure"),
    pairs=(
        Pair("p0", "During the session, before the vapour mass is found, {relation} {value} {unit}.",
             "the water bath has been warmed, the flask following it to the same new temperature throughout, by",
             "the temperature dial of the incubator on the shelf above the bench has been turned up by", CO,
             "Turning up the temperature dial of the incubator changes only the incubator; the flask, the bath and the water keep their values.",
             ("ideal gas", "enough liquid for some of it to remain"), FILL, before_context_reason="The R sentence refers to the bath and to the vapour before the context introduces them."),
        Pair("p1", "{relation} {value} {unit}.", "During the session, before the vapour mass is found, the flask in its water bath has been warmed, its contents following to the same new temperature throughout, by",
             "On an earlier day, for one run, the flask in its water bath had been warmed, its contents following to the same new temperature throughout, by", EVENT,
             "The further warming had been given to the flask on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it.",
             ("ideal gas", "enough liquid for some of it to remain"), FILL),
    ),
    notes="M500 phase 4 b09: R is a further warming of the water bath, the flask and its contents following to the same new temperature (the base states the temperature when today's session "
          "begins and that enough liquid remains at every temperature that the flask reaches); the pair-0 D turns up the temperature dial of an incubator on the shelf above the bench (wave-11 repair, lesson II); the repair also makes the molecular mass 18.02 u as displayed and states 1 eV and 1 u in joules and kilograms; no C; K is the total mass of "
          "water sealed in (enough: saturated vapour with the Boltzmann law; too little: all of it evaporates).")

# --- S487 --------------------------------------------------------------------------------------------------------------------------

S487 = _spec(
    "S487", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(24.0, 42.0, 75.0), heldout_values=(33.0, 55.0),
    relevant=rv.RelevantWiring("L", "add", "A further section of the same flight tube bolted on at the detector end, the detector following it, adds its length to the length of the tube, so L becomes L + q."),
    scene_clause="The sheet of bench paper that covers the side bench stops short of the end of the bench.",
    scene_object_rationale="The bench paper on the side bench holds no part of the oven or the beam; a further length rolled out along the bench, to cover it, changes only the paper and sends no "
                           "atoms to the detector.",
    scene_refs=("bench paper",), target_terms=("oven", "hole", "tube", "atoms", "detector", "beam", "flight", "sodium"),
    pairs=(
        _pair0("before the time is worked out", "a further section of the same flight tube has been bolted on at its detector end, the detector following it, to add",
               "a further length of bench paper has been rolled out along the side bench of the laboratory from the roll to add", "length",
               "A further length of bench paper rolled out along the side bench changes only the paper; the oven, the tube and the detector keep their values.",
               ("without collisions", "high vacuum"), "The R sentence refers to the flight tube and to the time before the context introduces them."),
        _pair1("before the time is worked out", "the flight tube", "lengthened with a further section of the same tube, under the same vacuum, bolted on at its detector end, the detector following it, to add", "length",
               ("without collisions", "high vacuum"),
               "The further section had been bolted on on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further section of the same flight tube bolted on at the detector end with the detector moved back to keep the gap (the base states the length when today's session "
          "begins; the question counts the whole flight tube and the gap); the pair-0 D rolls a further length of bench paper along a bench; no C and no K (see NO_C, NO_K).")

# --- S488 --------------------------------------------------------------------------------------------------------------------------

S488 = _spec(
    "S488", quantity_phrase="a further volume", quantity_type="volume", unit="L", values=(1.7, 3.6, 5.9), heldout_values=(2.7, 4.8),
    relevant=rv.RelevantWiring("V", "add", "A further empty flask at the same temperature, joined to the vessel by a wide open tube, adds its volume to the volume that the gases fill, so V becomes V + q."),
    scene_clause="An electric kettle on the side bench holds too little water for the cups that are to be made.",
    scene_object_rationale="An electric kettle on the side bench holds no part of the vessel; a further quantity of water poured into it, to make enough tea, changes only the kettle and adds no "
                           "gas to the vessel.",
    scene_refs=("electric kettle",), target_terms=("vessel", "gas", "reactive", "atoms", "flask", "collision"),
    pairs=(
        _pair0("before the rate is worked out", "a further empty flask at the same temperature has been joined to the vessel, the gases spreading through both, to add",
               "a further quantity of water has been poured into the electric kettle on the side bench from the tap to add", "volume",
               "A further quantity of water poured into the electric kettle changes only the kettle; the vessel, its two gases and their temperature keep their values.",
               ("Maxwell-distributed speeds", "line of centres"), "The R sentence refers to the vessel and to the rate before the context introduces them."),
        _pair1("before the rate is worked out", "the vessel", "joined to a further empty flask at the same temperature, the gases spreading through both, to add", "volume",
               ("Maxwell-distributed speeds", "line of centres"),
               "The further flask had been joined to the vessel on an earlier day, for one run, which is over; the volume stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further empty flask at the same temperature joined to the vessel by a wide open tube (the base states the volume that the gases fill when today's session "
          "begins; the question counts the whole volume that the gases fill); the pair-0 D pours a further quantity of water into an electric kettle; no C and no K (see NO_C, NO_K).")

# --- S489 --------------------------------------------------------------------------------------------------------------------------

S489 = _spec(
    "S489", quantity_phrase="a further depth", quantity_type="length", unit="mm", values=(1.2, 2.1, 3.4), heldout_values=(1.7, 2.7),
    relevant=rv.RelevantWiring("x", "add", "A further lowering of the tip of the pipette adds its depth to the depth of the tip below the surface, so x becomes x + q."),
    scene_clause="A drill press in the workshop next door is being used to bore the hole of a wooden stand for a retort rod, and the hole is too shallow for the rod.",
    scene_object_rationale="A drill press in the workshop next door holds no part of the tube or the pipette; drilling the hole of the wooden stand deeper, to take the rod, changes only the stand "
                           "and sends no dye to the water.",
    scene_refs=("drill press",), target_terms=("pipette", "tube", "dye", "water", "tip", "reservoir", "column"),
    pairs=(
        _pair0("before the sample is drawn", "the tip of the pipette has been lowered a further distance into the water, without disturbing it, to add",
               "the hole in the wooden stand has been drilled deeper with the drill press to add", "depth",
               "Drilling the hole in the wooden stand deeper with the drill press changes only the stand; the tube, the water and the dye keep their values.",
               ("one-dimensional diffusion alone", "negligible volume"), "The R sentence refers to the pipette and to the sample before the context introduces them."),
        _pair1("before the sample is drawn", "the tip of the pipette", "lowered further into the water, without disturbing it, to add", "depth",
               ("one-dimensional diffusion alone", "negligible volume"),
               "The further lowering had been made on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further lowering of the tip of the pipette (the base states the depth of the tip when today's session begins and that the sample is drawn when the dye has been "
          "diffusing for the stated time; the question counts every millimetre of depth); the pair-0 D drills the hole of a wooden stand deeper; no C and no K (see NO_C, NO_K).")

# --- S490 --------------------------------------------------------------------------------------------------------------------------

S490 = _spec(
    "S490", quantity_phrase="a further speed", quantity_type="angular_velocity", unit="rpm", values=(2500.0, 5500.0, 8500.0), heldout_values=(4000.0, 7000.0),
    relevant=rv.RelevantWiring("N", "add", "A further run-up of the rotor, held at the higher speed, adds its speed to the speed at which the rotor turns, so N becomes N + q."),
    scene_clause="A mini drill for circuit boards on the electronics bench runs too slowly for its fine bits.",
    scene_object_rationale="A mini drill on the electronics bench holds no part of the rotor or its gas; turning up its speed control, to drill the next board, changes only the drill and exerts no force on the "
                           "rotor.",
    scene_refs=("mini drill",), target_terms=("rotor", "centrifuge", "gas", "molecule", "hexafluoride", "wall", "axis"),
    pairs=(
        _pair0("before the ratios are measured", "the rotor has been run up to a higher speed and held there, the gas settling to equilibrium, to add",
               "the speed control of the mini drill on the electronics bench has been turned up for the next board to add", "speed",
               "Turning up the speed control of the mini drill changes only the drill; the rotor, its gas and their temperature keep their values.",
               ("settled to equilibrium", "uniform temperature"), "The R sentence refers to the rotor and to the ratios before the context introduces them."),
        _pair1("before the ratios are measured", "the centrifuge rotor", "spun up further by its drive and kept running at the new speed, the gas settling to equilibrium, to add", "speed",
               ("settled to equilibrium", "uniform temperature"),
               "The further run-up had been made on an earlier day, for one run, which is over; the speed stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b09: R is a further run-up of the rotor, held at the higher speed with the gas settling to equilibrium (the base states the speed when today's session begins; the question "
          "counts the whole speed of the rotor); the pair-0 D turns up the speed control of a mini drill for circuit boards on the electronics bench (wave-11 repair, lesson II; the repair also states 1 u in kilograms); no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S481, S482, S483, S484, S485, S486, S487, S488, S489, S490)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S484": "tube wide against the mean free path against narrow: wide, the tracer molecules collide with the background molecules and the diffusion coefficient is the stated one; narrow, they collide with "
            "the wall and the diffusion is Knudsen diffusion, with the coefficient bore times mean speed over three, which in the same kinetic estimate is the stated coefficient times the bore over the mean free path",
    "S485": "hole small against the mean free path against large: small, the atoms escape one by one by effusion at the rate density times mean speed over four times the area; large, the gas leaves as a "
            "continuum, the isentropic choked flow of an ideal monatomic gas, which is about eighty per cent greater",
    "S486": "enough water against too little: with enough, some liquid remains, the vapour is saturated and its mass follows the Boltzmann law of the vapour pressure; with too little, all of it "
            "evaporates, the vapour is unsaturated and its mass is the mass sealed in",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S481": "The mean free path follows from the mass, the molar mass, the volume and the diameter, all of which survive; the temperature of the vessel does not enter a relation and then cancel, it "
            "simply does not enter, because the number density is fixed by the mass and the volume.",
    "S482": "The pressure follows from the pressure at the ground, the height, the temperature and the molar mass, all of which survive; no further quantity enters a relation and then cancels for a "
            "physical reason.",
    "S483": "The time follows from the length, the temperature, the viscosity and the radius, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S484": "The rate follows from the bore, the length, the coefficient, the two partial pressures and the temperature, all of which survive; the total pressure of the background gas does not enter "
            "a relation, because the coefficient is stated at that pressure, and nothing is carried through a relation and then cancelled.",
    "S485": "The rate follows from the volume, the amount, the temperature, the diameter and the molar mass, all of which survive; no further quantity enters a relation and then cancels for a "
            "physical reason.",
    "S486": "The mass follows from the prefactor, the energy, the temperature, the volume and the molecular mass, all of which survive; the temperature enters both the exponent and the ideal-gas "
            "law and does not cancel.",
    "S487": "The time follows from the mass, the temperature and the path, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S488": "The rate follows from the amounts, the volume, the temperature, the diameter, the masses and the energy, all of which survive; no further quantity enters a relation and then cancels "
            "for a physical reason.",
    "S489": "The concentration follows from the temperature, the viscosity, the radius, the depth, the time and the surface concentration, all of which survive; no further quantity enters a "
            "relation and then cancels for a physical reason.",
    "S490": "The excess follows from the speed, the radius, the temperature and the mass difference, all of which survive; the mean mass of the molecules does not enter a relation, because only "
            "the difference of the masses decides the ratio, and nothing is carried through a relation and cancelled.",
}
NO_K: dict[str, str] = {
    "S481": "The mean free path holds at every mass of argon that keeps the vessel large compared with it, a condition on the stated quantities and not an independent one; the base states "
            "that only collisions between atoms count, and the residual law of a vessel smaller than the mean free path would be set by the geometry of the vessel, not by a closed form.",
    "S482": "The exponential law holds at every height reached; the base states the isothermal atmosphere and the uniform gravitational acceleration, and a lapse of temperature or a fall of "
            "gravity are other models that the base excludes, not a regime that an independent quantity selects.",
    "S483": "The relation holds at every length of tube; the base states free diffusion along the axis and the sphere in Stokes's law, and no independent quantity selects another law.",
    "S487": "The mean time of flight holds at every length of flight tube; the base states the effusion and the straight flight in a high vacuum, and no independent quantity selects another law "
            "that has a closed form in the quantities of the problem.",
    "S488": "The line-of-centres model holds at every temperature at which the reaction is rare; the base states the model and the instant before any reactant is used up, and no independent "
            "quantity selects another closed form.",
    "S489": "The solution for a column that is long compared with the diffusion length holds at every depth that the dye has not yet reached the bottom of the tube; the base states the "
            "long column, and the law of a finite column changes smoothly and not at a switch.",
    "S490": "The Boltzmann factor of the centrifugal potential energy (minus m w^2 r^2/2, lowest at the wall, so the factor is exp(+m w^2 r^2/(2 kB T))) holds at every speed of the rotor at which the gas is in equilibrium; the base states the equilibrium, and no independent "
            "quantity selects another law.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S481": (("mean free path of an argon atom", "mean free path"), ("lam", "λ", "l")),
    "S482": (("what pressure does the sensor read", "pressure does the sensor read"), ("p", "P", "pb")),
    "S483": (("after what time", "rms displacement", "time does the root-mean-square"), ("t", "tau", "τ")),
    "S484": (("at what rate do tracer molecules cross", "tracer molecules cross the tube"), ("rate", "Ndot", "N'")),
    "S485": (("at what rate does helium leave", "helium leave through the hole"), ("rate", "Rate", "dn/dt")),
    "S486": (("what mass of water vapour", "mass of water vapour"), ("mv", "m_v", "Mv")),
    "S487": (("mean time of flight", "time of flight"), ("tf", "t_f", "tau")),
    "S488": (("how many reactive collisions", "reactive collisions occur"), ("Z", "rate", "Zr")),
    "S489": (("concentration of the dye", "what is the concentration"), ("c", "C", "cs")),
    "S490": (("by what percentage", "percentage"), ("ex", "delta", "Δ")),
}
