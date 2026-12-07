"""M250 phase 3, electric-circuits batch: ten new DECOY-v2 structures S391 to S400 (the ring-down time of an underdamped series RLC circuit,
the frequency at which a coil in parallel with a capacitor draws an in-phase current, the load current of two unlike cells in parallel, the heat
released when a charged capacitor is joined to an uncharged one, the primary current of an ideal transformer feeding a heater, the power in a
series RC circuit on the mains, the current through the galvanometer of an unbalanced Wheatstone bridge, the reading of a voltmeter of finite
resistance on a divider, the power of a nichrome heating coil at its working temperature, the power drawn by a Zener-diode regulator), with gold
solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_nucatom.py`: a typed graph of input and computed nodes, an
independently coded numeric solver, four numeric instantiations and a relevant edit that moves the answer. Every physical constant that the solution
uses (the reference temperature and the temperature coefficient of the wire) is an input node with provenance "assumed", and its value is written in
the base text. Every answer-deciding condition (ideal wires and cells, internal resistance, rms against peak, the conversion of hertz to radians per
second, steady state) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p3_circ.py`. No numeral appears in a
context except as an input node (fractions and powers are written in words).

Level: S391, S392, S393, S394, S397 upper-university; S395, S396, S398, S399, S400 introductory. Relations (computed nodes): S391 3, S392 4, S393 3,
S394 3, S395 3, S396 4, S397 4, S398 3, S399 4, S400 3.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

# --- solvers (independent routes; SI inputs in input-node order) -----------------------------------------------------------------------


def _solve_ringdown_time(inductance, resistance, fraction):
    # The loop equation x'' + 2 gamma x' + w0^2 x = 0 of an underdamped circuit (the capacitance is chosen far inside the underdamped range, since the
    # answer does not depend on it) is integrated numerically; the amplitude at each moment is read from the state through the exact first integral
    # A^2 = x^2 + ((x' + gamma x)/w_d)^2, and the moment at which it has fallen to the fraction is found with a root finder.
    gamma = resistance / (2.0 * inductance)
    capacitance = 0.05 * 4.0 * inductance / resistance**2
    w0_sq = 1.0 / (inductance * capacitance)
    w_d = math.sqrt(w0_sq - gamma**2)
    horizon = 8.0 * math.log(1.0 / fraction) / gamma
    solution = solve_ivp(lambda t, y: [y[1], -2.0 * gamma * y[1] - w0_sq * y[0]], (0.0, horizon), [1.0, 0.0], rtol=1e-12, atol=1e-14,
                         dense_output=True)

    def amplitude(t):
        x, v = solution.sol(t)
        return math.sqrt(x * x + ((v + gamma * x) / w_d) ** 2)

    start = amplitude(0.0)
    return float(brentq(lambda t: amplitude(t) / start - fraction, 0.0, horizon, xtol=1e-14, rtol=1e-13))


def _solve_in_phase_frequency(inductance, coil_resistance, capacitance):
    # The imaginary part of the admittance of the coil branch plus the capacitor branch, Im Y = w C - w L/(R^2 + w^2 L^2), has one zero above w = 0;
    # a root finder locates it, and the frequency is that angular frequency over 2 pi.
    w0 = 1.0 / math.sqrt(inductance * capacitance)

    def susceptance(w):
        admittance = 1.0 / complex(coil_resistance, w * inductance) + complex(0.0, w * capacitance)
        return admittance.imag

    return float(brentq(susceptance, 1e-3 * w0, 3.0 * w0, xtol=1e-12, rtol=1e-14) / (2.0 * math.pi))


def _solve_parallel_cells_current(e1, r1, e2, r2, load):
    # Two mesh currents, one through each cell, as a linear system: each cell drives its own mesh and both meshes share the load.
    matrix = np.array([[r1 + load, load], [load, r2 + load]])
    rhs = np.array([e1, e2])
    return float(np.sum(np.linalg.solve(matrix, rhs)))


def _solve_capacitor_sharing_heat(c1, v0, c2):
    # The charges of the two capacitors are followed through the connecting resistor (any resistance gives the same final state) and the energy
    # stored at the end is the sum of q^2/(2C) over the two capacitors; the heat is carried as a third state variable as a check on the integration.
    r = 100.0
    tau = r * c1 * c2 / (c1 + c2)

    def rhs(_t, y):
        current = (y[0] / c1 - y[1] / c2) / r
        return [-current, current, current * current * r]

    solution = solve_ivp(rhs, (0.0, 40.0 * tau), [c1 * v0, 0.0, 0.0], rtol=1e-12, atol=1e-18)
    q1, q2 = solution.y[0][-1], solution.y[1][-1]
    return float(q1 * q1 / (2.0 * c1) + q2 * q2 / (2.0 * c2))


def _solve_transformer_primary_current(v1, n1, n2, load):
    # Secondary voltage from the turns, secondary current from Ohm's law, and the primary current from the equality of the power in and out.
    v2 = v1 * n2 / n1
    power = v2 * (v2 / load)
    return float(power / v1)


def _solve_rc_power(v_rms, frequency, resistance, capacitance):
    # Complex phasors: the series impedance R + 1/(i w C), the phasor of the current, and the mean power as Re(V I*) with V real.
    omega = 2.0 * math.pi * frequency
    impedance = complex(resistance, -1.0 / (omega * capacitance))
    current = v_rms / impedance
    return float((v_rms * np.conj(current)).real)


def _solve_bridge_galvanometer_current(emf, r1, r2, r3, r4, galvanometer):
    # Nodal analysis of the bridge as a linear system in the potentials of the two junctions that the galvanometer joins.
    g1, g2, g3, g4, gg = 1.0 / r1, 1.0 / r2, 1.0 / r3, 1.0 / r4, 1.0 / galvanometer
    matrix = np.array([[g1 + g2 + gg, -gg], [-gg, g3 + g4 + gg]])
    rhs = np.array([emf * g1, emf * g3])
    va, vb = np.linalg.solve(matrix, rhs)
    return float((va - vb) * gg)


def _solve_loaded_divider_reading(emf, r1, r2, meter):
    # One nodal equation for the potential of the junction: the current that arrives through R1 leaves through R2 and through the meter.
    return float(emf / r1 / (1.0 / r1 + 1.0 / r2 + 1.0 / meter))


def _solve_heater_power(volts, resistance_per_metre, unit_length, length, hot, reference, alpha):
    # The field in the wire is V/L, the current density follows from the resistivity at the working temperature (a unit-length resistance times the
    # cross-section is the resistivity), and the power is the voltage times the current J A; the cross-section cancels.
    area = 1.0e-6
    resistivity = resistance_per_metre / unit_length * area * (1.0 + alpha * (hot - reference))
    density = (volts / length) / resistivity
    return float(volts * density * area)


def _solve_zener_source_power(source, breakdown, series):
    # Power balance of the loop, Vs I = I^2 Rs + Vz I; the non-zero root of the quadratic is the current, and the source power is Vs I.
    roots = np.roots([series, breakdown - source, 0.0])
    current = float(max(roots.real))
    return float(source * current)


# --- structures ---------------------------------------------------------------------------------------------------------------------


def s391_ringdown_of_an_underdamped_circuit() -> Structure:
    return Structure(
        "S391", "Time for the oscillation of a series RLC circuit to fall to a given fraction of its amplitude", "circuits",
        "underdamped_series_rlc_envelope_decay_time",
        (_in("L", "inductance", "mH", "inductance of the coil", 40.0, (10.0, 100.0)),
         _in("R", "resistance", "Ω", "resistance of the resistor", 12.0, (5.0, 40.0)),
         _in("fr", "ratio", "1", "fraction of the earlier amplitude that the later amplitude is", 0.25, (0.1, 0.5)),
         _co("tau", "time", "ms", "time in which the amplitude of the oscillation falls by the factor e", "2*L/R"),
         _co("n", "ratio", "1", "natural logarithm of the ratio of the earlier amplitude to the later one", "log(1/fr)"),
         _co("t", "time", "ms", "time between the two moments", "tau*n")),
        "t",
        (Assumption("A-ideal", "The coil has no winding resistance, the wires and the switch have no resistance, the capacitor has no loss, and the only "
                               "loss is the heat in the resistors of the loop.", "modelling", ("L", "R")),
         Assumption("A-underdamped", "The circuit is underdamped, so that the current is a sinusoid whose amplitude, the envelope of its trace, is multiplied by "
                                     "exp(-R t / 2L) in a time t, whatever the capacitance.", "boundary_condition", ("fr",))),
        _spec("A capacitor that has been charged is joined in series with a coil of inductance {L} mH and a resistor of resistance {R} Ω, and a switch in "
              "the loop is then closed. The coil has no winding resistance, the wires and the switch have no resistance, and the capacitor has no loss, so "
              "that the heat in the resistors of the loop is the only loss. The circuit is underdamped: the current oscillates with an amplitude, the envelope of the "
              "trace of the current, that falls smoothly with time. At a later moment after the switch is closed the amplitude is the fraction {fr} of its "
              "value at an earlier moment.",
              "How long after the earlier moment is the later moment?", "time between the earlier moment and the later moment", "ms",
              "A separate circuit B in another laboratory rings down in {v} {u}, but it is unrelated to this circuit.",
              "A reference circuit B has a ring-down time of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the ring-down.", "W", equivalent="s"),
        ("R", 1.5), _solve_ringdown_time, 3,
        "a numerical integration of the loop equation for a capacitance far inside the underdamped range, with the amplitude read from the first integral of the "
        "motion and the time found with a root finder, instead of the closed form 2L ln(1/f)/R",
        solver_rel_tol=1e-7,
        instances=({"L": 40.0, "R": 12.0, "fr": 0.25}, {"L": 25.0, "R": 15.0, "fr": 0.4}, {"L": 60.0, "R": 10.0, "fr": 0.15},
                   {"L": 18.0, "R": 20.0, "fr": 0.3}))


def s392_in_phase_frequency_of_a_coil_with_a_capacitor() -> Structure:
    return Structure(
        "S392", "Frequency at which a coil in parallel with a capacitor draws a current in phase with the supply voltage", "circuits",
        "parallel_coil_capacitor_zero_phase_frequency",
        (_in("L", "inductance", "mH", "inductance of the coil", 25.0, (15.0, 80.0)),
         _in("Rc", "resistance", "Ω", "winding resistance of the coil", 30.0, (5.0, 35.0)),
         _in("C", "capacitance", "μF", "capacitance of the capacitor", 4.7, (2.0, 10.0)),
         _co("w2", "rate", "rad/s^2", "square of the angular frequency of the lossless resonance", "1/(L*C)"),
         _co("g2", "rate", "rad/s^2", "square of the ratio of the winding resistance to the inductance", "(Rc/L)**2"),
         _co("w", "angular_frequency", "rad/s", "angular frequency at which the supply current is in phase with the voltage", "sqrt(w2 - g2)"),
         _co("f", "frequency", "Hz", "frequency at which the supply current is in phase with the voltage", "w/(2*pi)")),
        "f",
        (Assumption("A-lumped", "The coil is a pure inductance in series with its winding resistance, and both are independent of frequency; the capacitor and the "
                                "supply are ideal and the wires have no resistance.", "modelling", ("L", "Rc", "C")),
         Assumption("A-phase", "The current from the supply is in phase with the voltage when the imaginary part of the total admittance of the two branches is "
                               "zero; there is one such frequency above zero.", "boundary_condition", ("C",))),
        _spec("A coil of inductance {L} mH and winding resistance {Rc} Ω is connected in parallel with a capacitor of capacitance {C} μF across a sinusoidal "
              "supply of fixed amplitude whose frequency can be varied. The supply and the capacitor are ideal and the wires have no resistance; the inductance "
              "and the winding resistance of the coil do not depend on the frequency. The current from the supply is in phase with the supply voltage at "
              "exactly one frequency above zero.",
              "What is that frequency?", "frequency at which the supply current is in phase with the supply voltage", "Hz",
              "A separate filter B in another laboratory is tuned to {v} {u}, but it is unrelated to this circuit.",
              "A reference filter B is tuned to {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tuning.", "W", equivalent="kHz"),
        ("C", 1.5), _solve_in_phase_frequency, 3,
        "a root finder on the imaginary part of the admittance of the two parallel branches, instead of the closed form sqrt(1/(LC) - (R/L)^2)/(2 pi)",
        solver_rel_tol=1e-8,
        instances=({"L": 25.0, "Rc": 30.0, "C": 4.7}, {"L": 40.0, "Rc": 25.0, "C": 10.0}, {"L": 15.0, "Rc": 20.0, "C": 3.3},
                   {"L": 60.0, "Rc": 35.0, "C": 6.8}))


def s393_two_unlike_cells_in_parallel() -> Structure:
    return Structure(
        "S393", "Current in a load resistor fed by two cells of unequal emf and internal resistance in parallel", "circuits",
        "two_cells_in_parallel_thevenin_load_current",
        (_in("E1", "voltage", "V", "emf of the first cell", 1.60, (1.2, 2.2)),
         _in("r1", "resistance", "Ω", "internal resistance of the first cell", 0.40, (0.1, 1.0)),
         _in("E2", "voltage", "V", "emf of the second cell", 1.45, (1.2, 2.2)),
         _in("r2", "resistance", "Ω", "internal resistance of the second cell", 0.25, (0.1, 1.0)),
         _in("RL", "resistance", "Ω", "resistance of the load resistor", 2.0, (0.5, 10.0)),
         _co("Eth", "voltage", "V", "emf of the two cells in parallel taken as one source", "(E1*r2 + E2*r1)/(r1 + r2)"),
         _co("rth", "resistance", "Ω", "internal resistance of the two cells in parallel taken as one source", "r1*r2/(r1 + r2)"),
         _co("I", "current", "A", "current in the load resistor", "Eth/(rth + RL)")),
        "I",
        (Assumption("A-cells", "Each cell is an ideal source of the stated emf in series with the stated internal resistance, and the emf and the resistance do not "
                               "change during the run.", "modelling", ("E1", "r1", "E2", "r2")),
         Assumption("A-wires", "The wires and the contacts have no resistance, and the current is steady.", "boundary_condition", ("RL",))),
        _spec("Two cells are joined in parallel, positive terminal to positive terminal, and the pair is joined across a load resistor of resistance {RL} Ω. The "
              "first cell has an emf of {E1} V and an internal resistance of {r1} Ω, and the second has an emf of {E2} V and an internal resistance of {r2} Ω. "
              "The emf and the internal resistance of each cell do not change, the wires and the contacts have no resistance, and the current is steady.",
              "What is the current in the load resistor?", "current in the load resistor", "A",
              "A separate lamp B in another laboratory carries a current of {v} {u}, but it is unrelated to these cells.",
              "A reference resistor B carries a current of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the circuit.", "W", equivalent="mA"),
        ("RL", 1.5), _solve_parallel_cells_current, 5,
        "a linear system for the two mesh currents, one through each cell, with the load current as their sum, instead of the equivalent source of the pair",
        solver_rel_tol=1e-9,
        instances=({"E1": 1.60, "r1": 0.40, "E2": 1.45, "r2": 0.25, "RL": 2.0}, {"E1": 1.80, "r1": 0.60, "E2": 1.55, "r2": 0.30, "RL": 3.5},
                   {"E1": 2.00, "r1": 0.20, "E2": 1.70, "r2": 0.80, "RL": 1.2}, {"E1": 1.50, "r1": 0.50, "E2": 1.30, "r2": 0.45, "RL": 5.0}))


def s394_heat_when_a_charged_capacitor_is_joined_to_an_empty_one() -> Structure:
    return Structure(
        "S394", "Energy left in two capacitors after a charged one is joined to an uncharged one through a resistor", "circuits",
        "charge_sharing_between_two_capacitors_heat",
        (_in("C1", "capacitance", "μF", "capacitance of the first capacitor", 47.0, (10.0, 100.0)),
         _in("V0", "voltage", "V", "emf of the battery that charges the first capacitor", 12.0, (3.0, 30.0)),
         _in("C2", "capacitance", "μF", "capacitance of the second capacitor", 22.0, (5.0, 100.0)),
         _co("Q1", "charge", "μC", "charge on the first capacitor before it is joined to the second", "C1*V0"),
         _co("Vf", "voltage", "V", "common voltage of the two capacitors after the charge has been shared", "Q1/(C1 + C2)"),
         _co("Ef", "energy", "mJ", "energy stored in the two capacitors after the charge has been shared", "(C1 + C2)*Vf**2/2")),
        "Ef",
        (Assumption("A-charge", "The first capacitor is charged until the current stops, so that its voltage equals the emf of the battery, and it is then "
                                "disconnected from the battery; the second capacitor starts uncharged.", "boundary_condition", ("C1", "V0", "C2")),
         Assumption("A-loss", "All the energy lost by the capacitors is released as heat in the connecting resistor; none is radiated, and the capacitors have "
                              "no leakage.", "modelling", ("C1", "C2"))),
        _spec("A first capacitor of capacitance {C1} μF is charged by a battery of emf {V0} V until the current stops, and is then disconnected from the battery. It is "
              "next joined through a resistor to a second capacitor, of capacitance {C2} μF, that has no charge, and the charge flows until the current stops. "
              "The wires have no resistance, the capacitors have no leakage, and all the energy that the capacitors lose is released as heat "
              "in the resistor.",
              "How much energy is stored in the two capacitors once the current has stopped?", "energy stored in the two capacitors", "mJ",
              "A separate flash unit B in another laboratory stores {v} {u}, but it is unrelated to these capacitors.",
              "A reference capacitor bank B stores {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the discharge.", "W", equivalent="J"),
        ("V0", 1.5), _solve_capacitor_sharing_heat, 3,
        "an integration of the two charges through a resistor, with the stored energy summed from q squared over 2C at the end, instead of the common voltage from the conservation of charge",
        solver_rel_tol=1e-8,
        instances=({"C1": 47.0, "V0": 12.0, "C2": 22.0}, {"C1": 33.0, "V0": 9.0, "C2": 68.0}, {"C1": 100.0, "V0": 24.0, "C2": 47.0},
                   {"C1": 22.0, "V0": 6.0, "C2": 10.0}))


def s395_primary_current_of_a_transformer_with_a_heater() -> Structure:
    return Structure(
        "S395", "Primary current of an ideal step-down transformer that feeds a heater", "circuits",
        "ideal_transformer_reflected_load_primary_current",
        (_in("V1", "voltage", "V", "rms voltage of the supply across the primary winding", 230.0, (100.0, 250.0)),
         _in("N1", "count", "1", "number of turns of the primary winding", 1150.0, (500.0, 2500.0)),
         _in("N2", "count", "1", "number of turns of the secondary winding", 60.0, (20.0, 200.0)),
         _in("Rh", "resistance", "Ω", "resistance of the heater", 0.25, (0.1, 2.0)),
         _co("k", "ratio", "1", "ratio of the number of turns of the secondary to that of the primary", "N2/N1"),
         _co("Rp", "resistance", "Ω", "resistance of the heater as seen from the primary side", "Rh/k**2"),
         _co("I1", "current", "A", "rms current in the primary winding", "V1/Rp")),
        "I1",
        (Assumption("A-ideal", "The transformer is ideal: no winding resistance, no flux leakage, no core loss and no magnetising current, so that the voltages are in "
                               "the ratio of the turns and the power in equals the power out.", "modelling", ("N1", "N2")),
         Assumption("A-steady", "The supply is a sinusoidal source of negligible internal resistance, the heater is a pure resistance, all currents and voltages are "
                                "rms values and the heater is working steadily.", "boundary_condition", ("V1", "Rh"))),
        _spec("An ideal transformer has a primary winding of {N1} turns and a secondary winding of {N2} turns. The primary winding is connected across a sinusoidal "
              "supply of negligible internal resistance and an rms voltage of {V1} V, and a heater of resistance {Rh} Ω is connected across the secondary winding. "
              "The transformer has no winding resistance, no flux leakage, no core loss and no magnetising current, the heater is a pure resistance, all "
              "currents and voltages are rms values, and the heater is working steadily.",
              "What is the rms current in the primary winding?", "rms current in the primary winding", "A",
              "A separate motor B in another laboratory draws an rms current of {v} {u}, but it is unrelated to this transformer.",
              "A reference heater B draws an rms current of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the circuit.", "W", equivalent="mA"),
        ("Rh", 1.5), _solve_transformer_primary_current, 4,
        "the secondary voltage from the turns, the secondary current from Ohm's law and the primary current from the equality of the power in and out, instead of the resistance "
        "of the heater seen from the primary side",
        solver_rel_tol=1e-9,
        instances=({"V1": 230.0, "N1": 1150.0, "N2": 60.0, "Rh": 0.25}, {"V1": 120.0, "N1": 600.0, "N2": 48.0, "Rh": 0.8},
                   {"V1": 240.0, "N1": 2000.0, "N2": 100.0, "Rh": 0.5}, {"V1": 110.0, "N1": 880.0, "N2": 60.0, "Rh": 0.4}))


def s396_power_in_a_series_rc_circuit() -> Structure:
    return Structure(
        "S396", "Mean power in the resistor of a series RC circuit on an alternating supply", "circuits",
        "series_rc_mean_power_from_rms_voltage",
        (_in("V", "voltage", "V", "rms voltage of the supply", 24.0, (6.0, 120.0)),
         _in("f", "frequency", "Hz", "frequency of the supply", 50.0, (20.0, 400.0)),
         _in("R", "resistance", "Ω", "resistance of the resistor", 150.0, (30.0, 500.0)),
         _in("C", "capacitance", "μF", "capacitance of the capacitor", 20.0, (5.0, 60.0)),
         _co("XC", "reactance", "Ω", "reactance of the capacitor", "1/(2*pi*f*C)"),
         _co("Z", "resistance", "Ω", "impedance of the series circuit", "sqrt(R**2 + XC**2)"),
         _co("I", "current", "A", "rms current in the circuit", "V/Z"),
         _co("P", "power", "W", "mean power in the resistor", "I**2*R")),
        "P",
        (Assumption("A-ideal", "The supply is an ideal sinusoidal source and the capacitor is an ideal lumped capacitor of the stated capacitance; the resistor is "
                               "a pure resistance and the wires have no resistance.", "modelling", ("V", "R", "C")),
         Assumption("A-steady", "The circuit is in its steady alternating state, the voltage is an rms value, and the angular frequency is 2 pi times the frequency in hertz.",
                    "boundary_condition", ("f",))),
        _spec("A resistor of resistance {R} Ω and a capacitor of capacitance {C} μF are joined in series across a sinusoidal supply of frequency {f} Hz and an rms "
              "voltage of {V} V. The supply is ideal, the wires have no resistance, the circuit is in its steady alternating state, and the angular frequency "
              "is two pi times the frequency in hertz.",
              "What is the mean power in the resistor?", "mean power in the resistor", "W",
              "A separate lamp B in another laboratory dissipates {v} {u}, but it is unrelated to this circuit.",
              "A reference resistor B dissipates {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("C", 1.5), _solve_rc_power, 4,
        "complex phasors for the series impedance and the current, with the mean power as the real part of V times the conjugate of I, instead of I squared R from the magnitude of the impedance",
        solver_rel_tol=1e-9,
        instances=({"V": 24.0, "f": 50.0, "R": 150.0, "C": 20.0}, {"V": 12.0, "f": 60.0, "R": 80.0, "C": 33.0}, {"V": 110.0, "f": 50.0, "R": 400.0, "C": 10.0},
                   {"V": 6.0, "f": 100.0, "R": 50.0, "C": 15.0}))


def s397_unbalanced_wheatstone_bridge() -> Structure:
    return Structure(
        "S397", "Current through the galvanometer of an unbalanced Wheatstone bridge", "circuits", "unbalanced_wheatstone_bridge_thevenin_current",
        (_in("E", "voltage", "V", "emf of the cell", 6.0, (2.0, 12.0)),
         _in("R1", "resistance", "Ω", "resistance of the first arm, between the positive terminal and the first junction", 100.0, (20.0, 500.0)),
         _in("R2", "resistance", "Ω", "resistance of the second arm, between the first junction and the negative terminal", 150.0, (30.0, 600.0)),
         _in("R3", "resistance", "Ω", "resistance of the third arm, between the positive terminal and the second junction", 120.0, (25.0, 700.0)),
         _in("R4", "resistance", "Ω", "resistance of the fourth arm, between the second junction and the negative terminal", 130.0, (40.0, 900.0)),
         _in("Rg", "resistance", "Ω", "resistance of the galvanometer", 50.0, (10.0, 200.0)),
         _co("dV", "voltage", "V", "difference of potential between the two junctions with the galvanometer removed", "E*(R2/(R1 + R2) - R4/(R3 + R4))"),
         _co("Rth", "resistance", "Ω", "resistance between the two junctions with the galvanometer removed and the cell replaced by a wire",
             "R1*R2/(R1 + R2) + R3*R4/(R3 + R4)"),
         _co("Ig", "current", "mA", "current through the galvanometer", "dV/(Rth + Rg)")),
        "Ig",
        (Assumption("A-cell", "The cell is an ideal source of negligible internal resistance, and the wires and contacts have no resistance.", "modelling", ("E",)),
         Assumption("A-bridge", "The four arms and the galvanometer are pure resistances of the stated values, the bridge is not balanced, and the currents are steady.",
                    "boundary_condition", ("R1", "R2", "R3", "R4", "Rg"))),
        _spec("A Wheatstone bridge has four arms. From the positive terminal of a cell to the first junction lies an arm of resistance {R1} Ω, and from the first "
              "junction to the negative terminal an arm of {R2} Ω; from the positive terminal to the second junction lies an arm of {R3} Ω, and from the second "
              "junction to the negative terminal an arm of {R4} Ω. A galvanometer of resistance {Rg} Ω is joined between the two junctions. The cell has an emf "
              "of {E} V and negligible internal resistance, the wires and the contacts have no resistance, and the currents are steady.",
              "What is the current through the galvanometer?", "current through the galvanometer", "mA",
              "A separate bridge B in another laboratory carries a galvanometer current of {v} {u}, but it is unrelated to this bridge.",
              "A reference bridge B carries a galvanometer current of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the bridge.", "W", equivalent="A"),
        ("Rg", 1.5), _solve_bridge_galvanometer_current, 6,
        "a nodal analysis of the two junction potentials as a linear system with the galvanometer in place, instead of the equivalent source seen by the galvanometer",
        solver_rel_tol=1e-9,
        instances=({"E": 6.0, "R1": 100.0, "R2": 150.0, "R3": 120.0, "R4": 130.0, "Rg": 50.0},
                   {"E": 4.5, "R1": 200.0, "R2": 300.0, "R3": 250.0, "R4": 330.0, "Rg": 100.0},
                   {"E": 9.0, "R1": 80.0, "R2": 120.0, "R3": 100.0, "R4": 110.0, "Rg": 30.0},
                   {"E": 3.0, "R1": 470.0, "R2": 560.0, "R3": 330.0, "R4": 300.0, "Rg": 150.0}))


def s398_voltmeter_reading_across_a_divider_resistor() -> Structure:
    return Structure(
        "S398", "Reading of a voltmeter of finite resistance connected across one resistor of a divider", "circuits",
        "loaded_voltage_divider_meter_reading",
        (_in("E", "voltage", "V", "emf of the cell", 12.0, (3.0, 24.0)),
         _in("R1", "resistance", "kΩ", "resistance of the resistor in series with the cell", 10.0, (2.0, 50.0)),
         _in("R2", "resistance", "kΩ", "resistance of the resistor that the voltmeter is connected across", 15.0, (2.0, 50.0)),
         _in("Rv", "resistance", "kΩ", "resistance of the voltmeter", 10.0, (5.0, 100.0)),
         _co("Rp", "resistance", "kΩ", "resistance of the resistor and the voltmeter in parallel", "R2*Rv/(R2 + Rv)"),
         _co("Ic", "current", "mA", "current from the cell", "E/(R1 + Rp)"),
         _co("Vr", "voltage", "V", "reading of the voltmeter", "Ic*Rp")),
        "Vr",
        (Assumption("A-cell", "The cell is an ideal source of negligible internal resistance and the wires and contacts have no resistance.", "modelling", ("E",)),
         Assumption("A-meter", "The voltmeter is a pure resistance of the stated value and its scale, with any resistor joined in series with it, shows the potential difference across the second resistor; the current is steady.",
                    "boundary_condition", ("Rv", "R2"))),
        _spec("A cell of emf {E} V and negligible internal resistance is joined in series with a resistor of resistance {R1} kΩ and a second resistor of resistance "
              "{R2} kΩ. A voltmeter of resistance {Rv} kΩ is connected across the second resistor. The wires and the contacts have no resistance, the current is steady, "
              "and the scale of the voltmeter, with any resistor joined in series with the meter, shows the potential difference across the second resistor.",
              "What does the voltmeter read?", "reading of the voltmeter", "V",
              "A separate battery B in another laboratory has a terminal voltage of {v} {u}, but it is unrelated to this circuit.",
              "A reference cell B has a terminal voltage of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the circuit.", "W", equivalent="mV"),
        ("R2", 1.5), _solve_loaded_divider_reading, 4,
        "one nodal equation for the potential of the junction, with the currents through the two resistors and the meter summed, instead of the parallel combination and the series current",
        solver_rel_tol=1e-9,
        instances=({"E": 12.0, "R1": 10.0, "R2": 15.0, "Rv": 10.0}, {"E": 9.0, "R1": 20.0, "R2": 30.0, "Rv": 60.0},
                   {"E": 24.0, "R1": 5.0, "R2": 8.2, "Rv": 15.0}, {"E": 5.0, "R1": 33.0, "R2": 47.0, "Rv": 100.0}))


def s399_power_of_a_nichrome_heating_coil() -> Structure:
    return Structure(
        "S399", "Power of a nichrome heating coil at its working temperature", "circuits", "resistance_wire_hot_resistance_power",
        (_in("V", "voltage", "V", "voltage of the direct supply across the coil", 230.0, (100.0, 250.0)),
         _in("r", "resistance", "Ω", "resistance of a one metre length of the wire at the reference temperature", 8.7, (2.0, 20.0)),
         _in("l0", "length", "m", "reference length over which the resistance of the wire is quoted, a stated constant", 1.0, (0.5, 2.0), provenance="assumed"),
         _in("L", "length", "m", "length of the wire in the coil", 6.0, (2.0, 15.0)),
         _in("Top", "temperature", "K", "temperature of the wire in steady operation", 900.0, (600.0, 1100.0)),
         _in("T0", "temperature", "K", "reference temperature, a stated constant", 293.0, (290.0, 296.0), provenance="assumed"),
         _in("alpha", "temperature_coefficient", "1/K", "temperature coefficient of resistance of the wire, a stated constant", 0.0004, (0.0002, 0.0006),
             provenance="assumed"),
         _co("Rc", "resistance", "Ω", "resistance of the whole wire at the reference temperature", "r*L/l0"),
         _co("Rh", "resistance", "Ω", "resistance of the whole wire at its working temperature", "Rc*(1 + alpha*(Top - T0))"),
         _co("I", "current", "A", "current in the coil", "V/Rh"),
         _co("P", "power", "W", "power dissipated in the coil", "V*I")),
        "P",
        (Assumption("A-linear", "The resistance of the wire is linear in the temperature with the stated coefficient between the reference temperature and the working "
                                "temperature; the length and the cross-section do not change with temperature.", "modelling", ("r", "l0", "alpha", "T0")),
         Assumption("A-steady", "The supply is a direct voltage of negligible internal resistance, the leads have no resistance, the whole wire is at one uniform temperature, "
                                "and it has reached steady operation.", "boundary_condition", ("V", "L", "Top"))),
        _spec("A heating coil is wound from {L} m of nichrome wire of one uniform cross-section. A {l0} m length of the wire has a resistance of {r} Ω at the reference "
              "temperature of {T0} K, and the resistance of the wire is linear in the temperature with a temperature coefficient of {alpha} per kelvin. The coil is "
              "connected across a direct supply of {V} V and negligible internal resistance through leads of no resistance, and in steady operation the whole wire "
              "is kept at one uniform temperature of {Top} K.",
              "What power does the coil dissipate in steady operation?", "power dissipated in the coil", "W",
              "A separate kettle B in another laboratory has a power of {v} {u}, but it is unrelated to this coil.",
              "A reference heater B dissipates {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the heating.", "m", equivalent="kW"),
        ("L", 1.5), _solve_heater_power, 7,
        "the current density from the field in the wire and the resistivity at the working temperature, with the power as voltage times the total current, instead of the "
        "resistance of the whole wire and V squared over it",
        solver_rel_tol=1e-9,
        instances=({"V": 230.0, "r": 8.7, "l0": 1.0, "L": 6.0, "Top": 900.0, "T0": 293.0, "alpha": 0.0004},
                   {"V": 120.0, "r": 6.5, "l0": 1.0, "L": 4.0, "Top": 800.0, "T0": 293.0, "alpha": 0.0003},
                   {"V": 240.0, "r": 12.0, "l0": 1.0, "L": 9.0, "Top": 1000.0, "T0": 295.0, "alpha": 0.0005},
                   {"V": 110.0, "r": 5.2, "l0": 1.0, "L": 3.0, "Top": 700.0, "T0": 293.0, "alpha": 0.0004}),
        )


def s400_power_drawn_by_a_zener_regulator() -> Structure:
    return Structure(
        "S400", "Power taken from the source by a Zener diode in breakdown behind a series resistor", "circuits", "zener_in_breakdown_source_power",
        (_in("Vs", "voltage", "V", "emf of the source", 12.0, (12.0, 30.0)),
         _in("Vz", "voltage", "V", "breakdown voltage of the Zener diode", 5.1, (3.0, 10.0)),
         _in("Rs", "resistance", "Ω", "resistance of the series resistor", 220.0, (20.0, 1000.0)),
         _co("dV", "voltage", "V", "potential difference across the series resistor", "Vs - Vz"),
         _co("I", "current", "mA", "current from the source", "dV/Rs"),
         _co("P", "power", "W", "power taken from the source", "Vs*I")),
        "P",
        (Assumption("A-zener", "The diode is in breakdown and holds exactly the breakdown voltage across its terminals whatever the current through it; its leakage and "
                               "its slope resistance are neglected.", "modelling", ("Vz",)),
         Assumption("A-source", "The source is an ideal direct source of negligible internal resistance, the wires have no resistance, and the current is steady.",
                    "boundary_condition", ("Vs", "Rs"))),
        _spec("A Zener diode, connected in reverse, and a resistor of resistance {Rs} Ω are joined in series across a direct source of emf {Vs} V and negligible internal "
              "resistance. The diode is in breakdown, where it holds a voltage of {Vz} V across its terminals whatever the current through it; its leakage and its slope "
              "resistance are neglected. The wires have no resistance and the current is steady.",
              "What power does the source supply?", "power supplied by the source", "W",
              "A separate battery B in another laboratory supplies {v} {u}, but it is unrelated to this circuit.",
              "A reference source B supplies {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("Rs", 1.5), _solve_zener_source_power, 3,
        "the power balance of the loop, whose non-zero root gives the current, instead of the potential difference across the resistor over its resistance",
        solver_rel_tol=1e-9,
        instances=({"Vs": 12.0, "Vz": 5.1, "Rs": 220.0}, {"Vs": 15.0, "Vz": 6.8, "Rs": 330.0}, {"Vs": 14.0, "Vz": 3.3, "Rs": 100.0},
                   {"Vs": 24.0, "Vz": 9.1, "Rs": 470.0}))


ALL = (s391_ringdown_of_an_underdamped_circuit, s392_in_phase_frequency_of_a_coil_with_a_capacitor, s393_two_unlike_cells_in_parallel,
       s394_heat_when_a_charged_capacitor_is_joined_to_an_empty_one, s395_primary_current_of_a_transformer_with_a_heater,
       s396_power_in_a_series_rc_circuit, s397_unbalanced_wheatstone_bridge, s398_voltmeter_reading_across_a_divider_resistor,
       s399_power_of_a_nichrome_heating_coil, s400_power_drawn_by_a_zener_regulator)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S391": "upper-university", "S392": "upper-university", "S393": "upper-university", "S394": "upper-university", "S395": "introductory",
    "S396": "introductory", "S397": "upper-university", "S398": "introductory", "S399": "introductory", "S400": "introductory",
}

# --- gold solution plans ----------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S391": _plan(
        "S391",
        "The resistor is the only loss, so the energy of the circuit decays and the amplitude of the oscillation falls exponentially. Find the time in which the "
        "amplitude falls by the factor e, the natural logarithm of the ratio of the two amplitudes, and then the time between the two moments.",
        {"tau": ("Decay time of the amplitude, tau = 2L/R", "In an underdamped series circuit the amplitude of the current is multiplied by exp(-R t/(2L)); the amplitude falls by the factor e in the time 2L/R."),
         "n": ("Number of e-foldings, n = ln(1/f)", "The amplitude falls to the fraction f when exp(-t/tau) = f, that is when t/tau = ln(1/f)."),
         "t": ("Time between the moments, t = tau n", "The time is the decay time multiplied by the number of e-foldings.")},
        "The time is proportional to the inductance and inversely proportional to the resistance; a larger resistance damps the oscillation faster and shortens it, and the "
        "capacitance, which sets the frequency of the oscillation, does not enter."),
    "S392": _plan(
        "S392",
        "The supply current is in phase with the voltage when the reactive parts of the currents in the two branches cancel. Write that condition for the admittances, "
        "solve it for the angular frequency, and convert to hertz.",
        {"w2": ("Square of the lossless resonance, w0^2 = 1/(LC)", "Without the winding resistance the inductive and capacitive reactances would cancel at w0 = 1/sqrt(LC)."),
         "g2": ("Correction from the winding resistance, (R/L)^2", "The reactive current of the coil is wL/(R^2 + w^2 L^2) times the voltage; setting it equal to wC gives R^2 + w^2 L^2 = L/C."),
         "w": ("Angular frequency, w = sqrt(1/(LC) - (R/L)^2)", "Solving R^2 + w^2 L^2 = L/C for w, the zero of the imaginary part of the admittance."),
         "f": ("Frequency from the angular frequency, f = w/(2 pi)", "The angular frequency in radians per second is 2 pi times the frequency in hertz.")},
        "With no winding resistance the answer reduces to the resonance frequency 1/(2 pi sqrt(LC)), and a larger winding resistance lowers it; the result is real because the winding "
        "resistance is smaller than sqrt(L/C)."),
    "S393": _plan(
        "S393",
        "The pair of cells in parallel acts on the load like one source. Find the emf and the internal resistance of that source, and then the current in the load.",
        {"Eth": ("Equivalent emf, E = (E1 r2 + E2 r1)/(r1 + r2)", "Each cell contributes in proportion to the conductance of the other; the emf of the pair is the open-circuit voltage of the parallel combination."),
         "rth": ("Equivalent internal resistance, r = r1 r2/(r1 + r2)", "The internal resistances of the two cells are in parallel as seen from the load."),
         "I": ("Ohm's law for the whole circuit, I = E/(r + R)", "The load and the equivalent internal resistance are in series with the equivalent emf.")},
        "The equivalent emf lies between the two emfs, the equivalent resistance is smaller than either internal resistance, and for a load much larger than both internal resistances the "
        "current is close to the equivalent emf over the load."),
    "S394": _plan(
        "S394",
        "The charge cannot leave the pair of capacitors, so it is shared until their voltages are equal, whatever the resistance. Find the charge, the common voltage, and the energy that the pair stores at that voltage.",
        {"Q1": ("Charge on the first capacitor, Q = C1 V0", "The first capacitor was charged to the emf of the battery before it was disconnected."),
         "Vf": ("Charge conservation, V = Q/(C1 + C2)", "The charge is shared between the two capacitors, which end at one voltage."),
         "Ef": ("Stored energy after, E = (C1 + C2) V^2/2", "The two capacitors in parallel hold energy at the common voltage.")},
        "The stored energy is smaller than the energy first stored in the first capacitor, C1 V0^2/2, by the heat C1 C2 V0^2/(2 (C1 + C2)), which is independent of the resistance."),
    "S395": _plan(
        "S395",
        "The heater on the secondary side loads the primary as if it were a resistance divided by the square of the turns ratio. Find the turns ratio, that reflected "
        "resistance, and then the primary current.",
        {"k": ("Turns ratio of an ideal transformer, k = N2/N1", "The voltages of an ideal transformer are in the ratio of the numbers of turns."),
         "Rp": ("Resistance seen from the primary, R/k^2", "The power in and out are equal, V1 I1 = V2^2/R, with V2 = k V1, so V1/I1 = R/k^2."),
         "I1": ("Ohm's law on the primary side, I1 = V1/Rp", "The supply drives the reflected resistance.")},
        "The secondary voltage is a small fraction of the supply voltage, so the primary current is much smaller than the current in the heater, by the same ratio k."),
    "S396": _plan(
        "S396",
        "In the series circuit the capacitor adds a reactance at right angles to the resistance. Find the reactance, the impedance, the rms current, and then the mean power "
        "in the resistor, which is the only part that dissipates energy.",
        {"XC": ("Reactance of the capacitor, X = 1/(2 pi f C)", "The angular frequency is 2 pi f, and the reactance is 1/(w C)."),
         "Z": ("Impedance, Z = sqrt(R^2 + X^2)", "The voltages across the resistor and the capacitor are a quarter of a cycle apart."),
         "I": ("rms current in the circuit, I = V/Z", "The rms current is the rms voltage over the magnitude of the impedance."),
         "P": ("Mean power in the resistor, P = I^2 R", "An ideal capacitor dissipates no power on average; the resistor dissipates I^2 R.")},
        "The mean power is smaller than V^2/R, the value without the capacitor, and approaches it as the reactance of the capacitor becomes small against R."),
    "S397": _plan(
        "S397",
        "The galvanometer sees the rest of the bridge as a single source. Find the potential difference between the junctions with the galvanometer removed, the resistance "
        "between them, and the current that this source drives through the galvanometer.",
        {"dV": ("Open-circuit potential difference, dV = E (R2/(R1 + R2) - R4/(R3 + R4))", "Each side is a voltage divider; the junctions differ by the difference of the two divided voltages."),
         "Rth": ("Resistance between the junctions, R1 R2/(R1 + R2) + R3 R4/(R3 + R4)", "With the cell replaced by a wire the two arms of each side are in parallel, and the two sides are in series."),
         "Ig": ("Current in the galvanometer, I = dV/(Rth + Rg)", "The galvanometer is in series with the equivalent resistance of that source.")},
        "The current vanishes when R1 R4 = R2 R3, the balance condition of the bridge, and is small for the stated arms, which are nearly balanced."),
    "S398": _plan(
        "S398",
        "The voltmeter draws current, so it lowers the resistance across which it is connected. Find the resistance of the resistor and the voltmeter in parallel, the current "
        "from the cell, and the potential difference across the parallel pair, which is the reading.",
        {"Rp": ("Parallel resistance, R2 Rv/(R2 + Rv)", "The resistor and the voltmeter have the same potential difference across them."),
         "Ic": ("Current from the cell, I = E/(R1 + Rp)", "The first resistor is in series with the parallel pair."),
         "Vr": ("Reading of the voltmeter, V = I Rp", "The voltmeter reads the potential difference across the parallel pair of resistances.")},
        "The reading is below the potential difference across the second resistor with no voltmeter and approaches it as the resistance of the voltmeter grows large."),
    "S399": _plan(
        "S399",
        "The resistance of the wire rises with temperature, so the power at the working temperature is less than at the reference temperature. Find the resistance of the "
        "whole wire at the reference temperature, its resistance at the working temperature, the current, and the power.",
        {"Rc": ("Resistance at the reference temperature, R = r L", "The resistance is proportional to the length of the wire."),
         "Rh": ("Hot resistance, R_h = R (1 + alpha (T - T0))", "The resistance is linear in the temperature with the stated coefficient."),
         "I": ("Ohm's law for the coil, I = V/R_h", "The coil is a pure resistance of the hot value across the supply."),
         "P": ("Power dissipated in the coil, P = V I", "The power dissipated in a resistance is the voltage across it times the current through it.")},
        "The power is lower than V^2/R at the reference temperature by the factor 1/(1 + alpha (T - T0)), and a longer wire lowers it in proportion to the resistance."),
    "S400": _plan(
        "S400",
        "In breakdown the diode holds a fixed voltage, so the series resistor carries the rest of the emf. Find that potential difference, the current, and the power that the "
        "source supplies.",
        {"dV": ("Potential difference across the resistor, V_R = Vs - Vz", "The voltages across the resistor and the diode add up to the emf of the source."),
         "I": ("Current from the source, I = V_R/Rs", "Ohm's law for the series resistor gives the current of the loop."),
         "P": ("Power from the source, P = Vs I", "The power supplied by a source is its emf times the current through it.")},
        "The power is the sum of the heat in the series resistor and the power in the diode, Vs I = I^2 Rs + Vz I."),
}
