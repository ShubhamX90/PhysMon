"""M500 phase 4, batch b11: v2.1 role-by-value specifications for the new structures S501 to S510 (fluids: viscous flow, Poiseuille flow, Stokes drag, pipes and pumps and open channels; plan revision v2.2, section G,
the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-GG of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further length of the
  same pipe joined end to end with no step in the bore, a further layer of foam sleeving fitted all round the buoy, a further depth of the same water run into the tank, a tributary that delivers a further discharge,
  a gate raised by a further amount with the supply holding the level upstream, a further layer of the same oil run onto the film). The base text states the value of the part as it is WHEN TODAY'S SESSION BEGINS
  (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the addition enters (same bore with no
  step and the pump holding the same pressure difference or the same flow rate, the sleeving keeping the buoy a smooth sphere, the same water at the same temperature, the flow in the reach settling to uniform flow, the
  supply holding the level upstream, the film settling to a steady flow at the greater thickness: lesson GG) and what is held fixed;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly far from the system asked about (it holds no water or oil
  of the experiment and joins no pipe network of it), is of another type than the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lessons BB and GG):
  a hazard-tape cordon that falls short of its last post gets a further length of tape, an exercise mat that is too thin gets a further layer of felt underlay, a raised bed that holds too shallow a layer of
  compost gets a further depth, the cable trunking along a corridor wall that stops short of the last door gets a further length, a washing line that stops short of the far wall gets a further length, the
  extractor fan of a vehicle workshop that is too weak gets a further notch on its control, a bicycle saddle set too low gets raised, a bookshelf too short for the manuals gets a further length of board, a fire
  bucket of sand that is nearly empty gets a further depth of sand, and a parcel in bubble wrap that is too thin gets a further turn. A different object is used in every structure of the batch and none was used in
  b01 to b10. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only
  difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1
  "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity only where a real cancellation exists: S505 the density of the liquid (the pressure that the pump adds is the density times g times every head, so the head of the pump does not depend on the density: the
  rise, the friction pressure and the jet pressure are each proportional to the density); the other nine have none (see `NO_C`);
* a K quantity where the physics itself switches law, always the kinematic viscosity of the fluid, which does not enter the gold inside the regime: S502 (Newton's quadratic drag at a Reynolds number far above one against
  Stokes' law at a Reynolds number far below one), S504 (the fully rough friction law, independent of viscosity, against the laminar law 32 mu L v/D^2) and S506 (Manning's law in rough turbulent flow against the laminar
  flow of a film of a very viscous liquid down the slope). K_out is infeasible in each case because the base states the regime in words. The other seven structures have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b11 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b11)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S501 --------------------------------------------------------------------------------------------------------------------------

S501 = _spec(
    "S501", quantity_phrase="a further length", quantity_type="length", unit="m", values=(4.5, 7.5, 11.0), heldout_values=(6.5, 9.5),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same pipe, joined end to end to the outlet end of the line with no step in the bore, adds its length to the length of the line, so L becomes L + q."),
    scene_clause="A strip of yellow floor tape marks the walkway beside the bench and stops short of the fire door.",
    scene_object_rationale="A strip of yellow floor tape marking the walkway beside the bench holds no oil and joins no pipe of the experiment; pressing a further length of tape down to reach the fire door changes only the marking, "
                           "which has no connection with the pump or the line.",
    scene_refs=("floor tape",), target_terms=("pipe", "line", "oil", "pump", "bore", "flow", "pressure", "viscous"),
    pairs=(
        _pair0("before the flow is measured", "a further length of the same pipe, with no step in the bore, has been joined end to end to the outlet end of the line, the pump holding the same pressure difference, to add",
               "a further length of floor tape from the roll in the stock cupboard has been pressed down along the walkway marking beside the bench to reach the fire door, ending the marking there, to add", "length",
               "Pressing a further length of floor tape down along the walkway marking changes only the marking; the pump, the pipe line, the oil and the pressure difference keep their values.",
               ("far below the value at which pipe flow turns turbulent", "Poiseuille's law"), "The R sentence refers to the line and to the flow before the context introduces them."),
        _pair1("before the flow is measured", "the line", "joined to a further length of the same pipe, with no step in the bore, the pump holding the same pressure difference, to add", "length",
               ("far below the value at which pipe flow turns turbulent", "Poiseuille's law"),
               "The further length had been joined to the line on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further length of the same pipe joined end to end to the outlet end with no step in the bore, the pump holding the same pressure difference between the inlet end and the outlet end of the "
          "whole line (the base states the length of the line when today's session begins; the question counts the whole line); the pair-0 D presses a further length of floor tape down along a walkway marking beside the bench (wave-11 repair, lesson II); no C and no K "
          "(see NO_C, NO_K).")

# --- S502 --------------------------------------------------------------------------------------------------------------------------

S502_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the kinematic viscosity of the seawater", "kinematic_viscosity", "mm^2/s", (0.8, 0.9, 1.4),
        "The kinematic viscosity of the seawater {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been found to be")),
        "2*r*v/q > 10000", "6*pi*rho*q*r*v", 1000000.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the Reynolds number of the buoy is far above one and below the value at which the drag of a smooth sphere collapses, so that the drag is Newton's quadratic law; a kinematic viscosity so "
        "large that the Reynolds number 2 r v/nu is far below one would contradict that statement, the flow past the sphere would be viscous, and the drag would be Stokes' law, 6 pi mu r v with the dynamic viscosity "
        "mu equal to the density times the kinematic viscosity."),
    (1.1, 1.5))

S502 = _spec(
    "S502", quantity_phrase="a further thickness", quantity_type="length", unit="cm", values=(1.5, 2.5, 3.5), heldout_values=(2.0, 3.0),
    relevant=rv.RelevantWiring("r", "add", "A further layer of foam sleeving fitted all round the buoy, which stays a smooth sphere, adds its thickness to the radius of the buoy, so r becomes r + q."),
    conditional=S502_K,
    scene_clause="A hard case on the bench holds the delicate meter, and its padding is too thin to stop the meter rattling.",
    scene_object_rationale="A hard case on the bench holds no part of the buoy or the water it is towed through; laying a further sheet of padding in it changes only the case, which is not wetted by "
                           "the seawater of the experiment and is not part of its tow.",
    scene_refs=("hard case",), target_terms=("buoy", "sphere", "drag", "water", "seawater", "sleeving", "foam", "towed"),
    pairs=(
        _pair0("before the drag is measured", "a further layer of foam sleeving has been fitted all round the buoy, which stays a smooth sphere, to add",
               "a further sheet of padding has been laid in the hard case on the bench under the meter to add", "thickness",
               "Laying a further sheet of padding in the hard case changes only the case; the buoy, its radius and the water keep their values.",
               ("smooth spherical", "quadratic law"), "The R sentence refers to the buoy and to the drag before the context introduces them."),
        _pair1("before the drag is measured", "the buoy", "fitted with a further layer of foam sleeving all round, which stays a smooth sphere, to add", "thickness",
               ("smooth spherical", "quadratic law"),
               "The further layer had been fitted to the buoy on an earlier day, for one run, which is over; the radius stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further layer of foam sleeving fitted all round the buoy, which stays a smooth sphere with the same drag coefficient (the base states the radius when today's session begins; the question "
          "counts the whole buoy); the pair-0 D lays a further sheet of padding in a hard case on the bench (wave-11 repair, lesson II); no C; K is the kinematic viscosity of the seawater (Newton's quadratic drag at a Reynolds number far "
          "above one against Stokes' law far below one).")

# --- S503 --------------------------------------------------------------------------------------------------------------------------

S503 = _spec(
    "S503", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(25.0, 40.0, 55.0), heldout_values=(30.0, 45.0),
    relevant=rv.RelevantWiring("h", "add", "A further depth of the same water at the same temperature, run into the tank and coming to rest, adds its depth to the depth of the water in the tank, so h becomes h + q."),
    scene_clause="A writing desk beside the bench is too shallow to hold both the laptop and the run sheets.",
    scene_object_rationale="A writing desk beside the bench holds no part of the tank or its water; pulling a further leaf out of it changes only the desk, which has no connection with the tank or its water supply.",
    scene_refs=("writing desk",), target_terms=("grain", "silt", "tank", "water", "settle", "sink", "surface", "terminal"),
    pairs=(
        _pair0("before the grain is released", "a further depth of the same water, at the same temperature, has been run into the tank, the water coming to rest, to add",
               "a further leaf has been pulled out at the rear of the writing desk beside the bench, level with the desk top, to add", "depth",
               "Pulling a further leaf out of the writing desk changes only the desk; the tank, its water and the grain keep their values.",
               ("far below one", "terminal speed almost at once"), "The R sentence refers to the grain and to its release before the context introduces them."),
        _pair1("before the grain is released", "the tank", "filled with a further depth of the same water, at the same temperature, the water coming to rest, to add", "depth",
               ("far below one", "terminal speed almost at once"),
               "The further depth had been run into the tank on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further depth of the same water at the same temperature run into the tank before the grain is released, the water coming to rest (the base states the depth when today's session begins; "
          "the question counts the whole depth as it stands when the grain is released); the pair-0 D pulls a further leaf out at the back of a writing desk beside the bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S504 --------------------------------------------------------------------------------------------------------------------------

S504_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the kinematic viscosity of the water", "kinematic_viscosity", "mm^2/s", (1.0, 1.1, 1.3),
        "The kinematic viscosity of the water {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been found to be")),
        "ks*v*sqrt(f/8)/q > 100", "32*rho*q*L*v/D**2", 1000.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the Reynolds number is so large and the wall so rough that the flow is fully rough, with a friction factor that depends only on the relative roughness; a kinematic viscosity so "
        "large that the Reynolds number v D/nu is far below the value at which pipe flow turns turbulent would contradict that statement, the flow would be laminar, and the pressure drop would be the Poiseuille "
        "value 32 mu L v/D^2 with the dynamic viscosity mu equal to the density times the kinematic viscosity, whatever the roughness."),
    (0.9, 1.5))

S504 = _spec(
    "S504", quantity_phrase="a further length", quantity_type="length", unit="m", values=(6.0, 9.5, 19.5), heldout_values=(7.5, 13.5),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same pipe, of the same bore and wall, joined end to end to the outlet end with no step and carrying the same flow rate, adds its length to the length of the pipe, so L becomes L + q."),
    conditional=S504_K,
    scene_clause="The cable trunking along the wall of the corridor stops short of the last door.",
    scene_object_rationale="The cable trunking along the wall of the corridor carries data cables and holds no water; screwing a further length of it to the wall changes only the trunking, which joins no pipe of the "
                           "experiment and has no connection with its pump.",
    scene_refs=("cable trunking",), target_terms=("pipe", "water", "flow", "pressure", "roughness", "bore", "inlet", "outlet", "friction"),
    pairs=(
        _pair0("before the pressure is measured", "a further length of the same pipe, of the same bore and wall, has been joined end to end to the outlet end with no step, the flow rate held, to add",
               "a further length of cable trunking has been screwed to the wall of the corridor from a box of lengths in the store, to reach the last door, to add", "length",
               "Screwing a further length of cable trunking to the corridor wall changes only the trunking; the pipe, the water, the flow rate and the roughness keep their values.",
               ("fully rough", "entrance effects and fittings are neglected"), "The R sentence refers to the pipe and to the pressure before the context introduces them."),
        _pair1("before the pressure is measured", "the pipe", "joined to a further length of the same pipe, of the same bore and wall, with no step, the flow rate held, to add", "length",
               ("fully rough", "entrance effects and fittings are neglected"),
               "The further length had been joined to the pipe on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further length of the same pipe joined end to end to the outlet end with no step, carrying the same flow rate (the base states the length when today's session begins; the question "
          "counts the whole pipe); the pair-0 D screws a further length of cable trunking to a corridor wall; no C; K is the kinematic viscosity of the water (the fully rough law, independent of viscosity, against "
          "the laminar Poiseuille value).")

# --- S505 --------------------------------------------------------------------------------------------------------------------------

S505_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the density of the liquid", "density", "kg/m^3", (790.0, 1180.0, 1340.0), "The liquid {relation} {value} {unit}.",
        (P("c0", "has a density of"), P("c1", "has been weighed at a density of")),
        "(q*g*z + f*L/D*q*(4*Q/(pi*D**2))**2/2 + q*(4*Q/(pi*D**2))**2/2)/(q*g)",
        ("the pressure that the pump must add is q g z for the rise of the outlet, plus f (L/D) q v^2/2 for the wall friction, plus q v^2/2 for the speed of the jet, where q is the density and v is the speed in the pipe",
         "the head of the pump is that pressure divided by q g, and since the density q stands in every term of the pressure and in the divisor it cancels"),
        "(q*g*z + f*L/D*q*(4*Q/(pi*D**2))**2/2 + q*(4*Q/(pi*D**2))**2/2)/(1000*g)", nonnumeric_fill="a known value"),
    "standard", "That the head of a pump, in metres of the liquid, does not depend on the density of the liquid when the friction factor is fixed is a standard result of pump hydraulics: every pressure in the "
                "system is proportional to the density, and the head is the pressure divided by the density times g.", (860.0, 1100.0))

S505 = _spec(
    "S505", quantity_phrase="a further length", quantity_type="length", unit="m", values=(30.0, 55.0, 90.0), heldout_values=(40.0, 70.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same level pipe, of the same bore and with the same friction factor, joined end to end to the outlet end with no step, adds its length to the length of the pipe, so L becomes L + q."),
    cancelling=S505_C,
    scene_clause="A reel of enamelled wire on the coil winder at the end of the bench is nearly empty.",
    scene_object_rationale="A reel of enamelled wire on the coil winder holds no liquid and joins no pipe of the experiment; winding a further length of wire onto it changes only the reel, which has no connection with the "
                           "pump, the reservoir or the pipe.",
    scene_refs=("reel of enamelled wire",), target_terms=("pump", "pipe", "liquid", "reservoir", "head", "outlet", "jet", "friction"),
    pairs=(
        _pair0("before the liquid is pumped", "a further length of the same pipe, level and of the same bore, has been joined end to end to the outlet end with no step, the flow rate held, to add",
               "a further length of wire from the stock drum has been wound onto the reel of enamelled wire on the coil winder at the end of the bench to add", "length",
               "Winding a further length of wire onto the reel of enamelled wire changes only the reel; the pump, the reservoir, the pipe and the liquid keep their values.",
               ("Darcy friction factor", "free jet"), "The R sentence refers to the pipe and to the pumping before the context introduces them."),
        _pair1("before the liquid is pumped", "the pipe", "joined to a further length of the same pipe, level and of the same bore, with no step, the flow rate held, to add", "length",
               ("Darcy friction factor", "free jet"),
               "The further length had been joined to the pipe on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further length of the same level pipe joined end to end to the outlet end with no step, the flow rate held, so that the rise of the outlet is unchanged (the base states the length "
          "measured along the pipe when today's session begins; the question counts the whole pipe); the pair-0 D winds a further length of wire onto a nearly empty reel of enamelled wire on the coil winder at the end of the bench (wave-11 repair, lesson II); C is the density of the liquid (the head "
          "of the pump does not depend on it); no K (see NO_K).")

# --- S506 --------------------------------------------------------------------------------------------------------------------------

S506_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the kinematic viscosity of the water", "kinematic_viscosity", "mm^2/s", (0.8, 1.1, 1.3),
        "The kinematic viscosity of the water {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been found to be")),
        "(Qm/b)/q > 20000", "(3*q*(Qm/b)/(g*S))**(1/3) + (Qm/b)**2/(2*g*((3*q*(Qm/b)/(g*S))**(1/3))**2)", 50000.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the flow is turbulent over a rough bed and obeys Manning's law; a kinematic viscosity so large that the Reynolds number, the discharge per unit width over the kinematic viscosity, "
        "is only a few units would contradict that statement, the flow would be a laminar sheet, and its depth would be (3 nu q/(g S))^(1/3), with S the slope, q the discharge per unit width and nu the "
        "kinematic viscosity, whatever the roughness of the bed, so that its specific energy is that depth plus q^2/(2 g depth^2)."),
    (1.0, 1.2))

S506 = _spec(
    "S506", quantity_phrase="a further flow", quantity_type="volume_flow_rate", unit="m^3/s", values=(3.5, 5.5, 7.5), heldout_values=(4.5, 6.5),
    relevant=rv.RelevantWiring("Qm", "add", "A further pump on a feed pipe that delivers into the channel upstream of the reach adds its discharge to the discharge of the channel, the flow settling to uniform flow, so Qm becomes Qm + q."),
    conditional=S506_K,
    scene_clause="The mill leat beside the gauging hut, fed from a stream of its own and returning to that stream, runs too low to turn the wheel of the old mill.",
    scene_object_rationale="The mill leat beside the gauging hut is fed from a separate stream and returns its water to that stream; opening its sluice further changes only the leat, which has no connection "
                           "with the channel or its feed pipes.",
    scene_refs=("mill leat",), target_terms=("channel", "water", "reach", "tributary", "discharge", "flow", "energy", "depth"),
    pairs=(
        _pair0("before the flow is measured", "a further pump on a feed pipe has been started, delivering into the channel upstream of the reach, the flow in the reach settling to uniform flow, to add",
               "the sluice of the mill leat beside the gauging hut has been opened a further stage, for the wheel of the old mill, the leat running fuller, to add", "flow",
               "Opening the sluice of the mill leat further changes only the leat, which is fed from a separate stream; the channel, its feed pipes, the slope and the roughness keep their values.",
               ("so wide compared with the depth", "Manning's law"), "The R sentence refers to the channel and to the flow before the context introduces them."),
        _pair1("before the flow is measured", "the channel", "run with a further pump started on its feed pipe upstream of the reach, the flow in the reach settling to uniform flow, to add", "flow",
               ("so wide compared with the depth", "Manning's law"),
               "The further pump had been started on the feed pipe on an earlier day, for one run, which is over; the discharge stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further pump started on a feed pipe that delivers into the channel upstream of the reach, adding a further discharge, the flow in the reach settling to uniform flow (wave-11 repair: a tributary is not something done for one run) (the base states the discharge when today's session begins; the "
          "question counts the whole discharge); the pair-0 D opens the sluice of a mill leat, fed from a separate stream, beside the gauging hut (wave-11 repair, lesson II); no C; K is the kinematic viscosity of the water (Manning's law in rough turbulent "
          "flow against a laminar sheet flow).")

# --- S507 --------------------------------------------------------------------------------------------------------------------------

S507 = _spec(
    "S507", quantity_phrase="a further raising", quantity_type="length", unit="cm", values=(4.0, 7.0, 9.0), heldout_values=(5.5, 8.5),
    relevant=rv.RelevantWiring("a", "add", "The gate is raised a further stage while the supply holds the level upstream, which adds that height to the gap at the foot of the gate, so a becomes a + q."),
    scene_clause="The sash of the fume cupboard at the end of the bench is not open far enough for the tall flask that is to go in.",
    scene_object_rationale="A fume cupboard at the end of the bench holds no water of the channel and has no connection with it; raising its sash in its guides changes only the cupboard, which is far from the gate and its "
                           "supply.",
    scene_refs=("fume cupboard",), target_terms=("gate", "jump", "sluice", "channel", "water", "gap", "jet", "depth"),
    pairs=(
        _pair0("before the depth is found", "the sluice gate has been raised a further stage in its guides, the supply holding the same level upstream, to add",
               "the sash of the fume cupboard has been raised a further stage in its guides, for the tall flask, to add", "height",
               "Raising the sash of the fume cupboard in its guides changes only the cupboard; the gate, the channel, the supply and the water keep their values.",
               ("horizontal channel", "balance of the hydrostatic force"), "The R sentence refers to the gate and to the depth before the context introduces them."),
        _pair1("before the depth is found", "the gate", "raised a further stage in its guides, the supply holding the same level upstream, to add", "height",
               ("horizontal channel", "balance of the hydrostatic force"),
               "The gate had been raised further on an earlier day, for one run, which is over; the gap stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further raising of the gate with the supply holding the level upstream (the base states the gap at the foot of the gate when today's session begins; the question asks for the depth "
          "after the jump with the gap as it stands when the water flows); the pair-0 D raises the sash of a fume cupboard in its guides (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S508 --------------------------------------------------------------------------------------------------------------------------

S508 = _spec(
    "S508", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(22.0, 33.0, 47.0), heldout_values=(26.0, 38.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same tube, with the rod running on through it at the same radius, joined end to end to the outlet end with no step, adds its length to the passage, so L becomes L + q."),
    scene_clause="The bench lamp on its telescopic arm does not reach over the logbook at the far end of the bench.",
    scene_object_rationale="A bench lamp on a telescopic arm holds no oil and has no connection with the passage or its pump; drawing its arm out over the logbook changes only the lamp.",
    scene_refs=("bench lamp",), target_terms=("passage", "oil", "rod", "tube", "pump", "annular", "flow", "pressure"),
    pairs=(
        _pair0("before the flow is measured", "a further length of the same tube, the rod running on through it at the same radius, has been joined end to end to the outlet end, the pump holding the same pressure difference, to add",
               "the telescopic arm of the bench lamp has been drawn out a further stage over the logbook, the lamp head turned down onto the page and its clamp tightened on the arm, to add", "length",
               "Drawing out the telescopic arm of the bench lamp changes only the lamp; the passage, its rod and tube, the pump and the oil keep their values.",
               ("no slip on the rod and on the tube", "far below the value at which the flow turns turbulent"), "The R sentence refers to the passage and to the flow before the context introduces them."),
        _pair1("before the flow is measured", "the passage", "joined to a further length of the same tube, the rod running on through it at the same radius, the pump holding the same pressure difference, to add", "length",
               ("no slip on the rod and on the tube", "far below the value at which the flow turns turbulent"),
               "The further length had been joined to the passage on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further length of the same tube with the rod running on through it at the same radius, joined end to end to the outlet end with no step, the pump holding the same pressure difference "
          "(the base states the length of the passage when today's session begins; the question counts the whole passage); the pair-0 D draws out the telescopic arm of the bench lamp over the logbook (wave-12 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S509 --------------------------------------------------------------------------------------------------------------------------

S509 = _spec(
    "S509", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(13.0, 19.0, 36.0), heldout_values=(17.0, 23.0),
    relevant=rv.RelevantWiring("h1", "add", "A further depth of the same upper oil, at the same temperature, poured on top and coming to rest, adds its depth to the depth of the upper oil, so h1 becomes h1 + q."),
    scene_clause="A shipping crate on the floor beside the bench is being packed for the oscilloscope that goes back to the store, and the chips in it are too shallow.",
    scene_object_rationale="A shipping crate on the floor beside the bench holds no oil of the experiment and has no connection with the cylinder; tipping a further depth of packing chips into it changes only the crate.",
    scene_refs=("shipping crate",), target_terms=("ball", "oil", "layer", "cylinder", "steel", "sink", "upper", "lower"),
    pairs=(
        _pair0("before the ball is released", "a further depth of the same upper oil, at the same temperature, has been poured on top, the oil coming to rest, to add",
               "a further depth of packing chips has been tipped into the shipping crate beside the bench, the oscilloscope settling into them, to add", "depth",
               "Tipping a further depth of packing chips into the shipping crate changes only the crate; the cylinder, its two oils and the ball keep their values.",
               ("far below one", "terminal speed almost at once"), "The R sentence refers to the ball and to its release before the context introduces them."),
        _pair1("before the ball is released", "the cylinder", "topped up with a further depth of the same upper oil, at the same temperature, the oil coming to rest, to add", "depth",
               ("far below one", "terminal speed almost at once"),
               "The further depth had been poured on top on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further depth of the same upper oil poured on top at the same temperature before the ball is released (the base states the depth of the upper oil when today's session begins; the "
          "question counts the whole depth of the upper oil as it stands when the ball is released); the pair-0 D tips a further depth of packing chips into a shipping crate beside the bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S510 --------------------------------------------------------------------------------------------------------------------------

S510 = _spec(
    "S510", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(2.0, 4.0, 5.5), heldout_values=(3.0, 4.5),
    relevant=rv.RelevantWiring("h", "add", "A further layer of the same oil, at the same temperature, run onto the top of the film joins it and the film settles to a steady flow of the greater thickness, so h becomes h + q."),
    scene_clause="The soft liners on the jaws of the bench vice have worn thin and slip on small parts.",
    scene_object_rationale="A bench vice holds no oil and has no connection with the plate; gluing a further strip of leather over its worn liners changes only the vice.",
    scene_refs=("bench vice",), target_terms=("film", "plate", "oil", "layer", "flow", "mass", "incline"),
    pairs=(
        _pair0("before the flow is measured", "a further layer of the same oil, at the same temperature, has been run onto the top of the film, which settles to a steady flow, to add",
               "a further strip of leather has been glued over the worn liner on each jaw of the bench vice, pressed flat along its length, to add", "thickness",
               "Gluing a further strip of leather over the worn liners of the bench vice changes only the vice; the plate, its oil, the slope and the temperature keep their values.",
               ("whose shear is negligible", "does not slip on the plate"), "The R sentence refers to the film and to the flow before the context introduces them."),
        _pair1("before the flow is measured", "the plate", "given a further layer of the same oil, at the same temperature, run onto the top of the film, which settles to a steady flow, to add", "thickness",
               ("whose shear is negligible", "does not slip on the plate"),
               "The further layer had been run onto the film on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b11: R is a further layer of the same oil run onto the top of the film, which settles to a steady flow of the greater thickness (the base states the thickness when today's session begins; the "
          "question counts the whole layer as it stands when the flow is measured); the pair-0 D glues a further strip of leather over the worn liners on the jaws of a bench vice (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S501, S502, S503, S504, S505, S506, S507, S508, S509, S510)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S502": "Newton's quadratic drag against Stokes' law: with the kinematic viscosity small, so that the Reynolds number 2 r v/nu is far above one and below the drag crisis of a smooth sphere, the drag is "
            "one half Cd rho A v^2, independent of the viscosity; with the kinematic viscosity so large that the Reynolds number is far below one, the drag is Stokes' 6 pi mu r v with mu = rho nu",
    "S504": "fully rough turbulent friction against laminar friction: with the kinematic viscosity small, so that the roughness Reynolds number ks u*/nu is far above the value at which the friction factor loses its "
            "dependence on viscosity, the friction factor depends only on D/ks; with the kinematic viscosity so large that the Reynolds number v D/nu is far below the value at which pipe flow turns turbulent, the "
            "pressure drop is the Poiseuille value 32 mu L v/D^2",
    "S506": "rough turbulent flow against laminar sheet flow: with the kinematic viscosity small, so that the Reynolds number q/nu of the channel is large, Manning's law gives a specific energy independent of the viscosity; with "
            "the kinematic viscosity so large that q/nu is a few units, the flow is a laminar sheet and its depth is (3 nu q/(g S))^(1/3)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S501": "The flow rate follows from the pressure difference, the bore, the length and the viscosity, all of which survive; the density of the oil does not enter a relation, and nothing is carried through a "
            "relation and then cancelled.",
    "S502": "The drag follows from the radius, the speed, the density and the drag coefficient, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S503": "The time follows from the radius, the two densities, the viscosity, g and the depth, all of which survive; the mass of the grain does not enter a relation as such, and nothing is carried through a "
            "relation and then cancelled.",
    "S504": "The pressure drop follows from the flow rate, the bore, the roughness, the length and the density, all of which survive; the viscosity of the water does not enter a relation, because the fully rough "
            "friction factor is independent of it, and nothing is carried through a relation and then cancelled.",
    "S506": "The speed follows from the discharge, the width, the slope and the Manning coefficient, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S507": "The depth after the jump follows from the depth upstream, the gap, the contraction coefficient and g, all of which survive; the width of the channel does not enter a relation, and nothing is carried "
            "through a relation and then cancelled.",
    "S508": "The flow rate follows from the two radii, the length, the pressure difference and the viscosity, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S509": "The time follows from the radius and density of the ball, the densities, viscosities and depths of the two oils and g, all of which survive; no further quantity enters a relation and then cancels for a "
            "physical reason.",
    "S510": "The mass flow rate follows from the thickness, the slope, the density, the viscosity, the width and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S501": "Poiseuille's law holds while the flow is laminar, a condition on the Reynolds number, which involves the density of the oil that the base does not state; the base states the laminar regime in words, "
            "and no independent quantity of the problem selects another law with a closed form in the stated quantities (the turbulent law needs the density and a friction law).",
    "S503": "Stokes' law holds while the Reynolds number of the grain is far below one, a condition on the stated radius, densities and viscosity and not on an independent quantity; the base states the regime, and the "
            "Newton law of a grain that violated it would need a drag coefficient that is not an input of the problem.",
    "S505": "The head of the pump follows from the stated Darcy friction factor for the whole pipe; the friction factor is an input and not a function of an independent quantity, and the base states that the flow is "
            "turbulent, so no independent quantity selects another law.",
    "S507": "The jump forms only while the Froude number of the jet is above one, a condition on the stated depth, gap and contraction coefficient and not on an independent quantity; for a Froude number below one there "
            "is no jump and the premise is contradicted, not a different closed form for the same quantity.",
    "S508": "The annulus law holds while the flow is laminar, a condition on the Reynolds number, which involves the density of the oil that the base does not state; the base states the laminar regime in words, and no "
            "independent quantity of the problem selects another law with a closed form in the stated quantities.",
    "S509": "Stokes' law holds in each oil while the Reynolds number of the ball is far below one, a condition on the stated radius, densities and viscosities and not on an independent quantity; the base states the "
            "regime, and the Newton law of a ball that violated it would need a drag coefficient that is not an input of the problem.",
    "S510": "The film law holds while the Reynolds number of the layer is below the value at which waves appear, a condition on the stated thickness, slope, density and viscosity and not on an independent quantity; "
            "the base states the regime, and a wavy or turbulent film has no closed form in the quantities of the problem.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S501": (("what volume flow rate of oil does the line carry", "volume flow rate of oil"), ("Q", "Qv", "flow")),
    "S502": (("what drag force acts on the buoy", "drag force"), ("F", "Fd", "drag")),
    "S503": (("how long does the grain take", "take to sink"), ("t", "T", "time")),
    "S504": (("by how much does the pressure at the inlet end", "pressure at the inlet end of the pipe exceed"), ("dpp", "dp", "pressure")),
    "S505": (("what head must the pump add", "head must the pump add"), ("H", "h", "head")),
    "S506": (("what is the specific energy of the flow", "specific energy of the flow"), ("E", "e", "energy")),
    "S507": (("what is the depth of the water just after the jump", "depth of the water just after the jump"), ("y2", "y", "depth")),
    "S508": (("what volume flow rate of oil passes through the passage", "volume flow rate of oil"), ("Q", "Qv", "flow")),
    "S509": (("how long does the ball take", "take to sink"), ("T", "t", "time")),
    "S510": (("what mass flow rate of oil goes down the plate", "mass flow rate of oil"), ("md", "mdot", "m")),
}
