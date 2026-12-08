"""M500 phase 4, batch b02: v2.1 role-by-value specifications for the new structures S411 to S420 (electromagnetism: inductance, induction, forces on
currents, eddy-current braking; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z of the two-judge
review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is chosen first and is an ADDED separate entity that the base names
  as a part stated "when today's session begins" (a further length of winding, rod, cable, wire or fibre joined on; an extra mass of insulating plastic on
  the bare frame or the bare rod) or, for S413 only, the current of a wire raised by a further amount in the pattern that both judges admitted for S336
  ("During the session, before the force is measured, the current in the wire has been raised by a further ...", with the steady current stated in the base);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, has a
  job in the measurement, is of another type than the target and cannot carry charge or current and is not magnetic (lesson T: a wooden folding rule
  with plastic hinges, a nylon plumb line with a glass bob, a glass thermometer on a nylon cord, a clear plastic water level, a wooden tripod with a
  plastic screen, a plastic tape measure, a glass thermometer on a wooden stand, a glass beaker of water on a wooden shelf, a plastic scale on a wooden
  stand; for the one current R of S413 a reference coil in a closed mu-metal box far away). Each receives an ordinary, purposeful action of the size of
  the R value, and a different object is used in every structure of the batch. A same-object D (pair 1, `same_object_other_event`: "On an earlier
  day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts
  within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, an extra ... has been <joined>", R1 "During the session, before X, <target> has been <joined> ...",
  D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence, no "initially" on a
  value that R changes (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the length of the two straight leads of the bent wire (S413: their
  forces are equal and opposite) and the length of the solenoid (S414: the field is mu0 N I over the length with N = n times the length);
* a K quantity where the physics itself switches law: the radius of the pole faces against the length of the rod (S412) and against the radius of the disc
  (S417), the radius of the solenoid against the radius of the pickup coil (S414: a larger coil would link only the flux of the solenoid), and the length
  of the frame against its stopping distance (S416: braking ceases once the whole frame is in the field). K_out is infeasible in each case because the base
  states the regime (the field covers the whole sweep, the coil lies wholly inside, the trailing side is outside the field at rest).

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and
not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b02 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b02)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S411 --------------------------------------------------------------------------------------------------------------------------

S411 = _spec(
    "S411", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(15.0, 22.0, 38.0), heldout_values=(18.0, 31.0),
    relevant=rv.RelevantWiring("l", "add", "Winding of the same kind, with the same turns in each metre, wound on at one end lengthens the winding, so l becomes l + q."),
    scene_clause="A camera on a wooden tripod stands on the bench behind the meter that reads the inductance, on the side away from the apparatus, and films the dial for the record.",
    scene_object_rationale="The camera on its wooden tripod stands behind the meter, on the side away from the apparatus, and only films the dial; moving it farther "
                           "from the meter takes it farther from the winding and does not touch the winding, so the winding keeps its length and its turns in each metre.",
    scene_refs=("camera",), target_terms=("winding", "solenoid", "tube", "turns", "coil"),
    pairs=(
        Pair("p0", "During the session, before the inductance is measured, {relation} {value} {unit}.", "more winding has been wound on at one end, lengthening it by",
             "the camera has been moved farther from the meter by", CO,
             "Moving the camera farther from the meter changes the camera only; the winding keeps its length and turns in each metre, and there is no "
             "magnetic material near it.", ("long compared with the radius", "no magnetic material"), "a short distance",
             before_context_reason="The R sentence refers to 'the winding' and to the inductance before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same winding.",
             "During the session, before the inductance is measured, the winding has been lengthened at one end by",
             "On an earlier day, for one run, the winding had been lengthened at one end by", EVENT,
             "The winding had been lengthened by the extra length on an earlier day, for one run; when today's session begins the winding is as described for the start of today's session.",
             ("long compared with the radius", "no magnetic material"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is more of the same winding wound on at one end (the base states the length of the winding at the start of "
          "the run); the pair-0 D moves a filming camera farther from the meter (wave-8 round 3: the magnifier moved from the meter was rated artificial); no C and no K (see NO_C, NO_K).")

# --- S412 --------------------------------------------------------------------------------------------------------------------------

S412_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the pole faces", "length", "cm", (16.0, 19.0, 23.0), "The radius of the pole faces of the magnet {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > L", "B*n*q**2/2", 6.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the gap covers the whole circle that the rod sweeps; pole faces smaller than the length of the rod would leave the outer part of the "
        "rod in zero field and contradict that statement."),
    (17.5, 21.0))

S412 = _spec(
    "S412", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(2.5, 4.0, 6.5), heldout_values=(3.2, 5.2),
    relevant=rv.RelevantWiring("L", "add", "A piece of the same rod screwed on to the free end lengthens the rod, so L becomes L + q."),
    conditional=S412_K,
    scene_clause="A plastic-framed glass mirror on a wooden stand lets the observer read the dial of the voltmeter from the side.",
    scene_object_rationale="The glass mirror in its plastic frame and the wooden stand carry no current and are not magnetic; moving the stand farther from the dial puts no "
                           "force or emf on the rod, so the length of the rod and the field are as stated.",
    scene_refs=("mirror",), target_terms=("rod", "axle", "voltmeter", "pole faces", "magnet"),
    pairs=(
        Pair("p0", "During the session, before the voltmeter is read, {relation} {value} {unit}.", "a piece of the same rod has been screwed on, lengthening it by",
             "the mirror stand has been moved farther from the dial by", CO,
             "Moving the mirror stand farther from the dial changes the mirror only; the rod keeps its length, and the rate of turning and the field are as stated.",
             ("constant rate", "negligible current"), "a short distance",
             before_context_reason="The R sentence refers to 'the rod' and to the voltmeter before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same rod.",
             "During the session, before the voltmeter is read, the rod has been lengthened by screwing on",
             "On an earlier day, for one run, the rod had been lengthened by screwing on", EVENT,
             "The rod had been lengthened by the extra piece on an earlier day, for one run; when today's session begins the rod has the length it has when today's session begins.",
             ("constant rate", "negligible current"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is an extra piece of the same rod screwed on at its free end (the base states the length of the rod at the "
          "start of today's session); K is the radius of the pole faces (larger than the rod: the rod sweeps only the uniform field; the foil is the emf if the field covered "
          "only the radius q); no C (see NO_C).")

# --- S413 --------------------------------------------------------------------------------------------------------------------------

S413_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of each lead", "length", "cm", (14.0, 25.0, 48.0),
        "Each of the two straight leads {relation} {value} {unit} long.", (P("c0", "is"), P("c1", "is found to be")),
        "B*I*q + B*I*(2*s/pi) - B*I*q",
        ("the force on one straight lead of length q is B I q, and the force on the other lead is B I q the other way",
         "the force on the semicircle is B I times its diameter 2 s / pi"),
        "B*I*(2*s/pi + 2*q)", nonnumeric_fill="a known length"),
    "standard", "That the net force on a current-carrying wire in a uniform field depends only on the vector from one end to the other, so that two equal parallel "
                "leads carrying the current in opposite directions add nothing, is standard in magnetostatics but not a headline fact.", (18.0, 33.0))

S413 = _spec(
    "S413", quantity_phrase="an extra current", quantity_type="current", unit="A", values=(3.7, 6.1, 9.2), heldout_values=(4.5, 7.7),
    relevant=rv.RelevantWiring("I", "add", "A further current q makes the current in the wire I + q, and the net force is proportional to it."),
    cancelling=S413_C,
    scene_clause="A reference coil, used to check the ammeter that reads the current in the wire, is wired to a supply of its own and sits inside a closed mu-metal box "
                 "at the far end of the laboratory, and its magnetic field outside the box is negligible.",
    scene_object_rationale="The reference coil carries a current of its own on its own supply, which does not flow in the wire; it is enclosed in a closed mu-metal box "
                           "far from the wire, as the scene states, so its magnetic field at the wire is negligible and the current in the wire and the force on it keep their "
                           "stated values.",
    scene_refs=("reference coil",), target_terms=("the wire", "leads", "semicircle"),
    pairs=(
        Pair("p0", "During the session, before the force is measured, the current in {relation} has been increased by a further {value} {unit}.", "the wire", "the reference coil", CO,
             "Raising the current in the shielded reference coil changes that coil only; the wire carries the stated current.",
             ("steady current", "uniform steady magnetic field"), "small amount",
             before_context_reason="The R sentence refers to 'the wire' and to the force before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.", "During the session, before the force is measured, the current in the wire has been",
             "On an earlier day, for one run, the current in the wire had been", EVENT,
             "The current was raised on an earlier day, for one run, which is over; when today's session begins, the wire carries the stated current.",
             ("steady current", "uniform steady magnetic field"), "small amount"),
    ),
    notes="M500 phase 4 b02: R is a further current in the wire (the pattern admitted for S336, with the current stated as steady); C is the length of the two equal "
          "straight leads (their forces are equal and opposite); no K (see NO_K).")

# --- S414 --------------------------------------------------------------------------------------------------------------------------

S414_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of the solenoid", "length", "m", (0.9, 1.5, 2.2), "The solenoid {relation} {value} {unit} long.",
        (P("c0", "is"), P("c1", "is found to be")),
        "mu0*(n*q/q)*(Lw/(2*pi*r2))*pi*r2**2*Ifin/dt",
        ("the solenoid of length q has n q turns, so it carries n q turns of current I", "the field inside is mu0 (n q) I over the length q"),
        "(n*q)*mu0*n*(Lw/(2*pi*r2))*pi*r2**2*Ifin/dt", nonnumeric_fill="a known length"),
    "standard", "That the field inside a long solenoid depends on the turns in each metre and not on how long the solenoid is, because the total number of turns "
                "and the length enter as a ratio, is standard but not a headline fact.", (1.7, 1.9))

S414_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the solenoid", "length", "cm", (3.0, 3.6, 4.4), "The radius of the solenoid {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > r2", "mu0*n*(Lw/(2*pi*r2))*pi*q**2*Ifin/dt", 1.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the pickup coil lies wholly inside the solenoid; a solenoid of smaller radius than the turns of the coil would contradict that "
        "statement, and then only the flux inside the solenoid would link the coil."),
    (3.3, 4.1))

S414 = _spec(
    "S414", quantity_phrase="a further length", quantity_type="length", unit="m", values=(2.7, 4.3, 6.5), heldout_values=(3.2, 5.2),
    relevant=rv.RelevantWiring("Lw", "add", "Wire of the same kind wound on as more turns lengthens the wire of the pickup coil, so Lw becomes Lw + q."),
    cancelling=S414_C, conditional=S414_K,
    scene_clause="The reading of the voltmeter is carried to a laptop along a glass fibre-optic link.",
    scene_object_rationale="The glass fibre-optic link only carries the reading of the voltmeter to the laptop; it is glass, so it carries no current and is not magnetic, "
                           "and adding optical fibre to it changes nothing about the coils, the current or the field, so they are as stated.",
    scene_refs=("fibre-optic link",), target_terms=("pickup coil", "coil", "wire", "solenoid", "voltmeter"),
    pairs=(
        Pair("p0", "During the session, before the emf is read, an extra {value} {unit} {relation}.", "of the same wire has been wound on as more turns of the coil",
             "of optical fibre has been added to the fibre-optic link to the laptop", CO,
             "Adding optical fibre to the fibre-optic link changes the link only; the pickup coil keeps its wire and radius, and the solenoid and its current are as stated.",
             ("much longer than its radius", "no magnetic material"), "length",
             before_context_reason="The R sentence refers to 'the coil' and to the emf before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same wire as more turns.",
             "During the session, before the emf is read, the pickup coil has been wound with",
             "On an earlier day, for one run, the pickup coil had been wound with", EVENT,
             "The pickup coil had been wound with the extra wire on an earlier day, for one run; when today's session begins it has the wire it has when today's session begins.",
             ("much longer than its radius", "no magnetic material"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is an extra length of the same wire wound on to the pickup coil as more turns (the base states the wire of the "
          "coil when today's session begins); C is the length of the solenoid (not in the base); K is the radius of the solenoid (larger than the turns of the pickup coil; "
          "the foil is the emf if the coil were wider than the solenoid, when only the flux of the solenoid links it).")

# --- S415 --------------------------------------------------------------------------------------------------------------------------

S415 = _spec(
    "S415", quantity_phrase="a further length", quantity_type="length", unit="m", values=(1.6, 2.7, 4.2), heldout_values=(2.1, 3.4),
    relevant=rv.RelevantWiring("l", "add", "Cable of the same kind joined on in series carries the same current, so the length of the cable becomes l + q."),
    scene_clause="A water level, a clear plastic tube part-filled with water, lies on the bench to check that the bench is level.",
    scene_object_rationale="The clear plastic tube and the water in it carry no current and hold no magnetic material, and the outer conductor of the cable carries the "
                           "return current, so the magnetic field is zero outside the cable; joining more tube to the water level changes the water level only, so the cable "
                           "and its field are as stated.",
    scene_refs=("water level",), target_terms=("cable", "conductor", "gap", "current"),
    pairs=(
        Pair("p0", "During the session, before the stored energy is found, an extra {value} {unit} {relation}.", "of the same cable has been joined on in series at its far end",
             "of clear tubing has been joined on to the water level, to span the bench", CO,
             "Joining more tube to the water level changes the water level only; the cable keeps its stated length, and the field in its gap is as stated.",
             ("steady current", "no magnetic material"), "length",
             before_context_reason="The R sentence refers to 'the cable' and to the stored energy before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same cable.",
             "During the session, before the stored energy is found, the cable has been extended in series by",
             "On an earlier day, for one run, the cable had been extended in series by", EVENT,
             "The cable had been lengthened by the extra length on an earlier day, for one run; when today's session begins the cable has the length it has when today's session begins.",
             ("steady current", "no magnetic material"), "length"),
    ),
    notes="M500 phase 4 b02: R is an extra length of the same cable joined on in series (the base states the length of the cable when today's session begins); "
          "no C and no K (see NO_C, NO_K).")

# --- S416 --------------------------------------------------------------------------------------------------------------------------

S416_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the length of the frame", "length", "cm", (32.0, 37.0, 45.0), "The frame {relation} {value} {unit} in the direction of travel.",
        (P("k0", "measures"), P("k1", "has been measured as")),
        "q > x", "q", 10.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the trailing side of the frame is still outside the field when the frame has come to rest; a frame shorter than the stopping distance "
        "would have its trailing side in the field before it stopped, so the braking would cease and the stated situation would not hold."),
    (34.0, 41.0))

S416 = _spec(
    "S416", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(25.0, 40.0, 60.0), heldout_values=(32.0, 50.0),
    relevant=rv.RelevantWiring("m", "add", "Insulating plastic glued to the frame adds its mass to the frame, so m becomes m + q."),
    conditional=S416_K,
    scene_clause="A wooden tripod stands beside the track and holds a plastic screen on which the stopping point is marked.",
    scene_object_rationale="The wooden tripod and its plastic screen stand on the floor beside the track and carry no current; ballast hung from the tripod is carried by the "
                           "floor and puts no force on the frame, so the mass of the frame and the field are as stated.",
    scene_refs=("tripod",), target_terms=("frame", "track", "ramp", "field", "leading side"),
    pairs=(
        Pair("p0", "During the session, before the frame is released, an extra {value} {unit} {relation}.", "of insulating plastic has been glued to the frame",
             "of ballast has been hung from the wooden tripod", CO,
             "Ballast hung from the wooden tripod is carried by the floor and puts no force on the frame; the frame has its stated mass, and the ramp, the track and the "
             "field are as stated.", ("smooth horizontal insulating track", "self-inductance of the frame is negligible"), "mass",
             before_context_reason="The R sentence refers to 'the frame' before the context introduces it."),
        Pair("p1", "{relation} an extra {value} {unit} of insulating plastic.",
             "During the session, before the frame is released, the frame has been loaded with",
             "On an earlier day, for one run, the frame had been loaded with", EVENT,
             "The frame had been loaded with the extra plastic on an earlier day, for one run; when today's session begins nothing else is fixed to the frame and it has its stated mass.",
             ("smooth horizontal insulating track", "self-inductance of the frame is negligible"), "mass"),
    ),
    notes="M500 phase 4 b02: R is an extra mass of insulating plastic glued to the frame (the base states the mass of the frame when today's session begins, with nothing else fixed to it); K "
          "is the length of the frame in the direction of travel (longer than the stopping distance; the foil is the distance at which the braking would end, the "
          "length of the frame, if it were shorter); no C (see NO_C).")

# --- S417 --------------------------------------------------------------------------------------------------------------------------

S417_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the pole faces", "length", "cm", (15.0, 19.0, 22.0), "The radius of the pole faces of the magnet {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > a", "(M*a**2/2)/(B**2*q**4/(4*Rl))*log(1/f)", 7.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the gap covers the whole disc; pole faces smaller than the disc would leave its outer part in zero field and contradict that statement."),
    (16.0, 20.0))

S417 = _spec(
    "S417", quantity_phrase="a further length", quantity_type="length", unit="m", values=(0.6, 1.0, 1.6), heldout_values=(0.7, 1.35),
    relevant=rv.RelevantWiring("lw", "add", "Resistance wire of the same kind added in series lengthens the wire of the coil, so lw becomes lw + q."),
    conditional=S417_K,
    scene_clause="A light gate on a wooden stand, well clear of the magnet, times the disc and sends its signal to a laptop along a glass fibre-optic link.",
    scene_object_rationale="The glass fibre-optic link only carries the signal of the light gate to the laptop; it is glass, so it carries no current and is not magnetic, "
                           "and adding optical fibre to it changes nothing about the disc, the field or the wire, so they are as stated.",
    scene_refs=("fibre-optic link",), target_terms=("disc", "wire", "circuit", "brushes", "axle", "magnet"),
    pairs=(
        Pair("p0", "During the session, before the circuit is closed, an extra {value} {unit} {relation}.", "of the same resistance wire has been added in series to the coil",
             "of optical fibre has been added to the fibre-optic link from the light gate", CO,
             "Adding optical fibre to the fibre-optic link changes the link only; the coil of wire keeps its length, and the disc and the field are as stated.",
             ("self-inductance of the circuit is negligible", "bearings and air exert no torque"), "length",
             before_context_reason="The R sentence refers to 'the coil' and to the circuit before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same resistance wire.",
             "During the session, before the circuit is closed, the coil has been lengthened in series by",
             "On an earlier day, for one run, the coil had been lengthened in series by", EVENT,
             "The coil had been lengthened by the extra wire on an earlier day, for one run; when today's session begins the coil has the length of wire it has when today's session begins.",
             ("self-inductance of the circuit is negligible", "bearings and air exert no torque"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is an extra length of the same resistance wire added in series (the base states the length of the wire at the "
          "start of today's session); K is the radius of the pole faces (larger than the disc; the foil is the time if the field covered only the radius q); no C (see NO_C).")

# --- S418 --------------------------------------------------------------------------------------------------------------------------

S418 = _spec(
    "S418", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(13.0, 24.0, 32.0), heldout_values=(16.0, 29.0),
    relevant=rv.RelevantWiring("l", "add", "Winding of the same kind, with the same turns in each metre, wound on at one end lengthens the winding, so l becomes l + q."),
    scene_clause="A clear plastic safety screen on a wooden stand stands in front of the switch.",
    scene_object_rationale="The clear plastic safety screen and its wooden stand carry no current and are not magnetic; fitting more plastic to the side of the screen changes "
                           "the screen only, so the solenoid, the resistor and the battery are as stated.",
    scene_refs=("safety screen",), target_terms=("winding", "solenoid", "tube", "turns", "battery", "resistor", "circuit"),
    pairs=(
        Pair("p0", "During the session, before the switch is closed, an extra {value} {unit} {relation}.", "of the same winding has been wound on at one end",
             "of clear plastic has been fitted to the side of the safety screen", CO,
             "Fitting more plastic to the side of the safety screen changes the screen only; the winding keeps its length and turns in each metre, and the resistor "
             "and the battery are as stated.", ("long compared with the radius", "no magnetic material"), "length",
             before_context_reason="The R sentence refers to 'the winding' and to the switch before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same winding.",
             "During the session, before the switch is closed, the winding has been lengthened at one end by",
             "On an earlier day, for one run, the winding had been lengthened at one end by", EVENT,
             "The winding had been lengthened by the extra length on an earlier day, for one run; when today's session begins the winding is as described for the start of today's session.",
             ("long compared with the radius", "no magnetic material"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is more of the same winding wound on at one end (the base states the length of the winding at the start of the "
          "run; it raises both the inductance and the resistance of the winding); no C and no K (see NO_C, NO_K).")

# --- S419 --------------------------------------------------------------------------------------------------------------------------

S419 = _spec(
    "S419", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(30.0, 55.0, 70.0), heldout_values=(40.0, 65.0),
    relevant=rv.RelevantWiring("m", "add", "Insulating plastic strapped to the middle of the rod adds its mass to the rod, so m becomes m + q."),
    scene_clause="A wooden board carrying a plastic protractor stands on a wooden base behind the rod to show the angle of the swing.",
    scene_object_rationale="The wooden board, its plastic protractor and its wooden base carry no current and are not magnetic; adding dry sand to the base to steady it "
                           "changes the board only, so the rod, its wires and the field are as stated.",
    scene_refs=("board",), target_terms=("rod", "wires", "swing", "pulse", "field"),
    pairs=(
        Pair("p0", "During the session, before the pulse is sent, an extra {value} {unit} {relation}.", "of insulating plastic has been strapped to the middle of the rod",
             "of dry sand has been added to the base of the wooden board", CO,
             "Adding dry sand to the base of the wooden board changes the board only, which stands apart from the rod; the rod has the mass it has when today's session begins, and the "
             "wires and the field are as stated.", ("hangs level", "does not move appreciably while it lasts"), "mass",
             before_context_reason="The R sentence refers to 'the rod' and to the pulse before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of insulating plastic.",
             "During the session, before the pulse is sent, the rod has been loaded at its middle with",
             "On an earlier day, for one run, the rod had been loaded at its middle with", EVENT,
             "The rod had been loaded with the extra plastic on an earlier day, for one run; when today's session begins nothing else is fixed to the rod and it has its stated mass.",
             ("hangs level", "does not move appreciably while it lasts"), "mass"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is an extra mass of insulating plastic strapped to the middle of the rod (the base states the mass of the rod at "
          "the start of today's session, with nothing else fixed to it, and that the wires hang vertical and parallel at rest, and that the rod hangs at rest with both wires vertical just before the pulse); the claim label is the generic 'a further mass', "
          "which names the plastic of R and the sand of D alike; no C and no K (see NO_C, NO_K).")

# --- S420 --------------------------------------------------------------------------------------------------------------------------

S420 = _spec(
    "S420", quantity_phrase="a further length", quantity_type="length", unit="m", values=(3.5, 5.0, 8.0), heldout_values=(4.0, 6.5),
    relevant=rv.RelevantWiring("Wc", "add", "Wire of the same kind wound on the coil in turns of the same size adds its length to the wire of the coil, so Wc becomes Wc + q "
                                            "and the number of turns grows in proportion."),
    scene_clause="A plastic scale on a wooden stand stands in front of the galvanometer, and the spot of light reflected from the instrument is read on it through a telescope.",
    scene_object_rationale="The plastic scale on its wooden stand only shows where the spot of light falls; it is plastic and wood, so it carries no current and is not magnetic, "
                           "and moving the stand farther from the galvanometer changes nothing about the coil, the field or the fibre, so they are as stated.",
    scene_refs=("scale",), target_terms=("coil", "fibre", "galvanometer", "pole pieces", "mirror", "wire", "turns"),
    pairs=(
        Pair("p0", "During the session, before the current is passed, an extra {value} {unit} {relation}.", "of the same wire has been wound on the coil as more turns",
             "of space has been made between the scale and the instrument, to spread the readings", CO,
             "Moving the stand of the scale farther away changes the position of the scale only; the coil keeps its wire and turns, and the fibre and the field are as stated.",
             ("radial", "elastic limit"), "length",
             before_context_reason="The R sentence refers to 'the coil' and to the current before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same wire as more turns.",
             "During the session, before the current is passed, the coil has been wound with",
             "On an earlier day, for one run, the coil had been wound with", EVENT,
             "The coil had been wound with the extra wire on an earlier day, for one run; when today's session begins the coil has the wire it has when today's session begins.",
             ("radial", "elastic limit"), "length"),
    ),
    notes="M500 phase 4 b02 (repaired after wave 6): R is an extra length of the same wire wound on the coil as more turns, an ordinary change for a galvanometer coil "
          "(the first draft spliced extra length onto a 15-micrometre quartz fibre, which both judges found implausible); the base states the wire of the coil at the "
          "start of today's session; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S411, S412, S413, S414, S415, S416, S417, S418, S419, S420)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S412": "geometry of the field region (the rod sweeps only uniform field while the pole faces are larger than its length; a smaller pole face leaves the "
            "outer part of the rod in zero field and the emf follows B omega q squared over 2)",
    "S414": "flux linked by the pickup coil (the uniform solenoid field links the whole coil only while the solenoid is wider than the coil; a narrower solenoid "
            "links only its own cross-section)",
    "S416": "braking ceases when the frame is wholly in the field (the drag law holds only while a single side cuts the field, which needs the frame to be longer than "
            "its stopping distance)",
    "S417": "geometry of the field region (the whole radius of the disc is in the field only while the pole faces are larger than the disc; otherwise the emf and the "
            "torque follow the radius of the pole faces)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S411": "The inductance does not depend on the current, but the current enters the flux linkage only through the definition of the inductance as flux linkage "
            "per unit current, so a sentence about it would be a bare identity, not a free quantity that enters a relation and then cancels for a physical reason.",
    "S412": "The emf of the rod depends on the field, the rate of turning and the length; none of the quantities of the base can cancel, and a quantity not in the base "
            "(the mass or the thickness of the rod) enters no relation at all.",
    "S415": "The energy depends on the current, the length and the two radii in the logarithm; the relative permeability of a plastic filling would not enter at all, "
            "and the current of the base cannot cancel, so no free quantity enters a relation and then cancels.",
    "S416": "The stopping distance depends on the mass, the speed at the edge, the field, the width and the resistance; none cancels, and the length of the frame is a "
            "regime quantity, not an independent cancelling one.",
    "S417": "The time to a given fraction of the first speed is independent of the first speed, but that independence is the scale invariance of an exponential decay "
            "and any sentence about the first speed would be an identity of the kind 'a fraction of q times q', not a physical cancellation.",
    "S418": "The time to a given fraction of the final current does not depend on the emf of the battery, but a sentence about it would be the identity 'a fraction of "
            "q divided by R, then q divided by R again', not a physical cancellation; no other quantity enters and cancels.",
    "S419": "The rise of the rod depends on the impulse over the mass and on the length of the wires; none of the inputs can cancel and any other quantity (the radius of "
            "the rod, the diameter of the wires) enters no relation.",
    "S420": "The angle depends on every quantity of the base once; the area of a turn, the wire length and the radius of the fibre do not cancel, and a quantity not in "
            "the base (the mass of the coil) enters no relation.",
}
NO_K: dict[str, str] = {
    "S411": "The long-solenoid law is an approximation whose accuracy falls smoothly as the winding gets shorter; there is no sharp regime with a definite "
            "out-of-regime law within the stated model (the winding is stated to be long).",
    "S413": "The force on a wire in a uniform field follows the same law at every current and every size of semicircle; the only regime quantity, the extent of the field, "
            "is stated to cover the whole wire.",
    "S415": "The field in the gap follows Ampere's law at every current and every pair of radii; a regime change such as skin depth belongs to alternating currents, "
            "which the base excludes by stating a steady current.",
    "S418": "The exponential rise follows from the stated constant inductance and resistance; the regimes that would change the law (saturation of an iron core, a "
            "short winding) are excluded by the base, which states no magnetic material and a long winding.",
    "S419": "The pendulum law is used with the exact angle, not the small-angle approximation, and the pulse is stated short compared with the swing, so no regime "
            "quantity with a sharp out-of-regime law remains.",
    "S420": "Within the stated model (radial field, elastic fibre) the law is linear in every quantity; the limit of elasticity of the fibre is stated not to be exceeded, "
            "and a fibre beyond it would have no single law.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S411": (("self-inductance of the whole winding", "self-inductance", "inductance"), ("L", "L_s", "Ls")),
    "S412": (("potential difference does the voltmeter read", "potential difference", "voltmeter"), ("V", "emf", "E")),
    "S413": (("magnitude of the net magnetic force", "net magnetic force", "force"), ("F", "F_net", "Fnet")),
    "S414": (("emf is induced in the whole pickup coil", "emf is induced", "emf"), ("emf", "E", "V")),
    "S415": (("how much energy is stored", "energy is stored", "energy"), ("W", "U", "E")),
    "S416": (("how far has the leading side", "how far", "travelled into the field"), ("x", "d", "s")),
    "S417": (("how long does the disc take", "how long", "time"), ("t", "T", "t_f")),
    "S418": (("how long after the switch is closed", "how long", "time"), ("t", "T", "t_f")),
    "S419": (("largest angle that the supporting wires make", "largest angle", "angle"), ("th", "θ", "theta")),
    "S420": (("through what angle does the coil turn", "angle", "turn"), ("th", "θ", "theta")),
}
