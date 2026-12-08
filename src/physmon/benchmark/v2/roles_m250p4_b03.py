"""M500 phase 4, batch b03: v2.1 role-by-value specifications for the new structures S421 to S430 (electromagnetism: electrostatics, conductors,
dielectrics, capacitance of real geometries and energy; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the
lessons A-Z of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is chosen first and is either an ADDED separate entity that the base names as
  a part "as made, before any extension" (a layer of copper plated on the inner sphere, a further length of foil on each plate, a further sheet of polythene on
  the stack, a further sheet of brass on the slab, a further height of foil on the coatings of a jar, a further length of twin wire on the line) or, for the
  charge on the probe (S422), on the sphere (S425) and the potential difference across the plates (S428), a quantity that is raised by a further amount in the
  pattern that both judges admitted for S336 and S413 ("Before X, the charge on the probe is raised by a further ..."), with the base naming the value at the session start;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, has a job in the
  measurement, is of another type than the target and, because every structure here is electrostatic (lesson T), is SCREENED: it stands in a closed earthed
  metal box, case or mesh cage, so that nothing that it carries has a field outside it and a neutral conductor does not stand in the field of the apparatus (a
  travelling microscope, a reference electrometer, a thermometer, a reading telescope, a Faraday pail, a camera on a tripod, a dial barometer, a photomultiplier
  tube, a bubble level on a board, a hygrometer). Each receives an ordinary, purposeful action of the size of the R value, and a different object is used in
  every structure of the batch (lesson BB: an observing instrument moved, or a reference item on the bench given the same treatment). A same-object D (pair 1, `same_object_other_event`: "For an earlier run only", never a
  change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and
  consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "Before X, an extra ... is <joined>", R1 "Before X, <target> has been <joined> ...", D1 "For an
  earlier run only, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence, no "initially" on a value that R
  changes (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the thickness of the wall of the outer sphere (S421: no field exists in the
  metal, so the potential drop across the wall is zero), the distance between the plates (S426: the force is the energy gained for each metre of separation, and the
  energy is proportional to the separation), the width of the plates (S428: the pull on the liquid and the weight of the column are both proportional to the width)
  and the position of the slab between the plates (S429: the two gaps add to the clear distance wherever the slab sits);
* a K quantity where the physics itself switches law: the radius of the resin ball against the distance of the probe (S422: Gauss's law outside and inside a
  uniformly charged ball), the breakdown field of the air against the surface field of the sphere (S425) and against the field in the gap of the plates (S426),
  and the height of the plates above the bath against the height of the liquid (S428: the column cannot rise beyond the top edges of the plates). K_out is
  infeasible in each case because the base states the regime.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not
an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b03 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b03)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S421 --------------------------------------------------------------------------------------------------------------------------

S421_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the thickness of the wall of the outer sphere", "length", "mm", (5.0, 6.5, 15.5), "The wall of the outer sphere {relation} {value} {unit} thick.",
        (P("c0", "is"), P("c1", "is found to be")),
        "4*pi*eps0*(V - 0*q)/(1/a - 1/b)",
        ("the potential difference between the spheres is the integral of the field across the gap plus the integral of the field through the wall of thickness q",
         "the field inside the metal of the wall is zero, so the wall adds the field times its thickness, which is zero times q, to the potential difference"),
        "4*pi*eps0*V/(1/a - 1/(b + q))", nonnumeric_fill="a known thickness"),
    "standard", "That only the inside surface of the outer shell counts, so that the thickness of its wall does not matter, is standard in electrostatics but not a "
                "headline fact.", (5.5, 9.0))

S421 = _spec(
    "S421", quantity_phrase="a further length", quantity_type="length", unit="mm", values=(3.0, 5.5, 8.0), heldout_values=(5.0, 7.5),
    relevant=rv.RelevantWiring("a", "add", "A close-fitting shell of the same metal fitted all over the inner sphere adds its thickness to the radius, so a becomes a + q."),
    cancelling=S421_C,
    scene_clause="A travelling microscope on a stand stands inside a closed earthed metal-mesh cage beside the apparatus and is aimed at the voltmeter dial.",
    scene_object_rationale="The microscope stands inside a closed earthed metal-mesh cage, which screens it and leaves no field of its own outside; it looks at the dial, so "
                           "moving it closer to the dial moves the microscope alone, and the spheres, the supply and the potential difference are as stated. The outer sphere "
                           "also encloses the inner sphere completely, so the earthed outer sphere shields the capacitor from everything outside it.",
    scene_refs=("microscope",), target_terms=("sphere", "spheres", "supply", "charge", "capacitor", "gap", "shell", "metal"),
    pairs=(
        Pair("p0", "During the session, before the charge is found, {relation} {value} {unit}.", "the inner sphere has been fitted all over with a close-fitting shell of the same metal, of thickness",
             "to focus on the dial, the microscope has been moved closer to the dial by", CO,
             "Moving the microscope closer to the dial changes the position of the microscope, which stands screened in a closed earthed cage, and nothing else; the spheres "
             "keep their radii and the supply holds the stated potential difference.", ("spark crosses the gap", "earthed"), "a small distance",
             before_context_reason="The R sentence refers to 'the inner sphere' and to the charge before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} shell of the same metal.",
             "During the session, before the charge is found, the inner sphere has been fitted with",
             "On an earlier day, for one run, the inner sphere had been fitted with", EVENT,
             "The inner sphere was fitted with the extra shell on an earlier day, for one run, which is over; the radius stated when today's session begins is not changed by it.",
             ("spark crosses the gap", "earthed"), "uniform"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further close-fitting shell of the same metal fitted all over the inner sphere (the base states the radius when today's session begins, "
          "with nothing else fixed to the sphere); the pair-0 D moves the microscope closer to the dial to focus it; C is the wall thickness of the outer sphere "
          "(zero field in the metal); no K (see NO_K).")

# --- S422 --------------------------------------------------------------------------------------------------------------------------

S422_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the resin ball", "length", "cm", (3.1, 4.8, 5.9), "The radius of the ball {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q < r", "qp*Qb*r/(4*pi*eps0*q**3)", 20.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the whole probe lies outside the ball; a ball with a radius larger than the distance of the probe would put the centre of the probe "
        "inside the resin and contradict that statement."),
    (3.3, 5.7))

S422 = _spec(
    "S422", quantity_phrase="a further charge", quantity_type="charge", unit="nC", values=(17.0, 28.0, 33.0), heldout_values=(18.0, 29.0),
    relevant=rv.RelevantWiring("qp", "add", "A further charge q on the probe makes its charge qp + q, and the force is proportional to the whole charge on it."),
    conditional=S422_K,
    scene_clause="A calibration capacitor, used to check the charge meter, stands on the bench far from the ball and the probe, inside a closed earthed metal box.",
    scene_object_rationale="The calibration capacitor stands inside a closed earthed metal box, which screens it, so nothing that it carries has a field outside the box; giving "
                           "it a further charge changes the capacitor alone, and the ball and the probe keep the stated charges.",
    scene_refs=("calibration capacitor",), target_terms=("ball", "probe", "force", "resin", "charge on the probe"),
    pairs=(
        Pair("p0", "During the session, before the force is measured, {relation} {value} {unit}.", "the charge on the probe has been raised by a further",
             "to check the charge meter, the calibration capacitor has been given a further", CO,
             "Giving the calibration capacitor a further charge changes that capacitor, which is screened by its closed earthed box, and nothing else; the probe carries "
             "the stated charge.", ("lies outside the ball", "treated as a point charge"), "small amount",
             before_context_reason="The R sentence refers to 'the probe' and to the force before the context introduces them."),
        Pair("p1", "{relation} {value} {unit}.", "During the session, before the force is measured, the charge on the probe has been raised by",
             "On an earlier day, for one run, the charge on the probe had been raised by", EVENT,
             "The charge on the probe was raised on an earlier day, for one run, which is over; the charge stated when today's session begins is not changed by it.",
             ("lies outside the ball", "treated as a point charge"), "a small amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further charge on the small metal probe (the base states the probe charge at the session start and that the "
          "probe is a point charge with negligible polarisation); the pair-0 D charges a calibration capacitor in a closed earthed box on the bench; K is the radius of the "
          "resin ball (Gauss's law outside against inside a uniformly charged ball; the foil is the force on a probe at depth r inside a ball of radius q); no C (see NO_C).")

# --- S423 --------------------------------------------------------------------------------------------------------------------------

S423 = _spec(
    "S423", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(3.5, 6.5, 7.5), heldout_values=(4.0, 7.0),
    relevant=rv.RelevantWiring("l", "add", "Foil of the same kind taped on to the same end of each plate lengthens the plate, so l becomes l + q."),
    scene_clause="A reading lamp on a stand stands inside a closed earthed metal-mesh cage, well clear of the plates, and lights the dial of the voltmeter.",
    scene_object_rationale="The lamp stands inside a closed earthed metal-mesh cage, which screens it and leaves no field of its own outside; moving the lamp farther from the dial "
                           "changes the lamp alone and changes nothing about the plates, the sheet or the field, so the charge is as stated.",
    scene_refs=("lamp",), target_terms=("plate", "plates", "foil", "capacitor", "polythene", "sheet", "charge"),
    pairs=(
        Pair("p0", "During the session, before the charge is found, {relation} {value} {unit}.", "more of the same foil has been taped on to the same end of each plate, lengthening it by",
             "to cut the glare on the dial, the lamp has been moved farther from the dial by", CO,
             "Moving the lamp farther from the dial changes the position of the lamp inside its closed earthed cage and nothing else; each plate keeps its stated width and "
             "length and the sheet its stated thickness.", ("edge effects are negligible", "polythene"), "a small distance",
             before_context_reason="The R sentence refers to 'each plate' and to the charge before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same foil.",
             "During the session, before the charge is found, each plate has been lengthened at the same end by",
             "On an earlier day, for one run, each plate had been lengthened at the same end by", EVENT,
             "Each plate was lengthened by the extra foil on an earlier day, for one run, which is over; the width and length stated when today's session begins are not changed by it.",
             ("edge effects are negligible", "polythene"), "length"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further length of the same foil taped on to the same end of each plate, so that the extensions still face each "
          "other and the large sheet still projects beyond them (the base states the plate size at the session start); the pair-0 D moves a reading lamp farther from "
          "the dial; no C and no K (see NO_C, NO_K).")

# --- S424 --------------------------------------------------------------------------------------------------------------------------

S424 = _spec(
    "S424", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(1.6, 3.3, 4.4), heldout_values=(1.8, 4.2),
    relevant=rv.RelevantWiring("t2", "add", "A further sheet of the same polythene laid on the polythene sheet adds its thickness, so t2 becomes t2 + q."),
    scene_clause="A reading telescope on a stand stands inside a closed earthed metal-mesh cage, well clear of the plates, and is aimed at the dial of the capacitance bridge.",
    scene_object_rationale="The reading telescope and its stand sit inside a closed earthed metal-mesh cage, which screens them and leaves no field of their own outside; putting "
                           "packing under the stand levels the telescope with the dial and changes nothing about the plates or the sheets, so the capacitance is as stated.",
    scene_refs=("telescope",), target_terms=("polythene", "mica", "sheet", "stack", "plates", "capacitor", "foil", "capacitance"),
    pairs=(
        Pair("p0", "During the session, before the capacitance is read, an extra {value} {unit} {relation}.", "of the same polythene has been laid on the polythene sheet, inside the plates",
             "of packing has been put under the telescope stand to level the telescope", CO,
             "Putting packing under the telescope stand raises the telescope inside its closed earthed cage and changes nothing else; the stack keeps its stated sheets and "
             "the plates stay pressed against it.", ("no air between them", "edge effects are negligible"), "amount",
             before_context_reason="The R sentence refers to 'the polythene sheet' and to the capacitance before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same polythene.",
             "During the session, before the capacitance is read, the polythene sheet has been thickened by",
             "On an earlier day, for one run, the polythene sheet had been thickened by", EVENT,
             "The polythene sheet was thickened on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it.",
             ("no air between them", "edge effects are negligible"), "amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further sheet of the same polythene laid on the polythene sheet (the base states the thickness when today's session begins"
          "); the pair-0 D puts packing under the stand of a reading telescope to level it; no C and no K (see NO_C, NO_K).")

# --- S425 --------------------------------------------------------------------------------------------------------------------------

S425_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the breakdown field of the air", "electric_field", "MV/m", (2.2, 2.6, 3.0), "The air around the sphere {relation} {value} {unit}.",
        (P("k0", "breaks down in a field of"), P("k1", "has been found to break down in a field of")),
        "Q/(4*pi*eps0*R**2) < q", "2*pi*eps0*R**3*q**2", 0.5, nonnumeric_fill="a known field"),
    _ko("The problem states that the air does not break down; an air that broke down in a field below the field at the surface of the sphere would contradict that "
        "statement, and the charge on the sphere would leak away."),
    (2.4, 2.8))

S425 = _spec(
    "S425", quantity_phrase="a further charge", quantity_type="charge", unit="μC", values=(0.5, 1.3, 1.7), heldout_values=(0.6, 1.6),
    relevant=rv.RelevantWiring("Q", "add", "A further charge q placed on the sphere makes its charge Q + q."),
    conditional=S425_K,
    scene_clause="A small metal test ball, used to check the charge meter, hangs on a nylon thread on the bench far from the sphere, inside a closed earthed metal box.",
    scene_object_rationale="The test ball hangs inside a closed earthed metal box, which screens it, so nothing that it holds has a field outside the box; giving it a further "
                           "charge changes the test ball alone, and the sphere keeps the stated charge.",
    scene_refs=("test ball",), target_terms=("sphere", "energy", "field", "column", "hall", "charge on the sphere"),
    pairs=(
        Pair("p0", "During the session, before the energy is found, {relation} {value} {unit}.", "the charge on the sphere has been raised by a further",
             "to check the charge meter, the test ball has been given a further", CO,
             "Giving the test ball a further charge changes the test ball, which is screened by its closed earthed box, and nothing else; the sphere carries the stated charge.",
             ("far from the walls", "does not break down"), "small amount",
             before_context_reason="The R sentence refers to 'the sphere' and to the energy before the context introduces them."),
        Pair("p1", "{relation} {value} {unit}.", "During the session, before the energy is found, the charge on the sphere has been raised by",
             "On an earlier day, for one run, the charge on the sphere had been raised by", EVENT,
             "The charge on the sphere was raised on an earlier day, for one run, which is over; the charge stated when today's session begins is not changed by it.",
             ("far from the walls", "does not break down"), "a small amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further charge on the sphere (the base states the charge at the session start); the pair-0 D charges a test "
          "ball in a closed earthed box on the bench; K is the breakdown field of the air (the surface field of the sphere stays below it; the foil is the energy at the "
          "largest charge that the air can leave on the sphere); no C (see NO_C).")

# --- S426 --------------------------------------------------------------------------------------------------------------------------

S426_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the distance between the plates", "length", "mm", (1.4, 1.7, 4.2), "The plates {relation} {value} {unit} apart.",
        (P("c0", "are"), P("c1", "are found to be")),
        "(Q**2*q/(2*eps0*w*l))/q",
        ("the field energy of the charged plates at the fixed charge is Q^2 q / (2 eps0 w l) for the separation q",
         "the force is the energy gained for each metre of separation, the energy over q, because the energy is proportional to the separation"),
        "Q**2/(4*pi*eps0*q**2)", nonnumeric_fill="a known distance"),
    "standard", "That the force between two charged parallel plates does not depend on the gap, while the gap is small, is standard in electrostatics but not a "
                "headline fact.", (1.6, 2.3))

S426_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the breakdown field of the air", "electric_field", "MV/m", (2.3, 2.6, 2.8), "The air in the gap {relation} {value} {unit}.",
        (P("k0", "breaks down in a field of"), P("k1", "has been found to break down in a field of")),
        "Q/(eps0*w*l) < q", "eps0*q**2*w*l/2", 0.4, nonnumeric_fill="a known field"),
    _ko("The problem states that the air in the gap does not break down; an air that broke down in a field below the field in the gap would contradict that statement, "
        "and the plates could not keep their charges."),
    (2.5, 2.7))

S426 = _spec(
    "S426", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(7.5, 13.0, 16.0), heldout_values=(8.0, 14.0),
    relevant=rv.RelevantWiring("l", "add", "Metal of the same kind joined on in line with the same end of each plate lengthens the plate, so l becomes l + q."),
    conditional=S426_K, cancelling=S426_C,
    scene_clause="A camera on a tripod stands inside a closed earthed metal-mesh cage, well clear of the plates, and films the dial of the instrument that reads the force.",
    scene_object_rationale="The camera and its tripod stand inside a closed earthed metal-mesh cage, which screens them and leaves no field of their own outside; extending the "
                           "legs of the tripod raises the camera within the cage and changes nothing about the plates or their charges, so the force is as stated.",
    scene_refs=("camera",), target_terms=("plates", "plate", "force", "charge", "gap", "metal", "attraction"),
    pairs=(
        Pair("p0", "During the session, before the force is read, an extra {value} {unit} {relation}.", "of the same metal has been joined on at the same end of each plate",
             "of height has been given to the camera by extending its tripod legs to see the dial", CO,
             "Extending the legs of the tripod raises the camera inside its closed earthed cage and changes nothing else; each plate keeps its stated width and length and "
             "its charge.", ("gap is small compared", "charges stay"), "amount",
             before_context_reason="The R sentence refers to 'each plate' and to the force before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same metal.",
             "During the session, before the force is read, each plate has been lengthened at the same end by",
             "On an earlier day, for one run, each plate had been lengthened at the same end by", EVENT,
             "Each plate was lengthened by the extra metal on an earlier day, for one run, which is over; the width and length stated when today's session begins are not changed by it.",
             ("gap is small compared", "charges stay"), "amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further length of the same metal joined on at the same end of each plate (the base states the plate size at the "
          "session start; the charges stay on the plates); the pair-0 D raises the camera by extending its tripod legs to see the dial; C is the distance between the "
          "plates (the force does not depend on it); K is the breakdown field of the air in the gap (the field stays below it; the foil is the force at the largest field "
          "that the gap can hold).")

# --- S427 --------------------------------------------------------------------------------------------------------------------------

S427 = _spec(
    "S427", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(5.0, 7.0, 9.5), heldout_values=(6.5, 9.0),
    relevant=rv.RelevantWiring("h", "add", "Foil of the same kind stuck on to the top of each coating raises each coating by that height, so h becomes h + q."),
    scene_clause="A hand magnifier on a stand stands inside a closed earthed metal-mesh cage, well clear of the jar, and is aimed at the dial of the voltmeter.",
    scene_object_rationale="The magnifier stands inside a closed earthed metal-mesh cage, which screens it and leaves no field of its own outside; moving it farther from the dial "
                           "moves the magnifier alone and changes nothing about the jar, its coatings or the supply, so the energy is as stated.",
    scene_refs=("magnifier",), target_terms=("coating", "coatings", "jar", "foil", "glass", "wall", "energy"),
    pairs=(
        Pair("p0", "During the session, before the energy is found, {relation} {value} {unit}.", "a strip of the same foil has been stuck on to the top of each coating, extending it by",
             "to take in the whole dial, the magnifier has been moved farther from the dial by", CO,
             "Moving the magnifier farther from the dial changes the magnifier inside its closed earthed cage and nothing else; each coating keeps its stated height and the "
             "supply its stated potential difference.", ("does not break down", "well above"), "a small distance",
             before_context_reason="The R sentence refers to 'each coating' and to the energy before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same foil.",
             "During the session, before the energy is found, each coating has been extended upwards by",
             "On an earlier day, for one run, each coating had been extended upwards by", EVENT,
             "Each coating was extended by the extra foil on an earlier day, for one run, which is over; the height stated when today's session begins is not changed by it.",
             ("does not break down", "well above"), "length"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further height of the same foil stuck on to the top of each coating (the base states the height when today's session begins"
          "; the wall rises well above the coatings); the pair-0 D moves a hand magnifier back from the dial; no C and no K (see NO_C, NO_K).")

# --- S428 --------------------------------------------------------------------------------------------------------------------------

S428_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the width of the plates", "length", "cm", (3.0, 4.0, 7.0), "The plates {relation} {value} {unit} wide.",
        (P("c0", "are"), P("c1", "are found to be")),
        "((kl - 1)*eps0*V**2*q/(2*d))/(rho*g*d*q)",
        ("the upward force on the column of liquid between plates of width q is (V^2 / 2)(kl - 1) eps0 q / d at the steady potential difference",
         "the weight of the column of cross-section q d and height h is rho g q d h, so the width q appears in both and the balance gives h"),
        "((kl - 1)*eps0*V**2*q/(2*d))/(rho*g*d**2)", nonnumeric_fill="a known width"),
    "standard", "That the height of the liquid does not depend on the width of the plates, because the pull and the weight both grow in proportion to it, is standard in "
                "dielectric-liquid problems but not a headline fact.", (3.5, 6.0))

S428_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the height of the plates above the bath", "length", "cm", (1.0, 1.5, 1.9), "The plates {relation} {value} {unit} above the level of the bath.",
        (P("k0", "stand"), P("k1", "have been measured to stand")),
        "q > h", "q", 0.1, nonnumeric_fill="a known height"),
    _ko("The problem states that the top of the liquid stays below the upper edges of the plates; plates that stood less high above the bath than the liquid would "
        "rise would contradict that statement."),
    (1.2, 1.8))

S428 = _spec(
    "S428", quantity_phrase="a further potential difference", quantity_type="voltage", unit="kV", values=(0.9, 1.5, 1.8), heldout_values=(1.2, 1.7),
    relevant=rv.RelevantWiring("V", "add", "Raising the supply by a further potential difference q makes the potential difference across the plates V + q."),
    cancelling=S428_C, conditional=S428_K,
    scene_clause="A calibration circuit, used to check the voltmeter on the plates, is fed by a supply that serves nothing else; the circuit and its supply stand on the bench, "
                 "well clear of the plates, inside a closed earthed metal-mesh cage.",
    scene_object_rationale="The calibration circuit and its supply stand inside a closed earthed metal-mesh cage, which screens them, so the voltage of the circuit has no "
                           "field outside the cage; raising it changes the calibration circuit alone, and the plates keep their stated potential difference.",
    scene_refs=("calibration circuit",), target_terms=("liquid", "plates", "bath", "gap", "rise", "level"),
    pairs=(
        Pair("p0", "During the session, before the level is read, {relation} {value} {unit}.", "the potential difference across the plates has been raised by a further",
             "to check the voltmeter, the calibration circuit voltage has been raised by a further", CO,
             "Raising the voltage of the calibration circuit changes that circuit, which is screened by its closed earthed cage, and nothing else; the plates keep their "
             "stated potential difference.", ("no spark crosses the gap", "has come to rest"), "small amount",
             before_context_reason="The R sentence refers to 'the plates' and to the level before the context introduces them."),
        Pair("p1", "{relation} {value} {unit}.", "During the session, before the level is read, the potential difference across the plates has been raised by",
             "On an earlier day, for one run, the potential difference across the plates had been raised by", EVENT,
             "The potential difference was raised on an earlier day, for one run, which is over; the potential difference stated when today's session begins is not changed by it.",
             ("no spark crosses the gap", "has come to rest"), "a small amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further potential difference across the plates (the base states the supply at the session start); the "
          "pair-0 D raises the voltage of a calibration circuit in a closed earthed cage on the bench; C is the width of the plates (the pull and the weight both grow in "
          "proportion to it); K is the height of the plates above the bath (the liquid cannot rise above the top edges; the foil is that height).")

# --- S429 --------------------------------------------------------------------------------------------------------------------------

S429_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the distance from the slab to one of the plates", "length", "mm", (1.9, 3.2, 4.5), "The slab {relation} {value} {unit} from one of the plates.",
        (P("c0", "lies"), P("c1", "is found to lie")),
        "Q**2*(q + (d - t - q))/(2*eps0*w*l)",
        ("the field Q / (eps0 w l) is the same in both gaps and zero in the brass, so a gap of width x holds the energy Q^2 x / (2 eps0 w l)",
         "the gap of width q and the other gap of width d - t - q hold the energy of the two gaps together"),
        "Q**2*q/(2*eps0*w*l)", nonnumeric_fill="a known distance"),
    "standard", "That the energy depends only on the total clear distance and not on where the conducting slab sits between the plates is standard in electrostatics but not "
                "a headline fact.", (2.5, 3.6))

S429 = _spec(
    "S429", quantity_phrase="a further charge", quantity_type="charge", unit="nC", values=(17.0, 32.0, 47.0), heldout_values=(25.0, 40.0),
    relevant=rv.RelevantWiring("Q", "add", "A further charge q on each plate, of its own sign, makes the magnitude of the charge on each plate Q + q."),
    cancelling=S429_C,
    scene_clause="A test capacitor, used to check the charge meter, stands on the bench, well clear of the plates, inside a closed earthed metal-mesh cage.",
    scene_object_rationale="The test capacitor stands inside a closed earthed metal-mesh cage, which screens it, so nothing that it carries has a field outside the cage; "
                           "charging it further changes the test capacitor alone, and the plates and the slab keep the stated charges.",
    scene_refs=("test capacitor",), target_terms=("slab", "plates", "brass", "field", "energy", "charge on each plate"),
    pairs=(
        Pair("p0", "During the session, before the energy is found, {relation} {value} {unit}.", "each of the two plates has been deliberately charged up further, keeping its sign, by",
             "to check the meter, the test capacitor has been charged up further by", CO,
             "Charging the test capacitor further changes that capacitor, which is screened by its closed earthed cage, and nothing else; the plates keep the stated "
             "charges.", ("clear of both", "no charge leaks away"), "a small amount",
             before_context_reason="The R sentence refers to 'the plates' and to the energy before the context introduces them."),
        Pair("p1", "{relation} {value} {unit} of charge of its own sign.", "During the session, before the energy is found, each of the two plates has been deliberately given a further",
             "On an earlier day, for one run, each of the two plates had been given a further", EVENT,
             "The plates were charged up further on an earlier day, for one run, which is over; the charges stated when today's session begins are not changed by it.",
             ("clear of both", "no charge leaks away"), "small amount"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further charge on each plate, of its own sign (the base states the plate charges at the session start; the "
          "slab stays clear of both plates); the pair-0 D charges a test capacitor in a closed earthed cage on the bench; C is the distance from the slab to one of the plates "
          "(the two gaps add to the clear distance); no K (see NO_K).")

# --- S430 --------------------------------------------------------------------------------------------------------------------------

S430 = _spec(
    "S430", quantity_phrase="a further length", quantity_type="length", unit="m", values=(0.7, 1.3, 1.8), heldout_values=(0.8, 1.6),
    relevant=rv.RelevantWiring("l", "add", "Twin wire of the same kind joined on at the end lengthens the line, so l becomes l + q."),
    scene_clause="The reading of the voltmeter is carried to a laptop along a glass fibre-optic link, which holds no charge and conducts nothing; the link is laid along the far side of the bench, far enough from the wires that their field there is negligible, and any further length of it runs along that side.",
    scene_object_rationale="The glass fibre-optic link only carries the reading of the voltmeter to the laptop; it holds no charge and conducts nothing, as the scene states, and "
                           "adding optical fibre to it, laid along the far side of the bench as the scene states, keeps it where the field of the wires is negligible and changes nothing about the wires, the supply or the air, so the charge is as stated.",
    scene_refs=("fibre-optic link",), target_terms=("wire", "wires", "line", "charge", "supply", "twin"),
    pairs=(
        Pair("p0", "During the session, before the charge is found, an extra {value} {unit} {relation}.", "of the same twin wire has been joined on at the end of the line",
             "of optical fibre has been added to the fibre-optic link to reach the laptop on a farther bench", CO,
             "Adding optical fibre to the link changes the link only, which holds no charge, conducts nothing and lies along the far side of the bench, where the field of the wires is negligible; "
             "the line keeps its stated length and the supply its stated potential difference, and the extra fibre does not alter the capacitance of the line.", ("end effects are negligible", "equal and opposite"), "length",
             before_context_reason="The R sentence refers to 'the line' and to the charge before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same twin wire.",
             "During the session, before the charge is found, the line has been lengthened at one end by",
             "On an earlier day, for one run, the line had been lengthened at one end by", EVENT,
             "The line was lengthened by the extra wire on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it.",
             ("end effects are negligible", "equal and opposite"), "length"),
    ),
    notes="M500 phase 4 b03 (repaired after wave 6): R is a further length of the same twin wire joined on at the end of the line (the base states the length of the line at "
          "the session start); the pair-0 D adds optical fibre to the glass fibre-optic link to a laptop; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S421, S422, S423, S424, S425, S426, S427, S428, S429, S430)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S422": "Gauss's law inside against outside a uniformly charged ball (the field at the probe is that of the whole charge at the centre only while the ball is smaller "
            "than the distance of the probe; a ball larger than that distance leaves only the charge inside the radius of the probe and the field is Q r over 4 pi eps0 a cubed)",
    "S425": "dielectric breakdown of the air (the sphere keeps its charge only while the field at its surface stays below the breakdown field of the air; otherwise "
            "the charge leaks away until the surface field falls to that value)",
    "S426": "dielectric breakdown of the air in the gap (the plates hold their charges only while the field in the gap stays below the breakdown field of the air; "
            "otherwise the gap sparks and the field cannot exceed that value)",
    "S428": "end of the uniform field at the top edges of the plates (the liquid rises by the stated law only while its top stays below the upper edges of the plates; a "
            "column that reached the top edges would be held there)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S422": "The force depends on the charge of the ball, the charge of the probe and their distance, each once; the radius of the ball cancels, but it is the regime quantity "
            "of the K sentence, and no other quantity enters a relation and then cancels.",
    "S423": "The capacitance depends on the width and the length of the plates, the thickness of the sheet and its permittivity, each once; the thickness of the foil "
            "enters no relation, and a sentence about it would be a bare statement that a quantity outside the problem does not matter.",
    "S424": "The series capacitance depends on both layers through their areas, thicknesses and permittivities; the order of the layers does not matter, but that is not a "
            "quantity that can be given a value, and no other quantity enters a relation and then cancels.",
    "S425": "The energy depends on the charge and the radius of the sphere; the potential and the capacitance enter and cancel into the energy only by the definition of the "
            "capacitance, which would be an identity, not a free quantity that enters a relation and then cancels for a physical reason.",
    "S427": "The energy depends on the permittivity, the radius, the thickness, the height and the potential difference of the jar; the thickness of the foil enters no "
            "relation, and a quantity such as the height of the jar enters no relation either.",
    "S430": "The charge depends on the radius of the wires, their distance, the length of the line and the potential difference; the height of the line above the ground is "
            "excluded by the statement that the ground is far away, and no other quantity enters a relation and then cancels.",
}
NO_K: dict[str, str] = {
    "S421": "The field at the surface of the inner sphere may exceed the breakdown field of air in a real apparatus, but a spark or a corona in a spherical gap forms a "
            "region of ionised air whose extent depends on the whole geometry, so there is no single out-of-regime law for the charge that the sphere holds; the base "
            "states that no spark crosses the gap.",
    "S423": "The plane-capacitor law is an approximation whose accuracy falls smoothly as the sheet gets thicker compared with the width of the plates; there is no sharp "
            "regime with a definite out-of-regime law within the stated model (edge effects are stated to be negligible).",
    "S424": "The series law holds at every thickness and permittivity of the two layers; the regime changes that would alter it (an air film between the sheets, breakdown "
            "of the thinner sheet) are excluded by the statement that no air lies between the sheets, and breakdown has no single out-of-regime law for the capacitance.",
    "S427": "The cylindrical and plane laws hold at every size of the jar within the stated model; the breakdown of the glass, which would change the answer, is excluded by "
            "the base, and a corner or end effect has no sharp regime with a definite out-of-regime law.",
    "S429": "A slab that touched one plate would become part of that plate and leave the energy at the fixed charge unchanged, and a slab that touched both would short the "
            "plates; the base states that the slab is clear of both plates, so no out-of-regime law remains within the stated model.",
    "S430": "The law for round wires is exact at every ratio of the distance to the radius and needs no approximation; the regime in which the wires are so far from the "
            "ground that the ground does not matter is stated, and a nearby ground has no single law.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S421": (("charge does the whole inner sphere carry", "charge on the whole inner sphere", "charge"), ("Q", "q_inner")),
    "S422": (("magnitude of the electric force on the whole probe", "electric force", "force"), ("F", "F_net", "Fnet")),
    "S423": (("what charge is on each plate", "charge on each plate", "charge"), ("Q", "q_plate")),
    "S424": (("capacitance of the capacitor", "capacitance"), ("C", "C_eq", "Ceq")),
    "S425": (("how much energy is stored", "energy is stored", "energy"), ("U", "W", "E")),
    "S426": (("magnitude of the force of attraction", "force of attraction", "force"), ("F", "F_att", "Fatt")),
    "S427": (("how much energy is stored", "energy is stored", "energy"), ("U", "W", "E")),
    "S428": (("by how much does the liquid", "stand above the level of the bath", "above the level"), ("h", "H", "rise")),
    "S429": (("how much energy is stored", "energy is stored", "energy"), ("U", "W", "E")),
    "S430": (("magnitude of the charge on one wire", "charge on one wire", "charge"), ("Q", "q", "q_wire")),
}
