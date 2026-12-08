"""M500 phase 4, batch b01: v2.1 role-by-value specifications for the new structures S401 to S410 (rigid-body mechanics: rolling, hinged bars,
gyroscopes, moments of inertia, angular impulse; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the
lessons A-Z of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is chosen first and is an ADDED separate entity that the
  base does not quantify as such: an extra length of ramp, bar, rod, axle, stem or string joined on (the base states the length of the piece
  "at the start of the run", and the sentence names the piece that is joined to it) or an extra mass fixed to a part that the base states
  with nothing added when today's session begins (the rim with no brass, the dumbbell with no plates, the empty bucket). No R changes a stated angle, spin rate, impulse or constant;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every
  cell, has a job in the measurement (a video camera that films the motion and its cable, a microphone and its cable, a thermometer and its
  lead, a work light that lights the wheel), is of another type than the target and receives an ordinary, purposeful action that matches
  the size of the R value (a longer cable to a camera, ballast on its stand, the camera or the light moved farther away); and a same-object D (pair 1,
  `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and unit within
  a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, an extra ... has been <joined>", R1 "During the session, before X, <target> has been <joined> ...",
  D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence, no
  "initially" on a value that R changes (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the mass of the pipe (S401), of the bar (S403), of the
  wheel (S405) and of the disc of the top (S409); the base of each of these structures does not state that mass, so the sentence adds a
  quantity that enters the force and the inertia and cancels (lesson S);
* a K quantity where the physics itself switches law (S401, S410: rolling without slipping needs a static friction coefficient above a
  threshold; below it the body slides and the answer follows the kinetic-friction law). K_out is infeasible because the base states that the
  body rolls without slipping, so a smaller coefficient contradicts the stated situation.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a
judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b01 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b01)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


CAMERA_SCENE = "A video camera on a stand films the {thing} and sends its pictures along a cable to a laptop."
CAMERA_RATIONALE = ("The cable of the video camera only carries its pictures to the laptop; adding cable to it changes nothing about the {thing}, "
                    "so the {what} is as stated.")
CAMERA_D0 = "of cable has been added to the cable of the video camera"
BALLAST_D0 = "of ballast has been hung from the camera stand"

# --- S401 --------------------------------------------------------------------------------------------------------------------------

S401_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the pipe", "mass", "kg", (3.4, 8.6, 21.0), "The pipe {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "sqrt(2*s/((q*g*sin(theta))/(q + q)))",
        ("component of the weight along the slope F = q g sin(theta)", "inertia of the rolling pipe, mass q plus I / R^2 = q + q = 2 q (I = q R^2)"),
        "sqrt(2*s/(q*g*sin(theta)/2))", nonnumeric_fill="a known value"),
    "standard", "That the acceleration of a body rolling down a ramp does not depend on its mass or its radius is standard in rolling motion, "
                "but it is not a headline fact.", (5.2, 14.0))

S401_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the coefficient of friction", "coefficient", "1", (0.38, 0.43, 0.49),
        "The coefficient of friction between the pipe and the ramp, static and kinetic alike, {relation} {value}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > tan(theta)/2", "sqrt(2*s/(g*(sin(theta) - q*cos(theta))))", 0.12, nonnumeric_fill="a known value"),
    _ko("The problem states that the pipe rolls without slipping; a coefficient (static and kinetic alike) below (1/2) tan(theta) would make it slip, contradicting the "
        "stated rolling, so the question about a pipe that rolls without slipping does not apply in that regime."),
    (0.40, 0.46))

S401 = _spec(
    "S401", quantity_phrase="a further length of ramp", quantity_type="length", unit="m", values=(2.3, 3.7, 5.2), heldout_values=(2.9, 4.4),
    relevant=rv.RelevantWiring("s", "add", "Ramp of the same slope built on at the lower end lengthens the run of the pipe, so s becomes s + q."),
    cancelling=S401_C, conditional=S401_K,
    scene_clause=CAMERA_SCENE.format(thing="pipe"),
    scene_object_rationale=CAMERA_RATIONALE.format(thing="ramp or the pipe", what="length of the ramp and the rolling"),
    scene_refs=("video camera",), target_terms=("ramp", "pipe", "cylinder"),
    pairs=(
        Pair("p0", "During the session, before the pipe is released, an extra {value} {unit} {relation}.", "of the same ramp has been built on at its lower end", CAMERA_D0, CO,
             "Adding cable to the cable of the video camera changes nothing about the ramp; the ramp keeps its stated length and slope, and the "
             "pipe and the rolling are as stated.", ("rolls without slipping", "released from rest"), "length",
             before_context_reason="The R sentence refers to 'the ramp' and to the pipe before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same ramp.",
             "During the session, before the pipe is released, the ramp has been lengthened at its foot by",
             "On an earlier day, for one run, the ramp had been lengthened at its foot by", EVENT,
             "The ramp had been lengthened by the extra length on an earlier day, for one run; when today's session begins, the ramp has its stated length.",
             ("rolls without slipping", "released from rest"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same ramp built on at its foot (the base states the length of the ramp when today's session begins); "
          "C is the mass of the pipe (not in the base); K is the friction coefficient (static and kinetic equal) needed for rolling without slipping (the foil is the time "
          "if the pipe slid with kinetic friction q).")

# --- S402 --------------------------------------------------------------------------------------------------------------------------

S402 = _spec(
    "S402", quantity_phrase="a further mass of brass", quantity_type="mass", unit="kg", values=(0.9, 1.7, 2.4), heldout_values=(1.3, 2.1),
    relevant=rv.RelevantWiring("M", "add", "Brass clamped round the rim in a thin ring adds its mass at the radius of the rim, so M becomes M + q."),
    scene_clause="A video camera on a stand films the flywheel.",
    scene_object_rationale="The stand of the video camera rests on the ground and the camera only films the flywheel; ballast hung from the stand puts no "
                           "force or torque on the flywheel, so the mass of the rim and the pull are as stated.",
    scene_refs=("camera",), target_terms=("flywheel", "rim", "cord", "axle"),
    pairs=(
        Pair("p0", "During the session, before the cord is pulled, an extra {value} {unit} {relation}.", "of brass has been clamped round the rim in a thin ring", BALLAST_D0, CO,
             "Ballast hung from the camera stand is carried by the ground and puts no force on the flywheel; the mass of the rim is its "
             "stated mass, and the pull and the time are as stated.", ("starts from rest", "does not slip on it"), "mass",
             before_context_reason="The R sentence refers to 'the rim' and to the cord before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of brass in a thin ring clamped round it.",
             "During the session, before the cord is pulled, the rim has been loaded with",
             "On an earlier day, for one run, the rim had been loaded with", EVENT,
             "The rim had been loaded with the extra brass on an earlier day, for one run; when today's session begins, nothing else is fixed to the flywheel and the rim has its stated mass.",
             ("starts from rest", "does not slip on it"), "mass"),
    ),
    notes="M500 phase 4 b01: R is an extra mass of brass in a thin ring clamped round the rim (the base states the mass of the rim with no brass on it when today's session begins); "
          "no C and no K (see NO_C, NO_K).")

# --- S403 --------------------------------------------------------------------------------------------------------------------------

S403_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the bar", "mass", "kg", (0.8, 2.6, 7.5), "The bar {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "sqrt((q*g*L/2)/(q*L**2/6))*L",
        ("work of the weight through the fall of the middle of the bar, q g L / 2", "kinetic energy of turning, (1/2) I omega^2 with I = q L^2 / 3"),
        "sqrt((q*g*L/2)/(L**2/6))*L", nonnumeric_fill="a known value"),
    "famous", "That the swing of a uniform bar from a given position does not depend on its mass is the well-known independence of free swinging "
              "motion from mass, as for a pendulum.", (1.5, 4.4))

S403 = _spec(
    "S403", quantity_phrase="a further length of bar", quantity_type="length", unit="m", values=(0.35, 0.65, 1.05), heldout_values=(0.5, 0.85),
    relevant=rv.RelevantWiring("L", "add", "Bar of the same kind joined to the free end lengthens the bar, so L becomes L + q."),
    cancelling=S403_C,
    scene_clause="A microphone on a stand, linked to a recorder by a cable, picks up the sound of the bar.",
    scene_object_rationale="The cable of the microphone only carries its signal to the recorder; adding cable to it changes nothing about the bar, so the "
                           "length of the bar and the swing are as stated.",
    scene_refs=("microphone",), target_terms=("bar", "pivot", "hinge"),
    pairs=(
        Pair("p0", "During the session, before the bar is released, an extra {value} {unit} {relation}.", "of the same bar has been joined to its free end",
             "of cable has been added to the cable of the microphone", CO,
             "Adding cable to the cable of the microphone changes nothing about the bar; the bar keeps its stated length, and the pivot and the "
             "release from rest are as stated.", ("hinged at one end", "released from rest"), "length",
             before_context_reason="The R sentence refers to 'the bar' before the context introduces it."),
        Pair("p1", "{relation} an extra {value} {unit} of the same bar.",
             "During the session, before the bar is released, the bar has been joined at its free end to",
             "On an earlier day, for one run, the bar had been joined at its free end to", EVENT,
             "The bar had been joined to the extra length on an earlier day, for one run; when today's session begins, the bar has its stated length.",
             ("hinged at one end", "released from rest"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same bar joined to its free end (the base states the length of the bar when today's session begins); C is the mass "
          "of the bar (not in the base); no K (see NO_K).")

# --- S404 --------------------------------------------------------------------------------------------------------------------------

S404 = _spec(
    "S404", quantity_phrase="a further length of axle", quantity_type="length", unit="cm", values=(6.0, 11.0, 17.0), heldout_values=(8.0, 14.0),
    relevant=rv.RelevantWiring("r", "add", "Axle of the same kind fitted between the pivot and the wheel moves the wheel out, so r becomes r + q."),
    scene_clause="A work light on a stand lights the wheel.",
    scene_object_rationale="The stand of the work light rests on the ground and the light only shines on the wheel; moving the light farther away puts no "
                           "force or torque on the axle or the wheel, so the distance of the wheel from the pivot is as stated.",
    scene_refs=("work light",), target_terms=("wheel", "axle", "pivot", "gyroscope"),
    pairs=(
        Pair("p0", "During the session, before the wheel starts to precess, {relation} {value} {unit}.",
             "the axle has been lengthened by", "the work light has been moved farther away by", CO,
             "Moving the work light farther away changes nothing about the axle or the wheel; the axle keeps its stated length, and the mass, the "
             "radius and the rate of turning of the wheel are as stated.", ("light straight axle", "stays horizontal"), "a distance",
             before_context_reason="The R sentence refers to 'the wheel' and to its precession before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same axle.",
             "During the session, before the wheel starts to precess, the axle has been lengthened between the pivot and the wheel by",
             "On an earlier day, for one run, the axle had been lengthened between the pivot and the wheel by", EVENT,
             "The axle had been lengthened by the extra length on an earlier day, for one run; when today's session begins, the axle has its stated length.",
             ("light straight axle", "stays horizontal"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same light axle fitted between the pivot and the wheel (the base states the length of the axle when today's session begins); "
          "no C and no K (see NO_C, NO_K).")

# --- S405 --------------------------------------------------------------------------------------------------------------------------

S405_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the wheel", "mass", "kg", (0.18, 0.45, 1.1), "The wheel {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "sqrt(2*s/((q*g)/(q + (q*Rw**2/2)/ra**2)))",
        ("weight of the wheel q g and the tension of the two strings", "inertia of the descending wheel, mass q plus I / ra^2 with I = q Rw^2 / 2"),
        "sqrt(2*s/(q*g))", nonnumeric_fill="a known value"),
    "standard", "That the acceleration of a descending wheel on unwinding strings does not depend on its mass is standard in rotational dynamics, "
                "but it is not a headline fact.", (0.3, 0.75))

S405 = _spec(
    "S405", quantity_phrase="a further length of string", quantity_type="length", unit="m", values=(0.35, 0.55, 1.25), heldout_values=(0.45, 0.85),
    relevant=rv.RelevantWiring("s", "add", "String of the same kind added to each string and wound onto the axle lengthens the descent, so s becomes s + q."),
    cancelling=S405_C,
    scene_clause=CAMERA_SCENE.format(thing="wheel"),
    scene_object_rationale=CAMERA_RATIONALE.format(thing="wheel or its strings", what="length of the strings and the descent"),
    scene_refs=("video camera",), target_terms=("wheel", "string", "strings", "axle"),
    pairs=(
        Pair("p0", "During the session, before the wheel is released, an extra {value} {unit} {relation}.", "of the same string has been added to each string and wound onto the axle",
             CAMERA_D0, CO,
             "Adding cable to the cable of the video camera changes nothing about the strings; they keep their stated length, and the disc, "
             "the axle and the release from rest are as stated.", ("released from rest", "unwind without slipping"), "length",
             before_context_reason="The R sentence refers to 'the string' and to the wheel before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same string.",
             "During the session, before the wheel is released, each string has been lengthened, and wound onto the axle, by",
             "On an earlier day, for one run, each string had been lengthened, and wound onto the axle, by", EVENT,
             "Each string had been lengthened by the extra length on an earlier day, for one run; when today's session begins, the strings have their stated length.",
             ("released from rest", "unwind without slipping"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same string added to each string and wound on (the base states the length of each string when today's session begins); "
          "C is the mass of the wheel (not in the base); no K (see NO_K).")

# --- S406 --------------------------------------------------------------------------------------------------------------------------

S406 = _spec(
    "S406", quantity_phrase="a further length of bar", quantity_type="length", unit="m", values=(0.4, 0.8, 1.3), heldout_values=(0.6, 1.0),
    relevant=rv.RelevantWiring("L", "add", "Bar of the same kind joined to the lower end lengthens the bar, so L becomes L + q."),
    scene_clause="A thermometer on a wall bracket, connected to a data logger by a lead, records the temperature of the room.",
    scene_object_rationale="A thermometer and its lead only carry the temperature reading to the logger; joining extension cable to the lead changes nothing "
                           "about the bar, the pivot or the blow, so the length of the bar and the impulse are as stated.",
    scene_refs=("thermometer",), target_terms=("bar", "pivot", "hammer", "blow"),
    pairs=(
        Pair("p0", "During the session, before the hammer strikes, an extra {value} {unit} {relation}.", "of the same bar has been joined to its lower end",
             "of extension cable has been joined to the lead of the thermometer", CO,
             "Joining extension cable to the lead of the thermometer changes nothing about the bar; the bar keeps its stated length, and the "
             "pivot, the point struck and the impulse are as stated.", ("smooth horizontal pivot", "does not move while it lasts"), "length",
             before_context_reason="The R sentence refers to 'the bar' and to the hammer before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same bar.",
             "During the session, before the hammer strikes, the bar has been joined at its lower end to",
             "On an earlier day, for one run, the bar had been joined at its lower end to", EVENT,
             "The bar had been joined to the extra length on an earlier day, for one run; when today's session begins, the bar has its stated length.",
             ("smooth horizontal pivot", "does not move while it lasts"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same bar joined to its lower end (the base states the length of the bar when today's session begins); no C and no K "
          "(see NO_C, NO_K).")

# --- S407 --------------------------------------------------------------------------------------------------------------------------

S407 = _spec(
    "S407", quantity_phrase="a further mass of plates", quantity_type="mass", unit="kg", values=(0.8, 1.6, 2.9), heldout_values=(1.4, 2.7),
    relevant=rv.RelevantWiring("m", "add", "Plates slid onto each dumbbell bar add their mass to each dumbbell at the same distance from the axis, so m becomes m + q."),
    scene_clause="A video camera on a stand films the student.",
    scene_object_rationale="The stand of the video camera rests on the ground and the camera only films the student; ballast hung from the stand puts no "
                           "torque on the stool, so the dumbbells and the turning are as stated.",
    scene_refs=("camera",), target_terms=("dumbbell", "dumbbells", "stool", "student"),
    pairs=(
        Pair("p0", "During the session, before the stool starts to turn, an extra {value} {unit} {relation}.", "of plates has been slid onto each dumbbell", BALLAST_D0, CO,
             "Ballast hung from the camera stand is carried by the ground and exerts no torque on the stool; the mass of each dumbbell "
             "is its stated mass, and the distances and the turning are as stated.", ("point mass", "no external torque"), "mass",
             before_context_reason="The R sentence refers to the dumbbells and to the stool before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of plates.",
             "During the session, before the stool starts to turn, each dumbbell has been loaded with",
             "On an earlier day, for one run, each dumbbell had been loaded with", EVENT,
             "Each dumbbell had been loaded with the extra plates on an earlier day, for one run; when today's session begins, the dumbbell has no plates on it and has its stated mass.",
             ("point mass", "no external torque"), "mass"),
    ),
    notes="M500 phase 4 b01: R is an extra mass of plates slid onto each dumbbell (the base states the mass of each dumbbell with no plates on it when today's session begins); "
          "no C and no K (see NO_C, NO_K).")

# --- S408 --------------------------------------------------------------------------------------------------------------------------

S408 = _spec(
    "S408", quantity_phrase="a further length of rod", quantity_type="length", unit="m", values=(0.3, 0.45, 0.7), heldout_values=(0.35, 0.55),
    relevant=rv.RelevantWiring("L", "add", "Rod of the same kind added between the rod and the ball carries the ball to the new end, so L becomes L + q."),
    scene_clause=CAMERA_SCENE.format(thing="rod"),
    scene_object_rationale=CAMERA_RATIONALE.format(thing="rod or the ball", what="length of the rod and the release"),
    scene_refs=("video camera",), target_terms=("rod", "ball", "pivot", "hinge"),
    pairs=(
        Pair("p0", "During the session, before the rod is released, an extra {value} {unit} {relation}.", "of the same rod has been added between the rod and the ball", CAMERA_D0, CO,
             "Adding cable to the cable of the video camera changes nothing about the rod; the rod keeps its stated length, and the ball and the "
             "release from rest are as stated.", ("held horizontal", "released from rest"), "length",
             before_context_reason="The R sentence refers to 'the rod' and to the ball before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same rod.",
             "During the session, before the rod is released, the rod has been lengthened, with the ball kept at its end, by",
             "On an earlier day, for one run, the rod had been lengthened, with the ball kept at its end, by", EVENT,
             "The rod had been lengthened by the extra length on an earlier day, for one run; when today's session begins, the rod has its stated length.",
             ("held horizontal", "released from rest"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same rod added between the rod and the ball (the base states the length of the rod when today's session begins); "
          "no C and no K (see NO_C, NO_K).")

# --- S409 --------------------------------------------------------------------------------------------------------------------------

S409_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the disc", "mass", "kg", (0.15, 0.35, 0.9), "The disc {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "2*pi/((q*a**2/2)*n*(1 - sqrt(1 - 4*q*g*r*cos(theta)*(q*(a**2/4 + r**2))/((q*a**2/2)*n)**2))/(2*(q*(a**2/4 + r**2))*cos(theta)))",
        ("torque of the weight about the pivot q g r sin(theta)", "moments of inertia I3 = q a^2 / 2 and I1 = q (a^2 / 4 + r^2) in the steady-precession condition"),
        "2*pi/((q*a**2/2)*n*(1 - sqrt(1 - 4*g*r*cos(theta)*(q*(a**2/4 + r**2))/((q*a**2/2)*n)**2))/(2*(q*(a**2/4 + r**2))*cos(theta)))",
        nonnumeric_fill="a known value"),
    "standard", "That the precession rate of a spinning top does not depend on its mass, because the weight and the moments of inertia are both "
                "proportional to it, is known in gyroscope problems but is not a headline fact.", (0.2, 0.5))

S409 = _spec(
    "S409", quantity_phrase="a further length of stem", quantity_type="length", unit="cm", values=(3.2, 4.4, 5.6), heldout_values=(3.8, 4.9),
    relevant=rv.RelevantWiring("r", "add", "Stem of the same kind added below the disc raises the disc on the pivot, so r becomes r + q."),
    cancelling=S409_C,
    scene_clause="A video camera on a stand films the top.",
    scene_object_rationale="The stand of the video camera rests on the table and the camera only films the top; raising the camera on its stand puts no "
                           "force or torque on the stem or the disc, so the distance of the disc from the pivot is as stated.",
    scene_refs=("video camera",), target_terms=("top", "stem", "disc", "pivot"),
    pairs=(
        Pair("p0", "During the session, before the top starts to precess, {relation} {value} {unit}.", "the stem has been lengthened below the disc by",
             "the video camera has been raised on its stand by", CO,
             "Raising the video camera on its stand changes nothing about the stem or the disc; the stem keeps its stated length, and the radius, "
             "the angle and the rate of turning of the disc are as stated.", ("light straight stem", "fixed point pivot"), "a few centimetres",
             before_context_reason="The R sentence refers to 'the stem' and to the disc before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same stem.",
             "During the session, before the top starts to precess, the stem has been lengthened below the disc by",
             "On an earlier day, for one run, the stem had been lengthened below the disc by", EVENT,
             "The stem had been lengthened by the extra length on an earlier day, for one run; when today's session begins, the stem has its stated length.",
             ("light straight stem", "fixed point pivot"), "length"),
    ),
    notes="M500 phase 4 b01: R is an extra length of the same stem added below the disc (the base states the length of the stem when today's session begins); C is the mass "
          "of the disc (not in the base); no K (see NO_K).")

# --- S410 --------------------------------------------------------------------------------------------------------------------------

S410_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the coefficient of friction", "coefficient", "1", (0.34, 0.46, 0.63),
        "The coefficient of friction between the cylinder and the incline, static and kinetic alike, {relation} {value}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > a/(2*g*cos(theta))", "mb*(g - (mb*g - M*g*sin(theta) - q*M*g*cos(theta))/(mb + M))", 0.1, nonnumeric_fill="a known value"),
    _ko("The problem states that the cylinder rolls without slipping; a coefficient (static and kinetic alike) below the friction needed, (M a / 2) / (M g cos(theta)), would make it "
        "slip, contradicting the stated rolling, so the question about a cylinder that rolls without slipping does not apply in that regime."),
    (0.40, 0.55))

S410 = _spec(
    "S410", quantity_phrase="a further load of sand", quantity_type="mass", unit="kg", values=(0.7, 1.4, 2.6), heldout_values=(1.0, 2.3),
    relevant=rv.RelevantWiring("mb", "add", "Sand poured into the bucket adds its mass to the bucket's own mass, so mb becomes mb + q."),
    conditional=S410_K,
    scene_clause="A video camera on a stand films the cylinder.",
    scene_object_rationale="The stand of the video camera rests on the ground and the camera only films the cylinder; ballast hung from the stand puts no "
                           "force on the cord, the cylinder or the bucket, so their masses and the incline are as stated.",
    scene_refs=("camera",), target_terms=("cord", "cylinder", "bucket", "incline"),
    pairs=(
        Pair("p0", "During the session, before the system is released, an extra {value} {unit} {relation}.", "of sand has been poured into the bucket", BALLAST_D0, CO,
             "Ballast hung from the camera stand is carried by the ground and puts no force on the cord or the bucket; the bucket has "
             "its own stated mass, and the cylinder and the incline are as stated.", ("rolls up the incline without slipping", "released from rest"),
             "mass", before_context_reason="The R sentence refers to the bucket and to the system before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of sand.",
             "During the session, before the system is released, the bucket has been loaded with",
             "On an earlier day, for one run, the bucket had been loaded with", EVENT,
             "The bucket had been loaded with the extra sand on an earlier day, for one run; when today's session begins, the bucket is empty and has its own stated mass.",
             ("rolls up the incline without slipping", "released from rest"), "mass"),
    ),
    notes="M500 phase 4 b01: R is an extra load of sand poured into the bucket (the base states the bucket's own mass); K is the friction coefficient (static and kinetic equal) needed for "
          "the cylinder to roll without slipping (the foil is the tension if the cylinder slid with kinetic friction q); no C (see NO_C).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S401, S402, S403, S404, S405, S406, S407, S408, S409, S410)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S401": "sliding versus rolling without slipping (the pipe rolls only while the friction coefficient, static and kinetic alike, exceeds (1/2) tan(theta))",
    "S410": "sliding versus rolling without slipping (the cylinder rolls only while the friction coefficient, static and kinetic alike, exceeds the friction it needs)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S402": "The angular speed is F t / (M R); the force, the time, the mass and the radius each enter a relation and none cancels, and the spokes and the "
            "hub have no mass that could enter a relation and cancel.",
    "S404": "The precession period depends on the radius, the rate of turning and the distance of the wheel; the mass of the wheel cancels between the weight "
            "and the moment of inertia, but it is a stated input of the base, so no free quantity enters a relation and then cancels.",
    "S406": "The mass of the bar for each metre enters the mass and the moment of inertia and cancels from the pivot impulse, but it is a stated input of the "
            "base, so no free quantity enters a relation and then cancels.",
    "S407": "The final rate depends on both moments of inertia, which contain the masses, the distances and the moment of inertia of the student; each enters a "
            "relation without cancelling, and the arms of the student are inside the stated moment of inertia.",
    "S408": "The angular acceleration depends on the mass for each metre and the mass of the ball in a ratio that does not cancel; the mass of the pivot or "
            "any support enters no relation.",
    "S410": "The tension depends on the masses of the cylinder and the bucket, neither of which cancels; the radius of the cylinder cancels from the rolling "
            "relation but is not a quantity of the base, and a radius that cancels only by construction would be an identity, not a free quantity.",
}
NO_K: dict[str, str] = {
    "S402": "The cord is pulled with a stated force and the rim turns freely; within the stated model no regime with a threshold quantity and a definite "
            "out-of-regime law exists, and a cord that slips on the rim is stated absent.",
    "S403": "The bar swings from rest on a frictionless pivot; no regime with a threshold quantity and a definite out-of-regime law exists within the stated model.",
    "S404": "For a horizontal axle the steady precession condition m g r = I omega Omega is exact, so there is no sharp regime in the stated quantities.",
    "S405": "The unwinding is stated not to slip and the strings stay taut at every instant of the descent (the acceleration is below g); no threshold quantity "
            "with a definite out-of-regime law exists.",
    "S406": "For a blow below the centre of percussion the pivot pushes against the blow and above it pulls with it, but that changes only the sign of the "
            "impulse, not the law, and the magnitude formula covers both.",
    "S407": "With no external torque the conservation of angular momentum holds at every distance; no regime with a threshold quantity and a definite "
            "out-of-regime law exists.",
    "S408": "A ball that rests on the rod instead of being fixed would leave it when the acceleration of the end exceeds g, but the ball is stated fixed, so that "
            "regime is outside the stated situation and has no definite answer to the stated question.",
    "S409": "The two steady precession rates exist only while the number x is below one, but x is fixed by quantities that are already stated, so it is no "
            "independent regime quantity.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S401": (("how long does the pipe take", "how long", "time"), ("t", "t_f", "T")),
    "S402": (("angular speed is the flywheel turning", "angular speed", "speed"), ("om", "ω", "ω_f")),
    "S403": (("speed of the free end of the bar", "speed of the free end", "speed"), ("v", "v_t", "v_end")),
    "S404": (("how long does the axle take", "how long", "time"), ("T", "T_p", "t")),
    "S405": (("how long does the wheel take", "how long", "time"), ("t", "t_d", "T")),
    "S406": (("impulse that the pivot exerts", "impulse", "pivot exert"), ("Jp", "J_p", "P")),
    "S407": (("rate does the stool turn", "rate", "turn"), ("n2", "n_2", "ω_2")),
    "S408": (("angular acceleration of the rod", "angular acceleration", "acceleration"), ("al", "α", "alpha")),
    "S409": (("how long does the stem take", "how long", "time"), ("T", "T_p", "t")),
    "S410": (("tension in the cord", "tension"), ("T", "T_c", "F")),
}
