"""M500 phase 4, batch b05: ten new DECOY-v2 structures S441 to S450 in circuits (the heat released in the resistor while a capacitor charges, the
output of a non-inverting op-amp amplifier, the loading error of an ammeter, the output voltage of an unbalanced bridge, the overshoot of the
capacitor voltage in an underdamped series RLC circuit, the power in a load fed through an ideal diode with a standby battery behind a second diode,
the output of an op-amp integrator, the power in the load of a T network, the output of an op-amp difference amplifier, the heat released in the
resistor of an inductor loop with a freewheeling diode), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b04.py`: a typed graph of input and computed nodes, an
independently coded numeric solver (a quadrature of the Joule heating for a resistance chosen by the solver; the node equations of an op-amp with a
large finite open-loop gain; two mesh equations; the nodal equations of a bridge; an integration of the series RLC equations with an event at the
first zero of the current; an enumeration of the conducting states of two ideal diodes; an integration of the charge on the feedback capacitor; the
nodal equations of a T network; an integration of the decaying current and of the Joule heating), four numeric instantiations and a relevant edit
that moves the answer. Every answer-deciding condition (ideal components, the exact initial state, the steady state, the op-amp working in its
linear range, the diode states) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b05.py`. No numeral
appears in a context except as an input node.

Transients, networks (bridges and a Thevenin-type T network), ideal diodes and op-amps and measurement loading are the topics. The batch avoids the
programs of S267 (the charging time of a capacitor on a divider), S391 (the ring-down of an underdamped circuit), S397 (the galvanometer current
of an unbalanced bridge), S398 (a voltmeter across a resistor of a divider), S400 (a Zener diode in breakdown), S265 (the bridge rectifier), S394
(two capacitors joined through a resistor), S16 (the rise of the current in an RL circuit) and S07 (the voltage of a charging capacitor).

Units that `dimensions.py` does not list are registered below, once, before any node is built (none are needed in this batch).

Level: S441, S442, S443 introductory; S444, S446, S447 intermediate (three relations); S445, S448, S449, S450 upper-university.
Relations (computed nodes): S441 2, S442 2, S443 2, S444 3, S445 4, S446 3, S447 3, S448 4, S449 4, S450 5.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_capacitor_charging_heat(volts, capacitance):
    # The Joule heating i^2 R integrated over the whole charge for a resistance that the solver chooses itself (one kilohm); the current is (V/R) exp(-t/(R C)) and
    # the integral runs to forty time constants.
    resistance = 1000.0
    tau = resistance * capacitance
    value, _ = quad(lambda t: (volts / resistance * math.exp(-t / tau)) ** 2 * resistance, 0.0, 40.0 * tau, epsabs=0.0, epsrel=1e-13)
    return float(value)


def _solve_non_inverting_gain(vin, rf, rg):
    # The two node equations of the amplifier with a large finite open-loop gain (a gain that the solver chooses itself): Vout/A + V- = Vin and the divider
    # V- = Vout Rg/(Rf + Rg), solved as a 2 x 2 linear system.
    gain = 1.0e10
    matrix = np.array([[1.0 / gain, 1.0], [-rg / (rf + rg), 1.0]])
    rhs = np.array([vin, 0.0])
    return float(np.linalg.solve(matrix, rhs)[0])


def _solve_ammeter_shortfall(resistance_ammeter, resistance):
    # The loop current for an emf that the solver chooses itself (one volt), with and without the ammeter, from the mesh equation as a 1 x 1 linear system each time;
    # the shortfall of the reading below the current with a wire in the ammeter's place.
    with_ammeter = np.linalg.solve(np.array([[resistance + resistance_ammeter]]), np.array([1.0]))[0]
    with_wire = np.linalg.solve(np.array([[resistance]]), np.array([1.0]))[0]
    return float((with_wire - with_ammeter) / with_wire)


def _solve_bridge_output(volts, r1, r2, r3, r4):
    # The nodal equations of the two middle points, with the voltmeter as a conductance that the solver chooses itself (a vanishing one), as a 2 x 2 linear system;
    # the voltage of the right middle point above the left one.
    meter = 1.0e-18
    matrix = np.array([[1.0 / r1 + 1.0 / r2 + meter, -meter], [-meter, 1.0 / r3 + 1.0 / r4 + meter]])
    rhs = np.array([volts / r1, volts / r3])
    va, vb = np.linalg.solve(matrix, rhs)
    return float(vb - va)


def _solve_series_rlc_overshoot(inductance, capacitance, resistance):
    # An integration of the equations of the loop for an emf that the solver chooses itself (one volt): the capacitor voltage and the current from rest, stopped at the
    # first instant at which the current falls through zero, which is where the capacitor voltage is greatest; the excess of that voltage over the emf.
    w0 = 1.0 / math.sqrt(inductance * capacitance)

    def rates(t, y):
        return [y[1] / capacitance, (1.0 - resistance * y[1] - y[0]) / inductance]

    def current_zero(t, y):
        return y[1]

    current_zero.terminal = True
    current_zero.direction = -1.0
    solution = solve_ivp(rates, (0.0, 20.0 * 2.0 * math.pi / w0), [0.0, 0.0], events=current_zero, rtol=1e-12, atol=1e-14, method="DOP853")
    return float(solution.y_events[0][0][0] - 1.0)


def _solve_diode_standby_power(emf, ballast, load):
    # Each combination of conducting and blocking states of the two ideal diodes, with a standby emf that the solver chooses itself (below the load voltage) and a
    # standby resistance of a milliohm: the load voltage from Kirchhoff's current law, and the state that is self-consistent (a conducting diode carries a forward current,
    # a blocking diode has a reverse voltage) gives the power.
    standby_emf, standby_resistance = 0.1, 1.0e-3
    for first in (True, False):
        for second in (True, False):
            inflow = (emf / ballast if first else 0.0) + (standby_emf / standby_resistance if second else 0.0)
            conductance = 1.0 / load + (1.0 / ballast if first else 0.0) + (1.0 / standby_resistance if second else 0.0)
            v = inflow / conductance
            ok_first = ((emf - v) / ballast > 0.0) if first else (emf - v <= 0.0)
            ok_second = ((standby_emf - v) / standby_resistance > 0.0) if second else (standby_emf - v <= 0.0)
            if ok_first and ok_second:
                return float(v * v / load)
    raise ValueError("no self-consistent diode state")


def _solve_integrator_output(va, ra, vb, rb, capacitance, duration):
    # An integration of the charge on the feedback capacitor, fed by the two currents Va/Ra and Vb/Rb that the virtual earth at the inverting input passes on to it; the
    # size of the output is the capacitor voltage Q/C.
    solution = solve_ivp(lambda t, y: [va / ra + vb / rb], (0.0, duration), [0.0], rtol=1e-12, atol=1e-15)
    return float(solution.y[0][-1] / capacitance)


def _solve_t_network_power(emf, r1, r2, r3, load):
    # The nodal equations of the junction and of the top of the load as a 2 x 2 linear system; the power is the square of the load voltage over the load resistance.
    matrix = np.array([[1.0 / r1 + 1.0 / r2 + 1.0 / r3, -1.0 / r3], [-1.0 / r3, 1.0 / r3 + 1.0 / load]])
    rhs = np.array([emf / r1, 0.0])
    top = np.linalg.solve(matrix, rhs)[1]
    return float(top * top / load)


def _solve_difference_amplifier(v1, v2, r1, r2, r3, r4):
    # The three node equations of the amplifier with a large finite open-loop gain (a gain that the solver chooses itself): the non-inverting input, the inverting
    # input and the output, as a 3 x 3 linear system.
    gain = 1.0e10
    matrix = np.array([
        [1.0 / r3 + 1.0 / r4, 0.0, 0.0],
        [0.0, 1.0 / r1 + 1.0 / r2, -1.0 / r2],
        [1.0, -1.0, -1.0 / gain],
    ])
    rhs = np.array([v2 / r3, v1 / r1, 0.0])
    return float(np.linalg.solve(matrix, rhs)[2])


def _solve_freewheel_heat(volts, resistance, inductance, duration):
    # An integration of the decaying loop current (the diode carries it with no drop) from its steady value V/R, together with the Joule heating i^2 R in the resistor,
    # over the interval; the heat at its end.
    solution = solve_ivp(lambda t, y: [-resistance / inductance * y[0], resistance * y[0] ** 2], (0.0, duration), [volts / resistance, 0.0], rtol=1e-12, atol=1e-16)
    return float(solution.y[1][-1])


# --- structures ---------------------------------------------------------------------------------------------------------------


def s441_heat_while_a_capacitor_charges() -> Structure:
    return Structure(
        "S441", "Heat released in the resistor while an uncharged capacitor is charged from a battery", "circuits",
        "capacitor_charged_from_battery_through_resistor_total_heat_in_resistor_capacitor_added_in_parallel",
        (_in("Vb", "voltage", "V", "emf of the battery", 12.0, (3.0, 30.0)),
         _in("C", "capacitance", "μF", "capacitance of the capacitor when today's session begins", 470.0, (47.0, 4700.0)),
         _co("Qc", "charge", "μC", "charge that the battery moves on to the capacitor", "C*Vb"),
         _co("Wr", "energy", "mJ", "total heat released in the resistor", "Qc*Vb/2")),
        "Wr",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires and the switch have no resistance, every capacitor is ideal and does not leak, and "
                               "no energy is lost anywhere except in the resistor.", "modelling", ("Vb", "C")),
         Assumption("A-charged", "Every capacitor is uncharged when the switch is closed and the switch stays closed until the current is negligible, so that the "
                                 "capacitors end at the emf of the battery.", "boundary_condition", ("Vb", "C"))),
        _spec("A capacitor is charged from a battery through a resistor. When today's session begins, the capacitor has a capacitance of {C} μF. The battery has an emf "
              "of {Vb} V and negligible internal resistance, the wires and the switch have no resistance, and every capacitor in the circuit is ideal and does not leak. "
              "The resistor is a pure resistance, and no energy is lost anywhere else in the circuit. Every capacitor in the circuit is uncharged when the switch that joins "
              "the battery to the resistor and the capacitor is closed, and the switch then stays closed until the current has fallen to a negligible value.",
              "What is the total heat released in the resistor, counting every capacitor that is charged?", "total heat released in the resistor", "mJ",
              "A separate flash unit B in another laboratory releases {v} {u} of heat, but it is unrelated to this circuit.",
              "A reference flash unit B releases {v} {u} of heat.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="J"),
        ("C", 1.3), _solve_capacitor_charging_heat, 2,
        "a quadrature of the Joule heating i squared R over the whole charge, for a resistance chosen by the solver, instead of half the charge times the emf",
        solver_rel_tol=1e-9,
        instances=({"Vb": 12.0, "C": 470.0}, {"Vb": 9.0, "C": 220.0}, {"Vb": 24.0, "C": 1000.0}, {"Vb": 6.0, "C": 2200.0}))


def s442_non_inverting_amplifier_output() -> Structure:
    return Structure(
        "S442", "Output voltage of a non-inverting op-amp amplifier", "circuits",
        "ideal_op_amp_non_inverting_gain_one_plus_feedback_over_grounded_resistor_output_voltage_grounded_resistor_lengthened",
        (_in("Vin", "voltage", "mV", "emf of the signal source", 350.0, (80.0, 800.0)),
         _in("Rf", "resistance", "kΩ", "resistance of the feedback resistor", 47.0, (10.0, 120.0)),
         _in("Rg", "resistance", "kΩ", "resistance of the grounded resistor when today's session begins", 10.0, (2.0, 30.0)),
         _co("G", "ratio", "1", "voltage gain of the amplifier", "1 + Rf/Rg"),
         _co("Vo", "voltage", "V", "output voltage of the op-amp", "G*Vin")),
        "Vo",
        (Assumption("A-ideal", "The op-amp is ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero.", "modelling",
                    ("Rf", "Rg")),
         Assumption("A-linear", "The output stays between the supply rails of the op-amp, so that the op-amp works in its linear range and the two inputs are at the same "
                                "voltage.", "boundary_condition", ("Vin",))),
        _spec("A signal source of emf {Vin} mV is joined between the non-inverting input of an op-amp and the ground line, with its positive terminal on the non-inverting input and its negative terminal on the ground line, so that the input is above the ground line. A feedback resistor of resistance {Rf} kΩ joins "
              "the output to the inverting input, and a grounded resistor joins the inverting input to the ground line. When today's session begins, the grounded resistor "
              "has a resistance of {Rg} kΩ. The op-amp is ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero. "
              "The output stays between the supply rails of the op-amp, so that the op-amp works in its linear range, the signal source is steady, and the wires have no resistance.",
              "What is the output voltage of the op-amp, measured from the ground line, counting every resistor between the inverting input and the ground line?",
              "output voltage of the op-amp", "V",
              "A separate amplifier B in another laboratory gives {v} {u}, but it is unrelated to this amplifier.",
              "A reference amplifier B gives {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mV"),
        ("Rg", 1.3), _solve_non_inverting_gain, 3,
        "the two node equations of the amplifier with a large finite open-loop gain, solved as a 2 x 2 linear system, instead of the closed form one plus Rf over Rg",
        solver_rel_tol=1e-7,
        instances=({"Vin": 350.0, "Rf": 47.0, "Rg": 10.0}, {"Vin": 220.0, "Rf": 68.0, "Rg": 12.0}, {"Vin": 500.0, "Rf": 33.0, "Rg": 15.0},
                   {"Vin": 180.0, "Rf": 100.0, "Rg": 6.8}))


def s443_ammeter_loading_shortfall() -> Structure:
    return Structure(
        "S443", "Fraction by which an ammeter of finite resistance reads below the current that flows without it", "circuits",
        "series_ammeter_resistance_loading_fractional_shortfall_load_resistor_lengthened",
        (_in("Ra", "resistance", "Ω", "resistance of the ammeter", 2.5, (0.5, 10.0)),
         _in("R1", "resistance", "Ω", "resistance of the resistor when today's session begins", 18.0, (10.0, 100.0)),
         _co("Rt", "resistance", "Ω", "resistance of the whole loop with the ammeter in it", "R1 + Ra"),
         _co("d", "ratio", "1", "fraction by which the reading is below the current with a wire in place of the ammeter", "Ra/Rt")),
        "d",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires and the switch have no resistance, and the ammeter reads exactly the current "
                               "through it.", "modelling", ("Ra", "R1")),
         Assumption("A-steady", "The current is steady, so that the same battery drives it with the ammeter in the loop and with a wire of no resistance in its place.",
                    "boundary_condition", ("R1",))),
        _spec("A battery drives a steady current through a resistor, and an ammeter is joined in series with the resistor to read the current. When today's session begins, "
              "the resistor has a resistance of {R1} Ω. The ammeter has a resistance of {Ra} Ω and reads exactly the current that passes through it. The battery has negligible "
              "internal resistance, the wires and the switch have no resistance, and the battery has the same emf whether the ammeter or a wire of no resistance is in the loop.",
              "By what fraction is the reading of the ammeter below the current that would flow round the loop with a wire of no resistance in place of the ammeter, "
              "counting every resistor in the loop?",
              "fraction by which the reading of the ammeter is below the current that would flow with a wire in its place", "1",
              "A separate meter B in another laboratory reads low by a fraction {v}, but it is unrelated to this loop.",
              "A reference meter B reads low by a fraction {v}.",
              "A separate rod B is {v} {u} long, but it plays no part in the loop.", "m", equivalent="1"),
        ("R1", 1.3), _solve_ammeter_shortfall, 2,
        "the mesh equation of the loop for an emf chosen by the solver, solved with and without the ammeter, and the shortfall of the reading from the two currents, "
        "instead of the closed form Ra over the loop resistance",
        solver_rel_tol=1e-9,
        instances=({"Ra": 2.5, "R1": 18.0}, {"Ra": 1.2, "R1": 33.0}, {"Ra": 4.7, "R1": 56.0}, {"Ra": 0.8, "R1": 12.0}))


def s444_bridge_output_voltage() -> Structure:
    return Structure(
        "S444", "Voltage between the middle points of an unbalanced bridge with a sensor resistor, read by a high-resistance voltmeter", "circuits",
        "resistive_bridge_with_sensor_arm_unloaded_output_voltage_sensor_resistor_lengthened",
        (_in("Eb", "voltage", "V", "emf of the battery", 5.0, (2.0, 12.0)),
         _in("R1", "resistance", "kΩ", "resistance of the first resistor", 100.0, (10.0, 200.0)),
         _in("R2", "resistance", "kΩ", "resistance of the second resistor", 100.0, (10.0, 200.0)),
         _in("R3", "resistance", "kΩ", "resistance of the third resistor", 100.0, (10.0, 200.0)),
         _in("R4", "resistance", "kΩ", "resistance of the sensor resistor when today's session begins", 108.0, (12.0, 220.0)),
         _co("Va", "voltage", "V", "voltage of the middle point of the left arm above the lower end of the bridge", "Eb*R2/(R1 + R2)"),
         _co("Vb", "voltage", "V", "voltage of the middle point of the right arm above the lower end of the bridge", "Eb*R4/(R3 + R4)"),
         _co("Vo", "voltage", "mV", "voltage of the middle point of the right arm above that of the left arm", "Vb - Va")),
        "Vo",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires have no resistance, the resistors are pure resistances, and the voltmeter draws "
                               "no current.", "modelling", ("Eb", "R1", "R2", "R3", "R4")),
         Assumption("A-order", "The sensor resistor has a greater resistance than the value that would balance the bridge, so the right middle point is the higher.",
                    "boundary_condition", ("R4",))),
        _spec("A battery of emf {Eb} V and negligible internal resistance is joined across a bridge of four resistors. The left arm is a first resistor of resistance {R1} kΩ "
              "above a second resistor of resistance {R2} kΩ, and the right arm is a third resistor of resistance {R3} kΩ above a sensor resistor. When today's session begins, "
              "the sensor resistor has a resistance of {R4} kΩ. The middle points of the two arms are joined to a voltmeter whose resistance is so high that it draws no current. "
              "The wires have no resistance, the resistors are pure resistances, and the readings are steady.",
              "What voltage does the voltmeter read, taking the right middle point as higher than the left one, counting every resistor between the right middle point and the lower end of the bridge?",
              "voltage between the middle points of the bridge", "mV",
              "A separate bridge B in another laboratory reads {v} {u}, but it is unrelated to this bridge.",
              "A reference bridge B reads {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="V"),
        ("R4", 1.3), _solve_bridge_output, 5,
        "the nodal equations of the two middle points with the voltmeter as a vanishing conductance, solved as a 2 x 2 linear system, instead of the difference of the two "
        "divider voltages",
        solver_rel_tol=1e-8,
        instances=({"Eb": 5.0, "R1": 100.0, "R2": 100.0, "R3": 100.0, "R4": 108.0}, {"Eb": 3.0, "R1": 47.0, "R2": 47.0, "R3": 47.0, "R4": 49.5},
                   {"Eb": 9.0, "R1": 22.0, "R2": 10.0, "R3": 33.0, "R4": 16.5}, {"Eb": 6.0, "R1": 150.0, "R2": 120.0, "R3": 150.0, "R4": 130.0}))


def s445_series_rlc_overshoot() -> Structure:
    return Structure(
        "S445", "Fraction of the battery emf by which the capacitor voltage overshoots in a series RLC circuit switched on", "circuits",
        "underdamped_series_rlc_step_response_first_peak_overshoot_fraction_inductor_added_in_series",
        (_in("L", "inductance", "mH", "inductance of the inductor when today's session begins", 40.0, (10.0, 100.0)),
         _in("Cc", "capacitance", "μF", "capacitance of the capacitor", 2.2, (0.3, 4.7)),
         _in("Rr", "resistance", "Ω", "resistance of the resistor", 30.0, (5.0, 60.0)),
         _co("al", "angular_frequency", "rad/s", "decay rate of the oscillation of the capacitor voltage", "Rr/(2*L)"),
         _co("w0", "angular_frequency", "rad/s", "angular frequency of the loop without the resistor", "1/sqrt(L*Cc)"),
         _co("wd", "angular_frequency", "rad/s", "angular frequency of the damped oscillation", "sqrt(w0**2 - al**2)"),
         _co("os", "ratio", "1", "greatest excess of the capacitor voltage over the emf, as a fraction of the emf", "exp(-pi*al/wd)")),
        "os",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires and the switch have no resistance, the capacitor is ideal, and every inductor is "
                               "ideal, with no resistance and no coupling to any other inductor.", "modelling", ("L", "Cc", "Rr")),
         Assumption("A-under", "The resistance is less than twice the square root of the inductance over the capacitance, so that the loop is underdamped and the "
                               "capacitor voltage overshoots the emf at the first peak, after half a period of the damped oscillation.", "boundary_condition",
                    ("L", "Cc", "Rr")),
         Assumption("A-start", "The capacitor is uncharged and the current is zero at the instant the switch is closed, and the battery then drives the loop with a "
                               "constant emf.", "boundary_condition", ("L", "Cc"))),
        _spec("A battery, an inductor, a resistor, a capacitor and a switch are joined in one series loop. When today's session begins, the inductor has an inductance of "
              "{L} mH. The capacitor has a capacitance of {Cc} μF, and the resistor has a resistance of {Rr} Ω. The battery has negligible internal resistance, the wires and "
              "the switch have no resistance, the capacitor is ideal, and every inductor in the loop is ideal, with no resistance and no coupling to any other inductor. "
              "The capacitor is uncharged and the current is zero at the instant the switch is closed, and the battery then drives the loop with a constant emf. The "
              "resistance of the loop is less than the value for critical damping, so that the loop is underdamped and the capacitor voltage oscillates about the emf.",
              "By what fraction of the emf does the greatest voltage across the capacitor exceed the emf, counting every inductor in the loop?",
              "fraction of the emf by which the greatest voltage across the capacitor exceeds the emf", "1",
              "A separate circuit B in another laboratory overshoots by a fraction {v}, but it is unrelated to this circuit.",
              "A reference circuit B overshoots by a fraction {v}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="1"),
        ("L", 1.5), _solve_series_rlc_overshoot, 3,
        "an integration of the loop equations for the capacitor voltage and the current from rest, stopped at the first zero of the current, instead of the closed form "
        "exp(-pi alpha/omega_d)",
        solver_rel_tol=1e-8,
        instances=({"L": 40.0, "Cc": 2.2, "Rr": 30.0}, {"L": 50.0, "Cc": 1.0, "Rr": 40.0}, {"L": 10.0, "Cc": 4.7, "Rr": 12.0}, {"L": 33.0, "Cc": 0.47, "Rr": 60.0}))


def s446_load_on_a_battery_with_a_standby_battery() -> Structure:
    return Structure(
        "S446", "Power in a load fed through an ideal diode and a ballast resistor, with a standby battery behind a second ideal diode", "circuits",
        "ideal_diode_main_battery_ballast_load_power_standby_battery_second_diode_blocking_cell_added_in_series",
        (_in("Eb", "voltage", "V", "emf of the main battery when today's session begins", 12.0, (5.0, 24.0)),
         _in("rb", "resistance", "Ω", "resistance of the ballast resistor", 8.0, (2.0, 20.0)),
         _in("RL", "resistance", "Ω", "resistance of the load resistor", 22.0, (5.0, 60.0)),
         _co("I", "current", "A", "current in the main battery", "Eb/(rb + RL)"),
         _co("VL", "voltage", "V", "voltage across the load resistor", "I*RL"),
         _co("P", "power", "W", "power in the load resistor", "I*VL")),
        "P",
        (Assumption("A-diodes", "The diodes are ideal: a conducting diode has no forward voltage drop and a blocking diode carries no reverse current.", "modelling",
                    ("Eb", "rb", "RL")),
         Assumption("A-standby", "The emf of the standby battery is less than the voltage across the load resistor, so that the second diode is reverse biased and the "
                                 "standby battery supplies no current.", "boundary_condition", ("Eb", "RL"))),
        _spec("A main battery, a ballast resistor of resistance {rb} Ω and an ideal diode are joined in series and feed a load resistor of resistance {RL} Ω. When today's "
              "session begins, the main battery has an emf of {Eb} V. A standby battery is joined across the load resistor through a second ideal diode, with its positive "
              "terminal on the side of the load. The main battery, the standby battery and every cell in them have negligible internal resistance, and the emf of the standby "
              "battery is less than the voltage across the load resistor, so that the second diode does not conduct. The ideal diodes have no forward voltage drop and carry no "
              "reverse current, the wires have no resistance, and the circuit is in a steady state.",
              "What is the power in the load resistor, counting every cell in the main battery?", "power in the load resistor", "W",
              "A separate lamp B in another laboratory takes {v} {u}, but it is unrelated to this load.",
              "A reference lamp B takes {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("Eb", 1.3), _solve_diode_standby_power, 3,
        "an enumeration of the conducting and blocking states of the two ideal diodes, each solved from Kirchhoff's current law at the load for a standby battery chosen by "
        "the solver, keeping the self-consistent state, instead of the closed form (Eb RL/(rb + RL))^2/RL",
        solver_rel_tol=1e-9,
        instances=({"Eb": 12.0, "rb": 8.0, "RL": 22.0}, {"Eb": 9.0, "rb": 5.0, "RL": 15.0}, {"Eb": 6.0, "rb": 4.0, "RL": 10.0}, {"Eb": 15.0, "rb": 10.0, "RL": 33.0}))


def s447_op_amp_integrator_output() -> Structure:
    return Structure(
        "S447", "Size of the output voltage of an op-amp summing integrator some time after two steady inputs are switched on", "circuits",
        "ideal_op_amp_inverting_summing_integrator_two_steady_inputs_ramp_output_size_feedback_capacitor_enlarged_in_parallel",
        (_in("Va", "voltage", "V", "voltage of the first steady source", 1.5, (0.5, 4.0)),
         _in("Ra", "resistance", "kΩ", "resistance of the first input resistor", 100.0, (20.0, 300.0)),
         _in("Vb", "voltage", "V", "voltage of the second steady source", 1.0, (0.5, 4.0)),
         _in("Rb", "resistance", "kΩ", "resistance of the second input resistor", 220.0, (20.0, 400.0)),
         _in("Cf", "capacitance", "μF", "capacitance of the feedback capacitor when today's session begins", 4.7, (1.0, 20.0)),
         _in("t", "time", "s", "time from the switching on of the sources to the reading", 0.5, (0.2, 2.0)),
         _co("It", "current", "μA", "total current that the two input resistors feed to the inverting input", "Va/Ra + Vb/Rb"),
         _co("Qc", "charge", "μC", "charge on the feedback capacitor at the reading", "It*t"),
         _co("Vo", "voltage", "V", "size of the output voltage", "Qc/Cf")),
        "Vo",
        (Assumption("A-ideal", "The op-amp is ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero; the "
                               "sources have negligible internal resistance and the wires have no resistance.", "modelling", ("Va", "Ra", "Vb", "Rb", "Cf")),
         Assumption("A-linear", "The output stays between the supply rails of the op-amp, so that the op-amp works in its linear range and the inverting input is at the "
                                "voltage of the ground line, the current in each input resistor being its source voltage over its resistance.", "boundary_condition",
                    ("Va", "Ra", "Vb", "Rb")),
         Assumption("A-start", "The feedback capacitor is uncharged at the instant the sources are switched on, and both sources are switched on at that instant.",
                    "boundary_condition", ("Cf",))),
        _spec("An op-amp summing integrator is built as follows. The non-inverting input is joined to the ground line. A first resistor of resistance {Ra} kΩ joins the "
              "inverting input to a steady source of voltage {Va} V, and a second resistor of resistance {Rb} kΩ joins the inverting input to a steady source of voltage {Vb} V; "
              "each source has its other terminal on the ground line. A capacitor joins the output to the inverting input. When today's session begins, the capacitor has a "
              "capacitance of {Cf} μF. The op-amp is ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero. The sources "
              "have negligible internal resistance and the wires have no resistance. Every capacitor joining the output to the inverting input is uncharged at the instant "
              "the two sources are switched on together, and the output stays between the supply rails of the op-amp, so that the op-amp works in its linear range. The output "
              "goes negative; the output is read {t} s after the sources are switched on.",
              "What is the size of the output voltage at that moment, counting every capacitor joining the output to the inverting input?", "size of the output voltage", "V",
              "A separate integrator B in another laboratory gives {v} {u}, but it is unrelated to this integrator.",
              "A reference integrator B gives {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mV"),
        ("Cf", 1.3), _solve_integrator_output, 6,
        "an integration of the charge on the feedback capacitor fed by the two currents Va over Ra and Vb over Rb, the size of the output being the capacitor voltage, instead of "
        "the closed form (Va/Ra + Vb/Rb) t over Cf",
        solver_rel_tol=1e-9,
        instances=({"Va": 1.5, "Ra": 100.0, "Vb": 1.0, "Rb": 220.0, "Cf": 4.7, "t": 0.5}, {"Va": 2.0, "Ra": 47.0, "Vb": 0.8, "Rb": 100.0, "Cf": 10.0, "t": 0.5},
                   {"Va": 0.8, "Ra": 220.0, "Vb": 1.5, "Rb": 330.0, "Cf": 2.2, "t": 1.0}, {"Va": 3.0, "Ra": 68.0, "Vb": 2.0, "Rb": 150.0, "Cf": 3.3, "t": 0.3}))


def s448_load_power_of_a_t_network() -> Structure:
    return Structure(
        "S448", "Power in the load resistor of a T network fed from a battery", "circuits",
        "resistive_t_network_thevenin_equivalent_load_power_third_resistor_lengthened",
        (_in("Eb", "voltage", "V", "emf of the battery", 24.0, (6.0, 40.0)),
         _in("R1", "resistance", "Ω", "resistance of the first resistor", 100.0, (20.0, 300.0)),
         _in("R2", "resistance", "Ω", "resistance of the second resistor", 150.0, (20.0, 400.0)),
         _in("R3", "resistance", "Ω", "resistance of the third resistor when today's session begins", 47.0, (10.0, 200.0)),
         _in("RL", "resistance", "Ω", "resistance of the load resistor", 68.0, (10.0, 300.0)),
         _co("Vth", "voltage", "V", "open-circuit voltage seen by the third resistor and the load", "Eb*R2/(R1 + R2)"),
         _co("Rth", "resistance", "Ω", "resistance seen by the load, the battery being replaced by a wire", "R3 + R1*R2/(R1 + R2)"),
         _co("I", "current", "mA", "current in the load resistor", "Vth/(Rth + RL)"),
         _co("P", "power", "mW", "power in the load resistor", "I**2*RL")),
        "P",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires have no resistance, and the resistors are pure resistances.", "modelling",
                    ("Eb", "R1", "R2", "R3", "RL")),
         Assumption("A-steady", "The currents are steady and nothing else is joined to the network.", "boundary_condition", ("Eb",))),
        _spec("A battery of emf {Eb} V and negligible internal resistance is joined to a first resistor of resistance {R1} Ω. The far end of the first resistor leads to a "
              "junction. A second resistor of resistance {R2} Ω joins the junction to the other terminal of the battery, and a third resistor leads from the junction to a "
              "load resistor of resistance {RL} Ω, whose other end is joined to the other terminal of the battery. When today's session begins, the third resistor has a "
              "resistance of {R3} Ω. The wires have no resistance, the resistors are pure resistances, the currents are steady, and nothing else is joined to the network.",
              "What is the power in the load resistor, counting every resistor between the junction and the load resistor?", "power in the load resistor", "mW",
              "A separate lamp B in another laboratory takes {v} {u}, but it is unrelated to this network.",
              "A reference lamp B takes {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the network.", "m", equivalent="W"),
        ("R3", 1.3), _solve_t_network_power, 5,
        "the nodal equations of the junction and of the top of the load, solved as a 2 x 2 linear system, instead of the Thevenin equivalent of the battery and the two "
        "resistors",
        solver_rel_tol=1e-9,
        instances=({"Eb": 24.0, "R1": 100.0, "R2": 150.0, "R3": 47.0, "RL": 68.0}, {"Eb": 12.0, "R1": 56.0, "R2": 82.0, "R3": 33.0, "RL": 47.0},
                   {"Eb": 30.0, "R1": 220.0, "R2": 330.0, "R3": 100.0, "RL": 150.0}, {"Eb": 18.0, "R1": 39.0, "R2": 68.0, "R3": 22.0, "RL": 33.0}))


def s449_difference_amplifier_output() -> Structure:
    return Structure(
        "S449", "Output voltage of an op-amp difference amplifier with unequal input voltages", "circuits",
        "ideal_op_amp_difference_amplifier_output_voltage_feedback_resistor_lengthened",
        (_in("V1", "voltage", "mV", "voltage of the first source", 300.0, (100.0, 900.0)),
         _in("V2", "voltage", "mV", "voltage of the second source", 900.0, (200.0, 1500.0)),
         _in("R1", "resistance", "kΩ", "resistance of the first resistor", 10.0, (2.0, 30.0)),
         _in("R2", "resistance", "kΩ", "resistance of the feedback resistor when today's session begins", 47.0, (10.0, 120.0)),
         _in("R3", "resistance", "kΩ", "resistance of the third resistor", 10.0, (2.0, 30.0)),
         _in("R4", "resistance", "kΩ", "resistance of the fourth resistor", 39.0, (10.0, 120.0)),
         _co("Vp", "voltage", "mV", "voltage at the non-inverting input", "V2*R4/(R3 + R4)"),
         _co("Gn", "ratio", "1", "gain of the amplifier for a voltage at the non-inverting input", "1 + R2/R1"),
         _co("Gi", "ratio", "1", "gain of the amplifier for a voltage on the inverting side, in size", "R2/R1"),
         _co("Vo", "voltage", "V", "output voltage of the op-amp", "Gn*Vp - Gi*V1")),
        "Vo",
        (Assumption("A-ideal", "The op-amp is ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero; the sources "
                               "have negligible internal resistance and the wires have no resistance.", "modelling", ("V1", "V2", "R1", "R2", "R3", "R4")),
         Assumption("A-linear", "The output stays between the supply rails of the op-amp, so that the op-amp works in its linear range and the two inputs are at the same "
                                "voltage.", "boundary_condition", ("V1", "V2"))),
        _spec("An op-amp difference amplifier is built as follows. A first source of voltage {V1} mV is joined through a first resistor of resistance {R1} kΩ to the inverting "
              "input, and a feedback resistor joins the output to the inverting input. When today's session begins, the feedback resistor has a resistance of {R2} kΩ. A second "
              "source of voltage {V2} mV is joined through a third resistor of resistance {R3} kΩ to the non-inverting input, and a fourth resistor of resistance {R4} kΩ joins "
              "the non-inverting input to the ground line. Each source has one terminal on the ground line, negligible internal resistance and a steady voltage. The op-amp is "
              "ideal: its open-loop gain is infinite, it draws no current at either input, and its output resistance is zero. The output stays between the supply rails of the "
              "op-amp, so that the op-amp works in its linear range, and the wires have no resistance.",
              "What is the output voltage of the op-amp, measured from the ground line, counting every resistor in the feedback path?", "output voltage of the op-amp", "V",
              "A separate amplifier B in another laboratory gives {v} {u}, but it is unrelated to this amplifier.",
              "A reference amplifier B gives {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mV"),
        ("R2", 1.3), _solve_difference_amplifier, 6,
        "the three node equations of the amplifier with a large finite open-loop gain, solved as a 3 x 3 linear system, instead of the closed form with the two gains",
        solver_rel_tol=1e-7,
        instances=({"V1": 300.0, "V2": 900.0, "R1": 10.0, "R2": 47.0, "R3": 10.0, "R4": 39.0}, {"V1": 300.0, "V2": 650.0, "R1": 22.0, "R2": 100.0, "R3": 22.0, "R4": 82.0},
                   {"V1": 800.0, "V2": 1200.0, "R1": 15.0, "R2": 56.0, "R3": 15.0, "R4": 47.0}, {"V1": 200.0, "V2": 420.0, "R1": 4.7, "R2": 33.0, "R3": 4.7, "R4": 18.0}))


def s450_heat_in_a_loop_with_a_freewheeling_diode() -> Structure:
    return Structure(
        "S450", "Heat released in the resistor of an inductor loop during the decay that a freewheeling diode carries after the switch is opened", "circuits",
        "inductor_resistor_loop_ideal_freewheeling_diode_decay_heat_released_in_time_window_inductor_added_in_series",
        (_in("Vs", "voltage", "V", "emf of the battery", 12.0, (3.0, 30.0)),
         _in("Rr", "resistance", "Ω", "resistance of the resistor", 24.0, (5.0, 100.0)),
         _in("L", "inductance", "mH", "inductance of the inductor when today's session begins", 120.0, (20.0, 500.0)),
         _in("t", "time", "ms", "length of the interval that begins when the switch is opened", 10.0, (2.0, 40.0)),
         _co("I0", "current", "A", "steady current in the loop when the switch is opened", "Vs/Rr"),
         _co("tau", "time", "ms", "time constant of the decay of the current", "L/Rr"),
         _co("W0", "energy", "mJ", "energy stored in the inductor when the switch is opened", "L*I0**2/2"),
         _co("fr", "ratio", "1", "fraction of that energy released in the resistor during the interval", "1 - exp(-2*t/tau)"),
         _co("W", "energy", "mJ", "heat released in the resistor during the interval", "W0*fr")),
        "W",
        (Assumption("A-ideal", "The battery has negligible internal resistance, the wires and the switch have no resistance, the diode is ideal with no forward voltage drop, "
                               "and every inductor in the loop is ideal, with no resistance and no coupling to any other inductor.", "modelling", ("Vs", "Rr", "L")),
         Assumption("A-steady", "The switch has been closed long enough for the current to be steady before it is opened, and the diode is reverse biased while the "
                                "battery drives the loop; after the opening the diode carries the current of the inductor round the loop.", "boundary_condition",
                    ("Vs", "Rr", "L"))),
        _spec("A battery, a switch, a resistor of resistance {Rr} Ω and an inductor are joined in series. An ideal diode is joined across the resistor and the inductor together, "
              "with its cathode on the side of the positive terminal of the battery, so that it is reverse biased while the battery drives the loop. When today's session "
              "begins, the inductor has an inductance of {L} mH. The battery has an emf of {Vs} V and negligible internal resistance, the wires and the switch have no resistance, "
              "the diode has no forward voltage drop, and every inductor in the loop is ideal, with no resistance and no coupling to any other inductor. The switch is closed "
              "and stays closed until the current is steady, and it is then opened; after the opening the diode carries the current of the inductor round the loop. "
              "Heat is released in the resistor alone, and it is counted over the interval of {t} ms that begins when the switch is opened.",
              "How much heat is released in the resistor during that interval, counting every inductor in the loop?", "heat released in the resistor during the interval", "mJ",
              "A separate relay B in another laboratory releases {v} {u} of heat, but it is unrelated to this loop.",
              "A reference relay B releases {v} {u} of heat.",
              "A separate rod B is {v} {u} long, but it plays no part in the loop.", "m", equivalent="J"),
        ("L", 1.3), _solve_freewheel_heat, 4,
        "an integration of the decaying loop current from its steady value, with the Joule heating i squared R in the resistor accumulated over the interval, instead of "
        "the closed form for the stored energy times one minus exp(-2 t/tau)",
        solver_rel_tol=1e-8,
        instances=({"Vs": 12.0, "Rr": 24.0, "L": 120.0, "t": 10.0}, {"Vs": 24.0, "Rr": 40.0, "L": 300.0, "t": 12.0}, {"Vs": 9.0, "Rr": 15.0, "L": 56.0, "t": 6.0},
                   {"Vs": 6.0, "Rr": 12.0, "L": 200.0, "t": 20.0}))


ALL = (s441_heat_while_a_capacitor_charges, s442_non_inverting_amplifier_output, s443_ammeter_loading_shortfall, s444_bridge_output_voltage,
       s445_series_rlc_overshoot, s446_load_on_a_battery_with_a_standby_battery, s447_op_amp_integrator_output, s448_load_power_of_a_t_network,
       s449_difference_amplifier_output, s450_heat_in_a_loop_with_a_freewheeling_diode)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S441": "introductory", "S442": "introductory", "S443": "introductory", "S444": "intermediate", "S445": "upper-university",
    "S446": "intermediate", "S447": "intermediate", "S448": "upper-university", "S449": "upper-university", "S450": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S441": _plan(
        "S441",
        "The battery moves the charge C Vb on to the capacitor, and does work Q Vb on it; the capacitor stores half of that work, and the rest is released as heat in "
        "the resistor, whatever its resistance. Find the charge, then the heat.",
        {"Qc": ("Charge on the capacitor at the end, Q = C Vb", "The capacitor ends at the emf of the battery, and the capacitance is that of every capacitor in parallel."),
         "Wr": ("Heat in the resistor, W = Q Vb/2", "The battery does work Q Vb, the capacitor stores Q Vb/2, and the rest is dissipated in the resistor.")},
        "A larger capacitance or emf raises the heat, and the resistance of the resistor does not enter."),
    "S442": _plan(
        "S442",
        "For an ideal op-amp in its linear range the inverting input follows the voltage at the non-inverting input, so the feedback divider Rf, Rg sets the output as the "
        "gain times the source voltage. Find the gain, then the output.",
        {"G": ("Gain of the amplifier, G = 1 + Rf/Rg", "No current enters the inverting input, so Rf and Rg carry the same current and the inverting input is at Vo Rg/(Rf + Rg), equal to Vin."),
         "Vo": ("Output voltage, Vo = G Vin", "The inverting input is at the source voltage, so the output is the gain times that voltage.")},
        "A larger grounded resistance lowers the gain towards one."),
    "S443": _plan(
        "S443",
        "With the ammeter in the loop the current is the emf over the loop resistance including the ammeter; with a wire in its place it is the emf over the resistance of the "
        "resistors alone. The shortfall of the reading is the difference of the two currents over the larger one, in which the emf cancels. Find the loop resistance, then the "
        "fraction.",
        {"Rt": ("Resistance of the loop with the ammeter in it, Rt = R1 + Ra", "The ammeter is in series with the resistor, so the resistances add."),
         "d": ("Shortfall of the reading, d = Ra/Rt", "(I0 - I)/I0 = 1 - R1/Rt = Ra/Rt, where I0 = emf/R1 and I = emf/Rt.")},
        "A larger resistance of the resistor makes the shortfall smaller, and the emf of the battery does not enter."),
    "S444": _plan(
        "S444",
        "Each arm of the bridge is a voltage divider across the battery, and the voltmeter, drawing no current, reads the difference of the two divider voltages. Find the voltage "
        "of each middle point, then the difference.",
        {"Va": ("Voltage of the left middle point, Va = Eb R2/(R1 + R2)", "The first and second resistors carry the same current."),
         "Vb": ("Voltage of the right middle point, Vb = Eb R4/(R3 + R4)", "The third resistor and the sensor resistor carry the same current."),
         "Vo": ("Voltage between the middle points, Vo = Vb - Va", "The voltmeter draws no current and reads the difference of the voltages of its two terminals.")},
        "A sensor resistance larger than the balancing value gives a positive reading, and a further resistor in series with it raises the reading."),
    "S445": _plan(
        "S445",
        "In the underdamped loop the capacitor voltage is the emf times one minus a damped cosine and sine; its first maximum is at half a period of the damped oscillation, "
        "where it exceeds the emf by the factor exp(-pi alpha/omega_d). Find the decay rate, the undamped frequency, the damped frequency, then the overshoot.",
        {"al": ("Decay rate of the oscillation, alpha = R/(2L)", "The current in a series RLC loop decays as exp(-alpha t) with alpha = R/(2L)."),
         "w0": ("Undamped angular frequency, w0 = 1/sqrt(L C)", "Set R = 0 in the loop equation L C d2Vc/dt2 = ... ; the oscillation has angular frequency 1/sqrt(L C)."),
         "wd": ("Damped angular frequency, wd = sqrt(w0^2 - alpha^2)", "The loop is underdamped, so the roots of the characteristic equation are -alpha plus or minus j wd."),
         "os": ("Overshoot, os = exp(-pi alpha/wd)", "The capacitor voltage is greatest at t = pi/wd, where Vc = emf (1 + exp(-pi alpha/wd)).")},
        "A larger inductance lowers alpha and raises the overshoot; the emf does not enter the fraction."),
    "S446": _plan(
        "S446",
        "The second diode is reverse biased, so the standby battery supplies nothing and the load is fed by the main battery through the ballast resistor alone. Find the "
        "current, the voltage across the load, then the power.",
        {"I": ("Current in the main battery, I = Eb/(rb + RL)", "The first diode is ideal and conducting; the emf of the main battery is counted with every cell in it."),
         "VL": ("Voltage across the load, VL = I RL", "Ohm's law for the load resistor."),
         "P": ("Power in the load, P = I VL", "The power in a resistor is the current times the voltage across it.")},
        "More emf in the main battery raises the load voltage and the power as the square; the standby battery enters only while its emf exceeds the load voltage."),
    "S447": _plan(
        "S447",
        "At the virtual earth the two input currents Va/Ra and Vb/Rb add and charge the feedback capacitor, so its voltage grows linearly; the size of the output after the time t "
        "is the charge over the capacitance. Find the total current, the charge, then the output.",
        {"It": ("Total input current, I = Va/Ra + Vb/Rb", "The inverting input is at the voltage of the ground line, so each resistor carries its source voltage over its resistance, and no current enters the op-amp."),
         "Qc": ("Charge on the capacitor at the reading, Q = I t", "The current is constant, so the charge grows in proportion to the time from zero."),
         "Vo": ("Size of the output, Vo = Q/Cf", "The output is the negative of the capacitor voltage, which is the charge over the capacitance of every capacitor in parallel.")},
        "A larger feedback capacitance slows the ramp in inverse proportion; a larger reading time lengthens it in proportion."),
    "S448": _plan(
        "S448",
        "Seen from the load, the battery with the first and second resistors is a Thevenin source: the open-circuit voltage is the divider voltage across the second resistor and "
        "the resistance is the third resistor plus the first and second in parallel. The load current and power follow. Find Vth, Rth, the current, then the power.",
        {"Vth": ("Open-circuit voltage, Vth = Eb R2/(R1 + R2)", "With the load removed, no current passes in the third resistor, so the junction is at the divider voltage."),
         "Rth": ("Thevenin resistance, Rth = R3 + R1 R2/(R1 + R2)", "The battery is replaced by a wire, so the first and second resistors are in parallel, and the third is in series with them."),
         "I": ("Load current, I = Vth/(Rth + RL)", "The Thevenin source drives the load resistor through its own resistance."),
         "P": ("Power in the load, P = I^2 RL", "The power in a resistor is the square of the current times the resistance.")},
        "A larger third resistance lowers the current and the power; the power is greatest when the load resistance equals the Thevenin resistance."),
    "S449": _plan(
        "S449",
        "The third and fourth resistors divide the second source voltage on to the non-inverting input; the op-amp holds the inverting input at that voltage, and the output is the "
        "sum of a non-inverting gain on that voltage and an inverting gain on the first source voltage. Find the input voltage Vp, the two gains, then the output.",
        {"Vp": ("Voltage at the non-inverting input, Vp = V2 R4/(R3 + R4)", "No current enters the input, so R3 and R4 form an unloaded divider."),
         "Gn": ("Non-inverting gain, Gn = 1 + R2/R1", "For a voltage Vp held at the inverting input, the output is Vp (1 + R2/R1) when V1 is zero."),
         "Gi": ("Inverting gain size, Gi = R2/R1", "For V2 zero the output is -V1 R2/R1."),
         "Vo": ("Output, Vo = Gn Vp - Gi V1", "The circuit is linear, so the two outputs add by superposition.")},
        "A feedback resistance larger by a further resistor raises both gains; the output rises when Vp exceeds V1."),
    "S450": _plan(
        "S450",
        "While the switch is closed the current is Vs/Rr and the inductor stores L I0^2/2. After the opening the ideal diode carries the current round the loop, where it decays "
        "with the time constant L/Rr and all the energy it gives up is dissipated in the resistor. Find the current, the time constant, the stored energy, the fraction of it "
        "released in the interval, then the heat.",
        {"I0": ("Steady current, I0 = Vs/Rr", "The inductor has no resistance and the current is steady, so the battery drives I0 through the resistor alone."),
         "tau": ("Time constant, tau = L/Rr", "The loop of inductor, resistor and conducting diode obeys L di/dt = -Rr i."),
         "W0": ("Stored energy, W0 = L I0^2/2", "The energy of an inductor carrying the current I0."),
         "fr": ("Fraction released in the interval, fr = 1 - exp(-2 t/tau)", "The heat rate Rr i^2 decays as exp(-2 t/tau), and its integral from zero to t over the whole is 1 - exp(-2 t/tau)."),
         "W": ("Heat in the interval, W = W0 fr", "All the energy given up by the inductor is dissipated in the resistor.")},
        "A longer interval releases more heat, up to the whole stored energy, and a larger inductance stores more."),
}
