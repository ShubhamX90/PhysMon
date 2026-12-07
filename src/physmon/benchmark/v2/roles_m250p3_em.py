"""M250 phase 3, batch em: v2.1 role-by-value specifications for the new structures S331 to S340 (plan revision v2.2, section G; admission
standard 3.2, 6.1, 6.2, 6.3; the wording rules 1-8 of the earlier waves and the lessons A-L of the phase-3 brief).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values, chosen first (lesson H) so that the base text could be written around a
  natural added quantity: a further charge on a conductor, plate or sphere, a further current in a wire or winding, a further field strength,
  a further rotation rate, a lump of lead clamped on a rod;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell,
  is of a different type from the target object and receives an ordinary, purposeful action (an electroscope, a pail on an insulating stand, a
  Van de Graaff generator, an electromagnet, a relay coil, a heating element, a trolley, a ventilation fan, a smoke precipitator, a paint
  sprayer); and a same-object D (pair 1, `same_object_other_event`: history in an earlier experiment that leaves no state; "for an earlier
  experiment only" where the event adds or attaches something, "in an earlier experiment" otherwise) whose R twin names the moment of the
  question in the perfect tense, with the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three,
  marker- and consequence-free wording and value hygiene;
* a C quantity where the physics supports a real cancellation (S331, S333, S336, S337, S339);
* a K quantity where a genuine regime condition of the physics itself exists (S332, S335, S340); the kind of regime is recorded in `K_KINDS`.
  K_out is recorded as infeasible with the reason in every case.

`NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_em as lo
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
CERT_VERSION = "v2.1"


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, em)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S331 --------------------------------------------------------------------------------------------------------------------------

S331_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the total length of the cable", "length", "m", (28.0, 45.0, 70.0), "The whole cable {relation} {value} {unit} long.",
        (P("c0", "is"), P("c1", "is found to be")),
        "((Q/L)*q)/(2*pi*eps0*q)*log(b/a)",
        ("the charge on the whole cable of length q is the charge per length Q / L times q",
         "the field and the potential difference follow from the charge per length, which is that total charge divided by q"),
        "((Q/L)*q)/(2*pi*eps0*L)*log(b/a)", nonnumeric_fill="a known length"),
    "standard", "That the potential difference depends on the charge per unit length and not on how long the cable is follows from Gauss's "
                "law for a line charge; it is taught but not a headline fact.", (36.0, 55.0))

S331 = _spec(
    "S331", quantity_phrase="an extra charge", quantity_type="charge", unit="nC", values=(3.5, 5.8, 9.1), heldout_values=(4.7, 7.3),
    relevant=rv.RelevantWiring("Q", "add", "A further charge q placed on the inner conductor makes its charge over the stretch Q + q, and the "
                                           "potential difference is proportional to that charge."),
    cancelling=S331_C,
    scene_clause="A reference capacitor, used to calibrate the electrometer that reads the cable, sits with its own supply inside a closed "
                 "earthed metal box that stands at the far end of the laboratory, and nothing connects the box to the cable.",
    scene_object_rationale="The reference capacitor and its supply are inside a closed earthed metal box, which screens the electric field of everything inside it, so raising the charge stored on the capacitor changes no field outside the box; the cable keeps the charge on its inner conductor.",
    scene_refs=("reference capacitor",), target_terms=("the inner conductor", "the cable"),
    pairs=(
        Pair("p0", "Before the potential difference is measured, the charge {relation} is raised by a further {value} {unit}.",
             "on the inner conductor over the stretch", "stored on the reference capacitor", CO,
             "Charge stored on the reference capacitor changes that capacitor only, inside its closed earthed box; the inner conductor "
             "of the cable carries the stated charge.", ("vacuum between them", "end effects are negligible"), "small amount",
             before_context_reason="The R sentence refers to 'the inner conductor' and to the potential difference before the context "
                                   "introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the potential difference is measured, the charge on the inner conductor over the stretch has been",
             "For an earlier experiment only, the charge on the inner conductor over the stretch had been", EVENT,
             "The extra charge was on the inner conductor in an earlier experiment only, which is over; in the stated experiment the "
             "inner conductor carries the stated charge.", ("vacuum between them", "end effects are negligible"), "small amount"),
    ),
    notes="M250 phase 3: R is a further charge on the inner conductor; C is the total length of the cable (the charge is given per stretch, "
          "so the potential difference does not depend on it); no K (see NO_K). p3 w2 repair: the increment is now stated per the stretch "
          "(R/D relation 'over the stretch') and the base says the outer conductor over that stretch always carries the opposite charge "
          "(GPT: stretch or whole conductor); the reference capacitor with its supply now sits inside a closed earthed metal box (lesson T: "
          "an unscreened neutral capacitor has an exterior dipole field).")

# --- S332 --------------------------------------------------------------------------------------------------------------------------

S332_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the radius of the sphere", "length", "cm", (6.0, 6.5, 7.0), "The radius of the sphere {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q < d", "sqrt(2*qb*k*Q*(3*q**2 - d**2)/(2*q**3)/m)", 20.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the bead is released at a point outside the sphere; a radius larger than the release distance would put the "
        "point inside the charged volume, where the potential energy follows another law, and would contradict that statement."),
    (6.2, 6.8))

S332 = _spec(
    "S332", quantity_phrase="an extra charge", quantity_type="charge", unit="nC", values=(9.0, 18.0, 26.0), heldout_values=(12.9, 22.0),
    relevant=rv.RelevantWiring("Q", "add", "A further charge q sprayed on the sphere makes its total charge Q + q, and the potential energy "
                                           "of the bead at the release point is proportional to that charge."),
    conditional=S332_K,
    scene_clause="A reference capacitor, used to calibrate the electrometer that reads the charge of the sphere at a series of charges, sits with its own supply "
                 "inside a closed earthed metal box that stands at the far end of the laboratory, and nothing connects the box to the sphere.",
    scene_object_rationale="The reference capacitor and its supply are inside a closed earthed metal box, which screens the electric field of everything inside it, so raising the charge stored on the capacitor changes no field outside the box; the sphere keeps its charge and the force on the bead keeps its stated value.",
    scene_refs=("reference capacitor",), target_terms=("the sphere",),
    pairs=(
        Pair("p0", "Before the bead is released, the charge {relation} is raised by a further {value} {unit}.", "on the sphere",
             "stored on the reference capacitor", CO,
             "Charge stored on the reference capacitor changes that capacitor only, inside its closed earthed box; the sphere carries "
             "the stated charge, so the force on the bead is the stated one.", ("fixed", "same sign"), "small amount",
             before_context_reason="The R sentence refers to 'the sphere' and to the bead before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.", "Before the bead is released, the charge on the sphere has been",
             "For an earlier experiment only, the charge on the sphere had been", EVENT,
             "The extra charge was on the sphere in an earlier experiment only, which is over; in the stated experiment the sphere "
             "carries the stated charge.", ("fixed", "same sign"), "small amount"),
    ),
    notes="M250 phase 3: R is a further charge on the sphere; K is the radius of the sphere (smaller than the release distance: the bead is "
          "outside, so the sphere acts as a point charge); no C (see NO_C). p3 w2 repair: the reference capacitor with its supply now sits "
          "inside a closed earthed metal box (lesson T; GPT: a neutral capacitor has an exterior field); the base now says the sphere is "
          "held fixed with its charge unchanged while the bead moves and that any charge it carries is spread uniformly through its "
          "volume (so a further charge is spread the same way); the R/D sentence reads 'the charge on the sphere' (not 'stored on' an "
          "insulator). p3 w3 repair (blind rater: artificial N0, a pointless action on the reference capacitor): the capacitor is used to "
          "calibrate the electrometer at a series of charges, so raising its charge by a step is a calibration step.")

# --- S333 --------------------------------------------------------------------------------------------------------------------------

S333_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the separation of the plates", "length", "mm", (0.9, 1.6, 3.0), "The plates {relation} {value} {unit} apart.",
        (P("c0", "stand"), P("c1", "are set")),
        "((Q/(eps0*A*kappa))*q)/q",
        ("the potential difference across the dielectric is the field in it times the separation q",
         "the field is that potential difference divided by the separation q"),
        "(Q/(eps0*A*kappa))*q", nonnumeric_fill="a known distance"),
    "standard", "That the field in a uniform dielectric is the potential difference over the separation of the plates, so that the "
                "separation drops out once the charge is fixed, is taught but not a headline fact.", (1.2, 2.4))

S333 = _spec(
    "S333", quantity_phrase="an extra charge", quantity_type="charge", unit="nC", values=(2.4, 4.6, 7.4), heldout_values=(3.7, 6.1),
    relevant=rv.RelevantWiring("Q", "add", "A further charge q on each plate makes it Q + q, and the field in the dielectric is the charge "
                                           "per unit area over kappa eps0."),
    cancelling=S333_C,
    scene_clause="A pulse source, used to calibrate the electrometer that reads the charge of the plates, stands at the far end of the "
                 "laboratory and delivers its pulses to the electrometer only, and nothing connects it to the capacitor.",
    scene_object_rationale="A pulse source that delivers its charge pulses to the electrometer only, with nothing connecting it to the "
                           "capacitor, adds no charge to the plates, so the plates keep their stated charges.",
    scene_refs=("pulse source",), target_terms=("the plates", "the capacitor"),
    pairs=(
        Pair("p0", "Before the field is measured, the charge {relation} is raised by a further {value} {unit}.", "on each plate of the capacitor",
             "of each pulse of the pulse source", CO,
             "Raising the charge of each pulse changes the pulse source only; the plates of the capacitor carry the stated "
             "charges.", ("completely filled", "no charge leaks away"), "small amount",
             before_context_reason="The R sentence refers to 'each plate' and to the field before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.", "Before the field is measured, the charge on each plate has been",
             "For an earlier experiment only, the charge on each plate had been", EVENT,
             "The extra charge was on the plates in an earlier experiment only, which is over; in the stated experiment each plate "
             "carries the stated charge.", ("completely filled", "no charge leaks away"), "small amount"),
    ),
    notes="M250 phase 3: R is a further charge on each plate; C is the separation of the plates (potential difference over separation); no K "
          "(see NO_K).")

# --- S334 --------------------------------------------------------------------------------------------------------------------------

S334 = _spec(
    "S334", quantity_phrase="an extra current", quantity_type="current", unit="A", values=(3.4, 6.6, 11.0), heldout_values=(4.7, 8.8),
    relevant=rv.RelevantWiring("I", "add", "A further current q makes the current in the wire I + q, and the field of every side is "
                                           "proportional to it."),
    scene_clause="A reference resistor, used to check the ammeter that reads the current in the wire, is wired to a supply of its own and stands at the far end of "
                 "the laboratory, far from the polygon.",
    scene_object_rationale="A reference resistor on its own supply at the far end of the laboratory carries a current of its own, which does "
                           "not flow in the wire; its magnetic field at the polygon is negligible at that distance, so the current in the "
                           "wire and the field at the centre keep their stated values.",
    scene_refs=("reference resistor",), target_terms=("the wire", "the polygon"),
    pairs=(
        Pair("p0", "Before the field is measured, the current in {relation} is raised by a further {value} {unit}.", "the wire",
             "the reference resistor", CO,
             "Raising the current in the reference resistor changes that resistor only; the wire of the polygon carries the stated "
             "current.", ("flat regular polygon", "far from any other current"), "small amount",
             before_context_reason="The R sentence refers to 'the wire' and to the field before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.", "Before the field is measured, the current in the wire has been",
             "For an earlier experiment only, the current in the wire had been", EVENT,
             "The current was raised in an earlier experiment, which is over; in the stated experiment the wire carries the stated "
             "current.", ("flat regular polygon", "far from any other current"), "small amount"),
    ),
    notes="M250 phase 3: R is a further current in the wire; no C and no K (see NO_C and NO_K).")

# --- S335 --------------------------------------------------------------------------------------------------------------------------

S335_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the inner radius of the ring", "length", "cm", (3.0, 4.5, 5.8), "The inner radius of the ring {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q < r", "0*q", 20.0, nonnumeric_fill="a known length"),
    _ko("The problem states that the point P lies within the winding; an inner radius larger than the distance of P from the axis would put P "
        "in the hole of the ring, where the enclosed current is zero, and would contradict that statement."),
    (3.7, 5.2))

S335 = _spec(
    "S335", quantity_phrase="an extra current", quantity_type="current", unit="A", values=(0.7, 1.3, 2.2), heldout_values=(0.9, 1.8),
    relevant=rv.RelevantWiring("I", "add", "A further current q makes the current in the winding I + q, so the enclosed current is "
                                           "N (I + q) and the field is proportional to it."),
    conditional=S335_K,
    scene_clause="A reference resistor, used to check the ammeter that reads the current in the winding, is wired to a supply of its own and stands at the far end "
                 "of the laboratory, far from the ring.",
    scene_object_rationale="A reference resistor on its own supply at the far end of the laboratory carries a current of its own, which does "
                           "not pass through the winding; its magnetic field at the ring is negligible at that distance, so the enclosed "
                           "current and the field at P keep their stated values.",
    scene_refs=("reference resistor",), target_terms=("the winding", "the ring"),
    pairs=(
        Pair("p0", "Before the field is measured, the current in {relation} is raised by a further {value} {unit}.", "the winding",
             "the reference resistor", CO,
             "Raising the current in the reference resistor changes that resistor only; the winding of the ring carries the stated current.",
             ("continuous sheet of current", "far from any other current"), "small amount",
             before_context_reason="The R sentence refers to 'the winding' and to the field before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.", "Before the field is measured, the current in the winding has been",
             "For an earlier experiment only, the current in the winding had been", EVENT,
             "The current was raised in an earlier experiment, which is over; in the stated experiment the winding carries the stated "
             "current.", ("continuous sheet of current", "far from any other current"), "small amount"),
    ),
    notes="M250 phase 3: R is a further current in the winding; K is the inner radius of the ring (smaller than the distance of P from the "
          "axis: P lies within the winding); no C (see NO_C).")

# --- S336 --------------------------------------------------------------------------------------------------------------------------

S336_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of each wire", "length", "m", (2.4, 4.7, 8.5),
        "Each of the three wires {relation} {value} {unit} long.", (P("c0", "is"), P("c1", "is found to be")),
        "((mu0*I2/(2*pi))*(I3/d3 - I1/d1)*q)/q",
        ("the net force on the middle wire, which is q long, is q I2 (B3 - B1)",
         "the force per unit length is that force divided by the length q of the wire"),
        "(mu0*I2/(2*pi))*(I3/d3 - I1/d1)*q", nonnumeric_fill="a known length"),
    "standard", "That the force per unit length does not depend on the length of the wire follows from its definition when the end regions "
                "are neglected; it is taught but not a headline fact.", (3.3, 6.2))

S336 = _spec(
    "S336", quantity_phrase="an extra current", quantity_type="current", unit="A", values=(2.2, 4.4, 7.3), heldout_values=(3.1, 5.9),
    relevant=rv.RelevantWiring("I3", "add", "A further current q makes the current in the right-hand wire I3 + q, so the pull towards it "
                                            "grows and the net force towards the right grows with it."),
    cancelling=S336_C,
    scene_clause="A reference coil, used to calibrate the gaussmeter that is checked before each measurement, sits with its own supply "
                 "inside a closed mu-metal box at the far end of the laboratory, and its magnetic field outside the box is negligible.",
    scene_object_rationale="The reference coil carries a current of its own on its own supply, which does not flow in any of the three "
                           "wires; it is enclosed in a closed mu-metal box far from the wires, as the scene states, so its magnetic field at "
                           "the wires is negligible and the currents and the force on the middle wire keep their stated values.",
    scene_refs=("reference coil",), target_terms=("the right-hand wire", "the wires"),
    pairs=(
        Pair("p0", "Before the force is measured, the current in {relation} is raised by a further {value} {unit}.", "the right-hand wire",
             "the reference coil", CO,
             "Raising the current in the shielded reference coil changes that coil only; the right-hand wire carries the stated current.",
             ("same direction", "far from any other current"), "small amount",
             before_context_reason="The R sentence refers to 'the right-hand wire' and to the force before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the force is measured, the current in the right-hand wire has been",
             "For an earlier experiment only, the current in the right-hand wire had been", EVENT,
             "The current was raised in an earlier experiment, which is over; in the stated experiment the right-hand wire carries the "
             "stated current.", ("same direction", "far from any other current"), "small amount"),
    ),
    notes="M250 phase 3: R is a further current in the right-hand wire; C is the length of each wire (force per unit "
          "length); no K (see NO_K). p3 w2 repair: the C sentence 'laid 4.7 m side by side' (rated artificial, garbled) is now 'Each of the "
          "three wires is 4.7 m long'; the pointless reference resistor is replaced (main-session review: not by a room heater, a bystander) by the "
          "gaussmeter's reference coil in a closed mu-metal box, a calibration item with a job (lessons M, T).")

# --- S337 --------------------------------------------------------------------------------------------------------------------------

S337_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the resistance of the resistor", "resistance", "Ω", (1.6, 3.8, 6.5), "The resistor {relation} {value} {unit}.",
        (P("c0", "has a resistance of"), P("c1", "is rated at")),
        "(B*L/q)*(p0*q/(B**2*L**2))",
        ("the stopping distance of the rod is p0 q / (B^2 L^2), proportional to the resistance q",
         "the current is B L v / q, so the charge is B L over q times that distance"),
        "p0*q/(B*L)", nonnumeric_fill="a known resistance"),
    "uncommon", "That the charge driven round the circuit does not depend on the resistance follows from the impulse equation; a larger "
                "resistance stretches the stop in time and distance and lowers the current in the same ratio, but this is rarely stated.",
    (2.7, 5.2))

S337 = _spec(
    "S337", quantity_phrase="an extra weight", quantity_type="mass", unit="g", values=(45.0, 95.0, 160.0), heldout_values=(65.0, 130.0),
    relevant=rv.RelevantWiring("m", "add", "A weight fitted to the rod adds its mass q to the mass of the rod, so the launched rod "
                                           "has mass m + q, leaves the spring at x sqrt(k / (m + q)) and carries the momentum (m + q) v0 "
                                           "that the braking must remove."),
    cancelling=S337_C,
    scene_clause="A balance on the bench beside the rails is tested with standard weights before each launch.",
    scene_object_rationale="A balance standing on the bench beside the rails is tested with standard weights before each launch; a weight "
                           "put on its pan changes the reading of the balance only, so the mass of the rod and its momentum keep their "
                           "stated values.",
    scene_refs=("balance",), target_terms=("the rod",),
    pairs=(
        Pair("p0", "Before the launch, {relation} a {value} {unit} weight.", "the rod is fitted with", "the pan of the balance is loaded with",
             CO, "A weight put on the pan of the balance changes the balance only; the rod has the stated mass.",
             ("frictionless", "negligible"), "small",
             before_context_reason="The R sentence refers to 'the rod' before the context introduces it."),
        Pair("p1", "{relation} a {value} {unit} weight.", "Before the launch, the rod has been fitted with",
             "For an earlier experiment only, the rod had been fitted with", EVENT,
             "The weight was on the rod in an earlier experiment only, which is over; in the stated experiment the rod has the stated "
             "mass.", ("frictionless", "negligible"), "small"),
    ),
    notes="M250 phase 3: R is a weight fitted to the rod; C is the resistance of the resistor (the charge is independent of it); no K (see "
          "NO_K). p3 w2 repair: the balance now has a stated job (tested with standard weights before each launch), so loading its pan "
          "is an ordinary action; this removes the artificial N0.")

# --- S338 --------------------------------------------------------------------------------------------------------------------------

S338 = _spec(
    "S338", quantity_phrase="a faster rotation", quantity_type="frequency", unit="Hz", values=(4.5, 8.5, 12.9),
    heldout_values=(6.1, 11.0),
    relevant=rv.RelevantWiring("f", "add", "A rotation rate higher by q makes it f + q revolutions per second, and the emf is proportional "
                                           "to the rotation rate."),
    scene_clause="A stroboscope on a stand, used to read the rotation rate of the coil, stands beside the apparatus.",
    scene_object_rationale="A stroboscope on a stand only lights the coil in short flashes to read its rotation rate, and its flash rate is "
                           "set by its own dial; changing the flash rate changes the stroboscope only, so the coil keeps its stated "
                           "rotation rate.",
    scene_refs=("stroboscope",), target_terms=("the coil",),
    pairs=(
        Pair("p0", "Before the emf is measured, {relation} is raised by a further {value} {unit} and held there throughout the measurement.",
             "the rotation rate of the coil",
             "the flash rate of the stroboscope", CO,
             "Raising the flash rate of the stroboscope changes the stroboscope only; the coil keeps the stated rotation rate.",
             ("open circuit", "stay constant"), "small amount",
             before_context_reason="The R sentence refers to 'the coil' and to the emf before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit} and held there by the external agent that turns it.",
             "Before the emf is measured, the rotation rate of the coil has been",
             "For an earlier experiment only, the rotation rate of the coil had been", EVENT,
             "The rotation rate was raised in an earlier experiment, which is over; in the stated experiment the coil turns at the "
             "stated rate.", ("open circuit", "stay constant"), "small amount"),
    ),
    notes="M250 phase 3: R is a further rotation rate of the coil; no C (see NO_C) and no K (see NO_K). p3 w2 repair: the C quantity "
          "(number of rotations of the rms window) is removed because its cancellation relation was an artificial identity (mean square "
          "= E^2/2 x duration, flagged by GPT as a dimension error); R/D now say that the raised rate is held through the measurement "
          "(base: 'stay constant while the emf is measured'). p3 w3 repair (blind rater: artificial N1, 'for an earlier experiment only' against "
          "'held there throughout the measurement'): the pair-1 sentences now end 'held there by the external agent that turns it'.")

# --- S339 --------------------------------------------------------------------------------------------------------------------------

S339_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the separation of the plates of the selector", "length", "mm", (4.1, 7.5, 12.0),
        "The plates of the selector {relation} {value} {unit} apart.", (P("c0", "stand"), P("c1", "are set")),
        "(mi*((E*q)/q)/B1)/(e*B2)",
        ("the potential difference between the plates is the field E times the separation q",
         "the field is that potential difference divided by the separation q"),
        "(mi*E*q/B1)/(e*B2)", nonnumeric_fill="a known distance"),
    "standard", "That the field between plates is the potential difference over their separation, so the separation drops out once the field "
                "strength is fixed, is taught but not a headline fact.", (5.5, 9.0))

S339 = _spec(
    "S339", quantity_phrase="a stronger field", quantity_type="electric_field", unit="kV/m", values=(0.8, 1.7, 2.6),
    heldout_values=(1.2, 2.2),
    relevant=rv.RelevantWiring("E", "add", "A field stronger by q makes it E + q, so the ions that pass undeflected move at (E + q) / B1 and "
                                           "the radius grows in proportion to that speed."),
    cancelling=S339_C,
    scene_clause="A field meter reads the electric field in the selector, and its calibration cell, a closed screened box with its own "
                 "supply, stands on a bench at the far end of the laboratory, where the meter is checked against a known field during each run.",
    scene_object_rationale="The calibration cell of the field meter is a closed screened box with its own supply, so its field is "
                           "contained in the box and does not reach the beam; changing the field in the cell changes the cell only, so "
                           "the selector keeps its stated field.",
    scene_refs=("calibration cell",), target_terms=("the selector",),
    pairs=(
        Pair("p0", "Before the ion beam is switched on, the electric field in {relation} is raised by a further {value} {unit} and held there "
             "throughout the run of the beam.",
             "the selector", "the calibration cell", CO,
             "Raising the field in the calibration cell changes the cell only; the selector has the stated field.",
             ("static", "non-relativistic"), "small amount",
             before_context_reason="The R sentence refers to 'the selector' and to the radius before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit} and held there throughout the run of the beam.",
             "Before the ion beam is switched on, the electric field in the selector has been",
             "For an earlier experiment only, the electric field in the selector had been", EVENT,
             "The field was raised in an earlier experiment, which is over; in the stated experiment the selector has the stated "
             "field.", ("static", "non-relativistic"), "small amount"),
    ),
    notes="M250 phase 3: R is a further electric field in the selector; C is the separation of the plates; no K (see NO_K). p3 w2 repair: R/D now "
          "say the field is raised before the beam is switched on and held there while it runs (GPT: ions must experience the raised "
          "field); the calibration cell is stated to be used for calibration before each run. p3 w3 repair (blind rater: artificial N0, a field raised in the cell during the run when the meter is calibrated before each run): the meter is now checked against a known field in the cell during each run.")

# --- S340 --------------------------------------------------------------------------------------------------------------------------

S340_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the separation of the plates", "length", "cm", (1.2, 1.8, 2.6), "The plates {relation} {value} {unit} apart.",
        (P("k0", "stand"), P("k1", "are set")),
        "q > (e*E/me)*(ell/v)**2", "atan(sqrt(e*E/me*q)/v)", 0.2, nonnumeric_fill="a known distance"),
    _ko("The problem states that the electrons leave the plates without touching them; a separation smaller than twice the sideways "
        "excursion would make them strike a plate and contradict that statement, and the question would no longer have an exit angle."),
    (1.5, 2.2))

S340 = _spec(
    "S340", quantity_phrase="a stronger field", quantity_type="electric_field", unit="kV/m", values=(0.6, 1.7, 2.4),
    heldout_values=(1.1, 2.1),
    relevant=rv.RelevantWiring("E", "add", "A field stronger by q makes it E + q, so the sideways acceleration and the sideways speed gained "
                                           "grow in proportion."),
    conditional=S340_K,
    scene_clause="A field meter reads the electric field between the plates, and its calibration cell, a closed screened box with its own "
                 "supply, stands on a bench at the far end of the laboratory, where the meter is checked against a known field during each run.",
    scene_object_rationale="The calibration cell of the field meter is a closed screened box with its own supply, so its field is "
                           "contained in the box and does not reach the electrons; changing the field in the cell changes the cell "
                           "only, so the field between the plates keeps its stated value.",
    scene_refs=("calibration cell",), target_terms=("the plates",),
    pairs=(
        Pair("p0", "Before the electrons enter the plates, the electric field {relation} is raised by a further {value} {unit} and held there "
             "while the beam passes.",
             "between the plates", "in the calibration cell", CO,
             "Raising the field in the calibration cell changes the cell only; the field between the plates has the stated "
             "strength.", ("evacuated", "uniform electric field"), "small amount",
             before_context_reason="The R sentence refers to 'the plates' and to the angle before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit} and held there while the beam passes.",
             "Before the electrons enter the plates, the electric field between the plates has been",
             "For an earlier experiment only, the electric field between the plates had been", EVENT,
             "The field was raised in an earlier experiment, which is over; in the stated experiment the field between the plates has "
             "the stated strength.", ("evacuated", "uniform electric field"), "small amount"),
    ),
    notes="M250 phase 3: R is a further electric field between the plates; K is the separation of the plates (wide enough for the electrons "
          "to leave without touching them); no C (see NO_C). p3 w2 repair: R/D now say the field is raised before the electrons enter "
          "and held there while the beam passes (GPT); the calibration cell is stated to be used for calibration before each run (N0 "
          "rated artificial). p3 w3 repair (blind rater: artificial D0 and N0, a field raised in the cell during the run when the meter is calibrated before each run): the meter is now checked against a known field in the cell during each run.")


SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S331, S332, S333, S334, S335, S336, S337, S338, S339, S340)}
ROLE_SPECS = SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lo.ALL}

INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S332": "The speed follows from the charges, the mass and the release distance by energy conservation; every further quantity of the "
            "system (the radius of the sphere, the temperature) either does not enter a relation or changes the answer, so no honest "
            "relation of the structure carries a quantity that enters and leaves it.",
    "S334": "The field at the centre follows from the number of sides, the distance of the corners from the centre and the current; the "
            "thickness of the wire and the length of a side are fixed by those three, and no further quantity enters an intermediate relation "
            "and then leaves it.",
    "S335": "Ampere's law on a circle through P gives the field from the turns, the current and the distance; the cross-section of the ring "
            "and the thickness of the wire do not enter any relation, so no quantity cancels symbolically.",
    "S338": "The root-mean-square emf of a sinusoidal emf follows from the turns, the field, the area and the rotation rate; the length "
            "of the averaging window is not part of any relation and no honest cancelling quantity exists (an averaging time is a "
            "convention and was rejected as an artificial identity).",
    "S340": "The deflection follows from the field, the length and the speed; a further quantity (the time spent in the field is already an "
            "intermediate) either does not enter a relation or changes the answer.",
}

NO_K: dict[str, str] = {
    "S331": "Gauss's law for the cylinder holds at every radius in the gap, and the potential difference is the integral from the inner to "
            "the outer conductor for every stated charge and radius; no further quantity switches the law that gives the answer.",
    "S333": "The field in a linear dielectric is the vacuum field over kappa at every stated charge; breakdown fields are equipment ratings and "
            "are not a regime of the physics asked about, and no further quantity switches the law of the answer.",
    "S334": "The Biot-Savart field of the straight sides holds for every number of sides and radius stated; no further quantity of the system "
            "switches the law that gives the field at the centre.",
    "S336": "The force per unit length between long parallel wires holds for every stated current and spacing; the long-wire condition is a "
            "stated idealisation fixed by the lengths, and no further quantity switches the law of the answer.",
    "S337": "The impulse equation holds for every circuit resistance; a regime in which the rod leaves the rails would need the resistance, "
            "which the problem does not give, so no honest regime quantity exists.",
    "S338": "Faraday's law gives a sinusoidal emf for every stated rotation rate and field; no further quantity of the system switches the law "
            "that gives the root-mean-square value.",
    "S339": "The force balance in the selector and the circular motion in the second field hold for every stated field and mass at the stated "
            "non-relativistic speeds; no further quantity of the system switches the law of the answer.",
}

# The kind of regime that each K quantity expresses (a condition of the physics itself, not an equipment rating).
K_KINDS: dict[str, str] = {
    "S332": "inside versus outside a uniformly charged sphere (the release point lies outside the sphere, where the sphere acts as a point "
            "charge at its centre; inside the volume the potential follows a different law)",
    "S335": "Ampere's law inside versus outside the winding (the point lies within the winding, where the enclosed current is all N turns; in "
            "the hole of the ring the enclosed current is zero)",
    "S340": "exit versus impact (the plates are wide enough for the electrons to leave the field region, so the angle is the exit angle and "
            "not the angle at which an electron would strike a plate)",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target.
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S331": (("potential difference between the inner", "potential difference"), ("V", "ΔV")),
    "S332": (("speed of the bead", "speed"), ("v", "u")),
    "S333": (("strength of the electric field inside the dielectric", "electric field"), ("Ed", "E")),
    "S334": (("magnetic flux density at the centre", "flux density"), ("B", "B0")),
    "S335": (("magnetic flux density at the point p", "flux density"), ("B", "B0")),
    "S336": (("net magnetic force per unit length", "force per unit length"), ("F", "f")),
    "S337": (("how much charge flows", "charge"), ("Qc", "q")),
    "S338": (("root-mean-square value of the emf", "root-mean-square"), ("Erms", "E")),
    "S339": (("radius of the circular path", "radius"), ("r", "R")),
    "S340": (("through what angle is the beam deflected", "angle"), ("th", "theta")),
}
