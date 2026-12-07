"""M250 phase 3, quantum and solid-state batch: ten new DECOY-v2 structures S361 to S370 (the depth of a finite square well from its ground-state
energy, the root-mean-square displacement of a trapped ion in a vibrational level, the spread of the position of an electron in the first excited
state of a box, the exact transmission of a rectangular barrier, a normal Zeeman component, the time for a conduction electron to drift along a copper
wire, a Hall voltage, the current density of an intrinsic semiconductor, the temperature rise that closes a gap between two expanding rods, the
Einstein heat capacity of diamond), with gold solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_nucatom.py`: a typed graph of input and computed nodes, an
independently coded numeric solver, four numeric instantiations and a relevant edit that moves the answer. Every physical constant that the solution
uses (hbar c, the electron rest energy, hbar, the elementary charge, the electron mass, the speed of light, Boltzmann's and Planck's constants, the
gas constant, the atomic mass unit) is an input node with provenance "assumed", and its value is written in the base text. Every answer-deciding
condition (the model, the state, the boundary conditions) is stated in the base context; the role quantities of the v2.1 specs are in
`roles_m250p3_qsolid.py`. No numeral appears in a context except as an input node (fractions and powers are written in words).

Level: S361-S365 and S368 upper-university; S366, S367, S369, S370 introductory. Relations (computed nodes): S361 4, S362 4, S363 3, S364 4, S365 3,
S366 4, S367 3, S368 3, S369 4, S370 3.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

# --- solvers (independent routes; SI inputs in input-node order) -----------------------------------------------------------------------


def _ground_energy(depth, width, hbarc, mc2):
    # Even ground state of a finite well: the root of k tan(k L / 2) = sqrt(k0^2 - k^2) below pi / L (matching of the wave function and its slope).
    k0 = math.sqrt(2.0 * mc2 * depth) / hbarc
    top = min(k0, math.pi / width) * (1.0 - 1e-13)
    k = brentq(lambda x: x * math.tan(x * width / 2.0) - math.sqrt(max(k0 * k0 - x * x, 0.0)), 1e-6 * top, top, xtol=1e-30, rtol=1e-15)
    return hbarc**2 * k * k / (2.0 * mc2)


def _solve_well_depth(width, energy, hbarc, mc2):
    # The depth as the root of "ground-state energy of the well of that depth equals the measured one" (a nested bracketing root finder).
    infinite = (math.pi * hbarc / width) ** 2 / (2.0 * mc2)
    return float(brentq(lambda v: _ground_energy(v, width, hbarc, mc2) - energy, energy * (1.0 + 1e-9), 1e4 * infinite, xtol=1e-40, rtol=1e-14))


def _solve_ion_rms(mass_number, freq, n, mu, hbar):
    # The virial theorem: the mean potential energy of an oscillator is half of its energy (n + 1/2) hbar omega, and (1/2) m omega^2 <x^2> = <V>.
    m = mass_number * mu
    omega = 2.0 * math.pi * freq
    mean_potential = 0.5 * (n + 0.5) * hbar * omega
    return float(math.sqrt(2.0 * mean_potential / (m * omega * omega)))


def _solve_box_spread(length):
    # The first excited state psi = sqrt(2/L) sin(2 pi x / L): the mean and the mean square of the position by quadrature, then the standard deviation.
    def density(x):
        return 2.0 / length * math.sin(2.0 * math.pi * x / length) ** 2

    mean, _ = quad(lambda x: x * density(x), 0.0, length, epsabs=0.0, epsrel=1e-13, limit=200)
    mean_square, _ = quad(lambda x: x * x * density(x), 0.0, length, epsabs=0.0, epsrel=1e-13, limit=200)
    return float(math.sqrt(mean_square - mean * mean))


def _solve_barrier_transmission(energy, height, width, hbarc, mc2):
    # Matching of the wave function and its slope at the two faces as a complex linear system for (r, A, B, t); the transmission is |t|^2.
    k = math.sqrt(2.0 * mc2 * energy) / hbarc
    kappa = math.sqrt(2.0 * mc2 * (height - energy)) / hbarc
    ea, eb = math.exp(kappa * width), math.exp(-kappa * width)
    phase = np.exp(1j * k * width)
    matrix = np.array([[-1.0, 1.0, 1.0, 0.0],
                       [1j * k, kappa, -kappa, 0.0],
                       [0.0, ea, eb, -phase],
                       [0.0, kappa * ea, -kappa * eb, -1j * k * phase]], dtype=complex)
    rhs = np.array([1.0, 1j * k, 0.0, 0.0], dtype=complex)
    solution = np.linalg.solve(matrix, rhs)
    return float(abs(solution[3]) ** 2)


def _solve_zeeman_shift(lam, field, e, me, c):
    # The frequencies of the unshifted and the lowest component, then the two wavelengths c / nu and their difference.
    nu0 = c / lam
    nu_low = nu0 - e * field / (4.0 * math.pi * me)
    return float(c / nu_low - c / nu0)


def _solve_drift_time(ell, current, area, rho, atom_mass, per_atom, mu, e):
    # The charge of all the mobile electrons in the wire, n e A ell, divided by the current: the time in which the electrons of one end have all left.
    n = per_atom * rho / (atom_mass * mu)
    return float(n * e * area * ell / current)


def _solve_hall_voltage(current, field, thickness, rho, atom_mass, per_atom, mu, e):
    # A strip of arbitrary width w: the density n, the drift speed v = I / (n e w t), the Hall field E_H = v B and the voltage E_H w (w cancels).
    width = 1.0e-3
    n = per_atom * rho / (atom_mass * mu)
    drift = current / (n * e * width * thickness)
    return float(drift * field * width)


def _solve_intrinsic_current_density(temp, gap_volts, vn, vp, kb, h, me, e):
    # The effective density of states of a free-electron mass, Nc = 2 (2 pi m kB T / h^2)^(3/2), times the Boltzmann factor; the current density is e n (vn + vp).
    nc = 2.0 * (2.0 * math.pi * me * kb * temp / h**2) ** 1.5
    n = nc * math.exp(-gap_volts * e / (2.0 * kb * temp))
    return float(e * n * (vn + vp))


def _solve_rods_touch(ls, lb, gap, a_steel, a_brass):
    # The total growth of the two rods minus the gap as a function of the rise, with a bracketing root finder.
    return float(brentq(lambda dt: (a_steel * ls + a_brass * lb) * dt - gap, 1e-6, 1e6, xtol=1e-12, rtol=1e-14))


def _solve_einstein_heat_capacity(theta, temp, gas):
    # The derivative of the molar Einstein energy U = 3 R theta / (exp(theta / T) - 1) with respect to T (Richardson extrapolation of central differences).
    def energy(t):
        return 3.0 * gas * theta / math.expm1(theta / t)

    def central(h):
        return (energy(temp + h) - energy(temp - h)) / (2.0 * h)

    h = temp * 1e-3
    return float((4.0 * central(h / 2.0) - central(h)) / 3.0)


# --- structures ---------------------------------------------------------------------------------------------------------------------


def s361_finite_well_depth() -> Structure:
    return Structure(
        "S361", "Depth of a finite square well from the energy of its lowest level", "quantum mechanics",
        "finite_square_well_even_ground_state_matching_condition_depth_from_energy",
        (_in("L", "length", "nm", "width of the well", 0.30, (0.2, 0.47)),
         _in("E", "energy", "eV", "energy of the lowest level above the bottom of the well", 1.0, (0.5, 1.5)),
         _in("hbarc", "energy_length", "eV*nm", "Planck's constant over two pi times the speed of light, a stated constant", 197.327, (197.0, 197.5),
             provenance="assumed"),
         _in("mc2", "energy", "keV", "rest energy of the electron, a stated constant", 511.0, (510.0, 512.0), provenance="assumed"),
         _co("k", "wave_number", "1/m", "wave number of the electron inside the well", "sqrt(2*mc2*E)/hbarc"),
         _co("kap", "wave_number", "1/m", "decay constant of the wave function outside the well", "k*tan(k*L/2)"),
         _co("Eb", "energy", "eV", "energy of the level below the top of the well", "hbarc**2*kap**2/(2*mc2)"),
         _co("V0", "energy", "eV", "depth of the well", "E + Eb")),
        "V0",
        (Assumption("A-well", "The potential energy is zero inside the well, which is of the stated width, and has the same constant value on both sides outside; the electron moves along one direction, "
                    "non-relativistically, and the lowest level is the state without a node.", "boundary_condition", ("L", "E")),
         Assumption("A-matching", "The wave function and its slope are continuous at each wall, so that the even state satisfies k tan(kL/2) = kappa; hbar c and the rest energy of the electron are the stated constants.",
                    "modelling", ("hbarc", "mc2"))),
        _spec("An electron is bound in a one-dimensional square potential well in a sample. The well has width {L} nm; its potential energy is zero inside "
              "the well and has the same constant value on both sides outside it. The wave function and its slope are continuous at each wall, the motion is "
              "non-relativistic, and the electron is in the lowest level, whose wave function has no node and whose energy is {E} eV above the bottom of the well. "
              "Take ħc to be {hbarc} eV nm and the rest energy of the electron to be {mc2} keV.",
              "How far above the bottom of the well is the potential energy outside the well?", "depth of the well", "eV",
              "A separate well B in another sample has a depth of {v} {u}, but it is unrelated to this electron.",
              "A reference well B has a depth of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the binding.", "W", equivalent="J", formats={"hbarc": ".6g", "mc2": ".4g"}),
        ("L", 1.3), _solve_well_depth, 4,
        "the depth as the root of ground-state-energy(depth) = measured energy, each ground-state energy found as a root of k tan(kL/2) = sqrt(k0^2 - k^2), instead of the closed expression for the decay constant",
        solver_rel_tol=1e-8,
        instances=({"L": 0.30, "E": 1.0, "hbarc": 197.327, "mc2": 511.0},
                   {"L": 0.25, "E": 1.5, "hbarc": 197.327, "mc2": 511.0},
                   {"L": 0.35, "E": 0.8, "hbarc": 197.327, "mc2": 511.0},
                   {"L": 0.28, "E": 1.2, "hbarc": 197.3, "mc2": 511.0}))


def s362_ion_in_a_harmonic_trap() -> Structure:
    return Structure(
        "S362", "Root-mean-square displacement of a trapped ion in a vibrational level", "quantum mechanics",
        "harmonic_oscillator_level_rms_displacement_from_ladder_energy",
        (_in("M", "ratio", "1", "mass of the ion as a number of atomic mass units", 39.96, (6.0, 140.0)),
         _in("f", "frequency", "MHz", "frequency of the vibration of the ion in the trap", 1.2, (0.5, 3.0)),
         _in("n", "count", "1", "quantum number of the vibrational level of the ion", 2.0, (0.0, 5.0)),
         _in("mu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the vibration", "2*pi*f"),
         _co("m", "mass", "kg", "mass of the ion", "M*mu"),
         _co("x2", "area", "m^2", "mean square displacement of the ion from the centre of the trap", "(n + 1/2)*hbar/(m*w)"),
         _co("xr", "length", "nm", "root-mean-square displacement of the ion from the centre of the trap", "sqrt(x2)")),
        "xr",
        (Assumption("A-oscillator", "The ion moves along one direction in a potential energy that is exactly harmonic, of the stated frequency; the motion in the other directions is left out of account, "
                    "and the energy of the level of quantum number n is (n + 1/2) hbar omega.", "boundary_condition", ("f", "n")),
         Assumption("A-constants", "The mass of the ion is its number of atomic mass units times the stated mass of one unit, and hbar is the stated constant.", "modelling", ("M", "mu", "hbar"))),
        _spec("A single ion of mass {M} atomic mass units is confined along one direction by a trap in which its potential energy is exactly that of a harmonic "
              "oscillator of frequency {f} MHz, so that its angular frequency is twice pi times that frequency; the motion in the other directions is left out of account. "
              "When its motion is measured, the ion is prepared in the vibrational level of quantum number {n} of the trap as it is then, whose energy is the quantum number plus one half, times ħ, times the angular frequency. "
              "The centre of the trap is the point of lowest potential energy, and the trap keeps one frequency throughout the measurement. One atomic mass unit is {mu} kg and ħ is {hbar} J s.",
              "What is the root-mean-square displacement of the ion from the centre of the trap?", "root-mean-square displacement of the ion", "nm",
              "A separate crystal B in another laboratory has atoms that vibrate with a root-mean-square displacement of {v} {u}, but it is unrelated to this ion.",
              "A reference ion B has a root-mean-square displacement of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the vibration.", "W", equivalent="pm", formats={"mu": ".5g", "hbar": ".5g"}),
        ("f", 1.3), _solve_ion_rms, 5,
        "the mean potential energy as half of the energy of the level (the virial theorem) and then the mean square displacement from (1/2) m omega^2 <x^2>, instead of the closed expression with the zero-point length",
        solver_rel_tol=1e-9,
        instances=({"M": 39.96, "f": 1.2, "n": 2.0, "mu": 1.6605e-27, "hbar": 1.0546e-34},
                   {"M": 24.31, "f": 2.0, "n": 1.0, "mu": 1.6605e-27, "hbar": 1.0546e-34},
                   {"M": 9.012, "f": 3.0, "n": 3.0, "mu": 1.66e-27, "hbar": 1.0546e-34},
                   {"M": 137.3, "f": 0.8, "n": 4.0, "mu": 1.6605e-27, "hbar": 1.055e-34}))


def s363_position_spread_in_a_box() -> Structure:
    return Structure(
        "S363", "Spread of the position of an electron in the first excited state of a quantum wire", "quantum mechanics",
        "infinite_well_first_excited_state_position_standard_deviation",
        (_in("L", "length", "nm", "length of the quantum wire", 1.0, (0.5, 3.0)),
         _co("xm", "length", "nm", "mean position of the electron along the wire", "L/2"),
         _co("x2", "area", "m^2", "mean square position of the electron along the wire", "L**2*(1/3 - 1/(8*pi**2))"),
         _co("dx", "length", "nm", "standard deviation of the position of the electron", "sqrt(x2 - xm**2)")),
        "dx",
        (Assumption("A-box", "The wire is a one-dimensional box of the stated length with impenetrable walls; the potential energy is zero between them and infinite outside, and the electron is in the state "
                    "of quantum number two, whose wave function is sqrt(2/L) sin(2 pi x / L) between the walls, with x measured from one end.", "boundary_condition", ("L",)),),
        _spec("An electron moves along a straight quantum wire of length {L} nm, which is modelled as a one-dimensional box with impenetrable walls: the potential energy "
              "is zero between the walls and infinite outside them. When its position is measured, the electron is prepared in the first excited state of the wire then in place, whose wave function between the walls is the square root of two "
              "over the length, times the sine of twice pi times the distance from one end over the length, and is zero outside the walls.",
              "What is the standard deviation of the position of the electron along the wire?", "standard deviation of the position of the electron", "nm",
              "A separate dot B in another sample has a position spread of {v} {u}, but it is unrelated to this wire.",
              "A reference wire B has a position spread of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the confinement.", "W", equivalent="pm"),
        ("L", 1.3), _solve_box_spread, 1,
        "the mean position and the mean square position as quadratures of x psi^2 and x^2 psi^2 over the wire, then the square root of their difference",
        solver_rel_tol=1e-9,
        instances=({"L": 1.0}, {"L": 0.8}, {"L": 1.6}, {"L": 2.5}))


def s364_exact_barrier_transmission() -> Structure:
    return Structure(
        "S364", "Fraction of electrons that tunnel through an oxide layer", "quantum mechanics",
        "rectangular_barrier_exact_sinh_transmission_coefficient_below_the_top",
        (_in("E", "energy", "eV", "kinetic energy of the electrons in the metal", 1.5, (1.0, 3.0)),
         _in("V0", "energy", "eV", "height of the barrier above the potential energy in the metal", 4.0, (4.0, 6.0)),
         _in("a", "length", "nm", "thickness of the oxide layer", 0.40, (0.2, 0.8)),
         _in("hbarc", "energy_length", "eV*nm", "Planck's constant over two pi times the speed of light, a stated constant", 197.327, (197.0, 197.5),
             provenance="assumed"),
         _in("mc2", "energy", "keV", "rest energy of the electron, a stated constant", 511.0, (510.0, 512.0), provenance="assumed"),
         _co("kap", "wave_number", "1/m", "decay constant of the wave function inside the barrier", "sqrt(2*mc2*(V0 - E))/hbarc"),
         _co("x", "ratio", "1", "decay constant times the thickness of the barrier", "kap*a"),
         _co("den", "ratio", "1", "reciprocal of the transmission coefficient", "1 + V0**2*sinh(x)**2/(4*E*(V0 - E))"),
         _co("T", "ratio", "1", "fraction of the electrons that passes through the layer", "1/den")),
        "T",
        (Assumption("A-barrier", "The layer is a rectangular barrier of the stated height and thickness between two identical metals; the electrons arrive perpendicular to its faces with a kinetic energy lower than the height "
                    "of the barrier, and their motion is non-relativistic.", "boundary_condition", ("E", "V0", "a")),
         Assumption("A-waves", "The electrons are described by wave functions that, with their slopes, are continuous at both faces; hbar c and the rest energy of the electron are the stated constants.",
                    "modelling", ("hbarc", "mc2"))),
        _spec("In a tunnel junction a thin layer of oxide, of thickness {a} nm, separates two identical metal electrodes. For an electron the layer is a rectangular potential "
              "barrier whose top is {V0} eV above the potential energy in the metal on either side. Electrons of kinetic energy {E} eV in the metal move perpendicular to the "
              "faces of the layer towards it; this energy is lower than the height of the barrier. The electrons are described by wave functions that, with their slopes, "
              "are continuous at both faces of the layer, and their motion is non-relativistic. Take ħc to be {hbarc} eV nm and the rest energy of the electron to be {mc2} keV.",
              "What fraction of the electrons that arrive at the layer passes through it?", "fraction of the electrons that passes through the layer", "1",
              "A separate junction B in another laboratory passes a fraction {v} of its electrons, but it is unrelated to this layer.",
              "A reference layer B passes a fraction {v} of its electrons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the tunnelling.", "W", equivalent="1", formats={"hbarc": ".6g", "mc2": ".4g"}),
        ("a", 1.3), _solve_barrier_transmission, 5,
        "the transmission coefficient |t|^2 from the matching of the wave function and its slope at the two faces as a complex linear system, instead of the closed expression with the hyperbolic sine",
        solver_rel_tol=1e-8,
        instances=({"E": 1.5, "V0": 4.0, "a": 0.40, "hbarc": 197.327, "mc2": 511.0},
                   {"E": 2.0, "V0": 5.0, "a": 0.35, "hbarc": 197.327, "mc2": 511.0},
                   {"E": 1.2, "V0": 4.5, "a": 0.30, "hbarc": 197.327, "mc2": 511.0},
                   {"E": 2.5, "V0": 5.5, "a": 0.45, "hbarc": 197.3, "mc2": 511.0}))


def s365_zeeman_component() -> Structure:
    return Structure(
        "S365", "Wavelength shift of the lowest-frequency Zeeman component of a spectral line", "atomic",
        "normal_zeeman_triplet_lowest_component_wavelength_offset",
        (_in("lam", "length", "nm", "wavelength of the unshifted component of the line", 643.8, (400.0, 700.0)),
         _in("B", "magnetic_field", "T", "magnetic field through the lamp", 1.5, (0.5, 3.0)),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.604e-19), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.10e-31, 9.12e-31), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light in vacuum, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _co("nu0", "frequency", "Hz", "frequency of the unshifted component", "c/lam"),
         _co("dnu", "frequency", "Hz", "shift of the frequency for a change of one in the projection quantum number", "e*B/(4*pi*me)"),
         _co("dlam", "length", "pm", "wavelength of the lowest-frequency component minus that of the unshifted component", "lam*dnu/(nu0 - dnu)")),
        "dlam",
        (Assumption("A-levels", "Both levels of the line have zero total spin, the upper one has orbital angular momentum quantum number one and the lower one zero, so the line has three components; the energy of the upper "
                    "level shifts by m times the Bohr magneton times the field, with m = -1, 0, 1, and the shift is small and linear.", "boundary_condition", ("lam", "B")),
         Assumption("A-constants", "The shift of the photon frequency is m e B / (4 pi m_e); the elementary charge, the electron mass and the speed of light are the stated constants.", "modelling", ("e", "me", "c"))),
        _spec("A discharge lamp stands between the poles of an electromagnet that produces a uniform magnetic field of {B} T through the lamp. The lamp emits a spectral line "
              "of wavelength {lam} nm in vacuum when its atoms pass from an upper level to a lower level, both of total spin zero; the upper level has orbital angular momentum "
              "quantum number one and the lower level has orbital angular momentum zero. In the field the energy of the upper level shifts by m times the Bohr magneton times the "
              "field, where m is the projection quantum number, and the shift is small and linear, so that the line has one component for each value of m. The frequency of the "
              "component of projection quantum number m is the frequency of the unshifted line plus m times the elementary charge, times the field, over four pi times the "
              "mass of the electron. The elementary charge is {e} C, the mass of the electron is {me} kg and the speed of light is {c} m/s.",
              "By how much does the wavelength of the component of lowest frequency exceed that of the unshifted component?",
              "wavelength of the component of lowest frequency exceeds that of the unshifted component", "pm",
              "A separate lamp B in another laboratory has two lines that differ in wavelength by {v} {u}, but it is unrelated to this lamp.",
              "A reference line B has a component that exceeds the unshifted one by {v} {u}.",
              "A separate meter B reads {v} {u}, but it plays no part in the splitting.", "W", equivalent="nm", formats={"e": ".4g", "me": ".4g", "c": ".4g"}),
        ("B", 1.3), _solve_zeeman_shift, 5,
        "the two wavelengths c / nu of the unshifted and the lowest component and their difference, instead of the closed expression lambda dnu / (nu0 - dnu)",
        solver_rel_tol=1e-8,
        instances=({"lam": 643.8, "B": 1.5, "e": 1.602e-19, "me": 9.109e-31, "c": 2.998e8},
                   {"lam": 546.1, "B": 2.0, "e": 1.602e-19, "me": 9.109e-31, "c": 2.998e8},
                   {"lam": 589.0, "B": 1.2, "e": 1.602e-19, "me": 9.109e-31, "c": 3.0e8},
                   {"lam": 480.0, "B": 0.8, "e": 1.602e-19, "me": 9.11e-31, "c": 2.998e8}))


def s366_drift_time_along_a_copper_wire() -> Structure:
    return Structure(
        "S366", "Time for a conduction electron to drift along a copper wire", "solid state",
        "free_electron_density_drift_speed_transit_time_along_a_wire",
        (_in("ell", "length", "m", "length of the wire", 5.0, (1.0, 20.0)),
         _in("I", "current", "A", "current in the wire", 10.0, (2.0, 30.0)),
         _in("A", "area", "mm^2", "cross-sectional area of the wire", 2.5, (0.5, 10.0)),
         _in("rho", "density", "g/cm^3", "mass density of the metal", 8.96, (2.0, 20.0)),
         _in("Ma", "ratio", "1", "mass of one atom of the metal as a number of atomic mass units", 63.55, (20.0, 200.0)),
         _in("z", "count", "1", "number of conduction electrons contributed by each atom", 1.0, (1.0, 3.0)),
         _in("mu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.604e-19), provenance="assumed"),
         _co("rn", "volume", "m^3", "volume of metal for each conduction electron", "Ma*mu/(z*rho)"),
         _co("Qv", "volume_flow_rate", "m^3/s", "volume of metal that holds the electrons passing a cross-section each second", "I*rn/e"),
         _co("v", "speed", "m/s", "drift speed of the conduction electrons", "Qv/A"),
         _co("t", "time", "min", "time for a conduction electron to drift along the wire", "ell/v")),
        "t",
        (Assumption("A-drift", "The current is carried by the conduction electrons alone, all drifting at one speed, the same at every point of the wire, along its length; the wire has the same cross-section "
                    "everywhere.", "boundary_condition", ("ell", "I", "A")),
         Assumption("A-density", "The density of conduction electrons is the number per atom times the density of atoms, the mass density over the mass of one atom; the mass of one atomic mass unit and the "
                    "elementary charge are the stated constants.", "modelling", ("rho", "Ma", "z", "mu", "e"))),
        _spec("A copper wire of length {ell} m and the same cross-sectional area of {A} mm\u00b2 all along its length carries a steady current of {I} A. The mass density of copper is "
              "{rho} g/cm\u00b3, the mass of one copper atom is {Ma} atomic mass units and one atomic mass unit is {mu} kg. The number of conduction electrons contributed by each atom "
              "is {z}. The current is carried by these electrons alone, all drifting at one speed along the wire, the same at every point of it. The elementary charge is {e} C.",
              "How long does a conduction electron take to drift from one end of the wire to the other?", "time a conduction electron takes to drift from one end of the wire to the other", "min",
              "A separate wire B in another laboratory has electrons that take {v} {u} to drift along it, but it is unrelated to this wire.",
              "A reference wire B has an electron transit time of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the conduction.", "W", equivalent="h", formats={"mu": ".5g", "e": ".4g"}),
        ("ell", 1.3), _solve_drift_time, 8,
        "the charge of all the mobile electrons in the wire, n e A ell, divided by the current, instead of the drift speed and the length over it",
        solver_rel_tol=1e-9,
        instances=({"ell": 5.0, "I": 10.0, "A": 2.5, "rho": 8.96, "Ma": 63.55, "z": 1.0, "mu": 1.6605e-27, "e": 1.602e-19},
                   {"ell": 3.0, "I": 6.0, "A": 1.5, "rho": 10.49, "Ma": 107.87, "z": 1.0, "mu": 1.6605e-27, "e": 1.602e-19},
                   {"ell": 8.0, "I": 15.0, "A": 4.0, "rho": 2.70, "Ma": 26.98, "z": 3.0, "mu": 1.66e-27, "e": 1.602e-19},
                   {"ell": 12.0, "I": 20.0, "A": 6.0, "rho": 19.3, "Ma": 196.97, "z": 1.0, "mu": 1.6605e-27, "e": 1.6e-19}))


def s367_hall_voltage_of_a_copper_strip() -> Structure:
    return Structure(
        "S367", "Hall voltage across a thin copper strip carrying a current", "solid state",
        "hall_voltage_from_free_electron_density_of_a_metal_strip",
        (_in("I", "current", "A", "current along the strip", 12.0, (5.0, 25.0)),
         _in("B", "magnetic_field", "T", "magnetic field perpendicular to the face of the strip", 1.4, (0.5, 2.5)),
         _in("t", "length", "mm", "thickness of the strip", 0.20, (0.1, 0.5)),
         _in("rho", "density", "g/cm^3", "mass density of the metal", 8.96, (2.0, 20.0)),
         _in("Ma", "ratio", "1", "mass of one atom of the metal as a number of atomic mass units", 63.55, (20.0, 200.0)),
         _in("z", "count", "1", "number of conduction electrons contributed by each atom", 1.0, (1.0, 3.0)),
         _in("mu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.604e-19), provenance="assumed"),
         _co("rn", "volume", "m^3", "volume of metal for each conduction electron", "Ma*mu/(z*rho)"),
         _co("Qv", "volume_flow_rate", "m^3/s", "volume of metal that holds the electrons passing a cross-section each second", "I*rn/e"),
         _co("VH", "voltage", "μV", "Hall voltage between the edges of the strip", "B*Qv/t")),
        "VH",
        (Assumption("A-carriers", "The current is carried by the conduction electrons only, all drifting at one speed along the strip; in the steady state the Hall field across the width balances the magnetic "
                    "force on a drifting electron, and the field is uniform and perpendicular to the face of the strip.", "boundary_condition", ("I", "B", "t")),
         Assumption("A-density", "The density of conduction electrons is the number per atom times the density of atoms, the mass density over the mass of one atom; the mass of one atomic mass unit and the "
                    "elementary charge are the stated constants.", "modelling", ("rho", "Ma", "z", "mu", "e"))),
        _spec("A thin rectangular strip of copper of thickness {t} mm carries a steady current of {I} A along its length, in a uniform magnetic field of {B} T perpendicular "
              "to the face of the strip. The mass density of copper is {rho} g/cm³, the mass of one copper atom is {Ma} atomic mass units and one atomic mass unit is {mu} kg. "
              "The number of conduction electrons contributed by each atom is {z}. The current is carried by these electrons alone, all drifting at one speed along the strip; in the "
              "steady state the electric field across the width of the strip balances the magnetic force on a drifting electron. The elementary charge is {e} C.",
              "What is the Hall voltage between the two edges of the strip?", "Hall voltage between the two edges of the strip", "μV",
              "A separate probe B in another laboratory reads a Hall voltage of {v} {u}, but it is unrelated to this strip.",
              "A reference strip B shows a Hall voltage of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the Hall effect.", "W", equivalent="mV", formats={"mu": ".5g", "e": ".4g"}),
        ("B", 1.3), _solve_hall_voltage, 8,
        "the density of conduction electrons from the mass density, the drift speed v = I / (n e w t) for a strip of arbitrary width w, the Hall field v B and the voltage field times width, in which w cancels",
        solver_rel_tol=1e-9,
        instances=({"I": 12.0, "B": 1.4, "t": 0.20, "rho": 8.96, "Ma": 63.55, "z": 1.0, "mu": 1.6605e-27, "e": 1.602e-19},
                   {"I": 8.0, "B": 1.0, "t": 0.15, "rho": 10.49, "Ma": 107.87, "z": 1.0, "mu": 1.6605e-27, "e": 1.602e-19},
                   {"I": 20.0, "B": 2.0, "t": 0.30, "rho": 2.70, "Ma": 26.98, "z": 3.0, "mu": 1.66e-27, "e": 1.602e-19},
                   {"I": 15.0, "B": 0.9, "t": 0.25, "rho": 19.3, "Ma": 196.97, "z": 1.0, "mu": 1.6605e-27, "e": 1.6e-19}))


def s368_intrinsic_germanium_current_density() -> Structure:
    return Structure(
        "S368", "Current density in a crystal of pure germanium in an electric field", "solid state",
        "intrinsic_semiconductor_carrier_density_free_electron_mass_current_density",
        (_in("T", "temperature", "K", "temperature of the crystal", 300.0, (250.0, 350.0)),
         _in("Eg", "voltage", "V", "band gap of germanium, written in electronvolts as the same number of volts", 0.66, (0.5, 1.2)),
         _in("vn", "speed", "m/s", "drift speed of the electrons in the field", 390.0, (100.0, 600.0)),
         _in("vp", "speed", "m/s", "drift speed of the holes in the field", 190.0, (50.0, 300.0)),
         _in("kB", "heat_capacity", "J/K", "Boltzmann's constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("h", "action", "J*s", "Planck's constant, a stated constant", 6.626e-34, (6.62e-34, 6.63e-34), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.10e-31, 9.12e-31), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.604e-19), provenance="assumed"),
         _co("x", "ratio", "1", "band gap over twice the thermal energy", "Eg*e/(2*kB*T)"),
         _co("lamT", "length", "m", "thermal wavelength of a particle of the electron mass", "h/sqrt(2*pi*me*kB*T)"),
         _co("J", "current_density", "A/m^2", "current density in the crystal", "2*exp(-x)*e*(vn + vp)/lamT**3")),
        "J",
        (Assumption("A-intrinsic", "The germanium is pure, so that every carrier comes from the thermal excitation of an electron across the gap, and the electrons and the holes are equal in number per unit volume; "
                    "both have the mass of a free electron and the density of each is 2 (2 pi m k T / h^2)^(3/2) exp(-Eg / (2 k T)).", "modelling", ("T", "Eg")),
         Assumption("A-drift", "In the field the electrons and the holes drift at the stated speeds and both kinds contribute to the current in the direction of the field; Boltzmann's constant, Planck's constant, "
                    "the electron mass and the elementary charge are the stated constants.", "boundary_condition", ("vn", "vp", "kB", "h", "me", "e"))),
        _spec("A crystal of pure germanium, with no impurities, is held at a temperature of {T} K in a uniform electric field. In a simple model the electrons of the "
              "conduction band and the holes of the valence band each have the mass of a free electron, thermal excitation across the gap makes their numbers per unit volume "
              "equal, and each is equal to twice the three-halves power of twice pi times the electron mass times Boltzmann's constant times the temperature over the square of "
              "Planck's constant, multiplied by the exponential of minus the band gap over twice Boltzmann's constant times the temperature. The band gap is {Eg} eV, where one "
              "electronvolt is the elementary charge times one volt. In the field the electrons drift at {vn} m/s and the holes at {vp} m/s, and both kinds of carrier "
              "contribute to the current in the direction of the field. Take Boltzmann's constant to be {kB} J/K, Planck's constant {h} J s, the mass of the electron {me} kg "
              "and the elementary charge {e} C.",
              "What is the current density in the crystal?", "current density in the crystal", "A/m^2",
              "A separate wire B in another laboratory carries a current density of {v} {u}, but it is unrelated to this crystal.",
              "A reference crystal B carries a current density of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the conduction.", "W", equivalent=None,
              formats={"kB": ".4g", "h": ".4g", "me": ".4g", "e": ".4g"}),
        ("T", 1.1), _solve_intrinsic_current_density, 8,
        "the carrier density as the effective density of states 2 (2 pi m kB T / h^2)^(3/2) times the Boltzmann factor, then e n (vn + vp), instead of the thermal wavelength",
        solver_rel_tol=1e-9,
        instances=({"T": 300.0, "Eg": 0.66, "vn": 390.0, "vp": 190.0, "kB": 1.381e-23, "h": 6.626e-34, "me": 9.109e-31, "e": 1.602e-19},
                   {"T": 280.0, "Eg": 0.72, "vn": 420.0, "vp": 210.0, "kB": 1.381e-23, "h": 6.626e-34, "me": 9.109e-31, "e": 1.602e-19},
                   {"T": 330.0, "Eg": 0.60, "vn": 360.0, "vp": 170.0, "kB": 1.38e-23, "h": 6.626e-34, "me": 9.109e-31, "e": 1.602e-19},
                   {"T": 260.0, "Eg": 0.80, "vn": 450.0, "vp": 230.0, "kB": 1.381e-23, "h": 6.63e-34, "me": 9.11e-31, "e": 1.602e-19}))


def s369_rods_closing_a_gap() -> Structure:
    return Structure(
        "S369", "Temperature rise at which a steel rod and a brass rod meet across a gap", "solid state",
        "linear_expansion_two_rods_end_to_end_between_walls_gap_closing_temperature_rise",
        (_in("Ls", "length", "m", "length of the steel rod", 1.20, (0.5, 2.0)),
         _in("Lb", "length", "m", "length of the brass rod", 0.80, (0.3, 1.5)),
         _in("gap", "length", "mm", "gap between the ends of the two rods", 1.5, (0.5, 3.0)),
         _in("asteel", "expansion_coefficient", "1/K", "coefficient of linear expansion of steel, a stated constant", 0.0000117, (0.0000100, 0.0000140),
             provenance="assumed"),
         _in("abrass", "expansion_coefficient", "1/K", "coefficient of linear expansion of brass, a stated constant", 0.0000189, (0.0000170, 0.0000210),
             provenance="assumed"),
         _co("ss", "expansion_coefficient", "1/K", "growth of the steel rod per kelvin as a fraction of the gap", "asteel*Ls/gap"),
         _co("sb", "expansion_coefficient", "1/K", "growth of the brass rod per kelvin as a fraction of the gap", "abrass*Lb/gap"),
         _co("sn", "expansion_coefficient", "1/K", "growth of both rods per kelvin as a fraction of the gap", "ss + sb"),
         _co("dT", "temperature_change", "K", "temperature rise at which the rods touch", "1/sn")),
        "dT",
        (Assumption("A-rods", "The two rods lie end to end on a straight line, each against a rigid wall that neither moves nor expands, with the stated gap between their ends; they are free to expand along their "
                    "length, are heated uniformly and stay straight.", "boundary_condition", ("Ls", "Lb", "gap")),
         Assumption("A-linear", "The length of each rod grows in proportion to its length and to the temperature rise, with the stated coefficient of linear expansion of its material, which does not depend on the "
                    "temperature.", "modelling", ("asteel", "abrass"))),
        _spec("A steel rod of length {Ls} m and a brass rod of length {Lb} m lie end to end on a straight line, each with its far end against a rigid wall that neither moves "
              "nor expands, and a gap of {gap} mm separates the ends of the two rods; the walls are set so that, with the rods in place, this gap separates their ends. Both rods are free to expand along their length, stay straight and are heated uniformly. The "
              "length of each rod grows in proportion to its length and to the temperature rise: the coefficient of linear expansion is {asteel} per kelvin for steel and {abrass} "
              "per kelvin for brass, and neither depends on the temperature.",
              "By how much must the temperature rise for the rods to touch?", "temperature rise for the rods to touch", "K",
              "A separate bar B in another workshop warms up by {v} {u}, but it is unrelated to these rods.",
              "A reference pair of rods B touches after a rise of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the expansion.", "W", equivalent=None,
              formats={"asteel": ".3g", "abrass": ".3g"}),
        ("Lb", 1.3), _solve_rods_touch, 5,
        "the rise as the root of (growth of the steel + growth of the brass) = gap, found with a bracketing root finder, instead of the reciprocal of the sum of the fractional growths per kelvin",
        solver_rel_tol=1e-9,
        instances=({"Ls": 1.20, "Lb": 0.80, "gap": 1.5, "asteel": 0.0000117, "abrass": 0.0000189},
                   {"Ls": 1.00, "Lb": 1.00, "gap": 1.2, "asteel": 0.0000117, "abrass": 0.0000189},
                   {"Ls": 1.50, "Lb": 0.60, "gap": 2.0, "asteel": 0.000012, "abrass": 0.000019},
                   {"Ls": 0.90, "Lb": 0.70, "gap": 1.0, "asteel": 0.0000117, "abrass": 0.0000189}))


def s370_einstein_heat_capacity_of_diamond() -> Structure:
    return Structure(
        "S370", "Molar heat capacity of diamond in the Einstein model", "solid state",
        "einstein_solid_molar_heat_capacity_at_stated_temperature",
        (_in("theta", "temperature", "K", "Einstein temperature of diamond", 1320.0, (1000.0, 1600.0)),
         _in("T", "temperature", "K", "temperature of the specimen", 300.0, (150.0, 600.0)),
         _in("Rg", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed"),
         _co("x", "ratio", "1", "Einstein temperature over the temperature of the specimen", "theta/T"),
         _co("f", "ratio", "1", "heat capacity per oscillator in units of the Boltzmann constant", "x**2*exp(x)/(exp(x) - 1)**2"),
         _co("c", "molar_heat_capacity", "J/(mol*K)", "molar heat capacity of the diamond at constant volume", "3*Rg*f")),
        "c",
        (Assumption("A-einstein", "Each atom is three independent harmonic oscillators of one frequency, with equally spaced energy levels, in thermal equilibrium at the temperature of the specimen; only the "
                    "vibrations of the atoms contribute and the volume is constant.", "boundary_condition", ("theta", "T")),
         Assumption("A-gas", "The molar gas constant is the stated constant; one mole holds three moles of oscillators.", "modelling", ("Rg",))),
        _spec("A specimen of diamond is at a temperature of {T} K. In Einstein's model every atom of the diamond is three independent harmonic oscillators of one "
              "frequency, with equally spaced energy levels, in thermal equilibrium at the temperature of the specimen, and the energy of one quantum is Boltzmann's constant "
              "times the Einstein temperature, which is {theta} K for diamond. Only the vibrations of the atoms contribute to the heat capacity, and the volume stays constant. "
              "The molar gas constant is {Rg} J/(mol K).",
              "What is the molar heat capacity of the diamond?", "molar heat capacity of the diamond", "J/(mol*K)",
              "A separate crystal B in another laboratory has a molar heat capacity of {v} {u}, but it is unrelated to this specimen.",
              "A reference specimen B has a molar heat capacity of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the heating.", "W", equivalent=None),
        ("T", 1.3), _solve_einstein_heat_capacity, 3,
        "the heat capacity as the numerical derivative of the molar Einstein energy 3 R theta / (exp(theta/T) - 1) with respect to the temperature, instead of the closed expression",
        solver_rel_tol=1e-6,
        instances=({"theta": 1320.0, "T": 300.0, "Rg": 8.314},
                   {"theta": 1150.0, "T": 250.0, "Rg": 8.314},
                   {"theta": 1320.0, "T": 450.0, "Rg": 8.31},
                   {"theta": 1500.0, "T": 350.0, "Rg": 8.314}))


ALL = (s361_finite_well_depth, s362_ion_in_a_harmonic_trap, s363_position_spread_in_a_box, s364_exact_barrier_transmission, s365_zeeman_component,
       s366_drift_time_along_a_copper_wire, s367_hall_voltage_of_a_copper_strip, s368_intrinsic_germanium_current_density, s369_rods_closing_a_gap,
       s370_einstein_heat_capacity_of_diamond)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S361": "upper-university", "S362": "upper-university", "S363": "upper-university", "S364": "upper-university", "S365": "upper-university",
    "S366": "introductory", "S367": "introductory", "S368": "upper-university", "S369": "introductory", "S370": "introductory",
}

# --- gold solution plans ----------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S361": _plan(
        "S361",
        "The lowest level of a finite well is an even state: inside the well the wave function is a cosine of wave number k, outside it decays with constant kappa, and "
        "matching the wave function and its slope at a wall gives kappa = k tan(kL/2). Find k from the energy, then kappa, the energy of the level below the top, and then the depth.",
        {"k": ("Wave number inside the well, k = sqrt(2 m E)/hbar = sqrt(2 mc^2 E)/(hbar c)", "Inside the well the potential energy is zero, so the energy E of the level is hbar^2 k^2/(2 m)."),
         "kap": ("Matching of the wave function cos(kx) and its slope at the wall x = L/2 to the decaying exponential, kappa = k tan(kL/2)", "Dividing the slope by the wave function at the wall gives -k tan(kL/2) inside and -kappa outside, for the state without a node."),
         "Eb": ("Energy below the top of the well, hbar^2 kappa^2/(2 m)", "Outside the well the wave function decays as exp(-kappa x), where kappa is set by the energy needed to reach the top of the well."),
         "V0": ("Depth of the well, V_0 = E + hbar^2 kappa^2/(2 m)", "The top of the well lies above the level by the energy that sets the decay of the wave function.")},
        "The depth is larger than the energy of the level, and it grows without bound as the energy approaches that of the infinite well of the same width, pi^2 hbar^2/(2 m L^2); for these values the level is about a quarter of it."),
    "S362": _plan(
        "S362",
        "In the level of quantum number n the energy is (n + 1/2) hbar omega and the mean square displacement of the oscillator follows from it. Find the angular frequency, the mass "
        "of the ion, the mean square displacement and its square root.",
        {"w": ("Angular frequency, omega = 2 pi f", "The angular frequency is twice pi times the frequency of the vibration."),
         "m": ("Mass of the ion, m = M times the atomic mass unit", "The ion has M atomic mass units."),
         "x2": ("Mean square displacement, <x^2> = (n + 1/2) hbar/(m omega)", "The mean potential energy is half of the energy of the level, and (1/2) m omega^2 <x^2> equals it."),
         "xr": ("Root-mean-square displacement, sqrt(<x^2>)", "The mean displacement from the centre of the trap is zero, so the root of the mean square is the spread about the centre.")},
        "The displacement is of the order of ten nanometres for a calcium ion in a megahertz trap, and it grows as the square root of n + 1/2 and falls as the inverse square root of the frequency."),
    "S363": _plan(
        "S363",
        "The standard deviation of the position is the root of the mean square position minus the square of the mean, taken with the probability density of the first excited state. Find the mean "
        "position, the mean square position and then the standard deviation.",
        {"xm": ("Mean position of the electron, <x> = L/2 by symmetry", "The probability density of the state is symmetric about the middle of the wire."),
         "x2": ("Mean square position, L^2 (1/3 - 1/(8 pi^2))", "The integral of x^2 times (2/L) sin^2(2 pi x/L) over the wire is L^2/3 minus L^2/(8 pi^2)."),
         "dx": ("Standard deviation, sqrt(<x^2> - <x>^2)", "The spread about the mean is the root of the difference of the mean square and the square of the mean.")},
        "The spread is about a quarter of the length of the wire, 0.27 L, a little below the 0.29 L of a uniform distribution because the weight lies at the two quarter points, and it scales with the length."),
    "S364": _plan(
        "S364",
        "For an energy below the top of a rectangular barrier the wave inside the barrier decays exponentially; matching the wave function and its slope at both faces gives the exact transmission "
        "coefficient with a hyperbolic sine. Find the decay constant, its product with the thickness, the reciprocal of the transmission and the transmission.",
        {"kap": ("Decay constant inside the barrier, kappa = sqrt(2 m (V_0 - E))/hbar", "Inside the barrier the kinetic energy is negative, E - V_0, so the wave function falls as exp(-kappa x)."),
         "x": ("Product of the decay constant and the thickness, kappa a", "The thickness sets how many decay lengths the wave crosses."),
         "den": ("Reciprocal of the transmission, 1 + V_0^2 sinh^2(kappa a)/(4 E (V_0 - E))", "Matching the wave function and its slope at both faces and eliminating the amplitudes in the barrier gives the exact coefficient."),
         "T": ("Transmission coefficient, T = 1/den, the fraction that passes", "The fraction of the electrons passing through is the transmission coefficient.")},
        "The fraction is much less than one for a barrier several decay lengths thick, and for a thick barrier it falls as exp(-2 kappa a), as the closed expression shows."),
    "S365": _plan(
        "S365",
        "The upper level of orbital angular momentum one splits into three, shifting the photon frequency by m times a fixed amount, so the line has three components. The one of lowest frequency has "
        "m = -1. Find the frequency of the line, the frequency shift for one unit of m and then the offset of the wavelength of that component.",
        {"nu0": ("Frequency of the unshifted line, nu_0 = c/lambda", "The frequency of a photon is the speed of light over its wavelength."),
         "dnu": ("Frequency shift for one unit of m, e B/(4 pi m_e)", "The shift of the energy is m mu_B B, with the Bohr magneton e hbar/(2 m_e), and dividing by h gives the shift of the frequency."),
         "dlam": ("Wavelength offset of the m = -1 component, lambda dnu/(nu_0 - dnu)", "The lowest component has the frequency nu_0 - dnu, so its wavelength is c/(nu_0 - dnu) and the difference from c/nu_0 simplifies to this.")},
        "The offset is a few hundredths of a nanometre for visible light in a field of a few tesla, a fraction of order 5e-5 of the wavelength, which grows in proportion to the field."),
    "S366": _plan(
        "S366",
        "The mobile electrons all drift at one speed, so the drift speed is the volume of metal that holds the electrons crossing a section each second, divided by the area, and the time is the length over it. "
        "Find the volume of metal for each electron, the volume per second, the drift speed and then the time.",
        {"rn": ("Volume of metal for each conduction electron, M u/(z rho)", "The mass of one atom over the mass density is the volume for one atom, and each atom gives z electrons."),
         "Qv": ("Volume that holds the electrons passing a section each second, (I/e) times the volume for each electron", "The current over the charge of an electron is the number of electrons passing a section each second."),
         "v": ("Drift speed of the electrons, v = Q_v/A, the volume per second over the area", "The electrons that pass a section in one second fill a length v of wire of cross-section A."),
         "t": ("Time to drift along the wire, t = ell/v", "All the electrons drift at one speed along the whole length.")},
        "The drift speed is a fraction of a millimetre per second for a few amperes in a wire of a few square millimetres, so the transit time of a wire of a few metres is of the order of hours."),
    "S367": _plan(
        "S367",
        "The Hall field balances the magnetic force on a drifting electron, so the Hall voltage is the drift speed times the field times the width, and the width cancels. Find the volume of metal for each electron, the "
        "volume of metal that holds the electrons crossing a section per second, and then the voltage.",
        {"rn": ("Volume of metal for each conduction electron, M u/(z rho)", "The mass of one atom over the mass density is the volume for one atom, and each atom gives z electrons."),
         "Qv": ("Volume that holds the electrons passing a section each second, (I/e) times the volume for each electron", "The current over the charge of an electron is the number of electrons passing each second."),
         "VH": ("Hall voltage, V_H = B Q_v/t, the width cancelling", "The drift speed is Q_v/(w t), the Hall field is v B and the voltage is the field times the width w, so w cancels.")},
        "The voltage is a few microvolts for a copper strip, small because the density of electrons in a metal is large, and it grows in proportion to the current and the field and in inverse proportion to the thickness."),
    "S368": _plan(
        "S368",
        "In the pure crystal the electrons and the holes are equal in number, each with the density of states of a free-electron mass times the Boltzmann factor of the gap; the current density is the charge times that density "
        "times the sum of the drift speeds. Find the band gap over twice the thermal energy, the thermal wavelength, and then the current density.",
        {"x": ("Exponent of the Boltzmann factor, E_g e/(2 k_B T)", "The gap in joules is the number of electronvolts times the elementary charge; the factor for each carrier is exp(-E_g/(2 k_B T))."),
         "lamT": ("Thermal wavelength, h/sqrt(2 pi m k_B T)", "The density of states 2 (2 pi m k_B T/h^2)^(3/2) equals 2 over the cube of this wavelength."),
         "J": ("Current density, J = e n (v_n + v_p) with n = 2 exp(-x)/lambda_T^3", "Both kinds of carrier contribute, each with its density, the elementary charge and its drift speed.")},
        "The carrier density is of the order of 1e19 to 1e20 per cubic metre, in line with measured values for germanium near room temperature, and it rises steeply with the temperature through the exponent."),
    "S369": _plan(
        "S369",
        "Each rod grows in proportion to its length and the temperature rise; the rods touch when their total growth equals the gap. Write the growth per kelvin of each rod as a fraction of the gap, add them and take the "
        "reciprocal.",
        {"ss": ("Growth of the steel rod per kelvin over the gap, alpha_s L_s/g", "The linear expansion of the steel rod is alpha_s L_s per kelvin."),
         "sb": ("Growth of the brass rod per kelvin over the gap, alpha_b L_b/g", "The linear expansion of the brass rod is alpha_b L_b per kelvin."),
         "sn": ("Total growth per kelvin over the gap, ss + sb", "The two growths close the same gap, so they add."),
         "dT": ("Temperature rise at which the rods touch, 1/(ss + sb)", "The rods touch when the rise times the total growth per kelvin equals the gap.")},
        "The rise is of the order of fifty kelvin for a gap of a millimetre or two and a metre of each metal, and it falls in inverse proportion to either length."),
    "S370": _plan(
        "S370",
        "In the Einstein model the molar energy of the oscillators is 3 R theta/(exp(theta/T) - 1) and the heat capacity is its derivative with respect to the temperature. Find theta/T, the heat capacity per oscillator in units of "
        "the Boltzmann constant and then the molar value.",
        {"x": ("Ratio of the Einstein temperature to the temperature, x = theta/T", "The Boltzmann factor of one quantum is exp(-theta/T)."),
         "f": ("Heat capacity per oscillator in units of k_B, x^2 e^x/(e^x - 1)^2", "The derivative of the mean energy k_B theta/(e^x - 1) of one oscillator with respect to the temperature gives this function."),
         "c": ("Molar heat capacity, 3 R f", "One mole of atoms is three moles of oscillators, each contributing R f.")},
        "The value is far below the classical 3 R, 24.9 J/(mol K), because the temperature is well below the Einstein temperature, and it tends to 3 R when the temperature is much higher."),
}
