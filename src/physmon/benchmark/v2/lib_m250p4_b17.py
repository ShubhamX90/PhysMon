"""M500 phase 4, batch b17: ten new DECOY-v2 structures S561 to S570 in nuclear physics (the dose that a phantom absorbs from a sealed beta source, the fraction of a gamma beam that crosses a tilted lead sheet, the positrons counted from a copper-64 sample, the heat that neutron capture in lithium-6 produces in a slab, the neutron power that reaches the window of a deuterium-tritium neutron generator, the dose at depth in a water tank from a narrow gamma beam, the zirconium-92 that a strontium-92 sample has produced through its two-step chain, the time allowed beside a lead pot that holds a cobalt-60 source, the time allowed at a bench near a cobalt-60 check source, and the energy of a fission neutron scattered by a deuteron), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b16.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the energy deposited from the equation of the constant source integrated in time; the path of the beam through the sheet from the geometry of the tilted plane; the decays of the sample from the decay equation integrated in time; the captures from the attenuation equation of the beam integrated through the slab and the reaction energy from the atomic masses; the neutron energy from the momentum and energy balance of the two products solved for the momentum by root finding; the dose at depth from the attenuation equation integrated through the water; the chain from the matrix exponential of the three-state rate matrix; the time allowed from the attenuation equation integrated through the lead and the dose accumulated until the limit is met; the scattered energy from the centre-of-mass angle that gives the stated laboratory angle, found by root finding), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the source, its activity and whether it stays constant, the fraction of the energy that is absorbed, the attenuation law with its coefficient and the absence of build-up, the atomic masses with the values used, the energy equivalent of one atomic mass unit, the energy of one MeV in joules, the half-lives, the branching fraction and the final stable nuclide) is stated in the problem text.

Nuclear physics is the topic: decay chains, binding energy and reaction energies, fission and fusion energetics, dosimetry and shielding. The batch avoids the programs of S242 (equal count rates of two isotopes), S243 (closest approach of an alpha particle), S246 and S359 (lead and layered shields behind a wall), S257 and S258 (daughter activity of a generator, cobalt source activity), S351 (radon in radium), S352 (photon rate behind a sheet with inverse-square distance), S354 and S84 (radiocarbon), S355 (deuterium fusion energy of a mass), S356 (uranium burned in a reactor), S357 (products of an alpha reaction), S360 (a flushed tracer), S83 and S85 (binding energy per nucleon and alpha decay) and the earlier quantum structures of b15 and b16.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S561, S562, S569 introductory (two relations); S563, S566, S570 intermediate (three relations); S564, S565, S567, S568 upper-university (four or more relations).
Relations (computed nodes): S561 2, S562 2, S563 3, S564 5, S565 4, S566 3, S567 4, S568 4, S569 2, S570 3.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    mass, amount = dm.UNITS["kg"].dim, dm.UNITS["mol"].dim
    dose = energy / mass  # J/kg
    extra = (("million", dm.DIMLESS, 1e6),
             ("billion", dm.DIMLESS, 1e9),
             ("MBq", time ** -1, 1e6),
             ("kBq", time ** -1, 1e3),
             ("μGy", dose, 1e-6),
             ("mGy", dose, 1e-3),
             ("μSv", dose, 1e-6),
             ("μSv/h", dose / time, 1e-6 / 3600.0),
             ("μSv*m^2/(h*MBq)", dose * length ** 2, 1e-6 / (3600.0 * 1e6)),
             ("1/cm", length ** -1, 1e2),
             ("1/mol", amount ** -1, 1.0),
             ("nW", dm.UNITS["W"].dim, 1e-9),
             ("1/(cm^2*s)", length ** -2 / time, 1e4),
             ("J/m^2", energy / length ** 2, 1.0),
             ("cm^2/g", length ** 2 / mass, 0.1))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

MEV_J = 1.602e-13  # joules per MeV, the value stated in every text that uses it
LN2 = math.log(2.0)


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_phantom_dose(activity, t, fraction, e_beta, mev, mass):
    # The energy absorbed by the phantom from the constant source, dE/dt = A f E_beta (MeV in joules), integrated over the exposure; the dose is that energy divided by the mass.
    power = activity * fraction * e_beta * mev
    sol = solve_ivp(lambda _t, y: (power,), (0.0, t), (0.0,), rtol=1e-12, atol=1e-30, method="DOP853")
    return float(sol.y[0, -1] / mass)


def _solve_tilted_sheet(thickness, angle, mu):
    # The beam runs along the direction (sin a, cos a) from the normal of the sheet; it enters the plane z = 0 and leaves the plane z = d, so the length of path is the parameter s at which the z coordinate s cos a reaches d.
    # The intensity obeys dI/ds = -mu I along that length; the fraction that crosses without interaction is the intensity at the exit.
    path = thickness / math.cos(angle)
    sol = solve_ivp(lambda _s, y: (-mu * y[0],), (0.0, path), (1.0,), rtol=1e-12, atol=1e-18, method="DOP853")
    return float(sol.y[0, -1])


def _solve_cu64_positrons(activity, half_life, branching, t):
    # The decay equation dN/dt = -lambda N from N0 = A0/lambda, integrated over the counting time; the positrons registered are the branching fraction of the nuclei that have decayed.
    lam = LN2 / half_life
    n0 = activity / lam
    sol = solve_ivp(lambda _t, y: (-lam * y[0],), (0.0, t), (n0,), rtol=1e-12, atol=1e-6, method="DOP853")
    return float(branching * (n0 - sol.y[0, -1]))


def _solve_li6_slab_heat(rate, thickness, fraction, rho, molar, avogadro, sigma, barn, m_li, m_n, m_t, m_he, ue, mev):
    # The number density of lithium-6 nuclei and the macroscopic cross-section; the beam intensity obeys dI/dz = -Sigma I through the slab and the captured neutrons are the intensity lost; the heat is the captures times the energy
    # equivalent of the mass lost in one reaction.
    big_sigma = fraction * rho * avogadro / molar * sigma * barn
    sol = solve_ivp(lambda _z, y: (-big_sigma * y[0],), (0.0, thickness), (1.0,), rtol=1e-12, atol=1e-18, method="DOP853")
    captured = rate * (1.0 - float(sol.y[0, -1]))
    q_value = (m_li + m_n - m_t - m_he) * ue * mev
    return float(captured * q_value)


def _solve_dt_window_power(yield_rate, area, distance, m_d, m_t, m_he, m_n, ue, mev):
    # The energy released from the masses; the products leave with equal and opposite momenta p, and p is found by root finding from p^2/(2 m_n) + p^2/(2 m_He) = Q (masses in atomic mass units, energies in joules, p in the matching units);
    # the neutron energy is p^2/(2 m_n); the neutrons are spread over the sphere of radius r, so the share through the window of area A is A/(4 pi r^2).
    q_value = (m_d + m_t - m_he - m_n) * ue * mev
    momentum = brentq(lambda p: p * p / (2.0 * m_n) + p * p / (2.0 * m_he) - q_value, 0.0, 1e3 * math.sqrt(q_value * m_n), xtol=1e-30, rtol=1e-14)
    e_neutron = momentum ** 2 / (2.0 * m_n)
    return float(yield_rate * e_neutron * area / (4.0 * math.pi * distance ** 2))


def _solve_water_depth_dose(flux, t, e_gamma, mev, mu_en, mu, depth):
    # The energy fluence of the beam over the exposure, the intensity left after the depth of water from dI/dz = -mu I integrated, and the dose as fluence times the mass energy-absorption coefficient times the fraction left.
    fluence = flux * t * e_gamma * mev
    sol = solve_ivp(lambda _z, y: (-mu * y[0],), (0.0, depth), (1.0,), rtol=1e-12, atol=1e-18, method="DOP853")
    return float(fluence * mu_en * float(sol.y[0, -1]))


def _solve_sr92_zr92(activity, half_1, half_2, t):
    # The three numbers of atoms N1 (strontium-92), N2 (yttrium-92) and N3 (zirconium-92) obey dN/dt = M N with the rate matrix M; the state at time t is expm(M t) applied to (A0/lambda1, 0, 0), and N3 is read.
    l1, l2 = LN2 / half_1, LN2 / half_2
    rate = np.array([[-l1, 0.0, 0.0], [l1, -l2, 0.0], [0.0, l2, 0.0]])
    state = expm(rate * t) @ np.array([activity / l1, 0.0, 0.0])
    return float(state[2])


def _solve_lead_pot_time(constant, activity, distance, thickness, mu, limit):
    # The unattenuated dose-equivalent rate at the distance from the inverse square law; the attenuation through the lead wall from dI/dr = -mu I integrated across the wall; then the dose is accumulated in time until it reaches the limit.
    sol = solve_ivp(lambda _r, y: (-mu * y[0],), (0.0, thickness), (1.0,), rtol=1e-12, atol=1e-18, method="DOP853")
    rate = constant * activity / distance ** 2 * float(sol.y[0, -1])
    horizon = 4.0 * limit / rate

    def reached(_t, y):
        return y[0] - limit

    reached.terminal = True
    reached.direction = 1.0
    run = solve_ivp(lambda _t, y: (rate,), (0.0, horizon), (0.0,), events=reached, rtol=1e-12, atol=1e-30, method="DOP853")
    return float(run.t_events[0][0])


def _solve_check_source_time(constant, activity, distance, limit):
    # The dose-equivalent rate at the distance from the inverse square law, and the dose accumulated in time until it reaches the limit.
    rate = constant * activity / distance ** 2
    horizon = 4.0 * limit / rate

    def reached(_t, y):
        return y[0] - limit

    reached.terminal = True
    reached.direction = 1.0
    run = solve_ivp(lambda _t, y: (rate,), (0.0, horizon), (0.0,), events=reached, rtol=1e-12, atol=1e-30, method="DOP853")
    return float(run.t_events[0][0])


def _solve_neutron_scatter(e0, mass_ratio, angle):
    # Elastic scattering of a neutron (mass 1) from a nucleus at rest (mass A): in the centre-of-mass frame the neutron turns through phi, and the laboratory angle follows from tan(theta) = sin(phi)/(cos(phi) + 1/A); phi is found by root finding for the
    # stated laboratory angle, and the energy after the collision is E0 (1 + A^2 + 2 A cos(phi))/(A + 1)^2.
    phi = brentq(lambda p: math.atan2(math.sin(p), math.cos(p) + 1.0 / mass_ratio) - angle, 1e-9, math.pi - 1e-9, xtol=1e-14, rtol=1e-14)
    return float(e0 * (1.0 + mass_ratio ** 2 + 2.0 * mass_ratio * math.cos(phi)) / (mass_ratio + 1.0) ** 2)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s561_phantom_dose_from_beta_source() -> Structure:
    return Structure(
        "S561", "Absorbed dose in a tissue-equivalent phantom that has stood in front of a sealed beta source", "nuclear physics",
        "sealed_beta_source_constant_activity_absorbed_energy_over_phantom_mass_exposure_time_prolonged",
        (_in("A", "activity", "MBq", "activity of the sealed source throughout today's session", 1.0, (0.5, 3.0)),
         _in("t", "time", "min", "length of the exposure of the phantom that is planned when today's session begins", 10.0, (5.0, 35.0)),
         _in("f", "ratio", "1", "fraction of the energy of the emitted beta particles that the phantom absorbs", 0.30, (0.1, 0.5)),
         _in("Eb", "ratio", "1", "mean energy of a beta particle as a number of MeV", 0.20, (0.1, 0.6)),
         _in("MEV", "energy", "J", "energy of one MeV in joules, a stated constant", 1.602e-13, (1.6e-13, 1.61e-13), provenance="assumed"),
         _in("m", "mass", "g", "mass of the phantom", 80.0, (50.0, 150.0)),
         _co("Eabs", "energy", "μJ", "energy that the phantom has absorbed from the source", "A*t*f*Eb*MEV"),
         _co("D", "dose", "μGy", "absorbed dose that the phantom has received from the source", "Eabs/m")),
        "D",
        (Assumption("A-source", "The source emits one beta particle of the mean energy in every decay, equally in all directions, and its activity is constant over the whole exposure (its half-life is many years); the phantom absorbs the stated fraction of the emitted energy, "
                                "the rest escaping, and no other source and no radiation of the room give the phantom any energy; the phantom has no absorbed energy when the exposure starts, the exposure has not started when today's session begins, and the phantom stays in front of the source for the whole of the planned length, so that a longer plan adds its time to the exposure.", "boundary_condition", ("A", "f", "Eb", "t")),
         Assumption("A-dose", "The absorbed dose is the energy absorbed divided by the mass of the phantom, one gray being one joule per kilogram, and the energy of one MeV is the stated value.", "modelling", ("MEV", "m"))),
        _spec("A sealed source gives off one beta particle in every decay, equally in all directions, each with a mean energy of {Eb} MeV, and its activity stays at {A} MBq throughout today's session, its half-life being many years. A tissue-equivalent phantom of mass {m} g is to be put in front of the source, "
              "and while it is there it absorbs a fraction {f} of all the energy that the source emits, the rest escaping; one MeV is {MEV} J. The phantom takes no energy from any other source or from the room, and it has absorbed no energy when its exposure to this source starts. When today's session begins the exposure has not started, "
              "and it is planned to last {t} min, the phantom staying in front of the source throughout it and the dose being read when it ends.",
              "What absorbed dose does the phantom receive over the whole exposure to the source, counting the exposure as it stands while it lasts?",
              "absorbed dose received by the phantom", "μGy",
              "A separate phantom B in another room has absorbed {v} {u}, but it is unrelated to this source.",
              "A reference phantom B has absorbed {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the exposure.", "W", equivalent="mGy", formats={"MEV": ".4g", "A": ".3g", "f": ".3g", "Eb": ".3g"}),
        ("t", 1.3), _solve_phantom_dose, 6,
        "the energy absorbed from the constant source integrated in time over the exposure, divided by the mass of the phantom, instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"A": 1.0, "t": 10.0, "f": 0.30, "Eb": 0.20, "MEV": 1.602e-13, "m": 80.0},
                   {"A": 1.5, "t": 8.0, "f": 0.25, "Eb": 0.18, "MEV": 1.602e-13, "m": 100.0},
                   {"A": 0.8, "t": 12.0, "f": 0.35, "Eb": 0.22, "MEV": 1.602e-13, "m": 60.0},
                   {"A": 2.0, "t": 15.0, "f": 0.20, "Eb": 0.25, "MEV": 1.602e-13, "m": 120.0}))


def s562_tilted_lead_sheet_transmission() -> Structure:
    return Structure(
        "S562", "Fraction of a narrow gamma beam that crosses a tilted lead sheet without interacting", "nuclear physics",
        "narrow_beam_exponential_attenuation_through_tilted_slab_path_length_thickness_over_cosine_sheet_thickened",
        (_in("d", "length", "mm", "thickness of the lead sheet, measured perpendicular to its faces, when today's session begins", 8.0, (4.0, 25.0)),
         _in("th", "angle", "deg", "angle between the normal to the faces of the sheet and the beam", 40.0, (20.0, 60.0)),
         _in("mu", "attenuation_coefficient", "1/cm", "linear attenuation coefficient of the lead for the photons of the beam", 1.20, (0.8, 1.6)),
         _co("l", "length", "mm", "length of the path of a photon through the lead", "d/cos(th)"),
         _co("T", "probability", "1", "fraction of the photons that cross the lead without any interaction", "exp(-mu*l)")),
        "T",
        (Assumption("A-beam", "The beam is narrow and parallel and the photons that cross the sheet without interacting continue in their straight line; a photon that interacts in the lead does not reach the detector, and no scattered photon is counted, so that the fraction "
                              "that crosses without interacting is exp(-mu l) with the length l of the path in the lead; the lead is uniform, with parallel faces.", "modelling", ("mu", "th")),
         Assumption("A-layer", "A further layer of the same lead laid on the sheet in perfect contact, with parallel faces and tilted with it, adds its thickness to the thickness of the sheet and leaves the angle of tilt unchanged.", "boundary_condition", ("d", "th"))),
        _spec("A narrow parallel beam of gamma rays from a caesium source passes through a flat lead sheet that has uniform thickness and parallel faces, on its way to a detector. The sheet is tilted so that the normal to its faces makes an angle of {th} degrees with the beam, and a photon that "
              "crosses the sheet without interacting goes on in its straight line. The lead attenuates the narrow beam exponentially, with a linear attenuation coefficient of {mu} per cm along the path of the photon, and no photon that has interacted in the lead reaches the detector. "
              "When today's session begins the sheet is {d} mm thick, measured perpendicular to its faces.",
              "What fraction of the photons of the beam crosses the lead without interacting, counting the lead as it stands when the beam is measured?",
              "fraction of the photons that cross the lead without interacting", "1",
              "A separate beam B in another room has a fraction {v} of its photons crossing its screen, but it is unrelated to this lead.",
              "A reference beam B has a fraction {v} of its photons crossing its screen.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the attenuation.", "W", equivalent="1", formats={"d": ".3g", "th": ".3g", "mu": ".3g"}),
        ("d", 1.3), _solve_tilted_sheet, 3,
        "the length of the path through the tilted plane from the geometry, and the attenuation equation dI/ds = -mu I integrated numerically along it, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"d": 8.0, "th": 40.0, "mu": 1.20},
                   {"d": 6.0, "th": 30.0, "mu": 1.10},
                   {"d": 10.0, "th": 50.0, "mu": 1.00},
                   {"d": 5.0, "th": 35.0, "mu": 1.40}))


def s563_copper64_positron_count() -> Structure:
    return Structure(
        "S563", "Number of positrons registered by a counter from a copper-64 sample during a counting period", "nuclear physics",
        "decay_with_branching_fraction_positrons_counted_from_activity_half_life_counting_time_extended",
        (_in("A0", "activity", "kBq", "activity of the sample at the moment when counting begins", 150.0, (80.0, 300.0)),
         _in("T", "time", "h", "half-life of copper-64", 12.70, (12.6, 12.8), provenance="assumed"),
         _in("b", "ratio", "1", "fraction of the decays of copper-64 that emit a positron", 0.175, (0.15, 0.2), provenance="assumed"),
         _in("t", "time", "min", "length of the counting that is planned when today's session begins", 90.0, (45.0, 200.0)),
         _co("lam", "rate", "1/s", "decay constant of copper-64", "log(2)/T"),
         _co("ND", "count", "1", "number of copper-64 nuclei that have decayed since counting began", "A0/lam*(1 - exp(-lam*t))"),
         _co("Np", "count", "million", "number of positrons emitted since counting began", "b*ND")),
        "Np",
        (Assumption("A-sample", "The sample holds only copper-64, which decays with the stated half-life and is neither added to nor removed in any other way during the counting; the counter registers every positron that the sample emits and nothing else, and it counts without a break "
                                "from the moment when the activity has the stated value; the counting has not started when today's session begins, and it goes on for the length that is planned, so that a longer plan adds its time to the counting.", "boundary_condition", ("A0", "T", "t")),
         Assumption("A-branch", "A fraction b of the decays emits one positron and no other decay emits any; the activity A0 is the rate of decays (of all kinds) at the start of counting.", "modelling", ("b", "A0"))),
        _spec("A sample of copper-sixty-four has an activity of {A0} kBq at the moment when the counting begins, and it contains no other radioactive nuclide; the half-life of copper-sixty-four is {T} h, and the nuclei are neither added nor removed in any other way. A fraction {b} of the decays emits one positron, "
              "and no other decay emits one. A counter registers every positron that the sample emits, and registers nothing else, and it counts without a break from the moment when the activity has that value. When today's session begins the counting has not started, and it is planned to last {t} min.",
              "How many positrons does the counter register in all over the counting, counting the length of the counting as it stands while the counting lasts?",
              "number of positrons registered by the counter", "million",
              "A separate counter B in another laboratory has registered {v} {u} of positrons, but it is unrelated to this sample.",
              "A reference counter B has registered {v} {u} of positrons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the counting.", "W", equivalent="billion", formats={"A0": ".4g", "T": ".4g", "b": ".3g", "t": ".4g"}),
        ("t", 1.3), _solve_cu64_positrons, 4,
        "the decay equation integrated numerically over the counting time from the starting number A0/lambda, the positrons being the branching fraction of the nuclei that have decayed, instead of the closed exponential",
        solver_rel_tol=1e-8,
        instances=({"A0": 150.0, "T": 12.70, "b": 0.175, "t": 90.0},
                   {"A0": 100.0, "T": 12.70, "b": 0.175, "t": 120.0},
                   {"A0": 250.0, "T": 12.70, "b": 0.18, "t": 60.0},
                   {"A0": 180.0, "T": 12.7, "b": 0.17, "t": 150.0}))


def s564_lithium6_slab_capture_heat() -> Structure:
    return Structure(
        "S564", "Heat produced in a slab of natural lithium by the capture of neutrons of a thermal beam", "nuclear physics",
        "lithium6_neutron_capture_tritium_alpha_q_value_from_atomic_masses_exponential_absorption_in_slab_thickened",
        (_in("Rn", "rate", "1/s", "number of neutrons per second in the beam, all of which fall on the slab", 5.0e9, (1.0e9, 2.0e10)),
         _in("x", "length", "mm", "thickness of the slab when today's session begins", 2.0, (1.0, 12.0)),
         _in("w", "ratio", "1", "fraction of the lithium atoms that are lithium-6", 0.076, (0.07, 0.08), provenance="assumed"),
         _in("rho", "density", "g/cm^3", "density of the lithium metal", 0.534, (0.5, 0.56), provenance="assumed"),
         _in("M", "molar_mass", "g/mol", "molar mass of natural lithium", 6.94, (6.9, 7.0), provenance="assumed"),
         _in("NA", "amount_constant", "1/mol", "the Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _in("sg", "ratio", "1", "capture cross-section of a lithium-6 nucleus for the neutrons of the beam as a number of barns", 940.0, (900.0, 980.0), provenance="assumed"),
         _in("ba", "area", "m^2", "area of one barn, a stated constant", 1.0e-28, (0.9e-28, 1.1e-28), provenance="assumed"),
         _in("mLi", "ratio", "1", "mass of a neutral lithium-6 atom as a number of atomic mass units", 6.015123, (6.0151, 6.0152), provenance="assumed"),
         _in("mn", "ratio", "1", "mass of a neutron as a number of atomic mass units", 1.008665, (1.00866, 1.00867), provenance="assumed"),
         _in("mT", "ratio", "1", "mass of a neutral tritium atom as a number of atomic mass units", 3.016049, (3.01604, 3.01605), provenance="assumed"),
         _in("mHe", "ratio", "1", "mass of a neutral helium-4 atom as a number of atomic mass units", 4.002603, (4.0026, 4.00261), provenance="assumed"),
         _in("uE", "ratio", "1", "energy equivalent of one atomic mass unit as a number of MeV, a stated constant", 931.49, (931.0, 932.0), provenance="assumed"),
         _in("MEV", "energy", "J", "energy of one MeV in joules, a stated constant", 1.602e-13, (1.6e-13, 1.61e-13), provenance="assumed"),
         _co("Sg", "attenuation_coefficient", "1/cm", "macroscopic capture cross-section of the lithium for the neutrons of the beam", "w*rho*NA*sg*ba/M"),
         _co("fr", "probability", "1", "fraction of the neutrons of the beam that the slab captures", "1 - exp(-Sg*x)"),
         _co("dm", "ratio", "1", "mass lost in one capture as a number of atomic mass units", "mLi + mn - mT - mHe"),
         _co("Q", "energy", "MeV", "energy released in one capture", "dm*uE*MEV"),
         _co("P", "power", "mW", "rate at which heat is produced in the slab by the captures", "Rn*fr*Q")),
        "P",
        (Assumption("A-capture", "Only lithium-6 absorbs the neutrons, with the stated cross-section, and every capture gives a tritium nucleus and an alpha particle and no neutron; scattering in the slab is negligible, so that the beam, which is parallel and falls at right angles on the whole "
                                 "of one face, is weakened exponentially with the macroscopic cross-section; the neutrons are thermal and their kinetic energy is negligible beside the energy released.", "modelling", ("sg", "w", "rho", "M", "NA", "ba")),
         Assumption("A-heat", "The energy released in a capture is the energy equivalent of the mass lost, taken from the masses of the neutral atoms, the electrons balancing (three on the lithium-6 atom against one on tritium and two on helium-4), and all of it appears as heat in the slab; a further layer of the "
                              "same lithium laid on the slab in perfect contact, square to the beam, adds its thickness to the slab.", "boundary_condition", ("mLi", "mn", "mT", "mHe", "uE", "MEV", "x"))),
        _spec("A parallel beam of {Rn} thermal neutrons per second falls at right angles on one face of a flat slab of natural lithium metal and covers the whole of that face, so that all the neutrons of the beam reach the slab. The metal has a density of {rho} g/cm³ and a molar mass of {M} g/mol, the Avogadro "
              "constant is {NA} per mole, and a fraction {w} of its atoms are lithium-six, the rest not absorbing neutrons at all. A lithium-six nucleus captures a neutron with a cross-section of {sg} barns, one barn being {ba} m²; every capture turns the lithium-six nucleus into a nucleus of tritium and an alpha particle, "
              "and scattering of the neutrons in the slab is negligible, so that the beam is weakened exponentially with the macroscopic cross-section. The masses of the neutral atoms are {mLi} u for lithium-six, {mT} u for tritium and {mHe} u for helium-four, and the mass of the neutron is {mn} u, the electrons balancing; "
              "one atomic mass unit is equivalent to {uE} MeV and one MeV is {MEV} J. The kinetic energy of a thermal neutron is negligible, the energy released in a capture is the energy equivalent of the mass lost, and all of it appears as heat in the slab. When today's session begins the slab is {x} mm thick.",
              "At what rate is heat produced in the slab by the captures, counting the slab as it stands when the beam is measured?",
              "rate at which heat is produced in the slab", "mW",
              "A separate slab B in another beam produces heat at {v} {u}, but it is unrelated to this lithium.",
              "A reference slab B produces heat at {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the capture.", "Hz", equivalent="W",
              formats={"Rn": ".3g", "rho": ".3g", "M": ".3g", "NA": ".4g", "w": ".3g", "sg": ".4g", "ba": ".3g", "mLi": ".6f", "mT": ".6f", "mHe": ".6f", "mn": ".6f", "uE": ".5g", "MEV": ".4g", "x": ".3g"}),
        ("x", 1.3), _solve_li6_slab_heat, 14,
        "the attenuation equation dI/dz = -Sigma I integrated numerically through the slab, the neutrons captured being the intensity lost, times the reaction energy from the atomic masses, instead of the closed exponential",
        solver_rel_tol=1e-8,
        instances=({"Rn": 5.0e9, "x": 2.0, "w": 0.076, "rho": 0.534, "M": 6.94, "NA": 6.022e23, "sg": 940.0, "ba": 1.0e-28, "mLi": 6.015123, "mn": 1.008665, "mT": 3.016049, "mHe": 4.002603, "uE": 931.49, "MEV": 1.602e-13},
                   {"Rn": 3.0e9, "x": 1.5, "w": 0.076, "rho": 0.534, "M": 6.94, "NA": 6.022e23, "sg": 940.0, "ba": 1.0e-28, "mLi": 6.015123, "mn": 1.008665, "mT": 3.016049, "mHe": 4.002603, "uE": 931.49, "MEV": 1.602e-13},
                   {"Rn": 8.0e9, "x": 3.0, "w": 0.075, "rho": 0.534, "M": 6.94, "NA": 6.022e23, "sg": 940.0, "ba": 1.0e-28, "mLi": 6.015123, "mn": 1.008665, "mT": 3.016049, "mHe": 4.002603, "uE": 931.49, "MEV": 1.602e-13},
                   {"Rn": 1.2e10, "x": 1.2, "w": 0.077, "rho": 0.53, "M": 6.94, "NA": 6.022e23, "sg": 940.0, "ba": 1.0e-28, "mLi": 6.015123, "mn": 1.008665, "mT": 3.016049, "mHe": 4.002603, "uE": 931.5, "MEV": 1.602e-13}))


def s565_dt_neutron_generator_window_power() -> Structure:
    return Structure(
        "S565", "Kinetic-energy power that the neutrons of a deuterium-tritium generator deliver to a detector window", "nuclear physics",
        "deuterium_tritium_fusion_q_value_from_atomic_masses_momentum_sharing_neutron_energy_isotropic_flux_through_window_moved_back",
        (_in("Y", "rate", "1/s", "number of neutrons that the generator emits per second", 2.0e8, (5.0e7, 5.0e8)),
         _in("A", "area", "cm^2", "area of the detector window", 12.0, (6.0, 20.0)),
         _in("r", "length", "cm", "distance from the target to the window when today's session begins", 60.0, (30.0, 160.0)),
         _in("mD", "ratio", "1", "mass of a neutral deuterium atom as a number of atomic mass units", 2.014102, (2.0141, 2.0142), provenance="assumed"),
         _in("mT", "ratio", "1", "mass of a neutral tritium atom as a number of atomic mass units", 3.016049, (3.01604, 3.01605), provenance="assumed"),
         _in("mHe", "ratio", "1", "mass of a neutral helium-4 atom as a number of atomic mass units", 4.002603, (4.0026, 4.00261), provenance="assumed"),
         _in("mn", "ratio", "1", "mass of a neutron as a number of atomic mass units", 1.008665, (1.00866, 1.00867), provenance="assumed"),
         _in("uE", "ratio", "1", "energy equivalent of one atomic mass unit as a number of MeV, a stated constant", 931.49, (931.0, 932.0), provenance="assumed"),
         _in("MEV", "energy", "J", "energy of one MeV in joules, a stated constant", 1.602e-13, (1.6e-13, 1.61e-13), provenance="assumed"),
         _co("dm", "ratio", "1", "mass lost in one fusion as a number of atomic mass units", "mD + mT - mHe - mn"),
         _co("Q", "energy", "MeV", "energy released in one fusion", "dm*uE*MEV"),
         _co("En", "energy", "MeV", "kinetic energy of the neutron from one fusion", "Q*mHe/(mHe + mn)"),
         _co("P", "power", "nW", "kinetic-energy power that the neutrons deliver through the window", "Y*En*A/(4*pi*r**2)")),
        "P",
        (Assumption("A-fusion", "Each neutron comes from one fusion of a deuterium and a tritium nucleus into a helium-4 nucleus and a neutron; the energy released is the energy equivalent of the mass lost from the masses of the neutral atoms (the electrons balancing), the nuclei that fuse "
                                "have negligible kinetic energy, and the neutron and the helium nucleus, which share the energy non-relativistically with equal and opposite momenta, divide it in inverse proportion to their masses, the mass of the helium nucleus being taken as that of the helium-4 atom.", "modelling", ("mD", "mT", "mHe", "mn", "uE", "MEV")),
         Assumption("A-window", "The target is a point that emits the neutrons equally in all directions; the window is small enough that every point of it is at the distance r from the target and the neutrons cross it at right angles, and no neutron is scattered or absorbed on the way, "
                                "so that the share of the neutrons through the window is A/(4 pi r^2); moving the window back along its line to the target adds the distance to r while the window keeps facing the target squarely.", "boundary_condition", ("Y", "A", "r"))),
        _spec("A neutron generator emits {Y} neutrons per second, equally in all directions, from a small target in which a deuterium nucleus fuses with a tritium nucleus to give a helium-four nucleus and a neutron. The masses of the neutral atoms are {mD} u for deuterium, {mT} u for tritium and {mHe} u for helium-four, and the mass of "
              "the neutron is {mn} u, the electrons balancing; one atomic mass unit is equivalent to {uE} MeV and one MeV is {MEV} J, and the energy released in a fusion is the energy equivalent of the mass lost. The nuclei that fuse have negligible kinetic energy, so the neutron and the helium nucleus fly apart "
              "with equal and opposite momenta and share the energy released in inverse proportion to their masses, the motion being non-relativistic and the mass of the helium nucleus being taken as that of the helium-four atom. A flat detector window of area {A} cm², small enough that every point of it is at the same distance from "
              "the target, faces the target squarely, and the neutrons are neither scattered nor absorbed on the way to it. When today's session begins the window is {r} cm from the target.",
              "What kinetic-energy power do the neutrons deliver through the window, counting the window where it is when the neutrons are measured?",
              "kinetic-energy power delivered through the window", "nW",
              "A separate generator B in another hall delivers {v} {u} through its window, but it is unrelated to this target.",
              "A reference generator B delivers {v} {u} through its window.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the fusion.", "Hz", equivalent="mW",
              formats={"Y": ".3g", "A": ".3g", "r": ".4g", "mD": ".6f", "mT": ".6f", "mHe": ".6f", "mn": ".6f", "uE": ".5g", "MEV": ".4g"}),
        ("r", 1.3), _solve_dt_window_power, 9,
        "the energy released from the atomic masses, the momentum of the products found by root finding from the energy balance with equal and opposite momenta, and the share of the neutrons through the window as the window area over the area of the sphere, instead of the closed inverse-mass ratio",
        solver_rel_tol=1e-8,
        instances=({"Y": 2.0e8, "A": 12.0, "r": 60.0, "mD": 2.014102, "mT": 3.016049, "mHe": 4.002603, "mn": 1.008665, "uE": 931.49, "MEV": 1.602e-13},
                   {"Y": 1.0e8, "A": 10.0, "r": 50.0, "mD": 2.014102, "mT": 3.016049, "mHe": 4.002603, "mn": 1.008665, "uE": 931.49, "MEV": 1.602e-13},
                   {"Y": 3.0e8, "A": 15.0, "r": 80.0, "mD": 2.014102, "mT": 3.016049, "mHe": 4.002603, "mn": 1.008665, "uE": 931.49, "MEV": 1.602e-13},
                   {"Y": 1.5e8, "A": 8.0, "r": 40.0, "mD": 2.014102, "mT": 3.016049, "mHe": 4.002603, "mn": 1.008665, "uE": 931.5, "MEV": 1.602e-13}))


def s566_water_tank_depth_dose() -> Structure:
    return Structure(
        "S566", "Absorbed dose at a point in a water tank under a narrow gamma beam that has crossed a depth of water", "nuclear physics",
        "narrow_gamma_beam_energy_fluence_energy_absorption_coefficient_exponential_attenuation_in_water_depth_topped_up",
        (_in("ph", "fluence_rate", "1/(cm^2*s)", "number of photons crossing each square centimetre at right angles to the beam per second at the surface of the water", 2.0e5, (5.0e4, 5.0e5)),
         _in("t", "time", "min", "length of the exposure", 10.0, (5.0, 30.0)),
         _in("Eg", "ratio", "1", "energy of a photon of the beam as a number of MeV", 0.662, (0.6, 0.7), provenance="assumed"),
         _in("MEV", "energy", "J", "energy of one MeV in joules, a stated constant", 1.602e-13, (1.6e-13, 1.61e-13), provenance="assumed"),
         _in("men", "mass_coefficient", "cm^2/g", "mass energy-absorption coefficient of water for these photons", 0.0326, (0.03, 0.035), provenance="assumed"),
         _in("mu", "attenuation_coefficient", "1/cm", "linear attenuation coefficient of water for the photons of the beam", 0.0862, (0.08, 0.09), provenance="assumed"),
         _in("x", "length", "cm", "depth of the water above the detector point when today's session begins", 5.0, (2.0, 16.0)),
         _co("Ps", "energy_fluence", "J/m^2", "energy fluence of the beam at the surface of the water over the exposure", "ph*t*Eg*MEV"),
         _co("Tr", "probability", "1", "fraction of the intensity of the beam that is left at the depth of the detector point", "exp(-mu*x)"),
         _co("D", "dose", "μGy", "absorbed dose at the detector point over the exposure", "Ps*men*Tr")),
        "D",
        (Assumption("A-beam", "The beam is narrow and parallel and enters the surface of the water at right angles; only photons that have not interacted reach the detector point, so that the intensity there is the exponential fraction of the surface intensity, and scattered photons are neglected "
                              "(no build-up); the number of photons per unit area per second is constant over the exposure.", "modelling", ("mu", "x", "ph", "t")),
         Assumption("A-dose", "The absorbed dose at the point is the energy fluence of the photons there times the mass energy-absorption coefficient, the energy transferred to the electrons being absorbed where it is transferred (charged-particle equilibrium); topping up the water with clean "
                              "water of the same kind adds its depth to the depth above the detector point, which stays where it is.", "boundary_condition", ("Eg", "MEV", "men", "x"))),
        _spec("A narrow parallel beam of gamma rays enters the free surface of the water in a tank at right angles, with {ph} photons per square centimetre per second crossing each square centimetre at right angles to the beam at the surface, and the exposure lasts {t} min at that constant rate. Each photon has an energy of {Eg} MeV, "
              "and one MeV is {MEV} J. A small detector point lies in the water on the line of the beam. The water attenuates the narrow beam exponentially, with a linear attenuation coefficient of {mu} per cm, and no scattered photon reaches the detector point; the mass energy-absorption coefficient of water for these photons is "
              "{men} cm² per gram, and the absorbed dose at the point is the energy fluence of the photons there times that coefficient, the energy passed to the electrons being absorbed where it is passed on (charged-particle equilibrium). When today's session begins the water stands {x} cm deep above the detector point.",
              "What absorbed dose does the detector point receive over the exposure, counting the water as it stands while the exposure lasts?",
              "absorbed dose at the detector point over the exposure", "μGy",
              "A separate point B in another tank receives {v} {u}, but it is unrelated to this water.",
              "A reference point B receives {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the absorption.", "W", equivalent="mGy",
              formats={"ph": ".3g", "t": ".3g", "Eg": ".3g", "MEV": ".4g", "men": ".3g", "mu": ".3g", "x": ".3g"}),
        ("x", 1.3), _solve_water_depth_dose, 7,
        "the energy fluence of the beam over the exposure, the intensity left after the depth of water from the attenuation equation integrated numerically, and the dose as fluence times the energy-absorption coefficient times the fraction left, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"ph": 2.0e5, "t": 10.0, "Eg": 0.662, "MEV": 1.602e-13, "men": 0.0326, "mu": 0.0862, "x": 5.0},
                   {"ph": 1.5e5, "t": 15.0, "Eg": 0.662, "MEV": 1.602e-13, "men": 0.0326, "mu": 0.0862, "x": 4.0},
                   {"ph": 3.0e5, "t": 8.0, "Eg": 0.662, "MEV": 1.602e-13, "men": 0.0326, "mu": 0.0862, "x": 6.0},
                   {"ph": 1.0e5, "t": 20.0, "Eg": 0.66, "MEV": 1.602e-13, "men": 0.033, "mu": 0.086, "x": 8.0}))


def s567_strontium92_chain_zirconium_atoms() -> Structure:
    return Structure(
        "S567", "Number of stable zirconium-92 atoms that a freshly separated strontium-92 sample has produced through its two-step decay chain", "nuclear physics",
        "three_member_bateman_chain_stable_end_product_count_from_parent_activity_two_half_lives_waiting_time_extended",
        (_in("A0", "activity", "MBq", "activity of the strontium-92 in the sample at the moment of its separation", 5.0, (2.0, 10.0)),
         _in("T1", "time", "h", "half-life of strontium-92", 2.611, (2.5, 2.7), provenance="assumed"),
         _in("T2", "time", "h", "half-life of yttrium-92", 3.54, (3.4, 3.7), provenance="assumed"),
         _in("t", "time", "min", "age of the sample, counted from the separation of the strontium, at which the atoms are planned to be counted when today's session begins", 240.0, (120.0, 400.0)),
         _co("l1", "rate", "1/s", "decay constant of strontium-92", "log(2)/T1"),
         _co("l2", "rate", "1/s", "decay constant of yttrium-92", "log(2)/T2"),
         _co("N0", "count", "1", "number of strontium-92 nuclei at the moment of separation", "A0/l1"),
         _co("N3", "count", "billion", "number of zirconium-92 atoms formed since the separation", "N0*(1 - (l2*exp(-l1*t) - l1*exp(-l2*t))/(l2 - l1))")),
        "N3",
        (Assumption("A-chain", "The sample held only strontium-92 at the moment of separation; strontium-92 decays to yttrium-92, which decays to zirconium-92, which is stable, every decay of each of the two unstable nuclides leading to the next member of the chain, and nothing is added to the sample "
                               "or removed from it in any other way, so that the three numbers obey the Bateman equations with the stated half-lives.", "boundary_condition", ("A0", "T1", "T2", "t")),
         Assumption("A-activity", "The activity of the strontium-92 is the number of its nuclei times its decay constant at the moment of separation, so that the number of nuclei then is the activity over the decay constant; the separation has not been made when today's session begins, and the atoms are counted at the planned age of the sample, the counting being short beside the half-lives, so that a later count, with the sample otherwise left as it is, adds the delay to the age at the count.", "modelling", ("A0", "t"))),
        _spec("A sample of strontium-ninety-two is to be separated chemically from all its decay products, and at that moment its activity will be {A0} MBq. Strontium-ninety-two, of half-life {T1} h, decays to yttrium-ninety-two, of half-life {T2} h, which decays to zirconium-ninety-two; every decay of each of the first two leads to the next, "
              "zirconium-ninety-two is stable, and no atom is added to the sample or removed from it in any other way. When today's session begins the separation has not been made, and the atoms are planned to be counted when the sample is {t} min old, counted from the separation, the counting being short beside the half-lives.",
              "How many atoms of zirconium-ninety-two have been formed in the sample by the time of the count, counting the age of the sample at the count as it stands when the count is made?",
              "number of zirconium-ninety-two atoms formed in the sample", "billion",
              "A separate sample B in another store has formed {v} {u} of atoms of its end product, but it is unrelated to this strontium.",
              "A reference sample B has formed {v} {u} of atoms of its end product.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="million", formats={"A0": ".3g", "T1": ".4g", "T2": ".3g", "t": ".4g"}),
        ("t", 1.3), _solve_sr92_zr92, 4,
        "the three coupled decay equations written as a rate matrix and solved by the matrix exponential from the starting number A0/lambda1, the zirconium being the third component, instead of the closed Bateman expression",
        solver_rel_tol=1e-8,
        instances=({"A0": 5.0, "T1": 2.611, "T2": 3.54, "t": 240.0},
                   {"A0": 3.0, "T1": 2.611, "T2": 3.54, "t": 180.0},
                   {"A0": 8.0, "T1": 2.611, "T2": 3.54, "t": 300.0},
                   {"A0": 4.0, "T1": 2.61, "T2": 3.5, "t": 360.0}))


def s568_lead_pot_dose_limit_time() -> Structure:
    return Structure(
        "S568", "Time that a worker may stay beside a lead pot that holds a cobalt-60 source before the dose equivalent reaches a limit", "nuclear physics",
        "point_source_dose_rate_inverse_square_gamma_constant_exponential_lead_wall_time_to_dose_limit_wall_thickened",
        (_in("g", "dose_rate_constant", "μSv*m^2/(h*MBq)", "dose-equivalent rate at a distance of one metre from the source for each MBq of its activity", 0.31, (0.3, 0.32), provenance="assumed"),
         _in("A", "activity", "MBq", "activity of the cobalt-60 source throughout today's session", 600.0, (300.0, 1000.0)),
         _in("d", "length", "m", "distance from the source to the point where the worker stands", 0.60, (0.4, 1.0)),
         _in("x", "length", "cm", "thickness of the lead wall around the source, along a radius, when today's session begins", 3.0, (1.0, 10.0)),
         _in("mu", "attenuation_coefficient", "1/cm", "linear attenuation coefficient of the lead for the gamma rays of cobalt-60", 0.66, (0.6, 0.7), provenance="assumed"),
         _in("Hl", "dose", "μSv", "dose equivalent that the worker is not to exceed", 25.0, (10.0, 50.0)),
         _co("H0", "dose_rate", "μSv/h", "dose-equivalent rate at the worker with no lead", "g*A/d**2"),
         _co("Tr", "probability", "1", "fraction of the gamma-ray intensity that the lead wall lets through", "exp(-mu*x)"),
         _co("H1", "dose_rate", "μSv/h", "dose-equivalent rate at the worker behind the lead wall", "H0*Tr"),
         _co("tm", "time", "min", "time for the dose equivalent to reach the limit", "Hl/H1")),
        "tm",
        (Assumption("A-source", "The source is a point at the centre of a hollow lead sphere whose wall has the stated thickness, with a hole too small to matter; the activity is constant over the session; the dose-equivalent rate without lead falls with the inverse square of the distance from the "
                                "source, with no absorption in the air and no scattering from the room.", "modelling", ("g", "A", "d")),
         Assumption("A-wall", "The gamma rays that reach the worker have crossed the wall along a radius, so that their path in the lead is its thickness, and the lead weakens them as a narrow beam, exponentially with the stated coefficient and without build-up; a further sleeve of the same lead fitted on "
                              "the outside of the wall in perfect contact adds its thickness to the wall and stays inside the distance to the worker.", "boundary_condition", ("x", "mu", "d"))),
        _spec("A sealed cobalt-sixty source, a point whose activity stays at {A} MBq throughout today's session, sits at the centre of a hollow lead sphere whose wall is thick enough to be treated as a uniform layer along a radius; the hole through which the source was put in is too small to matter. "
              "The dose-equivalent rate of its gamma rays at a distance of one metre, without any lead, is {g} μSv per hour for each MBq of activity; it falls as the inverse square of the distance from the source, with no absorption in the air and no scattering from the room. The lead weakens the gamma rays that reach a worker "
              "as a narrow beam, exponentially along the radius, with a linear attenuation coefficient of {mu} per cm and no build-up. A worker stands at a distance of {d} m from the source, outside the pot, and is not to receive a dose equivalent of more than {Hl} μSv. When today's session begins the lead wall is {x} cm thick, measured along a radius.",
              "For how long can the worker stay at that spot before the dose equivalent reaches that limit, counting the wall as it stands when the worker arrives?",
              "time for the dose equivalent to reach the limit", "min",
              "A separate worker B in another hall stays for {v} {u}, but is unrelated to this source.",
              "A reference worker B stays for {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the dose.", "W", equivalent="h", formats={"g": ".3g", "A": ".4g", "d": ".3g", "x": ".3g", "mu": ".3g", "Hl": ".3g"}),
        ("x", 1.3), _solve_lead_pot_time, 6,
        "the attenuation equation integrated numerically across the lead wall, the dose-equivalent rate from the inverse square law, and the dose accumulated in time until it reaches the limit found by an event, instead of the closed ratio",
        solver_rel_tol=1e-8,
        instances=({"g": 0.31, "A": 600.0, "d": 0.60, "x": 3.0, "mu": 0.66, "Hl": 25.0},
                   {"g": 0.31, "A": 400.0, "d": 0.50, "x": 2.0, "mu": 0.66, "Hl": 20.0},
                   {"g": 0.31, "A": 800.0, "d": 0.80, "x": 4.0, "mu": 0.65, "Hl": 30.0},
                   {"g": 0.30, "A": 500.0, "d": 0.70, "x": 2.5, "mu": 0.67, "Hl": 15.0}))


def s569_check_source_bench_dose_limit_time() -> Structure:
    return Structure(
        "S569", "Time that a worker may stay at a bench near a sealed cobalt-60 check source before the dose equivalent reaches a limit", "nuclear physics",
        "point_source_dose_rate_inverse_square_gamma_constant_time_to_dose_limit_bench_pulled_back",
        (_in("g", "dose_rate_constant", "μSv*m^2/(h*MBq)", "dose-equivalent rate at a distance of one metre from the source for each MBq of its activity", 0.31, (0.3, 0.32), provenance="assumed"),
         _in("A", "activity", "MBq", "activity of the cobalt-60 source throughout today's session", 40.0, (20.0, 80.0)),
         _in("r", "length", "cm", "distance from the source to the worker at the bench when today's session begins", 150.0, (100.0, 260.0)),
         _in("Hl", "dose", "μSv", "dose equivalent that the worker is not to exceed", 15.0, (8.0, 30.0)),
         _co("H", "dose_rate", "μSv/h", "dose-equivalent rate at the worker", "g*A/r**2"),
         _co("tm", "time", "min", "time for the dose equivalent to reach the limit", "Hl/H")),
        "tm",
        (Assumption("A-source", "The source is a point and its activity is constant over the session; the dose-equivalent rate falls as the inverse square of the distance from the source, with no shield in the way, no absorption in the air and no scattering from the room, and the worker is "
                                "at the stated distance for the whole stay.", "modelling", ("g", "A", "r")),
         Assumption("A-bench", "Pulling the bench back along the line from the source adds the distance to the distance of the worker from the source, the worker staying at the bench.", "boundary_condition", ("r",))),
        _spec("A sealed cobalt-sixty check source, a point whose activity stays at {A} MBq throughout today's session, stands unshielded in a teaching laboratory. The dose-equivalent rate of its gamma rays at a distance of one metre is {g} μSv per hour for each MBq of activity, and it falls as the inverse square of the distance "
              "from the source, with no absorption in the air and no scattering from the room. A worker sits at a bench for the whole of a stay and is at one distance from the source throughout it; when today's session begins the worker's seat at the bench is {r} cm from the source, and the worker is not to receive a dose equivalent of more than {Hl} μSv.",
              "For how long can the worker stay at the bench before the dose equivalent reaches that limit, counting the bench where it stands when the stay begins?",
              "time for the dose equivalent to reach the limit", "min",
              "A separate worker B in another hall stays for {v} {u}, but is unrelated to this source.",
              "A reference worker B stays for {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the dose.", "W", equivalent="h", formats={"g": ".3g", "A": ".3g", "r": ".4g", "Hl": ".3g"}),
        ("r", 1.3), _solve_check_source_time, 4,
        "the dose-equivalent rate from the inverse square law and the dose accumulated in time until it reaches the limit found by an event, instead of the closed ratio",
        solver_rel_tol=1e-8,
        instances=({"g": 0.31, "A": 40.0, "r": 150.0, "Hl": 15.0},
                   {"g": 0.31, "A": 30.0, "r": 120.0, "Hl": 10.0},
                   {"g": 0.31, "A": 60.0, "r": 200.0, "Hl": 20.0},
                   {"g": 0.30, "A": 50.0, "r": 180.0, "Hl": 12.0}))


def s570_neutron_scattered_from_carbon() -> Structure:
    return Structure(
        "S570", "Kinetic energy of a fission neutron after it has scattered elastically from a deuteron into a detector", "nuclear physics",
        "elastic_neutron_scattering_from_free_deuteron_at_rest_laboratory_angle_energy_after_collision_detector_swung_round",
        (_in("E0", "energy", "MeV", "kinetic energy of a neutron of the beam before the collision", 2.0, (1.0, 3.0)),
         _in("A", "ratio", "1", "mass of the deuteron as a number of neutron masses", 1.996, (1.99, 2.0), provenance="assumed"),
         _in("th", "angle", "deg", "angle between the line of sight of the detector and the direction of the incoming beam when today's session begins", 35.0, (20.0, 120.0)),
         _co("s", "ratio", "1", "square root of the square of the mass number minus the square of the sine of the laboratory angle", "sqrt(A**2 - sin(th)**2)"),
         _co("k", "ratio", "1", "ratio of the kinetic energy of the neutron after the collision to that before it", "((cos(th) + s)/(A + 1))**2"),
         _co("E1", "energy", "MeV", "kinetic energy of the neutron after the collision", "E0*k")),
        "E1",
        (Assumption("A-collision", "The collision is elastic and the deuteron is a free particle at rest whose mass is the stated number of neutron masses; the neutron is a classical particle with non-relativistic speed, momentum and kinetic energy are conserved, and the neutron scatters only once in the "
                                    "very thin target, so that the energy after the collision follows from the angle at which it leaves.", "modelling", ("E0", "A", "th")),
         Assumption("A-detector", "The detector counts the neutrons that leave the target along the line of sight at the stated angle in the plane of the collision; swinging the detector arm farther round in the same sense away from the beam adds the angle to that angle while the beam and the target stay where they are.", "boundary_condition", ("th",))),
        _spec("A narrow beam of fission neutrons, each with a kinetic energy of {E0} MeV before it strikes anything, falls on a very thin target of liquid deuterium, so that a neutron scatters at most once. A neutron that scatters elastically from a deuteron, which is a free particle at rest with a mass of {A} neutron masses, "
              "is counted by a detector placed on a line of sight to the target. The collision conserves momentum and kinetic energy, and the neutron is a classical particle moving at a speed small beside the speed of light. When today's session begins the line of sight of the detector makes an angle of {th} degrees with the direction of the incoming beam.",
              "What is the kinetic energy of the neutrons that the detector counts, counting the detector where its line of sight points when the neutrons are counted?",
              "kinetic energy of the scattered neutrons that the detector counts", "MeV",
              "A separate beam B in another laboratory has neutrons of {v} {u}, but it is unrelated to this target.",
              "A reference neutron B has {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the collision.", "W", equivalent="keV", formats={"E0": ".3g", "A": ".4g", "th": ".3g"}),
        ("th", 1.3), _solve_neutron_scatter, 3,
        "the angle in the centre-of-mass frame found by root finding for the stated laboratory angle, and the energy from that angle, instead of the closed expression with the square root",
        solver_rel_tol=1e-8,
        instances=({"E0": 2.0, "A": 1.996, "th": 35.0},
                   {"E0": 1.5, "A": 1.996, "th": 25.0},
                   {"E0": 2.5, "A": 1.995, "th": 45.0},
                   {"E0": 1.0, "A": 1.996, "th": 30.0}))


ALL = (s561_phantom_dose_from_beta_source, s562_tilted_lead_sheet_transmission, s563_copper64_positron_count, s564_lithium6_slab_capture_heat, s565_dt_neutron_generator_window_power,
       s566_water_tank_depth_dose, s567_strontium92_chain_zirconium_atoms, s568_lead_pot_dose_limit_time, s569_check_source_bench_dose_limit_time, s570_neutron_scattered_from_carbon)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S561": "introductory", "S562": "introductory", "S563": "intermediate", "S564": "upper-university", "S565": "upper-university",
    "S566": "intermediate", "S567": "upper-university", "S568": "upper-university", "S569": "introductory", "S570": "intermediate",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S561": _plan(
        "S561",
        "Every second the source emits A beta particles of mean energy Eb, and the phantom absorbs the fraction f of that energy, so over the exposure it absorbs A t f Eb in energy; the dose is that energy over the mass. Find the energy absorbed, then the dose.",
        {"Eabs": ("Energy absorbed, Eabs = A t f Eb (MeV in joules)", "The rate of emission times the time times the absorbed fraction times the energy of one particle, converted from MeV to joules."),
         "D": ("Absorbed dose, D = Eabs/m", "One gray is one joule of absorbed energy per kilogram of the phantom.")},
        "A longer exposure lets the source give the phantom more energy, and the dose grows in proportion to the exposure."),
    "S562": _plan(
        "S562",
        "The beam crosses the sheet obliquely, so its path in the lead is the thickness over the cosine of the angle from the normal, and the fraction that crosses without interacting falls as exp(-mu l). Find the path length, then the fraction.",
        {"l": ("Path length, l = d/cos(theta)", "A beam at the angle theta from the normal crosses a layer of thickness d along a line of length d/cos(theta)."),
         "T": ("Fraction without interaction, T = exp(-mu l)", "A narrow beam is weakened exponentially with the coefficient mu along its path.")},
        "A thicker sheet lengthens the path and lowers the fraction exponentially."),
    "S563": _plan(
        "S563",
        "The decay constant is ln2 over the half-life; the number of nuclei at the start is the activity over the decay constant, and the number that decays in the time t is N0 (1 - exp(-lambda t)); the positrons are the fraction b of the decays. Find the decay constant, the number of decays, then the positrons.",
        {"lam": ("Decay constant, lam = ln2/T", "The activity falls to half in one half-life, so lambda T = ln2."),
         "ND": ("Number of decays, ND = (A0/lam)(1 - exp(-lam t))", "The starting number of nuclei is A0/lambda and the fraction exp(-lambda t) survives after the time t."),
         "Np": ("Number of positrons, Np = b ND", "Only the fraction b of the decays emits a positron.")},
        "A longer counting time lets more nuclei decay, so the number of positrons grows, though less than in proportion because the activity falls."),
    "S564": _plan(
        "S564",
        "The slab weakens the beam with the macroscopic cross-section Sigma = n sigma, so it captures the fraction 1 - exp(-Sigma x) of the neutrons, and each capture releases the energy equivalent of the mass lost. Find Sigma, the fraction captured, the mass lost, the energy per capture, then the rate of heat.",
        {"Sg": ("Macroscopic cross-section, Sigma = w rho N_A sigma/M", "The number of lithium-6 nuclei per unit volume, w rho N_A/M, times the cross-section of one nucleus."),
         "fr": ("Fraction captured, f = 1 - exp(-Sigma x)", "The exponential attenuation of the beam through the thickness x."),
         "dm": ("Mass lost, dm = m(Li-6) + m(n) - m(T) - m(He-4)", "The neutral atoms balance their electrons, so the atomic masses give the nuclear mass lost."),
         "Q": ("Energy per capture, Q = dm c^2", "Multiply the mass lost in atomic mass units by the energy equivalent of one unit in MeV, then by the joules in one MeV."),
         "P": ("Rate of heat produced in the slab, P = Rn f Q", "The neutrons captured per second, Rn times the fraction f, times the energy Q that each capture releases as heat.")},
        "A thicker slab captures more of the neutrons, so the heat rises and approaches the value for complete capture."),
    "S565": _plan(
        "S565",
        "The energy released in a fusion is the mass lost times c^2; with equal and opposite momenta the neutron takes the share mHe/(mHe + mn) of it, and the neutrons spread over a sphere, so the window of area A at distance r receives the share A/(4 pi r^2). Find the mass lost, the energy released, the neutron energy, then the power.",
        {"dm": ("Mass lost, dm = mD + mT - mHe - mn", "The neutral atoms balance their electrons, so the atomic masses give the nuclear mass lost."),
         "Q": ("Energy released, Q = dm c^2", "The mass lost in atomic mass units times the energy equivalent of one unit in MeV, then the joules in one MeV."),
         "En": ("Neutron energy, En = Q mHe/(mHe + mn)", "With equal momenta p the energies are p^2/(2m), so the lighter particle takes the larger share, in inverse proportion to its mass."),
         "P": ("Power through the window, P = Y En A/(4 pi r^2)", "The neutrons per second times the energy of each times the share of them that crosses the window.")},
        "Moving the window back lowers the share of the neutrons that cross it as the inverse square of the distance."),
    "S566": _plan(
        "S566",
        "The energy fluence of the beam at the surface is the number of photons per unit area times the energy of one photon; the narrow beam is weakened by exp(-mu x) down to the point, and the dose there is the energy fluence times the mass energy-absorption coefficient times that fraction. Find the fluence, the fraction left, then the dose.",
        {"Ps": ("Energy fluence, Psi = phi t E (MeV in joules)", "The photons per unit area per second times the time times the energy of one photon."),
         "Tr": ("Fraction left, T = exp(-mu x)", "The exponential attenuation of the narrow beam through the depth x of water."),
         "D": ("Dose, D = Psi (mu_en/rho) T", "Under charged-particle equilibrium the dose is the energy fluence at the point times the mass energy-absorption coefficient.")},
        "More water above the point weakens the beam further, so the dose falls exponentially with the depth."),
    "S567": _plan(
        "S567",
        "Strontium-92 decays to yttrium-92, which decays to the stable zirconium-92; the Bateman solution gives the zirconium formed as N0 [1 - (l2 exp(-l1 t) - l1 exp(-l2 t))/(l2 - l1)]. Find the two decay constants, the starting number of nuclei, then the zirconium.",
        {"l1": ("Decay constant of strontium-92, l1 = ln2/T1", "The decay constant is ln2 over the half-life."),
         "l2": ("Decay constant of yttrium-92, l2 = ln2/T2", "The decay constant is ln2 over the half-life."),
         "N0": ("Starting number of nuclei, N0 = A0/l1", "The activity is the decay constant times the number of nuclei."),
         "N3": ("Zirconium formed, N3 = N0 [1 - (l2 exp(-l1 t) - l1 exp(-l2 t))/(l2 - l1)]", "Every strontium nucleus ends as zirconium, so N3 = N0 - N1 - N2 with the Bateman values of N1 and N2.")},
        "A longer wait lets more of the chain reach the stable end, so the zirconium grows towards the starting number of nuclei."),
    "S568": _plan(
        "S568",
        "Without lead the dose-equivalent rate at the worker is g A/d^2; the wall lets through the fraction exp(-mu x); the time to reach the limit is the limit over the rate behind the wall. Find the rate without lead, the fraction, the rate behind the wall, then the time.",
        {"H0": ("Rate without lead, H0 = g A/d^2", "Each MBq gives g at one metre, and the rate falls as the inverse square of the distance."),
         "Tr": ("Fraction let through, T = exp(-mu x)", "A narrow beam is weakened exponentially along the thickness of the wall, with no build-up."),
         "H1": ("Rate behind the wall, H1 = H0 T", "The rate without lead times the fraction that the wall lets through."),
         "tm": ("Time to the limit, t = Hl/H1", "At a constant rate the dose equivalent grows in proportion to the time.")},
        "A thicker wall lowers the dose-equivalent rate exponentially, so the time allowed grows exponentially with the thickness."),
    "S569": _plan(
        "S569",
        "The dose-equivalent rate at the worker is g A/r^2, constant during the stay, so the time to reach the limit is the limit over the rate. Find the rate, then the time.",
        {"H": ("Dose-equivalent rate, H = g A/r^2", "Each MBq gives g at one metre, and the rate falls as the inverse square of the distance."),
         "tm": ("Time to the limit, t = Hl/H", "At a constant rate the dose equivalent grows in proportion to the time.")},
        "Moving the bench farther from the source lowers the rate as the inverse square of the distance, so the time allowed grows as the square of the distance."),
    "S570": _plan(
        "S570",
        "For an elastic collision with a nucleus of mass A at rest, a neutron scattered into the laboratory angle theta has the energy ratio ((cos theta + sqrt(A^2 - sin^2 theta))/(A + 1))^2. Find the square root, the ratio, then the energy.",
        {"s": ("Square root, s = sqrt(A^2 - sin^2 theta)", "The positive root, for A larger than one, that locates the scattered neutron in the centre-of-mass frame."),
         "k": ("Energy ratio, k = ((cos theta + s)/(A + 1))^2", "From the conservation of momentum and of kinetic energy in the elastic collision."),
         "E1": ("Energy after the collision, E1 = k E0", "The ratio times the energy before the collision.")},
        "A larger laboratory angle takes more energy from the neutron, so its kinetic energy after the collision falls as the angle grows."),
}
