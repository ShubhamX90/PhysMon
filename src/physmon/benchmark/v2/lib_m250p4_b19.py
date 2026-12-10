"""M500 phase 4, batch b19: ten new DECOY-v2 structures S581 to S590 in atomic physics (the photons that a hydrogen discharge lamp sends out each second in a Balmer line, the X-ray power of a tube from its beam current, the radio-frequency resonance between the Zeeman sublevels of an atomic level, the ratio of the intensities of the pi and sigma components of a normal Zeeman triplet seen at an angle to the field, the lowest tube voltage at which a crystal reflects X-rays in second order, the number of hydrogen atoms in the level n = 2 for every million in the level n = 1 in a hot gas, the percentage by which the field of a Helmholtz pair raises the frequency of a transition between Zeeman sublevels of the two fine-structure levels of hydrogen, the arc between the Kalpha lines of two neighbouring elements on a Bragg spectrometer by Moseley's law, the distance on a screen between a hydrogen line and the nearly coincident line of the helium ion behind a grating, and the cycles of the quantum beat of the two fine-structure levels of an ion that has flown from a foil to a viewing slot), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b18.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the photons from the power sent out in the line integrated over a second; the power from the energy of the beam integrated in time; the resonance frequency from the Lande factor of the vector model, the product of the orbital and spin g factors with the projections of the angular momenta on the total angular momentum; the intensities of the components from the radiation of an oscillating dipole along the axis and of a rotating dipole in the plane at right angles to it; the lowest voltage from the root of Bragg's law for the second-order wavelength; the numbers of atoms from the explicit level energies and statistical weights; the shift of the frequency from the field of the two coils found by integrating the law of Biot and Savart round each loop, the Dirac energies of the two fine-structure levels and the vector-model g factors; the arc from the Bragg angle found by root finding for each line; the spots on the screen from the reduced mass of each atom or ion and the grating angle found by root finding; the cycles of the beat from the phase integrated along the flight), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the laws of the spectral lines with the Rydberg constants used, the efficiency law of the tube with its constant, the weak-field regime of the Zeeman effect with the Lande factor and the Bohr magneton, the angular distributions of the three components, Moseley's law with its screening constant, Duane and Hunt's law with the constants used, Bragg's law with the order, the statistical weights of the levels, the formula of the fine-structure splitting, the geometry of the spectrometers) is stated in the problem text, with every constant given the value that the solver uses.

Atomic physics is the topic: spectra, fine structure, the Zeeman effect, X-rays and Moseley's law. The batch avoids the programs of S74 (recoil speed of an atom emitting a photon), S79 (Bragg angle of the shortest X-ray wavelength), S273 (muonic capture into a Bohr level), S274 (outer components of the anomalous Zeeman pattern of D2), S353 (speed of an electron freed by X-rays from an ion), S358 (K-alpha photons through a foil), S365 (the lowest normal Zeeman component), S560 (Doppler width of the Balmer-alpha line), the quantum structures of b15 and b16 (including the linear Stark effect of S553 and the Stern-Gerlach beams of S551) and the particle structures of b18.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S581, S582, S583 introductory (two relations); S584, S585, S586 intermediate (three relations); S587, S588, S589, S590 upper-university (six, five, five and four relations).
Relations (computed nodes): S581 2, S582 2, S583 2, S584 3, S585 3, S586 3, S587 6, S588 5, S589 5, S590 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    volt, tesla, ampere = dm.UNITS["V"].dim, dm.UNITS["T"].dim, dm.UNITS["A"].dim
    kelvin = dm.UNITS["K"].dim
    qe = dm.UNITS["eV"].factor
    extra = (("aJ", energy, 1e-18),
             ("PHz", time ** -1, 1e15),
             ("ppb", dm.DIMLESS, 1e-9),
             ("1/GV", volt ** -1, 1e-9),
             ("mT/A", tesla / ampere, 1e-3),
             ("eV/K", energy / kelvin, qe),
             ("eV/T", energy / tesla, qe),
             ("J/T", energy / tesla, 1.0),
             ("μeV", energy, qe * 1e-6),
             ("ppm", dm.DIMLESS, 1e-6),
             ("percent", dm.DIMLESS, 1e-2),
             ("1/μm", length ** -1, 1e6),
             ("μT*m/A", dm.UNITS["T*m/A"].dim, 1e-6))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _lande_vector_model(orbital: float, spin: float, total: float) -> float:
    # The vector model: g = (g_L <L.J> + g_S <S.J>)/(J(J+1)) with g_L = 1, g_S = 2 and the projections <L.J>, <S.J> from the law of cosines.
    j2 = total * (total + 1.0)
    l_dot_j = 0.5 * (j2 + orbital * (orbital + 1.0) - spin * (spin + 1.0))
    s_dot_j = 0.5 * (j2 + spin * (spin + 1.0) - orbital * (orbital + 1.0))
    return (1.0 * l_dot_j + 2.0 * s_dot_j) / j2


def _solve_balmer_photon_rate(n, r_h, h, c, f, p):
    # The wavelength of the line from the Rydberg formula, the photon energy h c/lambda, and the photons sent out in one second from d(photons)/dt = f P/E integrated over that second.
    wavelength = 1.0 / (r_h * (0.25 - 1.0 / (n * n)))
    energy = h * c / wavelength
    sol = solve_ivp(lambda _t, y: (f * p / energy,), (0.0, 1.0), (0.0,), rtol=1e-12, atol=1e-6, method="DOP853")
    return float(sol.y[0, -1])


def _solve_xray_power(z, v, i, k):
    # The power of the beam is V I and the X-ray power is the efficiency k Z V times it; the energy sent out in one second from the power integrated over that second.
    beam = v * i
    sol = solve_ivp(lambda _t, y: (k * z * v * beam,), (0.0, 1.0), (0.0,), rtol=1e-12, atol=1e-12, method="DOP853")
    return float(sol.y[0, -1])


def _solve_zeeman_resonance(l_q, s_q, j_q, k_field, i, mu_b, h):
    # The Lande factor from the vector model, the field from the current, and the frequency as the spacing g mu_B B of adjacent sublevels over h.
    g = _lande_vector_model(l_q, s_q, j_q)
    return float(g * mu_b * (k_field * i) / h)


def _solve_zeeman_intensity_ratio(theta):
    # A dipole d radiates per solid angle in proportion to |d|^2 - |d.n|^2; for the pi component d = z, for a sigma component d = (x + i y)/sqrt(2), and n = (sin theta, 0, cos theta).
    n = (math.sin(theta), 0.0, math.cos(theta))
    pi_dot = n[2] ** 2
    sigma_dot = n[0] ** 2 / 2.0
    pi_intensity = 1.0 - pi_dot
    sigma_intensity = 1.0 - sigma_dot
    return float(pi_intensity / sigma_intensity)


def _solve_second_order_voltage(d, theta, h, c, e):
    # The wavelength reflected in second order is the root of Bragg's law 2 d sin(theta) - 2 lambda = 0; the tube must be able to make it, so e V = h c/lambda.
    wavelength = brentq(lambda lam: 2.0 * d * math.sin(theta) - 2.0 * lam, 1e-3 * d, 4.0 * d, xtol=1e-30, rtol=1e-14)
    return float(h * c / (e * wavelength))


def _solve_level_population_ratio(t, ry, k_b):
    # The numbers in the two levels are proportional to the statistical weight 2 n^2 times exp(-E_n/(k T)), with E_n = -Ry/n^2; the ratio of the level n = 2 to the level n = 1.
    def weight(n):
        return 2.0 * n * n * math.exp(ry / (n * n) / (k_b * t))

    return float(weight(2) / weight(1))


def _solve_helmholtz_fine_zeeman_shift(n, lq, i, turns, radius, mu0, mu_b, ry, alpha):
    # The field at the centre from the law of Biot and Savart integrated round the circumference of each loop of the pair; the Dirac energy of each fine-structure level, E(n, j) = -(Ry/n^2)(1 + alpha^2/n^2 (n/(j + 1/2) - 3/4)); the Lande factors from the vector model; the transition energy at the field over its value at zero field, minus one.
    def loop_field(z):
        value, _ = quad(lambda phi: radius * radius / (radius * radius + z * z) ** 1.5, 0.0, 2.0 * math.pi, epsabs=0.0, epsrel=1e-13)
        return mu0 * turns * i / (4.0 * math.pi) * value

    field = loop_field(radius / 2.0) + loop_field(-radius / 2.0)

    def level(j):
        return -(ry / (n * n)) * (1.0 + alpha ** 2 / (n * n) * (n / (j + 0.5) - 0.75))

    j_up, j_low = lq + 0.5, lq - 0.5
    g_up, g_low = _lande_vector_model(lq, 0.5, j_up), _lande_vector_model(lq, 0.5, j_low)
    zero_field = level(j_up) - level(j_low)
    in_field = zero_field + (g_up * j_up - g_low * j_low) * mu_b * field
    return float(in_field / zero_field - 1.0)


def _solve_kalpha_arc(z, ry, hc, d, arm):
    # Moseley's law written for the wavenumber, 1/lambda = (3/4)(Ry/hc)(Z - 1)^2, the Bragg angle of each line as the root of 2 d sin(theta) - lambda = 0, and the arc as the arm times twice the difference of the two glancing angles.
    def angle(atomic_number):
        wavelength = hc / (0.75 * ry * (atomic_number - 1.0) ** 2)
        return brentq(lambda t: 2.0 * d * math.sin(t) - wavelength, 1e-6, math.pi / 2.0 - 1e-6, xtol=1e-15, rtol=1e-14)

    return float(arm * 2.0 * (angle(z) - angle(z + 1.0)))


def _solve_helium_ion_coincidence(nu, r_inf, m_e, m_p, m_he, d, distance):
    # The Rydberg constant of each atom from its reduced mass, R = R_inf mu/m_e with mu = m_e M/(m_e + M); the wavelengths from 1/lambda = R Z^2 (1/n_lo^2 - 1/n_up^2); the first-order angle as the root of d sin(theta) = lambda; the spots on the screen at L tan(theta).
    def rydberg(mass):
        return r_inf * (m_e * mass / (m_e + mass)) / m_e

    lam_h = 1.0 / (rydberg(m_p) * (1.0 / 4.0 - 1.0 / (nu * nu)))
    lam_he = 1.0 / (4.0 * rydberg(m_he) * (1.0 / 16.0 - 1.0 / (2.0 * nu) ** 2))

    def spot(wavelength):
        theta = brentq(lambda t: d * math.sin(t) - wavelength, 1e-6, math.pi / 2.0 - 1e-6, xtol=1e-15, rtol=1e-14)
        return distance * math.tan(theta)

    return float(spot(lam_h) - spot(lam_he))


def _solve_quantum_beat_cycles(z, n, lq, ry, alpha, h, v, x):
    # The Dirac energies of the two fine-structure levels of the ion, E(n, j) = -(Z^2 Ry/n^2)(1 + (Z alpha)^2/n^2 (n/(j + 1/2) - 3/4)), the beat frequency from their difference, and the phase from d(phase)/dt = frequency integrated over the flight time x/v.
    def level(j):
        return -(z * z * ry / (n * n)) * (1.0 + (z * alpha) ** 2 / (n * n) * (n / (j + 0.5) - 0.75))

    frequency = (level(lq + 0.5) - level(lq - 0.5)) / h
    sol = solve_ivp(lambda _t, y: (frequency,), (0.0, x / v), (0.0,), rtol=1e-12, atol=1e-6, method="DOP853")
    return float(sol.y[0, -1])


# --- structures ---------------------------------------------------------------------------------------------------------------


def s581_balmer_line_photon_rate_of_a_discharge_lamp() -> Structure:
    return Structure(
        "S581", "Number of photons that a hydrogen discharge lamp sends out each second in one Balmer line", "atomic physics",
        "hydrogen_balmer_line_photon_energy_from_rydberg_formula_photon_emission_rate_from_light_power_supply_setting_turned_up",
        (_in("n", "quantum_number", "1", "number of the upper level of the Balmer line", 4.0, (3.0, 6.0)),
         _in("RH", "wavenumber", "1/μm", "Rydberg constant of hydrogen, with the finite mass of the proton included, a stated constant", 10.9678, (10.9, 11.0), provenance="assumed"),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.6e-34, 6.7e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("f", "ratio", "1", "fraction of the electrical power of the lamp that is sent out as light of the line", 0.0030, (0.002, 0.005)),
         _in("P", "power", "W", "setting of the supply of the lamp, the electrical power that the lamp takes while lit, when today's session begins", 18.0, (10.0, 30.0)),
         _co("E", "energy", "aJ", "energy of one photon of the line", "h*c*RH*(1/4 - 1/n**2)"),
         _co("N", "rate", "PHz", "number of photons that the lamp sends out in the line each second", "f*P/E")),
        "N",
        (Assumption("A-line", "The line is the one made when the hydrogen atoms go from the level of number n to the level 2, with 1/lambda = RH (1/2^2 - 1/n^2) for the stated Rydberg constant, which already contains the finite mass of the proton; every photon of the line has the energy h c/lambda "
                              "and the stated Planck constant and speed of light.", "modelling", ("n", "RH", "h", "c")),
         Assumption("A-power", "A steady fraction f of the electrical power taken by the lamp is sent out as light of this line, whatever the power; the lamp takes the whole of the setting of its supply while it is lit, so that a supply turned up by a further power "
                               "adds that power to the setting.", "boundary_condition", ("f", "P"))),
        _spec("A hydrogen discharge lamp sends out light in the Balmer line made when its hydrogen atoms go from the level of number n = {n} to the level of number two. For hydrogen atoms the reciprocal of the wavelength of the line is the Rydberg constant {RH} μm⁻¹, "
              "which already includes the finite mass of the proton, times the difference of one over two squared and one over n squared, and every photon of the line has the energy h c divided by that wavelength, with h = {h} J s and c = {c} m/s. A steady fraction {f} of the electrical power that the lamp takes "
              "is sent out as light of this line, whatever the power, and the lamp takes the whole of the setting of its supply while it is lit. When today's session begins the supply of the lamp is set to {P} W, and the lamp is not yet lit.",
              "How many photons does the lamp send out in the line each second, counting the supply as it is set while the lamp is lit?",
              "number of photons that the lamp sends out in the line each second", "PHz",
              "A separate lamp B of another gas sends out {v} {u} of photons, but it is unrelated to this hydrogen.",
              "A reference lamp B sends out {v} {u} of photons.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the light of the line.", "W", equivalent="Hz",
              formats={"n": ".0f", "RH": ".6g", "h": ".4g", "c": ".4g", "f": ".3g", "P": ".3g"}),
        ("P", 1.3), _solve_balmer_photon_rate, 6,
        "the photon energy from the wavelength of the Rydberg formula as h c over the wavelength, and the photons sent out in one second from d(photons)/dt = f P/E integrated numerically over that second, instead of the closed quotient",
        solver_rel_tol=1e-9,
        instances=({"n": 4.0, "RH": 10.9678, "h": 6.626e-34, "c": 2.998e8, "f": 0.0030, "P": 18.0},
                   {"n": 3.0, "RH": 10.9678, "h": 6.626e-34, "c": 2.998e8, "f": 0.0040, "P": 12.0},
                   {"n": 5.0, "RH": 10.9678, "h": 6.626e-34, "c": 2.998e8, "f": 0.0025, "P": 25.0},
                   {"n": 6.0, "RH": 10.9678, "h": 6.626e-34, "c": 2.998e8, "f": 0.0035, "P": 15.0}))


def s582_xray_tube_power_from_the_beam_current() -> Structure:
    return Structure(
        "S582", "Power that an X-ray tube sends out as X-rays at a steady voltage and beam current", "atomic physics",
        "xray_tube_efficiency_proportional_to_atomic_number_and_voltage_times_beam_power_beam_current_turned_up",
        (_in("Z", "atomic_number", "1", "atomic number of the anode", 74.0, (20.0, 80.0)),
         _in("V", "voltage", "kV", "voltage of the tube, the same for every electron, throughout today's session", 70.0, (30.0, 120.0)),
         _in("I", "current", "mA", "beam current of the tube when today's session begins", 8.0, (2.0, 20.0)),
         _in("k", "efficiency_constant", "1/GV", "constant of the efficiency law of the tube, a stated constant", 1.1, (0.9, 1.3), provenance="assumed"),
         _co("eta", "ratio", "1", "fraction of the electrical power of the beam that is sent out as X-rays", "k*Z*V"),
         _co("Px", "power", "W", "power that the tube sends out as X-rays", "eta*V*I")),
        "Px",
        (Assumption("A-efficiency", "The electrons all reach the anode with the energy e V for the stated steady voltage, and the beam carries the electrical power V I; the tube turns the fraction k Z V of that power into X-rays, V being in volts and k the stated constant, "
                                    "and the rest becomes heat in the anode.", "modelling", ("Z", "V", "k")),
         Assumption("A-current", "The beam current is steady while the tube runs, and the voltage stays at its value when the current is turned up by a further current.", "boundary_condition", ("I", "V"))),
        _spec("An X-ray tube has an anode of atomic number {Z}, and its electrons reach the anode at a steady tube voltage of {V} kV, the same for every electron throughout today's session. The electron beam carries the electrical power equal to the tube voltage times the beam current, "
              "and the tube turns a fraction k Z V of that power into X-rays, where V is the tube voltage measured in gigavolts and k = {k} GV⁻¹; the rest of the power becomes heat in the anode. The beam current is steady while the tube runs. When today's session begins the beam current is set to {I} mA, "
              "and the tube is not yet switched on.",
              "What power does the tube send out as X-rays, counting the beam current as it stands while the tube runs?",
              "power that the tube sends out as X-rays", "W",
              "A separate tube B of another make sends out {v} {u} of X-rays, but it is unrelated to this anode.",
              "A reference tube B sends out {v} {u} of X-rays.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the X-rays.", "Hz", equivalent="mW",
              formats={"Z": ".0f", "V": ".3g", "I": ".3g", "k": ".3g"}),
        ("I", 1.3), _solve_xray_power, 4,
        "the energy sent out as X-rays in one second from the beam power V I times the efficiency k Z V, integrated numerically over that second, instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"Z": 74.0, "V": 70.0, "I": 8.0, "k": 1.1},
                   {"Z": 42.0, "V": 35.0, "I": 12.0, "k": 1.1},
                   {"Z": 29.0, "V": 30.0, "I": 20.0, "k": 1.0},
                   {"Z": 74.0, "V": 100.0, "I": 5.0, "k": 1.2}))


def s583_zeeman_resonance_frequency_of_an_atomic_level() -> Structure:
    return Structure(
        "S583", "Radio frequency that resonates with the spacing of adjacent Zeeman sublevels of an atomic level in the field of an electromagnet", "atomic physics",
        "weak_field_zeeman_landé_factor_adjacent_sublevel_spacing_radio_frequency_resonance_magnet_current_turned_up",
        (_in("L", "quantum_number", "1", "orbital quantum number of the level", 1.0, (1.0, 2.0)),
         _in("S", "quantum_number", "1", "spin quantum number of the level", 0.5, (0.4, 0.6)),
         _in("J", "quantum_number", "1", "total quantum number of the level", 1.5, (0.5, 2.5)),
         _in("kB", "field_per_current", "mT/A", "field at the atoms for each ampere of the current of the magnet", 45.0, (30.0, 60.0)),
         _in("I", "current", "A", "current of the magnet when today's session begins", 0.40, (0.2, 1.5)),
         _in("muB", "magnetic_moment", "J/T", "Bohr magneton, a stated constant", 9.274e-24, (9.2e-24, 9.3e-24), provenance="assumed"),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.6e-34, 6.7e-34), provenance="assumed"),
         _co("g", "ratio", "1", "Lande factor of the level", "1 + (J*(J + 1) + S*(S + 1) - L*(L + 1))/(2*J*(J + 1))"),
         _co("f", "frequency", "MHz", "frequency that resonates with the spacing of adjacent sublevels", "g*muB*kB*I/h")),
        "f",
        (Assumption("A-weak", "The field is weak enough for the Zeeman energy to be far below the fine-structure splitting, so that each sublevel of magnetic quantum number m lies g mu_B m B above the energy at zero field, with the Lande factor g of the level "
                              "(electron spin g factor 2) and the stated Bohr magneton; adjacent sublevels differ by g mu_B B, and the atoms are at rest.", "modelling", ("L", "S", "J", "muB")),
         Assumption("A-field", "The field at the atoms is proportional to the current of the magnet, with the stated field for each ampere and the same direction whatever the current, so that a current turned up by a further current adds that current to the current.", "boundary_condition", ("kB", "I", "h"))),
        _spec("The atoms of a vapour have a level of orbital quantum number L = {L}, spin quantum number S = {S} and total quantum number J = {J}. In a magnetic field B so weak that the Zeeman energy is far below the fine-structure splitting, each sublevel of magnetic quantum number m lies "
              "g μB m B above the energy of the level at zero field, with m running from −J to +J in steps of one, the Landé factor g equal to one plus the quotient of J times the sum of J and one, plus S times the sum of S and one, minus L times the sum of L and one, "
              "over twice J times the sum of J and one, for an electron spin g factor of two, and the Bohr magneton μB = {muB} J/T. "
              "Radio-frequency radiation of frequency f drives transitions between adjacent sublevels when h f equals the difference of their energies, with h = {h} J s. An electromagnet gives a field of {kB} mT at the atoms for every ampere of its current, always in the same direction. "
              "When today's session begins the magnet carries {I} A, and the radio-frequency source is not yet switched on.",
              "At what frequency does the radio-frequency radiation resonate with the spacing of adjacent sublevels, counting the magnet as it stands while the source runs?",
              "frequency that resonates with the spacing of adjacent sublevels", "MHz",
              "A separate oscillator B of another bench delivers {v} {u}, but it is unrelated to these atoms.",
              "A reference oscillator B delivers {v} {u}.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the resonance.", "W", equivalent="GHz",
              formats={"L": ".0f", "S": ".1f", "J": ".1f", "kB": ".3g", "I": ".3g", "muB": ".4g", "h": ".4g"}),
        ("I", 1.3), _solve_zeeman_resonance, 7,
        "the Lande factor from the vector model, the projections of the orbital and spin angular momenta on the total angular momentum, and the frequency as g mu_B B/h, instead of the closed formula of the Lande factor",
        solver_rel_tol=1e-9,
        instances=({"L": 1.0, "S": 0.5, "J": 1.5, "kB": 45.0, "I": 0.40, "muB": 9.274e-24, "h": 6.626e-34},
                   {"L": 1.0, "S": 0.5, "J": 0.5, "kB": 40.0, "I": 0.50, "muB": 9.274e-24, "h": 6.626e-34},
                   {"L": 2.0, "S": 0.5, "J": 1.5, "kB": 35.0, "I": 0.60, "muB": 9.274e-24, "h": 6.626e-34},
                   {"L": 2.0, "S": 0.5, "J": 2.5, "kB": 50.0, "I": 0.35, "muB": 9.274e-24, "h": 6.626e-34}))


def s584_zeeman_pi_sigma_intensity_ratio_at_a_viewing_angle() -> Structure:
    return Structure(
        "S584", "Ratio of the intensities of the pi component and one sigma component of a normal Zeeman triplet seen at an angle to the field", "atomic physics",
        "normal_zeeman_triplet_dipole_angular_distributions_pi_over_sigma_intensity_at_viewing_angle_telescope_swung_round",
        (_in("th", "angle", "deg", "angle between the line of sight of the telescope and the direction of the field when today's session begins", 30.0, (10.0, 45.0)),
         _co("Ip", "ratio", "1", "relative intensity of the pi component along the line of sight", "sin(th)**2"),
         _co("Is", "ratio", "1", "relative intensity of one sigma component along the line of sight", "(1 + cos(th)**2)/2"),
         _co("rt", "ratio", "1", "ratio of the intensity of the pi component to that of one sigma component", "Ip/Is")),
        "rt",
        (Assumption("A-triplet", "The three components of the normal Zeeman triplet, the pi component (change of the magnetic quantum number 0) and the two sigma components (changes +1 and -1), emit equal total powers; the power per unit solid angle at the angle theta to the field is proportional to "
                                 "sin^2(theta) for the pi component and to (1 + cos^2(theta))/2 for each sigma component, with one constant of proportionality for all three, as for an oscillating dipole along the field and a rotating dipole in the plane at right angles to it.", "modelling", ("th",)),
         Assumption("A-view", "The lamp is small, the light of each component reaches the telescope unabsorbed, the field stays where it is while the telescope is swung round the lamp in a vertical plane through the field, and the angle is that between the line of sight and the direction of the field.", "boundary_condition", ("th",))),
        _spec("A small discharge lamp stands in a uniform vertical magnetic field and sends out one spectral line, which the field splits into the three components of the normal Zeeman effect: a π component and two σ components, all three sending out the same total power in all directions. "
              "The power per unit solid angle that a component sends out at an angle θ to the direction of the field is, for the π component, proportional to sin²θ and, for each σ component, proportional to the sum of one and cos²θ, over two, with the same constant of proportionality for the three components. "
              "A telescope looks at the lamp along a line of sight in a vertical plane through the lamp and the field, and the light of each component reaches the telescope unabsorbed. When today's session begins the telescope stands on its arc with its line of sight "
              "at {th} degrees to the direction of the field, and the lamp is not yet lit.",
              "What is the ratio of the intensity of the π component to the intensity of one σ component along the line of sight, counting the telescope where it stands while the lamp burns?",
              "ratio of the intensity of the π component to that of one σ component", "1",
              "A separate triplet B in another lamp has an intensity ratio of {v}, but it is unrelated to this lamp.",
              "A reference triplet B has an intensity ratio of {v}.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the components.", "W", equivalent="1",
              formats={"th": ".3g"}),
        ("th", 1.3), _solve_zeeman_intensity_ratio, 1,
        "the intensity of each component from the radiation of an oscillating dipole, proportional to the square of the dipole minus the square of its projection on the direction of view, for a dipole along the field and a rotating dipole in the plane at right angles to it, instead of the closed forms in the angle",
        solver_rel_tol=1e-9,
        instances=({"th": 30.0}, {"th": 20.0}, {"th": 40.0}, {"th": 35.0}))


def s585_second_order_voltage_of_a_crystal_reflection() -> Structure:
    return Structure(
        "S585", "Lowest tube voltage at which a crystal reflects X-rays in second order at its glancing angle", "atomic physics",
        "bragg_first_order_wavelength_second_order_wavelength_half_duane_hunt_lowest_voltage_crystal_turned_further",
        (_in("d", "length", "pm", "distance between the reflecting planes of the crystal", 282.0, (200.0, 400.0)),
         _in("th", "angle", "deg", "glancing angle of the beam on the planes when today's session begins", 14.0, (8.0, 25.0)),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.6e-34, 6.7e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _co("l1", "length", "pm", "wavelength that the crystal reflects in first order", "2*d*sin(th)"),
         _co("l2", "length", "pm", "wavelength that the crystal reflects in second order", "l1/2"),
         _co("Vm", "voltage", "kV", "lowest tube voltage at which the tube can make the wavelength of the second order", "h*c/(e*l2)")),
        "Vm",
        (Assumption("A-bragg", "The crystal reflects in order m the wavelength that satisfies m lambda = 2 d sin(theta) at the glancing angle theta, it reflects every order that Bragg's law allows, and the stated Planck constant, speed of light and elementary charge are used.", "modelling", ("d", "th", "h", "c", "e")),
         Assumption("A-duane", "The tube makes a continuous spectrum with every wavelength down to the shortest wavelength lambda_min given by e V = h c/lambda_min and none below it, the characteristic lines of the anode being ignored; the crystal is turned about its axis in the sense that makes "
                               "the glancing angle larger when it is turned by a further angle, the counter following the reflected beam.", "boundary_condition", ("th",))),
        _spec("A narrow parallel beam of X-rays from a tube falls on a crystal whose reflecting planes are {d} pm apart, at a glancing angle of {th} degrees to the planes when today's session begins, and a counter that moves with the crystal always catches the beam reflected by the planes. "
              "The tube makes X-rays of every wavelength down to a shortest wavelength λmin that obeys e V = h c / λmin, where V is the tube voltage, e = {e} C, h = {h} J s and c = {c} m/s, and it makes none of shorter wavelength; the characteristic lines of its anode are ignored. "
              "The crystal reflects, in each whole order m, the wavelength λ that obeys m λ = twice d times the sine of the glancing angle θ, and it reflects every order that this law allows. The tube is not yet switched on.",
              "What is the lowest tube voltage at which the crystal can reflect X-rays in second order, counting the crystal at the angle it has while the tube runs?",
              "lowest tube voltage at which the crystal can reflect X-rays in second order", "kV",
              "A separate tube B in another spectrometer runs at {v} {u}, but it is unrelated to this crystal.",
              "A reference tube B runs at {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the reflection.", "Hz", equivalent="V",
              formats={"d": ".4g", "th": ".3g", "h": ".4g", "c": ".4g", "e": ".4g"}),
        ("th", 1.3), _solve_second_order_voltage, 5,
        "the second-order wavelength found as the root of Bragg's law for the order two by bracketing, and the voltage from e V = h c over that wavelength, instead of the closed product",
        solver_rel_tol=1e-8,
        instances=({"d": 282.0, "th": 14.0, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19},
                   {"d": 201.4, "th": 20.0, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19},
                   {"d": 314.0, "th": 12.0, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19},
                   {"d": 250.0, "th": 18.0, "h": 6.626e-34, "c": 2.998e8, "e": 1.602e-19}))


def s586_hydrogen_level_population_ratio_in_a_hot_gas() -> Structure:
    return Structure(
        "S586", "Number of hydrogen atoms in the level n = 2 for every million in the level n = 1 in a hot gas in thermal equilibrium", "atomic physics",
        "boltzmann_population_ratio_of_hydrogen_levels_statistical_weights_two_n_squared_gas_temperature_heated_further",
        (_in("T", "temperature", "K", "temperature of the gas, held steady, when today's session begins", 9000.0, (6000.0, 12000.0)),
         _in("Ry", "energy", "eV", "Rydberg energy of hydrogen, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("kB", "boltzmann_constant", "eV/K", "Boltzmann constant, a stated constant", 8.617e-5, (8.5e-5, 8.7e-5), provenance="assumed"),
         _co("dE", "energy", "eV", "energy of the level n = 2 above the level n = 1", "3*Ry/4"),
         _co("x", "ratio", "1", "energy difference of the two levels over the thermal energy", "dE/(kB*T)"),
         _co("ra", "ratio", "ppm", "number of atoms in the level n = 2 for every atom in the level n = 1", "4*exp(-x)")),
        "ra",
        (Assumption("A-boltzmann", "The gas is in thermal equilibrium at the stated temperature and the number of atoms in a level is proportional to the number of states of the level times exp(-E/(kB T)), the level n having 2 n^2 states with the spin counted, "
                                   "so that 8 states belong to n = 2 and 2 states to n = 1; the energy of the level n is -Ry/n^2 and the fine structure is ignored.", "modelling", ("Ry", "kB")),
         Assumption("A-held", "The temperature is held steady at the value it has when the observation starts, so that a gas that has been heated by a further temperature is at the stated temperature plus that further temperature.", "boundary_condition", ("T",))),
        _spec("Hydrogen atoms in a hot gas are in thermal equilibrium, at a temperature that is held steady and is {T} K when today's session begins. In equilibrium the number of atoms in a level is proportional to the number of states of the level times exp(−E / (kB T)), "
              "where E is the energy of the level and the spin is counted, so that the level of number n has twice n squared states. The energy of the level of number n is −Ry / n², with Ry = {Ry} eV, and kB = {kB} eV/K. The fine structure is ignored, "
              "and only the atoms in the lowest level and in the level of number two are compared.",
              "For every million atoms in the lowest level, how many atoms are in the level of number two, counting the gas at the temperature it holds while it is observed?",
              "number of atoms in the level n = 2 for every million atoms in the level n = 1", "ppm",
              "A separate gas B in another lamp has {v} {u} of atoms in its upper level, but it is unrelated to this gas.",
              "A reference gas B has {v} {u} of atoms in its upper level.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the levels of the gas.", "W", equivalent="ppb",
              formats={"T": ".4g", "Ry": ".5g", "kB": ".4g"}),
        ("T", 1.3), _solve_level_population_ratio, 3,
        "the numbers in the two levels from their statistical weights 2 n^2 and the Boltzmann factors of the explicit level energies -Ry/n^2, instead of the closed ratio of 4 exp(-3 Ry/(4 kB T))",
        solver_rel_tol=1e-9,
        instances=({"T": 9000.0, "Ry": 13.606, "kB": 8.617e-5},
                   {"T": 8000.0, "Ry": 13.606, "kB": 8.617e-5},
                   {"T": 11000.0, "Ry": 13.6, "kB": 8.62e-5},
                   {"T": 7000.0, "Ry": 13.606, "kB": 8.617e-5}))


def s587_hydrogen_fine_structure_microwave_frequency_in_a_helmholtz_field() -> Structure:
    return Structure(
        "S587", "Percentage by which the field of a Helmholtz pair raises the frequency of the transition between the outermost Zeeman sublevels of the two fine-structure levels of a hydrogen level", "atomic physics",
        "hydrogen_fine_structure_splitting_and_weak_field_zeeman_shift_of_top_sublevels_fractional_frequency_shift_helmholtz_pair_current_turned_up",
        (_in("n", "quantum_number", "1", "principal quantum number of the level", 2.0, (2.0, 3.0)),
         _in("l", "quantum_number", "1", "orbital quantum number of the level", 1.0, (1.0, 2.0)),
         _in("I", "current", "A", "current in each coil of the pair when today's session begins", 4.0, (1.0, 12.0)),
         _in("Nt", "number", "1", "number of turns of each coil", 400.0, (200.0, 600.0)),
         _in("Rc", "length", "cm", "radius of each coil, equal to the distance between the coils", 8.0, (5.0, 15.0)),
         _in("mu0", "permeability", "μT*m/A", "magnetic constant, a stated constant", 1.2566, (1.25, 1.26), provenance="assumed"),
         _in("muB", "magnetic_moment", "eV/T", "Bohr magneton, a stated constant", 5.788e-5, (5.7e-5, 5.8e-5), provenance="assumed"),
         _in("Ry", "energy", "eV", "Rydberg energy of hydrogen, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("al", "ratio", "1", "fine-structure constant, a stated constant", 7.297e-3, (7.2e-3, 7.4e-3), provenance="assumed"),
         _co("B", "magnetic_field", "mT", "field at the centre of the pair", "(4/5)**1.5*mu0*Nt*I/Rc"),
         _co("gu", "ratio", "1", "Lande factor of the level of total quantum number l + 1/2", "1 + ((l + 0.5)*(l + 1.5) + 0.75 - l*(l + 1))/(2*(l + 0.5)*(l + 1.5))"),
         _co("gl", "ratio", "1", "Lande factor of the level of total quantum number l - 1/2", "1 + ((l - 0.5)*(l + 0.5) + 0.75 - l*(l + 1))/(2*(l - 0.5)*(l + 0.5))"),
         _co("fs", "energy", "μeV", "energy of the fine-structure splitting at zero field", "al**2*Ry/(n**3*l*(l + 1))"),
         _co("zs", "energy", "μeV", "extra energy of the transition from the Zeeman shifts of the two sublevels", "(gu*(l + 0.5) - gl*(l - 0.5))*muB*B"),
         _co("pc", "ratio", "percent", "percentage by which the field raises the frequency of the transition above its value at zero field", "zs/fs")),
        "pc",
        (Assumption("A-fine", "The level of total quantum number j = l + 1/2 lies above the level j = l - 1/2 by alpha^2 Ry/(n^3 l (l + 1)) at zero field, for the stated constants, for a hydrogen atom of infinite nuclear mass with no other splitting; "
                              "the frequency of the transition at zero field is that splitting divided by the Planck constant.", "modelling", ("n", "l", "al", "Ry")),
         Assumption("A-weak", "The field is weak enough for the Zeeman energy to be far below the fine-structure splitting, so that each sublevel of magnetic quantum number m of a level of total quantum number j lies g mu_B m B above its zero-field energy, with the Lande factor g for an electron spin g factor of 2; "
                              "the transition joins the sublevel m = l - 1/2 of the level j = l - 1/2 to the sublevel m = l + 1/2 of the level j = l + 1/2, and its frequency is the energy difference over the Planck constant.", "modelling", ("muB",)),
         Assumption("A-coils", "The two coaxial coils are identical, their spacing equals their radius, and the same current flows through both in the same sense, so that the field at the centre is (4/5)^(3/2) mu0 N I/R, and the atoms are at the centre; a current turned up by a further current adds that "
                               "current to the current in each coil.", "boundary_condition", ("I", "Nt", "Rc", "mu0"))),
        _spec("A Helmholtz pair of two identical coaxial coils, each of {Nt} turns and of radius {Rc} cm, with a spacing equal to the radius and the same current in both coils in the same sense, gives at the centre between them the field B equal to four fifths to the power three halves, times μ₀ N I / R, "
              "with μ₀ = {mu0} μT m/A, N the number of turns of one coil, I the current and R the radius. Hydrogen atoms at the centre are in the level of principal quantum number n = {n} and orbital quantum number l = {l}, and the atom has an infinitely heavy nucleus and no other splitting. "
              "At zero field the level of total quantum number j = l plus one half lies above the level j = l minus one half by α² Ry divided by the product of n cubed, l and the sum of l and one, with α = {al} and Ry = {Ry} eV. In the weak field of the coils, for which the Zeeman energy is far below that splitting, "
              "each sublevel of magnetic quantum number m of a level of total quantum number j lies g μB m B above the energy of the level at zero field, with the Landé factor g equal to one plus the quotient of j times the sum of j and one, plus three quarters, minus l times the sum of l and one, over twice j times the sum of j and one, for an electron spin of one half and an electron spin g factor of two, and μB = {muB} eV/T. "
              "A microwave source drives the transition from the sublevel m = l minus one half of the level j = l minus one half to the sublevel m = l plus one half of the level j = l plus one half, and the frequency of the transition equals the difference of the two energies divided by the Planck constant; "
              "at zero field it is the splitting divided by the Planck constant. When today's session begins the current in each coil is {I} A, and the microwave source is not yet switched on.",
              "By what percentage does the field of the coils raise the frequency of that transition above its value at zero field, counting the coils as they stand while the source runs?",
              "percentage by which the field raises the frequency of the transition above its value at zero field", "percent",
              "A separate oscillator B of another bench has a frequency raised by {v} {u}, but it is unrelated to these atoms.",
              "A reference oscillator B has a frequency raised by {v} {u}.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the transition.", "W", equivalent="ppm",
              formats={"n": ".0f", "l": ".0f", "I": ".3g", "Nt": ".0f", "Rc": ".3g", "mu0": ".5g", "muB": ".4g", "Ry": ".5g", "al": ".4g"}),
        ("I", 1.3), _solve_helmholtz_fine_zeeman_shift, 9,
        "the field of the pair from the law of Biot and Savart integrated numerically round each loop, the Dirac energies of the two fine-structure levels, and the Lande factors from the vector model, instead of the closed formulas",
        solver_rel_tol=1e-8,
        instances=({"n": 2.0, "l": 1.0, "I": 4.0, "Nt": 400.0, "Rc": 8.0, "mu0": 1.2566, "muB": 5.788e-5, "Ry": 13.606, "al": 7.297e-3},
                   {"n": 2.0, "l": 1.0, "I": 3.0, "Nt": 300.0, "Rc": 10.0, "mu0": 1.2566, "muB": 5.788e-5, "Ry": 13.606, "al": 7.297e-3},
                   {"n": 3.0, "l": 1.0, "I": 1.5, "Nt": 300.0, "Rc": 6.0, "mu0": 1.2566, "muB": 5.788e-5, "Ry": 13.606, "al": 7.297e-3},
                   {"n": 2.0, "l": 1.0, "I": 5.0, "Nt": 500.0, "Rc": 12.0, "mu0": 1.2566, "muB": 5.788e-5, "Ry": 13.606, "al": 7.297e-3}))


def s588_kalpha_lines_of_two_neighbouring_elements_on_a_bragg_spectrometer() -> Structure:
    return Structure(
        "S588", "Distance along its circle that the counter of a Bragg spectrometer moves between the Kalpha lines of two neighbouring elements of an anode, from Moseley's law", "atomic physics",
        "moseley_kalpha_energies_of_two_neighbouring_elements_first_order_bragg_angles_counter_arc_between_lines_arm_lengthened",
        (_in("Z", "atomic_number", "1", "atomic number of the lighter of the two elements of the anode", 29.0, (24.0, 29.0)),
         _in("Ry", "energy", "eV", "Rydberg energy, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("hc", "energy_length", "eV*nm", "product of the Planck constant and the speed of light, a stated constant", 1239.84, (1239.0, 1241.0), provenance="assumed"),
         _in("d", "length", "nm", "distance between the reflecting planes of the crystal", 0.2014, (0.2, 0.3)),
         _in("Rm", "length", "cm", "distance of the counter from the axis of the crystal when today's session begins", 30.0, (15.0, 60.0)),
         _co("Ea", "energy", "keV", "photon energy of the Kalpha line of the lighter element", "0.75*Ry*(Z - 1)**2"),
         _co("Eb", "energy", "keV", "photon energy of the Kalpha line of the heavier element", "0.75*Ry*Z**2"),
         _co("ta", "angle", "deg", "glancing angle at which the crystal reflects the line of the lighter element in first order", "asin(hc/(2*d*Ea))"),
         _co("tb", "angle", "deg", "glancing angle at which the crystal reflects the line of the heavier element in first order", "asin(hc/(2*d*Eb))"),
         _co("s", "length", "mm", "distance along its circle that the counter moves between the two lines", "2*Rm*(ta - tb)")),
        "s",
        (Assumption("A-moseley", "The photon energy of the Kalpha line of an element of atomic number Z is (3/4) Ry (Z - 1)^2 (Moseley's law with the screening constant 1), and the energy and the wavelength obey E lambda = h c for the stated value; the anode emits the Kalpha line of each of its two elements and nothing else is recorded.", "modelling", ("Ry", "hc", "Z")),
         Assumption("A-spectrometer", "The crystal reflects each line in first order by Bragg's law lambda = 2 d sin(theta); the counter moves on a circle about the axis of the crystal and catches the reflected beam, whose direction makes the angle 2 theta with the incident beam, so that the arc is the radius times "
                                      "twice the difference of the glancing angles; a counter slid farther out along its arm adds the slide to the radius and leaves the crystal where it is.", "boundary_condition", ("d", "Rm"))),
        _spec("The anode of an X-ray tube is an alloy of two neighbouring elements, of atomic numbers {Z} and one more, and it emits the Kα line of each of them. By Moseley's law the photon energy of the Kα line of an element of atomic number Z is three quarters of Ry times (Z − one) squared, "
              "with Ry = {Ry} eV, and the photon energy E and the wavelength λ obey E λ = {hc} eV nm. A narrow parallel beam from the tube falls on a crystal whose reflecting planes are {d} nm apart, and the crystal is turned to reflect each line in first order in turn, by Bragg's law λ = twice d times the sine of θ, "
              "with θ the glancing angle. A counter on an arm swung about the axis of the crystal always catches the reflected beam, which makes an angle of twice θ with the incident beam, and when today's session begins the counter is {Rm} cm from the axis of the crystal. The tube is not yet switched on.",
              "What distance along its circle does the counter move between the position at which it catches the line of the lighter element and the position at which it catches the line of the heavier element, counting the counter at the distance from the axis that it has while the lines are recorded?",
              "distance along its circle that the counter moves between the two lines", "mm",
              "A separate counter B on another spectrometer moves {v} {u} between its two lines, but it is unrelated to this crystal.",
              "A reference counter B moves {v} {u} between its two lines.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the reflection.", "Hz", equivalent="cm",
              formats={"Z": ".0f", "Ry": ".5g", "hc": ".6g", "d": ".4g", "Rm": ".3g"}),
        ("Rm", 1.3), _solve_kalpha_arc, 5,
        "the Moseley wavenumber of each line, the glancing angle of each line as the root of Bragg's law by bracketing, and the arc as the radius times twice the difference of the angles, instead of the closed arcsine expressions",
        solver_rel_tol=1e-8,
        instances=({"Z": 29.0, "Ry": 13.606, "hc": 1239.84, "d": 0.2014, "Rm": 30.0},
                   {"Z": 26.0, "Ry": 13.606, "hc": 1239.84, "d": 0.2014, "Rm": 25.0},
                   {"Z": 24.0, "Ry": 13.606, "hc": 1239.84, "d": 0.282, "Rm": 40.0},
                   {"Z": 27.0, "Ry": 13.6, "hc": 1240.0, "d": 0.282, "Rm": 35.0}))


def s589_hydrogen_and_helium_ion_lines_behind_a_grating() -> Structure:
    return Structure(
        "S589", "Distance on a screen between the spot of a hydrogen line and the spot of the nearly coincident line of the helium ion behind a transmission grating", "atomic physics",
        "reduced_mass_rydberg_constants_of_hydrogen_and_helium_ion_nearly_coincident_lines_grating_spot_separation_screen_moved_back",
        (_in("nu", "quantum_number", "1", "number of the upper level of the hydrogen line, the lower level being 2", 3.0, (3.0, 6.0)),
         _in("Rinf", "wavenumber", "1/μm", "Rydberg constant for an infinitely heavy nucleus, a stated constant", 10.9737, (10.9, 11.0), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.1e-31, 9.12e-31), provenance="assumed"),
         _in("mp", "mass", "kg", "mass of the proton, a stated constant", 1.6726e-27, (1.67e-27, 1.68e-27), provenance="assumed"),
         _in("MH", "mass", "kg", "mass of the nucleus of the helium ion, a stated constant", 6.6447e-27, (6.6e-27, 6.7e-27), provenance="assumed"),
         _in("d", "length", "μm", "distance between neighbouring lines of the grating", 1.60, (1.5, 3.0)),
         _in("L", "length", "cm", "distance from the grating to the screen when today's session begins", 150.0, (80.0, 300.0)),
         _co("RH", "wavenumber", "1/μm", "Rydberg constant of hydrogen", "Rinf/(1 + me/mp)"),
         _co("RHe", "wavenumber", "1/μm", "Rydberg constant of the helium ion", "Rinf/(1 + me/MH)"),
         _co("lH", "length", "nm", "wavelength of the hydrogen line", "1/(RH*(1/4 - 1/nu**2))"),
         _co("lHe", "length", "nm", "wavelength of the line of the helium ion", "1/(4*RHe*(1/16 - 1/(2*nu)**2))"),
         _co("dy", "length", "mm", "distance on the screen between the two spots", "L*(tan(asin(lH/d)) - tan(asin(lHe/d)))")),
        "dy",
        (Assumption("A-rydberg", "For an atom or ion with one electron, nuclear charge Z and nuclear mass M, the wavelength of the transition from the level of number n_up to the level n_lo obeys 1/lambda = R Z^2 (1/n_lo^2 - 1/n_up^2) with R = R_inf/(1 + m_e/M) for the stated constants; "
                                "the hydrogen line is the one from n_up = nu to 2 and the line of the helium ion (Z = 2) the one from 2 nu to 4.", "modelling", ("nu", "Rinf", "me", "mp", "MH")),
         Assumption("A-grating", "The light of each line falls at right angles on the grating and goes on in first order by d sin(theta) = lambda to a flat screen parallel to the grating, the refractive index of the air being 1; the spots lie on the same side of the axis; a screen moved back along the axis "
                                 "adds the stretch to the distance and leaves the grating where it is.", "boundary_condition", ("d", "L"))),
        _spec("A discharge lamp contains hydrogen and helium. It sends out the hydrogen line made when its hydrogen atoms go from the level of number {nu} to the level of number two, and the line of the helium ion He⁺ made when the ions go from the level of number twice as large as that upper level to the level of number four. "
              "For an atom or ion with one electron, nuclear charge Z and nuclear mass M, the wavelength λ of the transition from the level of number n_up to the level of number n_lo obeys: one over λ equals R Z² times the difference of one over n_lo² and one over n_up², with R = R∞ divided by the sum of one and me/M, R∞ = {Rinf} μm⁻¹ and me = {me} kg. "
              "A proton has the mass {mp} kg, and the nucleus of the helium ion, of nuclear charge two, has the mass {MH} kg. The light from the lamp falls at right angles on a transmission grating with {d} μm between neighbouring lines, and the light of each line goes on in first order, "
              "by d times the sine of θ equal to λ, in straight lines to a flat screen parallel to the grating. The refractive index of the air is taken as one. When today's session begins the screen is {L} cm from the grating, and the lamp is not yet lit.",
              "What is the distance on the screen between the first-order spot of the hydrogen line and the first-order spot of the line of the helium ion, both on the same side of the axis, counting the screen where it is while the lamp burns?",
              "distance on the screen between the two spots", "mm",
              "A separate spot B on another screen lies {v} {u} from its neighbour, but it is unrelated to this grating.",
              "A reference spot B lies {v} {u} from its neighbour.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the spectrum.", "Hz", equivalent="cm",
              formats={"nu": ".0f", "Rinf": ".6g", "me": ".4g", "mp": ".5g", "MH": ".5g", "d": ".3g", "L": ".3g"}),
        ("L", 1.3), _solve_helium_ion_coincidence, 7,
        "the Rydberg constant of each atom from its reduced mass, the first-order angle of each line as the root of the grating equation by bracketing, and the spots at the distance times the tangent, instead of the closed expressions",
        solver_rel_tol=1e-8,
        instances=({"nu": 3.0, "Rinf": 10.9737, "me": 9.109e-31, "mp": 1.6726e-27, "MH": 6.6447e-27, "d": 1.60, "L": 150.0},
                   {"nu": 4.0, "Rinf": 10.9737, "me": 9.109e-31, "mp": 1.6726e-27, "MH": 6.6447e-27, "d": 1.60, "L": 120.0},
                   {"nu": 5.0, "Rinf": 10.9737, "me": 9.109e-31, "mp": 1.6726e-27, "MH": 6.6447e-27, "d": 1.60, "L": 200.0},
                   {"nu": 6.0, "Rinf": 10.9737, "me": 9.11e-31, "mp": 1.6726e-27, "MH": 6.645e-27, "d": 2.00, "L": 100.0}))


def s590_quantum_beat_cycles_of_ions_flying_from_a_foil() -> Structure:
    return Structure(
        "S590", "Number of cycles of the fine-structure quantum beat through which the light of ions has gone when they reach a viewing slot downstream of a foil", "atomic physics",
        "beam_foil_quantum_beat_of_two_fine_structure_levels_dirac_splitting_over_h_times_flight_time_viewing_slot_moved_downstream",
        (_in("Z", "atomic_number", "1", "nuclear charge of the hydrogen-like ions", 2.0, (1.0, 3.0)),
         _in("n", "quantum_number", "1", "principal quantum number of the excited level", 4.0, (3.0, 5.0)),
         _in("l", "quantum_number", "1", "orbital quantum number of the excited level", 3.0, (2.0, 4.0)),
         _in("Ry", "energy", "eV", "Rydberg energy of hydrogen, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("al", "ratio", "1", "fine-structure constant, a stated constant", 7.297e-3, (7.2e-3, 7.4e-3), provenance="assumed"),
         _in("h", "action", "eV*s", "Planck constant, a stated constant", 4.136e-15, (4.1e-15, 4.2e-15), provenance="assumed"),
         _in("v", "speed", "km/s", "speed of the ions, constant along the beam", 4000.0, (1000.0, 8000.0)),
         _in("x", "length", "cm", "distance of the viewing slot downstream of the foil when today's session begins", 1.5, (0.5, 5.0)),
         _co("dE", "energy", "μeV", "energy difference of the two fine-structure levels of the ion", "Z**4*al**2*Ry/(n**3*l*(l + 1))"),
         _co("nu", "frequency", "GHz", "frequency of the quantum beat", "dE/h"),
         _co("t", "time", "ns", "time that an ion takes to fly from the foil to the viewing slot", "x/v"),
         _co("Nc", "count", "1", "number of cycles through which the phase of the beat has gone", "nu*t")),
        "Nc",
        (Assumption("A-fine", "The two fine-structure levels, of total quantum number j = l + 1/2 and j = l - 1/2, of a hydrogen-like ion of nuclear charge Z are excited together at the foil, the ion has an infinitely heavy nucleus, and at zero field the levels differ by Z^4 alpha^2 Ry/(n^3 l (l + 1)) "
                              "for the stated constants; the light of the ions beats at the frequency equal to that difference divided by h, the phase of the beat being zero at the foil and advancing at that frequency, and the decay of the levels is ignored.", "modelling", ("Z", "n", "l", "al", "Ry", "h")),
         Assumption("A-flight", "The ions fly at the constant speed v along a straight line from the foil, with no force on them, and the viewing slot lies on that line, so that a slot moved farther downstream adds the stretch to its distance from the foil.", "boundary_condition", ("v", "x"))),
        _spec("A beam of hydrogen-like ions of nuclear charge Z = {Z} passes through a thin foil, which leaves every ion at one instant excited in the level of principal quantum number n = {n} and orbital quantum number l = {l}, with both of its fine-structure levels, of total quantum number j = l plus one half and j = l minus one half, "
              "excited together, so that the light of the ions beats at the frequency equal to the difference of the energies of the two levels divided by h. The ions have infinitely heavy nuclei, and at zero field that energy difference is Z⁴ α² Ry divided by the product of n cubed, l and the sum of l and one, with α = {al}, Ry = {Ry} eV and h = {h} eV s. "
              "The phase of the beat is zero at the foil and goes on advancing at the beat frequency, and the decay of the levels is ignored. The ions fly on at the constant speed {v} km/s along a straight line with no force on them, through a region free of any electric or magnetic field. "
              "When today's session begins a viewing slot on that line is {x} cm downstream of the foil, and the beam is not yet switched on.",
              "Through how many cycles has the phase of the beat gone when an ion reaches the viewing slot, counting the slot where it is while the beam runs and counting a part of a cycle as a fraction?",
              "number of cycles through which the phase of the beat has gone", "1",
              "A separate beat B in another beam has gone through {v} cycles, but it is unrelated to these ions.",
              "A reference beat B has gone through {v} cycles.",
              "A separate heater B is rated at {v} {u}, but it plays no part in the beat.", "W", equivalent="1",
              formats={"Z": ".0f", "n": ".0f", "l": ".0f", "Ry": ".5g", "al": ".4g", "h": ".4g", "v": ".5g", "x": ".3g"}),
        ("x", 1.3), _solve_quantum_beat_cycles, 8,
        "the Dirac energies of the two fine-structure levels of the ion, the beat frequency from their difference, and the phase from d(phase)/dt = frequency integrated numerically over the flight time x/v, instead of the closed product",
        solver_rel_tol=1e-8,
        instances=({"Z": 2.0, "n": 4.0, "l": 3.0, "Ry": 13.606, "al": 7.297e-3, "h": 4.136e-15, "v": 4000.0, "x": 1.5},
                   {"Z": 1.0, "n": 3.0, "l": 2.0, "Ry": 13.606, "al": 7.297e-3, "h": 4.136e-15, "v": 1500.0, "x": 1.0},
                   {"Z": 1.0, "n": 4.0, "l": 3.0, "Ry": 13.606, "al": 7.297e-3, "h": 4.136e-15, "v": 2000.0, "x": 1.2},
                   {"Z": 2.0, "n": 5.0, "l": 4.0, "Ry": 13.606, "al": 7.297e-3, "h": 4.136e-15, "v": 5000.0, "x": 2.0}))


ALL = (s581_balmer_line_photon_rate_of_a_discharge_lamp, s582_xray_tube_power_from_the_beam_current, s583_zeeman_resonance_frequency_of_an_atomic_level,
       s584_zeeman_pi_sigma_intensity_ratio_at_a_viewing_angle, s585_second_order_voltage_of_a_crystal_reflection, s586_hydrogen_level_population_ratio_in_a_hot_gas,
       s587_hydrogen_fine_structure_microwave_frequency_in_a_helmholtz_field, s588_kalpha_lines_of_two_neighbouring_elements_on_a_bragg_spectrometer,
       s589_hydrogen_and_helium_ion_lines_behind_a_grating, s590_quantum_beat_cycles_of_ions_flying_from_a_foil)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S581": "introductory", "S582": "introductory", "S583": "introductory", "S584": "intermediate", "S585": "intermediate",
    "S586": "intermediate", "S587": "upper-university", "S588": "upper-university", "S589": "upper-university", "S590": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S581": _plan(
        "S581",
        "The photon energy of the line follows from the Rydberg formula and h c; the light power is the stated fraction of the electrical power; the photons each second are the light power over the photon energy. Find the photon energy, then the number of photons each second.",
        {"E": ("Photon energy, E = h c RH (1/4 - 1/n^2)", "The reciprocal of the wavelength is RH (1/2^2 - 1/n^2) and the photon energy is h c over the wavelength."),
         "N": ("Photons each second, N = f P/E", "The light power is f P, and each photon carries the energy E.")},
        "A supply turned up to a higher setting makes the lamp send out more photons in proportion to its power."),
    "S582": _plan(
        "S582",
        "The efficiency of the tube is k Z V; the power of the beam is V I; the X-ray power is the efficiency times the beam power. Find the efficiency, then the X-ray power.",
        {"eta": ("Efficiency of the tube, eta = k Z V", "The stated law of the efficiency, with V in volts and the constant k."),
         "Px": ("X-ray power, Px = eta V I", "The beam carries the power V I and the tube turns the fraction eta of it into X-rays.")},
        "A larger beam current at the same voltage gives more X-ray power in proportion to the current, since the efficiency does not depend on it."),
    "S583": _plan(
        "S583",
        "The Lande factor follows from L, S and J; adjacent sublevels differ by g mu_B B in energy, so the resonant frequency is g mu_B B/h, with B the field per ampere times the current. Find the Lande factor, then the frequency.",
        {"g": ("Lande factor, g = 1 + [J(J + 1) + S(S + 1) - L(L + 1)]/[2J(J + 1)]", "The weak-field formula for an electron spin g factor of 2."),
         "f": ("Resonant frequency, f = g mu_B (kB I)/h", "The spacing of adjacent sublevels is g mu_B B, the field is kB I, and the frequency is the spacing over h.")},
        "A larger current gives a stronger field and a higher resonant frequency in proportion to the current."),
    "S584": _plan(
        "S584",
        "The pi component radiates in proportion to sin^2(theta) and each sigma component in proportion to (1 + cos^2(theta))/2 with the same constant; the ratio of the intensities is the quotient. Find the two relative intensities, then their ratio.",
        {"Ip": ("Relative intensity of the pi component, sin^2(theta)", "The angular distribution of an oscillating dipole along the field."),
         "Is": ("Relative intensity of one sigma component, (1 + cos^2(theta))/2", "The angular distribution of a rotating dipole in the plane at right angles to the field."),
         "rt": ("Ratio of the two intensities, Ip/Is", "The two intensities are in the same units, with the same constant of proportionality.")},
        "At a right angle to the field the pi component is the stronger, and along the field it vanishes, so the ratio grows as the telescope is swung away from the field."),
    "S585": _plan(
        "S585",
        "The wavelength reflected in first order is 2 d sin(theta); in second order the wavelength is half of it; the tube can make that wavelength only if e V is at least h c over it, so the lowest voltage is h c/(e lambda_2). Find the first-order wavelength, the second-order wavelength, then the voltage.",
        {"l1": ("First-order wavelength, lambda_1 = 2 d sin(theta)", "Bragg's law for the order one."),
         "l2": ("Second-order wavelength, lambda_2 = lambda_1/2", "Bragg's law for the order two at the same glancing angle gives 2 lambda_2 = 2 d sin(theta)."),
         "Vm": ("Lowest voltage, V = h c/(e lambda_2)", "Duane and Hunt's law e V = h c/lambda_min with lambda_min equal to the second-order wavelength.")},
        "A crystal turned to a larger glancing angle reflects a longer wavelength in second order, which a tube of lower voltage can make, so the lowest voltage falls."),
    "S586": _plan(
        "S586",
        "The numbers in the two levels are in the ratio of their statistical weights times the Boltzmann factors; the weights are 8 and 2 and the energy difference is 3 Ry/4. Find the energy difference, its ratio to the thermal energy, then the ratio of the numbers.",
        {"dE": ("Energy difference, 3 Ry/4", "The level energies are -Ry/n^2, so E2 - E1 = -Ry/4 + Ry = 3 Ry/4."),
         "x": ("Ratio to the thermal energy, x = dE/(kB T)", "The exponent of the Boltzmann factor."),
         "ra": ("Ratio of the numbers, 4 exp(-x)", "The weights 8 and 2 give the factor 4, and the Boltzmann factor is exp(-x).")},
        "A hotter gas has more atoms in the upper level for every atom in the lower, because the exponent x falls."),
    "S587": _plan(
        "S587",
        "The field at the centre of the pair follows from the current; the Lande factors of the two levels follow from l; the fine-structure splitting follows from the stated formula; the Zeeman shift of the transition energy is (gu m_u - gl m_l) mu_B B with the top sublevels m_u = l + 1/2, m_l = l - 1/2; "
        "the percentage is the shift over the splitting, since the frequency at zero field is the splitting over h. Find the field, the two Lande factors, the splitting, the shift, then the percentage.",
        {"B": ("Field at the centre, B = (4/5)^(3/2) mu0 N I/R", "The two coils form a Helmholtz pair, so this stated closed form of its centre field applies."),
         "gu": ("Lande factor of the level j = l + 1/2", "The weak-field formula with j = l + 1/2 and spin 1/2."),
         "gl": ("Lande factor of the level j = l - 1/2", "The weak-field formula with j = l - 1/2 and spin 1/2."),
         "fs": ("Splitting at zero field, alpha^2 Ry/(n^3 l (l + 1))", "The stated formula of the fine-structure splitting."),
         "zs": ("Zeeman part of the energy, (gu (l + 1/2) - gl (l - 1/2)) mu_B B", "The upper sublevel rises by gu m_u mu_B B and the lower by gl m_l mu_B B."),
         "pc": ("Percentage of the rise, zs/fs times 100", "The frequency in the field is (fs + zs)/h and at zero field fs/h, so the rise is zs/fs.")},
        "A larger current in the coils gives a stronger field, and the upper sublevel rises faster than the lower, so the percentage grows in proportion to the current."),
    "S588": _plan(
        "S588",
        "Moseley's law gives the Kalpha photon energy of each element, Bragg's law the glancing angle of each line in first order, and the counter moves through twice the difference of the angles on a circle of the radius of its arm. Find the two energies, the two angles, then the arc.",
        {"Ea": ("Kalpha energy of the lighter element, (3/4) Ry (Z - 1)^2", "Moseley's law with the screening constant 1."),
         "Eb": ("Kalpha energy of the heavier element, (3/4) Ry Z^2", "Moseley's law for the atomic number Z + 1."),
         "ta": ("Glancing angle of the lighter line, asin(hc/(2 d Ea))", "Bragg's law in first order with lambda = hc/E."),
         "tb": ("Glancing angle of the heavier line, asin(hc/(2 d Eb))", "The same law with the energy of the heavier line."),
         "s": ("Arc on the circle of the counter, s = 2 Rm (ta - tb)", "The counter turns through twice the glancing angle, so the angles of the two lines differ by 2 (ta - tb) at the radius Rm.")},
        "A counter farther out on its arm moves through a longer arc for the same difference of angles, in proportion to the radius."),
    "S589": _plan(
        "S589",
        "The Rydberg constant of each atom is R_inf over one plus the ratio of the electron mass to the nuclear mass; the wavelengths follow from the Rydberg formula with Z = 1 and Z = 2; each first-order spot lies at L tan(theta) with sin(theta) = lambda/d; the answer is the difference of the two spots. "
        "Find the two Rydberg constants, the two wavelengths, then the distance between the spots.",
        {"RH": ("Rydberg constant of hydrogen, R_inf/(1 + me/mp)", "The reduced-mass correction for a proton."),
         "RHe": ("Rydberg constant of the helium ion, R_inf/(1 + me/MH)", "The reduced-mass correction for the nucleus of the helium ion."),
         "lH": ("Wavelength of the hydrogen line, 1/(RH (1/4 - 1/nu^2))", "The Rydberg formula for the transition from nu to 2."),
         "lHe": ("Wavelength of the line of the helium ion, 1/(4 RHe (1/16 - 1/(2 nu)^2))", "The Rydberg formula with Z = 2 for the transition from 2 nu to 4."),
         "dy": ("Distance between the spots, L (tan(theta_H) - tan(theta_He))", "Each first-order angle satisfies sin(theta) = lambda/d, and each spot lies at L tan(theta).")},
        "A screen farther from the grating spreads the two spots farther apart in proportion to its distance."),
    "S590": _plan(
        "S590",
        "The energy difference of the two fine-structure levels follows from the stated formula; dividing by h gives the beat frequency; the time of flight to the slot is the distance over the speed; the number of cycles is the frequency times the time. Find the energy difference, the frequency, the time of flight, then the number of cycles.",
        {"dE": ("Energy difference, Z^4 alpha^2 Ry/(n^3 l (l + 1))", "The stated formula of the fine-structure splitting."),
         "nu": ("Beat frequency of the two levels, dE/h", "The beat of two levels has the frequency of their energy difference over h."),
         "t": ("Time of flight from the foil, t = x/v", "The ions fly at constant speed along a straight line from the foil."),
         "Nc": ("Number of cycles of the beat, nu t", "The phase advances at the beat frequency over the time of flight.")},
        "A viewing slot farther downstream gives a longer time of flight and so more cycles, in proportion to the distance."),
}
