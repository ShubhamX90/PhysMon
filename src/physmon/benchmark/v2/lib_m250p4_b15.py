"""M500 phase 4, batch b15: ten new DECOY-v2 structures S541 to S550 in quantum mechanics (the lowest level of an electron in a gate-defined well in a semiconductor nanowire, the spread of direction of electrons after a narrow slit, the level energy of a quantum LC resonator, the transmission of electrons through a thick rectangular barrier, the entry of ultracold neutrons into a wall, the width of a freely expanding cloud of atoms, field emission from a sharp tip, the resonant modulation frequency of a spherical hard-walled optical trap, the Fourier-limited fractional width of a clock transition and the trap frequency of atoms in an optical lattice), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b14.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the lowest level of the well and the first two s states of the trap from the shooting solution of the Schroedinger equation; the spread of direction from the momentum spread of a Gaussian wave packet found by quadrature; the energy of the resonator from the Bohr-Sommerfeld area of its phase-space ellipse; the transmission of the thick barrier from the matching of the wave function at the two faces; the entry of the neutrons from the matching at the wall; the width of the cloud from the free evolution of a Gaussian wave packet; the field emission exponent from the WKB integral across the barrier; the fractional width of the transition from the spectrum of a Gaussian pulse; the lattice frequency from the numerical curvature of the potential), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (infinite walls and one dimension, effective mass, non-relativistic motion, the state of the system, the law that the problem asks to use for the barrier, the step, the exponent, the uncertainty relation and the lattice) and every constant with the value that the solver uses is stated in the problem text.

Quantum mechanics is the topic: wells, barriers and tunnelling, the harmonic oscillator and uncertainty estimates. The batch avoids the programs of S73 (a photon between levels of an infinite well), S76 (binding energy from the uncertainty principle), S77 (the barrier width for a given tunnelling probability), S78 (the vibrational level of a diatomic molecule), S275 (a slice of a box state), S276 (the proton and deuteron currents through a barrier), S361 (the depth of a finite well), S362 (the displacement of a trapped ion), S363 (the position spread in a box) and S364 (the exact transmission through an oxide layer), and of the other quantum structures of the earlier batches.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S541, S542, S543 introductory (two relations); S544, S545, S546 intermediate (three relations); S547, S548, S549, S550 upper-university (four relations).
Relations (computed nodes): S541 2, S542 2, S543 2, S544 3, S545 3, S546 3, S547 4, S548 4, S549 4, S550 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import cmath
import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, power, inductance = dm.UNITS["J"].dim, dm.UNITS["W"].dim, dm.UNITS["H"].dim
    length, time = dm.UNITS["m"].dim, dm.UNITS["s"].dim
    one = dm.UNITS["1"].dim
    extra = (("meV", energy, 1.602176634e-22),
             ("μeV", energy, 1.602176634e-25),
             ("neV", energy, 1.602176634e-28),
             ("nH", inductance, 1e-9),
             ("μrad", one, 1e-6),
             ("parts per quadrillion", one, 1e-15),
             ("1/W", power ** -1, 1.0),
             ("eV*nm^2", energy * length ** 2, 1.602176634e-37),
             ("mm/s", length / time, 1e-3))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

QE = 1.602176634e-19  # joules per electronvolt, the value stated in every text that uses it
HBAR = 1.0546e-34
ME = 9.109e-31


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _lowest_eigenvalue_by_shooting() -> float:
    # The lowest eigenvalue of psi'' = -eps psi with psi = 0 at x = 0 and x = 1, by shooting: psi(0) = 0, psi'(0) = 1 is integrated to x = 1 and the first eigenvalue is the first root of psi(1; eps), bracketed by a scan. In a well of width L the
    # energy is eps hbar^2/(2 m L^2); for the radial function u = r psi of the lowest s state of a sphere of radius R the equation is the same.
    def end_value(eps):
        sol = solve_ivp(lambda x, y: (y[1], -eps * y[0]), (0.0, 1.0), (0.0, 1.0), rtol=1e-12, atol=1e-14, method="DOP853")
        return float(sol.y[0, -1])

    lo, hi = 0.5, 1.5
    while end_value(lo) * end_value(hi) > 0.0:
        lo, hi = hi, hi + 1.0
    return float(brentq(end_value, lo, hi, xtol=1e-12, rtol=1e-13))


def _solve_well_level(width, ratio, k_free):
    return _lowest_eigenvalue_by_shooting() * k_free / (ratio * width ** 2)


def _solve_slit_spread(width, u, me, qe, hbar):
    # A Gaussian wave packet of standard deviation sigma = width is a state of minimum uncertainty; its momentum spread is hbar sqrt(integral of |psi'|^2 dx), found by quadrature; the beam momentum comes from the kinetic energy
    # e U found by integrating the work of the constant force of the field over the gap, p = m v with v from the energy.
    sigma = width

    def psi(x):
        return (2.0 * math.pi * sigma ** 2) ** -0.25 * math.exp(-x * x / (4.0 * sigma ** 2))

    def dpsi(x):
        return -x / (2.0 * sigma ** 2) * psi(x)

    dp = hbar * math.sqrt(quad(lambda x: dpsi(x) ** 2, -12.0 * sigma, 12.0 * sigma, epsabs=0.0, epsrel=1e-13)[0])
    kinetic = quad(lambda s: qe * u, 0.0, 1.0, epsabs=0.0, epsrel=1e-13)[0]
    speed = math.sqrt(2.0 * kinetic / me)
    return float(dp / (me * speed))


def _solve_lc_level(inductance, capacitance, n, hbar):
    # Bohr-Sommerfeld: the area of the phase-space ellipse of charge q and flux phi, H = q^2/(2C) + phi^2/(2L), is (n + 1/2) h; the area at the energy E is twice the integral of phi dq across the charge range, found by quadrature, and
    # the energy is the root of area(E) = (n + 1/2) h.
    h = 2.0 * math.pi * hbar

    def area(energy):
        q_max = math.sqrt(2.0 * capacitance * energy)
        return 2.0 * quad(lambda q: math.sqrt(max(2.0 * inductance * (energy - q * q / (2.0 * capacitance)), 0.0)), -q_max, q_max,
                          epsabs=0.0, epsrel=1e-13)[0]

    guess = (n + 0.5) * hbar / math.sqrt(inductance * capacitance)
    return float(brentq(lambda e: area(e) - (n + 0.5) * h, 0.2 * guess, 5.0 * guess, xtol=1e-60, rtol=1e-13))


def _solve_thick_barrier(u, v0, width, me, qe, hbar):
    # The exact transmission coefficient of the rectangular barrier from the matching of the wave function and its slope at the two faces, as a complex linear system for the reflected amplitude r, the two amplitudes a and b inside
    # (a exp(kappa (x - L)) + b exp(-kappa x), scaled so that no entry is exponentially large) and the transmitted amplitude t; the thick-barrier law reproduces it to a part in a thousand when kappa L is large.
    energy = qe * u
    k = math.sqrt(2.0 * me * energy) / hbar
    kap = math.sqrt(2.0 * me * (v0 - energy)) / hbar
    eps = math.exp(-kap * width)
    matrix = np.array([[-1.0, -eps, -1.0, 0.0],
                       [1j * k, -kap * eps, kap, 0.0],
                       [0.0, 1.0, eps, -1.0],
                       [0.0, kap, -kap * eps, -1j * k]], dtype=complex)
    rhs = np.array([1.0, 1j * k, 0.0, 0.0], dtype=complex)
    t = np.linalg.solve(matrix, rhs)[3]
    return float(abs(t) ** 2)


def _solve_neutron_entry(e0, h, v, qn, mn, g):
    # The kinetic energy above the wall from the energy of a body in free fall; the wave function exp(i k1 z) + r exp(-i k1 z) above the step and t exp(i k2 z) inside are matched in value and slope at the surface, the fraction entering
    # fraction reflected being |r|^2.
    e_total = e0 * qn + mn * g * h
    k1 = math.sqrt(2.0 * mn * e_total)
    k2 = math.sqrt(2.0 * mn * (e_total - v * qn))
    matrix = np.array([[1.0, -1.0], [-k1, -k2]], dtype=float)
    r, t = np.linalg.solve(matrix, np.array([-1.0, -k1]))
    return float(r * r)


def _solve_cloud_width(sigma0, t, mass_number, u, hbar):
    # The free evolution of the Gaussian wave packet psi(x, 0) of standard deviation sigma0: psi(x, t) = (2 pi sigma0^2)^(-1/4) (1 + i tau)^(-1/2) exp(-x^2/(4 sigma0^2 (1 + i tau))), tau = hbar t/(2 m sigma0^2); the width is the square root of
    # the second moment of the density |psi|^2, found by quadrature.
    m = mass_number * u
    tau = hbar * t / (2.0 * m * sigma0 ** 2)

    def density(x):
        amp = (2.0 * math.pi * sigma0 ** 2) ** -0.25 / cmath.sqrt(1.0 + 1j * tau) * cmath.exp(-x * x / (4.0 * sigma0 ** 2 * (1.0 + 1j * tau)))
        return abs(amp) ** 2

    span = 14.0 * sigma0 * math.sqrt(1.0 + tau ** 2)
    norm = quad(density, -span, span, epsabs=0.0, epsrel=1e-13)[0]
    second = quad(lambda x: x * x * density(x), -span, span, epsabs=0.0, epsrel=1e-13)[0]
    return float(math.sqrt(second / norm))


def _solve_field_emission(phi, u, radius, me, qe, hbar):
    # The WKB exponent 2 integral of sqrt(2 m (phi - e F x))/hbar dx from the surface to the turning point, found by quadrature, and the probability exp(-exponent).
    field = u / (5.0 * radius)
    turning = phi / (qe * field)
    exponent = 2.0 / hbar * quad(lambda x: math.sqrt(max(2.0 * me * (phi - qe * field * x), 0.0)), 0.0, turning, epsabs=0.0, epsrel=1e-13)[0]
    return float(math.exp(-exponent))


def _solve_trap_modulation_frequency(radius, mass_number, u, hbar):
    # The s states of the infinite spherical well: with u = r psi the radial equation is u'' = -eps u with u(0) = u(R) = 0, solved by shooting on the scaled interval (0, 1); the end value psi(1; eps) is scanned for its first two sign changes, which are
    # refined by a root search, and the energy of a state is eps hbar^2/(2 m R^2). The frequency of the resonant modulation is the energy difference over h = 2 pi hbar.
    def end_value(eps):
        sol = solve_ivp(lambda x, y: (y[1], -eps * y[0]), (0.0, 1.0), (0.0, 1.0), rtol=1e-12, atol=1e-14, method="DOP853")
        return float(sol.y[0, -1])

    roots: list[float] = []
    lo = 1.0
    while len(roots) < 2:
        hi = lo + 1.0
        if end_value(lo) * end_value(hi) < 0.0:
            roots.append(float(brentq(end_value, lo, hi, xtol=1e-12, rtol=1e-13)))
        lo = hi
    mass = mass_number * u
    unit_energy = hbar ** 2 / (2.0 * mass * radius ** 2)
    return float((roots[1] - roots[0]) * unit_energy / (2.0 * math.pi * hbar))


def _solve_clock_fraction(wavelength, t, c, h):
    # A pulse of Gaussian field amplitude exp(-t'^2/(4 T^2)) has the rms duration T of its intensity; its rms spread of angular frequency is the square root of the integral of |A'|^2 over that of |A|^2, found by quadrature; the energy
    # uncertainty is hbar times it and the fraction is that over the photon energy h c/lambda.
    def amplitude(s):
        return math.exp(-s * s / (4.0 * t * t))

    def d_amplitude(s):
        return -s / (2.0 * t * t) * amplitude(s)

    span = 14.0 * t
    sigma_omega = math.sqrt(quad(lambda s: d_amplitude(s) ** 2, -span, span, epsabs=0.0, epsrel=1e-13)[0]
                            / quad(lambda s: amplitude(s) ** 2, -span, span, epsabs=0.0, epsrel=1e-13)[0])
    hbar = h / (2.0 * math.pi)
    return float(hbar * sigma_omega / (h * c / wavelength))


def _solve_lattice_frequency(power, eta, wavelength, mass_number, u, hbar):
    # The depth V0 = s E_R in joules; the curvature of V0 sin^2(k x) at the bottom of a well by a five-point numerical second derivative, omega = sqrt(V''/m), and f = omega/(2 pi).
    m = mass_number * u
    k = 2.0 * math.pi / wavelength
    depth = eta * power * hbar ** 2 * k ** 2 / (2.0 * m)
    step = 0.02 / k

    def potential(x):
        return depth * math.sin(k * x) ** 2

    second = (-potential(2 * step) + 16.0 * potential(step) - 30.0 * potential(0.0) + 16.0 * potential(-step) - potential(-2 * step)) / (12.0 * step ** 2)
    return float(math.sqrt(second / m) / (2.0 * math.pi))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s541_nanowire_well_level() -> Structure:
    return Structure(
        "S541", "Lowest level of an electron in a gate-defined one-dimensional well in a semiconductor nanowire", "quantum mechanics",
        "infinite_well_lowest_level_effective_mass_nanowire_gate_defined_well_lengthened",
        (_in("L", "length", "nm", "length of the well when today's session begins", 100.0, (70.0, 160.0)),
         _in("r", "ratio", "1", "effective mass of an electron in the nanowire as a multiple of the free-electron mass, a stated constant", 0.023, (0.015, 0.03), provenance="assumed"),
         _in("K", "energy_area", "eV*nm^2", "the constant hbar squared over twice the mass of a free electron, a stated constant", 0.0381, (0.037, 0.039), provenance="assumed"),
         _co("Kr", "energy_area", "eV*nm^2", "the constant hbar squared over twice the effective mass of the electron in the nanowire", "K/r"),
         _co("E1", "energy", "meV", "energy of the lowest level of the electron above the bottom of the well", "pi**2*Kr/L**2")),
        "E1",
        (Assumption("A-well", "The gate voltages are so high that the walls of the well are impenetrable (the potential energy is infinite outside the well and constant inside it), the electron moves along the wire, non-relativistically, as a free "
                              "particle of the stated effective mass, and it is in the lowest level, whose wave function has no node.", "modelling", ("r", "K")),
         Assumption("A-gates", "Adjusting the gate voltages to move the right-hand wall out by a further length, the left-hand wall staying where it is and both walls still impenetrable, adds that length to the length of the well, and the electron is in the lowest "
                    "level of the well as it then stands.", "boundary_condition", ("L",))),
        _spec("A semiconductor nanowire holds an electron in a one-dimensional well that the voltages on a row of gates along the wire define. The gate voltages are so high that the walls of the well are taken as impenetrable, and the electron moves along "
              "the wire, non-relativistically, like a free particle whose mass is {r} times the mass of the free electron. For a free electron the constant ħ² divided by twice its mass is {K} eV nm². When today's session begins the well is {L} nm long. "
              "The electron is in the lowest level of the well as it stands just before the level is measured, that is, after any change to the gate voltages, and energies are measured from the bottom of the well, the lowest energy of an electron in the wire with no confinement. A meV is a thousandth of an eV.",
              "What is the energy of the lowest level of the electron, counting the whole length of the well as it stands when the level is measured?",
              "energy of the lowest level of the electron", "meV",
              "A separate well B in another nanowire has a lowest level at {v} {u}, but it is unrelated to this electron.",
              "A reference well B has a lowest level at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the confinement.", "m", equivalent="eV", formats={"r": ".3g", "K": ".4g"}),
        ("L", 1.3), _solve_well_level, 3,
        "the lowest eigenvalue of the Schroedinger equation with both walls at zero, found by shooting with an adaptive ODE solver and a root search, instead of the closed form pi^2 hbar^2/(2 m L^2)",
        solver_rel_tol=1e-8,
        instances=({"L": 100.0, "r": 0.023, "K": 0.0381}, {"L": 80.0, "r": 0.023, "K": 0.0381}, {"L": 120.0, "r": 0.026, "K": 0.0381}, {"L": 140.0, "r": 0.020, "K": 0.038}))


def s542_slit_spread() -> Structure:
    return Structure(
        "S542", "Spread of direction of electrons accelerated by a gun after they cross a narrow single slit", "quantum mechanics",
        "uncertainty_estimate_transverse_momentum_spread_over_beam_momentum_single_slit_accelerating_supply_raised",
        (_in("a", "length", "μm", "width of the slit", 2.0, (1.0, 5.0)),
         _in("U", "voltage", "V", "potential difference of the supply of the gun through which the electrons are accelerated when today's session begins", 100.0, (60.0, 300.0)),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.0e-31, 9.2e-31), provenance="assumed"),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("p", "momentum", "kg*m/s", "momentum of an electron along the beam", "sqrt(2*me*qe*U)"),
         _co("th", "ratio", "μrad", "spread of direction of the electrons after the slit", "hbar/(2*a*p)")),
        "th",
        (Assumption("A-estimate", "As an estimate, the uncertainty of the transverse position of an electron as it crosses the slit is the slit width a, and the uncertainty of its transverse momentum is the smallest that the relation "
                                  "dx dp = hbar/2 allows, hbar/(2 a); the spread of direction is that momentum uncertainty over the momentum along the beam, a small angle in radians.", "modelling", ("a", "hbar")),
         Assumption("A-gun", "The electrons start from rest at the cathode, are accelerated through the whole potential difference of the supply in a vacuum, and move non-relativistically with the stated mass and charge.", "modelling", ("U", "me", "qe")),
         Assumption("A-raise", "Raising the supply by a further voltage adds it to the potential difference through which the electrons are accelerated from rest, so U becomes U + q.", "boundary_condition", ("U",))),
        _spec("In a vacuum, the electrons of a gun leave its cathode at rest and are accelerated through the whole potential difference of its supply, which is {U} V when today's session begins. They then cross a single narrow slit of width {a} μm "
              "cut in a thin foil perpendicular to the beam. The motion is non-relativistic; the mass of an electron is {me} kg, its charge is {qe} C, and ħ is {hbar} J s. As an estimate, take the uncertainty of the transverse position of an "
              "electron as it crosses the slit to be the width of the slit, and the uncertainty of its transverse momentum to be the smallest value that the relation Δx Δp = ħ/two allows, that is ħ divided by twice the slit width. The spread of direction of the electrons "
              "after the slit is that momentum uncertainty divided by the momentum of an electron along the beam, an angle so small that it equals its value in radians.",
              "What is the spread of direction of the electrons after the slit, counting the potential difference of the supply as it stands when the electrons cross the slit?",
              "spread of direction of the electrons after the slit", "μrad",
              "A separate beam B in another apparatus has a spread of direction of {v} {u}, but it is unrelated to these electrons.",
              "A reference beam B has a spread of direction of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", formats={"me": ".4g", "qe": ".10g", "hbar": ".5g"}),
        ("U", 1.3), _solve_slit_spread, 5,
        "the momentum spread of a Gaussian wave packet of standard deviation equal to the slit width, from the integral of its squared slope, and the beam momentum from the kinetic energy found as the work of the constant accelerating force, instead of hbar/(2 a p)",
        solver_rel_tol=1e-9,
        instances=({"a": 2.0, "U": 100.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"a": 1.5, "U": 150.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34},
                   {"a": 3.0, "U": 80.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"a": 2.5, "U": 200.0, "me": 9.11e-31, "qe": 1.602176634e-19, "hbar": 1.055e-34}))


def s543_lc_resonator_level() -> Structure:
    return Structure(
        "S543", "Energy of a level of a lossless LC resonator cooled to its quantum states, with a further capacitor in parallel", "quantum mechanics",
        "quantum_lc_resonator_level_energy_n_plus_half_hbar_omega_capacitance_added_in_parallel",
        (_in("L", "inductance", "nH", "inductance of the coil of the resonator", 8.0, (4.0, 15.0)),
         _in("C", "capacitance", "pF", "capacitance of the capacitor of the resonator when today's session begins", 6.0, (3.0, 15.0)),
         _in("n", "count", "1", "quantum number of the level in which the resonator is prepared", 2.0, (1.0, 4.0)),
         _in("hbar", "action", "eV*s", "Planck's constant over two pi, a stated constant", 6.582e-16, (6.5e-16, 6.6e-16), provenance="assumed"),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the resonator", "1/sqrt(L*C)"),
         _co("E", "energy", "μeV", "energy of the resonator in its level", "(n + 1/2)*hbar*w")),
        "E",
        (Assumption("A-oscillator", "The coil and the capacitor are ideal and lossless, so that the resonator is a harmonic oscillator of angular frequency 1/sqrt(L C); its level of quantum number n has the energy (n + 1/2) hbar omega, measured from "
                                    "the energy of the circuit with no charge on the capacitor and no current in the coil, and the resonator is prepared in that level of the circuit as it stands just before the energy is measured, that is, after any change to the circuit.", "modelling", ("L", "C", "n", "hbar")),
         Assumption("A-parallel", "A further capacitor wired in parallel with the capacitor adds its capacitance, with no stray inductance or capacitance, so that C becomes C + q, and the resonator is prepared in its level of the circuit with that capacitor wired in.", "boundary_condition", ("C",))),
        _spec("A resonator consists of a lossless coil of inductance {L} nH in parallel with a capacitor, and it is cooled so far that it behaves as a quantum harmonic oscillator. Its angular "
              "frequency is one over the square root of the product of the inductance and the capacitance, and its level of quantum number n has the energy n plus one half, times ħ, times the angular frequency, measured from the energy of the circuit with "
              "no charge on the capacitor and no current in the coil. When today's session begins the capacitor has a capacitance of {C} pF, and the resonator is prepared in the level of quantum number {n} of the circuit as it stands just before the energy is measured, that is, after any change to the circuit. "
              "Take ħ to be {hbar} eV s.",
              "What is the energy of the resonator in that level, counting the whole capacitance as it stands when the energy is measured?",
              "energy of the resonator in its level", "μeV",
              "A separate resonator B in another cryostat has an energy of {v} {u}, but it is unrelated to this circuit.",
              "A reference resonator B has an energy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the oscillation.", "m", equivalent="meV", formats={"n": ".0f", "hbar": ".4g"}),
        ("C", 1.3), _solve_lc_level, 4,
        "the Bohr-Sommerfeld condition that the phase-space area of the orbit of charge and flux is (n + 1/2) h, the area found by quadrature and the energy by root finding, instead of (n + 1/2) hbar/sqrt(L C)",
        solver_rel_tol=1e-9,
        instances=({"L": 8.0, "C": 6.0, "n": 2.0, "hbar": 6.582e-16}, {"L": 6.0, "C": 9.0, "n": 1.0, "hbar": 6.582e-16},
                   {"L": 12.0, "C": 4.5, "n": 3.0, "hbar": 6.582e-16}, {"L": 5.0, "C": 11.0, "n": 2.0, "hbar": 6.58e-16}))


def s544_thick_barrier() -> Structure:
    return Structure(
        "S544", "Fraction of accelerated electrons that pass through a thick insulating film, in the thick-barrier law", "quantum mechanics",
        "rectangular_barrier_thick_barrier_law_sixteen_e_over_v_exponential_electron_energy_from_accelerating_supply_raised",
        (_in("U", "voltage", "V", "potential difference of the supply of the gun through which the electrons are accelerated when today's session begins", 1.8, (1.0, 2.8)),
         _in("V0", "energy", "eV", "height of the top of the barrier above the potential energy in the vacuum", 4.5, (4.5, 6.0)),
         _in("L", "length", "nm", "thickness of the film", 1.0, (0.9, 1.3)),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.0e-31, 9.2e-31), provenance="assumed"),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("E", "energy", "eV", "kinetic energy of the electrons when they reach the film", "qe*U"),
         _co("kap", "wave_number", "1/m", "decay constant of the wave function inside the barrier", "sqrt(2*me*(V0 - E))/hbar"),
         _co("T", "ratio", "1", "fraction of the electrons that passes through the film", "16*(E/V0)*(1 - E/V0)*exp(-2*kap*L)")),
        "T",
        (Assumption("A-barrier", "The film is a rectangular barrier of the stated height and thickness between two vacuum regions; the electrons arrive perpendicular to its faces with a kinetic energy below the top of the barrier and move non-relativistically.",
                    "boundary_condition", ("V0", "L")),
         Assumption("A-law", "The fraction that passes is given by the thick-barrier law 16 (E/V0)(1 - E/V0) exp(-2 kappa L), with kappa = sqrt(2 m (V0 - E))/hbar, which is the limit of the exact rectangular-barrier law for kappa L well above one, as "
                             "it is for every state of this problem.", "modelling", ("V0", "L", "me", "hbar")),
         Assumption("A-gun", "The electrons start from rest at the cathode, are accelerated through the whole potential difference of the supply in a vacuum and cross the vacuum to the film without further change of kinetic energy, so that E = e U; "
                             "raising the supply by a further voltage adds it to U.", "boundary_condition", ("U", "qe"))),
        _spec("In a vacuum, the electrons of a gun leave its cathode at rest and are accelerated through the whole potential difference of its supply, which is {U} V when today's session begins, and they cross the vacuum without any further change of "
              "kinetic energy to a thin insulating film that they meet perpendicular to its faces. For an electron the film is a rectangular potential barrier {L} nm thick whose top is {V0} eV above the potential energy in the vacuum, and the "
              "kinetic energy of the electrons is below that top. Their motion is non-relativistic; the mass of an electron is {me} kg, its charge is {qe} C, so that one electronvolt is that charge times one volt, and ħ is {hbar} J s. "
              "Take the fraction of the electrons that passes through the film to follow the law for a thick barrier: sixteen times E over V, times one minus E over V, times the exponential of minus twice κ times the thickness, "
              "where E is the kinetic energy of the electrons, V is the height of the barrier and κ is the square root of twice the mass times (V minus E), divided by ħ.",
              "What fraction of the electrons passes through the film, counting the potential difference of the supply as it stands when the electrons arrive?",
              "fraction of the electrons that passes through the film", "1",
              "A separate film B in another apparatus passes a fraction {v} of its electrons, but it is unrelated to this film.",
              "A reference film B passes a fraction {v} of its electrons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tunnelling.", "W", equivalent="1", formats={"me": ".4g", "qe": ".10g", "hbar": ".5g"}),
        ("U", 1.3), _solve_thick_barrier, 6,
        "the exact transmission coefficient of the rectangular barrier from the matching of the wave function and its slope at the two faces as a complex linear system, which agrees with the thick-barrier law to a few parts in ten thousand here",
        solver_rel_tol=5e-4,
        instances=({"U": 1.8, "V0": 4.5, "L": 1.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"U": 2.0, "V0": 5.0, "L": 0.9, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34},
                   {"U": 1.5, "V0": 4.6, "L": 1.1, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"U": 2.2, "V0": 5.5, "L": 1.0, "me": 9.11e-31, "qe": 1.602176634e-19, "hbar": 1.055e-34}))


def s545_neutron_reflection() -> Structure:
    return Structure(
        "S545", "Fraction of ultracold neutrons that a wall reflects after they fall onto it from the mouth of a source", "quantum mechanics",
        "ultracold_neutron_fall_energy_plus_fermi_potential_step_reflection_wave_numbers_height_of_mouth_raised",
        (_in("E0", "ratio", "1", "kinetic energy of a neutron at the mouth of the source, as a number of nanoelectronvolts", 30.0, (30.0, 45.0)),
         _in("h", "length", "cm", "height of the mouth of the source above the wall when today's session begins", 80.0, (60.0, 120.0)),
         _in("V", "ratio", "1", "Fermi potential of the material of the wall, the step of potential energy at its surface, as a number of nanoelectronvolts", 58.0, (45.0, 60.0)),
         _in("qn", "energy", "J", "energy of one nanoelectronvolt, a stated constant", 1.602176634e-28, (1.6e-28, 1.61e-28), provenance="assumed"),
         _in("mn", "mass", "kg", "mass of the neutron, a stated constant", 1.675e-27, (1.67e-27, 1.68e-27), provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _co("Et", "energy", "J", "kinetic energy of a neutron when it reaches the wall", "E0*qn + mn*g*h"),
         _co("x", "ratio", "1", "ratio of the wave number inside the wall to that above it", "sqrt(1 - V*qn/Et)"),
         _co("Rf", "ratio", "1", "fraction of the neutrons that the wall reflects", "((1 - x)/(1 + x))**2")),
        "Rf",
        (Assumption("A-step", "The wall is thick and flat with an abrupt surface; for a neutron it is a step of potential energy of height V, met at normal incidence by a plane wave, and nothing but the step changes the wave function at the surface.",
                    "boundary_condition", ("V", "qn")),
         Assumption("A-fall", "The neutrons start from the mouth moving vertically downward with the kinetic energy E0 and fall freely in a vacuum, gaining m g h, with g uniform; the energy lies above the step, so that part of each wave enters the wall and "
                              "the rest is reflected. Raising the mouth by a further height adds it to h.", "boundary_condition", ("E0", "h", "mn", "g"))),
        _spec("Ultracold neutrons leave the mouth of a source moving vertically downward, each with a kinetic energy of {E0} nanoelectronvolts there, and fall freely in a vacuum onto a thick, flat, horizontal wall of a material whose Fermi potential "
              "is {V} nanoelectronvolts: for a neutron the surface of the wall is an abrupt step up of its potential energy by that amount. When today's session begins the mouth is {h} cm above the wall. The mass of a neutron is {mn} kg, g is {g} m/s², "
              "and one nanoelectronvolt is {qn} J. Treat each neutron as a plane wave that meets the wall at normal incidence, with the wave function and its slope continuous at the surface, so that the fraction of the neutrons that the wall reflects "
              "is the square of the difference of the two wave numbers divided by their sum, where the wave numbers are those just above the surface and inside the wall, each with ħ² times the square of the wave number over twice the mass equal to the kinetic energy of a neutron there.",
              "What fraction of the neutrons that reach the wall is reflected by it, counting the height of the mouth as it stands when the neutrons are released?",
              "fraction of the neutrons that the wall reflects", "1",
              "A separate wall B in another apparatus reflects a fraction {v} of its neutrons, but it is unrelated to this wall.",
              "A reference wall B reflects a fraction {v} of its neutrons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reflection.", "W", equivalent="1", formats={"mn": ".4g", "g": ".3g", "qn": ".10g"}),
        ("h", 1.5), _solve_neutron_entry, 6,
        "the matching of the wave function and its slope at the surface as a 2 by 2 linear system for the reflected and the transmitted amplitudes, and the fraction reflected |r|^2, instead of ((1 - x)/(1 + x))^2",
        solver_rel_tol=1e-9,
        instances=({"E0": 30.0, "h": 80.0, "V": 58.0, "qn": 1.602176634e-28, "mn": 1.675e-27, "g": 9.81}, {"E0": 35.0, "h": 90.0, "V": 60.0, "qn": 1.602176634e-28, "mn": 1.675e-27, "g": 9.81},
                   {"E0": 32.0, "h": 100.0, "V": 52.0, "qn": 1.602176634e-28, "mn": 1.675e-27, "g": 9.81}, {"E0": 40.0, "h": 70.0, "V": 59.0, "qn": 1.602176634e-28, "mn": 1.67e-27, "g": 9.8}))


def s546_cloud_width() -> Structure:
    return Structure(
        "S546", "Width of a freely expanding cloud of ultracold atoms released from a tight trap, at the moment it is imaged", "quantum mechanics",
        "free_gaussian_wave_packet_spreading_minimum_uncertainty_initial_state_time_of_flight_delay_lengthened",
        (_in("s0", "length", "μm", "standard deviation of the position of an atom in the trap, at the release", 1.0, (0.6, 2.0)),
         _in("t", "time", "ms", "delay between the release and the imaging, when today's session begins", 12.0, (8.0, 25.0)),
         _in("M", "ratio", "1", "mass of an atom as a number of atomic mass units", 86.91, (20.0, 140.0), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("m", "mass", "kg", "mass of an atom", "M*u"),
         _co("sv", "speed", "mm/s", "standard deviation of the velocity of an atom along the line", "hbar/(2*m*s0)"),
         _co("s", "length", "μm", "standard deviation of the position of the atoms along the line at the imaging", "sqrt(s0**2 + (sv*t)**2)")),
        "s",
        (Assumption("A-packet", "Each atom starts as a Gaussian wave packet of minimum uncertainty, hbar/(2 s0) in momentum, with no correlation between position and momentum; the cloud is dilute, so that interactions between the atoms are negligible, and the "
                                "atoms move along the one line as free particles, whose velocity spread stays hbar/(2 m s0).", "modelling", ("s0", "M", "u", "hbar")),
         Assumption("A-gravity", "Gravity, uniform over the cloud, moves the cloud as a whole and does not change its width.", "modelling", ("t",)),
         Assumption("A-delay", "Lengthening the delay by a further time adds it to the delay between the release and the imaging, so t becomes t + q.", "boundary_condition", ("t",))),
        _spec("A dilute cloud of ultracold atoms of one isotope is held in a tight trap and released, and its width along one line is measured by imaging it. Each atom was in a Gaussian state of minimum uncertainty at the release, with a standard "
              "deviation of {s0} μm in its position and the smallest spread of momentum that the relation Δx Δp = ħ/two allows, that is ħ divided by twice the standard deviation of the position, and with no correlation between its position and its momentum. After the release the atoms fly as free "
              "particles, with no interaction between them, along the line. Gravity moves the whole cloud together and does not change its width. The atoms have {M} atomic mass units each, where one atomic mass unit is {u} kg, and ħ is {hbar} J s. "
              "When today's session begins the delay between the release and the imaging is set to {t} ms. The spread of the velocity of an atom is the spread of its momentum divided by its mass, and the standard deviation of the position of the "
              "atoms at a later time is the square root of the sum of the squares of the initial standard deviation and of the spread of the velocity times the time.",
              "What is the standard deviation of the position of the atoms along the line when the cloud is imaged, counting the delay as it stands when the image is taken?",
              "standard deviation of the position of the atoms when the cloud is imaged", "μm",
              "A separate cloud B in another apparatus has a width of {v} {u}, but it is unrelated to this cloud.",
              "A reference cloud B has a width of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the expansion.", "W", equivalent="mm", formats={"M": ".4g", "u": ".5g", "hbar": ".5g"}),
        ("t", 1.3), _solve_cloud_width, 5,
        "the free evolution of the Gaussian wave packet in closed complex form and the second moment of its density by quadrature, instead of the quadrature sum of the initial width and the spread of velocity times the time",
        solver_rel_tol=1e-9,
        instances=({"s0": 1.0, "t": 12.0, "M": 86.91, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"s0": 1.5, "t": 15.0, "M": 39.96, "u": 1.6605e-27, "hbar": 1.0546e-34},
                   {"s0": 0.8, "t": 10.0, "M": 132.9, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"s0": 1.2, "t": 18.0, "M": 22.99, "u": 1.66e-27, "hbar": 1.055e-34}))


def s547_field_emission() -> Structure:
    return Structure(
        "S547", "Probability that an electron at the Fermi level tunnels out of a sharp metal tip in a strong field", "quantum mechanics",
        "field_emission_triangular_barrier_wkb_exponent_four_thirds_voltage_across_tip_raised",
        (_in("phi", "energy", "eV", "work function of the metal of the tip", 4.5, (4.0, 5.5)),
         _in("U", "voltage", "V", "voltage between the tip and the distant anode when today's session begins", 1500.0, (1200.0, 2200.0)),
         _in("r", "length", "nm", "radius of the apex of the tip", 60.0, (40.0, 100.0)),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.0e-31, 9.2e-31), provenance="assumed"),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("F", "electric_field", "V/m", "strength of the electric field at the apex of the tip", "U/(5*r)"),
         _co("xt", "length", "nm", "distance from the surface at which the potential energy of an electron falls back to the Fermi level", "phi/(qe*F)"),
         _co("S", "ratio", "1", "tunnelling exponent, twice the integral of the decay constant across the barrier", "4*sqrt(2*me*phi)*xt/(3*hbar)"),
         _co("T", "ratio", "1", "probability that an electron at the Fermi level tunnels out", "exp(-S)")),
        "T",
        (Assumption("A-triangle", "At absolute zero an electron at the Fermi level that meets the surface of the tip perpendicular to it sees a potential energy that rises by the work function phi at the surface and falls linearly outside it with slope e F, "
                                  "a triangular barrier, with no lowering by the image charge; the probability is exp(-S), with S the integral of 2 sqrt(2 m (phi - e F x))/hbar from the surface to the point where the barrier ends, and no prefactor.", "modelling",
                    ("phi", "me", "qe", "hbar")),
         Assumption("A-field", "The field at the apex is the voltage divided by five times the radius of the apex; raising the voltage by a further voltage adds it to U.", "boundary_condition", ("U", "r"))),
        _spec("A sharp metal tip in a vacuum, of apex radius {r} nm, is held at {U} V below a distant anode when today's session begins, so that the strength of the electric field at its apex, pulling electrons out of the metal, is the voltage divided by five "
              "times the radius of the apex. The work function of the metal is {phi} eV. At absolute zero an electron at the Fermi level meets the surface perpendicular to it; its potential energy outside the metal is the work function above the "
              "Fermi level at the surface and falls linearly with distance, with a slope equal to the charge of the electron times the field, until it reaches the Fermi level, with no lowering of the barrier by the image charge. The probability that the "
              "electron tunnels out is the exponential of minus the exponent S, where S is twice the integral across the barrier of the square root of twice the mass times the difference between the potential energy and the Fermi level, divided by ħ, "
              "with no other factor. The mass of an electron is {me} kg, its charge is {qe} C, so that one electronvolt is that charge times one volt, and ħ is {hbar} J s.",
              "What is the probability that the electron tunnels out, counting the voltage as it stands when the electron meets the surface?",
              "probability that the electron tunnels out", "1",
              "A separate tip B in another apparatus emits with a probability of {v}, but it is unrelated to this tip.",
              "A reference tip B emits with a probability of {v}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the emission.", "W", equivalent="1", formats={"me": ".4g", "qe": ".10g", "hbar": ".5g", "U": ".5g"}),
        ("U", 1.2), _solve_field_emission, 6,
        "the WKB exponent as a numerical integral of the local decay constant across the triangular barrier from the surface to the turning point, instead of the closed form with the factor four thirds",
        solver_rel_tol=1e-9,
        instances=({"phi": 4.5, "U": 1500.0, "r": 60.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"phi": 4.2, "U": 1400.0, "r": 50.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34},
                   {"phi": 5.0, "U": 2000.0, "r": 70.0, "me": 9.109e-31, "qe": 1.602176634e-19, "hbar": 1.0546e-34}, {"phi": 4.6, "U": 1700.0, "r": 80.0, "me": 9.11e-31, "qe": 1.602176634e-19, "hbar": 1.055e-34}))


def s548_trap_modulation_frequency() -> Structure:
    return Structure(
        "S548", "Frequency of the modulation of the radius of a spherical hard-walled optical trap that drives an ultracold atom from its lowest s state to the second", "quantum mechanics",
        "infinite_spherical_well_s_state_gap_resonant_modulation_frequency_trap_opened_larger",
        (_in("R", "length", "μm", "radius of the trap when today's session begins", 5.0, (3.0, 8.0)),
         _in("M", "ratio", "1", "mass of the atom as a number of atomic mass units, a stated constant", 87.0, (30.0, 140.0), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("m", "mass", "kg", "mass of the atom", "M*u"),
         _co("E1", "energy", "J", "energy of the lowest s state of the atom in the trap", "pi**2*hbar**2/(2*m*R**2)"),
         _co("dE", "energy", "J", "energy of the second s state above that of the lowest s state", "(2**2 - 1)*E1"),
         _co("f", "frequency", "Hz", "frequency of the modulation of the radius that is resonant with the transition", "dE/(2*pi*hbar)")),
        "f",
        (Assumption("A-trap", "The trap is a sphere of the stated radius with impenetrable walls at every setting of the dial, the atom moves inside non-relativistically as a free particle of the stated mass, and it is in its lowest s state, whose radial "
                              "function is sin(pi r/R) over r.", "modelling", ("R", "M", "u", "hbar")),
         Assumption("A-levels", "The s states have the energy n^2 pi^2 hbar^2/(2 m R^2) with n half-wavelengths across the radius; a modulation of the radius is spherically symmetric and so couples s states, and it is resonant when its frequency is the "
                                "energy difference of the two states over 2 pi hbar.", "modelling", ("hbar",)),
         Assumption("A-open", "Turning the dial of the beam-shaping optics to open the trap to a larger radius, the trap staying a sphere about the same centre and its walls still impenetrable, adds the increase to the radius, so that R becomes R + q, "
                              "and the atom is loaded into the lowest s state of the trap as it then stands.", "boundary_condition", ("R",))),
        _spec("An ultracold atom is held in a spherical optical trap whose walls are so steep, at every setting of the dial on the beam-shaping optics that sets the radius, that the atom cannot penetrate them, and it moves inside, non-relativistically, "
              "as a free particle of mass {M} atomic mass units, where one atomic mass unit is {u} kg. When today's session begins the radius of the trap is {R} μm, a micrometre being a millionth of a metre. The atom is loaded into the lowest s state of the trap as it stands "
              "when the atom is loaded, that is, after any change to the radius, and the radius is then left unchanged. The energy of the lowest s state is π² times ħ² divided by twice the mass and by the square of the radius, where ħ is {hbar} J s, "
              "and the energy of the s state with n half-wavelengths across the radius is n² times that. The radius of the trap is then modulated at a single frequency to drive the atom to the second s state, n equal to two; a modulation of the radius "
              "is spherically symmetric and so couples s states, and it is resonant when its frequency is the energy difference of the two states divided by twice π times ħ.",
              "What is the frequency of the modulation that is resonant with the transition from the lowest s state to the second s state, counting the radius of the trap as it stands when the atom is loaded?",
              "frequency of the resonant modulation of the radius", "Hz",
              "A separate trap B in another apparatus has a resonant frequency of {v} {u}, but it is unrelated to this atom.",
              "A reference trap B has a resonant frequency of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the trapping.", "W", formats={"M": ".4g", "u": ".5g", "hbar": ".5g"}),
        ("R", 1.3), _solve_trap_modulation_frequency, 4,
        "the first two eigenvalues of the radial equation u'' = -eps u with u = 0 at r = 0 and at R, found by shooting and a scan for the sign changes, and the frequency from their difference, instead of the closed form 3 pi^2 hbar/(4 pi m R^2)",
        solver_rel_tol=1e-8,
        instances=({"R": 5.0, "M": 87.0, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"R": 4.0, "M": 87.0, "u": 1.6605e-27, "hbar": 1.0546e-34},
                   {"R": 6.0, "M": 39.0, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"R": 7.0, "M": 133.0, "u": 1.66e-27, "hbar": 1.055e-34}))


def s549_clock_fraction() -> Structure:
    return Structure(
        "S549", "Smallest fractional width of the line of an optical clock transition that a single laser pulse can resolve", "quantum mechanics",
        "energy_time_uncertainty_fourier_limited_fractional_line_width_probe_pulse_lengthened",
        (_in("lam", "length", "nm", "wavelength of the light that drives the transition", 698.0, (500.0, 900.0)),
         _in("T", "time", "ms", "duration of the probe pulse when today's session begins", 50.0, (20.0, 150.0)),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("h", "action", "J*s", "Planck's constant, a stated constant", 6.626e-34, (6.6e-34, 6.65e-34), provenance="assumed"),
         _co("nu", "frequency", "Hz", "frequency of the light that drives the transition", "c/lam"),
         _co("E0", "energy", "J", "energy of one photon of that light", "h*nu"),
         _co("dE", "energy", "J", "smallest uncertainty of the energy of the transition that the probe time allows", "h/(4*pi*T)"),
         _co("fr", "ratio", "parts per quadrillion", "fractional uncertainty of the energy of the transition, relative to the energy of one photon", "dE/E0")),
        "fr",
        (Assumption("A-estimate", "As an estimate, the uncertainty of the energy of the transition is the smallest that Delta E Delta t = hbar/2 allows when Delta t is the duration of the probe pulse, with hbar = h/(2 pi), and the fractional "
                                  "uncertainty is that over the energy h nu of one photon of the light.", "modelling", ("T", "h", "lam", "c")),
         Assumption("A-pulse", "Lengthening the probe pulse by a further time adds it to its duration, T becoming T + q, and the whole pulse probes the same transition.", "boundary_condition", ("T",))),
        _spec("In an optical clock a laser of wavelength {lam} nm drives a narrow transition of trapped atoms with a single probe pulse of duration {T} ms when today's session begins. As an estimate, take the uncertainty of the energy of the "
              "transition to be the smallest that the relation ΔE Δt = ħ/two allows when Δt is the duration of the pulse, with ħ equal to h divided by twice π. The fractional uncertainty is that energy uncertainty divided by the energy of one photon of the "
              "light, which is h times the frequency, the frequency being the speed of light divided by the wavelength. Take h to be {h} J s and the speed of light {c} m/s.",
              "What is the fractional uncertainty of the energy of the transition, counting the probe pulse as it stands when the atoms are probed?",
              "fractional uncertainty of the energy of the transition", "parts per quadrillion",
              "A separate clock B in another laboratory has a fractional uncertainty of {v} {u}, but it is unrelated to this transition.",
              "A reference clock B has a fractional uncertainty of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the probing.", "W", formats={"c": ".4g", "h": ".4g", "lam": ".4g"}),
        ("T", 1.3), _solve_clock_fraction, 4,
        "the rms spread of the angular frequency of a pulse of Gaussian field amplitude and rms intensity duration T, from the integrals of the squared slope and the squared amplitude, instead of the closed form h/(4 pi T) over h nu",
        solver_rel_tol=1e-9,
        instances=({"lam": 698.0, "T": 50.0, "c": 2.998e8, "h": 6.626e-34}, {"lam": 578.0, "T": 80.0, "c": 2.998e8, "h": 6.626e-34},
                   {"lam": 813.0, "T": 40.0, "c": 2.998e8, "h": 6.626e-34}, {"lam": 698.0, "T": 100.0, "c": 3.0e8, "h": 6.63e-34}))


def s550_lattice_frequency() -> Structure:
    return Structure(
        "S550", "Oscillation frequency of rubidium atoms in the wells of a deep optical lattice in the harmonic approximation", "quantum mechanics",
        "optical_lattice_sin_squared_well_harmonic_expansion_trap_frequency_lattice_power_raised",
        (_in("P", "power", "W", "power of the lattice beam when today's session begins", 20.0, (10.0, 40.0)),
         _in("eta", "ratio", "1/W", "depth of the lattice in recoil energies for each watt of beam power, a stated constant", 0.50, (0.35, 0.7), provenance="assumed"),
         _in("lam", "length", "nm", "wavelength of the lattice light", 1064.0, (780.0, 1100.0)),
         _in("M", "ratio", "1", "mass of a rubidium atom as a number of atomic mass units", 86.91, (84.9, 87.0), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("m", "mass", "kg", "mass of a rubidium atom", "M*u"),
         _co("k", "wave_number", "1/m", "wave number of the lattice light, which sets the period of the potential", "2*pi/lam"),
         _co("s", "ratio", "1", "depth of the lattice in recoil energies", "eta*P"),
         _co("f", "frequency", "kHz", "frequency of the small oscillations of an atom in one well", "hbar*k**2*sqrt(s)/(2*pi*m)")),
        "f",
        (Assumption("A-lattice", "The potential energy of an atom is V sin^2(k x) along the beam with V = s E_R, E_R = hbar^2 k^2/(2 m), and the atom oscillates in the bottom of one well with small amplitude, so that sin^2(k x) = (k x)^2 and the "
                                 "potential is harmonic with omega^2 = 2 V k^2/m = s hbar^2 k^4/m^2.", "modelling", ("eta", "lam", "M", "u", "hbar")),
         Assumption("A-power", "Turning up the single lattice laser by a further power, the beam keeping its wavelength and alignment, adds to the power of the beam, and the depth is proportional to the total power, so that P becomes P + q.",
                    "boundary_condition", ("P",))),
        _spec("Rubidium atoms are held in a one-dimensional optical lattice: a standing light wave of wavelength {lam} nm along the beam gives each atom the potential energy V sin²(k x), where k is twice π over the wavelength, x is measured along the "
              "beam and V is the depth of the lattice. The depth is s times the recoil energy ħ²k² divided by twice m, where m is the mass of an atom, and s is {eta} for every watt of power in the beam. When today's session begins the beam carries {P} W. Treat the bottom of one well as a harmonic "
              "oscillator, replacing sin²(kx) by (kx)² for small displacements, so that the angular frequency of the small oscillations of an atom satisfies ω² equal to twice V times k² divided by m. A rubidium atom has {M} atomic mass units, and one atomic mass unit is {u} kg; "
              "ħ is {hbar} J s.",
              "What is the frequency of the small oscillations of an atom in one well, counting the whole power of the beam as it stands when the atoms are held?",
              "frequency of the small oscillations of an atom in one well", "kHz",
              "A separate lattice B in another apparatus has a frequency of {v} {u}, but it is unrelated to these atoms.",
              "A reference lattice B has a frequency of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the trapping.", "m", equivalent="Hz", formats={"eta": ".3g", "lam": ".5g", "M": ".4g", "u": ".5g", "hbar": ".5g", "P": ".4g"}),
        ("P", 1.3), _solve_lattice_frequency, 6,
        "the curvature of V sin^2(k x) at the bottom of a well by a five-point numerical second derivative, omega = sqrt(V''/m), instead of the closed form hbar k^2 sqrt(s)/m",
        solver_rel_tol=1e-6,
        instances=({"P": 20.0, "eta": 0.50, "lam": 1064.0, "M": 86.91, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"P": 15.0, "eta": 0.60, "lam": 1064.0, "M": 86.91, "u": 1.6605e-27, "hbar": 1.0546e-34},
                   {"P": 30.0, "eta": 0.45, "lam": 850.0, "M": 84.91, "u": 1.6605e-27, "hbar": 1.0546e-34}, {"P": 25.0, "eta": 0.50, "lam": 1000.0, "M": 86.91, "u": 1.66e-27, "hbar": 1.055e-34}))


ALL = (s541_nanowire_well_level, s542_slit_spread, s543_lc_resonator_level, s544_thick_barrier, s545_neutron_reflection, s546_cloud_width, s547_field_emission,
       s548_trap_modulation_frequency, s549_clock_fraction, s550_lattice_frequency)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S541": "introductory", "S542": "introductory", "S543": "introductory", "S544": "intermediate", "S545": "intermediate",
    "S546": "intermediate", "S547": "upper-university", "S548": "upper-university", "S549": "upper-university", "S550": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S541": _plan(
        "S541",
        "The electron in the well moves as a free particle of the effective mass, and the lowest level of an infinite well of length L has the energy pi^2 hbar^2/(2 m L^2), that is pi^2 times the constant Kr over L^2. Find the constant for the effective mass, then the energy.",
        {"Kr": ("Constant for the effective mass, Kr = K/r", "The constant hbar^2/(2 m) varies as the inverse of the mass, and the effective mass is r times the free-electron mass."),
         "E1": ("Lowest level, E1 = pi^2 Kr/L^2", "The wave function has half a wavelength along the well, k = pi/L, and the energy is hbar^2 k^2/(2 m) = Kr k^2.")},
        "A longer well lowers the level, as one over the square of the length."),
    "S542": _plan(
        "S542",
        "The electrons gain the kinetic energy e U, so their momentum along the beam is sqrt(2 m e U); the smallest transverse momentum spread is hbar/(2 a), and the spread of direction is their ratio. Find the momentum, then the spread.",
        {"p": ("Momentum along the beam, p = sqrt(2 me e U)", "The kinetic energy e U equals p^2/(2 m) for the non-relativistic electrons."),
         "th": ("Spread of direction, th = hbar/(2 a p)", "The transverse momentum uncertainty hbar/(2 a) over the momentum along the beam is the angle in radians.")},
        "A higher voltage gives the electrons more momentum and so a smaller spread of direction."),
    "S543": _plan(
        "S543",
        "The resonator is a harmonic oscillator of angular frequency 1/sqrt(L C), and its level n has the energy (n + 1/2) hbar omega. Find the angular frequency, then the energy.",
        {"w": ("Angular frequency, w = 1/sqrt(L C)", "The resonance of a coil and a capacitor in parallel."),
         "E": ("Energy of the level, E = (n + 1/2) hbar w", "The levels of a harmonic oscillator are spaced by hbar omega, the lowest being half a quantum above the classical rest.")},
        "More capacitance lowers the angular frequency and so the energy of a given level."),
    "S544": _plan(
        "S544",
        "The kinetic energy of the electrons is e U; the decay constant inside the barrier is kappa = sqrt(2 m (V0 - E))/hbar, and the thick-barrier law gives 16 (E/V0)(1 - E/V0) exp(-2 kappa L). Find E, kappa, then the fraction.",
        {"E": ("Kinetic energy of the electrons, E = e U", "The electrons are accelerated from rest through the potential difference U, gaining e U."),
         "kap": ("Decay constant, kap = sqrt(2 me (V0 - E))/hbar", "Inside the barrier the wave function falls off as exp(-kappa x)."),
         "T": ("Fraction passing, T = 16 (E/V0)(1 - E/V0) exp(-2 kap L)", "The thick-barrier law, which holds for kappa L well above one.")},
        "A higher accelerating voltage raises the energy of the electrons towards the top of the barrier, so kappa falls and the fraction passing rises steeply."),
    "S545": _plan(
        "S545",
        "The neutrons gain the energy m g h in the fall, so their kinetic energy at the wall is E0 + m g h; the ratio of the wave number inside to that above is x = sqrt(1 - V/E), and the fraction reflected is ((1 - x)/(1 + x))^2. Find the energy, x, then the fraction.",
        {"Et": ("Kinetic energy at the wall, Et = E0 qn + m g h", "Free fall converts the potential energy m g h into kinetic energy."),
         "x": ("Wave-number ratio, x = sqrt(1 - V qn/Et)", "k2/k1 = sqrt((Et - V)/Et) because the kinetic energy inside the wall is lower by the step V."),
         "Rf": ("Fraction reflected, Rf = ((1 - x)/(1 + x))^2", "Matching the wave function and its slope at the step gives the reflection (k1 - k2)^2/(k1 + k2)^2.")},
        "A higher mouth gives the neutrons more energy above the step, so less is reflected and the fraction reflected falls towards zero."),
    "S546": _plan(
        "S546",
        "The atoms have the velocity spread hbar/(2 m s0) and the width grows in quadrature with it times the time. Find the mass, the velocity spread, then the width.",
        {"m": ("Mass of one atom, m = M u", "The number of atomic mass units times the mass of one atomic mass unit."),
         "sv": ("Velocity spread, sv = hbar/(2 m s0)", "The smallest momentum spread over the mass of an atom."),
         "s": ("Width at the imaging, s = sqrt(s0^2 + (sv t)^2)", "A free Gaussian packet spreads with the velocity spread times the time added in quadrature.")},
        "A longer delay lets the cloud spread further, and the width approaches sv t."),
    "S547": _plan(
        "S547",
        "The field at the apex is U/(5 r); the barrier is triangular and ends at xt = phi/(e F); the WKB exponent is (4/3) sqrt(2 m phi) xt/hbar and the probability exp(-S). Find F, xt, S, then the probability.",
        {"F": ("Field at the apex, F = U/(5 r)", "The field is the voltage over five times the radius of the apex."),
         "xt": ("Width of the barrier, xt = phi/(e F)", "The potential energy phi - e F x reaches the Fermi level at x = phi/(e F)."),
         "S": ("Exponent, S = (4/3) sqrt(2 me phi) xt/hbar", "Twice the integral of sqrt(2 m (phi - e F x))/hbar from 0 to xt."),
         "T": ("Tunnelling probability, T = exp(-S)", "The tunnelling probability in the WKB approximation with no prefactor.")},
        "A higher voltage raises the field, narrows the barrier and so raises the probability steeply."),
    "S548": _plan(
        "S548",
        "The lowest s state of an atom of mass m in an impenetrable sphere of radius R has the energy pi^2 hbar^2/(2 m R^2), and the s state with n half-wavelengths has n^2 times that. The resonant frequency is the gap between n = 2 and n = 1 over 2 pi hbar. Find the mass, the lowest energy, the gap, then the frequency.",
        {"m": ("Mass of the atom, m = M u", "The number of atomic mass units times the mass of one atomic mass unit."),
         "E1": ("Lowest s state, E1 = pi^2 hbar^2/(2 m R^2)", "The radial function sin(pi r/R)/r has half a wavelength across the radius, so that k = pi/R and E = hbar^2 k^2/(2 m)."),
         "dE": ("Gap to the second s state, dE = (2^2 - 1) E1", "The energy of the s state with n half-wavelengths is n^2 E1, so the gap from n = 1 to n = 2 is 3 E1."),
         "f": ("Resonant frequency, f = dE/(2 pi hbar)", "The photon-like relation: the frequency of a drive that is resonant with a transition is the energy difference over h = 2 pi hbar.")},
        "A larger trap confines less, so the gap falls as one over the square of the radius and the resonant frequency falls with it."),
    "S549": _plan(
        "S549",
        "The photon energy is h c/lam and the smallest energy uncertainty is hbar/(2 T) = h/(4 pi T); the fractional uncertainty is their ratio. Find the frequency, the photon energy, the energy uncertainty, then the fraction.",
        {"nu": ("Frequency of the light, nu = c/lam", "The frequency of light of the given wavelength."),
         "E0": ("Energy of one photon, E0 = h nu", "Planck's relation between energy and frequency."),
         "dE": ("Smallest energy uncertainty, dE = h/(4 pi T)", "Delta E = hbar/(2 Delta t) with Delta t = T and hbar = h/(2 pi)."),
         "fr": ("Fractional uncertainty, fr = dE/E0", "The energy uncertainty over the energy of one photon.")},
        "A longer probe pulse narrows the energy uncertainty in proportion."),
    "S550": _plan(
        "S550",
        "The depth in recoil energies is eta P; for a harmonic well omega^2 = 2 V k^2/m, which is s hbar^2 k^4/m^2, so f = hbar k^2 sqrt(s)/(2 pi m). Find the mass, the wave number, the depth, then the frequency.",
        {"m": ("Mass of one atom, m = M u", "The number of atomic mass units times the mass of one atomic mass unit."),
         "k": ("Wave number, k = 2 pi/lam", "The argument of the potential is k x with k set by the wavelength of the light."),
         "s": ("Depth in recoil energies, s = eta P", "The depth is proportional to the power of the beam."),
         "f": ("Frequency, f = hbar k^2 sqrt(s)/(2 pi m)", "omega = sqrt(2 V k^2/m) with V = s hbar^2 k^2/(2 m).")},
        "More power deepens the lattice and raises the frequency as the square root of the power."),
}
