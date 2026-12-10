"""M500 phase 4, batch b20: ten new DECOY-v2 structures S591 to S600 in solid-state physics (the Hall voltage of a plate of n-type silicon driven by a current source, the forward current of an ideal junction diode, the resistance of a pure germanium sensor element in a temperature-controlled bath, the capacitance of an abrupt silicon junction under reverse bias, the charge that a photodiode delivers during a planned exposure to a laser, the Hall angle in a germanium bar in the field of an electromagnet, the built-in potential of a silicon junction on a temperature-controlled stage, the mean free path of the conduction electrons of a copper wire in a temperature-controlled bath, the excess hole density at a probe on a bar lit at its end face, and the width of a drifting pulse of holes in a Haynes-Shockley experiment), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b18.py` and `lib_m250p4_b19.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the Hall voltage from the drift speed and the balance of the forces on an electron; the diode current as the root of the
inverted diode law; the logarithm of the sensor resistance integrated in temperature; the depletion width from the charge balance and the potential drop of the two depleted layers solved by root finding; the charge from the photon rate integrated over the exposure; the Hall angle from the two components of the field in the bar; the built-in potential from the
equality of the Fermi levels on the two sides found by root finding; the mean free path from the Fermi energy and the Drude time; the excess density from the diffusion equation integrated along the bar as a boundary-value problem; the width from the Gaussian spread of a drifting sheet located by root finding), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the one kind of carrier, the full ionisation of the dopants,
the stated laws with their constants, the held temperatures, the field of the magnet as the only field, the light-tight holders, the depletion approximation, the linear response, the free-electron model, low injection and no field along the lit bar, the Gaussian spread) is stated in the problem text, and every numeral of the text is an input.

Solid-state physics is the topic: band gaps, semiconductors, carrier densities, the Hall effect and conduction. The batch avoids the programs of S366 (drift time of an electron along a copper wire), S367 (Hall voltage of a copper strip from its mass density), S368 (current density of intrinsic germanium from the thermal wavelength), S399 (power of a nichrome coil), S265 and S400 (diode circuits), S541 (well in a nanowire), S495 (Fermi gas of an alkali metal), the quantum structures of b15 and b16 and the atomic structures of b19.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S591, S592, S593 introductory (two relations); S594, S595, S596 intermediate (three relations); S597, S598, S599, S600 upper-university (five, five, four and five relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import solve_bvp, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    volt, tesla, ampere, kelvin = dm.UNITS["V"].dim, dm.UNITS["T"].dim, dm.UNITS["A"].dim, dm.UNITS["K"].dim
    charge, ohm = dm.UNITS["C"].dim, dm.UNITS["Ω"].dim
    qe = dm.UNITS["eV"].factor
    extra = (("1/cm^3", length ** -3, 1e6),
             ("cm⁻³", length ** -3, 1e6),
             ("1/m^3", length ** -3, 1.0),
             ("m^3/C", length ** 3 / charge, 1.0),
             ("cm^2/(V*s)", length ** 2 / (volt * time), 1e-4),
             ("cm^2/s", length ** 2 / time, 1e-4),
             ("fA", ampere, 1e-15),
             ("μW", dm.UNITS["W"].dim, 1e-6),
             ("aJ", energy, 1e-18),
             ("eV/K", energy / kelvin, qe),
             ("mT/A", tesla / ampere, 1e-3),
             ("nΩ*m", ohm * length, 1e-9),
             ("fs", time, 1e-15),
             ("1/nm", length ** -1, 1e9),
             ("percent", dm.DIMLESS, 1e-2))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_hall_plate(n_d, e, thickness, field, current):
    # The electrons drift at v = J/(n e) with J = I/(w t) for a plate of any width w; the Hall field balances the magnetic force, E = v B, and the voltage is E w (w cancels).
    width = 7.3e-3
    drift = current / (width * thickness) / (n_d * e)
    return float(drift * field * width)


def _solve_diode_current(i_s, temp, k_b, e, volt):
    # The inverted diode law V = (kB T/e) ln(1 + I/Is), solved for the current by bracketing.
    vt = k_b * temp / e
    upper = i_s * math.exp(volt / vt) * 2.0 + 1e-30
    return float(brentq(lambda i: vt * math.log1p(i / i_s) - volt, 0.0, upper, xtol=1e-30, rtol=1e-14))


def _solve_germanium_sensor(r0, t0, gap, k_b, temp):
    # The logarithm of the resistance obeys d(ln R)/dT = -Eg/(2 kB T^2), integrated numerically from the reference temperature.
    sol = solve_ivp(lambda t, y: (-gap / (2.0 * k_b * t * t),), (t0, temp), (math.log(r0),), rtol=1e-12, atol=1e-14, method="DOP853")
    return float(math.exp(sol.y[0, -1]))


def _solve_junction_capacitance(n_a, n_d, n_i, temp, k_b, e, eps_r, eps0, area, v_r):
    # The built-in potential from the densities of the majority carriers on the two sides; the depleted widths obey n_a xp = n_d xn (charge balance) and the potential drop
    # e n_d xn^2/(2 eps) + e n_a xp^2/(2 eps) = Vbi + VR, solved for xn by bracketing; the capacitance is that of a parallel-plate layer of the total width.
    eps = eps_r * eps0
    v_bi = k_b * temp / e * (math.log(n_a / n_i) + math.log(n_d / n_i))

    def drop(xn):
        xp = n_d * xn / n_a
        return e * n_d * xn * xn / (2.0 * eps) + e * n_a * xp * xp / (2.0 * eps) - (v_bi + v_r)

    xn = brentq(drop, 1e-12, 1e-3, xtol=1e-20, rtol=1e-14)
    return float(eps * area / (xn + n_d * xn / n_a))


def _solve_photodiode_charge(lam, power, eta, h, c, e, t):
    # The collected charge obeys dQ/dt = eta e (photons per second), integrated over the exposure.
    rate = power * lam / (h * c)
    sol = solve_ivp(lambda _t, y: (eta * e * rate,), (0.0, t), (0.0,), rtol=1e-12, atol=1e-18, method="DOP853")
    return float(sol.y[0, -1])


def _solve_hall_angle(k, i_m, mu):
    # For an arbitrary field E along the bar the electrons drift at mu E; the transverse field that balances the magnetic force is (mu E) B; the angle of the total field from the bar follows from the two components.
    e_along = 137.0
    e_across = mu * e_along * (k * i_m)
    return float(math.atan2(e_across, e_along))


def _solve_builtin_potential(n_a, n_d, nc0, nv0, t0, gap_v, k_b, e, temp):
    # The Fermi level is the same on both sides: on the n side it lies kT ln(Nc/ND) below the conduction band, on the p side kT ln(Nv/NA) above the valence band; the built-in potential is the band gap less those
    # two offsets, divided by e (equivalent to the closed form with ni^2 = Nc Nv exp(-Eg/kT)).
    scale = (temp / t0) ** 1.5
    nc, nv = nc0 * scale, nv0 * scale
    kt = k_b * temp
    return float((gap_v * e - kt * math.log(nc / n_d) - kt * math.log(nv / n_a)) / e)


def _solve_copper_mean_free_path(n, rho0, t0, m, e, hbar, temp):
    # The Fermi energy hbar^2 kF^2/(2 m) with kF^3 = 3 pi^2 n gives the speed sqrt(2 EF/m); the Drude time m/(n e^2 rho) at the resistivity proportional to the absolute temperature; the path is the product.
    kf = (3.0 * math.pi ** 2 * n) ** (1.0 / 3.0)
    e_f = hbar ** 2 * kf ** 2 / (2.0 * m)
    v_f = math.sqrt(2.0 * e_f / m)
    rho = rho0 * temp / t0
    return float(v_f * m / (n * e * e * rho))


def _solve_excess_fraction(mu, tau, temp, k_b, e, x):
    # The steady diffusion equation D p'' = p/tau on a bar long compared with the diffusion length (p = 1 at the lit face, p' = -p/L far along), solved as a boundary-value problem and read at the probe.
    d = mu * k_b * temp / e
    ell = math.sqrt(d * tau)
    far = 12.0 * ell

    def rhs(_s, y):
        return (y[1], y[0] / (d * tau))

    def bc(ya, yb):
        return (ya[0] - 1.0, yb[1] + yb[0] / ell)

    import numpy as np

    mesh = np.linspace(0.0, far, 4001)
    guess = np.vstack((np.exp(-mesh / ell), -np.exp(-mesh / ell) / ell))
    sol = solve_bvp(rhs, bc, mesh, guess, tol=1e-10, max_nodes=200000)
    return float(sol.sol(x)[0])


def _solve_haynes_shockley_width(volt, length, mu, temp, k_b, e, d):
    # The sheet of holes spreads as a Gaussian of variance 2 D t while its centre drifts at mu E; the half-maximum points are found by bracketing the Gaussian against half its peak.
    v = mu * volt / length
    t = d / v
    diff = mu * k_b * temp / e
    var = 2.0 * diff * t

    def half(x):
        return math.exp(-x * x / (2.0 * var)) - 0.5

    edge = brentq(half, 0.0, 20.0 * math.sqrt(var), xtol=1e-18, rtol=1e-14)
    return float(2.0 * edge)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s591_hall_voltage_of_a_silicon_plate_on_a_current_source() -> Structure:
    return Structure(
        "S591", "Hall voltage of a plate of n-type silicon driven by a current source in the field of an electromagnet", "solid state",
        "hall_coefficient_reciprocal_of_donor_density_times_charge_hall_voltage_of_plate_current_source_turned_up",
        (_in("ND", "number_density", "1/cm^3", "donor density of the silicon, every donor ionised", 5.0e15, (2.0e15, 2.0e16)),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("t", "length", "mm", "thickness of the plate along the field", 0.50, (0.2, 1.0)),
         _in("B", "magnetic_field", "T", "field of the electromagnet, perpendicular to the broad faces of the plate", 0.40, (0.2, 0.8)),
         _in("I", "current", "mA", "current that the current source is set to drive along the plate when today's session begins", 30.0, (10.0, 50.0)),
         _co("RH", "hall_coefficient", "m^3/C", "Hall coefficient of the silicon, the reciprocal of the electron density times the elementary charge", "1/(ND*e)"),
         _co("VH", "voltage", "mV", "Hall voltage between the two long edges of the plate", "RH*I*B/t")),
        "VH",
        (Assumption("A-carriers", "The electrons from the donors are the only carriers that count, every donor being ionised, so the electron density equals the donor density; the Hall coefficient is the reciprocal of n e and the Hall voltage is R_H I B / t.", "modelling", ("ND", "e")),
         Assumption("A-field", "The field of the electromagnet is uniform, perpendicular to the broad faces of the plate and the only magnetic field at the plate; the plate is held at a steady temperature in a light-tight holder, and the current source drives the whole of its setting along the plate.", "boundary_condition", ("B", "t", "I"))),
        _spec("A thin rectangular plate of n-type silicon, {t} mm thick, lies in a closed, light-tight holder in the gap of an electromagnet. The field of the magnet, {B} T, is uniform and perpendicular to the broad faces of the plate, and it is the only magnetic field at the plate. "
              "The plate is held at a steady temperature at which every donor is ionised; the donor density is {ND} cm⁻³, and the electrons from the donors are the only carriers that count. A current source drives a steady current along the length of the plate, and the Hall voltage appears between its two long edges. "
              "The Hall coefficient R_H of the silicon is the reciprocal of n e, where n is the electron density and e = {e} C is the elementary charge, and the Hall voltage is R_H I B / t, where I is the current and t the thickness of the plate. A cubic centimetre is a millionth of a cubic metre. "
              "When today's session begins the current source is set to {I} mA, and it is not yet switched on.",
              "What is the Hall voltage between the two long edges of the plate, counting the current as it stands while it flows?",
              "Hall voltage between the two long edges of the plate", "mV",
              "A separate probe B in another magnet reads {v} {u}, but it is unrelated to this plate.",
              "A reference plate B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the Hall effect.", "W", equivalent="V", formats={"ND": ".3g", "e": ".4g", "t": ".3g", "B": ".3g", "I": ".3g"}),
        ("I", 1.3), _solve_hall_plate, 5,
        "the drift speed J/(n e) for a plate of an arbitrary width, the Hall field from the balance of the electric and magnetic forces on a drifting electron and the voltage as that field times the width, in which the width cancels, instead of the Hall coefficient",
        solver_rel_tol=1e-9,
        instances=({"ND": 5.0e15, "e": 1.602e-19, "t": 0.50, "B": 0.40, "I": 30.0},
                   {"ND": 8.0e15, "e": 1.602e-19, "t": 0.40, "B": 0.50, "I": 25.0},
                   {"ND": 3.0e15, "e": 1.602e-19, "t": 0.60, "B": 0.30, "I": 20.0},
                   {"ND": 1.0e16, "e": 1.602e-19, "t": 0.30, "B": 0.60, "I": 40.0}))


def s592_forward_current_of_an_ideal_silicon_diode() -> Structure:
    return Structure(
        "S592", "Forward current of an ideal silicon junction diode held at a fixed temperature", "solid state",
        "ideal_diode_law_saturation_current_thermal_voltage_forward_current_supply_turned_up",
        (_in("Is", "current", "fA", "saturation current of the diode at the temperature at which it is held", 20.0, (5.0, 60.0)),
         _in("T", "temperature", "K", "temperature at which the metal block holds the diode", 300.0, (280.0, 320.0)),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("V", "voltage", "V", "forward voltage that the supply is set to when today's session begins", 0.550, (0.45, 0.65)),
         _co("VT", "voltage", "mV", "thermal voltage kB T / e", "kB*T/e"),
         _co("Id", "current", "μA", "forward current through the diode", "Is*(exp(V/VT) - 1)")),
        "Id",
        (Assumption("A-ideal", "The diode obeys the ideal diode law I = Is (exp(e V/(kB T)) - 1) with the stated saturation current at the held temperature; the resistance of the leads and of the bulk is negligible, so the whole voltage of the supply is across the junction in the forward direction.", "modelling", ("Is", "kB", "e")),
         Assumption("A-held", "The metal block holds the diode at the stated temperature whatever the current, and the supply gives the whole of its setting across the diode.", "boundary_condition", ("T", "V"))),
        _spec("A silicon junction diode is clamped in a metal block that holds it at {T} K whatever current it carries. The diode obeys the ideal diode law: the current is Is times (exp(e V / (kB T)) minus one), where V is the forward voltage across the junction, Is = {Is} fA is its saturation current at that temperature, "
              "kB = {kB} J/K is the Boltzmann constant and e = {e} C is the elementary charge. The resistance of the leads and of the bulk of the diode is negligible, so the whole voltage of a supply connected across the diode appears across the junction, in the forward direction. "
              "When today's session begins the supply is set to {V} V, and it is not yet switched on.",
              "What current flows through the diode, counting the voltage of the supply as it stands while the current flows?",
              "current through the diode", "μA",
              "A separate diode B in another circuit carries {v} {u}, but it is unrelated to this diode.",
              "A reference diode B carries {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diode circuit.", "W", equivalent="mA", formats={"Is": ".3g", "T": ".4g", "kB": ".4g", "e": ".4g", "V": ".3g"}),
        ("V", 1.05), _solve_diode_current, 5,
        "the inverted diode law V = (kB T / e) ln(1 + I/Is) solved for the current by bracketing, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"Is": 20.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "V": 0.550},
                   {"Is": 10.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "V": 0.580},
                   {"Is": 40.0, "T": 310.0, "kB": 1.381e-23, "e": 1.602e-19, "V": 0.520},
                   {"Is": 25.0, "T": 290.0, "kB": 1.381e-23, "e": 1.602e-19, "V": 0.560}))


def s593_resistance_of_a_pure_germanium_sensor_in_a_bath() -> Structure:
    return Structure(
        "S593", "Resistance of a pure germanium sensor element held at the temperature of a controlled water bath", "solid state",
        "intrinsic_semiconductor_resistance_boltzmann_factor_of_half_the_band_gap_reference_resistance_bath_setting_raised",
        (_in("R0", "resistance", "kΩ", "resistance of the element at the reference temperature", 2.0, (1.0, 5.0)),
         _in("T0", "temperature", "K", "reference temperature of the resistance", 290.0, (280.0, 295.0)),
         _in("Eg", "energy", "eV", "band gap of germanium, taken as fixed", 0.66, (0.64, 0.68), provenance="assumed"),
         _in("kB", "boltzmann_constant", "eV/K", "Boltzmann constant, a stated constant", 8.617e-5, (8.5e-5, 8.7e-5), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the bath controller when today's session begins", 300.0, (250.0, 400.0)),
         _co("x", "ratio", "1", "exponent of the Boltzmann factor of half the gap between the two temperatures", "Eg*(T0 - T)/(2*kB*T*T0)"),
         _co("Rs", "resistance", "kΩ", "resistance of the sensor element", "R0*exp(x)")),
        "Rs",
        (Assumption("A-intrinsic", "The germanium is pure, its carriers come only from excitation across the band gap, and its resistance follows R = R0 exp(Eg (T0 - T)/(2 kB T T0)), the band gap being fixed and the changes of the mobilities and of the densities of states with temperature neglected.", "modelling", ("R0", "T0", "Eg", "kB")),
         Assumption("A-bath", "The element is at the temperature of the bath, which the controller holds at its setting, and the measuring current is too small to warm it.", "boundary_condition", ("T",))),
        _spec("A small sensor element of pure germanium, with no impurities, sits in a stirred water bath and is at the temperature of the bath, which the controller of the bath holds at its setting. Its carriers come only from thermal excitation across the band gap, and its resistance is taken to follow "
              "R = R₀ exp(Eg (T₀ − T) / (two kB T T₀)), with R₀ = {R0} kΩ at T₀ = {T0} K, the band gap of germanium Eg = {Eg} eV taken as fixed, the changes of the mobilities and of the densities of states with temperature neglected, and kB = {kB} eV/K. "
              "The measuring current is too small to warm the element. When today's session begins the controller is set to {T} K, and the measuring current is not yet switched on.",
              "What is the resistance of the sensor element, counting the temperature of the bath as it stands while the measuring current flows?",
              "resistance of the sensor element", "kΩ",
              "A separate sensor B in another bath reads {v} {u}, but it is unrelated to this element.",
              "A reference sensor B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sensor.", "W", equivalent="Ω", formats={"R0": ".3g", "T0": ".3g", "Eg": ".3g", "kB": ".4g", "T": ".3g"}),
        ("T", 1.25), _solve_germanium_sensor, 5,
        "the logarithm of the resistance integrated numerically from the reference temperature, d(ln R)/dT = -Eg/(2 kB T^2), instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"R0": 2.0, "T0": 290.0, "Eg": 0.66, "kB": 8.617e-5, "T": 300.0},
                   {"R0": 3.0, "T0": 290.0, "Eg": 0.66, "kB": 8.617e-5, "T": 310.0},
                   {"R0": 1.5, "T0": 285.0, "Eg": 0.66, "kB": 8.617e-5, "T": 295.0},
                   {"R0": 4.0, "T0": 290.0, "Eg": 0.67, "kB": 8.617e-5, "T": 320.0}))


def s594_capacitance_of_a_reverse_biased_silicon_junction() -> Structure:
    return Structure(
        "S594", "Capacitance of an abrupt silicon junction under reverse bias in the depletion approximation", "solid state",
        "abrupt_junction_built_in_potential_depletion_width_parallel_plate_capacitance_reverse_bias_turned_up",
        (_in("NA", "number_density", "1/cm^3", "acceptor density on the p side", 2.0e17, (5.0e16, 5.0e17)),
         _in("ND", "number_density", "1/cm^3", "donor density on the n side", 1.0e16, (2.0e15, 5.0e16)),
         _in("ni", "number_density", "1/cm^3", "intrinsic carrier density of silicon at the held temperature", 1.0e10, (9.0e9, 1.1e10), provenance="assumed"),
         _in("T", "temperature", "K", "temperature at which the mount holds the junction", 300.0, (290.0, 310.0)),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("er", "ratio", "1", "relative permittivity of silicon", 11.7, (11.5, 11.9), provenance="assumed"),
         _in("e0", "permittivity", "F/m", "permittivity of free space, a stated constant", 8.854e-12, (8.85e-12, 8.86e-12), provenance="assumed"),
         _in("A", "area", "mm^2", "area of the junction", 0.50, (0.2, 1.0)),
         _in("VR", "voltage", "V", "reverse bias that the supply is set to when today's session begins", 2.0, (1.0, 5.0)),
         _co("Vbi", "voltage", "V", "built-in potential of the junction", "kB*T/e*log(NA*ND/ni**2)"),
         _co("W", "length", "μm", "width of the depletion layer", "sqrt(2*er*e0*(Vbi + VR)*(NA + ND)/(e*NA*ND))"),
         _co("Cj", "capacitance", "pF", "capacitance of the junction", "er*e0*A/W")),
        "Cj",
        (Assumption("A-depletion", "The junction is abrupt with uniform doping on each side and every dopant ionised; in the depletion approximation the depleted layer holds no free carriers and the rest is neutral, so that Vbi = (kB T/e) ln(NA ND/ni^2) and "
                                   "W = sqrt(2 eps (Vbi + VR)(NA + ND)/(e NA ND)) with eps = eps_r eps0; the capacitance for a small signal is eps A / W.", "modelling", ("NA", "ND", "ni", "er", "e0", "kB", "e")),
         Assumption("A-held", "The mount holds the junction at the stated temperature, the stated intrinsic density belongs to that temperature, and the supply puts the whole of its setting across the junction as reverse bias while the small-signal meter measures.", "boundary_condition", ("T", "VR"))),
        _spec("An abrupt silicon p–n junction of area {A} mm² has a uniform acceptor density NA = {NA} cm⁻³ on the p side and a uniform donor density ND = {ND} cm⁻³ on the n side, every dopant being ionised. A mount holds the junction at {T} K, where the intrinsic carrier density of silicon is ni = {ni} cm⁻³. "
              "In the depletion approximation the depleted layer holds no free carriers and the rest of the junction is neutral; the built-in potential is Vbi = (kB T / e) ln(NA ND / ni²), and with a reverse bias VR the width of the depleted layer is W, the square root of two ε (Vbi + VR)(NA + ND) / (e NA ND), "
              "where ε = εr ε₀ with εr = {er} and ε₀ = {e0} F/m, kB = {kB} J/K and e = {e} C. The capacitance that a small-signal meter measures is ε A / W, the supply putting the whole of its setting across the junction as reverse bias. A cubic centimetre is a millionth of a cubic metre. "
              "When today's session begins the supply is set to a reverse bias of {VR} V, and the capacitance meter is not yet switched on.",
              "What capacitance does the meter measure for the junction, counting the reverse bias as it stands while the meter measures?",
              "capacitance of the junction", "pF",
              "A separate capacitor B in another circuit has {v} {u}, but it is unrelated to this junction.",
              "A reference junction B has {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the junction.", "W", equivalent="nF",
              formats={"NA": ".3g", "ND": ".3g", "ni": ".3g", "T": ".4g", "kB": ".4g", "e": ".4g", "er": ".3g", "e0": ".4g", "A": ".3g", "VR": ".3g"}),
        ("VR", 1.5), _solve_junction_capacitance, 10,
        "the built-in potential from the two majority densities and the depleted widths on the two sides from the charge balance and the potential drop solved by bracketing, instead of the closed width",
        solver_rel_tol=1e-8,
        instances=({"NA": 2.0e17, "ND": 1.0e16, "ni": 1.0e10, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "er": 11.7, "e0": 8.854e-12, "A": 0.50, "VR": 2.0},
                   {"NA": 1.0e17, "ND": 5.0e15, "ni": 1.0e10, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "er": 11.7, "e0": 8.854e-12, "A": 0.80, "VR": 3.0},
                   {"NA": 3.0e17, "ND": 2.0e16, "ni": 1.0e10, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "er": 11.7, "e0": 8.854e-12, "A": 0.30, "VR": 1.0},
                   {"NA": 5.0e17, "ND": 1.0e16, "ni": 1.0e10, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "er": 11.7, "e0": 8.854e-12, "A": 0.60, "VR": 4.0}))


def s595_charge_from_a_photodiode_in_a_planned_exposure() -> Structure:
    return Structure(
        "S595", "Charge that a photodiode delivers during a planned exposure to a laser beam", "solid state",
        "photodiode_quantum_efficiency_photon_energy_photon_rate_collected_charge_exposure_lengthened",
        (_in("lam", "length", "nm", "wavelength of the laser light", 850.0, (700.0, 950.0)),
         _in("P", "power", "μW", "power of the laser beam that falls on the photodiode", 200.0, (50.0, 500.0)),
         _in("eta", "ratio", "1", "quantum efficiency of the photodiode", 0.80, (0.5, 0.95)),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.62e-34, 6.63e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("t", "time", "s", "length of the exposure that is planned when today's session begins", 30.0, (10.0, 60.0)),
         _co("Ep", "energy", "aJ", "energy of one photon of the laser light", "h*c/lam"),
         _co("Np", "rate", "1/s", "number of photons that reach the photodiode each second", "P/Ep"),
         _co("Q", "charge", "mC", "charge that the photodiode delivers during the exposure", "eta*e*Np*t")),
        "Q",
        (Assumption("A-photons", "The whole beam falls on the active area of the photodiode, the photon energy is above the band gap of its semiconductor, and each photon that arrives frees one electron-hole pair that is collected with the probability eta, which includes the reflection at the surface; the response is linear and the dark current is negligible.", "modelling", ("lam", "eta", "h", "c", "e")),
         Assumption("A-exposure", "The laser is on with a steady power for the whole of the planned exposure, which has not started when today's session begins; lengthening the plan keeps the power for the added time.", "boundary_condition", ("P", "t"))),
        _spec("A photodiode stands in a light-tight box, and a laser beam of wavelength {lam} nm and steady power {P} μW falls wholly on its active area while the laser is on. A photon can free an electron and a hole in the diode only if its energy is above the band gap of the semiconductor of the diode, the energy of each photon of this laser is above that gap, and each photon that arrives frees one electron and one hole that reach the contacts "
              "with a probability of {eta}, the quantum efficiency, which includes the light reflected at the surface. The response of the diode is linear, and the dark current and any other current are negligible. The energy of a photon is hc / λ, with h = {h} J s and c = {c} m/s, and the elementary charge is {e} C. "
              "When today's session begins the exposure, during which the laser is on, is planned to last {t} s, and it has not started.",
              "What charge does the photodiode deliver over the exposure, counting the exposure as it stands while the laser is on?",
              "charge that the photodiode delivers over the exposure", "mC",
              "A separate photodiode B on another beam delivers {v} {u}, but it is unrelated to this photodiode.",
              "A reference photodiode B delivers {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the photodiode.", "W", equivalent="μC",
              formats={"lam": ".3g", "P": ".3g", "eta": ".3g", "h": ".4g", "c": ".4g", "e": ".4g", "t": ".3g"}),
        ("t", 1.3), _solve_photodiode_charge, 7,
        "the collected charge from the equation dQ/dt = eta e (photons per second) integrated numerically over the exposure, with the photon rate written as P lambda/(h c), instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"lam": 850.0, "P": 200.0, "eta": 0.80, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19, "t": 30.0},
                   {"lam": 780.0, "P": 150.0, "eta": 0.75, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19, "t": 40.0},
                   {"lam": 905.0, "P": 300.0, "eta": 0.85, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19, "t": 20.0},
                   {"lam": 820.0, "P": 100.0, "eta": 0.70, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19, "t": 50.0}))


def s596_hall_angle_of_a_germanium_bar_in_an_electromagnet() -> Structure:
    return Structure(
        "S596", "Hall angle in a germanium bar in the field of an electromagnet whose coil current is turned up", "solid state",
        "hall_angle_arctangent_of_mobility_times_field_single_carrier_electromagnet_coil_current_turned_up",
        (_in("k", "field_per_current", "mT/A", "field of the electromagnet at the bar for each ampere in its coils", 50.0, (30.0, 80.0)),
         _in("Im", "current", "A", "current in the coils of the electromagnet when today's session begins", 6.0, (3.0, 9.0)),
         _in("mu", "mobility", "cm^2/(V*s)", "mobility of the electrons in the germanium", 3900.0, (3500.0, 4000.0), provenance="assumed"),
         _co("B", "magnetic_field", "T", "field of the electromagnet at the bar", "k*Im"),
         _co("th", "ratio", "1", "tangent of the Hall angle, the ratio of the electric field across the bar to the field along it", "mu*B"),
         _co("ang", "angle", "deg", "Hall angle between the total electric field in the bar and the length of the bar", "atan(th)")),
        "ang",
        (Assumption("A-drift", "The electrons are the only carriers that count and drift along the bar at mu times the uniform electric field along it, with the stated constant mobility; in the steady state the electric field across the bar balances the magnetic force on a drifting electron, so the transverse field is mu B times the field along the bar.", "modelling", ("mu",)),
         Assumption("A-field", "The field of the electromagnet is uniform, perpendicular to the broad faces of the bar, the only magnetic field at the bar and proportional to the coil current; the bar is long and thin and held at a steady temperature.", "boundary_condition", ("k", "Im"))),
        _spec("A long, thin bar of n-type germanium lies in the gap of an electromagnet and is held at a steady temperature. The field of the magnet is uniform and perpendicular to the broad faces of the bar, it is the only magnetic field at the bar, and it is proportional to the current in the coils of the magnet, being {k} mT for each ampere. "
              "A supply drives a steady current along the bar and sets up a uniform electric field along it; every donor in the germanium is ionised and it holds no acceptors, so the electron density is the donor density, and the electrons, which are the only carriers that count, drift along the bar at the speed μ times that field, with the mobility μ = {mu} cm²/(V s) the same at every field here, a square centimetre being a ten-thousandth of a square metre. "
              "In the steady state an electric field across the bar balances the magnetic force on a drifting electron, so the total electric field in the bar is tilted away from the length of the bar by the Hall angle. "
              "When today's session begins the current in the coils of the magnet is {Im} A, and the supply that drives the bar is not yet switched on.",
              "What is the Hall angle between the total electric field in the bar and the length of the bar, counting the field of the magnet as it stands while the supply is on?",
              "Hall angle between the total electric field in the bar and the length of the bar", "deg",
              "A separate bar B in another magnet has a Hall angle of {v} {u}, but it is unrelated to this bar.",
              "A reference bar B has a Hall angle of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the Hall effect.", "W", equivalent="rad", formats={"k": ".3g", "Im": ".3g", "mu": ".4g"}),
        ("Im", 1.3), _solve_hall_angle, 3,
        "the drift speed and the transverse field for an arbitrary field along the bar, and the angle of the total field from the two components with atan2, instead of the arctangent of mu B",
        solver_rel_tol=1e-9,
        instances=({"k": 50.0, "Im": 6.0, "mu": 3900.0},
                   {"k": 40.0, "Im": 5.0, "mu": 3900.0},
                   {"k": 60.0, "Im": 4.0, "mu": 3800.0},
                   {"k": 45.0, "Im": 7.0, "mu": 3900.0}))


def s597_built_in_potential_of_a_silicon_junction_on_a_heated_stage() -> Structure:
    return Structure(
        "S597", "Built-in potential of an abrupt silicon junction on a temperature-controlled stage, with the effective densities of states growing with temperature", "solid state",
        "built_in_potential_intrinsic_density_effective_densities_three_halves_power_band_gap_stage_setting_raised",
        (_in("NA", "number_density", "1/cm^3", "acceptor density on the p side", 1.0e17, (5.0e16, 5.0e17)),
         _in("ND", "number_density", "1/cm^3", "donor density on the n side", 1.0e16, (2.0e15, 5.0e16)),
         _in("Nc0", "number_density", "1/cm^3", "effective density of states of the conduction band at the reference temperature", 2.8e19, (2.7e19, 2.9e19), provenance="assumed"),
         _in("Nv0", "number_density", "1/cm^3", "effective density of states of the valence band at the reference temperature", 1.04e19, (1.0e19, 1.1e19), provenance="assumed"),
         _in("T0", "temperature", "K", "reference temperature of the effective densities of states", 300.0, (299.0, 301.0), provenance="assumed"),
         _in("Eg", "voltage", "V", "band gap of silicon, written in electronvolts as the same number of volts", 1.12, (1.1, 1.13), provenance="assumed"),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the stage controller when today's session begins", 320.0, (280.0, 400.0)),
         _co("Nc", "number_density", "1/cm^3", "effective density of states of the conduction band at the temperature of the stage", "Nc0*(T/T0)**(3/2)"),
         _co("Nv", "number_density", "1/cm^3", "effective density of states of the valence band at the temperature of the stage", "Nv0*(T/T0)**(3/2)"),
         _co("ni", "number_density", "1/cm^3", "intrinsic carrier density at the temperature of the stage", "sqrt(Nc*Nv)*exp(-Eg*e/(2*kB*T))"),
         _co("VT", "voltage", "mV", "thermal voltage kB T / e", "kB*T/e"),
         _co("Vbi", "voltage", "V", "built-in potential of the junction", "VT*log(NA*ND/ni**2)")),
        "Vbi",
        (Assumption("A-junction", "The junction is abrupt with uniform doping and every dopant ionised; Vbi = (kB T/e) ln(NA ND/ni^2) with ni^2 = Nc Nv exp(-Eg/(kB T)); Nc and Nv grow as the three-halves power of the temperature from their stated values at T0; the band gap is taken as fixed at the stated value.", "modelling", ("NA", "ND", "Nc0", "Nv0", "T0", "Eg", "kB", "e")),
         Assumption("A-stage", "The controller of the stage holds the junction at its setting while the junction is measured; one electronvolt is the elementary charge times one volt.", "boundary_condition", ("T",))),
        _spec("An abrupt silicon p–n junction has a uniform acceptor density NA = {NA} cm⁻³ on the p side and a uniform donor density ND = {ND} cm⁻³ on the n side, every dopant being ionised. Its built-in potential is Vbi = (kB T / e) ln(NA ND / ni²), where the intrinsic carrier density ni follows ni² = Nc Nv exp(−Eg / (kB T)). "
              "The effective densities of states Nc and Nv of the conduction and valence bands grow as the three-halves power of the absolute temperature, being Nc = {Nc0} cm⁻³ and Nv = {Nv0} cm⁻³ at T₀ = {T0} K. The band gap Eg is taken as fixed at {Eg} eV over the temperatures concerned, "
              "one electronvolt being the elementary charge e = {e} C times one volt, and kB = {kB} J/K. The junction sits on a stage whose controller holds it at its setting. "
              "When today's session begins the controller is set to {T} K, and the measurement of the junction has not started.",
              "What is the built-in potential of the junction, counting the temperature of the stage as it stands while the junction is measured?",
              "built-in potential of the junction", "V",
              "A separate junction B in another mount has {v} {u}, but it is unrelated to this junction.",
              "A reference junction B has {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the junction.", "W", equivalent="mV",
              formats={"NA": ".3g", "ND": ".3g", "Nc0": ".3g", "Nv0": ".3g", "T0": ".3g", "Eg": ".3g", "kB": ".4g", "e": ".4g", "T": ".3g"}),
        ("T", 1.15), _solve_builtin_potential, 9,
        "the built-in potential as the band gap less the distances of the Fermi level from the band edges on the two sides, kT ln(Nc/ND) and kT ln(Nv/NA), instead of the logarithm of NA ND/ni^2",
        solver_rel_tol=1e-9,
        instances=({"NA": 1.0e17, "ND": 1.0e16, "Nc0": 2.8e19, "Nv0": 1.04e19, "T0": 300.0, "Eg": 1.12, "kB": 1.381e-23, "e": 1.602e-19, "T": 320.0},
                   {"NA": 2.0e17, "ND": 5.0e15, "Nc0": 2.8e19, "Nv0": 1.04e19, "T0": 300.0, "Eg": 1.12, "kB": 1.381e-23, "e": 1.602e-19, "T": 330.0},
                   {"NA": 5.0e16, "ND": 2.0e16, "Nc0": 2.8e19, "Nv0": 1.04e19, "T0": 300.0, "Eg": 1.12, "kB": 1.381e-23, "e": 1.602e-19, "T": 310.0},
                   {"NA": 3.0e17, "ND": 1.0e16, "Nc0": 2.8e19, "Nv0": 1.04e19, "T0": 300.0, "Eg": 1.12, "kB": 1.381e-23, "e": 1.602e-19, "T": 340.0}))


def s598_mean_free_path_of_electrons_in_a_copper_wire_in_a_bath() -> Structure:
    return Structure(
        "S598", "Mean free path of the conduction electrons of a copper wire held at the temperature of a controlled bath", "solid state",
        "drude_collision_time_resistivity_proportional_to_temperature_free_electron_fermi_speed_mean_free_path_bath_setting_raised",
        (_in("n", "number_density", "1/m^3", "density of the conduction electrons of copper", 8.47e28, (8.4e28, 8.5e28), provenance="assumed"),
         _in("rho0", "resistivity", "nΩ*m", "resistivity of the copper at the reference temperature", 17.2, (16.8, 17.5), provenance="assumed"),
         _in("T0", "temperature", "K", "reference temperature of the resistivity", 293.0, (292.0, 294.0), provenance="assumed"),
         _in("m", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.10e-31, 9.12e-31), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("hb", "action", "J*s", "reduced Planck constant, a stated constant", 1.055e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the bath controller when today's session begins", 330.0, (300.0, 400.0)),
         _co("rho", "resistivity", "nΩ*m", "resistivity of the copper at the temperature of the bath", "rho0*T/T0"),
         _co("tau", "time", "fs", "mean time between collisions of a conduction electron", "m/(n*e**2*rho)"),
         _co("kF", "wavenumber", "1/nm", "Fermi wave number of the conduction electrons", "(3*pi**2*n)**(1/3)"),
         _co("vF", "speed", "km/s", "Fermi speed of the conduction electrons", "hb*kF/m"),
         _co("lmf", "length", "nm", "mean free path of the conduction electrons", "vF*tau")),
        "lmf",
        (Assumption("A-drude", "The conduction electrons form a free-electron gas of the stated density with the mass of a free electron; the conductivity is sigma = n e^2 tau/m; the electrons that carry the current move at the Fermi speed hbar kF/m with kF the cube root of 3 pi^2 n, and the mean free path is vF tau.", "modelling", ("n", "m", "e", "hb")),
         Assumption("A-bath", "The resistivity is proportional to the absolute temperature, rho = rho0 T/T0; the controller holds the bath, and the wire with it, at its setting, and the measuring current is too small to warm the wire.", "boundary_condition", ("rho0", "T0", "T"))),
        _spec("A copper wire lies in an oil bath whose controller holds the bath, and the wire with it, at its setting. In the free-electron model of copper the conduction electrons have the density n = {n} m⁻³ and the mass of a free electron, m = {m} kg, and the conductivity is σ = n e² τ / m, where τ is the mean time between collisions and e = {e} C; the resistivity ρ is the reciprocal of σ. "
              "The resistivity of the copper is taken as proportional to the absolute temperature, being ρ₀ = {rho0} nΩ m at T₀ = {T0} K. The electrons that carry the current move at the Fermi speed ħ kF / m, where kF is the cube root of three π² n and ħ = {hb} J s, and their mean free path is that speed times τ. "
              "The current through the wire is too small to warm it. When today's session begins the controller of the bath is set to {T} K, and the current through the wire is not yet switched on.",
              "What is the mean free path of the conduction electrons in the wire, counting the temperature of the bath as it stands while the current flows?",
              "mean free path of the conduction electrons in the wire", "nm",
              "A separate wire B in another bath has a mean free path of {v} {u}, but it is unrelated to this wire.",
              "A reference wire B has a mean free path of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the conduction.", "W", equivalent="μm",
              formats={"n": ".3g", "rho0": ".3g", "T0": ".3g", "m": ".4g", "e": ".4g", "hb": ".4g", "T": ".3g"}),
        ("T", 1.2), _solve_copper_mean_free_path, 7,
        "the Fermi speed from the Fermi energy hbar^2 kF^2/(2 m) and the mean free path as that speed times the Drude time, instead of the chain hbar kF/m times m/(n e^2 rho)",
        solver_rel_tol=1e-9,
        instances=({"n": 8.47e28, "rho0": 17.2, "T0": 293.0, "m": 9.109e-31, "e": 1.602e-19, "hb": 1.055e-34, "T": 330.0},
                   {"n": 8.47e28, "rho0": 17.2, "T0": 293.0, "m": 9.109e-31, "e": 1.602e-19, "hb": 1.055e-34, "T": 310.0},
                   {"n": 8.47e28, "rho0": 17.2, "T0": 293.0, "m": 9.109e-31, "e": 1.602e-19, "hb": 1.055e-34, "T": 350.0},
                   {"n": 8.47e28, "rho0": 17.2, "T0": 293.0, "m": 9.109e-31, "e": 1.602e-19, "hb": 1.055e-34, "T": 370.0}))


def s599_excess_holes_at_a_probe_on_a_bar_lit_at_its_end() -> Structure:
    return Structure(
        "S599", "Excess hole density at a probe on an n-type silicon bar lit at its end face, as a percentage of that at the face", "solid state",
        "einstein_relation_diffusion_length_steady_exponential_decay_of_excess_minority_carriers_probe_moved_farther",
        (_in("mu", "mobility", "cm^2/(V*s)", "mobility of the holes in the silicon", 450.0, (400.0, 500.0), provenance="assumed"),
         _in("tau", "time", "μs", "lifetime of the excess holes", 10.0, (5.0, 20.0)),
         _in("T", "temperature", "K", "temperature at which the bar is held", 300.0, (290.0, 310.0)),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("x", "length", "μm", "distance of the probe from the lit end face when today's session begins", 150.0, (80.0, 250.0)),
         _co("VT", "voltage", "mV", "thermal voltage kB T / e", "kB*T/e"),
         _co("D", "diffusivity", "cm^2/s", "diffusion coefficient of the holes", "mu*VT"),
         _co("Lp", "length", "μm", "diffusion length of the holes", "sqrt(D*tau)"),
         _co("f", "ratio", "percent", "excess hole density at the probe as a percentage of that at the lit end face", "exp(-x/Lp)")),
        "f",
        (Assumption("A-diffusion", "Low injection in an n-type bar held at the stated temperature; the excess holes diffuse with D = mu kB T/e and recombine with the stated lifetime; there is no electric field along the bar, the side faces lose no carriers, and the bar is far longer than the diffusion length, so the excess falls off as exp(-x/L) with L = sqrt(D tau).", "modelling", ("mu", "tau", "T", "kB", "e")),
         Assumption("A-probe", "The light falls only on the end face and holds the excess there fixed in the steady state; the probe is small, does not disturb the carriers and stays on the bar at its distance from the lit face.", "boundary_condition", ("x",))),
        _spec("A long bar of n-type silicon lies in a dark box and is held at {T} K. A steady light falls on its end face only and holds the excess density of holes just inside that face at a fixed value, far below the density of the donors. The holes diffuse along the bar and recombine with the lifetime τ = {tau} μs; "
              "there is no electric field along the bar, its side faces lose no carriers, and the bar is far longer than the distance over which the excess dies out. The diffusion coefficient of the holes follows the Einstein relation D = μ kB T / e, with the hole mobility μ = {mu} cm²/(V s), kB = {kB} J/K and e = {e} C, "
              "a square centimetre being a ten-thousandth of a square metre. In the steady state the excess density falls off along the bar as exp(−x / L), where x is the distance from the lit end face and L is the square root of D τ. A small probe that does not disturb the carriers rests on the bar; "
              "when today's session begins it is {x} μm from the lit end face, and the light is not yet switched on.",
              "What is the excess density of holes at the probe, as a percentage of that just inside the lit end face, counting the probe where it stands while the light is on?",
              "excess density of holes at the probe as a percentage of that at the lit end face", "percent",
              "A separate bar B under another light has {v} {u} of its excess at its probe, but it is unrelated to this bar.",
              "A reference bar B has {v} {u} of its excess at its probe.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffusion.", "W", equivalent=None,
              formats={"mu": ".3g", "tau": ".3g", "T": ".3g", "kB": ".4g", "e": ".4g", "x": ".3g"}),
        ("x", 1.3), _solve_excess_fraction, 6,
        "the steady diffusion equation D p'' = p/tau solved numerically as a boundary-value problem along the bar and read at the probe, instead of the closed exponential",
        solver_rel_tol=1e-6,
        instances=({"mu": 450.0, "tau": 10.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "x": 150.0},
                   {"mu": 450.0, "tau": 5.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "x": 100.0},
                   {"mu": 480.0, "tau": 20.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "x": 200.0},
                   {"mu": 420.0, "tau": 8.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "x": 120.0}))


def s600_haynes_shockley_pulse_width_in_germanium() -> Structure:
    return Structure(
        "S600", "Width of a drifting pulse of holes when its peak reaches the collector in a Haynes-Shockley experiment on germanium", "solid state",
        "haynes_shockley_drift_time_einstein_diffusion_gaussian_spread_full_width_half_maximum_collector_moved_farther",
        (_in("V", "voltage", "V", "voltage of the supply across the end contacts of the bar", 20.0, (10.0, 40.0)),
         _in("L", "length", "mm", "length of the bar between its end contacts", 25.0, (20.0, 40.0)),
         _in("mu", "mobility", "cm^2/(V*s)", "mobility of the holes in the germanium", 1900.0, (1800.0, 2000.0), provenance="assumed"),
         _in("T", "temperature", "K", "temperature at which the bar is held", 300.0, (290.0, 310.0)),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("d", "length", "mm", "distance of the collector beyond the injector along the bar when today's session begins", 5.0, (3.0, 8.0)),
         _co("E", "electric_field", "V/m", "electric field along the bar", "V/L"),
         _co("v", "speed", "m/s", "drift speed of the holes", "mu*E"),
         _co("t", "time", "μs", "time for the peak of the pulse to drift from the injector to the collector", "d/v"),
         _co("D", "diffusivity", "cm^2/s", "diffusion coefficient of the holes", "mu*kB*T/e"),
         _co("FW", "length", "mm", "full width at half maximum of the distribution of the holes along the bar when its peak reaches the collector", "2*sqrt(2*log(2))*sqrt(2*D*t)")),
        "FW",
        (Assumption("A-pulse", "The holes are injected as a thin sheet across the bar in a time short beside the drift time and in a number small beside the electrons, so the field stays uniform; the sheet drifts at mu E and spreads by diffusion into a Gaussian of variance 2 D t, D = mu kB T/e; recombination lowers its height but not its shape.", "modelling", ("mu", "T", "kB", "e")),
         Assumption("A-bar", "The supply holds its voltage across the end contacts, so the field along the bar is V/L; the bar is held at the stated temperature, the injector is close to the end from which the holes start, and the collector, which does not disturb the holes, stays on the bar at its distance beyond the injector.", "boundary_condition", ("V", "L", "d"))),
        _spec("In a Haynes–Shockley experiment a bar of n-type germanium, {L} mm long and held at {T} K, has a supply of {V} V across its end contacts, so the electric field E along the bar is uniform. A short, weak pulse of holes is injected at a point contact close to one end, as a thin sheet across the bar, and the holes drift along the bar towards a collector point contact at the speed μ E, "
              "with the hole mobility μ = {mu} cm²/(V s), a square centimetre being a ten-thousandth of a square metre. While it drifts, the sheet spreads along the bar by diffusion into a Gaussian distribution whose variance is two D t at the time t after the injection, with D = μ kB T / e, kB = {kB} J/K and e = {e} C; "
              "recombination lowers the height of the pulse but does not change its shape, and the collector does not disturb the holes. The full width at half maximum of a Gaussian is two times the square root of two ln two times its standard deviation. "
              "When today's session begins the collector is {d} mm beyond the injector along the bar, and no pulse has been injected.",
              "What is the full width at half maximum of the distribution of the holes along the bar at the instant its peak reaches the collector, counting the collector where it stands while the pulse travels?",
              "full width at half maximum of the pulse of holes when its peak reaches the collector", "mm",
              "A separate pulse B in another bar is {v} {u} wide, but it is unrelated to this bar.",
              "A reference pulse B is {v} {u} wide.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the drift.", "W", equivalent="μm",
              formats={"V": ".3g", "L": ".3g", "mu": ".4g", "T": ".3g", "kB": ".4g", "e": ".4g", "d": ".3g"}),
        ("d", 1.3), _solve_haynes_shockley_width, 7,
        "the half-maximum points of the Gaussian of variance 2 D t found by bracketing, with the drift time from the drift speed, instead of the closed factor two times the square root of two ln two",
        solver_rel_tol=1e-9,
        instances=({"V": 20.0, "L": 25.0, "mu": 1900.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "d": 5.0},
                   {"V": 30.0, "L": 30.0, "mu": 1900.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "d": 6.0},
                   {"V": 15.0, "L": 20.0, "mu": 1850.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "d": 4.0},
                   {"V": 25.0, "L": 35.0, "mu": 1900.0, "T": 300.0, "kB": 1.381e-23, "e": 1.602e-19, "d": 7.0}))


ALL = (s591_hall_voltage_of_a_silicon_plate_on_a_current_source, s592_forward_current_of_an_ideal_silicon_diode, s593_resistance_of_a_pure_germanium_sensor_in_a_bath,
       s594_capacitance_of_a_reverse_biased_silicon_junction, s595_charge_from_a_photodiode_in_a_planned_exposure, s596_hall_angle_of_a_germanium_bar_in_an_electromagnet,
       s597_built_in_potential_of_a_silicon_junction_on_a_heated_stage, s598_mean_free_path_of_electrons_in_a_copper_wire_in_a_bath, s599_excess_holes_at_a_probe_on_a_bar_lit_at_its_end,
       s600_haynes_shockley_pulse_width_in_germanium)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S591": "introductory", "S592": "introductory", "S593": "introductory", "S594": "intermediate", "S595": "intermediate",
    "S596": "intermediate", "S597": "upper-university", "S598": "upper-university", "S599": "upper-university", "S600": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S591": _plan(
        "S591",
        "With every donor ionised and the electrons the only carriers, the electron density is the donor density; the Hall coefficient is 1/(n e) and the Hall voltage R_H I B/t. Find the Hall coefficient, then the voltage.",
        {"RH": ("Hall coefficient, R_H = 1/(n e)", "One kind of carrier, of density n = ND and charge e."),
         "VH": ("Hall voltage, V_H = R_H I B / t", "The stated Hall law with the current along the plate and the field across its thickness.")},
        "A larger current through the plate gives a Hall voltage larger in proportion."),
    "S592": _plan(
        "S592",
        "The ideal diode law gives the current from the forward voltage, the saturation current and the thermal voltage kB T/e. Find the thermal voltage, then the current.",
        {"VT": ("Thermal voltage, V_T = kB T / e", "The Boltzmann constant times the held temperature over the elementary charge."),
         "Id": ("Forward current, I = Is (exp(V/V_T) - 1)", "The ideal diode law with the whole supply voltage across the junction.")},
        "Each further thermal voltage of forward bias multiplies the current by about e, so a few tens of millivolts raise it several times."),
    "S593": _plan(
        "S593",
        "The resistance of the intrinsic element scales with the Boltzmann factor of half the gap: R = R0 exp(Eg (T0 - T)/(2 kB T T0)). Find the exponent, then the resistance.",
        {"x": ("Exponent, x = Eg (T0 - T)/(2 kB T T0)", "Half the gap over kB, times the difference of the reciprocal temperatures 1/T - 1/T0."),
         "Rs": ("Resistance, R = R0 exp(x)", "The stated law for the pure germanium.")},
        "A warmer bath excites more carriers across the gap, so the resistance falls steeply."),
    "S594": _plan(
        "S594",
        "The built-in potential follows from the doping and the intrinsic density; the depletion width from the total potential across the layer; the capacitance is that of a parallel-plate layer of that width. Find the built-in potential, the width, then the capacitance.",
        {"Vbi": ("Built-in potential, Vbi = (kB T/e) ln(NA ND/ni^2)", "The equality of the Fermi levels on the two sides of the abrupt junction."),
         "W": ("Depletion width, W = sqrt(2 eps (Vbi + VR)(NA + ND)/(e NA ND))", "Poisson's equation across the two depleted layers with charge balance."),
         "Cj": ("Capacitance, C = eps A / W", "For a small signal the depleted layer acts as a parallel-plate capacitor of width W.")},
        "A larger reverse bias widens the depleted layer as the square root of the total potential, so the capacitance falls."),
    "S595": _plan(
        "S595",
        "Each photon carries hc/lambda; the beam power over that energy is the number of photons each second; the charge is the quantum efficiency times e times that rate times the exposure. Find the photon energy, the photon rate, then the charge.",
        {"Ep": ("Photon energy, E = h c / lambda", "The energy of one photon of the laser light."),
         "Np": ("Photon rate on the diode, N = P / E", "The steady power that falls on the diode divided by the energy of one photon."),
         "Q": ("Charge delivered, Q = eta e N t", "Each arriving photon gives one collected electron with the probability eta, for the whole exposure.")},
        "A longer exposure collects more charge in proportion to its length."),
    "S596": _plan(
        "S596",
        "The field is proportional to the coil current; the electrons drift at mu E along the bar, and the transverse field v B that balances the magnetic force is mu B times E, so the tangent of the Hall angle is mu B. Find the field, the tangent, then the angle.",
        {"B": ("Field of the magnet, B = k Im", "The field is proportional to the coil current."),
         "th": ("Tangent of the Hall angle, tan(theta) = mu B", "The transverse field v B with v = mu E is mu B times the field E along the bar."),
         "ang": ("Hall angle, theta = arctan(mu B)", "The angle of the total field from the length of the bar.")},
        "A larger coil current raises the field and the Hall angle; the electron density does not enter."),
    "S597": _plan(
        "S597",
        "The effective densities of states grow as T^(3/2); they give the intrinsic density with the Boltzmann factor of the gap; the built-in potential is the thermal voltage times the logarithm of NA ND/ni^2. Find Nc and Nv at the temperature of the stage, ni, the thermal voltage, then the built-in potential.",
        {"Nc": ("Conduction-band density of states, Nc = Nc0 (T/T0)^(3/2)", "The stated three-halves-power law."),
         "Nv": ("Valence-band density of states, Nv = Nv0 (T/T0)^(3/2)", "The same law for the valence band."),
         "ni": ("Intrinsic density, ni = sqrt(Nc Nv) exp(-Eg/(2 kB T))", "From ni^2 = Nc Nv exp(-Eg/(kB T)) with Eg in joules, e times the gap in volts."),
         "VT": ("Thermal voltage, V_T = kB T / e", "The Boltzmann constant times the temperature over the elementary charge."),
         "Vbi": ("Built-in potential, Vbi = V_T ln(NA ND / ni^2)", "The equality of the Fermi levels on the two sides.")},
        "A warmer stage raises the intrinsic density steeply, so the built-in potential falls."),
    "S598": _plan(
        "S598",
        "The stated proportionality gives the resistivity at the bath temperature; the Drude law gives the collision time; the free-electron model gives the Fermi wave number and speed; the mean free path is the speed times the time. Find the resistivity, the collision time, kF, vF, then the path.",
        {"rho": ("Resistivity, rho = rho0 T / T0", "The stated proportionality to the absolute temperature."),
         "tau": ("Collision time, tau = m / (n e^2 rho)", "From sigma = n e^2 tau / m with sigma = 1/rho."),
         "kF": ("Fermi wave number, kF = (3 pi^2 n)^(1/3)", "The free-electron gas with two spin states per wave vector."),
         "vF": ("Fermi speed, vF = hbar kF / m", "The speed of the electrons at the Fermi surface."),
         "lmf": ("Mean free path, l = vF tau", "The electrons that carry the current move at the Fermi speed between collisions.")},
        "A warmer bath raises the resistivity, shortening the collision time and the mean free path."),
    "S599": _plan(
        "S599",
        "The Einstein relation gives the diffusion coefficient from the mobility; the diffusion length is sqrt(D tau); the steady excess falls off as exp(-x/L). Find the thermal voltage, D, L, then the percentage.",
        {"VT": ("Thermal voltage, V_T = kB T / e", "The Boltzmann constant times the held temperature over the elementary charge."),
         "D": ("Diffusion coefficient, D = mu V_T", "The Einstein relation D = mu kB T / e."),
         "Lp": ("Diffusion length, L = sqrt(D tau)", "The steady diffusion equation D p'' = p/tau has the decay length sqrt(D tau)."),
         "f": ("Percentage at the probe, 100 exp(-x/L)", "The steady excess on a long bar with no field falls off exponentially from the lit face.")},
        "A probe farther from the lit face sees exponentially less of the excess."),
    "S600": _plan(
        "S600",
        "The field V/L drives the holes at mu E, so the peak reaches the collector after d/v; diffusion with D = mu kB T/e spreads the sheet into a Gaussian of variance 2 D t, whose full width at half maximum is 2 sqrt(2 ln 2) sqrt(2 D t). Find the field, the speed, the time, D, then the width.",
        {"E": ("Field along the bar, E = V / L", "The supply holds V across the uniform bar."),
         "v": ("Drift speed of the holes, v = mu E", "The holes drift at the mobility times the field."),
         "t": ("Drift time to the collector, t = d / v", "The peak moves from the injector to the collector at the drift speed."),
         "D": ("Diffusion coefficient, D = mu kB T / e", "The Einstein relation between diffusion and mobility."),
         "FW": ("Width, FWHM = 2 sqrt(2 ln 2) sqrt(2 D t)", "A sheet spreading by diffusion is a Gaussian of variance 2 D t.")},
        "A collector farther along gives the pulse longer to spread, so the width grows as the square root of the distance."),
}
