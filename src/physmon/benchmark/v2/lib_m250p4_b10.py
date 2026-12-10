"""M500 phase 4, batch b10: ten new DECOY-v2 structures S491 to S500 in statistical physics (the least heat that resets a register of two-state spins, the energy of the thermal radiation in a furnace
cavity, the entropy of an Einstein solid, the heat that warms a diatomic gas whose vibration is frozen, the kinetic energy of the conduction electrons of an alkali metal, the Sackur-Tetrode entropy of
neon, the rate at which photons leave a hole in a furnace cavity, the entropy of two-level defect centres, the heat that warms a crystal in the Debye T-cubed regime, and the power that a grey plate
radiates in a narrow band by Planck's law), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b09.py`: a typed graph of input and computed nodes, an independently coded numeric solver (a Shannon sum over the
states of the elements; a quadrature of the Planck spectrum; the logarithm of a binomial coefficient by log-gamma; the internal energy from a partition function by a complex-step derivative; the density of
states filled to a Fermi energy found by root finding; the partition function of the classical gas with the logarithm of the factorial by log-gamma; the number density of photons by a quadrature over the
Bose-Einstein distribution; the two-level partition function; the Debye function by quadrature; the exitance per unit frequency converted to a band in wavelength), four numeric instantiations and a
relevant edit that moves the answer. Every answer-deciding condition (equilibrium at a stated temperature, which particles and their spin, that they are free and do not interact, the energy levels and their
degeneracy and that every other level is negligible, the law of the radiation and the emissivity of the surface, that the electrons are far below the Fermi temperature, that the vibration of a molecule is not
excited, that the crystal is far below its Debye temperature, the process that resets the register, and every constant with its value) is stated in the base context; the role quantities of the v2.1 specs are in
`roles_m250p4_b10.py`. No numeral appears in a context except as an input node.

Statistical physics is the topic: entropy and information, two-level systems, black-body radiation, Bose and Fermi gases and specific heats. The batch avoids the programs of S227 (the mean energy of a gas with a
degenerate excited level), S347 (the excess of a spin-one-half paramagnet), S223, S224 and S230 (entropies of mixing and of contact), S256 (the classical lattice heat), S370 (the Einstein heat capacity of diamond),
S82 and S282 (the Wien peak) and the batch b09 (kinetic theory and effusion of molecules).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S491, S492, S493 introductory; S494, S495, S496 intermediate (three relations); S497, S498, S499, S500 upper-university.
Relations (computed nodes): S491 2, S492 2, S493 2, S494 3, S495 3, S496 3, S497 4, S498 4, S499 4, S500 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gammaln

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, temp, power, length, time = (dm.UNITS["J"].dim, dm.UNITS["K"].dim, dm.UNITS["W"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim)
    one = dm.UNITS["1"].dim
    extra = (("1/mol", dm.UNITS["mol"].dim ** -1, 1.0),
             ("Gbit", one, 1e9),
             ("septillion", one, 1e24),
             ("sextillion", one, 1e21),
             ("%", one, 0.01),
             ("meV", energy, 1.602176634e-22),
             ("pJ/K", energy / temp, 1e-12),
             ("mJ/K", energy / temp, 1e-3),
             ("μJ/K^4", energy / temp ** 4, 1e-6),
             ("K^4", temp ** 4, 1.0),
             ("mJ/m^3", energy / length ** 3, 1e-3),
             ("W/(m^2*K^4)", power / length ** 2 / temp ** 4, 1.0),
             ("1/(m^2*s)", length ** -2 / time, 1.0),
             ("1/m^3", length ** -3, 1.0),
             ("quadrillion per second", time ** -1, 1e15),
             ("GW/m^3", power / length ** 3, 1e9))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

EV = 1.602176634e-19

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_reset_heat(nb, t, kb):
    # The entropy of the register is the Shannon entropy of the two equally likely states of an element, summed over the elements; the least heat is the temperature times it.
    probabilities = np.array([0.5, 0.5])
    per_element = float(-np.sum(probabilities * np.log(probabilities)))
    return float(t * nb * kb * per_element)


def _solve_cavity_energy(a, length, t, sigma, c):
    # The energy density is the integral of the Planck spectrum; the prefactor 8 pi k^4/(h^3 c^3) is expressed through the Stefan-Boltzmann constant, 60 sigma/(pi^4 c), and the
    # dimensionless integral of x^3/(exp(x) - 1) is done by quadrature.
    integral = quad(lambda x: x ** 3 / math.expm1(x), 1e-12, 80.0, epsabs=0.0, epsrel=1e-13)[0]
    density = 60.0 * sigma / (math.pi ** 4 * c) * t ** 4 * integral
    return float(density * a * length)


def _solve_einstein_entropy(nosc, energy, eps, kb, qm):
    # The number of ways of sharing q quanta among N oscillators is Gamma(q + N)/(Gamma(q + 1) Gamma(N)); its logarithm is found with the log-gamma function, without Stirling's formula.
    quanta = energy / (eps * qm)
    return float(kb * (gammaln(quanta + nosc) - gammaln(quanta + 1.0) - gammaln(nosc)))


def _solve_diatomic_heat(m, mm, t1, t2, r):
    # The internal energy of the gas is n R T^2 d(ln Z)/dT with the classical partition function Z proportional to T^(5/2) (three translations and two rotations); the derivative is taken by the
    # complex-step method and the heat at constant volume is the change of the internal energy.
    amount = m / mm

    def internal(temperature):
        step = 1e-30
        slope = np.imag(2.5 * np.log(temperature + 1j * step)) / step
        return amount * r * temperature ** 2 * slope

    return float(internal(t2) - internal(t1))


def _solve_electron_kinetic_energy(m, rho, mm, na, hbar, me):
    # The Fermi energy is found by root finding on the number of states below it, from the density of states of free electrons with the two spin directions, and the kinetic energy is the
    # integral of the energy over the filled states.
    volume = m / rho
    electrons = m * na / mm
    prefactor = volume / (2.0 * math.pi ** 2) * (2.0 * me / hbar ** 2) ** 1.5

    def count(fermi):
        return prefactor * quad(lambda e: math.sqrt(e / fermi), 0.0, fermi, epsabs=0.0, epsrel=1e-13)[0] * math.sqrt(fermi)

    guess = hbar ** 2 / (2.0 * me) * (3.0 * math.pi ** 2 * electrons / volume) ** (2.0 / 3.0)
    fermi = brentq(lambda f: count(f) - electrons, 0.2 * guess, 5.0 * guess, xtol=1e-30, rtol=1e-14)
    energy = prefactor * quad(lambda e: e * math.sqrt(e / fermi), 0.0, fermi, epsabs=0.0, epsrel=1e-13)[0] * math.sqrt(fermi)
    return float(energy)


def _solve_sackur_tetrode(m, mm, v, t, h, kb, na):
    # The partition function of the classical gas is Z = (V/lambda^3)^N/N! with the logarithm of N! from log-gamma; the entropy is k (ln Z + U/(k T)) with the energy U = 3 N k T/2.
    atoms = m * na / mm
    wavelength = h / math.sqrt(2.0 * math.pi * (mm / na) * kb * t)
    log_z = atoms * math.log(v / wavelength ** 3) - float(gammaln(atoms + 1.0))
    return float(kb * (log_z + 1.5 * atoms))


def _solve_photon_rate(t, d, kb, hbar, c, z3):
    # The number density of photons is the integral of the Bose-Einstein distribution over the density of states, with the dimensionless integral of x^2/(exp(x) - 1) done by quadrature; the
    # rate is the density times c/4 times the area of the hole.
    integral = quad(lambda x: x ** 2 / math.expm1(x), 1e-12, 80.0, epsabs=0.0, epsrel=1e-13)[0]
    density = (kb * t / hbar) ** 3 / (math.pi ** 2 * c ** 3) * integral
    return float(density * c / 4.0 * math.pi * d ** 2 / 4.0)


def _solve_two_level_entropy(nc, d, t, kb, qm):
    # The partition function of one centre is Z = 1 + exp(-D/kT); the entropy per centre is k (ln Z + U/(k T)) with the mean energy U = D exp(-D/kT)/Z.
    x = d * qm / (kb * t)
    z = 1.0 + math.exp(-x)
    return float(nc * kb * (math.log(z) + x * math.exp(-x) / z))


def _solve_debye_heat(m, mm, theta, t1, t2, r):
    # The full Debye energy 9 n R T (T/theta)^3 times the integral of x^3/(exp(x) - 1) from 0 to theta/T, by quadrature, at the two temperatures; the heat at constant volume is the difference.
    amount = m / mm

    def energy(temperature):
        upper = min(theta / temperature, 120.0)
        integral = quad(lambda x: x ** 3 / math.expm1(x) if x > 1e-12 else x ** 2, 0.0, upper, epsabs=0.0, epsrel=1e-12, limit=400, points=[3.0, 10.0, 30.0])[0]
        return 9.0 * amount * r * temperature * (temperature / theta) ** 3 * integral

    return float(energy(t2) - energy(t1))


def _solve_band_power(t, lam, dl, a, eps, h, c, kb):
    # The exitance of a black body per unit frequency, pi B_nu with the frequency c/lambda, is converted to a band in wavelength by dnu = c d(lambda)/lambda^2.
    nu = c / lam
    per_frequency = 2.0 * math.pi * h * nu ** 3 / c ** 2 / math.expm1(h * nu / (kb * t))
    per_wavelength = per_frequency * nu ** 2 / c
    return float(eps * per_wavelength * a * dl)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s491_register_reset_heat() -> Structure:
    return Structure(
        "S491", "Least heat that resets a register of two-state spin elements at room temperature", "statistical physics",
        "landauer_reset_heat_of_register_of_equally_likely_two_state_elements_block_joined_on",
        (_in("Nb", "count", "Gbit", "number of bits that the memory block of the register holds when today's session begins", 3200.0, (1000.0, 9000.0)),
         _in("T", "temperature", "K", "temperature of the register and of its surroundings", 300.0, (280.0, 320.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _co("S0", "entropy", "pJ/K", "entropy of the register before the reset", "Nb*kB*log(2)"),
         _co("Qh", "heat", "nJ", "least heat that the reset passes to the surroundings", "T*S0")),
        "Qh",
        (Assumption("A-register", "Each element is a two-state spin whose two states differ in energy by much less than kB T, so each is equally likely to be in either state, independently of the others, and the entropy of the "
                                  "register is kB times the natural logarithm of the number of equally likely arrangements, which is two to the power of the number of bits.", "modelling", ("Nb", "kB")),
         Assumption("A-reset", "The reset is a reversible isothermal process at the temperature of the register that leaves every element in one chosen state, so that the register loses all its entropy and the surroundings, which stay at "
                               "that temperature, receive the temperature times the entropy lost as heat.", "boundary_condition", ("T",))),
        _spec("A memory register stores bits in two-state spin elements, one element per bit. When today's session begins its memory block holds {Nb} Gbit, where one Gbit is a thousand million bits, and the register is held "
              "at a constant temperature of {T} K, in thermal equilibrium with its surroundings, which stay at that temperature. The two states of an element differ in energy by much less than kB T, so each element is "
              "equally likely to be found in either state, independently of every other element. The entropy of such a register is kB times the natural logarithm of the number of equally likely arrangements of its "
              "elements. The register is reset by driving every element into one chosen state in a reversible isothermal process, so that the entropy that the register loses is passed to the surroundings as heat. "
              "Take the Boltzmann constant to be {kB} J/K.",
              "What is the least heat that the reset passes to the surroundings, counting every element of the register?",
              "least heat that the reset passes to the surroundings", "nJ",
              "A separate register B in another laboratory passes {v} {u} when it is reset, but it is unrelated to this register.",
              "A reference register B passes {v} {u} when it is reset.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reset.", "W", equivalent="μJ", formats={"kB": ".4g"}),
        ("Nb", 1.3), _solve_reset_heat, 3,
        "the entropy of the register as the Shannon entropy of the two equally likely states of an element summed over the elements, instead of kB ln 2 per bit",
        solver_rel_tol=1e-10,
        instances=({"Nb": 3200.0, "T": 300.0, "kB": 1.381e-23}, {"Nb": 2400.0, "T": 290.0, "kB": 1.381e-23},
                   {"Nb": 4500.0, "T": 310.0, "kB": 1.38e-23}, {"Nb": 1800.0, "T": 295.0, "kB": 1.381e-23}))


def s492_cavity_radiation_energy() -> Structure:
    return Structure(
        "S492", "Energy of the thermal radiation in the closed tube cavity of a furnace", "statistical physics",
        "black_body_energy_density_four_sigma_t_fourth_over_c_in_closed_cavity_cavity_lengthened",
        (_in("A", "area", "cm^2", "cross-section of the cavity", 40.0, (20.0, 80.0)),
         _in("L", "length", "cm", "length of the cavity when today's session begins", 30.0, (15.0, 60.0)),
         _in("T", "temperature", "K", "temperature of the walls of the cavity", 1500.0, (1000.0, 2000.0)),
         _in("sigma", "stefan_boltzmann_constant", "W/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 5.67e-8, (5.6e-8, 5.7e-8), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _co("u", "energy_density", "mJ/m^3", "energy of the radiation per unit volume", "4*sigma*T**4/c"),
         _co("En", "energy", "μJ", "total energy of the radiation in the cavity", "u*A*L")),
        "En",
        (Assumption("A-cavity", "The cavity is closed, its walls are all at one uniform temperature, and the radiation in it is in thermal equilibrium with them, so that it is black-body radiation at that temperature with the "
                                "energy per unit volume 4 sigma T^4/c, uniform throughout the cavity.", "modelling", ("T", "sigma", "c")),
         Assumption("A-volume", "The volume of the cavity is the cross-section times its length, the volume of the walls themselves is not counted, and any length joined to the cavity has the same cross-section and walls at the same "
                                "temperature, with the radiation filling all of it.", "boundary_condition", ("A", "L"))),
        _spec("A furnace has a cavity in the form of a straight tube of cross-section {A} cm², closed at both ends, with all its walls held at one uniform temperature of {T} K. When today's session begins the cavity "
              "is {L} cm long. The cavity holds only thermal radiation, in equilibrium with its walls, and the radiation fills the cavity uniformly. The volume of the walls themselves is not counted. The energy of this "
              "radiation per unit volume is four times σ T⁴ divided by c, where the Stefan-Boltzmann constant is σ = {sigma} W/(m²·K⁴) and the speed of light is c = {c} m/s.",
              "What is the total energy of the radiation in the cavity, counting the whole length of the cavity?",
              "total energy of the radiation in the cavity", "μJ",
              "A separate furnace B in another laboratory holds {v} {u} of radiation, but it is unrelated to this cavity.",
              "A reference furnace B holds {v} {u} of radiation.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the radiation.", "W", equivalent="mJ", formats={"sigma": ".4g", "c": ".4g"}),
        ("L", 1.3), _solve_cavity_energy, 5,
        "the energy density as the integral of the Planck spectrum, with its prefactor written through the Stefan-Boltzmann constant and the dimensionless integral done by quadrature, instead of the closed "
        "form 4 sigma T^4/c",
        solver_rel_tol=1e-9,
        instances=({"A": 40.0, "L": 30.0, "T": 1500.0, "sigma": 5.67e-8, "c": 2.998e8}, {"A": 25.0, "L": 45.0, "T": 1200.0, "sigma": 5.67e-8, "c": 2.998e8},
                   {"A": 60.0, "L": 20.0, "T": 1800.0, "sigma": 5.67e-8, "c": 3.0e8}, {"A": 35.0, "L": 38.0, "T": 1350.0, "sigma": 5.67e-8, "c": 2.998e8}))


_CQ = {"qm": 1.602176634e-22}


def s493_einstein_solid_entropy() -> Structure:
    return Structure(
        "S493", "Entropy of an Einstein solid that a heater has warmed from its ground state", "statistical physics",
        "einstein_solid_microcanonical_entropy_from_multiplicity_of_quanta_more_heat_delivered",
        (_in("Nosc", "count", "septillion", "number of oscillators of the crystal, in septillions (units of one million million million million)", 3.0, (1.0, 9.0)),
         _in("Eh", "heat", "kJ", "heat that the heater has delivered to the crystal today, when today's session begins", 4.0, (1.0, 9.0)),
         _in("eps", "ratio", "1", "energy quantum of each oscillator, as a number of millielectronvolts", 12.0, (8.0, 22.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("qm", "energy", "J", "energy of one millielectronvolt, a stated constant", 1.602176634e-22, (1.6e-22, 1.61e-22), provenance="assumed"),
         _co("qn", "count", "1", "number of energy quanta in the crystal", "Eh/(eps*qm)"),
         _co("Ss", "entropy", "J/K", "entropy of the crystal", "kB*((qn + Nosc)*log(qn + Nosc) - qn*log(qn) - Nosc*log(Nosc))")),
        "Ss",
        (Assumption("A-einstein", "The crystal is thermally insulated and its oscillators are independent, identical and quantum, so that its energy above the ground state is the number of quanta times the quantum, and in equilibrium every way "
                                  "of sharing the quanta among the oscillators is equally likely, so that the entropy is kB times the logarithm of their number.", "modelling", ("Nosc", "eps", "kB", "qm")),
         Assumption("A-stirling", "The oscillators are in their ground states at the start of each day, after the crystal has been cooled, all the heat is stored as quanta, none is lost, and the numbers of oscillators and quanta are so large that the logarithm of a factorial is the number "
                                  "times its logarithm minus the number.", "boundary_condition", ("Eh",))),
        _spec("A crystal is an Einstein solid: it consists of {Nosc} septillion independent quantum harmonic oscillators, each with the same energy quantum {eps} meV. At the start of each day the crystal is cooled until all its oscillators are in their ground states, and it is then thermally insulated; "
              "when today's session begins a heater has delivered {Eh} kJ of heat to the crystal today, all of which is stored as quanta shared among the oscillators, none being lost. "
              "The crystal is in equilibrium, in which every way of sharing the quanta among the oscillators is equally likely. The number of ways of sharing q quanta among N oscillators is the factorial of (q + N minus one) divided by the product of the factorial of q and the factorial of (N minus one), and "
              "the entropy is kB times its natural logarithm, with N and q so large that the logarithm of n! may be taken as n ln n − n. Take the Boltzmann constant to be {kB} J/K. A millielectronvolt is {qm} J.",
              "What is the entropy of the crystal, counting all the heat that the heater has delivered to it today?",
              "entropy of the crystal", "J/K",
              "A separate crystal B in another laboratory has an entropy of {v} {u}, but it is unrelated to this crystal.",
              "A reference crystal B has an entropy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the heating.", "W", equivalent="mJ/K", formats={"kB": ".4g", "qm": ".10g"}),
        ("Eh", 1.3), _solve_einstein_entropy, 5,
        "the logarithm of the number of ways of sharing the quanta by the log-gamma function of the exact binomial coefficient, instead of Stirling's formula",
        solver_rel_tol=1e-9,
        instances=({"Nosc": 3.0, "Eh": 4.0, "eps": 12.0, "kB": 1.381e-23, **_CQ}, {"Nosc": 2.0, "Eh": 2.5, "eps": 15.0, "kB": 1.381e-23, **_CQ},
                   {"Nosc": 4.5, "Eh": 7.0, "eps": 9.0, "kB": 1.38e-23, **_CQ}, {"Nosc": 1.2, "Eh": 1.8, "eps": 20.0, "kB": 1.381e-23, **_CQ}))


def s494_diatomic_gas_heat() -> Structure:
    return Structure(
        "S494", "Heat that a heater supplies to nitrogen in a rigid vessel when its vibration is not excited", "statistical physics",
        "equipartition_five_degrees_of_freedom_heat_at_constant_volume_vibration_frozen_more_gas_admitted",
        (_in("m", "mass", "g", "mass of the nitrogen in the vessel when today's session begins", 50.0, (20.0, 150.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of nitrogen, a stated constant", 28.01, (27.9, 28.1), provenance="assumed"),
         _in("T1", "temperature", "K", "temperature of the gas when today's session begins", 150.0, (120.0, 170.0)),
         _in("T2", "temperature", "K", "temperature that the heater warms the gas to", 250.0, (200.0, 290.0)),
         _in("R", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed"),
         _co("n", "amount", "mol", "amount of nitrogen", "m/M"),
         _co("cv", "molar_heat_capacity", "J/(mol*K)", "molar heat capacity of the gas at constant volume", "5*R/2"),
         _co("Qg", "heat", "kJ", "heat that the heater supplies to the gas", "n*cv*(T2 - T1)")),
        "Qg",
        (Assumption("A-equipartition", "The nitrogen is an ideal gas of diatomic molecules in equilibrium; over the range of temperature the translation and the rotation are fully excited, with five quadratic degrees of freedom, "
                                       "each carrying R/2 per mole, and the vibration is so far from excited that it carries no energy.", "modelling", ("M", "R")),
         Assumption("A-vessel", "The vessel is rigid, no gas enters or leaves it while the heater is on, no work is done, the heat that the heater supplies all goes to the gas, and any further nitrogen admitted before the heater "
                                "is switched on is the same gas at the starting temperature.", "boundary_condition", ("m", "T1", "T2"))),
        _spec("A rigid vessel holds {m} g of nitrogen, an ideal gas of diatomic molecules of molar mass {M} g/mol, at {T1} K when today's session begins. A heater then warms the gas to {T2} K, no gas "
              "entering or leaving the vessel while it does so, and all the heat that the heater supplies goes to the gas. Over this range of temperature the translation and the rotation of the molecules are fully excited, so each molecule has five "
              "quadratic degrees of freedom and the molar heat capacity of the gas at constant volume is five halves of R, while the vibration of the molecules is so far from excited that it carries no energy. The molar gas "
              "constant is R = {R} J/(mol·K).",
              "How much heat does the heater supply to the gas in warming it, counting all the nitrogen in the vessel?",
              "heat that the heater supplies to the gas", "kJ",
              "A separate vessel B in another laboratory has taken {v} {u} from its heater, but it is unrelated to this vessel.",
              "A reference vessel B has taken {v} {u} from its heater.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the warming.", "W", equivalent="J", formats={"M": ".5g"}),
        ("m", 1.3), _solve_diatomic_heat, 5,
        "the internal energy as n R T^2 d(ln Z)/dT with the classical partition function Z proportional to T^(5/2), the derivative taken by the complex-step method, and the heat as the difference of the energy at "
        "the two temperatures, instead of n (5/2) R times the rise",
        solver_rel_tol=1e-9,
        instances=({"m": 50.0, "M": 28.01, "T1": 150.0, "T2": 250.0, "R": 8.314}, {"m": 80.0, "M": 28.0, "T1": 140.0, "T2": 230.0, "R": 8.314},
                   {"m": 35.0, "M": 28.01, "T1": 160.0, "T2": 280.0, "R": 8.31}, {"m": 120.0, "M": 28.013, "T1": 130.0, "T2": 220.0, "R": 8.314}))


def s495_fermi_gas_kinetic_energy() -> Structure:
    return Structure(
        "S495", "Kinetic energy of the conduction electrons of a block of an alkali metal far below its Fermi temperature", "statistical physics",
        "degenerate_fermi_gas_total_kinetic_energy_three_fifths_n_fermi_energy_metal_block_enlarged",
        (_in("m", "mass", "g", "mass of the block when today's session begins", 20.0, (5.0, 100.0)),
         _in("rho", "density", "kg/m^3", "density of the metal", 968.0, (500.0, 1000.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of the metal", 22.99, (6.9, 39.2)),
         _in("NA", "avogadro_constant", "1/mol", "Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _in("hbar", "action", "J*s", "reduced Planck constant, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("me", "mass", "kg", "mass of an electron, a stated constant", 9.109e-31, (9.1e-31, 9.12e-31), provenance="assumed"),
         _co("Ne", "count", "1", "number of conduction electrons in the block", "m*NA/M"),
         _co("EF", "energy", "eV", "Fermi energy of the conduction electrons", "hbar**2/(2*me)*(3*pi**2*rho*NA/M)**(2/3)"),
         _co("Uk", "energy", "kJ", "total kinetic energy of the conduction electrons", "3*Ne*EF/5")),
        "Uk",
        (Assumption("A-fermi", "The conduction electrons are a gas of free, non-interacting spin-one-half fermions filling the block uniformly, with the kinetic energy p^2/(2 m_e), one per atom, at a temperature so far below the Fermi "
                               "temperature that every state below the Fermi energy is filled and every state above it is empty, the thermal energy being negligible in the total.", "modelling", ("rho", "M", "NA", "hbar", "me")),
         Assumption("A-block", "The block is uniform with the stated density, and a piece of the same metal that is pressed into it has the same density, so that the number of electrons per unit volume is unchanged and the total number of "
                               "electrons is proportional to the whole mass.", "boundary_condition", ("m",))),
        _spec("A block of an alkali metal has a mass of {m} g when today's session begins; the density of the metal is {rho} kg/m³ and its molar mass is {M} g/mol. Each atom gives one conduction electron, and the "
              "conduction electrons form a gas of free, non-interacting electrons of spin one half that fills the whole block uniformly, each with the kinetic energy p² divided by twice mₑ. The gas is at a temperature so far "
              "below its Fermi temperature that every state below the Fermi energy is filled, every state above it is empty, and the thermal energy is negligible in the total. Take the Avogadro constant to be "
              "{NA} per mole, ħ = {hbar} J·s and the mass of an electron mₑ = {me} kg.",
              "What is the total kinetic energy of the conduction electrons, counting the whole block?",
              "total kinetic energy of the conduction electrons", "kJ",
              "A separate block B in another laboratory has electrons with a total kinetic energy of {v} {u}, but it is unrelated to this block.",
              "A reference block B has electrons with a total kinetic energy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the electron gas.", "W", equivalent="J", formats={"NA": ".4g", "hbar": ".5g", "me": ".4g"}),
        ("m", 1.3), _solve_electron_kinetic_energy, 6,
        "the Fermi energy found by root finding on the number of states of free electrons with two spin directions below it, and the kinetic energy as the integral of the energy over the filled states, instead of "
        "three fifths of N times the closed-form Fermi energy",
        solver_rel_tol=1e-8,
        instances=({"m": 20.0, "rho": 968.0, "M": 22.99, "NA": 6.022e23, "hbar": 1.0546e-34, "me": 9.109e-31},
                   {"m": 35.0, "rho": 862.0, "M": 39.10, "NA": 6.022e23, "hbar": 1.0546e-34, "me": 9.109e-31},
                   {"m": 12.0, "rho": 534.0, "M": 6.941, "NA": 6.02e23, "hbar": 1.0546e-34, "me": 9.11e-31},
                   {"m": 55.0, "rho": 971.0, "M": 22.99, "NA": 6.022e23, "hbar": 1.0546e-34, "me": 9.109e-31}))


def s496_neon_sackur_tetrode_entropy() -> Structure:
    return Structure(
        "S496", "Sackur-Tetrode entropy of neon in a rigid flask", "statistical physics",
        "sackur_tetrode_entropy_of_classical_monatomic_gas_thermal_wavelength_volume_enlarged",
        (_in("m", "mass", "g", "mass of the neon in the flask", 8.0, (3.0, 20.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of neon, a stated constant", 20.18, (20.1, 20.2), provenance="assumed"),
         _in("V", "volume", "L", "volume that the neon fills when today's session begins", 4.0, (2.5, 10.0)),
         _in("T", "temperature", "K", "temperature of the neon", 300.0, (270.0, 320.0)),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.62e-34, 6.63e-34), provenance="assumed"),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("NA", "avogadro_constant", "1/mol", "Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _co("lam", "length", "pm", "thermal wavelength of a neon atom", "h/sqrt(2*pi*(M/NA)*kB*T)"),
         _co("s", "ratio", "1", "entropy per atom in units of kB", "log(V*M/(m*NA*lam**3)) + 5/2"),
         _co("Sg", "entropy", "J/K", "entropy of the neon", "m*NA/M*kB*s")),
        "Sg",
        (Assumption("A-classical", "The neon is a dilute classical ideal monatomic gas in equilibrium at the stated temperature, with a thermal wavelength far smaller than the distance between atoms, so that its entropy is "
                                   "N kB [ln(V/(N lambda^3)) + 5/2] with no internal excitation of its atoms.", "modelling", ("h", "kB", "M", "NA", "T")),
         Assumption("A-volume", "The number of atoms is fixed by the mass and the molar mass, and the volume is the whole volume that the gas fills, the gas spreading uniformly through any empty chamber joined to the flask "
                                "at the same temperature.", "boundary_condition", ("m", "V"))),
        _spec("A rigid flask holds {m} g of neon, an ideal monatomic gas of molar mass {M} g/mol, at a temperature of {T} K. When today's session begins the gas fills a volume of {V} L. The gas is classical, with "
              "a thermal wavelength far smaller than the distance between its atoms, and its atoms have no internal excitation, so its entropy follows the Sackur-Tetrode equation S = N kB [ln(V/(N λ³)) + five halves], "
              "where N is the number of atoms, V is the volume that the gas fills and λ = h divided by the square root of (twice π m kB T) is the thermal wavelength of an atom of mass m. Take Planck's constant to be h = {h} J·s, the Boltzmann constant "
              "{kB} J/K and the Avogadro constant {NA} per mole.",
              "What is the entropy of the neon, counting the whole volume that the gas fills?",
              "entropy of the neon", "J/K",
              "A separate flask B in another laboratory holds a gas with an entropy of {v} {u}, but it is unrelated to this flask.",
              "A reference flask B holds a gas with an entropy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the entropy.", "W", equivalent="mJ/K", formats={"h": ".4g", "kB": ".4g", "NA": ".4g"}),
        ("m", 1.5), _solve_sackur_tetrode, 7,
        "the partition function Z = (V/lambda^3)^N/N! of the classical gas with the logarithm of N! from log-gamma, and the entropy as k (ln Z + 3N/2), instead of the Sackur-Tetrode closed form",
        solver_rel_tol=1e-9,
        instances=({"m": 8.0, "M": 20.18, "V": 4.0, "T": 300.0, "h": 6.626e-34, "kB": 1.381e-23, "NA": 6.022e23},
                   {"m": 15.0, "M": 20.18, "V": 6.0, "T": 290.0, "h": 6.626e-34, "kB": 1.381e-23, "NA": 6.022e23},
                   {"m": 5.0, "M": 20.2, "V": 3.0, "T": 310.0, "h": 6.626e-34, "kB": 1.38e-23, "NA": 6.022e23},
                   {"m": 12.0, "M": 20.18, "V": 8.0, "T": 280.0, "h": 6.63e-34, "kB": 1.381e-23, "NA": 6.02e23}))


def s497_furnace_hole_photon_rate() -> Structure:
    return Structure(
        "S497", "Rate at which photons leave a small hole in the cavity of a furnace", "statistical physics",
        "photon_gas_number_density_bose_integral_flux_n_c_over_four_through_hole_furnace_warmed_further",
        (_in("T", "temperature", "K", "temperature of the walls of the cavity when today's session begins", 600.0, (450.0, 900.0)),
         _in("d", "length", "mm", "diameter of the hole", 1.5, (0.5, 3.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("hbar", "action", "J*s", "reduced Planck constant, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("z3", "ratio", "1", "value of the Riemann zeta function at 3, a stated constant", 1.202057, (1.2020568, 1.202057), provenance="assumed"),
         _co("xk", "inverse_length", "1/m", "thermal energy kB T divided by hbar c", "kB*T/(hbar*c)"),
         _co("nph", "number_density", "1/m^3", "number of photons per unit volume in the cavity", "2*z3/pi**2*xk**3"),
         _co("flux", "number_flux", "1/(m^2*s)", "number of photons that strike unit area of the hole from inside per unit time", "nph*c/4"),
         _co("rate", "frequency", "quadrillion per second", "number of photons that leave through the hole per unit time", "flux*pi*d**2/4")),
        "rate",
        (Assumption("A-photon-gas", "The cavity is closed, its walls are all at one uniform temperature and the radiation is in thermal equilibrium with them, a uniform isotropic gas of photons of both polarisations with the Bose-Einstein "
                                    "distribution, whose number per unit volume is (2 zeta(3)/pi^2)(kB T/(hbar c))^3.", "modelling", ("T", "kB", "hbar", "c", "z3")),
         Assumption("A-hole", "The hole is circular and so small that it does not disturb the radiation in the cavity, and the walls are thin, so that the photons that strike it from inside, at n c/4 per unit area per unit time, "
                              "all leave and none enters.", "boundary_condition", ("d",))),
        _spec("A small furnace has a closed cavity whose walls are all held at one uniform temperature of {T} K when today's session begins. The cavity holds thermal radiation in equilibrium with its walls, a uniform "
              "isotropic gas of photons of both polarisations whose number per unit volume is n = (twice ζ(three) divided by π²) (kB T/(ħ c))³, where ζ(three) is the Riemann zeta function at three, ζ(three) = {z3}. A circular hole of diameter {d} mm in a thin wall is so small "
              "that it does not disturb the radiation, and photons strike each unit area of the hole from inside at a quarter of n c per unit time. Take the Boltzmann constant to be {kB} J/K, ħ = {hbar} J·s and the speed of light "
              "c = {c} m/s.",
              "At what rate do photons leave the cavity through the hole?",
              "number of photons that leave the cavity through the hole per unit time", "quadrillion per second",
              "A separate furnace B in another laboratory passes photons at {v} {u}, but it is unrelated to this cavity.",
              "A reference furnace B passes photons at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the radiation.", "W", equivalent=None, formats={"kB": ".4g", "hbar": ".5g", "c": ".4g", "z3": ".7g"}),
        ("T", 1.1), _solve_photon_rate, 6,
        "the number density of photons as the integral of the Bose-Einstein distribution over the density of states, with the dimensionless integral of x^2/(exp(x) - 1) done by quadrature, instead of the closed form "
        "with the zeta function",
        solver_rel_tol=2e-7,
        instances=({"T": 600.0, "d": 1.5, "kB": 1.381e-23, "hbar": 1.0546e-34, "c": 2.998e8, "z3": 1.202057},
                   {"T": 500.0, "d": 2.0, "kB": 1.381e-23, "hbar": 1.0546e-34, "c": 2.998e8, "z3": 1.202057},
                   {"T": 750.0, "d": 1.0, "kB": 1.38e-23, "hbar": 1.0546e-34, "c": 3.0e8, "z3": 1.202057},
                   {"T": 650.0, "d": 1.2, "kB": 1.381e-23, "hbar": 1.055e-34, "c": 2.998e8, "z3": 1.202057}))


def s498_two_level_centre_entropy() -> Structure:
    return Structure(
        "S498", "Entropy of two-level defect centres in a crystal that a cryostat has warmed", "statistical physics",
        "schottky_two_level_entropy_per_centre_from_upper_level_occupation_crystal_warmed_further",
        (_in("Nc", "count", "sextillion", "number of defect centres in the crystal, in sextillions (units of one thousand million million million)", 1.0, (0.5, 3.0)),
         _in("D", "ratio", "1", "energy of the excited level above the ground level, as a number of millielectronvolts", 4.0, (2.0, 8.0)),
         _in("T", "temperature", "K", "temperature of the crystal when today's session begins", 30.0, (20.0, 50.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("qm", "energy", "J", "energy of one millielectronvolt, a stated constant", 1.602176634e-22, (1.6e-22, 1.61e-22), provenance="assumed"),
         _co("x", "ratio", "1", "energy of the excited level in units of kB T", "D*qm/(kB*T)"),
         _co("p", "ratio", "1", "probability that a centre is in its excited level", "1/(exp(x) + 1)"),
         _co("s", "ratio", "1", "entropy of one centre in units of kB", "-(p*log(p) + (1 - p)*log(1 - p))"),
         _co("Sc", "entropy", "mJ/K", "entropy of the defect centres", "Nc*kB*s")),
        "Sc",
        (Assumption("A-two-level", "Each centre has two non-degenerate levels that matter, a ground level and an excited level the stated energy above it, every other level being so far above them that it is empty, and the centres do not "
                                   "interact with one another.", "modelling", ("D", "kB", "qm")),
         Assumption("A-equilibrium", "The centres are in thermal equilibrium with the crystal at its temperature, so that the probability of the excited level is the Boltzmann factor over the partition function, and the entropy asked "
                                     "for is that of the centres alone, not that of the lattice.", "boundary_condition", ("T", "Nc"))),
        _spec("A crystal contains {Nc} sextillion identical defect centres that do not interact with one another. Each centre has two non-degenerate energy levels that matter, a ground level and an excited level "
              "{D} meV above it, and every other level is so far above them that it is empty. The centres are in thermal equilibrium with the crystal at a temperature of {T} K when today's session begins. Take the "
              "Boltzmann constant to be {kB} J/K. A millielectronvolt is {qm} J.",
              "What is the entropy of the defect centres, in equilibrium with the crystal at the temperature that it then has?",
              "entropy of the defect centres", "mJ/K",
              "A separate crystal B in another laboratory has centres with an entropy of {v} {u}, but it is unrelated to this crystal.",
              "A reference crystal B has centres with an entropy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the centres.", "W", equivalent="J/K", formats={"kB": ".4g", "qm": ".10g"}),
        ("T", 1.3), _solve_two_level_entropy, 5,
        "the partition function Z = 1 + exp(-D/kT) of one centre with the entropy as k (ln Z + U/(k T)) from the mean energy, instead of the Shannon form in the occupation probability",
        solver_rel_tol=1e-9,
        instances=({"Nc": 1.0, "D": 4.0, "T": 30.0, "kB": 1.381e-23, **_CQ}, {"Nc": 2.5, "D": 3.0, "T": 25.0, "kB": 1.381e-23, **_CQ},
                   {"Nc": 0.8, "D": 6.0, "T": 45.0, "kB": 1.38e-23, **_CQ}, {"Nc": 1.6, "D": 5.0, "T": 35.0, "kB": 1.381e-23, **_CQ}))


def s499_debye_t_cubed_heat() -> Structure:
    return Structure(
        "S499", "Heat that warms a crystal from a few kelvin in the Debye T-cubed regime", "statistical physics",
        "debye_low_temperature_lattice_energy_t_fourth_heat_between_two_temperatures_crystal_enlarged",
        (_in("m", "mass", "g", "mass of the crystal when today's session begins", 12.0, (4.0, 40.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of the atoms of the crystal", 28.09, (10.0, 80.0)),
         _in("th", "temperature", "K", "Debye temperature of the crystal", 640.0, (320.0, 950.0)),
         _in("T1", "temperature", "K", "temperature of the crystal before the heater warms it", 3.0, (1.5, 3.5)),
         _in("T2", "temperature", "K", "temperature that the heater warms the crystal to", 8.0, (4.5, 8.5)),
         _in("R", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed"),
         _co("n", "amount", "mol", "amount of atoms in the crystal", "m/M"),
         _co("b", "heat_capacity_coefficient", "μJ/K^4", "coefficient of the T-cubed heat capacity of the crystal", "12*pi**4*n*R/(5*th**3)"),
         _co("d4", "temperature_fourth", "K^4", "difference of the fourth powers of the two temperatures", "T2**4 - T1**4"),
         _co("Qd", "heat", "mJ", "heat that the heater supplies to the crystal", "b*d4/4")),
        "Qd",
        (Assumption("A-debye", "The crystal is an electrically insulating solid at temperatures so far below its Debye temperature that the lattice heat capacity is the Debye T-cubed law, C = (12 pi^4/5) n R (T/theta)^3 for n moles of "
                               "atoms, and nothing else contributes to its heat capacity.", "modelling", ("th", "R", "M")),
         Assumption("A-heating", "The crystal is heated at constant volume with no heat lost, and any piece of the same crystal that is cemented on, or any heavier crystal of the same material that takes the place of the crystal, is at the starting temperature, with a negligible amount of cement, so that the heat is that of the whole "
                                 "crystal between the two temperatures.", "boundary_condition", ("m", "T1", "T2"))),
        _spec("A crystal of an electrically insulating solid has a mass of {m} g when today's session begins; the molar mass of its atoms is {M} g/mol and its Debye temperature is θ = {th} K. It is at {T1} K, "
              "and a heater is about to warm the whole crystal at constant volume, with no heat lost from it, to {T2} K. At temperatures so far below θ the heat capacity of the crystal follows the Debye T³ law, "
              "C = n R (T/θ)³ times twelve π⁴ divided by five, for n moles of atoms, and nothing else contributes to it. The molar gas constant is R = {R} J/(mol·K).",
              "How much heat does the heater supply to the crystal in warming it, counting the whole crystal?",
              "heat that the heater supplies to the crystal", "mJ",
              "A separate crystal B in another laboratory takes {v} {u} from its heater, but it is unrelated to this crystal.",
              "A reference crystal B takes {v} {u} from its heater.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the warming.", "W", equivalent="J"),
        ("m", 1.3), _solve_debye_heat, 6,
        "the full Debye energy 9 n R T (T/theta)^3 times the integral of x^3/(exp(x) - 1) from 0 to theta/T, by quadrature at the two temperatures, instead of the T-cubed closed form",
        solver_rel_tol=1e-8,
        instances=({"m": 12.0, "M": 28.09, "th": 640.0, "T1": 3.0, "T2": 8.0, "R": 8.314}, {"m": 30.0, "M": 72.63, "th": 374.0, "T1": 2.0, "T2": 6.0, "R": 8.314},
                   {"m": 20.0, "M": 29.22, "th": 321.0, "T1": 2.0, "T2": 5.0, "R": 8.31}, {"m": 8.0, "M": 20.15, "th": 946.0, "T1": 3.5, "T2": 8.0, "R": 8.314}))


def s500_grey_plate_band_power() -> Structure:
    return Structure(
        "S500", "Power that a hot grey plate radiates in a narrow band of wavelength", "statistical physics",
        "planck_spectral_exitance_grey_face_power_in_narrow_wavelength_band_plate_enlarged",
        (_in("T", "temperature", "K", "temperature of the plate", 1200.0, (800.0, 1600.0)),
         _in("lam", "length", "μm", "wavelength at the centre of the band", 2.0, (1.4, 3.2)),
         _in("dl", "length", "nm", "width of the band", 10.0, (5.0, 20.0)),
         _in("A", "area", "cm^2", "area of the radiating face when today's session begins", 30.0, (10.0, 60.0)),
         _in("eps", "ratio", "1", "emissivity of the face, the same at every wavelength", 0.80, (0.5, 0.95)),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.62e-34, 6.63e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _co("xr", "ratio", "1", "photon energy at the centre of the band in units of kB T", "h*c/(lam*kB*T)"),
         _co("B", "spectral_radiance", "GW/m^3", "spectral radiance of a black body at the centre of the band", "2*h*c**2/(lam**5*(exp(xr) - 1))"),
         _co("Mg", "spectral_exitance", "GW/m^3", "spectral exitance of the grey face at the centre of the band", "eps*pi*B"),
         _co("P", "power", "W", "power that the face radiates in the band", "Mg*A*dl")),
        "P",
        (Assumption("A-planck", "The face is a diffuse grey emitter: its spectral radiance is the emissivity times the Planck spectral radiance of a black body at the temperature of the plate, the same in every direction of the "
                                "half-space in front of it, so that the spectral exitance is pi times that radiance.", "modelling", ("T", "eps", "h", "c", "kB")),
         Assumption("A-band", "The band is so narrow that the exitance may be taken as constant across it at its value at the centre, the temperature and the emissivity are the same over the whole face, and radiation arriving from the "
                              "surroundings is not counted.", "boundary_condition", ("lam", "dl", "A"))),
        _spec("A flat plate is held at a uniform temperature of {T} K and radiates into empty space from one face, whose area is {A} cm² when today's session begins. The face is grey, with the emissivity "
              "{eps} at every wavelength, and it is a diffuse emitter, whose spectral radiance is the emissivity times the Planck spectral radiance of a black body at the temperature of the plate, "
              "B = (twice h c² divided by λ⁵) divided by (exp(h c/(λ kB T)) minus one), so that its spectral exitance, the power per unit area and per unit wavelength, is π times that radiance. A detector accepts only a band {dl} nm wide centred "
              "on the wavelength {lam} μm, which is so narrow that the exitance may be taken as constant across the band at its value at the centre. Radiation arriving from the surroundings is not counted. "
              "Take Planck's constant to be h = {h} J·s, the speed of light c = {c} m/s and the Boltzmann constant {kB} J/K.",
              "What power does the face radiate in the band, counting the whole radiating face?",
              "power that the face radiates in the band", "W",
              "A separate plate B in another laboratory radiates {v} {u} in a band, but it is unrelated to this plate.",
              "A reference plate B radiates {v} {u} in a band.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the radiation.", "W", equivalent="mW", formats={"h": ".4g", "c": ".4g", "kB": ".4g"}),
        ("A", 1.3), _solve_band_power, 8,
        "the exitance per unit frequency, pi B_nu at the frequency c/lambda, converted to a band in wavelength by the factor nu^2/c, instead of the exitance per unit wavelength written in wavelength",
        solver_rel_tol=1e-9,
        instances=({"T": 1200.0, "lam": 2.0, "dl": 10.0, "A": 30.0, "eps": 0.80, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23},
                   {"T": 1000.0, "lam": 2.5, "dl": 12.0, "A": 20.0, "eps": 0.70, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23},
                   {"T": 1500.0, "lam": 1.6, "dl": 8.0, "A": 45.0, "eps": 0.85, "h": 6.63e-34, "c": 3.0e8, "kB": 1.38e-23},
                   {"T": 900.0, "lam": 3.0, "dl": 15.0, "A": 25.0, "eps": 0.60, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23}))


ALL = (s491_register_reset_heat, s492_cavity_radiation_energy, s493_einstein_solid_entropy, s494_diatomic_gas_heat, s495_fermi_gas_kinetic_energy,
       s496_neon_sackur_tetrode_entropy, s497_furnace_hole_photon_rate, s498_two_level_centre_entropy, s499_debye_t_cubed_heat, s500_grey_plate_band_power)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S491": "introductory", "S492": "introductory", "S493": "introductory", "S494": "intermediate", "S495": "intermediate",
    "S496": "intermediate", "S497": "upper-university", "S498": "upper-university", "S499": "upper-university", "S500": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S491": _plan(
        "S491",
        "The register is a set of independent two-state elements that are equally likely to be in either state, so its entropy is kB ln 2 per bit; resetting it reversibly and isothermally passes the temperature times that "
        "entropy to the surroundings as heat. Find the entropy, then the heat.",
        {"S0": ("Entropy of the register, S0 = Nb kB ln 2", "Each of the Nb elements has two equally likely states, so the number of arrangements is 2^Nb and the entropy is kB times its logarithm."),
         "Qh": ("Least heat passed on, Qh = T S0", "A reversible isothermal reset removes the entropy S0 from the register, and the surroundings at the temperature T receive T S0 as heat.")},
        "More bits in the register mean more entropy to remove, and the heat grows in proportion to the number of bits."),
    "S492": _plan(
        "S492",
        "The radiation in the closed cavity is black-body radiation at the temperature of the walls, with the energy per unit volume 4 sigma T^4/c, and the total energy is that times the volume of the cavity. Find the "
        "energy density, then the energy.",
        {"u": ("Energy per unit volume, u = 4 sigma T^4/c", "Radiation in equilibrium with walls at the temperature T is black-body radiation, whose energy density follows from the Stefan-Boltzmann law."),
         "En": ("Total energy of the radiation, En = u A L", "The radiation fills the cavity uniformly, so its energy is the energy per unit volume times the volume A L.")},
        "A longer cavity holds proportionally more radiation at the same energy density."),
    "S493": _plan(
        "S493",
        "The heat is stored as quanta, so their number is the heat over the quantum; the entropy is kB times the logarithm of the number of ways of sharing them, which for large numbers is kB [(q + N) ln(q + N) - q ln q - N ln N]. "
        "Find the number of quanta, then the entropy.",
        {"qn": ("Number of quanta, q = Eh/(eps qm)", "Each quantum carries the energy eps qm, and all the heat that the heater delivered is stored as quanta."),
         "Ss": ("Entropy, S = kB [(q + N) ln(q + N) - q ln q - N ln N]", "The logarithm of (q + N - 1)!/(q! (N - 1)!) with Stirling's formula for the large factorials.")},
        "More heat means more quanta to share, so the entropy rises."),
    "S494": _plan(
        "S494",
        "With translation and rotation excited and vibration frozen the molar heat capacity at constant volume is 5R/2, and the heat is the amount times it times the rise of temperature. Find the amount, the heat capacity, "
        "then the heat.",
        {"n": ("Amount of nitrogen gas, n = m/M", "The mass of the nitrogen over its molar mass."),
         "cv": ("Molar heat capacity, cv = 5R/2", "Five quadratic degrees of freedom each carry R/2 per mole."),
         "Qg": ("Heat, Qg = n cv (T2 - T1)", "At constant volume no work is done, so the heat is the change of the internal energy, the heat capacity times the rise.")},
        "More nitrogen warmed through the same range needs proportionally more heat."),
    "S495": _plan(
        "S495",
        "For a degenerate gas of free electrons the mean kinetic energy is three fifths of the Fermi energy, so the total is 3/5 N EF. Find the number of electrons, the Fermi energy from their density, then the total energy.",
        {"Ne": ("Number of electrons, Ne = m NA/M", "One conduction electron per atom, and the number of atoms is the amount times NA."),
         "EF": ("Fermi energy, EF = (hbar^2/2 me)(3 pi^2 n)^(2/3)", "The states of a free spin-one-half gas are filled up to the energy at which the number of states equals the number of electrons, with n = rho NA/M per unit volume."),
         "Uk": ("Total kinetic energy, Uk = 3 Ne EF/5", "Integrating the energy over the filled states gives three fifths of EF per electron.")},
        "More metal of the same density has more electrons at the same Fermi energy, so the total energy grows in proportion to the mass."),
    "S496": _plan(
        "S496",
        "The entropy of the classical gas is N kB [ln(V/(N lambda^3)) + 5/2]. Find the thermal wavelength, the entropy per atom in units of kB, then the entropy.",
        {"lam": ("Thermal wavelength, lambda = h/sqrt(2 pi m kB T)", "The wavelength associated with the thermal momentum of an atom of mass M/NA."),
         "s": ("Entropy per atom, s = ln(V/(N lambda^3)) + 5/2", "The volume per atom over the cube of the thermal wavelength, with N = m NA/M."),
         "Sg": ("Entropy of the neon, Sg = N kB s", "The number of atoms times kB times the entropy per atom in units of kB.")},
        "A larger volume gives each atom more room, so the entropy rises as the logarithm of the volume."),
    "S497": _plan(
        "S497",
        "The photon number density is (2 zeta(3)/pi^2)(kB T/(hbar c))^3, the photons strike unit area of the hole at n c/4, and the rate is that times the area of the hole. Find kT over hbar c, the density, the flux, then the rate.",
        {"xk": ("Inverse length, xk = kB T/(hbar c)", "The thermal energy over hbar c is the wavenumber that sets the scale of the photon gas."),
         "nph": ("Photon density, n = 2 zeta(3) xk^3/pi^2", "The integral of the Bose-Einstein distribution over the photon states."),
         "flux": ("Flux through unit area, n c/4", "Isotropic photons moving at c cross unit area in one direction at a quarter of n c."),
         "rate": ("Rate, flux times pi d^2/4", "The flux times the area of the circular hole.")},
        "A hotter cavity has many more photons, so the rate through the same hole rises as the cube of the temperature."),
    "S498": _plan(
        "S498",
        "Each centre has two levels, so the probability of the excited level is 1/(exp(x) + 1) with x = D qm/(kB T), the entropy of one centre is -kB [p ln p + (1 - p) ln(1 - p)], and the total is N times it. Find x, p, the entropy "
        "per centre, then the total.",
        {"x": ("Level energy over thermal energy, x = D qm/(kB T)", "The Boltzmann exponent of the excited level."),
         "p": ("Excited probability, p = 1/(exp(x) + 1)", "The Boltzmann factor over the partition function 1 + exp(-x)."),
         "s": ("Entropy per centre, s = -[p ln p + (1 - p) ln(1 - p)]", "The Gibbs entropy of a two-state distribution in units of kB."),
         "Sc": ("Entropy of the centres, Sc = Nc kB s", "The centres are independent, so their entropies add.")},
        "Warming spreads the centres more evenly over the two levels, so the entropy rises, and it can never exceed Nc kB ln 2."),
    "S499": _plan(
        "S499",
        "Below the Debye temperature the heat capacity is b T^3 with b = (12 pi^4/5) n R/theta^3, so the heat between two temperatures is b (T2^4 - T1^4)/4. Find the amount, the coefficient, the difference of fourth powers, then "
        "the heat.",
        {"n": ("Amount of atoms in the crystal, n = m/M", "The mass of the crystal over the molar mass of its atoms."),
         "b": ("Coefficient, b = (12 pi^4/5) n R/theta^3", "The Debye T-cubed law for n moles of atoms."),
         "d4": ("Difference of fourth powers, T2^4 - T1^4", "The integral of T^3 from T1 to T2 is a quarter of this."),
         "Qd": ("Heat, Qd = b (T2^4 - T1^4)/4", "At constant volume the heat is the integral of the heat capacity over the temperature.")},
        "More crystal of the same kind needs proportionally more heat for the same warming."),
    "S500": _plan(
        "S500",
        "The Planck spectral radiance at the centre of the band gives the spectral exitance of the grey face, pi times emissivity times it, and the power in the narrow band is that times the area and the width of the band. Find "
        "the photon energy over kB T, the black-body radiance, the exitance of the face, then the power.",
        {"xr": ("Photon energy over thermal energy, x = h c/(lambda kB T)", "The Planck exponent at the wavelength of the band."),
         "B": ("Black-body radiance, B = 2 h c^2/(lambda^5 (exp(x) - 1))", "Planck's law per unit wavelength."),
         "Mg": ("Exitance of the grey face, eps pi B", "A diffuse emitter sends pi times its radiance per unit area, and the grey face has the emissivity eps of a black body."),
         "P": ("Power in the band, P = Mg A dl", "The exitance per unit wavelength times the width of the band times the area of the face.")},
        "A larger face radiates proportionally more power in the same band."),
}
