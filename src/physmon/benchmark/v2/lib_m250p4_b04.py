"""M500 phase 4, batch b04: ten new DECOY-v2 structures S431 to S440 in circuits (the frequency of greatest current in a series tuned circuit, the
power in a lamp on the secondary of an ideal transformer, the width of a series resonance curve, the voltage across the capacitor of a series
circuit at resonance, the heating power of a battery and an alternating source in series, the output of a two-stage RC filter, the power in the
woofer of a second-order crossover, the loss in a line that feeds a load at a lagging power factor through a step-down transformer, the output of
a transformer-fed divider with a Zener limiter, the supply current of a motor with a partial power-factor correction), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b03.py`: a typed graph of input and computed nodes,
an independently coded numeric solver (a root finder on the net reactance; a flux integral and a time average over a period; a root finder on
the half-power condition; a complex nodal analysis; a time average of the instantaneous power; complex phasors for the crossover and for the
supply current), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (ideal components,
steady alternating state, rms or peak values, the frequency, the supply of negligible internal resistance, the unloaded output) is stated in
the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b04.py`. No numeral appears in a context except as an input node.

AC circuits, resonance, filters, transformers and the power factor are the topics. The batch avoids the programs of S264 (the phase angle of a
driven series RLC circuit), S212 (the capacitor that puts a motor current in phase), S392 (the in-phase frequency of a coil in parallel with a
capacitor), S391 (the ring-down of an underdamped circuit), S395 and S47 (the primary current and load power of a transformer), S266 (the winding
loss of a transformer), S396 (the power in a series RC circuit) and S265 (the bridge rectifier).

Units that `dimensions.py` does not list (turns, ohm per kilometre) are registered below, once, before any node is built.

Level: S431, S432, S433 introductory; S434, S435, S439 intermediate (three relations); S436, S437, S438, S440 upper-university.
Relations (computed nodes): S431 2, S432 2, S433 2, S434 3, S435 3, S436 5, S437 6, S438 4, S439 3, S440 6.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import cmath
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    extra = (("turns", dm.DIMLESS, 1.0), ("Ω/km", dm.UNITS["Ω"].dim / dm.UNITS["m"].dim, 1e-3))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_tuned_circuit_frequency(inductance, capacitance):
    # The frequency at which the net reactance of the series pair is zero, from a root finder on w L - 1/(w C).
    reactance = lambda w: w * inductance - 1.0 / (w * capacitance)  # noqa: E731
    omega = brentq(reactance, 1e2, 1e9, xtol=1e-9, rtol=1e-15)
    return float(omega / (2.0 * math.pi))


def _solve_transformer_lamp_power(volts, n1, n2, resistance):
    # Faraday's law for the flux of the core at 50 Hz (a frequency that the solver chooses itself): the primary emf fixes the peak flux, the secondary emf
    # follows from the same flux, and the mean power is the time average of the instantaneous power over a period by a quadrature.
    f = 50.0
    w = 2.0 * math.pi * f
    peak_flux = math.sqrt(2.0) * volts / (w * n1)
    peak_emf = w * n2 * peak_flux
    mean_square, _ = quad(lambda t: (peak_emf * math.sin(w * t)) ** 2 / resistance, 0.0, 1.0 / f, epsabs=0.0, epsrel=1e-13)
    return float(mean_square * f)


def _solve_resonance_width(inductance, resistance):
    # The two half-power frequencies from a root finder on (w L - 1/(w C))^2 = R^2 for a capacitance that the solver chooses itself (1 microfarad); their difference.
    capacitance = 1.0e-6
    w0 = 1.0 / math.sqrt(inductance * capacitance)
    condition = lambda w: (w * inductance - 1.0 / (w * capacitance)) ** 2 - resistance ** 2  # noqa: E731
    lower = brentq(condition, 1e-3 * w0, w0, xtol=1e-9, rtol=1e-15)
    upper = brentq(condition, w0, 1e3 * w0, xtol=1e-9, rtol=1e-15)
    return float((upper - lower) / (2.0 * math.pi))


def _solve_capacitor_voltage_at_resonance(volts, inductance, capacitance, resistance):
    # The frequency of greatest current from a root finder on the net reactance, then the complex impedance gives the current and the capacitor voltage is
    # the current over w C.
    reactance = lambda w: w * inductance - 1.0 / (w * capacitance)  # noqa: E731
    omega = brentq(reactance, 1e2, 1e9, xtol=1e-9, rtol=1e-15)
    impedance = complex(resistance, reactance(omega))
    current = volts / abs(impedance)
    return float(current / (omega * capacitance))


def _solve_battery_and_source_power(battery, source, resistance):
    # The time average of the instantaneous power (battery emf plus the sinusoidal emf)^2 / R over a whole period, with the source at a phase that the solver chooses.
    phase = 0.7
    value, _ = quad(lambda x: (battery + math.sqrt(2.0) * source * math.sin(x + phase)) ** 2 / resistance, 0.0, 2.0 * math.pi, epsabs=0.0, epsrel=1e-13)
    return float(value / (2.0 * math.pi))


def _solve_two_stage_filter(vin, f, r1, r2, c1, c2):
    # Complex nodal analysis of the two junctions as a 2 x 2 linear system; the output voltage is the modulus of the second node voltage.
    w = 2.0 * math.pi * f
    matrix = np.array([[1.0 / r1 + 1j * w * c1 + 1.0 / r2, -1.0 / r2], [-1.0 / r2, 1.0 / r2 + 1j * w * c2]], dtype=complex)
    rhs = np.array([vin / r1, 0.0], dtype=complex)
    return float(abs(np.linalg.solve(matrix, rhs)[1]))


def _solve_crossover_power(va, f, inductance, capacitance, resistance):
    # Complex impedances: the inductor in series with the parallel pair of the woofer and the capacitor; the voltage divider gives the woofer voltage and the
    # mean power is the squared modulus over the resistance.
    w = 2.0 * math.pi * f
    parallel = 1.0 / (1.0 / resistance + 1j * w * capacitance)
    woofer = va * parallel / (1j * w * inductance + parallel)
    return float(abs(woofer) ** 2 / resistance)


def _solve_line_loss(power, volts, pf, ratio, per_length, length):
    # The complex power S = P (1 + j tan phi) fixes the load current; the line current follows from the turns ratio, and the loss is the time average of the
    # instantaneous power i^2 R_line over a 50 Hz period (a frequency that the solver chooses itself) by a quadrature.
    apparent = power / pf
    load_current = apparent / volts
    line_current = load_current / ratio
    f = 50.0
    w = 2.0 * math.pi * f
    mean_square, _ = quad(lambda t: (math.sqrt(2.0) * line_current * math.sin(w * t)) ** 2 * per_length * length, 0.0, 1.0 / f, epsabs=0.0, epsrel=1e-13)
    return float(mean_square * f)


def _solve_limiter_output(v1, n1, n2, r1, r2):
    # The largest instantaneous voltage across the output resistor, found by a bounded scalar search for the maximum of the waveform over a half period (the Zener pair
    # does not conduct, so the output is the divider fraction of the secondary voltage at every instant).
    amplitude = math.sqrt(2.0) * v1 * n2 / n1 * r2 / (r1 + r2)
    result = minimize_scalar(lambda x: -amplitude * math.sin(x), bounds=(0.0, math.pi), method="bounded", options={"xatol": 1e-12})
    return float(-result.fun)


def _solve_corrected_supply_current(power, pf, volts, f, capacitance):
    # Phasors: the motor draws (P / (V pf)) at the phase angle acos(pf) lagging, the capacitor bank draws j w C V leading, and the supply current is the modulus
    # of their sum.
    w = 2.0 * math.pi * f
    motor = power / (volts * pf) * cmath.exp(-1j * math.acos(pf))
    bank = 1j * w * capacitance * volts
    return float(abs(motor + bank))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s431_tuned_circuit_frequency() -> Structure:
    return Structure(
        "S431", "Frequency of greatest current in a coil and a tuning capacitor in series", "circuits",
        "series_lc_loop_greatest_current_frequency_tuning_capacitor_trimmed",
        (_in("L", "inductance", "mH", "inductance of the coil", 20.0, (5.0, 80.0)),
         _in("C", "capacitance", "nF", "capacitance of the tuning capacitor when today's session begins", 470.0, (100.0, 1500.0)),
         _co("w0", "angular_frequency", "rad/s", "angular frequency at which the reactance of the coil cancels that of the capacitor", "1/sqrt(L*C)"),
         _co("f0", "frequency", "Hz", "frequency at which the amplitude of the current is greatest", "w0/(2*pi)")),
        "f0",
        (Assumption("A-ideal", "The coil and the capacitor are ideal lumped elements, the wires have no resistance, the resistor has the same resistance at every "
                               "frequency, and the source is ideal with a fixed amplitude.", "modelling", ("L", "C")),
         Assumption("A-peak", "The amplitude of the current in the loop is the source amplitude over the impedance of the loop, which is least where the net "
                              "reactance is zero, whatever the resistance of the resistor.", "boundary_condition", ("L", "C"))),
        _spec("A coil of inductance {L} mH, a tuning capacitor and a resistor whose resistance does not depend on the frequency are joined in series across an "
              "ideal sinusoidal source of fixed amplitude whose frequency can be varied. When today's session begins, the tuning capacitor has a capacitance of {C} nF. "
              "The coil and the capacitor are ideal, and the wires have no resistance. The source is a pure sine wave at each frequency, and at each frequency the loop is in its "
              "steady alternating state, after all transients have died away. As the frequency is varied the amplitude of the current in the loop passes through "
              "one greatest value.",
              "At what frequency of the source is the amplitude of the current greatest, counting every capacitor in the loop?",
              "frequency at which the amplitude of the current is greatest", "Hz",
              "A separate circuit B in another laboratory resonates at {v} {u}, but it is unrelated to this circuit.",
              "A reference circuit B resonates at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tuning.", "W", equivalent="kHz"),
        ("C", 1.3), _solve_tuned_circuit_frequency, 2,
        "a root finder on the net reactance of the coil and the capacitor in series, instead of the closed form 1/(2 pi sqrt(L C))",
        solver_rel_tol=1e-9,
        instances=({"L": 20.0, "C": 470.0}, {"L": 33.0, "C": 330.0}, {"L": 15.0, "C": 680.0}, {"L": 25.0, "C": 220.0}))


def s432_lamp_on_a_transformer_secondary() -> Structure:
    return Structure(
        "S432", "Mean power in a lamp on the secondary winding of an ideal transformer", "circuits",
        "ideal_transformer_turns_ratio_secondary_voltage_lamp_power_secondary_wound_further",
        (_in("V1", "voltage", "V", "rms voltage across the primary winding", 230.0, (100.0, 250.0)),
         _in("N1", "count", "turns", "number of turns of the primary winding", 1200.0, (500.0, 3000.0)),
         _in("N2", "count", "turns", "number of turns of the secondary winding when today's session begins", 60.0, (20.0, 200.0)),
         _in("RL", "resistance", "Ω", "resistance of the lamp", 4.0, (1.0, 20.0)),
         _co("V2", "voltage", "V", "rms voltage across the whole secondary winding", "V1*N2/N1"),
         _co("P", "power", "W", "mean power in the lamp", "V2**2/RL")),
        "P",
        (Assumption("A-ideal", "The transformer is ideal: no winding resistance, no flux leakage, no core loss and no magnetising current, so that the voltage "
                               "of each turn is the same for both windings.", "modelling", ("N1", "N2")),
         Assumption("A-lamp", "The supply is sinusoidal with negligible internal resistance, the lamp is a pure resistance, all voltages are rms values and the lamp "
                              "works steadily.", "boundary_condition", ("V1", "RL"))),
        _spec("A lamp of resistance {RL} Ω burns from a transformer wound on a closed iron core. The primary coil has {N1} turns and is joined to a sinusoidal alternating "
              "source of rms voltage {V1} V that keeps this voltage whatever current it delivers. When today's session begins, the secondary coil has {N2} turns, and the lamp "
              "is joined across the whole of it. Treat the transformer as ideal: the coils have no resistance, all the flux links both coils, and the "
              "core dissipates no power and needs no magnetising current. The lamp is a plain resistor, all voltages are rms values, and the lamp burns steadily.",
              "What is the mean power in the lamp?", "mean power in the lamp", "W",
              "A separate motor B in another laboratory takes {v} {u}, but it is unrelated to this transformer.",
              "A reference lamp B takes {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("N2", 1.3), _solve_transformer_lamp_power, 4,
        "the peak flux of the core from the primary emf at a frequency chosen by the solver, the secondary emf from that flux, and a time average of the "
        "instantaneous power over one period, instead of the voltage ratio and V2 squared over R",
        solver_rel_tol=1e-9,
        instances=({"V1": 230.0, "N1": 1200.0, "N2": 60.0, "RL": 4.0}, {"V1": 120.0, "N1": 600.0, "N2": 48.0, "RL": 3.0},
                   {"V1": 240.0, "N1": 2000.0, "N2": 100.0, "RL": 8.0}, {"V1": 110.0, "N1": 880.0, "N2": 60.0, "RL": 2.5}))


def s433_width_of_a_series_resonance() -> Structure:
    return Structure(
        "S433", "Width of the resonance curve of a coil, a resistor and a capacitor in series", "circuits",
        "series_rlc_half_power_width_in_frequency_resistor_added",
        (_in("L", "inductance", "mH", "inductance of the coil", 40.0, (10.0, 100.0)),
         _in("R", "resistance", "Ω", "resistance of the resistor when today's session begins", 25.0, (5.0, 80.0)),
         _co("dw", "angular_frequency", "rad/s", "width of the resonance curve in angular frequency", "R/L"),
         _co("df", "frequency", "Hz", "width of the resonance curve in frequency", "dw/(2*pi)")),
        "df",
        (Assumption("A-ideal", "The coil and the capacitor are ideal, the wires have no resistance, the resistance of the resistor does not depend on the "
                               "frequency, and the source is ideal with a fixed amplitude.", "modelling", ("L", "R")),
         Assumption("A-width", "The width is the difference of the two frequencies at which the amplitude of the current is the peak value over the square root of two.",
                    "boundary_condition", ("L", "R"))),
        _spec("A coil of inductance {L} mH, a resistor and a capacitor of fixed capacitance are joined in series across an ideal sinusoidal source of fixed "
              "amplitude whose frequency can be varied. When today's session begins, the resistor has a resistance of {R} Ω. The coil and the capacitor are ideal, the wires have no resistance, and "
              "the resistance of the resistor does not depend on the frequency. The source is a pure sine wave at each frequency, and at each frequency the loop is in its steady "
              "alternating state, after all transients have died away. As the frequency is varied the amplitude of the current in the loop has one "
              "peak, and there is one frequency below the peak and one above it at which the amplitude is the peak value divided by the square root of two.",
              "What is the difference between those two frequencies, counting every resistor in the loop?",
              "difference between the two frequencies at which the amplitude of the current is the peak value over the square root of two", "Hz",
              "A separate filter B in another laboratory has a width of {v} {u}, but it is unrelated to this circuit.",
              "A reference filter B has a width of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tuning.", "W", equivalent="kHz"),
        ("R", 1.3), _solve_resonance_width, 2,
        "a root finder on the half-power condition for a capacitance chosen by the solver, giving the two frequencies whose difference is the width, instead of the "
        "closed form R/(2 pi L)",
        solver_rel_tol=1e-8,
        instances=({"L": 40.0, "R": 25.0}, {"L": 25.0, "R": 12.0}, {"L": 60.0, "R": 35.0}, {"L": 18.0, "R": 40.0}))


def s434_capacitor_voltage_at_resonance() -> Structure:
    return Structure(
        "S434", "Voltage across the capacitor of a coil, a capacitor and a resistor in series at the frequency of greatest current", "circuits",
        "series_rlc_capacitor_voltage_at_current_resonance_resistor_added",
        (_in("V", "voltage", "V", "rms voltage of the source", 1.5, (0.5, 5.0)),
         _in("L", "inductance", "mH", "inductance of the coil", 20.0, (5.0, 80.0)),
         _in("C", "capacitance", "nF", "capacitance of the capacitor", 100.0, (30.0, 500.0)),
         _in("R", "resistance", "Ω", "resistance of the resistor when today's session begins", 20.0, (5.0, 60.0)),
         _co("w0", "angular_frequency", "rad/s", "angular frequency at which the current is greatest", "1/sqrt(L*C)"),
         _co("I", "current", "mA", "rms current in the loop at that frequency", "V/R"),
         _co("Vc", "voltage", "V", "rms voltage across the capacitor", "I/(w0*C)")),
        "Vc",
        (Assumption("A-ideal", "The coil and the capacitor are ideal, the wires have no resistance, the resistance of the resistor does not depend on the frequency, the "
                               "source is ideal and the dielectric of the capacitor does not break down.", "modelling", ("L", "C", "R")),
         Assumption("A-resonance", "At the frequency of greatest current the net reactance is zero, so the impedance of the loop is the resistance of its resistors and the "
                                   "current is the source voltage over that resistance.", "boundary_condition", ("V", "R"))),
        _spec("A coil of inductance {L} mH, a capacitor of capacitance {C} nF and a resistor are joined in series across an ideal sinusoidal source of rms voltage "
              "{V} V. When today's session begins, the resistor has a resistance of {R} Ω. The frequency of the source is adjusted to the frequency at which the "
              "current in the loop is greatest. The coil and the capacitor are ideal, the wires have no resistance, the resistance of the resistor does not "
              "depend on the frequency, and the dielectric of the capacitor does not break down. The readings are steady-state values, taken after all transients have died away, "
              "so that no charge on the capacitor and no current in the coil left over from any earlier time matters.",
              "What is the rms voltage across the capacitor?", "rms voltage across the capacitor", "V",
              "A separate cell B in another laboratory gives {v} {u}, but it is unrelated to this circuit.",
              "A reference capacitor B stands at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tuning.", "W", equivalent="mV"),
        ("R", 1.3), _solve_capacitor_voltage_at_resonance, 4,
        "a root finder on the net reactance for the frequency of greatest current, then the complex impedance for the current and the capacitor voltage as the current "
        "over w C, instead of the closed form V sqrt(L/C)/R",
        solver_rel_tol=1e-8,
        instances=({"V": 1.5, "L": 20.0, "C": 100.0, "R": 20.0}, {"V": 1.2, "L": 33.0, "C": 220.0, "R": 15.0},
                   {"V": 2.0, "L": 10.0, "C": 47.0, "R": 30.0}, {"V": 0.8, "L": 47.0, "C": 150.0, "R": 12.0}))


def s435_battery_and_alternating_source_heating() -> Structure:
    return Structure(
        "S435", "Mean power in a heater fed by a battery and an alternating source in series", "circuits",
        "dc_plus_sinusoidal_rms_heating_power_cell_added_in_series",
        (_in("Vd", "voltage", "V", "emf of the battery when today's session begins", 6.0, (2.0, 24.0)),
         _in("Va", "voltage", "V", "rms voltage of the sinusoidal source", 4.0, (1.0, 20.0)),
         _in("Rh", "resistance", "Ω", "resistance of the heater", 5.0, (2.0, 30.0)),
         _co("I0", "current", "A", "steady current from the battery", "Vd/Rh"),
         _co("Ia", "current", "A", "rms current from the sinusoidal source", "Va/Rh"),
         _co("P", "power", "W", "mean power in the heater over a whole number of cycles", "(I0**2 + Ia**2)*Rh")),
        "P",
        (Assumption("A-ideal", "The battery and the sinusoidal source are ideal and have no internal resistance, the wires have no resistance and the heater is a pure "
                               "resistance whose value does not change with temperature.", "modelling", ("Vd", "Va", "Rh")),
         Assumption("A-cycles", "The mean is taken over a whole number of complete cycles of the source, so that the mean of the product of the steady and the "
                                "sinusoidal parts is zero.", "boundary_condition", ("Va",))),
        _spec("A heater of resistance {Rh} Ω is connected across a battery in series with an ideal sinusoidal source of rms voltage {Va} V. When today's "
              "session begins, the battery has an emf of {Vd} V. The battery and the source are ideal and have no internal resistance, the wires have no resistance, the heater is a "
              "pure resistance whose value does not change with temperature, and all alternating voltages are rms values. The power is averaged over a whole "
              "number of complete cycles of the source.",
              "What is the mean power in the heater?", "mean power in the heater", "W",
              "A separate lamp B in another laboratory takes {v} {u}, but it is unrelated to this heater.",
              "A reference heater B takes {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("Vd", 1.3), _solve_battery_and_source_power, 3,
        "a time average of the instantaneous power over one period with the source at a phase chosen by the solver, instead of the sum of the squares of the steady and "
        "the rms currents times the resistance",
        solver_rel_tol=1e-9,
        instances=({"Vd": 6.0, "Va": 4.0, "Rh": 5.0}, {"Vd": 12.0, "Va": 6.0, "Rh": 8.0}, {"Vd": 3.0, "Va": 9.0, "Rh": 6.0}, {"Vd": 9.0, "Va": 5.0, "Rh": 10.0}))


def s436_two_stage_rc_filter() -> Structure:
    return Structure(
        "S436", "Output voltage of an unloaded two-stage RC low-pass filter", "circuits",
        "two_stage_rc_ladder_unloaded_output_voltage_second_resistor_added",
        (_in("Vin", "voltage", "V", "rms voltage of the source", 5.0, (1.0, 20.0)),
         _in("f", "frequency", "Hz", "frequency of the source", 1000.0, (200.0, 5000.0)),
         _in("R1", "resistance", "kΩ", "resistance of the first resistor", 10.0, (2.0, 50.0)),
         _in("R2", "resistance", "kΩ", "resistance of the second resistor when today's session begins", 10.0, (2.0, 50.0)),
         _in("C1", "capacitance", "nF", "capacitance of the first capacitor", 10.0, (2.0, 100.0)),
         _in("C2", "capacitance", "nF", "capacitance of the second capacitor", 10.0, (2.0, 100.0)),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the source", "2*pi*f"),
         _co("a", "ratio", "1", "real part of the reciprocal of the voltage ratio of the filter", "1 - w**2*R1*R2*C1*C2"),
         _co("b", "ratio", "1", "imaginary part of the reciprocal of the voltage ratio of the filter", "w*(R1*C1 + R1*C2 + R2*C2)"),
         _co("H", "ratio", "1", "magnitude of the voltage ratio of the filter", "1/sqrt(a**2 + b**2)"),
         _co("Vout", "voltage", "V", "rms voltage at the output", "H*Vin")),
        "Vout",
        (Assumption("A-ideal", "The source is ideal with negligible internal resistance, the resistors and the capacitors are ideal, the wires have no resistance and the "
                               "output is unloaded, so that no current leaves the second capacitor.", "modelling", ("R1", "R2", "C1", "C2")),
         Assumption("A-steady", "The filter is in its steady alternating state and the voltages are rms values.", "boundary_condition", ("Vin", "f"))),
        _spec("A two-stage RC low-pass filter is made as follows. A first resistor of resistance {R1} kΩ joins the source to a junction, and a first capacitor of "
              "capacitance {C1} nF joins that junction to the earth line. A second resistor joins the junction to the output, and a second capacitor of capacitance {C2} nF "
              "joins the output to the earth line. When today's session begins, the second resistor has a resistance of {R2} kΩ. The source is ideal, has negligible internal "
              "resistance and an rms voltage of {Vin} V at a frequency of {f} Hz, and it is sinusoidal: a pure sine wave at that frequency. The resistors and the capacitors are ideal, the wires have no resistance, nothing is "
              "connected to the output, and the filter is in its steady alternating state.",
              "What is the rms voltage at the output?", "rms voltage at the output", "V",
              "A separate amplifier B in another laboratory gives {v} {u}, but it is unrelated to this filter.",
              "A reference filter B gives {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the filter.", "W", equivalent="mV"),
        ("R2", 1.3), _solve_two_stage_filter, 6,
        "a complex nodal analysis of the two junctions of the ladder as a 2 x 2 linear system, instead of the closed form for the magnitude of the voltage ratio",
        solver_rel_tol=1e-9,
        instances=({"Vin": 5.0, "f": 1000.0, "R1": 10.0, "R2": 10.0, "C1": 10.0, "C2": 10.0},
                   {"Vin": 3.0, "f": 500.0, "R1": 4.7, "R2": 6.8, "C1": 22.0, "C2": 10.0},
                   {"Vin": 8.0, "f": 2000.0, "R1": 22.0, "R2": 15.0, "C1": 4.7, "C2": 6.8},
                   {"Vin": 2.0, "f": 800.0, "R1": 12.0, "R2": 8.2, "C1": 15.0, "C2": 33.0}))


def s437_woofer_power_through_a_crossover() -> Structure:
    return Structure(
        "S437", "Mean power in a woofer fed through an inductor with a capacitor across the woofer", "circuits",
        "second_order_lowpass_crossover_woofer_power_capacitor_added_in_parallel",
        (_in("Va", "voltage", "V", "rms voltage of the amplifier output", 8.0, (2.0, 20.0)),
         _in("f", "frequency", "Hz", "frequency of the signal", 2000.0, (100.0, 4000.0)),
         _in("L", "inductance", "mH", "inductance of the inductor", 1.8, (0.5, 5.0)),
         _in("C", "capacitance", "μF", "capacitance of the capacitor across the woofer when today's session begins", 14.0, (3.0, 40.0)),
         _in("Rw", "resistance", "Ω", "resistance of the woofer", 8.0, (4.0, 16.0)),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the signal", "2*pi*f"),
         _co("a", "ratio", "1", "real part of the reciprocal of the voltage ratio of the crossover", "1 - w**2*L*C"),
         _co("b", "ratio", "1", "imaginary part of the reciprocal of the voltage ratio of the crossover", "w*L/Rw"),
         _co("H", "ratio", "1", "magnitude of the voltage ratio of the crossover", "1/sqrt(a**2 + b**2)"),
         _co("Vo", "voltage", "V", "rms voltage across the woofer", "H*Va"),
         _co("P", "power", "W", "mean power in the woofer", "Vo**2/Rw")),
        "P",
        (Assumption("A-ideal", "The amplifier output is an ideal source of negligible internal resistance, the inductor and the capacitor are ideal, the wires have no "
                               "resistance, and the woofer is a pure resistance that does not depend on the frequency.", "modelling", ("L", "C", "Rw")),
         Assumption("A-steady", "The circuit is in its steady alternating state and the voltages are rms values.", "boundary_condition", ("Va", "f"))),
        _spec("The output of an amplifier drives a woofer through a crossover. The inductor of the crossover has an inductance of {L} mH and is in series with the "
              "woofer, and a capacitor is joined across the woofer. When today's session begins, that capacitor has a capacitance of {C} μF. The woofer is a pure resistance "
              "of {Rw} Ω whatever the frequency. The amplifier output is an ideal source of negligible internal resistance with an rms voltage of {Va} V at a frequency of "
              "{f} Hz, and it is sinusoidal: a pure sine wave at that frequency. The inductor and the capacitor are ideal, the wires have no resistance, and the circuit is in its steady alternating state.",
              "What is the mean power in the woofer?", "mean power in the woofer", "W",
              "A separate speaker B in another laboratory takes {v} {u}, but it is unrelated to this woofer.",
              "A reference speaker B takes {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the circuit.", "m", equivalent="mW"),
        ("C", 1.3), _solve_crossover_power, 5,
        "complex impedances of the inductor and of the parallel pair of woofer and capacitor with the voltage divider, instead of the closed form for the magnitude of "
        "the voltage ratio",
        solver_rel_tol=1e-9,
        instances=({"Va": 8.0, "f": 2000.0, "L": 1.8, "C": 14.0, "Rw": 8.0}, {"Va": 6.0, "f": 1200.0, "L": 2.4, "C": 10.0, "Rw": 6.0},
                   {"Va": 10.0, "f": 3000.0, "L": 1.2, "C": 22.0, "Rw": 4.0}, {"Va": 12.0, "f": 800.0, "L": 3.3, "C": 8.2, "Rw": 12.0}))


def s438_loss_in_a_line_to_a_lagging_load() -> Structure:
    return Structure(
        "S438", "Power lost in a line that feeds a lagging load through a step-down transformer", "circuits",
        "line_loss_through_ideal_step_down_transformer_at_lagging_power_factor_line_lengthened",
        (_in("Pl", "power", "kW", "mean power taken by the load", 120.0, (50.0, 400.0)),
         _in("V2", "voltage", "V", "rms voltage across the load", 415.0, (230.0, 690.0)),
         _in("pf", "ratio", "1", "power factor of the load, the current lagging the voltage", 0.80, (0.5, 0.95)),
         _in("n", "ratio", "1", "ratio of the number of turns of the primary winding to that of the secondary winding", 26.5, (5.0, 50.0)),
         _in("r", "resistance_per_length", "Ω/km", "resistance of the line for each kilometre of its length, both wires together", 0.35, (0.1, 1.0)),
         _in("l", "length", "km", "length of the line when today's session begins", 8.0, (2.0, 30.0)),
         _co("I2", "current", "A", "rms current in the load", "Pl/(V2*pf)"),
         _co("I1", "current", "A", "rms current in the line", "I2/n"),
         _co("Rl", "resistance", "Ω", "resistance of the whole line", "r*l"),
         _co("Ploss", "power", "kW", "mean power lost in the line", "I1**2*Rl")),
        "Ploss",
        (Assumption("A-ideal", "The transformer is ideal: no winding resistance, no flux leakage, no core loss and no magnetising current; the only resistance between "
                               "the supply and the transformer is that of the line, and the line has no reactance and no leakage.", "modelling", ("n", "r", "l")),
         Assumption("A-load", "The load is steady and sinusoidal with the stated power factor and the current lagging the voltage; all currents and voltages are rms "
                              "values, and the power lost is the mean power.", "boundary_condition", ("Pl", "V2", "pf"))),
        _spec("A load takes a mean power of {Pl} kW at a power factor of {pf}, the current lagging the voltage, with an rms voltage of {V2} V across it. It is fed "
              "from an ideal step-down transformer whose primary winding has {n} times as many turns as its secondary winding, and the primary winding is joined to "
              "the supply by a line of resistance {r} Ω for each kilometre of its length, both wires together, which is {l} km long when today's session begins. "
              "The transformer has no winding resistance, no flux leakage, no core loss and no magnetising current, the line has no reactance and "
              "no leakage, the load is steady, the supply voltage and the load current are sinusoidal, so that the power factor is the cosine of the angle by which the current lags "
              "the voltage, and all currents and voltages are rms values.",
              "What is the mean power lost in the whole line?", "mean power lost in the line", "kW",
              "A separate line B in another laboratory loses {v} {u}, but it is unrelated to this line.",
              "A reference line B loses {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the line.", "m", equivalent="W"),
        ("l", 1.3), _solve_line_loss, 6,
        "the complex power of the load for its current, the line current from the turns ratio, and a time average of the instantaneous power i squared R over one "
        "period, instead of the closed form (P over V pf n) squared times r l",
        solver_rel_tol=1e-9,
        instances=({"Pl": 120.0, "V2": 415.0, "pf": 0.80, "n": 26.5, "r": 0.35, "l": 8.0},
                   {"Pl": 200.0, "V2": 400.0, "pf": 0.85, "n": 27.5, "r": 0.25, "l": 12.0},
                   {"Pl": 80.0, "V2": 230.0, "pf": 0.70, "n": 47.8, "r": 0.50, "l": 5.0},
                   {"Pl": 300.0, "V2": 690.0, "pf": 0.90, "n": 16.0, "r": 0.20, "l": 15.0}))


def s439_divider_output_with_a_zener_limiter() -> Structure:
    return Structure(
        "S439", "Largest voltage across the output resistor of a divider on a transformer secondary with a Zener limiter across it", "circuits",
        "ideal_transformer_resistive_divider_unloaded_peak_output_with_back_to_back_zener_limiter_resistor_added",
        (_in("V1", "voltage", "V", "rms voltage across the primary winding", 230.0, (100.0, 250.0)),
         _in("N1", "count", "turns", "number of turns of the primary winding", 1150.0, (500.0, 3000.0)),
         _in("N2", "count", "turns", "number of turns of the secondary winding", 25.0, (10.0, 100.0)),
         _in("R1", "resistance", "kΩ", "resistance of the series resistor of the divider when today's session begins", 4.7, (1.0, 20.0)),
         _in("R2", "resistance", "kΩ", "resistance of the resistor across the output", 2.2, (1.0, 20.0)),
         _co("V2", "voltage", "V", "rms voltage across the secondary winding", "V1*N2/N1"),
         _co("k", "ratio", "1", "fraction of the secondary voltage that appears across the output resistor", "R2/(R1 + R2)"),
         _co("Vp", "voltage", "V", "largest instantaneous voltage across the output resistor", "sqrt(2)*k*V2")),
        "Vp",
        (Assumption("A-ideal", "The transformer is ideal and the supply sinusoidal with negligible internal resistance; the resistors are pure resistances, the wires have "
                               "no resistance, the output is unloaded and the voltages are rms values.", "modelling", ("V1", "N1", "N2", "R1", "R2")),
         Assumption("A-zener", "The two Zener diodes are ideal and joined back to back across the output resistor; each conducts forward with no voltage drop and "
                               "conducts in reverse only when the voltage across it reaches its breakdown voltage, which the peak output voltage stays below, so "
                               "that the pair never conducts.", "boundary_condition", ("R1", "R2"))),
        _spec("An ideal transformer has a primary winding of {N1} turns and a secondary winding of {N2} turns. The primary winding is connected across a sinusoidal supply "
              "of negligible internal resistance and an rms voltage of {V1} V. The secondary winding is joined to a divider of two resistors in series: a first resistor "
              "and a second resistor of resistance {R2} kΩ. When today's session begins, the first resistor has a resistance of {R1} kΩ. Two ideal Zener diodes joined back to back "
              "are connected across the second resistor to protect the instrument that reads it; each conducts forward with no voltage drop and conducts in reverse "
              "only when the voltage across it reaches its breakdown voltage, and the pair does not conduct at any instant of the cycle. The transformer has no winding "
              "resistance, no flux leakage, no core loss and no magnetising current, the resistors are pure resistances, nothing else is connected to the divider, and all "
              "supply and secondary voltages are rms values.",
              "What is the largest instantaneous voltage across the second resistor?", "largest instantaneous voltage across the second resistor", "V",
              "A separate instrument B in another laboratory reads {v} {u}, but it is unrelated to this divider.",
              "A reference divider B gives {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the divider.", "W", equivalent="mV"),
        ("R1", 1.5), _solve_limiter_output, 5,
        "a bounded scalar search for the maximum of the instantaneous output over a half period with the Zener pair not conducting, instead of root two times the "
        "divider fraction of the rms secondary voltage",
        solver_rel_tol=1e-9,
        instances=({"V1": 230.0, "N1": 1150.0, "N2": 25.0, "R1": 4.7, "R2": 2.2}, {"V1": 120.0, "N1": 600.0, "N2": 40.0, "R1": 3.3, "R2": 3.9},
                   {"V1": 240.0, "N1": 2000.0, "N2": 60.0, "R1": 6.8, "R2": 4.7}, {"V1": 110.0, "N1": 880.0, "N2": 50.0, "R1": 2.2, "R2": 3.3}))


def s440_motor_supply_current_with_a_capacitor_bank() -> Structure:
    return Structure(
        "S440", "Supply current of a motor at a lagging power factor with a capacitor bank across it", "circuits",
        "motor_lagging_power_factor_partial_correction_supply_current_phasor_sum_capacitor_added",
        (_in("P", "power", "kW", "mean power taken by the motor", 8.0, (2.0, 30.0)),
         _in("pf", "ratio", "1", "power factor of the motor on its own, the current lagging the voltage", 0.70, (0.5, 0.9)),
         _in("V", "voltage", "V", "rms voltage of the supply", 230.0, (100.0, 415.0)),
         _in("f", "frequency", "Hz", "frequency of the supply", 50.0, (50.0, 60.0)),
         _in("C", "capacitance", "μF", "capacitance of the bank when today's session begins", 200.0, (50.0, 800.0)),
         _co("Ip", "current", "A", "rms current of the motor in phase with the voltage", "P/V"),
         _co("t", "ratio", "1", "tangent of the phase angle of the motor current", "sqrt(1/pf**2 - 1)"),
         _co("Il", "current", "A", "rms current of the motor in quadrature with the voltage, lagging", "Ip*t"),
         _co("Ic", "current", "A", "rms current of the capacitor bank, leading", "2*pi*f*C*V"),
         _co("In", "current", "A", "net rms current in quadrature with the voltage, lagging when positive", "Il - Ic"),
         _co("I", "current", "A", "rms current drawn from the supply", "sqrt(Ip**2 + In**2)")),
        "I",
        (Assumption("A-ideal", "The supply is ideal and sinusoidal with negligible internal resistance, the wires have no resistance, the capacitor bank is ideal and draws "
                               "no power, and the motor takes the same power at the same power factor whether the bank is joined or not.", "modelling", ("P", "pf", "C")),
         Assumption("A-steady", "The circuit is in its steady alternating state, all currents and voltages are rms values, and the angular frequency is two pi times "
                                "the frequency in hertz.", "boundary_condition", ("V", "f"))),
        _spec("A motor takes a mean power of {P} kW from a sinusoidal supply of negligible internal resistance, an rms voltage of {V} V and a frequency of {f} Hz. "
              "On its own the motor has a power factor of {pf}, its current lagging the voltage, and it takes the same power at the same power factor whatever else is "
              "joined across the supply. A bank of capacitors is joined across the "
              "supply in parallel with the motor, and when today's session begins its total capacitance is {C} μF. The capacitors are ideal and take no power, the wires have no resistance, the circuit is in its steady alternating "
              "state, the angular frequency is two pi times the frequency in hertz, and all currents and voltages are rms values. The current of the motor is sinusoidal, with no harmonics, "
              "so that its power factor equals cos(phi), where phi is the angle by which its current lags the voltage.",
              "What is the rms current drawn from the supply?", "rms current drawn from the supply", "A",
              "A separate motor B in another laboratory draws {v} {u}, but it is unrelated to this supply.",
              "A reference motor B draws {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the supply.", "W", equivalent="mA"),
        ("C", 1.3), _solve_corrected_supply_current, 5,
        "phasors: the motor current at the angle acos(pf) lagging plus the capacitor current j w C V leading, with the modulus of the sum, instead of the in-phase "
        "and quadrature currents added in squares",
        solver_rel_tol=1e-9,
        instances=({"P": 8.0, "pf": 0.70, "V": 230.0, "f": 50.0, "C": 200.0}, {"P": 12.0, "pf": 0.75, "V": 240.0, "f": 60.0, "C": 150.0},
                   {"P": 5.0, "pf": 0.65, "V": 120.0, "f": 60.0, "C": 300.0}, {"P": 20.0, "pf": 0.80, "V": 400.0, "f": 50.0, "C": 120.0}))


ALL = (s431_tuned_circuit_frequency, s432_lamp_on_a_transformer_secondary, s433_width_of_a_series_resonance, s434_capacitor_voltage_at_resonance,
       s435_battery_and_alternating_source_heating, s436_two_stage_rc_filter, s437_woofer_power_through_a_crossover, s438_loss_in_a_line_to_a_lagging_load,
       s439_divider_output_with_a_zener_limiter, s440_motor_supply_current_with_a_capacitor_bank)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S431": "introductory", "S432": "introductory", "S433": "introductory", "S434": "intermediate", "S435": "intermediate",
    "S436": "upper-university", "S437": "upper-university", "S438": "upper-university", "S439": "intermediate", "S440": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S431": _plan(
        "S431",
        "The amplitude of the current in the loop is the source amplitude over the impedance, which is least where the reactance of the coil cancels that of the "
        "capacitor, so the frequency of greatest current is the frequency of that cancellation. Find the angular frequency, then the frequency.",
        {"w0": ("Cancellation of the reactances, w0 L = 1/(w0 C), so w0 = 1/sqrt(L C)", "The capacitance is that of the tuning capacitor with any further capacitor in parallel with it, and the resistor does not move the minimum of the impedance."),
         "f0": ("Frequency from the angular frequency, f0 = w0/(2 pi)", "One cycle is 2 pi radians.")},
        "A larger capacitance or inductance lowers the frequency, in proportion to the inverse square root of their product."),
    "S432": _plan(
        "S432",
        "In an ideal transformer each turn of the two windings carries the same voltage, so the secondary voltage is the primary voltage times the ratio of the turns, "
        "and the mean power in the lamp is the square of that rms voltage over the resistance. Find the secondary voltage, then the power.",
        {"V2": ("Voltage ratio of an ideal transformer, V2 = V1 N2/N1", "The same changing flux threads every turn of both windings, so the voltage is proportional to the number of turns."),
         "P": ("Mean power in a resistor, P = V2^2/RL", "The voltage is an rms value, so the mean power is its square over the resistance.")},
        "More turns on the secondary raise the secondary voltage in proportion and the power as the square of the number of turns."),
    "S433": _plan(
        "S433",
        "The two frequencies at which the current amplitude is the peak over the square root of two are found where the net reactance equals the resistance in magnitude; "
        "their angular frequencies differ by R/L whatever the capacitance. Find the width in angular frequency, then in frequency.",
        {"dw": ("Width of the resonance curve, dw = R/L", "The half-power angular frequencies are sqrt((R/2L)^2 + 1/(L C)) plus R/(2L) above the peak and minus R/(2L) below it, and their difference is R/L."),
         "df": ("Width in frequency, df = dw/(2 pi)", "One cycle is 2 pi radians.")},
        "A larger resistance widens the curve in proportion, and a larger inductance narrows it; the capacitance does not matter."),
    "S434": _plan(
        "S434",
        "At the frequency of greatest current the net reactance is zero, so the impedance of the loop is its resistance and the current is the source voltage over the "
        "resistance. The voltage across the capacitor is that current times the reactance of the capacitor. Find the angular frequency, the current, then the voltage.",
        {"w0": ("Cancellation of the reactances, w0 = 1/sqrt(L C)", "The current is greatest where the net reactance is zero."),
         "I": ("Current at resonance, I = V/R", "The impedance of the loop is its resistance alone, counting every resistor."),
         "Vc": ("Voltage across the capacitor, Vc = I/(w0 C)", "The reactance of the capacitor is 1/(w0 C).")},
        "The capacitor voltage is the source voltage times the ratio of the reactance of the capacitor to the resistance, which can be many times the source voltage."),
    "S435": _plan(
        "S435",
        "The current in the heater is the steady current of the battery plus the sinusoidal current of the source, and the mean of their cross term over whole cycles is "
        "zero, so the mean power is the sum of the powers that each would give alone. Find the steady current, the rms alternating current, then the power.",
        {"I0": ("Steady current, I0 = Vd/Rh", "Ohm's law for the battery emf across the heater."),
         "Ia": ("RMS alternating current, Ia = Va/Rh", "Ohm's law for the rms voltage across the heater."),
         "P": ("Mean power, P = (I0^2 + Ia^2) Rh", "The mean of (I0 + sqrt(2) Ia sin(wt))^2 over whole cycles is I0^2 + Ia^2, since the mean of the sine is zero and the mean of its square is one half.")},
        "More battery emf raises the power by the square of the steady current, and the sinusoidal source adds the same power as a steady source of equal rms voltage."),
    "S436": _plan(
        "S436",
        "In steady alternating state the voltage ratio of the two-stage ladder is 1/(a + j b) with a = 1 - w^2 R1 R2 C1 C2 and b = w (R1 C1 + R1 C2 + R2 C2), from "
        "the two node equations; the rms output is its magnitude times the rms input. Find the angular frequency, a, b, the magnitude of the ratio and the output.",
        {"w": ("Angular frequency, w = 2 pi f", "One cycle is 2 pi radians."),
         "a": ("Real part of the reciprocal of the ratio, a = 1 - w^2 R1 R2 C1 C2", "Eliminating the first junction voltage from the two node equations leaves a denominator 1 - w^2 R1 R2 C1 C2 + j w (R1 C1 + R1 C2 + R2 C2)."),
         "b": ("Imaginary part of the reciprocal of the ratio, b = w (R1 C1 + R1 C2 + R2 C2)", "b collects the three time constants R1 C1, R1 C2 and R2 C2 of the ladder, each multiplied by w; the second stage loads the first."),
         "H": ("Magnitude of the voltage ratio, H = 1/sqrt(a^2 + b^2)", "The modulus of 1/(a + j b)."),
         "Vout": ("Output voltage, Vout = H Vin", "The ratio of rms voltages equals the ratio of the magnitudes.")},
        "The second stage loads the first, so the ratio is not the square of a single-stage ratio; at a low frequency it tends to one."),
    "S437": _plan(
        "S437",
        "The woofer and the capacitor in parallel have an impedance that forms a divider with the inductor in series; the voltage ratio across the woofer is "
        "1/(a + j b) with a = 1 - w^2 L C and b = w L/Rw. The mean power in the woofer is the square of its rms voltage over its resistance. Find the angular "
        "frequency, a, b, the magnitude of the ratio, the woofer voltage and the power.",
        {"w": ("Angular frequency, w = 2 pi f", "One cycle is 2 pi radians."),
         "a": ("Real part of the reciprocal of the ratio, a = 1 - w^2 L C", "The divider ratio is Zp/(jwL + Zp) with 1/Zp = 1/Rw + jwC, which gives 1/(1 - w^2 L C + jwL/Rw)."),
         "b": ("Imaginary part of the reciprocal of the ratio, b = w L/Rw", "The inductor in series with the woofer resistance."),
         "H": ("Magnitude of the voltage ratio, H = 1/sqrt(a^2 + b^2)", "The modulus of 1/(a + j b)."),
         "Vo": ("Woofer voltage, Vo = H Va", "The ratio of rms voltages equals the ratio of the magnitudes."),
         "P": ("Mean power in the woofer, P = Vo^2/Rw", "The woofer is a pure resistance and the voltage is an rms value.")},
        "A larger capacitance across the woofer lowers the cut-off and passes less of a high-frequency signal to the woofer."),
    "S438": _plan(
        "S438",
        "The load current follows from the mean power, the voltage and the power factor; the ideal transformer divides it by the ratio of the turns for the line "
        "current; and the line, of resistance for each kilometre times its length, loses the square of that current times its resistance. Find the load current, "
        "the line current, the resistance of the line, then the loss.",
        {"I2": ("Load current, I2 = Pl/(V2 pf)", "The mean power is the voltage times the current times the power factor."),
         "I1": ("Line current, which is the primary current, I1 = I2/n", "For an ideal transformer the currents are inversely proportional to the numbers of turns, and the line carries the primary current."),
         "Rl": ("Resistance of the whole line, Rl = r l", "The line resistance is proportional to its length, with both wires counted."),
         "Ploss": ("Power lost in the line, Ploss = I1^2 Rl", "The rms current gives the mean power in a resistance.")},
        "The loss falls as the square of the power factor rises and as the square of the line voltage; a longer line loses more in proportion."),
    "S439": _plan(
        "S439",
        "The ideal transformer gives the rms voltage of the secondary from the ratio of the turns, the unloaded divider passes the fraction R2/(R1 + R2) of it to the "
        "second resistor, and the Zener pair never conducts, so it does not change the voltage; the largest instantaneous value of a sinusoid is root two times its rms "
        "value. Find the secondary voltage, the fraction, then the peak output.",
        {"V2": ("Voltage ratio of an ideal transformer, V2 = V1 N2/N1", "The same changing flux threads every turn of both windings."),
         "k": ("Divider fraction, k = R2/(R1 + R2)", "The two resistors carry the same current, since the output is unloaded and the Zener pair does not conduct."),
         "Vp": ("Largest output voltage, Vp = sqrt(2) k V2", "The rms output is the fraction times the rms secondary voltage, and the peak of a sinusoid is root two times its rms value.")},
        "A further resistor in series with the first lowers the fraction and the output; the limiter plays no part while the peak stays below its breakdown voltage."),
    "S440": _plan(
        "S440",
        "The motor current has a component in phase with the voltage, P/V, and a lagging quadrature component equal to that times the tangent of the phase angle; the "
        "capacitor bank draws a leading quadrature current 2 pi f C V; the supply current is the square root of the sum of the squares of the in-phase current and the "
        "net quadrature current. Find the in-phase current, the tangent, the lagging current, the capacitor current, the net quadrature current, then the supply current.",
        {"Ip": ("In-phase current, Ip = P/V", "The mean power is the voltage times the in-phase part of the current."),
         "t": ("Tangent of the phase angle, t = sqrt(1/pf^2 - 1)", "pf = cos(phi), so tan(phi) = sqrt(1 - pf^2)/pf."),
         "Il": ("Lagging quadrature current of the motor, Il = Ip t", "The quadrature component is the in-phase component times tan(phi)."),
         "Ic": ("Current of the capacitor bank, Ic = 2 pi f C V", "The reactance of the bank is 1/(2 pi f C) and the current leads the voltage by a quarter of a cycle."),
         "In": ("Net quadrature current, In = Il - Ic", "The leading capacitor current cancels part of the lagging current of the motor."),
         "I": ("Supply current, I = sqrt(Ip^2 + In^2)", "The in-phase and quadrature components are at right angles.")},
        "Adding capacitance lowers the supply current until the net quadrature current is zero, and beyond that point it rises again."),
}
