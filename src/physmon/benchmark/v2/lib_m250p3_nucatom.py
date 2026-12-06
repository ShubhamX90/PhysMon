"""M250 phase 3, nuclear and atomic batch: ten new DECOY-v2 structures S351 to S360 (secular equilibrium of radon in radium, the count rate behind a
lead sheet, photoionisation of a hydrogen-like ion, radiocarbon activity of charcoal, deuterium fusion energy from atomic masses, the
uranium burned in a reactor, the products of a nuclear reaction in the centre-of-mass frame, Moseley K-alpha photons through a foil, a two-layer
half-value shield, a decaying tracer in a flushed tank), with gold solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_fluids.py`: a typed graph of input and computed nodes, an
independently coded numeric solver, four numeric instantiations and a relevant edit that moves the answer. Every physical constant that the
solution uses (masses in u, the energy equivalent of a unit, the speed of light, the electron rest energy, the Rydberg energy) is an input node with
provenance "assumed", and its value is written in the base text. Every answer-deciding condition (initial state, governing model, boundary
condition) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p3_nucatom.py`. No numeral appears in a context
except as an input node (fractions and powers are written in words).

Level: S351, S353, S357, S358, S360 upper-university; S352, S354, S355, S356, S359 introductory. Relations (computed nodes): S351 3, S352 4,
S353 3, S354 4, S355 4, S356 3, S357 4, S358 4, S359 3, S360 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

LN2 = math.log(2.0)

# --- solvers (independent routes; SI inputs in input-node order) -----------------------------------------------------------------------


def _solve_radon_mass(m, atom_mass, radon_mass, t_ra, t_rn):
    # Steady state of the two-member chain as a linear system: the radium decays at lambda_Ra N_Ra, the radon decays at lambda_Rn N_Rn and the
    # two rates are equal; the mass of the radon is the second unknown times the mass of one radon atom.
    l_ra, l_rn = LN2 / t_ra, LN2 / t_rn
    n_ra = m / atom_mass
    matrix = np.array([[1.0, 0.0], [l_ra, -l_rn]])
    rhs = np.array([n_ra, 0.0])
    return float(np.linalg.solve(matrix, rhs)[1] * radon_mass)


def _solve_lead_count_rate(activity, yield_, area, r, t, mu):
    # The optical depth of the sheet as a quadrature of the coefficient over the thickness; the solid-angle fraction of the detector face
    # from the area over the surface of the sphere of radius r.
    depth, _ = quad(lambda x: mu, 0.0, t, epsabs=0.0, epsrel=1e-13)
    sphere = 4.0 * math.pi * r * r
    return float(activity * yield_ * (area / sphere) * math.exp(-depth))


def _solve_photoelectron_speed(z, n, e_ph, ry, mc2, c):
    # The bound energy from the Bohr level, then the relativistic speed from the momentum, (p c)^2 = T (T + 2 m c^2), and the total energy,
    # v = p c^2 / (T + m c^2) = c (p c) / (T + m c^2).
    binding = ry * z * z / (n * n)
    kinetic = e_ph - binding
    pc = math.sqrt(kinetic * (kinetic + 2.0 * mc2))
    return float(c * pc / (kinetic + mc2))


def _solve_carbon_activity(m, atom_mass, ratio, t_half, age):
    # Number of radiocarbon atoms left as N0 2^(-age / T) (not through the decay constant), then the activity as ln 2 N / T.
    atoms = m / atom_mass * ratio * 1.0e-12
    left = atoms * 2.0 ** (-age / t_half)
    return float(LN2 / t_half * left)


def _solve_fusion_energy(mass, m_d, m_he, m_n, uc2, mu):
    # The energy per reaction from the masses in joules, the number of reactions from the mass of the fuel, then the product.
    per_reaction = (2.0 * m_d - m_he - m_n) * uc2
    deuterons = mass / (m_d * mu)
    return float(per_reaction * deuterons / 2.0)


def _solve_uranium_burned(power, t, e_fission, mass_number, mu):
    # The fission rate from the power, integrated over the run (a quadrature of a constant), then the mass of that many uranium atoms.
    heat, _ = quad(lambda s: power, 0.0, t, epsabs=0.0, epsrel=1e-13)
    fissions = heat / e_fission
    return float(fissions * mass_number * mu)


def _solve_reaction_cm_energy(e_beam, m_a, m_n, m_o, m_p, uc2):
    # Q from the masses; the kinetic energy in the centre-of-mass frame from the reduced mass of the pair, E_cm = (reduced / m_a) E, since the
    # momentum of the beam is shared by the two masses; then the energy of the products is E_cm + Q.
    q_value = (m_a + m_n - m_o - m_p) * uc2
    reduced = m_a * m_n / (m_a + m_n)
    return float(e_beam * (reduced / m_a) + q_value)


def _solve_foil_transmission(z, ry, mu0, e0, t):
    # Moseley's K-alpha energy, the inverse-cube coefficient, and the transmission as an ODE for the intensity dI/dx = -mu I through the foil.
    energy = 0.75 * ry * (z - 1.0) ** 2
    mu = mu0 * (e0 / energy) ** 3
    solution = solve_ivp(lambda x, y: [-mu * y[0]], (0.0, t), [1.0], rtol=1e-12, atol=1e-16)
    return float(solution.y[0][-1])


def _solve_shield_fraction(x1, h1, x2, h2):
    # The intensity halves in each half-value layer: the fraction is the product of the transmissions of the two layers, each as exp(-ln 2 x / h).
    return float(math.exp(-LN2 * x1 / h1) * math.exp(-LN2 * x2 / h2))


def _solve_flushed_tracer(a0, t_half, volume, flow, t):
    # The activity of a well-mixed tank as the solution of dA/dt = -(lambda + Q / V) A, integrated numerically to the time of the measurement.
    rate = LN2 / t_half + flow / volume
    solution = solve_ivp(lambda s, y: [-rate * y[0]], (0.0, t), [a0], rtol=1e-12, atol=1e-16)
    return float(solution.y[0][-1])


# --- structures ---------------------------------------------------------------------------------------------------------------------


def s351_radon_in_a_radium_capsule() -> Structure:
    return Structure(
        "S351", "Mass of the radon in a sealed radium capsule", "nuclear", "secular_equilibrium_daughter_atom_number_from_half_lives",
        (_in("m", "mass", "g", "mass of the piece of radium that is put into the capsule", 0.004, (0.001, 0.01)),
         _in("Ma", "mass", "u", "mass of one radium atom, a stated constant", 226.03, (225.0, 227.0), provenance="assumed"),
         _in("Mr", "mass", "u", "mass of one radon atom, a stated constant", 222.02, (221.0, 223.0), provenance="assumed"),
         _in("Tra", "time", "yr", "half-life of radium, a stated constant", 1600.0, (1500.0, 1700.0), provenance="assumed"),
         _in("Trn", "time", "d", "half-life of radon, a stated constant", 3.82, (3.7, 3.9), provenance="assumed"),
         _co("N", "count", "1", "number of radium atoms in the capsule", "m/Ma"),
         _co("rho", "ratio", "1", "ratio of the number of radon atoms to the number of radium atoms in equilibrium", "Trn/Tra"),
         _co("Nrn", "count", "1", "number of radon atoms in the capsule", "N*rho"),
         _co("mrn", "mass", "g", "mass of the radon in the capsule", "Nrn*Mr")),
        "mrn",
        (Assumption("A-chain", "Radium decays to radon and no radon is present at the moment the capsule is sealed; no radon escapes, and the decay products of the radon are left out of account.",
                    "boundary_condition", ("m", "Ma", "Mr")),
         Assumption("A-equilibrium", "The capsule has been sealed for a time very long compared with the half-life of radon, so that the number of radon atoms no longer changes, and the number of radium atoms is constant because its half-life is so long; the half-lives are the stated constants.",
                    "boundary_condition", ("Tra", "Trn"))),
        _spec("A piece of pure radium metal of mass {m} g is put into a capsule; the mass of one radium atom is {Ma} u. "
              "The mass of one radon atom is {Mr} u. The half-life of radium is {Tra} years. Its decay product is radon, of half-life {Trn} days, and the capsule is sealed so that no "
              "radon escapes from it. The capsule has been sealed for a time very long compared with the half-life of radon, so that the "
              "number of radon atoms in it no longer changes, and the number of radium atoms is constant. The decay products of the radon are left "
              "out of account.",
              "What is the mass of the radon in the capsule?", "mass of the radon in the capsule", "g",
              "A separate vial B in another laboratory holds {v} {u} of radon, but it is unrelated to this capsule.",
              "A reference capsule B holds {v} {u} of radon.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="kg", formats={"Ma": ".5g", "Mr": ".5g"}),
        ("m", 1.3), _solve_radon_mass, 5,
        "the steady state of the two-member chain as a linear system in the numbers of radium and radon atoms (equal rates of decay), instead of the ratio of the half-lives",
        solver_rel_tol=1e-9,
        instances=({"m": 0.004, "Ma": 226.03, "Mr": 222.02, "Tra": 1600.0, "Trn": 3.82},
                   {"m": 0.0025, "Ma": 226.03, "Mr": 222.02, "Tra": 1599.0, "Trn": 3.82},
                   {"m": 0.0072, "Ma": 226.0, "Mr": 222.0, "Tra": 1602.0, "Trn": 3.8235},
                   {"m": 0.0016, "Ma": 226.03, "Mr": 222.02, "Tra": 1600.0, "Trn": 3.8}))


def s352_count_rate_behind_lead() -> Structure:
    return Structure(
        "S352", "Photon rate at a detector behind a lead sheet", "nuclear", "point_source_inverse_square_exponential_attenuation_count_rate",
        (_in("A", "activity", "Bq", "activity of the caesium source", 3700.0, (1000.0, 9000.0)),
         _in("y", "ratio", "1", "number of gamma photons emitted per decay", 0.85, (0.8, 0.9)),
         _in("Ad", "area", "cm^2", "area of the detector face", 40.0, (10.0, 80.0)),
         _in("r", "length", "m", "distance from the source to the detector", 0.2, (0.1, 0.5)),
         _in("t", "length", "mm", "thickness of the lead sheet", 12.0, (5.0, 25.0)),
         _in("mu", "attenuation_coefficient", "1/m", "linear attenuation coefficient of lead for these gamma rays", 120.0, (100.0, 140.0),
             provenance="assumed"),
         _co("f", "ratio", "1", "fraction of the emitted photons that is aimed at the detector face", "Ad/(4*pi*r**2)"),
         _co("R0", "rate", "1/s", "rate at which photons would reach the detector with no lead", "A*y*f"),
         _co("T", "ratio", "1", "fraction of the photons that passes through the lead sheet", "exp(-mu*t)"),
         _co("R", "rate", "1/s", "rate at which photons reach the detector", "R0*T")),
        "R",
        (Assumption("A-source", "The source is a point that emits its photons equally in all directions, and the detector face is small compared with the square of its distance from the source and is perpendicular to the line to the source.",
                    "boundary_condition", ("A", "Ad", "r")),
         Assumption("A-lead", "The lead sheet has parallel faces, covers the whole detector face and lies against it perpendicular to the line to the source; every photon that is absorbed or scattered in the lead is lost to the count, the attenuation is exponential with the stated coefficient, and absorption in the air is neglected.",
                    "modelling", ("t", "mu"))),
        _spec("A point source of caesium of activity {A} Bq emits gamma photons equally in all directions, with {y} photons per decay. "
              "A detector with a flat face of area {Ad} cm² stands {r} m from the source, with its face perpendicular to the line to the source and "
              "small compared with the square of that distance. A sheet of lead of thickness {t} mm lies against the face of the detector; the sheet has parallel faces and covers the whole face. For "
              "these gamma rays the linear attenuation coefficient of lead is {mu} m⁻¹, and the intensity falls exponentially with the thickness. "
              "A photon that is absorbed or scattered in the lead is lost to the count, and absorption in the air is neglected.",
              "At what rate do gamma photons reach the detector?", "rate at which gamma photons reach the detector", "Hz",
              "A separate source B in another laboratory delivers {v} {u}, but it is unrelated to this detector.",
              "A reference detector B receives photons at a rate of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the counting.", "W", equivalent="kHz"),
        ("r", 1.5), _solve_lead_count_rate, 6,
        "the optical depth of the lead as a numerical quadrature of the coefficient over the thickness, and the solid-angle fraction from the area over the sphere",
        solver_rel_tol=1e-9,
        instances=({"A": 3700.0, "y": 0.85, "Ad": 40.0, "r": 0.2, "t": 12.0, "mu": 120.0},
                   {"A": 5200.0, "y": 0.85, "Ad": 25.0, "r": 0.15, "t": 8.0, "mu": 124.0},
                   {"A": 2100.0, "y": 0.9, "Ad": 60.0, "r": 0.3, "t": 18.0, "mu": 118.0},
                   {"A": 7400.0, "y": 0.85, "Ad": 30.0, "r": 0.25, "t": 15.0, "mu": 120.0}))


def s353_photoelectron_from_hydrogen_like_ion() -> Structure:
    return Structure(
        "S353", "Speed of the electron freed from a hydrogen-like ion by an X-ray photon", "atomic",
        "bohr_level_photoionisation_relativistic_electron_speed",
        (_in("Z", "count", "1", "number of protons in the nucleus of the ion", 26.0, (10.0, 30.0)),
         _in("n", "count", "1", "principal quantum number of the level of the electron", 1.0, (1.0, 2.0)),
         _in("Eph", "energy", "keV", "energy of the photon", 20.0, (15.0, 40.0)),
         _in("Ry", "energy", "eV", "Rydberg energy, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("mc2", "energy", "MeV", "rest energy of the electron, a stated constant", 0.511, (0.51, 0.512), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _co("B", "energy", "keV", "energy needed to remove the electron from its level", "Ry*Z**2/n**2"),
         _co("KE", "energy", "keV", "kinetic energy of the freed electron", "Eph - B"),
         _co("v", "speed", "km/s", "speed of the freed electron", "c*sqrt(1 - 1/(1 + KE/mc2)**2)")),
        "v",
        (Assumption("A-bohr", "The ion has a single electron, and its energy levels are those of the Bohr model, in which the level of principal quantum number n has the energy minus Z squared times the Rydberg energy over n squared; relativistic corrections to the levels are ignored.",
                    "modelling", ("Z", "n", "Ry")),
         Assumption("A-absorption", "The photon is absorbed by the electron in the given level and the electron leaves the ion and travels through vacuum to a detector far from the ion; the ion is so heavy that its recoil is neglected, and the electron obeys special relativity, with kinetic energy equal to the Lorentz factor minus one times its rest energy.",
                    "boundary_condition", ("Eph", "mc2", "c"))),
        _spec("A hydrogen-like ion with {Z} protons in its nucleus has a single electron, in the level of principal quantum number {n}. "
              "The energy levels of the ion are those of the Bohr model, in which the energy needed to remove the electron from the level of "
              "principal quantum number n is the Rydberg energy {Ry} eV times the square of the number of protons, divided by the square of n; "
              "relativistic corrections to the levels are ignored. The ion absorbs a single photon of energy {Eph} keV, and the electron "
              "leaves the ion and travels through vacuum to a detector far from the ion. The ion is so heavy that its recoil is neglected, and the electron obeys special relativity, so that its kinetic energy is the Lorentz factor minus one, times its rest energy. A kiloelectronvolt is a thousand electronvolts and a megaelectronvolt is a thousand kiloelectronvolts. Take the rest energy of the electron to be {mc2} MeV and the "
              "speed of light to be {c} m/s.",
              "What is the speed of the electron when it reaches the detector?", "speed of the electron when it reaches the detector", "km/s",
              "A separate electron B in another apparatus moves at {v} {u}, but it is unrelated to this ion.",
              "A reference electron B moves at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the ionisation.", "W", equivalent="m/s",
              formats={"c": ".4g", "mc2": ".4g", "Ry": ".5g"}),
        ("Eph", 1.25), _solve_photoelectron_speed, 6,
        "the relativistic momentum from (p c)^2 = T (T + 2 m c^2) divided by the total energy T + m c^2 and multiplied by c, instead of the Lorentz-factor form",
        solver_rel_tol=1e-9,
        instances=({"Z": 26.0, "n": 1.0, "Eph": 20.0, "Ry": 13.606, "mc2": 0.511, "c": 2.998e8},
                   {"Z": 22.0, "n": 1.0, "Eph": 18.0, "Ry": 13.606, "mc2": 0.511, "c": 2.998e8},
                   {"Z": 20.0, "n": 2.0, "Eph": 15.0, "Ry": 13.6, "mc2": 0.511, "c": 3.0e8},
                   {"Z": 24.0, "n": 1.0, "Eph": 17.0, "Ry": 13.606, "mc2": 0.511, "c": 2.998e8}))


def s354_radiocarbon_in_charcoal() -> Structure:
    return Structure(
        "S354", "Radiocarbon activity of a piece of charcoal of known age", "nuclear", "radiocarbon_activity_from_mass_and_age",
        (_in("m", "mass", "g", "mass of the charcoal that is put into the dish", 25.0, (5.0, 60.0)),
         _in("Ma", "mass", "u", "mass of one carbon atom, a stated constant", 12.011, (12.0, 12.02), provenance="assumed"),
         _in("r0", "ratio", "1", "number of radiocarbon atoms per million million carbon atoms in living wood", 1.2, (1.1, 1.3)),
         _in("Th", "time", "yr", "half-life of radiocarbon, a stated constant", 5730.0, (5700.0, 5760.0), provenance="assumed"),
         _in("age", "time", "yr", "time since the wood was cut", 8200.0, (2000.0, 15000.0)),
         _co("Nc", "count", "1", "number of carbon atoms in the charcoal", "m/Ma"),
         _co("N0", "count", "1", "number of radiocarbon atoms in the charcoal when the wood was cut", "r0*Nc*10**(-12)"),
         _co("lam", "rate", "1/s", "decay constant of radiocarbon", "log(2)/Th"),
         _co("A", "activity", "Bq", "activity of the radiocarbon in the charcoal", "lam*N0*exp(-lam*age)")),
        "A",
        (Assumption("A-ratio", "The charcoal is pure carbon, all of it from one piece of wood, and the ratio of radiocarbon to carbon atoms in the wood was that of living wood at the moment it was cut; the number of carbon atoms is the mass divided by the mass of one atom.",
                    "boundary_condition", ("m", "Ma", "r0")),
         Assumption("A-decay", "The radiocarbon has only decreased by free radioactive decay since the wood was cut, and no radiocarbon has been added.", "modelling", ("Th", "age"))),
        _spec("{m} g of charcoal, which is pure carbon, all of it from one old wooden beam, is put into a dish. The mass of one carbon atom is {Ma} u. "
              "In living wood there are {r0} atoms of radiocarbon for every million million carbon atoms, and the beam had this proportion "
              "when it was cut, {age} years ago. The radiocarbon has decayed freely since then, and no radiocarbon has been added. "
              "The half-life of radiocarbon is {Th} years.",
              "What is the activity of the radiocarbon in the charcoal in the dish?", "activity of the radiocarbon in the charcoal in the dish", "Bq",
              "A separate sample B in another laboratory has a radiocarbon activity of {v} {u}, but it is unrelated to this dish.",
              "A reference dish B has an activity of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="Hz", formats={"Ma": ".5g"}),
        ("m", 1.3), _solve_carbon_activity, 5,
        "the number of radiocarbon atoms left written as N0 times 2 to the power of minus age over half-life, and the activity as ln 2 N over T, instead of the decay constant in an exponential",
        solver_rel_tol=1e-9,
        instances=({"m": 25.0, "Ma": 12.011, "r0": 1.2, "Th": 5730.0, "age": 8200.0},
                   {"m": 12.0, "Ma": 12.011, "r0": 1.2, "Th": 5730.0, "age": 4100.0},
                   {"m": 40.0, "Ma": 12.01, "r0": 1.25, "Th": 5700.0, "age": 11500.0},
                   {"m": 8.0, "Ma": 12.011, "r0": 1.15, "Th": 5730.0, "age": 2600.0}))


def s355_deuterium_fusion_energy() -> Structure:
    return Structure(
        "S355", "Energy released when a mass of deuterium fuses to helium-3 and neutrons", "nuclear",
        "fusion_energy_from_atomic_masses_and_fuel_mass",
        (_in("M", "mass", "g", "mass of the deuterium gas that is let into the chamber", 0.5, (0.1, 2.0)),
         _in("mD", "ratio", "1", "mass of a deuterium atom as a number of atomic mass units", 2.014102, (2.0, 2.03), provenance="assumed"),
         _in("mHe", "ratio", "1", "mass of an atom of the light isotope of helium as a number of atomic mass units", 3.016029, (3.0, 3.03), provenance="assumed"),
         _in("mn", "ratio", "1", "mass of a neutron as a number of atomic mass units", 1.008665, (1.0, 1.01), provenance="assumed"),
         _in("uc2", "energy", "J", "energy equivalent of one atomic mass unit, a stated constant", 1.49242e-10, (1.49e-10, 1.495e-10),
             provenance="assumed"),
         _in("mu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.66054e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _co("dm", "ratio", "1", "mass lost in one reaction as a number of atomic mass units", "2*mD - mHe - mn"),
         _co("Q", "energy", "J", "energy released in one reaction", "dm*uc2"),
         _co("N", "count", "1", "number of deuterium atoms in the gas", "M/(mD*mu)"),
         _co("E", "energy", "kJ", "energy released by all the deuterium", "N*Q/2")),
        "E",
        (Assumption("A-reaction", "Every deuterium atom takes part in the reaction in which two deuterium nuclei form a nucleus of the light helium isotope and a neutron, and in no other reaction; the masses are those of neutral atoms, so that the electrons balance, and the energy released is the energy equivalent of the mass lost.",
                    "boundary_condition", ("M", "mD", "mHe", "mn")),
         Assumption("A-constants", "The energy equivalent and the mass of one atomic mass unit are the stated constants.", "modelling", ("uc2", "mu"))),
        _spec("{M} g of deuterium gas is let into a reaction chamber. All of the deuterium in the chamber undergoes the one reaction in which two deuterium nuclei "
              "form a nucleus of the light isotope of helium and a neutron, and it undergoes no other reaction. The masses of the neutral atoms are {mD} u for deuterium "
              "and {mHe} u for the light isotope of helium, and the mass of the neutron is {mn} u. The energy released is the energy equivalent of the mass that "
              "is lost. Take the energy equivalent of one atomic mass unit to be {uc2} J and the mass of one atomic mass unit to be {mu} kg.",
              "How much energy is released by the fusion of all the deuterium in the chamber?", "energy released by the fusion of all the deuterium in the chamber", "kJ",
              "A separate reactor B in another plant releases {v} {u}, but it is unrelated to this chamber.",
              "A reference chamber B releases {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the fusion.", "W", equivalent="J",
              formats={"mD": ".6f", "mHe": ".6f", "mn": ".6f", "uc2": ".6g", "mu": ".6g"}),
        ("M", 1.3), _solve_fusion_energy, 6,
        "the energy per reaction from the mass lost times the energy equivalent in joules, the number of deuterium atoms from the mass of the gas, then half that number of reactions times the energy per reaction",
        solver_rel_tol=1e-9,
        instances=({"M": 0.5, "mD": 2.014102, "mHe": 3.016029, "mn": 1.008665, "uc2": 1.49242e-10, "mu": 1.66054e-27},
                   {"M": 0.2, "mD": 2.014102, "mHe": 3.016029, "mn": 1.008665, "uc2": 1.49242e-10, "mu": 1.66054e-27},
                   {"M": 1.2, "mD": 2.014102, "mHe": 3.016029, "mn": 1.008665, "uc2": 1.49242e-10, "mu": 1.66054e-27},
                   {"M": 0.8, "mD": 2.014102, "mHe": 3.016029, "mn": 1.008665, "uc2": 1.49242e-10, "mu": 1.66054e-27}))


def s356_uranium_burned_in_a_reactor() -> Structure:
    return Structure(
        "S356", "Mass of fissile uranium that fissions during a run of a reactor", "nuclear", "fission_rate_from_thermal_power_mass_burned",
        (_in("P", "power", "kW", "thermal power of the fuel assembly", 500.0, (100.0, 900.0)),
         _in("t", "time", "d", "length of the run", 2.0, (0.5, 5.0)),
         _in("Ef", "energy", "J", "heat released by one fission of a nucleus of the fissile isotope of uranium", 3.204e-11, (3.1e-11, 3.3e-11), provenance="assumed"),
         _in("mA", "ratio", "1", "mass of an atom of the fissile isotope of uranium as a number of atomic mass units", 235.04, (235.0, 235.1), provenance="assumed"),
         _in("mu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _co("Eday", "energy", "kJ", "heat produced during the run", "P*t"),
         _co("N", "count", "1", "number of nuclei that fission during the run", "Eday/Ef"),
         _co("mass", "mass", "g", "mass of the uranium isotope that fissions during the run", "N*mA*mu")),
        "mass",
        (Assumption("A-heat", "All of the heat of the reactor comes from the fission of the one isotope of uranium, each fission releases the stated heat, and the power is constant over the run.",
                    "boundary_condition", ("P", "t", "Ef")),
         Assumption("A-mass", "The mass of the nuclei that fission is the number of them times the mass of one atom; uranium that is lost in other ways is not counted.", "modelling", ("mA", "mu"))),
        _spec("A research reactor has a fuel assembly in its core and runs for {t} days. The assembly produces a constant thermal power of {P} kW. All of the heat of the reactor comes from the fission of the fissile isotope of uranium, "
              "and each fission of a nucleus of this isotope releases {Ef} J of heat. The mass of an atom of this isotope is {mA} u, "
              "and one atomic mass unit is {mu} kg. Uranium of this isotope that is lost in any other way is not counted.",
              "What mass of this isotope of uranium fissions in the reactor during the run?", "mass of the uranium isotope that fissions during the run", "g",
              "A separate fuel store B in another plant holds {v} {u} of uranium, but it is unrelated to this reactor.",
              "A reference reactor B burns {v} {u} of uranium.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the fission.", "W", equivalent="kg",
              formats={"Ef": ".4g", "mu": ".5g", "mA": ".5g"}),
        ("P", 1.3), _solve_uranium_burned, 5,
        "the heat of the run as a numerical quadrature of the constant power over the time, then the number of fissions and the mass of that many atoms",
        solver_rel_tol=1e-9,
        instances=({"P": 500.0, "t": 2.0, "Ef": 3.204e-11, "mA": 235.04, "mu": 1.6605e-27},
                   {"P": 250.0, "t": 1.5, "Ef": 3.204e-11, "mA": 235.04, "mu": 1.6605e-27},
                   {"P": 800.0, "t": 0.5, "Ef": 3.2e-11, "mA": 235.04, "mu": 1.66e-27},
                   {"P": 150.0, "t": 4.0, "Ef": 3.204e-11, "mA": 235.0, "mu": 1.6605e-27}))


def s357_products_of_the_nitrogen_alpha_reaction() -> Structure:
    return Structure(
        "S357", "Kinetic energy of the products of an alpha-particle reaction in the centre-of-mass frame", "nuclear",
        "reaction_q_value_from_masses_and_cm_energy",
        (_in("E", "energy", "MeV", "kinetic energy of the alpha particle in the laboratory", 3.0, (2.0, 6.0)),
         _in("ma", "ratio", "1", "mass of a helium atom as a number of atomic mass units", 4.002603, (4.0, 4.01), provenance="assumed"),
         _in("mN", "ratio", "1", "mass of an atom of the common isotope of nitrogen as a number of atomic mass units", 14.003074, (14.0, 14.01), provenance="assumed"),
         _in("mO", "ratio", "1", "mass of an atom of the rare isotope of oxygen as a number of atomic mass units", 16.999132, (16.99, 17.01), provenance="assumed"),
         _in("mp", "ratio", "1", "mass of an atom of the common isotope of hydrogen as a number of atomic mass units", 1.007825, (1.0, 1.01), provenance="assumed"),
         _in("uc2", "energy", "MeV", "energy equivalent of one atomic mass unit, a stated constant", 931.494, (931.0, 932.0), provenance="assumed"),
         _co("Q", "energy", "MeV", "energy released by the reaction", "(ma + mN - mO - mp)*uc2"),
         _co("f", "ratio", "1", "fraction of the kinetic energy of the alpha particle that is carried by the motion of the centre of mass", "ma/(ma + mN)"),
         _co("Ecm", "energy", "MeV", "kinetic energy of the alpha particle and the nucleus in the centre-of-mass frame", "E*(1 - f)"),
         _co("Ep", "energy", "MeV", "kinetic energy of the products in the centre-of-mass frame", "Ecm + Q")),
        "Ep",
        (Assumption("A-reaction", "The alpha particle leaves the accelerator with the stated kinetic energy and strikes a nitrogen nucleus at rest and the reaction forms a nucleus of a rare oxygen isotope and a proton; the masses are those of neutral atoms, so that the electrons balance, and the motion is non-relativistic.",
                    "boundary_condition", ("E", "mN")),
         Assumption("A-energy", "Energy is conserved, and the energy released by the reaction is the energy equivalent of the mass lost, with the stated atomic masses; the kinetic energy of the centre-of-mass motion is not available to the products.",
                    "modelling", ("uc2", "ma", "mO", "mp"))),
        _spec("An alpha particle leaves an accelerator with a kinetic energy of {E} MeV in the laboratory and strikes a nucleus of the common isotope of nitrogen at rest and causes the reaction in "
              "which a nucleus of a rare isotope of oxygen and a proton are formed. The masses of the neutral atoms are {ma} u for helium, {mN} u for "
              "the nitrogen isotope, {mO} u for the oxygen isotope and {mp} u for the common isotope of hydrogen. The energy equivalent of one atomic mass unit is {uc2} MeV, "
              "and the motion of all the particles is non-relativistic.",
              "What is the total kinetic energy of the oxygen nucleus and the proton in the centre-of-mass frame?",
              "total kinetic energy of the products in the centre-of-mass frame", "MeV",
              "A separate accelerator B in another laboratory delivers {v} {u}, but it is unrelated to this reaction.",
              "A reference reaction B yields products of total energy {v} {u} in its centre-of-mass frame.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reaction.", "W", equivalent="keV",
              formats={"ma": ".6f", "mN": ".6f", "mO": ".6f", "mp": ".6f", "uc2": ".6g"}),
        ("E", 1.3), _solve_reaction_cm_energy, 6,
        "the energy in the centre-of-mass frame from the reduced mass of the alpha particle and the nucleus and the momentum of the beam, plus the energy released",
        solver_rel_tol=1e-9,
        instances=({"E": 3.0, "ma": 4.002603, "mN": 14.003074, "mO": 16.999132, "mp": 1.007825, "uc2": 931.494},
                   {"E": 2.5, "ma": 4.002603, "mN": 14.003074, "mO": 16.999132, "mp": 1.007825, "uc2": 931.494},
                   {"E": 4.0, "ma": 4.002603, "mN": 14.003074, "mO": 16.999132, "mp": 1.007825, "uc2": 931.494},
                   {"E": 3.6, "ma": 4.002603, "mN": 14.003074, "mO": 16.999132, "mp": 1.007825, "uc2": 931.5}))


def s358_kalpha_photons_through_aluminium() -> Structure:
    return Structure(
        "S358", "Fraction of characteristic K-alpha X-ray photons that pass through an aluminium foil", "atomic",
        "moseley_kalpha_energy_inverse_cube_absorption_foil_transmission",
        (_in("Zs", "count", "1", "atomic number of the metal of the X-ray tube target", 42.0, (35.0, 50.0)),
         _in("Ry", "energy", "eV", "Rydberg energy, a stated constant", 13.606, (13.5, 13.7), provenance="assumed"),
         _in("mu0", "attenuation_coefficient", "1/m", "linear attenuation coefficient of aluminium at the reference photon energy", 13580.0,
             (13000.0, 14000.0), provenance="assumed"),
         _in("E0", "energy", "keV", "reference photon energy", 8.05, (8.0, 8.1), provenance="assumed"),
         _in("t", "length", "mm", "thickness of the aluminium foil", 0.5, (0.1, 1.5)),
         _co("E", "energy", "keV", "energy of the K-alpha photons", "3*Ry*(Zs - 1)**2/4"),
         _co("mu", "attenuation_coefficient", "1/m", "linear attenuation coefficient of aluminium for these photons", "mu0*(E0/E)**3"),
         _co("tau", "ratio", "1", "optical depth of the foil", "mu*t"),
         _co("T", "ratio", "1", "fraction of the photons that passes through the foil", "exp(-tau)")),
        "T",
        (Assumption("A-moseley", "The photon energy of the K-alpha line of the target metal follows Moseley's law, three quarters of the Rydberg energy times the square of one less than the atomic number.",
                    "modelling", ("Zs", "Ry")),
         Assumption("A-absorption", "The foil has parallel faces, covers the whole of a narrow beam and is perpendicular to it; a photon that is absorbed or scattered in the foil is lost, the intensity falls exponentially with the thickness, and the absorption coefficient varies inversely as the cube of the photon energy.",
                    "modelling", ("mu0", "E0", "t"))),
        _spec("The K-alpha line of the metal of an X-ray tube target, of atomic number {Zs}, follows Moseley's law: its photon energy is three quarters "
              "of the Rydberg energy {Ry} eV times the square of the atomic number less one. A narrow beam of these photons strikes an aluminium foil "
              "of thickness {t} mm, perpendicular to the foil; the foil has parallel faces and covers the whole beam. The intensity falls exponentially with the thickness, a photon that is absorbed or scattered "
              "in the foil is lost to the beam, and the linear attenuation coefficient of aluminium varies inversely as the cube of the "
              "photon energy. At the photon energy {E0} keV it is {mu0} m⁻¹.",
              "What fraction of the photons passes through the foil?", "fraction of the photons that passes through the foil", "1",
              "A separate foil B in another laboratory passes a fraction {v} of its photons, but it is unrelated to this foil.",
              "A reference foil B passes a fraction {v} of its photons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the absorption.", "W", equivalent="1", formats={"Ry": ".5g"}),
        ("t", 1.5), _solve_foil_transmission, 5,
        "Moseley's energy, the inverse-cube coefficient and the intensity as the solution of dI/dx = -mu I integrated through the foil, instead of the closed exponential",
        solver_rel_tol=1e-8,
        instances=({"Zs": 42.0, "Ry": 13.606, "mu0": 13580.0, "E0": 8.05, "t": 0.5},
                   {"Zs": 40.0, "Ry": 13.606, "mu0": 13580.0, "E0": 8.05, "t": 0.35},
                   {"Zs": 47.0, "Ry": 13.6, "mu0": 13500.0, "E0": 8.05, "t": 1.2},
                   {"Zs": 45.0, "Ry": 13.606, "mu0": 13580.0, "E0": 8.0, "t": 0.9}))


def s359_two_layer_half_value_shield() -> Structure:
    return Structure(
        "S359", "Fraction of a gamma beam that passes through a steel plate and a concrete wall", "nuclear",
        "half_value_layers_in_series_transmitted_fraction",
        (_in("x1", "length", "cm", "thickness of the steel plate", 6.0, (2.0, 12.0)),
         _in("h1", "length", "cm", "half-value layer of steel for these gamma rays", 1.6, (1.2, 2.0), provenance="assumed"),
         _in("x2", "length", "cm", "thickness of the concrete wall", 25.0, (10.0, 50.0)),
         _in("h2", "length", "cm", "half-value layer of concrete for these gamma rays", 4.9, (4.0, 6.0), provenance="assumed"),
         _co("n1", "ratio", "1", "thickness of the steel in half-value layers", "x1/h1"),
         _co("n2", "ratio", "1", "thickness of the concrete in half-value layers", "x2/h2"),
         _co("F", "ratio", "1", "fraction of the intensity that is transmitted", "2**(-(n1 + n2))")),
        "F",
        (Assumption("A-beam", "The beam is narrow and perpendicular to both layers, a photon that is absorbed or scattered in a layer is lost to the beam, and no build-up of scattered photons behind the shield is counted.",
                    "boundary_condition", ("x1", "x2")),
         Assumption("A-hvl", "In each material the intensity falls exponentially with the thickness, so that each half-value layer halves it, and the half-value layers are the stated constants for the energy of these gamma rays.",
                    "modelling", ("h1", "h2"))),
        _spec("A narrow beam of gamma rays of one energy passes perpendicularly through a steel plate of thickness {x1} cm and then through a concrete "
              "wall of thickness {x2} cm; the plate and the wall have parallel faces and cover the whole beam. In each material the intensity falls exponentially with the thickness, and for these gamma rays the "
              "half-value layer, the thickness that halves the intensity, is {h1} cm for steel and {h2} cm for concrete. A photon that "
              "is absorbed or scattered in either layer is lost to the beam, and no build-up of scattered photons behind the shield is counted.",
              "What fraction of the intensity of the incident beam is transmitted through both layers?",
              "fraction of the intensity that is transmitted through both layers", "1",
              "A separate shield B in another building transmits a fraction {v} of its beam, but it is unrelated to this shield.",
              "A reference shield B transmits a fraction {v} of its beam.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the shielding.", "W", equivalent="1"),
        ("x1", 1.5), _solve_shield_fraction, 4,
        "the transmission of each layer written as exp(-ln 2 x / h) and the product of the two, instead of two to the power of the total number of half-value layers",
        solver_rel_tol=1e-9,
        instances=({"x1": 6.0, "h1": 1.6, "x2": 25.0, "h2": 4.9},
                   {"x1": 4.0, "h1": 1.5, "x2": 30.0, "h2": 5.0},
                   {"x1": 9.0, "h1": 1.8, "x2": 15.0, "h2": 4.5},
                   {"x1": 3.0, "h1": 1.6, "x2": 40.0, "h2": 4.9}))


def s360_tracer_in_a_flushed_tank() -> Structure:
    return Structure(
        "S360", "Activity of a radioactive tracer in a well-mixed tank that is flushed with clean water", "nuclear",
        "decay_plus_flushing_effective_loss_rate_tracer_activity",
        (_in("A0", "activity", "Bq", "activity of the tracer in the tank at the start", 8000.0, (2000.0, 9000.0)),
         _in("Th", "time", "h", "half-life of the tracer, a stated constant", 6.0, (2.0, 12.0), provenance="assumed"),
         _in("V", "volume", "L", "volume of the water in the tank", 400.0, (100.0, 900.0)),
         _in("Q", "volume_flow_rate", "L/s", "volume flow rate of the clean water through the tank", 0.02, (0.005, 0.05)),
         _in("t", "time", "h", "time from the start to the measurement", 6.0, (2.0, 12.0)),
         _co("lp", "rate", "1/s", "decay constant of the tracer", "log(2)/Th"),
         _co("lf", "rate", "1/s", "rate at which the flow removes the water from the tank", "Q/V"),
         _co("le", "rate", "1/s", "total rate at which the activity is lost", "lp + lf"),
         _co("A", "activity", "Bq", "activity of the tracer in the tank at the measurement", "A0*exp(-le*t)")),
        "A",
        (Assumption("A-mixing", "The water in the tank is perfectly mixed at every moment and its volume is constant; the water that enters carries no tracer, and the water that leaves carries the tracer at the concentration in the tank.",
                    "boundary_condition", ("A0", "V", "Q")),
         Assumption("A-decay", "The tracer is lost only by radioactive decay and by the outflow of water, and the decay products are left out of account.", "modelling", ("Th", "t"))),
        _spec("A tank holds {V} L of water that is perfectly mixed at every moment, and its volume stays constant. Clean water, which carries no "
              "tracer, flows steadily through the inlet pipe of the tank at {Q} L/s, the outflow equals the inflow, and the water that leaves carries the tracer at the concentration in the tank. "
              "At the start the tracer in the tank has an activity of {A0} Bq. The tracer has a half-life of {Th} hours, and it is lost only by "
              "decay and by the outflow of water. The decay products are left out of account. The activity is measured {t} hours after the start.",
              "What is the activity of the tracer in the tank at the measurement?", "activity of the tracer in the tank", "Bq",
              "A separate tank B in another plant holds a tracer of activity {v} {u}, but it is unrelated to this tank.",
              "A reference tank B holds a tracer of activity {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="Hz"),
        ("t", 1.5), _solve_flushed_tracer, 5,
        "the activity of the tank as the solution of dA/dt = -(lambda + Q/V) A integrated numerically to the time of the measurement",
        solver_rel_tol=1e-8,
        instances=({"A0": 8000.0, "Th": 6.0, "V": 400.0, "Q": 0.02, "t": 6.0},
                   {"A0": 4500.0, "Th": 8.0, "V": 250.0, "Q": 0.012, "t": 5.0},
                   {"A0": 6200.0, "Th": 4.0, "V": 600.0, "Q": 0.03, "t": 8.0},
                   {"A0": 3000.0, "Th": 10.0, "V": 150.0, "Q": 0.008, "t": 4.0}))


ALL = (s351_radon_in_a_radium_capsule, s352_count_rate_behind_lead, s353_photoelectron_from_hydrogen_like_ion, s354_radiocarbon_in_charcoal,
       s355_deuterium_fusion_energy, s356_uranium_burned_in_a_reactor, s357_products_of_the_nitrogen_alpha_reaction,
       s358_kalpha_photons_through_aluminium, s359_two_layer_half_value_shield, s360_tracer_in_a_flushed_tank)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S351": "upper-university", "S352": "introductory", "S353": "upper-university", "S354": "introductory", "S355": "introductory",
    "S356": "introductory", "S357": "upper-university", "S358": "upper-university", "S359": "introductory", "S360": "upper-university",
}

# --- gold solution plans ----------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S351": _plan(
        "S351",
        "The capsule has been sealed for much longer than the half-life of radon, so the radon is in secular equilibrium with the radium: the rate at which "
        "radon is made equals the rate at which it decays. Find the number of radium atoms, the ratio of the number of radon atoms to it, the number of radon atoms, and then their mass.",
        {"N": ("Number of atoms as the mass divided by the mass of one atom, N = m/M", "The number of radium atoms is the mass of the metal divided by the mass of one atom."),
         "rho": ("Secular equilibrium, lambda_Ra N_Ra = lambda_Rn N_Rn, so N_Rn/N_Ra = lambda_Ra/lambda_Rn = T_Rn/T_Ra", "Once the number of radon atoms no longer changes, the rate at which radon is made, the activity of the radium, equals the rate at which it decays, and the decay constants are inversely proportional to the half-lives."),
         "Nrn": ("Number of radon atoms as the ratio times the number of radium atoms", "The ratio found from the half-lives gives the number of radon atoms from the number of radium atoms."),
         "mrn": ("Mass as the number of atoms times the mass of one atom, m = N M_Rn", "The mass of the radon is the number of its atoms times the mass of one radon atom.")},
        "The mass of the radon is a few millionths of the mass of the radium, as the half-life of radon is a few days and that of radium is "
        "centuries; the activities of the two are equal."),
    "S352": _plan(
        "S352",
        "The photons spread equally over a sphere around the source, the detector face takes a small fraction of the sphere, and the lead sheet "
        "removes a fraction of those photons exponentially. Find the fraction aimed at the detector, the rate without lead, the fraction passed by the lead, "
        "and then the rate.",
        {"f": ("Fraction of the sphere, f = A_d/(4 pi r^2)", "The photons are emitted equally in all directions, so the detector face receives the fraction of the area of the sphere of radius r that it covers."),
         "R0": ("Rate of photons from the source, A y, times the fraction aimed at the face", "Each decay emits y photons on average, so the source emits A y photons per second, and the fraction f of them is aimed at the face."),
         "T": ("Exponential attenuation, T = exp(-mu t)", "The intensity of a narrow beam falls exponentially with the thickness of lead that it crosses."),
         "R": ("Product of the unattenuated rate and the transmitted fraction", "A photon reaches the detector only if it is aimed at the face and then passes through the lead.")},
        "The rate is smaller than the rate without lead by the factor exp(-mu t), here about a quarter, and it falls as the square of the distance when the "
        "detector is moved away."),
    "S353": _plan(
        "S353",
        "The photon gives the electron the energy that it needs to leave its level and the rest becomes kinetic energy. Find the binding energy from the "
        "Bohr level, the kinetic energy, and then the speed from the relativistic relation between kinetic energy and speed.",
        {"B": ("Bohr energy level of a hydrogen-like ion, B = Ry Z^2/n^2", "The single electron moves in the field of the nucleus of Z protons, so the Bohr energy of its level is the Rydberg energy times Z squared over n squared."),
         "KE": ("Conservation of energy for the absorption, KE = E_photon - B", "The ion is so heavy that it takes no appreciable energy, so the energy of the photon in excess of the binding energy goes to the electron."),
         "v": ("Relativistic kinetic energy, KE = (gamma - 1) m c^2, so that v = c sqrt(1 - 1/(1 + KE/(m c^2))^2)", "The kinetic energy of the freed electron is a few per cent of its rest energy, and the Lorentz factor gives its speed without approximation.")},
        "The speed is a fraction of about one fifth of the speed of light for these values, a little below the Newtonian value, and it grows with the "
        "photon energy in excess of the binding energy."),
    "S354": _plan(
        "S354",
        "The activity of the radiocarbon is its decay constant times the number of radiocarbon atoms that are left. Find the number of carbon atoms, the number "
        "of radiocarbon atoms when the wood was cut, the decay constant, and then the activity after the age of the wood.",
        {"Nc": ("Number of atoms as the mass divided by the mass of one atom, N = m/M", "The charcoal is pure carbon, so the number of its atoms is its mass divided by the mass of one atom."),
         "N0": ("Proportion of radiocarbon in living wood, N_0 = r_0 N_C times a millionth of a millionth", "The wood had the proportion of living wood when it was cut, so the radiocarbon atoms were this number of parts per million million."),
         "lam": ("Decay constant from the half-life, lambda = ln 2/T", "The decay of the radiocarbon is exponential with this constant."),
         "A": ("Activity of the decayed sample, A = lambda N_0 exp(-lambda t)", "The number of radiocarbon atoms falls as exp(-lambda t) over the age, and the activity is lambda times the number that is left.")},
        "A few grams of living carbon have an activity of the order of a becquerel, so about 6 Bq for 25 g, and the old charcoal has fallen to about 0.37 of "
        "this over 8200 years, which is 1.4 half-lives."),
    "S355": _plan(
        "S355",
        "The energy released is the energy equivalent of the mass lost in the reaction, and each reaction uses two deuterium atoms. Find the mass lost, the "
        "energy of one reaction, the number of deuterium atoms, and then the total energy.",
        {"dm": ("Mass lost in the reaction, 2 m_D minus m_He3 minus m_n", "Two deuterium atoms become a helium-3 atom and a neutron; the electrons balance when atomic masses are used."),
         "Q": ("Mass-energy equivalence, Q = dm c^2 = dm times the energy equivalent of one atomic mass unit", "The energy released by a reaction is the energy equivalent of the mass that disappears."),
         "N": ("Number of atoms as the mass of the gas divided by the mass of one atom, N = M/(m_D u)", "The gas is all deuterium, so the number of atoms is its mass over the mass of one atom."),
         "E": ("Total energy as the number of reactions, N/2, times the energy of one reaction", "Each reaction consumes two deuterium atoms, so half of the atoms give the number of reactions.")},
        "The energy per reaction is about 3.27 MeV, and the energy per gram of deuterium is of the order of 1e11 J, millions of times that of the combustion of a "
        "chemical fuel."),
    "S356": _plan(
        "S356",
        "The heat of the run divided by the heat of one fission gives the number of fissions, and that number of uranium atoms has a mass. Find the heat of the run, "
        "the number of fissions, and then the mass.",
        {"Eday": ("Heat as power times time, E = P t", "The reactor runs at a constant thermal power, so the heat produced is the power times the length of the run."),
         "N": ("Number of fissions as the heat of the run divided by the heat of one fission, N = E/E_f", "Every unit of the heat comes from fissions that each release the stated heat."),
         "mass": ("Mass of N atoms, m = N m_A u", "Each nucleus that fissions is a uranium-235 atom of the stated mass.")},
        "A reactor of about a megawatt consumes about a gram of uranium-235 per day, as a rough rule, and the result of about half a gram for 500 kW agrees with it."),
    "S357": _plan(
        "S357",
        "The energy that the reaction can give to the products in the centre-of-mass frame is the kinetic energy that the alpha particle and the nucleus have in that "
        "frame plus the energy released. Find the energy released from the masses, the fraction that goes to the motion of the centre of mass, the energy in the centre-of-mass "
        "frame, and then the energy of the products.",
        {"Q": ("Mass-energy equivalence, Q = (m_a + m_N - m_O - m_p) times the energy equivalent of one atomic mass unit", "The electrons balance when atomic masses are used, and the energy released is the energy equivalent of the mass lost (a negative value means energy is absorbed)."),
         "f": ("Share of the kinetic energy of the beam that belongs to the centre of mass, m_a/(m_a + m_N)", "Momentum is conserved, so the centre of mass moves with the speed that the total momentum of the alpha particle divides among the two masses."),
         "Ecm": ("Kinetic energy in the centre-of-mass frame, E_cm = E (1 - f) = E m_N/(m_a + m_N)", "Only the motion relative to the centre of mass can be used by the reaction; the motion of the centre of mass is carried on by the products."),
         "Ep": ("Conservation of energy in the centre-of-mass frame, E_products = E_cm + Q", "The energy of the products in this frame is the energy of the incoming particles in it plus the energy released by the reaction.")},
        "The energy of the products is positive when the beam energy is above the threshold, about 1.5 MeV, for which E_cm equals the energy absorbed, and it grows "
        "by the fraction 0.78 of any further beam energy."),
    "S358": _plan(
        "S358",
        "The photons are those of the K-alpha line, whose energy follows Moseley's law, and the foil absorbs them with a coefficient that depends on that energy. "
        "Find the photon energy, the coefficient, the optical depth of the foil, and then the transmitted fraction.",
        {"E": ("Moseley's law for the K-alpha line, E = (3/4) Ry (Z - 1)^2", "The line comes from a transition to the innermost shell, in which the other electron screens one unit of the charge of the nucleus."),
         "mu": ("Inverse-cube law of absorption, mu = mu_0 (E_0/E)^3", "The coefficient of aluminium for these photons is that at the reference energy scaled by the cube of the ratio of the energies."),
         "tau": ("Optical depth, tau = mu t", "The intensity of a narrow beam falls by the factor exp(-tau) in a foil of thickness t."),
         "T": ("Exponential attenuation, T = exp(-tau)", "The fraction of the photons that passes through is the transmitted intensity over the incident intensity.")},
        "The photon energy of a K-alpha line of molybdenum is about 17 keV, higher than the 8 keV of the reference, so the coefficient is smaller by about "
        "a factor of ten and a foil half a millimetre thick passes about a half of the photons."),
    "S359": _plan(
        "S359",
        "Each half-value layer halves the intensity, so the beam is reduced by the factor two to the power of the total number of half-value layers. Find the "
        "number of half-value layers in the steel and in the concrete, and then the fraction.",
        {"n1": ("Number of half-value layers, n = x/h", "The thickness of the steel in units of its half-value layer is the number of times the intensity is halved in it."),
         "n2": ("Number of half-value layers, n = x/h", "The same count for the concrete."),
         "F": ("Halving in each half-value layer, F = 2^-(n_1 + n_2)", "The transmissions of the two layers multiply, and each half-value layer contributes a factor one half.")},
        "The fraction is much smaller than one, as required of a shield, and a plate that is thicker by one half-value layer halves it again."),
    "S360": _plan(
        "S360",
        "The tracer is lost by decay and by being carried out of the tank, and both losses are proportional to the activity. Find the decay constant, the rate at which "
        "the flow removes the water, the total rate, and then the activity at the time of the measurement.",
        {"lp": ("Decay constant from the half-life, lambda = ln 2/T", "The tracer decays exponentially with this constant."),
         "lf": ("Flushing rate of a perfectly mixed tank, Q/V", "The water that leaves carries the tracer at the concentration in the tank, so the fraction of the tracer removed per unit time is the flow rate over the volume."),
         "le": ("Sum of the two loss rates, lambda_total = lambda + Q/V", "The two processes act independently on the same atoms, so their rates of loss of activity add."),
         "A": ("Exponential decay with the total rate, A = A_0 exp(-lambda_total t)", "A single first-order equation dA/dt = -lambda_total A governs the activity of the tank.")},
        "The activity at the measurement is lower than that from decay alone, because the flow adds its own loss, and with the flow switched off it reduces to the "
        "simple radioactive decay."),
}
