"""M500 phase 4, batch b05: v2.1 role-by-value specifications for the new structures S441 to S450 (circuits: transients, networks (bridges and a T network),
ideal diodes and op-amps, measurement loading; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z and AA-FF of the
two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED component (a further capacitor in parallel with the capacitor, a further
  resistor in series with the grounded resistor, with the resistor of a loop, with the sensor resistor of a bridge, with the third resistor of a T network or with the feedback
  resistor of a difference amplifier, a further inductor in series with the inductor, a further cell in series with the main battery, a further capacitor in parallel with
  the feedback capacitor of an integrator). The base text states the value of the part it joins as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE; never "as made" or
  "before any"), and it does not name the added component, so that each R sentence is a change made during the run with one reading (lessons N, W and X). Where the
  added part could carry a resistance of its own (an inductor, a cell) the base states that every such part is ideal and has none;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly not
  connected to the circuit, is of another type than the target and receives a routine bench action of the same unit as the R quantity, for a reason that the scene
  clause shows (lesson BB): a battery-powered flasher whose blinking is too quick and whose timing electrolytic gets a further electrolytic, an LED board that shines too
  brightly and gets a further series resistor, a hobby motor that turns too fast and gets a further series resistor, a neon indicator lamp that glows too brightly and gets a further
  dropper resistor, a crystal radio being tuned to a distant station whose aerial coil gets a further coil, a hand torch with a dim light whose cells get a further cell, an
  electronic metronome that ticks too quickly and whose timing electrolytic gets a further electrolytic, a desk fan that spins too fast and gets a further series resistor, a
  buzzer that sounds too loudly and gets a further series resistor, and a loudspeaker crossover board being tuned by ear whose coil gets a further coil. A different object is
  used in every structure of the batch. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the
  same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has
  been <joined> ...", D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the resistance of the resistor that charges a capacitor (S441: the heat released in the
  resistor is half the charge times the emf whatever the resistance, because the current falls as exp(-t/RC) and the integral of i^2 R over all time is C V^2/2), the emf of the
  battery in the loop with an ammeter (S443: the shortfall of the reading is a ratio of two currents that both scale with the emf) and the emf of the battery of the series
  RLC loop (S445: the overshoot is a fraction of the emf);
* a K quantity where the physics itself switches law: the positive supply rail of the op-amp against the largest output of the non-inverting amplifier (S442) and of the difference
  amplifier (S449), the negative supply rail against the size of the output of the integrator (S447; below the rail the op-amp is linear, at the rail it saturates and holds the
  output at the rail), and the emf of the standby battery against the voltage across the load (S446; below it the second ideal diode is reverse biased, above it the diode conducts and
  holds the load at the emf of the standby battery, whose internal resistance is negligible). K_out is infeasible in every case because the base states the regime;
  S441, S443, S444, S445, S448 and S450 have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not
an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b05 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b05)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S441 --------------------------------------------------------------------------------------------------------------------------

S441_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the resistance of the resistor", "resistance", "Ω", (150.0, 560.0, 8200.0), "The resistor {relation} {value} {unit}.",
        (P("c0", "has a resistance of"), P("c1", "is found to have a resistance of")),
        "Vb**2/q**2*q*(q*C/2)",
        ("the current is (Vb/q) exp(-t/(q C)), so the power in the resistor is the square of the current times q, which is (Vb/q)^2 q exp(-2 t/(q C))",
         "the integral of that power over all time is (Vb/q)^2 q times (q C/2), in which q cancels, leaving C Vb^2/2"),
        "0.5*C*Vb**2*(1 + 1000.0/q)", nonnumeric_fill="a known value"),
    "famous", "That the heat released in the resistor while a capacitor charges from a battery is half the energy that the battery supplies, whatever the resistance, is a "
              "well-known result of introductory circuit theory.", (100.0, 270.0))

S441 = _spec(
    "S441", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(150.0, 390.0, 820.0), heldout_values=(180.0, 560.0),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor joined in parallel with the capacitor adds its capacitance to that of the capacitor, so C becomes C + q."),
    cancelling=S441_C,
    scene_clause="A battery-powered flasher unit on the bench by the window blinks too quickly, and it has an electrolytic of its own in its timing stage.",
    scene_object_rationale="A battery-powered flasher unit with its own battery and timing stage holds no part of the charging circuit; a further electrolytic joined across its "
                           "timing electrolytic, to slow its blinking, changes only that unit.",
    scene_refs=("flasher",), target_terms=("capacitor", "resistor", "battery", "switch", "heat", "charged"),
    pairs=(
        _pair0("before the switch is closed", "a further capacitor has been joined in parallel with the capacitor to add",
               "a further electrolytic has been joined across the flasher's electrolytic to add", "capacitance",
               "Joining a further electrolytic across the timing electrolytic of the flasher changes only the blinking of that unit; the capacitor, the resistor and the battery keep "
               "their values.", ("ideal", "no resistance"),
               "The R sentence refers to the capacitor and to the switch before the context introduces them."),
        _pair1("before the switch is closed", "the capacitor", "joined in parallel with a further capacitor, to add", "capacitance", ("ideal", "no resistance"),
               "The further capacitor had been in parallel with the capacitor on an earlier day, for one run, which is over; the capacitance stated when today's session begins "
               "is not changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further capacitor in parallel with the capacitor (the base states the capacitance when today's session begins and does not name a further "
          "capacitor; every capacitor is uncharged when the switch is closed); the pair-0 D slows a flasher by a further electrolytic; C is the resistance of the resistor "
          "(the heat is C V^2/2 whatever it is); no K (see NO_K).")

# --- S442 --------------------------------------------------------------------------------------------------------------------------

S442_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the positive supply rail of the op-amp", "voltage", "V", (5.0, 7.5, 18.0), "The positive supply rail of the op-amp {relation} {value} {unit} above the ground line.",
        (P("k0", "lies"), P("k1", "has been found to lie")),
        "Vo < q", "q", 1.0, nonnumeric_fill="a known voltage"),
    _ko("The problem states that the output stays between the supply rails, so that the op-amp works in its linear range; a rail below the output that the amplifier law gives would "
        "contradict that statement."),
    (9.0, 15.0))

S442 = _spec(
    "S442", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(6.8, 9.1, 24.0), heldout_values=(3.3, 30.0),
    relevant=rv.RelevantWiring("Rg", "add", "A further resistor joined in series with the grounded resistor adds its resistance to that of the grounded resistor, so Rg becomes Rg + q."),
    conditional=S442_K,
    scene_clause="A small LED board on the bench by the window is run from a cell of its own through a resistor and shines too brightly.",
    scene_object_rationale="A small LED board run from a cell through a resistor is a circuit of its own that holds no part of the amplifier; a further resistor in series with the "
                           "resistor of the board, to dim it, changes only the board, which is run from its own cell.",
    scene_refs=("LED board",), target_terms=("op-amp", "amplifier", "grounded", "feedback", "signal", "inverting"),
    pairs=(
        _pair0("before the output is read", "a further resistor has been joined in series with the grounded resistor to add",
               "a further resistor has been joined in series with the LED board's resistor to add", "resistance",
               "A further resistor in series with the resistor of the LED board changes only the brightness of that board; the op-amp, the feedback resistor, the grounded resistor "
               "and the signal source keep their values.", ("ideal", "no resistance"),
               "The R sentence refers to the grounded resistor and to the output before the context introduces them."),
        _pair1("before the output is read", "the grounded resistor", "joined in series with a further resistor, to add", "resistance", ("ideal", "no resistance"),
               "The further resistor had been in series with the grounded resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins "
               "is not changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further resistor in series with the grounded resistor (the base states its resistance when today's session begins); the pair-0 D dims an LED "
          "board that shines too brightly; K is the positive supply rail of the op-amp (below it the amplifier is linear, above the largest output; at the rail it would saturate); "
          "no C (see NO_C).")

# --- S443 --------------------------------------------------------------------------------------------------------------------------

S443_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the emf of the battery", "voltage", "V", (3.0, 15.0, 24.0), "The battery {relation} {value} {unit}.",
        (P("c0", "has an emf of"), P("c1", "is found to have an emf of")),
        "(q/R1 - q/(R1 + Ra))/(q/R1)",
        ("the current with a wire of no resistance in the place of the ammeter is q/R1, and the current with the ammeter in the loop is q/(R1 + Ra), where q is the emf",
         "the shortfall of the reading is the difference of the two currents over the larger one, and q cancels from that ratio, leaving Ra/(R1 + Ra)"),
        "Ra/(R1 + Ra)*q/(q + 5.0)", nonnumeric_fill="a known value"),
    "standard", "That the fractional error that an ammeter causes does not depend on the emf of the battery, because both currents scale with it, is standard in the "
                "treatment of measurement loading but not a headline fact.", (7.5, 30.0))

S443 = _spec(
    "S443", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(5.1, 6.2, 27.0), heldout_values=(3.3, 14.0),
    relevant=rv.RelevantWiring("R1", "add", "A further resistor joined in series with the resistor adds its resistance to that of the resistor, so R1 becomes R1 + q."),
    cancelling=S443_C,
    scene_clause="A hobby motor on the bench by the window is run from a cell of its own through a resistor and turns too fast.",
    scene_object_rationale="A hobby motor run from a cell through a resistor is a circuit of its own that holds no part of the loop with the ammeter; a further resistor in series "
                           "with the resistor of the motor, to slow it, changes only the motor, which is run from its own cell.",
    scene_refs=("hobby motor",), target_terms=("ammeter", "loop", "battery", "current", "reading", "wire"),
    pairs=(
        _pair0("before the current is read", "a further resistor has been joined in series with the resistor to add",
               "a further resistor has been joined in series with the hobby motor's resistor to add", "resistance",
               "A further resistor in series with the resistor of the hobby motor changes only the speed of that motor; the ammeter, the battery and the resistor of the loop keep "
               "their values.", ("negligible internal resistance", "no resistance"),
               "The R sentence refers to the resistor of the loop and to the current before the context introduces them."),
        _pair1("before the current is read", "the resistor", "joined in series with a further resistor, to add", "resistance", ("negligible internal resistance", "no resistance"),
               "The further resistor had been in series with the resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins is not "
               "changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further resistor in series with the resistor of the loop (the base states its resistance when today's session begins; the question counts every "
          "resistor in the loop); the pair-0 D slows a hobby motor by a series resistor; C is the emf of the battery (the shortfall is a ratio of two currents that both scale "
          "with it); no K (see NO_K).")

# --- S444 --------------------------------------------------------------------------------------------------------------------------

S444 = _spec(
    "S444", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(5.6, 6.8, 24.0), heldout_values=(11.0, 27.0),
    relevant=rv.RelevantWiring("R4", "add", "A further resistor joined in series with the sensor resistor adds its resistance to that of the sensor resistor, so R4 becomes R4 + q."),
    scene_clause="A neon indicator lamp on the bench by the window is run from a supply of its own through a dropper resistor and glows too brightly.",
    scene_object_rationale="A neon indicator lamp run from a supply through a dropper resistor is a circuit of its own that holds no part of the bridge; a further resistor in series "
                           "with the dropper resistor, to dim the lamp, changes only the lamp, which is run from its own supply.",
    scene_refs=("neon indicator lamp",), target_terms=("bridge", "battery", "voltmeter", "sensor", "arm", "middle point"),
    pairs=(
        _pair0("before the voltmeter is read", "a further resistor has been joined in series with the sensor resistor to add",
               "a further resistor has been joined in series with the neon indicator lamp's dropper to add", "resistance",
               "A further resistor in series with the dropper of the neon indicator lamp changes only the glow of that lamp; the bridge, the battery and the voltmeter keep their values.",
               ("no resistance", "pure resistances"),
               "The R sentence refers to the sensor resistor and to the voltmeter before the context introduces them."),
        _pair1("before the voltmeter is read", "the sensor resistor", "joined in series with a further resistor, to add", "resistance", ("no resistance", "pure resistances"),
               "The further resistor had been in series with the sensor resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins "
               "is not changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further resistor in series with the sensor resistor of the bridge (the base states its resistance when today's session begins, above the "
          "balancing value); the pair-0 D dims a neon indicator lamp by a further dropper resistor; no C and no K (see NO_C, NO_K).")

# --- S445 --------------------------------------------------------------------------------------------------------------------------

S445_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the emf of the battery", "voltage", "V", (1.2, 7.5, 15.0), "The battery {relation} {value} {unit}.",
        (P("c0", "has an emf of"), P("c1", "is found to have an emf of")),
        "(q*(1 + exp(-pi*al/wd)) - q)/q",
        ("the greatest voltage across the capacitor is q (1 + exp(-pi alpha/omega_d)), where q is the emf of the battery and alpha, omega_d are fixed by L, C and the resistance",
         "its excess over the emf is q exp(-pi alpha/omega_d), and as a fraction of the emf q it is exp(-pi alpha/omega_d), in which q cancels"),
        "exp(-pi*al/wd)*q/(q + 5.0)", nonnumeric_fill="a known value"),
    "standard", "That the overshoot of an underdamped RLC loop, as a fraction of the step, does not depend on the size of the step, because the loop is linear, is standard in "
                "transient analysis but not a headline fact.", (1.8, 9.0))

S445 = _spec(
    "S445", quantity_phrase="a further inductance", quantity_type="inductance", unit="mH", values=(13.0, 27.0, 36.0), heldout_values=(9.1, 16.0),
    relevant=rv.RelevantWiring("L", "add", "A further inductor joined in series with the inductor adds its inductance to that of the inductor, so L becomes L + q."),
    cancelling=S445_C,
    scene_clause="A crystal radio on the shelf by the window is being tuned to a distant station, and it has an aerial coil of its own.",
    scene_object_rationale="A crystal radio with its own aerial coil holds no part of the series loop; a further coil joined in series with its aerial coil, to tune it to a distant "
                           "station, changes only that radio.",
    scene_refs=("aerial coil",), target_terms=("battery", "capacitor", "resistor", "switch", "loop", "inductor"),
    pairs=(
        _pair0("before the switch is closed", "a further inductor has been joined in series with the inductor to add",
               "a further coil has been joined in series with the radio's aerial coil to add", "inductance",
               "A further coil in series with the aerial coil of the crystal radio changes only the tuning of that radio; the battery, the inductor, the resistor and the capacitor keep "
               "their values.", ("ideal", "no resistance"),
               "The R sentence refers to the inductor and to the switch before the context introduces them."),
        _pair1("before the switch is closed", "the inductor", "joined in series with a further inductor, to add", "inductance", ("ideal", "no resistance"),
               "The further inductor had been in series with the inductor on an earlier day, for one run, which is over; the inductance stated when today's session begins is not "
               "changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further inductor in series with the inductor (the base states the inductance when today's session begins and that every inductor is ideal, with "
          "no resistance and no coupling; the loop stays underdamped, since the critical resistance grows with the inductance); the pair-0 D tunes a crystal radio by a further "
          "coil; C is the emf of the battery (the overshoot is a fraction of it); no K (see NO_K).")

# --- S446 --------------------------------------------------------------------------------------------------------------------------

S446_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the emf of the standby battery", "voltage", "V", (2.4, 3.3, 3.9), "The standby battery {relation} {value} {unit}.",
        (P("k0", "has an emf of"), P("k1", "is found to have an emf of")),
        "q < VL", "q**2/RL", 14.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the emf of the standby battery is less than the voltage across the load resistor, so that the second diode does not conduct; an emf above that "
        "voltage would contradict that statement."),
    (1.8, 3.0))

S446 = _spec(
    "S446", quantity_phrase="a further emf", quantity_type="voltage", unit="V", values=(1.8, 2.4, 3.6), heldout_values=(5.4, 6.0),
    relevant=rv.RelevantWiring("Eb", "add", "A further cell put in series with the main battery adds its emf to that of the main battery, so Eb becomes Eb + q."),
    conditional=S446_K,
    scene_clause="A hand torch on the bench by the window gives a dim yellow light.",
    scene_object_rationale="A hand torch with its own cells holds no part of the load circuit; a further cell put in series with the cells of the torch, to brighten its dim light, changes "
                           "only the torch.",
    scene_refs=("torch",), target_terms=("battery", "diode", "load", "ballast", "standby", "resistor"),
    pairs=(
        _pair0("before the power is found", "a further cell has been put in series with the main battery to add",
               "a further cell has been put in series with the torch's cells to add", "emf",
               "A further cell in series with the cells of the torch changes only the light of that torch; the main battery, the ballast resistor, the diodes and the load keep "
               "their values.", ("ideal diodes", "negligible internal resistance"),
               "The R sentence refers to the main battery and to the power before the context introduces them."),
        _pair1("before the power is found", "the main battery", "put in series with a further cell, to add", "emf", ("ideal diodes", "negligible internal resistance"),
               "The further cell had been in series with the main battery on an earlier day, for one run, which is over; the emf stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further cell in series with the main battery (the base states its emf when today's session begins and that every cell has negligible internal "
          "resistance); the pair-0 D brightens a hand torch by a further cell; K is the emf of the standby battery (the second diode is reverse biased while it is below the load "
          "voltage; above it the diode conducts and holds the load at that emf); no C (see NO_C).")

# --- S447 --------------------------------------------------------------------------------------------------------------------------

S447_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the negative supply rail of the op-amp", "voltage", "V", (7.5, 9.0, 12.0), "The negative supply rail of the op-amp {relation} {value} {unit} below the ground line.",
        (P("k0", "lies"), P("k1", "has been found to lie")),
        "Vo < q", "q", 1.0, nonnumeric_fill="a known voltage"),
    _ko("The problem states that the output stays between the supply rails, so that the op-amp works in its linear range; a rail closer to the ground line than the size of the output "
        "that the ramp law gives would contradict that statement."),
    (6.0, 18.0))

S447 = _spec(
    "S447", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(6.8, 9.1, 24.0), heldout_values=(3.3, 13.0),
    relevant=rv.RelevantWiring("Cf", "add", "A further capacitor joined in parallel with the capacitor adds its capacitance to that of the capacitor, so Cf becomes Cf + q."),
    conditional=S447_K,
    scene_clause="An electronic metronome on the shelf by the window ticks too quickly, and it has an electrolytic of its own in its timing stage.",
    scene_object_rationale="An electronic metronome with its own timing stage holds no part of the integrator; a further electrolytic joined across its timing electrolytic, to slow its "
                           "ticking, changes only that metronome.",
    scene_refs=("metronome",), target_terms=("capacitor", "integrator", "op-amp", "input", "source", "resistor"),
    pairs=(
        _pair0("before the source is switched on", "a further capacitor has been joined in parallel with the capacitor to add",
               "a further electrolytic has been joined across the metronome's electrolytic to add", "capacitance",
               "A further electrolytic across the timing electrolytic of the metronome changes only the ticking of that metronome; the op-amp, the input resistor, the capacitor and "
               "the source keep their values.", ("ideal", "no resistance"),
               "The R sentence refers to the capacitor and to the source before the context introduces them."),
        _pair1("before the source is switched on", "the capacitor", "joined in parallel with a further capacitor, to add", "capacitance", ("ideal", "no resistance"),
               "The further capacitor had been in parallel with the capacitor on an earlier day, for one run, which is over; the capacitance stated when today's session begins is not "
               "changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further capacitor in parallel with the feedback capacitor (the base states its capacitance when today's session begins; every capacitor in "
          "the feedback path is uncharged at the switching on); the pair-0 D slows a metronome by a further timing electrolytic; K is the negative supply rail of the op-amp "
          "(below it the integrator output follows the ramp, at the rail it saturates); no C (see NO_C).")

# --- S448 --------------------------------------------------------------------------------------------------------------------------

S448 = _spec(
    "S448", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(20.0, 27.0, 39.0), heldout_values=(12.0, 75.0),
    relevant=rv.RelevantWiring("R3", "add", "A further resistor joined in series with the third resistor adds its resistance to that of the third resistor, so R3 becomes R3 + q."),
    scene_clause="A small desk fan on the bench by the window is run from a supply of its own through a resistor and spins too fast.",
    scene_object_rationale="A small desk fan run from a supply through a resistor is a circuit of its own that holds no part of the network; a further resistor in series with the resistor "
                           "of the fan, to slow it, changes only the fan, which is run from its own supply.",
    scene_refs=("desk fan",), target_terms=("network", "battery", "junction", "load", "third", "first"),
    pairs=(
        _pair0("before the power is found", "a further resistor has been joined in series with the third resistor to add",
               "a further resistor has been joined in series with the desk fan's resistor to add", "resistance",
               "A further resistor in series with the resistor of the desk fan changes only the speed of that fan; the battery and the resistors of the network keep their values.",
               ("no resistance", "pure resistances"),
               "The R sentence refers to the third resistor and to the power before the context introduces them."),
        _pair1("before the power is found", "the third resistor", "joined in series with a further resistor, to add", "resistance", ("no resistance", "pure resistances"),
               "The further resistor had been in series with the third resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins is not "
               "changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further resistor in series with the third resistor of the T network (the base states its resistance when today's session begins; the question counts "
          "every resistor between the junction and the load); the pair-0 D slows a desk fan by a series resistor; no C and no K (see NO_C, NO_K).")

# --- S449 --------------------------------------------------------------------------------------------------------------------------

S449_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the positive supply rail of the op-amp", "voltage", "V", (6.0, 13.0, 18.0), "The positive supply rail of the op-amp {relation} {value} {unit} above the ground line.",
        (P("k0", "lies"), P("k1", "has been found to lie")),
        "Vo < q", "q", 1.0, nonnumeric_fill="a known voltage"),
    _ko("The problem states that the output stays between the supply rails, so that the op-amp works in its linear range; a rail below the output that the amplifier law gives would "
        "contradict that statement."),
    (7.0, 8.0))

S449 = _spec(
    "S449", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(5.6, 22.0, 27.0), heldout_values=(7.5, 8.2),
    relevant=rv.RelevantWiring("R2", "add", "A further resistor joined in series with the feedback resistor adds its resistance to that of the feedback resistor, so R2 becomes R2 + q."),
    conditional=S449_K,
    scene_clause="A battery-powered buzzer on the bench by the window is run from a cell of its own through a resistor and sounds too loudly.",
    scene_object_rationale="A battery-powered buzzer run from a cell through a resistor is a circuit of its own that holds no part of the amplifier; a further resistor in series with the "
                           "resistor of the buzzer, to quieten it, changes only the buzzer, which is run from its own cell.",
    scene_refs=("buzzer",), target_terms=("op-amp", "amplifier", "feedback", "inverting", "source", "output"),
    pairs=(
        _pair0("before the output is read", "a further resistor has been joined in series with the feedback resistor to add",
               "a further resistor has been joined in series with the buzzer's resistor to add", "resistance",
               "A further resistor in series with the resistor of the buzzer changes only the loudness of that buzzer; the op-amp, its sources and its resistors keep their values.",
               ("ideal", "no resistance"),
               "The R sentence refers to the feedback resistor and to the output before the context introduces them."),
        _pair1("before the output is read", "the feedback resistor", "joined in series with a further resistor, to add", "resistance", ("ideal", "no resistance"),
               "The further resistor had been in series with the feedback resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins is "
               "not changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further resistor in series with the feedback resistor (the base states its resistance when today's session begins; the question counts every "
          "resistor in the feedback path); the pair-0 D quietens a buzzer by a series resistor; K is the positive supply rail of the op-amp (below it the amplifier is linear, at "
          "the rail it saturates); no C (see NO_C).")

# --- S450 --------------------------------------------------------------------------------------------------------------------------

S450 = _spec(
    "S450", quantity_phrase="a further inductance", quantity_type="inductance", unit="mH", values=(56.0, 91.0, 220.0), heldout_values=(27.0, 270.0),
    relevant=rv.RelevantWiring("L", "add", "A further inductor joined in series with the inductor adds its inductance to that of the inductor, so L becomes L + q."),
    scene_clause="A loudspeaker crossover board on the shelf by the window is being tuned by ear, and it has a coil of its own.",
    scene_object_rationale="A loudspeaker crossover board with its own coil holds no part of the loop with the diode; a further coil joined in series with the coil of the board, to tune "
                           "the crossover by ear, changes only that board.",
    scene_refs=("crossover board",), target_terms=("battery", "diode", "resistor", "switch", "loop", "heat"),
    pairs=(
        _pair0("before the switch is closed", "a further inductor has been joined in series with the inductor to add",
               "a further coil has been joined in series with the crossover board's coil to add", "inductance",
               "A further coil in series with the coil of the crossover board changes only the tuning of that board; the battery, the resistor, the diode and the inductor keep their "
               "values.", ("ideal", "no resistance"),
               "The R sentence refers to the inductor and to the switch before the context introduces them."),
        _pair1("before the switch is closed", "the inductor", "joined in series with a further inductor, to add", "inductance", ("ideal", "no resistance"),
               "The further inductor had been in series with the inductor on an earlier day, for one run, which is over; the inductance stated when today's session begins is not "
               "changed by it."),
    ),
    notes="M500 phase 4 b05: R is a further inductor in series with the inductor (the base states the inductance when today's session begins and that every inductor is ideal, with no "
          "resistance and no coupling); the pair-0 D tunes a loudspeaker crossover board by a further coil; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S441, S442, S443, S444, S445, S446, S447, S448, S449, S450)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S442": "saturating against linear op-amp (the output follows the amplifier law while it is below the positive supply rail; once the law gives more, the output sits at the rail)",
    "S446": "conducting against blocking ideal diode (the second diode is reverse biased while the emf of the standby battery is below the voltage across the load; once it is above, "
            "the diode conducts and holds the load at that emf)",
    "S447": "saturating against linear op-amp (the output follows the ramp while its size is below the negative supply rail; once the ramp law gives more, the output sits at the rail)",
    "S449": "saturating against linear op-amp (the output follows the amplifier law while it is below the positive supply rail; once the law gives more, the output sits at the rail)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S442": "The output follows from the signal emf and the two resistors, all of which survive; the internal resistance of the signal source drops out only because the ideal "
            "op-amp draws no current, which is a statement of the model and not a symbolic cancellation of a quantity that enters a relation.",
    "S444": "The reading follows from the emf and the four resistors, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S446": "The power follows from the emf, the ballast and the load, all of which survive; the standby battery carries no current only because its diode is reverse biased, which is "
            "the regime of the K quantity and not a cancellation.",
    "S447": "The output follows from the voltage, the resistance, the capacitance and the time, all of which survive; the load on the output of an ideal op-amp does not matter only "
            "because its output resistance is zero, which is a statement of the model and not a cancellation.",
    "S448": "The power follows from the emf and the five resistors, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S449": "The output follows from the two voltages and the four resistors, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S450": "The heat follows from the emf, the resistance, the inductance and the interval, all of which survive; the time for which the switch was closed does not enter because "
            "the current is stated to be steady, which is a boundary condition and not a cancellation.",
}
NO_K: dict[str, str] = {
    "S441": "The heat released in the resistor is C V^2/2 at every emf and capacitance within the stated model; the duration of the charge would set only whether the current has "
            "fallen to a negligible value, which the base states, and a leaky or non-ideal capacitor is excluded by the base.",
    "S443": "The shortfall Ra/(R1 + Ra) follows the same law at every resistance within the stated model; an ammeter with a range or a burden voltage would be an equipment property, "
            "not a change of law of the loop.",
    "S444": "The unloaded divider law holds at every resistance; the balance of the bridge changes the sign of the reading but not the law, and a voltmeter of finite resistance is "
            "excluded by the base, so no single out-of-regime law belongs to a stated quantity.",
    "S445": "The regime that matters, underdamped against overdamped, is fixed by the inductance, the capacitance and the resistance, all of which the base states; there is no "
            "independent quantity whose value could be given without contradicting them, and the overdamped response has no overshoot and no single law with the peak.",
    "S448": "The Thevenin law holds at every resistance within the stated model; the rating of a resistor would be an equipment limit, not a regime of the physics.",
    "S450": "The decay obeys the same law at every inductance and resistance within the stated model; the forward drop of a real diode is excluded by the base, and a saturating core "
            "would need a model that the base excludes.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S441": (("total heat released in the resistor", "heat released in the resistor", "heat"), ("Wr", "W_R", "W")),
    "S442": (("output voltage of the op-amp", "voltage of the op-amp", "voltage"), ("Vo", "V_o", "Vout")),
    "S443": (("by what fraction is the reading of the ammeter below", "reading of the ammeter", "fraction"), ("d", "δ", "D")),
    "S444": (("what voltage does the voltmeter read", "voltage does the voltmeter read", "voltage"), ("Vo", "V_o", "Vout")),
    "S445": (("fraction of the emf does the greatest voltage across the capacitor exceed", "greatest voltage across the capacitor", "fraction"), ("os", "OS", "δ")),
    "S446": (("what is the power in the load resistor", "power in the load resistor", "power"), ("P", "P_L", "W")),
    "S447": (("size of the output voltage", "output voltage", "voltage"), ("Vo", "V_o", "Vout")),
    "S448": (("what is the power in the load resistor", "power in the load resistor", "power"), ("P", "P_L", "W")),
    "S449": (("output voltage of the op-amp", "voltage of the op-amp", "voltage"), ("Vo", "V_o", "Vout")),
    "S450": (("how much heat is released in the resistor", "heat is released in the resistor", "heat"), ("W", "Q", "Wr")),
}
