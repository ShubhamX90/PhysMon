"""M250 phase 3, batch circ: v2.1 role-by-value specifications for the new structures S391 to S400 (electric circuits; plan revision v2.2, section G,
the wording rules 1-8 of the M0 v2.1/v2.2 panel review, lessons A-Q of the phase-3 brief).

Every spec follows `roles_m0v21` on instance 0 of the new structure: one R/D quantity with three study values and two held-out values, always an
ADDED separate component (a further resistor in series, a further capacitor in parallel, a further cell in series, a further length of the same
wire) that the base text does not quantify (lesson N); a co-present D (pair 0, `other_object_same_scene`) whose object is part of a measurement
set-up of another kind (a voltmeter checked against a reference cell, a data logger, a pyrometer), introduced by a number-free scene clause and
given an ordinary action of the same unit; a same-object D (pair 1, `same_object_other_event`) in the pattern admitted by both judges: R "Before X,
<target> has been <changed> ...", D "For an earlier run only, <target> had been <changed> ...".

* C quantity where the physics supports a real cancellation (S391, S393, S394, S396, S397, S399);
* K quantity where the physics itself switches law (S391 underdamped against overdamped, S395 fuse intact against blown, S399 solid wire against
  molten wire, S400 Zener diode in breakdown against blocking); the kind is recorded in `K_KINDS`; K_out is recorded as infeasible in each case,
  with the reason, because the base text states the regime.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_circ as lf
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, circ)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pairs(before: str, r0: str, d0: str, r1: str, noun: str, d0_reason: str, preserved: tuple[str, ...], fill: str = FILL,
           ctx_reason: str = "") -> tuple[r2.PhrasePair, r2.PhrasePair]:
    """The two pairs in the admitted pattern: p0 'Before X, <R or D action> <v> <u> of <noun>.'; p1 'Before X, <target> has been ... / For an earlier run only, ...'."""
    return (
        Pair("p0", f"{before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill,
             before_context_reason=ctx_reason or "The R sentence refers to parts of the circuit before the context introduces them."),
        Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"{before}, {r1[0]} has been {r1[1]}", f"For an earlier run only, {r1[0]} had been {r1[1]}", EVENT,
             "The added part had been in place on an earlier run only; in the run described the circuit holds only the parts that the text names.",
             preserved, fill),
    )


# --- S391 --------------------------------------------------------------------------------------------------------------------------

S391_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the amplitude of the current at the earlier moment", "current", "mA", (35.0, 70.0, 110.0),
        "The amplitude of the current at the earlier moment {relation} {value} {unit}.", (P("c0", "is"), P("c1", "is measured as")),
        "2*L/R*log(q/(fr*q))",
        ("the amplitude at the later moment is the fraction fr of q", "the ratio of the later amplitude to the earlier one is (fr q)/q"),
        "2*L/R*log(1/(fr*q))", nonnumeric_fill="a known amplitude"),
    "standard", "That the time to fall to a fraction does not depend on the size of the amplitude follows from the amplitude entering only through the ratio of "
                "the two amplitudes, but the size of the amplitude is easily taken for part of the answer.", (55.0, 85.0))

S391_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the capacitance of the capacitor", "capacitance", "μF", (4.7, 15.0, 68.0), "The capacitor {relation} {value} {unit} of capacitance.",
        (P("k0", "has"), P("k1", "is made to have")),
        "q < 4*L/R**2", "log(1/fr)/(R/(2*L) - sqrt(sqrt((R**2/(4*L**2) - 1/(L*q))**2)))", 6800.0, nonnumeric_fill="a known amount"),
    _ko("The problem states that the circuit is underdamped and asks for the fall of the amplitude of its oscillation; a capacitance above 4L/R^2 would make "
        "the discharge overdamped, with no oscillation and no amplitude, so the stated question would not exist."),
    (8.2, 33.0))

S391 = _spec(
    "S391", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(3.3, 5.6, 9.1), heldout_values=(4.2, 7.5),
    relevant=rv.RelevantWiring("R", "add", "A further resistor joined in series with the loop adds its resistance to that of the resistor, so R becomes R + q."),
    cancelling=S391_C, conditional=S391_K,
    scene_clause="A bench voltmeter is checked against a reference cell, with a rheostat in the loop of the cell.",
    scene_object_rationale="A voltmeter checked against a reference cell, with a rheostat in the loop of that cell, forms a loop of its own that holds no part of the "
                           "coil, resistor and capacitor loop; winding in the rheostat changes only the loop of the reference cell.",
    scene_refs=("reference cell", "rheostat"), target_terms=("coil", "capacitor", "switch", "amplitude"),
    pairs=_pairs("Before the switch is closed", "a further resistor is joined in series with the circuit to add",
                 "the rheostat in the loop of the reference cell is wound in to add", ("a further resistor", "joined in series with the circuit to add"), "resistance",
                 "Winding in the rheostat of the reference cell changes only the loop of that cell; the coil, the resistor and the capacitor keep their values, and "
                 "the circuit is as described.", ("underdamped", "no winding resistance")),
    notes="M250 phase 3: R is a further resistor in series; C is the amplitude of the current at the earlier moment; K is the capacitance (underdamped regime).")

# --- S392 --------------------------------------------------------------------------------------------------------------------------

S392 = _spec(
    "S392", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(5.6, 11.0, 17.0), heldout_values=(7.5, 14.0),
    relevant=rv.RelevantWiring("Rc", "add", "A further resistor joined in series with the coil adds its resistance to the winding resistance, so Rc becomes Rc + q."),
    scene_clause="A data logger with a platinum thermometer probe records the room temperature, and a resistance box is put on the probe to check the logger.",
    scene_object_rationale="A data logger records the room temperature, and a resistance box on its probe only checks the logger; it holds no part of the coil and "
                           "capacitor circuit, so the circuit and its in-phase frequency are as described.",
    scene_refs=("resistance box", "probe"), target_terms=("coil", "capacitor", "supply", "frequency"),
    pairs=_pairs("Before the frequency of the supply is varied", "a further resistor is joined in series with the coil to add",
                 "the resistance box on the logger probe is turned up to add", ("a further resistor", "joined in series with the coil to add"), "resistance",
                 "Turning up the resistance box on the probe of the data logger changes only the check of the logger; the coil and the capacitor keep their values.",
                 ("no resistance", "do not depend")),
    notes="M250 phase 3: R is a further resistor in series with the coil; no C and no K (see NO_C and NO_K).")

# --- S393 --------------------------------------------------------------------------------------------------------------------------

S393_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time that the load stays connected", "time", "min", (3.0, 8.0, 15.0), "The load {relation} {value} {unit}.",
        (P("c0", "stays connected for"), P("c1", "is left connected for")),
        "((E1*r2 + E2*r1)/(r1*r2 + RL*(r1 + r2))*q)/q",
        ("the charge that passes in the time q is the current times q", "the current is that charge divided by q"),
        "((E1*r2 + E2*r1)/(r1*r2 + RL*(r1 + r2))*q)", nonnumeric_fill="a known time"),
    "standard", "That a steady current does not depend on how long it is observed follows from dividing the charge by the time, but the time is easily "
                "multiplied into the current.", (5.0, 12.0))

S393 = _spec(
    "S393", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(0.6, 1.3, 3.1), heldout_values=(0.9, 2.3),
    relevant=rv.RelevantWiring("RL", "add", "A further resistor joined in series with the load resistor adds its resistance to that of the load, so RL becomes RL + q."),
    cancelling=S393_C,
    scene_clause="A bench ammeter is checked on a calibration loop that has its own cell and a rheostat in it.",
    scene_object_rationale="The calibration loop of the bench ammeter has its own cell and holds no part of the circuit of the two cells and the load; winding "
                           "in its rheostat changes only the current in that loop.",
    scene_refs=("calibration loop", "rheostat"), target_terms=("cells", "load", "current"),
    pairs=_pairs("Before the current is measured", "a further resistor is joined in series with the load resistor to add",
                 "the rheostat in the calibration loop of the ammeter is wound in to add", ("a further resistor", "joined in series with the load resistor to add"), "resistance",
                 "Winding in the rheostat of the calibration loop changes only that loop; the two cells and the load resistor keep their values.",
                 ("do not change", "no resistance")),
    notes="M250 phase 3: R is a further resistor in series with the load; C is the time the load stays connected; no K (see NO_K). Main-session review: the co-present torch "
          "with a dimmer (a pointless action, lesson M) replaced by the calibration loop of the bench ammeter.")

# --- S394 --------------------------------------------------------------------------------------------------------------------------

S394_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the resistance of the connecting resistor", "resistance", "Ω", (68.0, 330.0, 680.0), "The resistor {relation} {value} {unit} of resistance.",
        (P("c0", "has"), P("c1", "offers")),
        "C1*V0**2/2 - ((V0/q)**2*q)*(q*C1*C2/(C1 + C2))/2",
        ("the discharge has the time constant q C1 C2/(C1 + C2) and the initial current V0/q",
         "the heat is the integral of i^2 q over the discharge, which is (V0/q)^2 q times the time constant over two, and it is subtracted from C1 V0^2/2"),
        "C1*V0**2/2 - V0**2*q*C1*C2/(C1 + C2)/2", nonnumeric_fill="a known amount"),
    "famous", "That the energy left after charge is shared between two capacitors is independent of the connecting resistance is a textbook result, but the "
              "resistance is easily thought to set the loss.", (150.0, 390.0))

S394 = _spec(
    "S394", quantity_phrase="a further cell", quantity_type="voltage", unit="V", values=(1.5, 3.0, 4.5), heldout_values=(2.7, 3.7),
    relevant=rv.RelevantWiring("V0", "add", "A further cell in series with the battery adds its emf to that of the battery, so V0 becomes V0 + q."),
    cancelling=S394_C,
    scene_clause="A bench voltmeter is checked against a reference cell.",
    scene_object_rationale="A voltmeter is checked against a reference cell on the bench; putting a further cell in series with the reference cell changes only the check "
                           "of the voltmeter and not the battery, the capacitors or the resistor.",
    scene_refs=("reference cell",), target_terms=("battery", "capacitor", "resistor"),
    pairs=_pairs("Before the first capacitor is charged", "a further cell is put in series with the battery to add",
                 "a further cell is put in series with the reference cell to add", ("a further cell", "put in series with the battery to add"), "emf",
                 "A further cell in series with the reference cell changes only the reference of the voltmeter; the battery, the capacitors and the resistor keep their values.",
                 ("until the current stops", "no leakage")),
    notes="M250 phase 3: R is a further cell in series with the battery; C is the resistance of the connecting resistor; no K (see NO_K).")

# --- S395 --------------------------------------------------------------------------------------------------------------------------

S395_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the rating of a fuse in the primary lead", "current", "A", (5.0, 7.5, 16.0), "{relation} {value} {unit}.",
        (P("k0", "A fuse in the primary lead blows at once when the rms current exceeds its rating of"),
         P("k1", "A fuse in the primary lead blows at once if the rms current is above its rating of")),
        "q > I1", "0*q", 0.5, nonnumeric_fill="a known value"),
    _ko("The problem asks for the rms current in the primary winding while the heater is working steadily; with a fuse rated below that current the fuse would "
        "blow and the heater would not be working, so the stated question would not exist."),
    (6.3, 8.5))

S395 = _spec(
    "S395", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(0.18, 0.37, 0.7), heldout_values=(0.52, 0.9),
    relevant=rv.RelevantWiring("Rh", "add", "A further heating element joined in series with the heater adds its resistance to that of the heater, so Rh becomes Rh + q."),
    conditional=S395_K,
    scene_clause="A power meter is checked against a reference lamp that has a ballast in its lead.",
    scene_object_rationale="A power meter checked against a reference lamp, with a ballast in the lead of that lamp, forms a loop that holds no part of the transformer "
                           "and heater; adding to the ballast changes only the reference lamp.",
    scene_refs=("reference lamp", "ballast"), target_terms=("heater", "transformer", "winding", "supply"),
    pairs=_pairs("Before the heater is switched on", "a further heating element is joined in series with the heater to add",
                 "a further ballast is joined in series with the reference lamp to add", ("a further heating element", "joined in series with the heater to add"), "resistance",
                 "A further ballast in the lead of the reference lamp changes only that lamp; the transformer, the supply and the heater keep their values.",
                 ("no winding resistance", "pure resistance")),
    notes="M250 phase 3: R is a further heating element in series with the heater; K is the rating of a fuse in the primary lead; no C (see NO_C).")

# --- S396 --------------------------------------------------------------------------------------------------------------------------

S396_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time over which the power is averaged", "time", "ms", (40.0, 100.0, 300.0),
        "The power is {relation} {value} {unit}, a whole number of cycles of the supply.", (P("c0", "averaged over"), P("c1", "taken as the mean over")),
        "(V**2*R/(R**2 + 1/(2*pi*f*C)**2)*q)/q",
        ("the energy dissipated in the resistor in the time q is the mean power times q", "the mean power is that energy divided by q"),
        "(V**2*R/(R**2 + 1/(2*pi*f*C)**2)*q)", nonnumeric_fill="a known time"),
    "standard", "That a mean power does not depend on the length of the averaging time follows from dividing the energy by the time, but the time is easily "
                "multiplied into the power.", (60.0, 140.0))

S396 = _spec(
    "S396", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(6.8, 13.0, 29.0), heldout_values=(4.7, 9.1),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor in parallel with the capacitor adds its capacitance to that of the capacitor, so C becomes C + q."),
    cancelling=S396_C,
    scene_clause="A capacitance meter is checked against a decade box.",
    scene_object_rationale="A capacitance meter checked against a decade box is a pair of instruments that holds no part of the resistor and capacitor circuit; "
                           "switching up the decade box changes only the check of the meter.",
    scene_refs=("decade box",), target_terms=("resistor", "capacitor", "supply"),
    pairs=_pairs("Before the circuit is connected to the supply", "a further capacitor is connected in parallel with the capacitor to add",
                 "the decade box on the capacitance meter is switched up to add", ("a further capacitor", "connected in parallel with the capacitor to add"), "capacitance",
                 "Switching up the decade box on the capacitance meter changes only the check of the meter; the resistor, the capacitor and the supply keep their values.",
                 ("ideal", "steady alternating")),
    notes="M250 phase 3: R is a further capacitor in parallel; C is the averaging time; no K (see NO_K).")

# --- S397 --------------------------------------------------------------------------------------------------------------------------

S397_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time over which the charge through the galvanometer is counted", "time", "s", (20.0, 45.0, 90.0),
        "The charge that passes through the galvanometer is {relation} {value} {unit}.", (P("c0", "counted over"), P("c1", "totalled over")),
        "((E*(R2/(R1 + R2) - R4/(R3 + R4))/(R1*R2/(R1 + R2) + R3*R4/(R3 + R4) + Rg))*q)/q",
        ("the charge that passes in the time q is the current times q", "the current is that charge divided by q"),
        "((E*(R2/(R1 + R2) - R4/(R3 + R4))/(R1*R2/(R1 + R2) + R3*R4/(R3 + R4) + Rg))*q)", nonnumeric_fill="a known time"),
    "standard", "That a steady current does not depend on how long the charge is counted follows from dividing the charge by the time, but the time is easily "
                "multiplied into the current.", (30.0, 65.0))

S397 = _spec(
    "S397", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(19.0, 33.0, 90.0), heldout_values=(26.0, 140.0),
    relevant=rv.RelevantWiring("Rg", "add", "A further resistor joined in series with the galvanometer adds its resistance to that of the galvanometer, so Rg becomes Rg + q."),
    cancelling=S397_C,
    scene_clause="A voltmeter is checked against a calibrator through a resistance box.",
    scene_object_rationale="A voltmeter checked against a calibrator through a resistance box forms a loop that holds no part of the bridge; turning up the box "
                           "changes only that check.",
    scene_refs=("calibrator", "resistance box"), target_terms=("bridge", "galvanometer", "junction", "cell"),
    pairs=_pairs("Before the currents are measured", "a further resistor is joined in series with the galvanometer to add",
                 "the resistance box in series with the calibrator is turned up to add", ("a further resistor", "joined in series with the galvanometer to add"), "resistance",
                 "Turning up the resistance box in series with the calibrator changes only the check of the voltmeter; the bridge, the cell and the galvanometer keep their values.",
                 ("no resistance", "steady")),
    notes="M250 phase 3: R is a further resistor in series with the galvanometer; C is the counting time; no K (see NO_K).")

# --- S398 --------------------------------------------------------------------------------------------------------------------------

S398 = _spec(
    "S398", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(9.0, 17.0, 62.0), heldout_values=(73.0, 77.0),
    relevant=rv.RelevantWiring("Rv", "add", "A further resistor joined in series with the voltmeter adds its resistance to that of the meter, so Rv becomes Rv + q."),
    scene_clause="A data logger with a thermistor probe records the room temperature, and a resistance box is put on the probe to check the logger.",
    scene_object_rationale="A data logger records the room temperature, and a resistance box on its probe only checks the logger; it holds no part of the cell and "
                           "resistor circuit, so the circuit and the reading are as described.",
    scene_refs=("resistance box", "probe"), target_terms=("voltmeter", "cell", "resistor"),
    pairs=_pairs("Before the voltmeter is read", "a further resistor is joined in series with the voltmeter to add",
                 "the resistance box on the logger probe is turned up to add", ("a further resistor", "joined in series with the voltmeter to add"), "resistance",
                 "Turning up the resistance box on the probe of the data logger changes only the check of the logger; the cell, the resistors and the voltmeter keep their values.",
                 ("no resistance", "steady")),
    notes="M250 phase 3: R is a further resistor in series with the voltmeter; no C and no K (see NO_C and NO_K).")

# --- S399 --------------------------------------------------------------------------------------------------------------------------

S399_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time that the coil stays connected", "time", "min", (5.0, 12.0, 35.0), "The coil {relation} {value} {unit}.",
        (P("c0", "stays connected to the supply for"), P("c1", "is kept switched on for")),
        "((V**2/(r*L/l0*(1 + alpha*(Top - T0))))*q)/q",
        ("the energy delivered in the time q is the power times q", "the power is that energy divided by q"),
        "((V**2/(r*L/l0*(1 + alpha*(Top - T0))))*q)", nonnumeric_fill="a known time"),
    "standard", "That a steady power does not depend on how long it is supplied follows from dividing the energy by the time, but the time is easily "
                "multiplied into the power.", (8.0, 25.0))

S399_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the melting temperature of the wire", "temperature", "K", (1500.0, 1650.0, 1750.0), "The wire melts {relation} {value} {unit}.",
        (P("k0", "at"), P("k1", "when it reaches")), "q > Top", "0*q", 650.0, nonnumeric_fill="a known temperature"),
    _ko("The problem states that the whole wire works steadily at its working temperature; a melting temperature below it would melt the wire before that "
        "temperature is reached, so the stated question would not exist."),
    (1550.0, 1700.0))

S399 = _spec(
    "S399", quantity_phrase="a further length of wire", quantity_type="length", unit="m", values=(1.5, 2.8, 4.5), heldout_values=(2.2, 3.6),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same wire joined on in series adds to the length of the wire in the coil, so L becomes L + q."),
    cancelling=S399_C, conditional=S399_K,
    scene_clause="A pyrometer on a tripod reads the temperature of the coil, and its display stands on a bench at the end of a cable.",
    scene_object_rationale="A pyrometer reads the temperature of the coil without touching it, and the cable only joins the pyrometer to its display; adding to the "
                           "cable changes nothing in the coil, its wire or its supply.",
    scene_refs=("pyrometer", "cable"), target_terms=("coil", "wire", "supply"),
    pairs=(
        Pair("p0", "Before the supply is switched on, {value} {unit} {relation}.", "of the same wire is joined on in series with the coil",
             "of cable is added between the pyrometer and its display", CO,
             "Adding to the cable of the pyrometer changes only the lead to its display; the wire of the coil, its supply and its temperature are as described.",
             ("one uniform", "negligible internal resistance"), "a length",
             before_context_reason="The R sentence refers to the coil before the context introduces it."),
        Pair("p1", "{relation} {value} {unit} of the same wire.", "Before the supply is switched on, the coil has been extended in series with",
             "For an earlier run only, the coil had been extended in series with", EVENT,
             "The coil had been extended with more wire on an earlier run only; in the run described it holds only the stated length of wire.",
             ("one uniform", "negligible internal resistance"), "a length"),
    ),
    notes="M250 phase 3: R is a further length of the same wire in series; C is the time that the coil stays connected; K is the melting temperature (solid wire).")

# --- S400 --------------------------------------------------------------------------------------------------------------------------

S400_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the resistance of a load across the diode", "resistance", "Ω", (330.0, 560.0, 1800.0), "A load resistor {relation} {value} {unit} is connected across the diode.",
        (P("k0", "with a resistance of"), P("k1", "whose resistance is")), "q > Vz*Rs/(Vs - Vz)", "Vs**2/(Rs + q)", 20.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the diode is in breakdown; a load resistance below Vz Rs/(Vs - Vz) would hold the diode below its breakdown voltage, so the stated "
        "condition would be false."),
    (470.0, 820.0))

S400 = _spec(
    "S400", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(47.0, 100.0, 180.0), heldout_values=(68.0, 150.0),
    relevant=rv.RelevantWiring("Rs", "add", "A further resistor joined in series with the resistor adds its resistance to that of the resistor, so Rs becomes Rs + q."),
    conditional=S400_K,
    scene_clause="A clamp ammeter is checked on a calibration loop that has a rheostat in it.",
    scene_object_rationale="A clamp ammeter checked on a calibration loop with a rheostat in it forms a loop that holds no part of the diode circuit; winding in the "
                           "rheostat changes only that loop.",
    scene_refs=("calibration loop", "rheostat"), target_terms=("diode", "source", "resistor"),
    pairs=_pairs("Before the source is connected", "a further resistor is joined in series with the circuit to add",
                 "the rheostat in the calibration loop is wound in to add", ("a further resistor", "joined in series with the circuit to add"), "resistance",
                 "Winding in the rheostat of the calibration loop changes only that loop; the diode, the source and the resistor keep their values.",
                 ("no resistance", "leakage")),
    notes="M250 phase 3: R is a further resistor in series; K is the resistance of a load across the diode (breakdown regime); no C (see NO_C).")

# --- tables ------------------------------------------------------------------------------------------------------------------------

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S391, S392, S393, S394, S395, S396, S397, S398, S399, S400)}
SPECS = ROLE_SPECS
STRUCTURE_FACTORIES = {f().structure_id: f for f in lf.ALL}

K_KINDS: dict[str, str] = {
    "S391": "damping regime of the physics itself (underdamped: the current oscillates; overdamped: it does not)",
    "S395": "protective device threshold (a fuse that carries the current against one that has blown and opens the circuit)",
    "S399": "phase state (a solid wire that carries current against a wire that has melted and opened the circuit)",
    "S400": "conducting against blocking diode (a Zener diode held in breakdown against one below its breakdown voltage)",
}

INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S392": "The frequency follows from the inductance, the winding resistance and the capacitance, all of which survive; the amplitude of the supply appears in no "
            "relation of the graph, so nothing enters a relation and cancels.",
    "S395": "The primary current follows from the supply voltage, the turns and the heater resistance, all of which survive; a quantity such as the frequency "
            "of the supply appears in no relation, so nothing enters and cancels.",
    "S398": "The reading follows from the emf and the three resistances, all of which survive; no further quantity enters a relation and leaves it.",
    "S400": "The power follows from the emf, the breakdown voltage and the series resistance, all of which survive; no further quantity enters a relation and leaves it.",
}

NO_K: dict[str, str] = {
    "S392": "The in-phase frequency exists only when the winding resistance is below sqrt(L/C), but the winding resistance is a stated quantity of the answer and not "
            "a free regime quantity, and the problem states that the frequency exists.",
    "S393": "A cell that is charged by the other one still obeys the same two linear equations; the physics does not switch law at any value of the stated quantities.",
    "S394": "The charge sharing follows the same law at every value; a dielectric breakdown voltage would be an equipment rating, and no regime of the physics changes the law.",
    "S396": "The series circuit follows the same phasor law at every frequency; the capacitor voltage rating would be an equipment rating, not a regime of the physics.",
    "S397": "The bridge obeys the same linear law at every value of the arms; balance is a special point of the answer (zero current), not a change of law.",
    "S398": "The meter and the resistors obey the same linear law at every value; the range of the meter would be an equipment rating, not a regime of the physics.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S391": (("how long after the earlier moment", "how long"), ("t", "T", "Δt")),
    "S392": (("that frequency", "frequency"), ("f", "f0", "f_0")),
    "S393": (("current in the load resistor", "current"), ("I", "I_L", "i")),
    "S394": (("energy is stored in the two capacitors", "energy"), ("Ef", "E_f", "U")),
    "S395": (("rms current in the primary winding", "current in the primary"), ("I1", "I_1", "I_p")),
    "S396": (("mean power in the resistor", "power"), ("P", "P_R", "p")),
    "S397": (("current through the galvanometer", "current"), ("Ig", "I_g", "I")),
    "S398": (("does the voltmeter read", "read"), ("Vr", "V_r", "V")),
    "S399": (("power does the coil dissipate", "power"), ("P", "P_h", "W")),
    "S400": (("power does the source supply", "power"), ("P", "P_s", "W")),
}
