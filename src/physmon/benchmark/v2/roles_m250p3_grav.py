"""M250 phase 3, batch grav: v2.1 role-by-value specifications for the new structures S371 to S380 (gravitation, orbits and astrophysics;
plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons of the M250 two-judge review and the
BRIEF_3 additions A-Q; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is chosen first and is an ADDED separate entity that the
  base does not quantify as such: an extra length of fibre, tether, cable, truss or rail joined on (the base states the length of the
  original piece, and the sentence names the piece that is joined to it) or an extra mass of instruments, payload or hung load that is
  fixed to the object (the base states the mass of the object itself). No R changes a stated orbit radius, altitude or planet quantity;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every
  cell, has a job in the measurement (a thermometer with a lead, a tracking antenna on a tripod, a radio antenna with a lead, a camera on a
  stand, a fibre-optic line, a tracking telescope, a tracking camera on a mast, a film camera on a trolley, a power line), is of another type
  than the target and receives an ordinary, purposeful action; and a same-object D (pair 1, `same_object_other_event`: "For an earlier
  experiment only" or "On an earlier occasion only", never a change applied and then reversed), the same frame, numeral and unit within a
  pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "Before X, <an extra ...> is <joined>", R1 "Before X, <target> has been <joined> to
  <an extra ...>", D1 "On an earlier occasion only, <target> had been <joined> to <an extra ...>"; no "only" or "also" in an R sentence,
  no "initially" on a value that R changes (lessons D, N and Q);
* a C quantity where the physics supports a real cancellation: the mass of the payload (S376, S379) or of the probe (S378) cancels in the
  acceleration, all three tagged famous; the other structures have no honest C quantity (see NO_C);
* a K quantity where the physics itself switches law (S374 and S377: a point of the orbit outside or inside a uniform sphere, the radius of the
  sphere being the K quantity); the kind of regime is recorded in `K_KINDS`. K_out is infeasible in both cases (the stated premise is
  contradicted).

`INFEASIBLE` holds the structures that cannot honestly carry the design (none in this batch); `NO_C` and `NO_K` hold the reason a
structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_grav as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, grav)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S371 --------------------------------------------------------------------------------------------------------------------------

S371 = _spec(
    "S371", quantity_phrase="a further length of fibre", quantity_type="length", unit="cm", values=(14.0, 27.0, 38.0),
    heldout_values=(19.0, 33.0),
    relevant=rv.RelevantWiring("L", "add", "Fibre of the same kind joined to the upper end of the fibre lengthens the wire that is twisted, so L becomes L + q."),
    scene_clause="A thermometer on a wall bracket, connected to a data logger by a lead, records the temperature of the room.",
    scene_object_rationale="A thermometer and its lead only carry the temperature reading to the logger; adding extension cable to the lead changes "
                           "nothing in the balance, so the fibre, the spheres and the pulls are as stated.",
    scene_refs=("thermometer",), target_terms=("fibre", "balance", "beam", "spheres"),
    pairs=(
        Pair("p0", "Before the deflection is read, an extra {value} {unit} {relation}.", "of the same fibre is joined to the upper end of the fibre",
             "of extension cable is joined to the lead of the thermometer", CO,
             "Joining extension cable to the lead of the thermometer changes nothing in the balance; the fibre keeps its stated length, and the "
             "masses, the distances and the elastic constants are as stated.",
             ("uniform and has a circular cross-section", "proportional to its twist"), "length",
             before_context_reason="The R sentence refers to 'the fibre' and to the deflection before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same fibre.",
             "Before the deflection is read, the fibre has been joined to",
             "For an earlier experiment only, the fibre had been joined to", EVENT,
             "The fibre had been joined to the extra length in an earlier experiment only; in the stated run the fibre has its stated length.",
             ("uniform and has a circular cross-section", "proportional to its twist"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same fibre joined on above the fibre (the base states the length of the fibre itself); "
          "no C and no K (see NO_C, NO_K).")

# --- S372 --------------------------------------------------------------------------------------------------------------------------

S372 = _spec(
    "S372", quantity_phrase="a further length of tether", quantity_type="length", unit="m", values=(190.0, 330.0, 520.0),
    heldout_values=(260.0, 430.0),
    relevant=rv.RelevantWiring("L", "add", "Tether of the same kind spliced into the tether lengthens it, so L becomes L + q."),
    scene_clause="A ground station tracks the satellites with a dish antenna that is fed through a long cable.",
    scene_object_rationale="The feed cable of the dish antenna only carries the signal of the ground station; splicing more cable into it changes "
                           "nothing about the satellites, so the tether, the masses and the orbit are as stated.",
    scene_refs=("dish antenna",), target_terms=("tether", "satellites", "orbit", "planet"),
    pairs=(
        Pair("p0", "Before the tension is measured, an extra {value} {unit} {relation}.", "of the same tether is spliced into the tether",
             "of cable is spliced into the feed line of the dish antenna", CO,
             "Splicing cable into the feed line of the dish antenna changes nothing about the satellites; the tether keeps its stated length, and "
             "the masses, the altitude and the planet are as stated.", ("kept taut along the line to the centre", "uniform sphere with no atmosphere"),
             "length",
             before_context_reason="The R sentence refers to 'the tether' and to the tension before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same tether.",
             "Before the tension is measured, the tether has been spliced to",
             "On an earlier occasion only, the tether had been spliced to", EVENT,
             "The tether had been spliced to the extra length on an earlier occasion only; in the stated case the tether has its stated length.",
             ("kept taut along the line to the centre", "uniform sphere with no atmosphere"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same tether spliced into it (the base states the length of the tether itself); "
          "no C and no K (see NO_C, NO_K).")

# --- S373 --------------------------------------------------------------------------------------------------------------------------

S373 = _spec(
    "S373", quantity_phrase="a further mass of instruments", quantity_type="mass", unit="kg", values=(11.0, 19.0, 33.0),
    heldout_values=(14.0, 27.0),
    relevant=rv.RelevantWiring("m", "add", "Instruments bolted to the probe add their mass to the mass that falls, so m becomes m + q."),
    scene_clause="A tracking antenna on a tripod follows the probe on its way down.",
    scene_object_rationale="The tripod of the antenna stands on the ground and the antenna only follows the probe with its beam; ballast hung from the "
                           "tripod puts no force on the probe, so the mass of the probe and its fall are as stated.",
    scene_refs=("tracking antenna",), target_terms=("probe", "moon", "surface"),
    pairs=(
        Pair("p0", "Before the probe is released, an extra {value} {unit} {relation}.", "of instruments in a package is bolted to the probe",
             "of ballast is hung from the tripod of the tracking antenna", CO,
             "Ballast hung from the tripod of the tracking antenna is carried by the ground and puts no force on the probe; the mass of the probe is "
             "its stated mass, and the altitude and the moon are as stated.", ("released from rest", "uniform sphere of radius"), "mass",
             before_context_reason="The R sentence refers to 'the probe' before the context introduces it."),
        Pair("p1", "{relation} an extra {value} {unit} of instruments.",
             "Before the probe is released, the probe has been fitted with",
             "On an earlier occasion only, the probe had been fitted with", EVENT,
             "The probe had been fitted with the extra instruments on an earlier occasion only; in the stated drop the probe has its stated mass.",
             ("released from rest", "uniform sphere of radius"), "mass"),
    ),
    notes="M250 phase 3: R is an extra mass of instruments bolted to the probe (the base states the mass of the probe itself); no C and no K "
          "(see NO_C, NO_K).")

# --- S374 --------------------------------------------------------------------------------------------------------------------------

S374_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the asteroid", "length", "m", (2950.0, 3150.0, 3200.0), "The asteroid {relation} {value} {unit}.",
        (P("k0", "has a radius of"), P("k1", "is measured to have a radius of")),
        "q < r", "G*M*r/q**3", 9000.0, nonnumeric_fill="a known value"),
    _ko("The gravimeter hangs in space below the platform, which hovers above the asteroid, so a radius larger than its distance from the centre "
        "would put it inside the asteroid and contradict the stated situation; the premise is contradicted, not merely changed."),
    (2300.0, 3100.0))

S374 = _spec(
    "S374", quantity_phrase="a further length of cable", quantity_type="length", unit="m", values=(300.0, 490.0, 520.0),
    heldout_values=(230.0, 380.0),
    relevant=rv.RelevantWiring("L", "add", "Cable of the same kind spliced onto the cable lengthens it, so L becomes L + q."),
    conditional=S374_K,
    scene_clause="A radio antenna on the platform, fed through a long lead, sends the readings to the ship.",
    scene_object_rationale="The lead of the radio antenna only carries the signal that sends the readings; adding extension lead to it changes nothing "
                           "about the cable or the gravimeter, so the length of the cable and the pull of the asteroid are as stated.",
    scene_refs=("radio antenna",), target_terms=("gravimeter", "cable", "asteroid"),
    pairs=(
        Pair("p0", "Before the readings are taken, an extra {value} {unit} {relation}.", "of the same cable is spliced onto the cable of the gravimeter",
             "of extension lead is spliced onto the lead of the radio antenna", CO,
             "Splicing extension lead onto the lead of the radio antenna changes nothing about the cable of the gravimeter; the cable keeps its stated "
             "length, and the mass of the asteroid and the distance of the platform are as stated.",
             ("uniform sphere of mass", "holds itself at a fixed distance"), "length",
             before_context_reason="The R sentence refers to 'the cable' and to the gravimeter before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same cable.",
             "Before the readings are taken, the cable has been spliced to",
             "On an earlier occasion only, the cable had been spliced to", EVENT,
             "The cable had been spliced to the extra length on an earlier occasion only; in the stated case the cable has its stated length.",
             ("uniform sphere of mass", "holds itself at a fixed distance"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same cable spliced onto the cable (the base states the length of the cable itself); "
          "K is the radius of the asteroid (the gravimeter is outside it); no C (see NO_C).")

# --- S375 --------------------------------------------------------------------------------------------------------------------------

S375 = _spec(
    "S375", quantity_phrase="a further load of lead", quantity_type="mass", unit="kg", values=(0.7, 1.3, 2.1),
    heldout_values=(1.1, 1.7),
    relevant=rv.RelevantWiring("m", "add", "Lead hung beneath the sample on the same hook adds its mass to the load that the hook supports, so m becomes m + q."),
    scene_clause="A video camera on a stand films the dial of the balance.",
    scene_object_rationale="The stand of the video camera rests on the ground and the camera only films the dial; ballast hung from the stand puts no force on "
                           "the hook of the balance, so the load on the hook is as stated.",
    scene_refs=("video camera",), target_terms=("balance", "sample", "hook", "planet"),
    pairs=(
        Pair("p0", "Before the reading is taken, an extra {value} {unit} {relation}.", "of lead is hung beneath the sample on the hook",
             "of ballast is hung from the stand of the video camera", CO,
             "Ballast hung from the stand of the video camera is carried by the ground and puts no force on the hook of the balance; the load on the "
             "hook is the stated sample, and the planet and its turning are as stated.",
             ("at rest relative to the ground", "directly below the hook"), "mass",
             before_context_reason="The R sentence refers to 'the sample' and the hook before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of lead.",
             "Before the reading is taken, the sample has been loaded with",
             "On an earlier occasion only, the sample had been loaded with", EVENT,
             "The sample had been loaded with the extra lead on an earlier occasion only; in the stated reading the load on the hook is the stated "
             "sample.", ("at rest relative to the ground", "directly below the hook"), "mass"),
    ),
    notes="M250 phase 3: R is an extra load of lead hung beneath the sample (the base states the mass of the sample itself); no C and no K "
          "(see NO_C, NO_K).")

# --- S376 --------------------------------------------------------------------------------------------------------------------------

S376_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the payload", "mass", "kg", (80.0, 250.0, 640.0), "The payload {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "2*pi/Tr*(Rp + L) - sqrt((q*g0*Rp**2/(Rp + L)**2)*(Rp + L)/q)",
        ("pull of the planet on the payload F = q g0 R^2 / r^2", "circular-orbit condition F = q v^2 / r, so v^2 = F r / q"),
        "2*pi/Tr*(Rp + L) - sqrt(q*g0*Rp**2/(Rp + L))", nonnumeric_fill="a known value"),
    "famous", "That the speed of a circular orbit does not depend on the mass of the orbiting body, and that the payload keeps the speed of the "
              "top of the cable whatever its mass, is the well-known independence of orbital motion from the mass of the body.", (120.0, 410.0))

S376 = _spec(
    "S376", quantity_phrase="a further length of cable", quantity_type="length", unit="km", values=(1300.0, 3100.0, 5600.0),
    heldout_values=(2200.0, 4300.0),
    relevant=rv.RelevantWiring("L", "add", "Cable of the same kind added to the top of the cable lengthens it, so L becomes L + q."),
    cancelling=S376_C,
    scene_clause="A control centre is linked to the ground station at the foot of the cable by a fibre-optic line.",
    scene_object_rationale="The fibre-optic line only carries signals between the control centre and the ground station; laying more of it changes nothing "
                           "about the cable, the planet or the payload, so the length of the cable and the speeds are as stated.",
    scene_refs=("fibre-optic line",), target_terms=("cable", "payload", "planet", "elevator"),
    pairs=(
        Pair("p0", "Before the payload is released, an extra {value} {unit} {relation}.", "of the same cable is added to the top of the cable",
             "of fibre-optic line is laid between the control centre and the ground station", CO,
             "Laying more fibre-optic line between the control centre and the ground station changes nothing about the cable; the cable keeps its "
             "stated length, and the planet and its turning are as stated.", ("rigid cable", "no atmosphere"), "length",
             before_context_reason="The R sentence refers to 'the cable' and to the payload before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same cable.",
             "Before the payload is released, the cable has been lengthened by",
             "On an earlier occasion only, the cable had been lengthened by", EVENT,
             "The cable had been lengthened by the extra length on an earlier occasion only; in the stated case the cable has its stated length.",
             ("rigid cable", "no atmosphere"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same cable added to its top (the base states the length of the cable itself); C is the mass "
          "of the payload; no K (see NO_K).")

# --- S377 --------------------------------------------------------------------------------------------------------------------------

S377_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the planet", "length", "km", (3500.0, 3900.0, 4250.0), "The planet {relation} {value} {unit}.",
        (P("k0", "has a radius of"), P("k1", "is found to have a radius of")),
        "q < r", "m*r**2*sqrt(G*M/q**3)", 20000.0, nonnumeric_fill="a known value"),
    _ko("A circular orbit about a planet is an orbit above its surface; a radius larger than the radius of the orbit would put the satellite "
        "inside the planet and contradict the stated orbit; the premise is contradicted, not merely changed."),
    (2850.0, 3700.0))

S377 = _spec(
    "S377", quantity_phrase="a further payload mass", quantity_type="mass", unit="kg", values=(240.0, 430.0, 580.0),
    heldout_values=(380.0, 410.0),
    relevant=rv.RelevantWiring("m", "add", "A payload docked to the satellite adds its mass to the mass that moves on the orbit, so m becomes m + q."),
    conditional=S377_K,
    scene_clause="A tracking telescope on a mount at a ground station follows the satellite across the sky.",
    scene_object_rationale="The mount of the telescope rests on the ground and the telescope only follows the satellite with its line of sight; a counterweight "
                           "on the mount puts no force on the satellite, so the mass of the satellite and its orbit are as stated.",
    scene_refs=("tracking telescope",), target_terms=("satellite", "orbit", "planet"),
    pairs=(
        Pair("p0", "Before the satellite is put into its orbit, an extra {value} {unit} {relation}.", "of payload in a module is docked to the satellite",
             "of counterweight is added to the mount of the tracking telescope", CO,
             "A counterweight added to the mount of the tracking telescope is carried by the ground and puts no force on the satellite; the mass of "
             "the satellite is its stated mass, and the orbit and the planet are as stated.",
             ("circular orbit of radius", "uniform sphere"), "mass",
             before_context_reason="The R sentence refers to 'the satellite' and its orbit before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of payload.",
             "Before the satellite is put into its orbit, the satellite has been fitted with",
             "On an earlier occasion only, the satellite had been fitted with", EVENT,
             "The satellite had been fitted with the extra payload on an earlier occasion only; in the stated case the satellite has its stated "
             "mass.", ("circular orbit of radius", "uniform sphere"), "mass"),
    ),
    notes="M250 phase 3: R is an extra payload docked to the satellite bus (the base states the mass of the bus itself); K is the radius of the planet "
          "(the orbit is outside it); no C (see NO_C).")

# --- S378 --------------------------------------------------------------------------------------------------------------------------

S378_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the probe", "mass", "kg", (2.5, 6.0, 14.0), "The probe {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "(G*lam*q*(1/x - 1/(x + L)))/q",
        ("pull of the truss on the probe F = q G lam (1/x - 1/(x + L))", "acceleration of the probe a = F / q"),
        "G*lam*q*(1/x - 1/(x + L))", nonnumeric_fill="a known value"),
    "famous", "That the acceleration of a body under gravity does not depend on its own mass follows from the pull being proportional to the "
              "mass, and is the well-known independence of free-fall acceleration from mass.", (3.5, 9.0))

S378 = _spec(
    "S378", quantity_phrase="a further length of truss", quantity_type="length", unit="m", values=(7.0, 11.0, 16.0),
    heldout_values=(9.0, 13.0),
    relevant=rv.RelevantWiring("L", "add", "Truss of the same kind joined to the farther end of the truss lengthens it, so L becomes L + q."),
    cancelling=S378_C,
    scene_clause="A tracking camera on a mast films the probe.",
    scene_object_rationale="The mast of the tracking camera only holds the camera; adding a pole to the top of the mast changes nothing about the truss or "
                           "the probe, so the length of the truss and the pull on the probe are as stated.",
    scene_refs=("tracking camera",), target_terms=("truss", "probe"),
    pairs=(
        Pair("p0", "Before the acceleration is measured, an extra {value} {unit} {relation}.", "of the same truss is joined to the farther end of the truss",
             "of pole is added to the top of the mast of the tracking camera", CO,
             "Adding a pole to the top of the mast of the tracking camera changes nothing about the truss; the truss keeps its stated length, and "
             "the distance of the probe and the mass for each metre are as stated.", ("straight", "thin enough to be treated as a line of mass"),
             "length",
             before_context_reason="The R sentence refers to 'the truss' and to the acceleration before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same truss.",
             "Before the acceleration is measured, the truss has been joined to",
             "On an earlier occasion only, the truss had been joined to", EVENT,
             "The truss had been joined to the extra length on an earlier occasion only; in the stated case the truss has its stated length.",
             ("straight", "thin enough to be treated as a line of mass"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same truss joined to its farther end (the base states the length of the truss itself); C is the mass "
          "of the probe; no K (see NO_K).")

# --- S379 --------------------------------------------------------------------------------------------------------------------------

S379_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the payload", "mass", "kg", (515.0, 605.0, 630.0), "The payload {relation} {value} {unit}.",
        (P("c0", "has a mass of"), P("c1", "is weighed at")),
        "sqrt(2*g0*Rm)/((q*(2*g0*Rm)/(2*s))/q)",
        ("work-energy theorem F s = (1/2) q v_esc^2 gives the force F = q v_esc^2 / (2 s)", "acceleration of the payload a = F / q"),
        "sqrt(2*g0*Rm)/(q*(2*g0*Rm)/(2*s))", nonnumeric_fill="a known value"),
    "famous", "That the time to reach a given speed over a given distance at constant acceleration does not depend on the mass of the payload follows from "
              "the acceleration being the force over the mass when the force is set by the energy, but a heavier payload is often thought to take longer.",
    (150.0, 295.0))

S379 = _spec(
    "S379", quantity_phrase="a further length of rail", quantity_type="length", unit="km", values=(3.3, 4.2, 5.7),
    heldout_values=(4.0, 8.8),
    relevant=rv.RelevantWiring("s", "add", "Rail laid on at the end of the launcher lengthens the rail along which the payload is accelerated, so s becomes s + q."),
    cancelling=S379_C,
    scene_clause="A film camera on a trolley follows the payload along a track beside the launcher.",
    scene_object_rationale="The track of the film camera only guides the trolley that carries the camera; laying more track changes nothing about the rail "
                           "or the payload, so the length of the rail and the moon are as stated.",
    scene_refs=("film camera",), target_terms=("rail", "payload", "launcher", "moon"),
    pairs=(
        Pair("p0", "Before the payload is launched, an extra {value} {unit} {relation}.", "of rail is laid on at the end of the launcher",
             "of track is laid for the trolley of the film camera", CO,
             "Laying more track for the trolley of the film camera changes nothing about the rail of the launcher; the rail keeps its stated length, "
             "and the moon and the escape speed are as stated.", ("straight horizontal rail", "constant rate"), "length",
             before_context_reason="The R sentence refers to 'the launcher' and to the payload before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of rail.",
             "Before the payload is launched, the launcher has been built with",
             "On an earlier occasion only, the launcher had been built with", EVENT,
             "The launcher had been built with the extra rail on an earlier occasion only; in the stated launch the rail has its stated length.",
             ("straight horizontal rail", "constant rate"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of rail laid on at the end of the launcher (the base states the length of the rail itself); C is the mass "
          "of the payload; no K (see NO_K).")

# --- S380 --------------------------------------------------------------------------------------------------------------------------

S380 = _spec(
    "S380", quantity_phrase="a further length of cable", quantity_type="length", unit="km", values=(350.0, 470.0, 490.0),
    heldout_values=(200.0, 510.0),
    relevant=rv.RelevantWiring("L", "add", "Cable of the same kind joined to the lower end of the cable lengthens it, so L becomes L + q."),
    scene_clause="A power line brings electricity to the ground station that tracks the platform.",
    scene_object_rationale="The power line only supplies electricity to the ground station; laying more of it changes nothing about the cable, the platform or "
                           "the planet, so the length of the cable and the weight that it carries are as stated.",
    scene_refs=("power line",), target_terms=("cable", "platform", "planet"),
    pairs=(
        Pair("p0", "Before the tension is measured, an extra {value} {unit} {relation}.", "of the same cable is joined on at the lower end",
             "of power line is laid to the ground station", CO,
             "Laying more power line to the ground station changes nothing about the cable; the cable keeps its stated length, and the platform "
             "and the planet are as stated.", ("thin uniform cable", "does not rotate and has no atmosphere"), "length",
             before_context_reason="The R sentence refers to 'the cable' and to the tension before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same cable.",
             "Before the tension is measured, the cable has been joined to",
             "On an earlier occasion only, the cable had been joined to", EVENT,
             "The cable had been joined to the extra length on an earlier occasion only; in the stated case the cable has its stated length.",
             ("thin uniform cable", "does not rotate and has no atmosphere"), "length"),
    ),
    notes="M250 phase 3: R is an extra length of the same cable joined to its lower end (the base states the length of the cable itself); no C and no K "
          "(see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S371, S372, S373, S374, S375, S376, S377, S378, S379, S380)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S374": "inside versus outside a uniform sphere (the pull is that of a point mass only while the gravimeter is outside the asteroid)",
    "S377": "inside versus outside a uniform sphere (the circular-orbit speed follows the point-mass law only while the orbit is outside the planet)",
}

# Structures that cannot honestly carry the design. None in this batch.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S371": "The angle depends on the masses, the distances and the elastic constants, each of which enters a relation and none of which cancels; "
            "the mass of the beam and of anything else on it appears in no relation of the static balance, so no free quantity enters a relation and "
            "then cancels.",
    "S372": "The tension depends on the mass of each satellite, the length of the tether, the altitude and the planet constants, and each enters a "
            "relation without cancelling; the mass of the tether is stated negligible and appears in no relation.",
    "S373": "The kinetic energy is proportional to the mass of the probe, so the mass does not cancel; only the speed would be independent of it, "
            "and the target is an energy.",
    "S374": "The reading of the gravimeter depends on the mass and the distances through the inverse-square law; the only quantity that cancels, "
            "the mass of the proof mass, would be a fourth famous item of the batch, so it is left out and the K regime is used instead.",
    "S375": "The reading depends on the mass of the load, the pull, the radius and the turning period, each in a relation without cancellation; the "
            "mass of the planet does not enter because the surface acceleration is stated.",
    "S377": "The angular momentum depends on the mass of the satellite, the mass of the planet and the radius of the orbit, each in a relation "
            "without cancellation; the orbital period is fixed by those quantities and is not an independent free quantity.",
    "S380": "The tension depends on the mass of the cable for each metre, the planet constants, the altitude and the length; none cancels, and the "
            "mass of the platform appears in no relation.",
}
NO_K: dict[str, str] = {
    "S371": "The fibre obeys Hooke's law in torsion at every twist of the problem; beyond its elastic limit no exact standard law in the stated "
            "quantities exists, so there is no definite out-of-regime answer.",
    "S372": "The first-order gradient formula fails continuously as the length of the tether grows against the radius of the orbit, with no sharp "
            "threshold and no exact out-of-regime law in the stated quantities.",
    "S373": "Within the stated model (a uniform sphere, no atmosphere, a fall from rest) no further regime with a threshold quantity and a definite "
            "out-of-regime answer exists; the alternatives, an atmosphere or a rotating moon, are stated absent.",
    "S375": "The reading reaches zero when the speed of the surface equals the speed of a circular orbit at the surface, but that threshold is fixed "
            "by quantities that are already stated (the radius, the turning period and the surface acceleration), so it is no independent regime quantity.",
    "S376": "The top of the cable passes the height at which the turning period equals the orbital period without any change of law; the excess "
            "changes sign continuously, and that height is fixed by stated quantities.",
    "S378": "The model of a line of mass fails continuously when the thickness of the truss is not small against the distance, with no sharp threshold "
            "and no exact out-of-regime law in the stated quantities.",
    "S379": "The flat-surface model of the rail fails continuously as the rail grows against the radius of the moon, with no sharp threshold and no "
            "exact standard out-of-regime law in the stated quantities.",
    "S380": "A lower end of the cable below the surface would put part of the cable inside the planet where the law changes, but that contradicts the "
            "stated hanging of the cable in space; the premise is contradicted, not merely changed.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S371": (("angle does the beam turn", "angle", "turn"), ("theta", "θ", "φ")),
    "S372": (("tension in the tether", "tension"), ("T", "T_t", "F_T")),
    "S373": (("kinetic energy of the probe", "kinetic energy", "energy"), ("Ek", "E_k", "K")),
    "S374": (("gravitational acceleration does the gravimeter measure", "gravitational acceleration", "acceleration"), ("g", "g_r", "a")),
    "S375": (("force does the spring balance read", "force", "balance read"), ("W", "F", "N")),
    "S376": (("speed of the released payload exceed", "speed of the released payload", "speed"), ("dv", "Δv", "v")),
    "S377": (("angular momentum of the satellite", "angular momentum"), ("Lz", "L_z", "L")),
    "S378": (("acceleration of the probe", "magnitude of the acceleration", "acceleration"), ("a", "a_p", "g")),
    "S379": (("how long does the payload take", "how long", "time"), ("t", "t_r", "T")),
    "S380": (("tension in the cable at the platform", "tension in the cable", "tension"), ("T", "T_c", "F")),
}
