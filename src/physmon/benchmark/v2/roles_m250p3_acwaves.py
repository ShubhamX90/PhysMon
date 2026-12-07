"""M250 phase 3, batch acwaves: v2.1 role-by-value specifications for the new structures S321 to S330 (acoustics and mechanical waves).

Every spec follows `roles_m0v21` (the v2.1 design) and the wording rules 1 to 8 of the earlier waves and the lessons of the two-judge
review (BRIEF_3): one R/D quantity with three study values and two held-out values; a co-present D (pair 0, `other_object_same_scene`)
whose object is introduced by a number-free scene clause in the base context of every cell, is of another type than the target object and
receives an ordinary, purposeful action, and a same-object D (pair 1, `same_object_other_event`: history in an earlier experiment, with
`for one run only` where something is attached) whose R twin names the moment of the question; the same frame, numeral and unit within a
pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene.

* C quantity where the physics supports a real cancellation (S324, S325, S326, S327);
* K quantity where a genuine regime condition of the physics itself exists (S321 listener inside or outside the circle, S327 deep or
  shallow water, S328 cube fully or partly immersed); the kind of regime is recorded in `K_KINDS`. K_out is recorded as infeasible with
  the reason in every case.

`INFEASIBLE` holds the structures that cannot honestly carry the design (S322, S329); `NO_C` and `NO_K` hold the reason a
structure has no C or K quantity.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_acwaves as lw
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
CERT_VERSION = "v2.1"


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, acwaves)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S321 --------------------------------------------------------------------------------------------------------------------------

S321_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the distance of the microphone from the axis of the arm", "length", "m", (2.6, 4.1, 6.4),
        "The microphone {relation} {value} {unit} from the axis of the arm.", (P("k0", "stands"), P("k1", "is placed")),
        "q > r", "f*c/(c - v*q/r) - f*c/(c + v*q/r)", 0.2, nonnumeric_fill="a known distance"),
    _ko("The problem states that the microphone is outside the circle; a microphone inside the circle never has the buzzer moving "
        "straight at it, so the extreme shifts would be those of the component v q / r, and the stated question would be a different one."),
    (3.3, 5.2))

S321 = _spec(
    "S321", quantity_phrase="a further turning rate", quantity_type="angular_frequency", unit="rpm", values=(30.0, 55.0, 90.0),
    heldout_values=(40.0, 70.0),
    relevant=rv.RelevantWiring("rot", "add", "A further turning rate q of the arm makes its rate rot + q, which changes the speed of the "
                                             "buzzer and so the spread of the recorded frequencies."),
    conditional=S321_K,
    scene_clause="A chart recorder with a paper drum traces the signal of the microphone.",
    scene_object_rationale="The paper drum of a chart recorder only draws the paper past the pen; its turning rate changes how stretched "
                           "the trace is and nothing about the arm, the buzzer or the sound that reaches the microphone, so the "
                           "recorded frequencies keep their stated values.",
    scene_refs=("paper drum",), target_terms=("the arm", "buzzer", "microphone"),
    pairs=(
        Pair("p0", "Before the recording is made, the turning rate of {relation} is raised by a further {value} {unit}.", "the arm",
             "the paper drum", CO,
             "Raising the turning rate of the paper drum of the chart recorder changes only how fast the paper is drawn past the pen; "
             "the arm that carries the buzzer keeps its stated turning rate, so the recorded frequencies are the stated ones.", ("the air is still", "outside the circle"),
             "small amount",
             before_context_reason="The R sentence refers to 'the arm' and to the recording before the context introduces either."),
        Pair("p1", "{relation} turned faster by a further {value} {unit}.", "Before the recording is made, the arm is",
             "On an earlier run only, the arm was", EVENT,
             "The arm was turned faster by the further amount on an earlier run only, which is over; in the stated experiment it "
             "turns at the stated rate.", ("the air is still", "outside the circle"), "small amount"),
    ),
    notes="M250 phase 3: R is a further turning rate of the arm; K is the distance of the microphone from the axis (outside the circle, "
          "there is a tangent point towards and away); no C (see NO_C). p3 panel repair: the "
          "co-present object is the paper drum of a chart recorder that traces the microphone signal, whose turning rate is raised for "
          "a reason, in place of an idle potter's wheel (blind rater: artificial D0 and N0, lesson M); pair 1 now reads 'On an earlier "
          "run only' instead of 'In an earlier experiment' (slightly artificial D1 and N1).")

# --- S323 --------------------------------------------------------------------------------------------------------------------------

S323 = _spec(
    "S323", quantity_phrase="a further mass", quantity_type="mass", unit="kg", values=(0.7, 1.4, 2.6), heldout_values=(1.0, 2.3),
    relevant=rv.RelevantWiring("M", "add", "A further mass q on the block makes it M + q, which raises the tension along the whole rope and "
                                           "so the speed of the pulse."),
    scene_clause="A camera on a tripod films the rope from the side, and weights are hung from the hook of the tripod to steady it.",
    scene_object_rationale="The hook of a camera tripod on the floor beside the rope is not attached to the rope; a weight hung from it "
                           "only steadies the tripod, so the tension of the rope and the travel time of the pulse keep their stated "
                           "values.",
    scene_refs=("hook of the tripod",), target_terms=("the block", "rope", "pulse"),
    pairs=(
        Pair("p0", "Before the pulse is sent, a further {value} {unit} of lead is hung from {relation}.", "the block", "the hook of the tripod", CO,
             "Lead hung from the hook of the tripod steadies the tripod only; the block at the lower end of the rope keeps its "
             "stated mass, so the tension and the travel time are the stated ones.", ("hangs at rest", "inextensible"), "small amount",
             before_context_reason="The R sentence refers to 'the block' and to the pulse before the context introduces either."),
        Pair("p1", "{relation} a further {value} {unit} of lead hung from it.",
             "Before the pulse is sent, the block has", "On an earlier run only, the block had", EVENT,
             "The block had the further lead hung from it on an earlier run only, which is over; in the stated run it carries nothing beyond its "
             "stated mass.", ("hangs at rest", "inextensible"), "small amount"),
    ),
    notes="M250 phase 3: R is a further mass on the block; no C and no K (see NO_C, NO_K). p3 panel repair: the co-present object is the "
          "hook of a camera tripod that films the rope, from which weights are hung to steady it, in place of an idle bucket of sand "
          "(blind rater: artificial D0 and N0, lesson M); the further lead is hung from the block, a separate piece beyond the stated "
          "2 kg, and pair 1 reads 'On an earlier run only, the block had ...' instead of the informal 'got ... tied to it'.")

# --- S324 --------------------------------------------------------------------------------------------------------------------------

_K2 = "omega*sqrt(rho*pi*d2**2/(4*T))*q"
S324_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the distance from the knot at which the power is read", "length", "m", (0.35, 0.80, 1.45),
        "The power {relation} {value} {unit} along the thick string from the knot.",
        (P("c0", "is read at a point"), P("c1", "is measured at a point")),
        f"P0*4*Z1*Z2/((Z1 + Z2)**2 + Xm**2)*(cos({_K2})**2 + sin({_K2})**2)",
        ("the wave on the thick string is a travelling wave of unchanged amplitude with phase k q",
         "the power it carries is proportional to the square of its amplitude, cos^2(k q) + sin^2(k q) times the transmitted power"),
        f"Pt*cos({_K2})**2", nonnumeric_fill="a known distance"),
    "uncommon", "That a steady travelling wave on a lossless string carries the same power at every point is true, but it is rarely "
                "stated as a result of the junction problem.", (0.55, 1.5))

S324 = _spec(
    "S324", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(0.4, 0.7, 1.9), heldout_values=(0.6, 1.45),
    relevant=rv.RelevantWiring("m", "add", "A further mass q on the bead makes it m + q, which raises the impedance m omega of the bead and "
                                           "so lowers the power carried on."),
    cancelling=S324_C,
    scene_clause="A laboratory balance on the bench beside the strings is used to weigh out the solder for the beads.",
    scene_object_rationale="A laboratory balance on the bench is an instrument of its own, not touching the strings; solder put on its "
                           "pan changes the balance only, so the bead at the knot and the power carried on keep their stated "
                           "values.",
    scene_refs=("laboratory balance",), target_terms=("the bead", "knot", "strings", "wave"),
    pairs=(
        Pair("p0", "Before the wave is sent, a further {value} {unit} of solder is {relation}.", "stuck on the bead at the knot",
             "put on the pan of the laboratory balance", CO,
             "Solder placed on the pan of a laboratory balance changes the balance only; the bead at the knot keeps its stated mass, so the power "
             "carried on is the stated one.", ("acts as a point mass", "nothing returns"), "amount",
             before_context_reason="The R sentence refers to 'the bead at the knot' and to the wave before the context introduces them."),
        Pair("p1", "{relation} given a further {value} {unit} of solder.",
             "Before the wave is sent, the bead has been", "On an earlier run only, the bead had been", EVENT,
             "The bead had the further solder stuck on it on an earlier run only, which is over; in the stated run it has only its stated mass.",
             ("acts as a point mass", "nothing returns"), "amount"),
    ),
    notes="M250 phase 3: R is a further mass on the bead; C is the point on the thick string at which the power is read (a travelling "
          "wave carries the same power everywhere); no K (see NO_K). p3 panel repair: the co-present object is a laboratory balance "
          "that checks the masses of beads and is calibrated with small masses on its pan, in place of a kitchen scale with no job "
          "(blind rater: artificial D0 and N0, lesson M); R now reads 'is loaded with a further 0.7 g' and pair 1 'On an earlier run "
          "only, the bead had ...' instead of 'got ... stuck on it'; C reads 'is read at a point' against 'is measured at a point' "
          "(slightly artificial 'at a position'). p3 w2 repair: the balance weighs out the solder for the beads, so putting a further "
          "amount of solder on its pan has a purpose, and R, D and N all speak of solder (the added entity is named, lesson U; blind "
          "rater: loading a balance pan was pointless D0 and N0); the numeral-free fill is 'amount' (a further amount of solder).")

# --- S325 --------------------------------------------------------------------------------------------------------------------------

S325_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the cross-section area of the rail", "area", "cm^2", (55.0, 70.0, 85.0), "The rail {relation} {value} {unit}.",
        (P("c0", "has a cross-sectional area of"), P("c1", "has a cross-section of")),
        "d/c - d/sqrt((E*q)/(rho*q))",
        ("the stiffness of a piece of rail of length l is E q / l", "the mass of that piece is rho q l",
         "the pulse speed is sqrt(stiffness x length squared / mass), which is sqrt(E / rho)"),
        "d/c - d/sqrt(E*q/rho)", nonnumeric_fill="a known area"),
    "standard", "That the speed of a longitudinal pulse in a rod does not depend on its cross-section follows from stiffness and mass "
                "both being proportional to it; it is taught but not a headline fact.", (62.0, 74.0))

S325 = _spec(
    "S325", quantity_phrase="a further distance", quantity_type="length", unit="m", values=(140.0, 260.0, 450.0),
    heldout_values=(190.0, 310.0),
    relevant=rv.RelevantWiring("d", "add", "A further distance q along the track makes the distance of the listener from the struck end "
                                           "d + q, which lengthens both travel times and so the gap."),
    cancelling=S325_C,
    scene_clause="A camera trolley beside the track films the rail.",
    scene_object_rationale="A camera trolley beside the track is not in contact with the rail and is not the listener; where it goes "
                           "changes nothing about the rail or the listener, so the distance of the listener and the gap keep their "
                           "stated values.",
    scene_refs=("camera trolley",), target_terms=("the listener", "rail", "hammer"),
    pairs=(
        Pair("p0", "Before the blow is struck, {relation} goes a further {value} {unit} along the track away from the hammer.", "the listener", "the camera trolley", CO,
             "A camera trolley that goes on along the track beside the rail changes the trolley's own position only; the listener at the rail keeps the stated "
             "distance from the struck end, so the gap is the stated one.", ("still air", "much thinner than the pulse"), "small amount",
             before_context_reason="The R sentence refers to 'the listener' and to the blow before the context introduces either."),
        Pair("p1", "{relation} gone a further {value} {unit} along the track away from the hammer.", "Before the blow is struck, the listener has",
             "On an earlier occasion only, the listener had", EVENT,
             "The listener had gone the further distance along the track on an earlier occasion only, which is over; in the stated "
             "case the listener is at the stated distance.", ("still air", "much thinner than the pulse"), "small amount"),
    ),
    notes="M250 phase 3: R is a further distance of the listener along the track; C is the cross-section of the rail (stiffness and mass "
          "scale together); no K (see NO_K). p3 panel repair: the C explanation now gives the pulse speed as sqrt(stiffness x length "
          "squared / mass), which is dimensionally a speed and equals sqrt(E / rho) (both judges, high); the co-present object is a "
          "camera on a trolley that films the rail, in place of a cyclist whose small ride had no purpose (blind rater: artificial "
          "N0, lesson M); pair 1 reads 'On an earlier occasion only' (lesson Q, slightly artificial D1 and N1).")

# --- S326 --------------------------------------------------------------------------------------------------------------------------

S326_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the area of the diaphragm of the microphone", "area", "cm^2", (1.8, 2.8, 4.4), "The diaphragm of the microphone {relation} {value} {unit}.",
        (P("c0", "has an area of"), P("c1", "covers")),
        "((eta*p1/(2*pi*r1**2) + eta*p2/(2*pi*r2**2))*q)/q",
        ("the sound power that falls on the diaphragm is the intensity times its area q",
         "the intensity is the power received divided by the area q"),
        "(eta*p1/(2*pi*r1**2) + eta*p2/(2*pi*r2**2))*q", nonnumeric_fill="a known area"),
    "standard", "That the intensity is the same however large the receiving area is follows from its definition as power per area; it "
                "is taught but not a headline fact.", (2.3, 3.6))

S326 = _spec(
    "S326", quantity_phrase="a further distance", quantity_type="length", unit="m", values=(4.5, 9.0, 14.0), heldout_values=(6.0, 11.0),
    relevant=rv.RelevantWiring("r2", "add", "A further distance q makes the distance of the second loudspeaker from the microphone r2 + q, "
                                            "which weakens its intensity as the inverse square of the distance."),
    cancelling=S326_C,
    scene_clause="A photographer has set a camera on a tripod in the field beside the loudspeakers.",
    scene_object_rationale="A camera on a tripod is a piece of equipment of its own and gives off no sound; where the photographer puts it changes "
                           "nothing about the loudspeakers or the microphone, so the intensity keeps its stated value.",
    scene_refs=("tripod",), target_terms=("loudspeaker", "microphone"),
    pairs=(
        Pair("p0", "Before the reading is taken, {relation} is moved a further {value} {unit} away from the microphone.", "the second loudspeaker",
             "the photographer's tripod", CO,
             "A tripod that is moved farther away changes the tripod's own position only; the second loudspeaker stays at the stated "
             "distance from the microphone, so the intensity is the stated one.", ("hard ground", "does not absorb"), "small amount",
             before_context_reason="The R sentence refers to 'the second loudspeaker' and to the reading before the context introduces them."),
        Pair("p1", "{relation} moved a further {value} {unit} away from the microphone.", "Before the reading is taken, the second loudspeaker has been",
             "In an earlier experiment, the second loudspeaker had been", EVENT,
             "The second loudspeaker had been moved the further distance in an earlier experiment, which is over; in the stated "
             "experiment it stands at the stated distance.", ("hard ground", "does not absorb"), "small amount"),
    ),
    notes="M250 phase 3: R is a further distance of the second loudspeaker; C is the area of the diaphragm of the microphone (intensity "
          "is power per area); no K (see NO_K).")

# --- S327 --------------------------------------------------------------------------------------------------------------------------

S327_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the density of the sea water", "density", "kg/m^3", (1018.0, 1024.0, 1029.0), "The sea water {relation} {value} {unit}.",
        (P("c0", "has a density of"), P("c1", "has a mean density of")),
        "D/(sqrt(q*g*k/q)/(2*k))",
        ("the restoring force per unit area for a surface displacement y is q g y, and the water that moves with the surface has an effective mass per unit area q / k",
         "omega^2 = (q g y) / ((q / k) y) = g k, and the group speed is omega / (2 k)"),
        "D/(sqrt(g*k*q)/(2*k))", nonnumeric_fill="a known density"),
    "standard", "That the speed of deep-water gravity waves does not depend on the density of the water is classical; it is stated in "
                "many texts but is not the first result a solver recalls.", (1021.0, 1026.0))

S327 = _spec(
    "S327", quantity_phrase="a further distance", quantity_type="length", unit="km", values=(240.0, 520.0, 900.0),
    heldout_values=(360.0, 700.0),
    relevant=rv.RelevantWiring("D", "add", "A further distance q makes the distance of the storm centre D + q, which lengthens the "
                                           "travel time in proportion."),
    cancelling=S327_C,
    scene_clause="A weather ship that records the height of the swell steams over the ocean beside the path of the swell.",
    scene_object_rationale="A weather ship that records the swell is a vessel of its own, small against the swell; where it steams changes "
                           "nothing about the storm or the swell, so the travel time keeps its stated value.",
    scene_refs=("weather ship",), target_terms=("storm", "swell", "coast"),
    pairs=(
        Pair("p0", "Before the swell sets out, {relation} a further {value} {unit} out to sea.", "the storm centre drifts",
             "the weather ship steams", CO,
             "A weather ship that steams farther out changes the ship's own position only; the storm that raised the swell stays "
             "where it is stated, so the travel time is the stated one.", ("much deeper than the wavelength", "negligible"), "small amount",
             before_context_reason="The R sentence refers to 'the storm centre' and to the swell before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} out to sea.", "Before the swell sets out, the storm centre has drifted",
             "On an earlier occasion only, the storm centre had drifted", EVENT,
             "The storm centre had drifted the further distance farther out on an earlier occasion only, which is over; in the stated case the "
             "storm is centred at the stated distance.", ("much deeper than the wavelength", "negligible"), "small amount"),
    ),
    notes="M250 phase 3: R is a further drift of the storm centre outwards; C is the density of the sea water (it cancels from omega^2); "
          "no K (see NO_K). p3 panel repair: the K quantity (depth of the ocean, deep-water regime) is dropped because its "
          "out-of-regime reference D / sqrt(g q) holds only for shallow water and not for the general case q < lambda / 2 (GPT, high); "
          "the C explanation now gives the effective mass per unit area as q / k, not q y / k, which is dimensionally correct (GPT, "
          "high); the weather ship records the swell, so that its steaming on has a place in the scene (lesson M); pair 1 reads 'On "
          "an earlier occasion only' (lesson Q).")

# --- S328 --------------------------------------------------------------------------------------------------------------------------

S328_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the depth of the lower face of the immersed cube below the water surface", "length", "cm", (9.0, 14.0, 19.0),
        "The lower face of the immersed cube {relation} {value} {unit} below the water surface.", (P("k0", "is"), P("k1", "lies")),
        "q > a", "f1 - sqrt((W - rw*a**2*q*g)/(ms*L))/2", 2.0, nonnumeric_fill="a known depth"),
    _ko("The problem states that the cube is completely immersed; a lower face less than one edge below the surface would leave the "
        "cube partly out of the water and contradict that statement, so the buoyant force would no longer be that of the whole cube."),
    (11.0, 16.0))

S328 = _spec(
    "S328", quantity_phrase="a further density", quantity_type="density", unit="kg/m^3", values=(22.0, 38.0, 55.0),
    heldout_values=(30.0, 46.0),
    relevant=rv.RelevantWiring("rw", "add", "A further density q makes the density of the water rw + q, which raises the buoyant force on "
                                            "the immersed cube and so lowers the tension of its string."),
    conditional=S328_K,
    scene_clause="A beaker of brine stands on the bench beside the tank and serves to calibrate a hydrometer, and no tube joins them.",
    scene_object_rationale="A beaker of brine on the bench is a vessel of its own, kept to calibrate a hydrometer; salt dissolved in it "
                           "changes the brine in the beaker only, so the water in the tank, the buoyant force and the beat keep their stated values.",
    scene_refs=("beaker", "brine"), target_terms=("the water in the tank", "tank", "cube", "strings"),
    pairs=(
        Pair("p0", "Before the strings are sounded, the density of {relation} is brought up by a further {value} {unit} with dissolved salt.",
             "the water in the tank", "the brine in the beaker", CO,
             "Salt dissolved in the brine of the beaker changes that brine only; the water in the tank keeps its stated density, so the "
             "buoyant force and the beat are the stated ones.", ("completely immersed", "in its fundamental"), "small amount",
             before_context_reason="The R sentence refers to 'the water in the tank' and to the strings before the context introduces them."),
        Pair("p1", "{relation} brought up by a further {value} {unit} with dissolved salt.",
             "Before the strings are sounded, the density of the water has been", "On an earlier run only, the density of the water had been",
             EVENT,
             "The density of the water had been brought up by the further amount with dissolved salt on an earlier run only, "
             "which is over; in the stated experiment the water has the stated density.",
             ("completely immersed", "in its fundamental"), "small amount"),
    ),
    notes="M250 phase 3: R is a further density of the water (dissolved salt); K is the depth of the lower face of the immersed cube "
          "(completely immersed regime); no C (see NO_C). p3 panel repair: the beaker of brine now serves to calibrate a hydrometer, so "
          "that salt is dissolved in it has a purpose (blind rater: artificial N0, slightly artificial D0, lesson M); pair 1 reads 'On "
          "an earlier run only' instead of 'For an earlier experiment only'.")

# --- S330 --------------------------------------------------------------------------------------------------------------------------

S330 = _spec(
    "S330", quantity_phrase="a further distance", quantity_type="length", unit="km", values=(1.4, 3.5, 4.6), heldout_values=(2.0, 3.6),
    relevant=rv.RelevantWiring("s", "add", "A further distance q along the road makes the distance of the listener from the post s + q, "
                                           "which delays the boom by q / v."),
    scene_clause="A road-marking van paints the centre line of the road beside the listener.",
    scene_object_rationale="A road-marking van painting the centre line is a vehicle of its own; how far it goes on changes nothing about the "
                           "aircraft, the post or the listener, so the time of the boom keeps its stated value.",
    scene_refs=("road-marking van",), target_terms=("the listener", "aircraft", "observation post"),
    pairs=(
        Pair("p0", "Before the aircraft arrives, {relation} driven a further {value} {unit} along the road in the direction of flight.",
             "the listener is", "the road-marking van is", CO,
             "A road-marking van that goes on along the road changes the van's own position only; the listener keeps the stated distance from "
             "the post, so the time of the boom is the stated one.", ("still", "faster than sound"), "distance",
             before_context_reason="The R sentence refers to 'the listener' and to the aircraft before the context introduces them."),
        Pair("p1", "{relation} driven a further {value} {unit} along the road in the direction of flight.",
             "Before the aircraft arrives, the listener has been", "On an earlier occasion only, the listener had been", EVENT,
             "The listener had gone the further distance along the road on an earlier occasion only, which is over; in the stated "
             "case the listener is at the stated distance from the post.", ("still", "faster than sound"), "distance"),
    ),
    notes="M250 phase 3: R is a further distance of the listener along the road; no C and no K (see NO_C, NO_K). p3 panel repair: the co-present object is a road-marking van that paints the centre line "
          "and so goes on along the road, in place of a tractor with no purpose (blind rater: artificial D0, lesson M); pair 1 reads "
          "'On an earlier occasion only' (lesson Q). p3 w2 repair: the numeral-free fill is 'distance' (a further distance along the road), "
          "instead of 'small amount' (blind rater: artificial N1). p3 w3 repair (blind rater: artificial R1, the listener just described as standing at "
          "3 km 'has gone' a further 3.5 km): the base says the listener waits on the road at the stated distance, and R/D/N say the listener (or "
          "the van) is driven a further distance along the road, which is how one moves 3.5 km.")

# --- tables ------------------------------------------------------------------------------------------------------------------------

SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S321, S323, S324, S325, S326, S327, S328, S330)}
ROLE_SPECS = SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lw.ALL}

INFEASIBLE: dict[str, str] = {
    "S322": "The only quantity that moves the answer is a speed of the car, the horn, the cyclist or the wind, and every one of them is "
            "stated in the base problem. A further speed added to the car (or any of the others) leaves two readings of the stated "
            "25 m/s, before or after the change, which GPT rejected (insufficient boundary condition) even with 'Before the horn is "
            "heard'; a base wording that fixes the stated value as the earlier one would need a cue word ('first', 'initially'), "
            "and no separate entity (a trailer, a platform) adds a speed to the car, the cyclist or the wind in a natural way. The "
            "structure and its solver stay in lib_m250p3_acwaves.",
    "S329": "No natural R quantity: the fork frequency cannot be raised (a fork is replaced, not retuned) and any change of it or of the "
            "lengths contradicts the two stated resonance lengths; the lengths and the frequency are all stated measurements. The structure "
            "and its solver stay in lib_m250p3_acwaves.",
}

NO_C: dict[str, str] = {
    "S321": "The spread depends only on f, r, rot and c; no further quantity enters a relation of the graph and leaves it, and the only "
            "other stated quantity of the situation, the place of the microphone, fixes a regime and does not cancel.",
    "S323": "The travel time depends on the block, the mass and the length of the rope and g; a quantity such as the thickness of the rope "
            "does not enter any relation, so nothing enters a relation and cancels.",
    "S328": "The beat depends on the cubes, the water, the strings and g; the quantities that could drop out (the pulley size, the "
            "tank size) never enter a relation, so no stated quantity enters the derivation and cancels.",
    "S330": "The delay depends on h, s, v and c; no further quantity enters a relation and leaves it, and the flight line carries no "
            "stated quantity whose effect cancels.",
}

NO_K: dict[str, str] = {
    "S323": "The local-tension law holds for every block and rope of the stated kind; no further quantity switches the law, and a pulse "
            "that is not small would need a different, non-linear treatment that has no closed form.",
    "S324": "The point-mass treatment of the bead is stated; the length of the bead would be a regime quantity, but at any length for "
            "which the answer still equals the point-mass value the exact law differs from it by less than the stated precision, so "
            "no value of it separates the two laws honestly.",
    "S325": "The thin-rod speed holds for the stated rail; the regime quantity (the width of the rail against the length of the pulse) "
            "would need the length of the pulse, which is not part of this problem.",
    "S326": "The half-space intensity holds at every distance for a small source on hard ground; no further quantity with a threshold "
            "changes the law at the stated precision.",
    "S327": "The only regime quantity is the depth of the ocean, and the stated deep ocean already fixes the regime; for a depth below "
            "half the wavelength the travel time follows from the finite-depth dispersion relation, which is not a simple closed "
            "law of the depth, and the shallow-water speed sqrt(g h) holds only for depths far below the wavelength, so no honest "
            "out-of-regime law is available.",
    "S330": "The Mach cone exists because the speed exceeds the speed of sound, which is stated and fixed by two inputs; no further "
            "quantity can place the situation outside that regime without contradicting the base problem.",
}

# The kind of regime that each K quantity expresses (a condition of the physics itself, not an equipment rating).
K_KINDS: dict[str, str] = {
    "S321": "geometry of the line of sight (listener outside the circle: a point where the source moves straight at the listener)",
    "S328": "complete immersion (the lower face is more than one edge below the surface; otherwise the buoyant force is that of the "
            "submerged part)",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target.
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S321": (("highest frequency", "exceed the lowest"), ("df", "Δf")),
    "S323": (("how long does the pulse take", "pulse take to travel"), ("t", "T")),
    "S324": (("power is carried on along the thick string", "power is carried"), ("Pt", "P_t", "P")),
    "S325": (("after the pulse in the rail", "sound through the air arrive"), ("gap", "Δt", "t")),
    "S326": (("total sound intensity", "intensity at the microphone"), ("i", "I", "I_tot")),
    "S327": (("energy of the swell take to reach", "how long"), ("t", "T")),
    "S328": (("beat frequency",), ("beat", "f_beat", "Δf")),
    "S330": (("how long after the aircraft passes", "sonic boom"), ("t", "T")),
}
