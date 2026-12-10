"""M500 phase 4, batch b18: ten new DECOY-v2 structures S571 to S580 in particle physics (the events that a collider detector records in a period of data taking at constant luminosity, the lowest pion momentum that gives Cherenkov light in a gas counter, the charge that a minimum-ionising particle leaves on the wire of a gas tube, the arrival-time difference of a kaon and a pion of equal momentum over a flight path, the radius of the Cherenkov ring on a detector plane, the probability that a scintillator paddle gives no photoelectron for a muon, the antineutrino interactions recorded by a detector near a reactor, the muon decays registered in a time window after the stop, the energy of a recoil proton in elastic proton-proton scattering at a stated angle, and the smallest separation of the two photon showers of a neutral pion in flight), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b17.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the events from the production rate integrated in time; the threshold momentum from the root of the speed condition of the pion against the speed of light in the gas; the charge from the energy deposited along the track integrated over its length; the arrival times from the rapidity of each particle; the cone angle from the phase condition of the emitted light solved by root finding; the probability of no photoelectron from the Poisson distribution; the interactions from the flux integrated over the exposure; the registered decays from the survival of the muons integrated from the equation of the decay at the start and at the end of the window; the recoil energy from the conservation of energy and momentum solved for the recoil momentum by root finding; the separation of the showers from the boost of two photons emitted at right angles in the rest frame of the pion), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the constant luminosity and cross-section, the proportionality of the refractivity to the pressure, the rest energies with the values used, the speed of light with its value, the elementary charge, the gas gain, the energy per ion pair, the Poisson law of the photoelectrons, the reactor and detector figures, the mean lifetime and the window of the muon decays, the elastic scattering from a free proton at rest, the equal sharing of the energy of the two photons) is stated in the problem text.

Particle physics is the topic: relativistic kinematics, thresholds, decays, cross-sections and rates, and detectors. The batch avoids the programs of S244 (annihilation in flight), S277 (pion beam surviving a decay tube), S278 (threshold energy on a target at rest), S81 (proper lifetime from a flight distance), S249 (orbital frequency of a proton in a field), S382 (proton beam after a dipole magnet), S383 (time of flight after a degrader), S385 (pair conversion in lead), S386 (Cherenkov photons from a muon in acrylic), S389 (scattering angle in aluminium), S390 (muon clock in concrete), the nuclear structures of b17 and the quantum structures of b15 and b16.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S571, S572, S573 introductory (two relations); S574, S575, S576 intermediate (three relations); S577, S578, S579, S580 upper-university (five or four relations).
Relations (computed nodes): S571 2, S572 2, S573 2, S574 3, S575 3, S576 3, S577 5, S578 4, S579 4, S580 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.stats import poisson

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    area, pressure = length ** 2, dm.UNITS["Pa"].dim
    kev, mev, cm = dm.UNITS["keV"].factor, dm.UNITS["MeV"].factor, dm.UNITS["cm"].factor
    extra = (("thousand", dm.DIMLESS, 1e3),
             ("million", dm.DIMLESS, 1e6),
             ("nb", area, 1e-37),
             ("1/(nb*s)", area ** -1 / time, 1e37),
             ("1/(cm^2*s)", area ** -1 / time, 1e4),
             ("1/bar", pressure ** -1, 1e-5),
             ("keV/cm", energy / length, kev / cm),
             ("MeV/cm", energy / length, mev / cm),
             ("1/keV", energy ** -1, 1.0 / kev))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_run_events(lum, sigma, eff, t):
    # The events recorded obey dN/dt = efficiency x luminosity x cross-section, integrated from the start to the end of the period of data taking.
    sol = solve_ivp(lambda _t, y: (eff * lum * sigma,), (0.0, t), (0.0,), rtol=1e-12, atol=1e-12, method="DOP853")
    return float(sol.y[0, -1])


def _solve_gas_threshold(pressure, k_n, mc2):
    # The pion makes light when beta(pc) n > 1, with beta = pc/E and E = sqrt((pc)^2 + (mc^2)^2); the threshold is the root of beta n - 1 found by bracketing, with n = 1 + k P.
    n = 1.0 + k_n * pressure

    def speed_excess(pc):
        return pc / math.sqrt(pc * pc + mc2 * mc2) * n - 1.0

    return float(brentq(speed_excess, 1e-3 * mc2, 1e5 * mc2, xtol=1e-30, rtol=1e-14))


def _solve_straw_charge(d_e, w_pair, gain, charge, length):
    # The energy deposited along the track obeys d(deposit)/dx = (mean loss per length), integrated over the length of the tube; the pairs are the deposit over the energy per pair and the charge is gain x pairs x e.
    sol = solve_ivp(lambda _x, y: (d_e,), (0.0, length), (0.0,), rtol=1e-12, atol=1e-30, method="DOP853")
    return float(gain * (sol.y[0, -1] / w_pair) * charge)


def _solve_tof_difference(pc, m_pi, m_k, length, c):
    # The time over the path is length/(c tanh y) with the rapidity y = asinh(pc/mc^2) of each particle; the kaon time minus the pion time.
    t_pi = length / (c * math.tanh(math.asinh(pc / m_pi)))
    t_k = length / (c * math.tanh(math.asinh(pc / m_k)))
    return float(t_k - t_pi)


def _solve_ring_radius(pc, mc2, n, distance):
    # The wavefront condition of the emitted light: the light travels the distance (c/n) t while the pion travels beta c t, so the cone angle is the root of (1/n) - beta cos(theta) = 0; the ring radius is the distance times tan(theta).
    beta = pc / math.sqrt(pc * pc + mc2 * mc2)
    theta = brentq(lambda a: 1.0 / n - beta * math.cos(a), 1e-9, math.pi / 2.0 - 1e-9, xtol=1e-15, rtol=1e-14)
    return float(distance * math.tan(theta))


def _solve_paddle_zero_probability(d_e, thickness, yield_per_energy, fraction):
    # The mean number of photoelectrons from the energy deposited, and the probability of zero counts from the Poisson distribution.
    mean = d_e * thickness * yield_per_energy * fraction
    return float(poisson.pmf(0, mean))


def _solve_reactor_events(fissions, nu_per_fission, distance, sigma, h_fraction, m_proton, eff, t, mass):
    # The flux through a sphere of radius d, the free protons in the detector, and the interactions integrated over the exposure: dN/dt = efficiency x flux x cross-section x protons.
    flux = nu_per_fission * fissions / (4.0 * math.pi * distance ** 2)
    protons = mass * h_fraction / m_proton
    sol = solve_ivp(lambda _t, y: (eff * flux * sigma * protons,), (0.0, t), (0.0,), rtol=1e-12, atol=1e-12, method="DOP853")
    return float(sol.y[0, -1])


def _solve_muon_window(stop_rate, run, tau, t_open, width, eff):
    # The survivors obey dS/dt = -S/tau from S = 1 at the stop; the fraction decaying inside the window is S at the opening minus S at the closing, from the equation integrated to each time; the registered decays are efficiency x stops x that fraction.
    def survivors(t_end):
        if t_end == 0.0:
            return 1.0
        return float(solve_ivp(lambda _t, y: (-y[0] / tau,), (0.0, t_end), (1.0,), rtol=1e-12, atol=1e-14, method="DOP853").y[0, -1])

    return float(eff * stop_rate * run * (survivors(t_open) - survivors(t_open + width)))


def _solve_pp_recoil(t_beam, m, angle):
    # Conservation of energy for the final protons, with the momentum of the scattered proton taken as the beam momentum minus the recoil momentum q (along the recoil direction at the stated angle); the recoil momentum is the non-trivial root of
    # E_beam + m = sqrt(q^2 + m^2) + sqrt(p^2 - 2 p q cos(angle) + q^2 + m^2), and the recoil kinetic energy is sqrt(q^2 + m^2) - m (energies in joules, momenta times c in joules).
    p = math.sqrt(t_beam * (t_beam + 2.0 * m))
    total = t_beam + 2.0 * m  # E_beam + m

    def balance(q):
        return total - math.sqrt(q * q + m * m) - math.sqrt(p * p - 2.0 * p * q * math.cos(angle) + q * q + m * m)

    q_root = brentq(balance, 1e-3 * p, p, xtol=1e-30, rtol=1e-14)
    return float(math.sqrt(q_root * q_root + m * m) - m)


def _solve_pion_shower_separation(t_pion, m, distance):
    # The pion has the Lorentz factor gamma = (T + m)/m and the speed beta; in its rest frame the two photons leave at right angles to the line of flight with momentum m/2 each; boosting along the line of flight, a photon has the longitudinal
    # momentum gamma beta m/2 and the transverse momentum m/2, so it reaches the plane at the distance with the transverse offset distance x (m/2)/(gamma beta m/2); the two showers lie on opposite sides.
    gamma = (t_pion + m) / m
    beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
    transverse = m / 2.0
    longitudinal = gamma * beta * m / 2.0
    offset = distance * transverse / longitudinal
    return float(2.0 * offset)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s571_collider_events_recorded_in_a_run() -> Structure:
    return Structure(
        "S571", "Number of events recorded by a collider detector over a planned period of data taking at constant luminosity", "particle physics",
        "collider_event_count_constant_luminosity_cross_section_efficiency_data_taking_period_prolonged",
        (_in("L", "luminosity", "1/(nb*s)", "luminosity of the collider throughout the period of data taking", 0.20, (0.05, 0.6)),
         _in("sg", "cross_section", "nb", "cross-section for the events of the kind that is counted", 25.0, (10.0, 60.0)),
         _in("eps", "ratio", "1", "fraction of the events produced that the detector records", 0.80, (0.6, 0.95)),
         _in("t", "time", "h", "length of the period of data taking that is planned when today's session begins", 6.0, (3.0, 12.0)),
         _co("Ng", "count", "thousand", "number of events of the counted kind produced during the period of data taking", "L*sg*t"),
         _co("Nr", "count", "thousand", "number of events recorded by the detector during the period of data taking", "eps*Ng")),
        "Nr",
        (Assumption("A-rate", "The events of the counted kind are produced at the rate luminosity times cross-section, the luminosity being constant for the whole of the period of data taking, so that the number produced is that rate times the length of the period; "
                              "the detector records the stated fraction of them and no event of any other kind.", "modelling", ("L", "sg", "eps")),
         Assumption("A-period", "The data taking has not started when today's session begins and goes on without a break once it starts, for the length that is planned; lengthening the plan keeps the luminosity at its constant value for the added time.", "boundary_condition", ("t",))),
        _spec("A detector at a collider records events of one kind that are produced when two beams collide. The luminosity of the collider is constant at {L} per nanobarn per second throughout the period of data taking, the cross-section for events of that kind is {sg} nb, and the detector "
              "records a fraction {eps} of the events produced and no event of any other kind. The events are produced at a rate equal to the luminosity times the cross-section. When today's session begins the data taking has not started, and the period of data taking, "
              "which goes on without a break once it starts, is planned to last {t} h.",
              "How many events does the detector record over the whole period of data taking, counting the period as it stands while the data taking lasts?",
              "number of events recorded by the detector", "thousand",
              "A separate counter B in another laboratory has registered {v} {u} of events, but it is unrelated to this collider.",
              "A reference counter B has registered {v} {u} of events.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the collisions.", "W", equivalent="million", formats={"L": ".3g", "sg": ".3g", "eps": ".3g", "t": ".3g"}),
        ("t", 1.3), _solve_run_events, 4,
        "the number of events recorded from the equation dN/dt = efficiency x luminosity x cross-section integrated numerically over the period of data taking, instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"L": 0.20, "sg": 25.0, "eps": 0.80, "t": 6.0},
                   {"L": 0.15, "sg": 30.0, "eps": 0.75, "t": 8.0},
                   {"L": 0.30, "sg": 18.0, "eps": 0.85, "t": 5.0},
                   {"L": 0.10, "sg": 40.0, "eps": 0.70, "t": 10.0}))


def s572_gas_cherenkov_threshold_momentum() -> Structure:
    return Structure(
        "S572", "Lowest momentum at which a pion gives Cherenkov light in a gas counter", "particle physics",
        "gas_cherenkov_threshold_refractivity_proportional_to_pressure_threshold_momentum_pressure_raised",
        (_in("P", "pressure", "bar", "pressure of the gas in the counter when today's session begins", 1.2, (0.8, 2.0)),
         _in("kn", "refractivity_coefficient", "1/bar", "excess of the refractive index of the gas over one for each bar of pressure, at the temperature of the counter", 4.5e-4, (4.0e-4, 5.0e-4), provenance="assumed"),
         _in("mc2", "energy", "MeV", "rest energy of the charged pion, a stated constant", 139.57, (139.0, 140.0), provenance="assumed"),
         _co("dn", "ratio", "1", "excess of the refractive index of the gas over one", "kn*P"),
         _co("pc", "energy", "GeV", "lowest momentum of a pion times the speed of light at which the gas gives Cherenkov light", "mc2/sqrt(2*dn + dn**2)")),
        "pc",
        (Assumption("A-index", "The refractive index n of the gas is one plus a number proportional to the pressure, at the stated fixed temperature; the gas is at rest and uniform, so the speed of light in it is c/n.", "modelling", ("kn", "P")),
         Assumption("A-threshold", "A pion gives Cherenkov light when its speed, from relativistic mechanics, exceeds c/n and not otherwise, so the lowest such momentum is the one at which the speed equals c/n, which gives p c = (rest energy)/sqrt(n^2 - 1); "
                                   "more of the same gas let into the counter at the same temperature raises the pressure by the added pressure.", "boundary_condition", ("mc2", "P"))),
        _spec("A gas Cherenkov counter holds carbon dioxide, at rest and at the same temperature throughout. The refractive index n of the gas is such that n minus one is proportional to the pressure of the gas, being {kn} for every bar of pressure, and the speed of light in the gas is c divided by n. "
              "A charged particle gives Cherenkov light in the gas if its speed is greater than c divided by n, and does not give any if its speed is smaller. The particles are charged pions of rest energy {mc2} MeV, which move as relativistic mechanics requires. "
              "When today's session begins the pressure of the gas in the counter is {P} bar, and the beam of pions is not yet switched on.",
              "What is the lowest momentum, expressed as the momentum times the speed of light, at which a pion gives Cherenkov light in the gas, counting the gas as it stands while the beam passes through it?",
              "lowest momentum at which a pion gives Cherenkov light", "GeV",
              "A separate counter B in another beam gives light for pions above {v} {u}, but it is unrelated to this gas.",
              "A reference counter B gives light above {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the light of the gas.", "W", equivalent="MeV", formats={"P": ".3g", "kn": ".3g", "mc2": ".5g"}),
        ("P", 1.3), _solve_gas_threshold, 3,
        "the threshold found as the root of beta(pc) n - 1 by bracketing, with beta = pc/sqrt((pc)^2 + (mc^2)^2), instead of the closed form mc^2/sqrt(n^2 - 1)",
        solver_rel_tol=1e-8,
        instances=({"P": 1.2, "kn": 4.5e-4, "mc2": 139.57},
                   {"P": 1.0, "kn": 4.3e-4, "mc2": 139.57},
                   {"P": 1.5, "kn": 4.5e-4, "mc2": 139.57},
                   {"P": 0.9, "kn": 4.8e-4, "mc2": 139.57}))


def s573_straw_tube_collected_charge() -> Structure:
    return Structure(
        "S573", "Charge that a minimum-ionising particle leaves on the wire of a gas tube after the gas gain", "particle physics",
        "ionisation_in_gas_tube_track_energy_loss_energy_per_pair_gas_gain_wire_charge_tube_lengthened",
        (_in("dE", "energy_loss_rate", "keV/cm", "mean energy that the particle loses to the gas for each centimetre of its path", 2.4, (1.8, 3.0)),
         _in("W", "energy", "eV", "mean energy that the gas needs to make one ion pair", 26.0, (24.0, 30.0), provenance="assumed"),
         _in("G", "ratio", "1", "gas gain, the number of electrons that reach the wire for each electron freed in the gas", 2.0e4, (5.0e3, 5.0e4)),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("x", "length", "cm", "active length of the tube when today's session begins", 40.0, (20.0, 80.0)),
         _co("Np", "count", "1", "mean number of ion pairs made along the track", "dE*x/W"),
         _co("Q", "charge", "pC", "mean charge collected on the wire", "G*Np*e")),
        "Q",
        (Assumption("A-track", "The particle crosses the whole active length of the tube along its axis in a straight line and loses energy to the gas at the stated constant mean rate; all of it is deposited in the gas, and the mean number of ion pairs is the deposited energy "
                               "divided by the mean energy per pair, each pair freeing one electron.", "modelling", ("dE", "W", "x")),
         Assumption("A-gain", "Every electron freed is multiplied by the same gas gain G on its way to the wire and all the electrons that result are collected on the wire, each with the charge e; a further length of the same tube, with the same gas and the same wire, joined in line "
                              "with the active length so that the particle crosses the whole, adds its length to the active length.", "boundary_condition", ("G", "e", "x"))),
        _spec("A particle of high energy crosses a straight tube that is filled with a gas and holds a thin wire along its axis. The particle travels along the axis through the whole active length of the tube, in a straight line, and loses energy to the gas at a constant mean rate of "
              "{dE} keV for every centimetre of its path; all the energy it loses is deposited in the gas. The gas needs a mean energy of {W} eV to make one ion pair, and every ion pair frees one electron. The gas multiplies each freed electron on its way to the wire by the gas gain {G}, "
              "the same for every electron, and the wire collects all the electrons that result, each with the elementary charge {e} C. When today's session begins the active length of the tube is {x} cm, and the beam of particles is not yet switched on.",
              "What mean charge does the wire collect from one particle, counting the tube as it stands while the particle crosses it?",
              "mean charge collected on the wire", "pC",
              "A separate tube B in another beam collects {v} {u}, but it is unrelated to this wire.",
              "A reference tube B collects {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the ionisation.", "W", equivalent="nC", formats={"dE": ".3g", "W": ".3g", "G": ".6g", "e": ".4g", "x": ".3g"}),
        ("x", 1.3), _solve_straw_charge, 5,
        "the energy deposited along the track integrated numerically over the length of the tube, divided by the energy per pair, times the gain and the elementary charge, instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"dE": 2.4, "W": 26.0, "G": 2.0e4, "e": 1.602e-19, "x": 40.0},
                   {"dE": 2.2, "W": 25.0, "G": 1.5e4, "e": 1.602e-19, "x": 50.0},
                   {"dE": 2.6, "W": 27.0, "G": 3.0e4, "e": 1.602e-19, "x": 30.0},
                   {"dE": 2.0, "W": 28.0, "G": 1.0e4, "e": 1.602e-19, "x": 60.0}))


def s574_kaon_pion_arrival_time_difference() -> Structure:
    return Structure(
        "S574", "Delay of a kaon behind a pion of the same momentum over a straight flight path", "particle physics",
        "time_of_flight_difference_kaon_pion_equal_momentum_relativistic_speeds_flight_path_lengthened",
        (_in("pc", "energy", "GeV", "momentum of each of the two particles times the speed of light", 3.0, (2.0, 6.0)),
         _in("mpi", "energy", "MeV", "rest energy of the charged pion, a stated constant", 139.57, (139.0, 140.0), provenance="assumed"),
         _in("mK", "energy", "MeV", "rest energy of the charged kaon, a stated constant", 493.68, (493.0, 494.5), provenance="assumed"),
         _in("L", "length", "m", "length of the flight path between the two counters when today's session begins", 15.0, (8.0, 30.0)),
         _in("c", "speed", "km/s", "speed of light, a stated constant", 299800.0, (299000.0, 300000.0), provenance="assumed"),
         _co("bp", "ratio", "1", "speed of the pion in units of the speed of light", "pc/sqrt(pc**2 + mpi**2)"),
         _co("bk", "ratio", "1", "speed of the kaon in units of the speed of light", "pc/sqrt(pc**2 + mK**2)"),
         _co("dt", "time", "ns", "time by which the kaon arrives at the second counter later than the pion", "L/c*(1/bk - 1/bp)")),
        "dt",
        (Assumption("A-flight", "A pion and a kaon of the same momentum leave the first counter at the same instant, travel the whole straight flight path at the constant speed that relativistic mechanics gives them, are neither slowed nor deflected nor lost, "
                                "and decay or interact on the way in no way that matters; the speed of light has the stated value.", "modelling", ("pc", "mpi", "mK", "c")),
         Assumption("A-path", "A further section of the same straight evacuated pipe joined on at the far end, with the second counter moved to the new far end, adds its length to the flight path and leaves the first counter and the momentum unchanged.", "boundary_condition", ("L",))),
        _spec("A beam contains charged pions of rest energy {mpi} MeV and charged kaons of rest energy {mK} MeV, and for every particle of either kind the momentum times the speed of light is {pc} GeV. A pion and a kaon leave a first counter at the same instant and fly along a straight evacuated pipe "
              "to a second counter at the far end of the pipe. Each moves at the constant speed that relativistic mechanics gives it, neither is slowed, deflected or lost on the way, and the speed of light is {c} km/s. When today's session begins the flight path between the two counters is {L} m long, "
              "and the beam is not yet switched on.",
              "By how much does the kaon arrive at the second counter later than the pion, counting the flight path as it stands while the particles are in flight?",
              "time by which the kaon arrives later than the pion", "ns",
              "A separate pair B in another pipe arrives {v} {u} apart, but it is unrelated to these particles.",
              "A reference pair B arrives {v} {u} apart.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the flight.", "Hz", equivalent="μs", formats={"pc": ".3g", "mpi": ".5g", "mK": ".5g", "L": ".3g", "c": ".6g"}),
        ("L", 1.3), _solve_tof_difference, 5,
        "the time over the path of each particle as the length over c tanh(y) with the rapidity y = asinh(pc/mc^2), the kaon time minus the pion time, instead of the closed difference of the reciprocal speeds",
        solver_rel_tol=1e-8,
        instances=({"pc": 3.0, "mpi": 139.57, "mK": 493.68, "L": 15.0, "c": 299800.0},
                   {"pc": 4.0, "mpi": 139.57, "mK": 493.68, "L": 20.0, "c": 299800.0},
                   {"pc": 2.5, "mpi": 139.57, "mK": 493.68, "L": 12.0, "c": 299800.0},
                   {"pc": 5.0, "mpi": 139.57, "mK": 493.7, "L": 25.0, "c": 299800.0}))


def s575_cherenkov_ring_radius_on_a_plane() -> Structure:
    return Structure(
        "S575", "Radius of the ring of Cherenkov light that a pion makes on a detector plane behind a thin radiator", "particle physics",
        "thin_radiator_cherenkov_cone_angle_from_refractive_index_and_speed_ring_radius_on_plane_expansion_gap_lengthened",
        (_in("pc", "energy", "GeV", "momentum of the pion times the speed of light", 1.5, (1.2, 3.0)),
         _in("mc2", "energy", "MeV", "rest energy of the charged pion, a stated constant", 139.57, (139.0, 140.0), provenance="assumed"),
         _in("n", "ratio", "1", "refractive index of the radiator for the light that it emits", 1.030, (1.02, 1.06)),
         _in("d", "length", "cm", "distance from the radiator to the detector plane when today's session begins", 40.0, (20.0, 80.0)),
         _co("b", "ratio", "1", "speed of the pion in units of the speed of light", "pc/sqrt(pc**2 + mc2**2)"),
         _co("ct", "ratio", "1", "cosine of the angle of the cone of Cherenkov light about the line of the pion", "1/(n*b)"),
         _co("r", "length", "cm", "radius of the ring of Cherenkov light on the detector plane", "d*sqrt(1 - ct**2)/ct")),
        "r",
        (Assumption("A-cone", "The light is emitted in a cone about the line of the pion whose angle theta satisfies cos(theta) = 1/(n beta) in the radiator, where beta is the speed of the pion from relativistic mechanics in units of c; the radiator is so thin that all the light "
                              "is taken to leave from the point where the pion leaves it, on the line of the pion, and the bending of the light on leaving the radiator is ignored, so that the light goes on in straight lines at the same angle.", "modelling", ("n", "pc", "mc2")),
         Assumption("A-plane", "The detector plane is flat and perpendicular to the line of the pion, and a further length of the same evacuated expansion region between the radiator and the plane, with the plane moved back to the new end, adds its length to the distance.", "boundary_condition", ("d",))),
        _spec("A charged pion of rest energy {mc2} MeV and momentum {pc} GeV/c, moving as relativistic mechanics requires, passes at right angles through a thin flat radiator of refractive index {n} and goes on in a vacuum along a straight line. Where the pion leaves the radiator, the light that it emitted "
              "in the radiator leaves it too, since the radiator is thin, and the bending of the light on leaving is ignored, so that the light goes on in straight lines in a cone about the line of the pion, the cosine of the angle of the cone being the reciprocal of the product of n and beta, with beta the speed of the pion in units of "
              "the speed of light. A flat detector plane perpendicular to the line of the pion records where the light strikes it, in a ring about the line of the pion. When today's session begins the detector plane is {d} cm from the radiator, and the beam of pions is not yet switched on.",
              "What is the radius of the ring of light on the detector plane, counting the plane where it is while the pion passes?",
              "radius of the ring of light on the detector plane", "cm",
              "A separate ring B on another plane has a radius of {v} {u}, but it is unrelated to this pion.",
              "A reference ring B has a radius of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the ring.", "W", equivalent="mm", formats={"pc": ".3g", "mc2": ".5g", "n": ".4g", "d": ".3g"}),
        ("d", 1.3), _solve_ring_radius, 4,
        "the cone angle found as the root of the wavefront condition 1/n - beta cos(theta) = 0 by bracketing, and the ring radius as the distance times tan(theta), instead of the closed expression through the cosine",
        solver_rel_tol=1e-8,
        instances=({"pc": 1.5, "mc2": 139.57, "n": 1.030, "d": 40.0},
                   {"pc": 2.0, "mc2": 139.57, "n": 1.040, "d": 30.0},
                   {"pc": 1.2, "mc2": 139.57, "n": 1.030, "d": 50.0},
                   {"pc": 2.5, "mc2": 139.57, "n": 1.050, "d": 25.0}))


def s576_scintillator_paddle_zero_photoelectron_probability() -> Structure:
    return Structure(
        "S576", "Probability that a plastic scintillator paddle gives no photoelectron when a muon crosses it", "particle physics",
        "scintillator_paddle_energy_deposit_photoelectron_mean_poisson_zero_count_probability_plate_thickened",
        (_in("dE", "energy_loss_rate", "MeV/cm", "mean energy that a muon loses in the scintillator for each centimetre of its path", 2.0, (1.8, 2.2)),
         _in("x", "length", "mm", "thickness of the paddle when today's session begins", 4.0, (2.0, 8.0)),
         _in("Y", "light_yield", "1/keV", "mean number of scintillation photons made for every keV of energy deposited", 10.0, (8.0, 12.0)),
         _in("f", "ratio", "1", "fraction of the scintillation photons made that give a photoelectron in the photosensor", 4.0e-4, (3.0e-4, 5.0e-4)),
         _co("Ed", "energy", "keV", "mean energy that the muon deposits in the paddle", "dE*x"),
         _co("Npe", "count", "1", "mean number of photoelectrons made by the muon", "Ed*Y*f"),
         _co("P0", "probability", "1", "probability that the paddle gives no photoelectron for the muon", "exp(-Npe)")),
        "P0",
        (Assumption("A-deposit", "The muon crosses the paddle at right angles to its faces in a straight line, losing energy at the stated constant mean rate, all of which is deposited in the paddle, so the mean energy deposited is the rate times the thickness.", "modelling", ("dE", "x")),
         Assumption("A-count", "The mean number of photoelectrons is the energy deposited times the light yield times the stated fraction, and the number of photoelectrons that the muon makes follows a Poisson distribution with that mean, so that the probability of none is exp(-mean); "
                               "a further plate of the same scintillator bonded on behind the paddle in perfect optical contact, crossed by the muon in the same way and with the light of both reaching the same photosensor with the same fraction, adds its thickness to the thickness of the paddle.", "boundary_condition", ("Y", "f", "x"))),
        _spec("A muon of high energy crosses a flat paddle of plastic scintillator at right angles to its faces, in a straight line. In the scintillator the muon loses energy at a constant mean rate of {dE} MeV for every centimetre of its path, and all the energy it loses is deposited in the paddle. "
              "The scintillator makes a mean of {Y} photons for every keV of energy deposited, and a fraction {f} of the photons made give a photoelectron in the photosensor, whatever the place in the paddle where the light was made. The number of photoelectrons that the muon makes follows a "
              "Poisson distribution whose mean is the number of photoelectrons that these figures give. When today's session begins the paddle is {x} mm thick, and the muons have not begun to arrive.",
              "What is the probability that the paddle gives no photoelectron for a muon, counting the paddle as it stands while the muons cross it?",
              "probability that the paddle gives no photoelectron", "1",
              "A separate paddle B in another beam has a probability {v} of giving no photoelectron, but it is unrelated to this scintillator.",
              "A reference paddle B has a probability {v} of giving no photoelectron.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scintillation.", "W", equivalent="1", formats={"dE": ".3g", "x": ".3g", "Y": ".3g", "f": ".3g"}),
        ("x", 1.3), _solve_paddle_zero_probability, 4,
        "the mean number of photoelectrons from the energy deposited, and the probability of a count of zero from the Poisson distribution, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"dE": 2.0, "x": 4.0, "Y": 10.0, "f": 4.0e-4},
                   {"dE": 1.9, "x": 5.0, "Y": 9.0, "f": 4.5e-4},
                   {"dE": 2.1, "x": 3.0, "Y": 11.0, "f": 5.0e-4},
                   {"dE": 2.0, "x": 6.0, "Y": 8.0, "f": 3.5e-4}))


def s577_reactor_antineutrino_interactions() -> Structure:
    return Structure(
        "S577", "Number of antineutrino interactions recorded by a liquid-scintillator detector near a reactor during an exposure", "particle physics",
        "reactor_antineutrino_inverse_beta_event_count_flux_inverse_square_free_proton_number_exposure_efficiency_exposure_prolonged",
        (_in("F", "rate", "1/s", "number of fissions in the reactor core each second", 9.0e19, (5.0e19, 1.5e20)),
         _in("nv", "ratio", "1", "mean number of antineutrinos emitted in one fission", 6.0, (5.5, 6.5), provenance="assumed"),
         _in("d", "length", "m", "distance from the core to the detector", 25.0, (15.0, 60.0)),
         _in("sg", "cross_section", "cm^2", "mean cross-section of inverse beta decay for one free proton", 6.0e-43, (5.5e-43, 6.5e-43), provenance="assumed"),
         _in("h", "ratio", "1", "fraction of the mass of the scintillator that is free protons", 0.13, (0.12, 0.14)),
         _in("mp", "mass", "kg", "mass of a proton, a stated constant", 1.673e-27, (1.67e-27, 1.68e-27), provenance="assumed"),
         _in("eps", "ratio", "1", "fraction of the interactions that the detector records", 0.70, (0.5, 0.9)),
         _in("M", "mass", "kg", "mass of the scintillator in the detector", 800.0, (400.0, 1500.0)),
         _in("t", "time", "d", "length of the exposure that is planned when today's session begins", 5.0, (2.0, 20.0)),
         _co("Nn", "rate", "1/s", "number of antineutrinos emitted by the core each second", "nv*F"),
         _co("Ph", "fluence_rate", "1/(cm^2*s)", "number of antineutrinos crossing each square centimetre at the detector each second", "Nn/(4*pi*d**2)"),
         _co("Np", "count", "1", "number of free protons in the detector", "M*h/mp"),
         _co("Rr", "rate", "1/s", "number of interactions in the detector each second", "Ph*sg*Np"),
         _co("Ne", "count", "thousand", "number of interactions recorded during the exposure", "eps*Rr*t")),
        "Ne",
        (Assumption("A-flux", "The core is small beside its distance from the detector and emits the antineutrinos equally in all directions, so that the flux at the distance d is the number emitted per second over 4 pi d^2; no antineutrino is absorbed or lost on the way, "
                              "and oscillation is ignored; the fissions and the emission are constant for the whole exposure.", "modelling", ("F", "nv", "d")),
         Assumption("A-detect", "Only free protons take part, each with the stated mean cross-section, and the detector is small enough for the flux to be the same all through it and so weak that the beam is not weakened in it; the detector records the stated fraction of the interactions; "
                                "a further tank of the same scintillator joined to the detector at the same distance adds its mass to the mass of the scintillator, and the exposure ends when the plan says, so that a longer plan adds its time to the exposure.", "boundary_condition", ("sg", "h", "mp", "eps", "M", "t"))),
        _spec("A liquid-scintillator detector stands {d} m from the core of a reactor in which {F} fissions take place every second, a number that stays constant, and in each fission a mean of {nv} antineutrinos is emitted. The core is small beside that distance and emits the antineutrinos equally in all "
              "directions, none is absorbed or lost on the way to the detector, and oscillation is ignored. An antineutrino can be detected only by inverse beta decay on a free proton, with a mean cross-section of {sg} cm² for each free proton; a fraction {h} of the mass of the scintillator is free "
              "protons, each of mass {mp} kg. The detector is small enough for the flux to be the same all through it, and the flux is so weak that it is not weakened inside the detector, and the detector records a fraction {eps} of the interactions. The detector holds {M} kg of scintillator, and "
              "when today's session begins the exposure has not started and is planned to last {t} d.",
              "How many interactions does the detector record over the whole exposure, counting the exposure as it stands while it lasts?",
              "number of interactions recorded by the detector", "thousand",
              "A separate detector B at another reactor has recorded {v} {u} of interactions, but it is unrelated to this core.",
              "A reference detector B has recorded {v} {u} of interactions.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the interactions.", "W", equivalent="million",
              formats={"F": ".3g", "nv": ".3g", "d": ".3g", "sg": ".3g", "h": ".3g", "mp": ".4g", "eps": ".3g", "M": ".4g", "t": ".3g"}),
        ("t", 1.3), _solve_reactor_events, 9,
        "the flux at the detector as the emitted number over the area of the sphere, the free protons from the mass, and the number of interactions from dN/dt = efficiency x flux x cross-section x protons integrated numerically over the exposure, instead of the closed product",
        solver_rel_tol=1e-9,
        instances=({"F": 9.0e19, "nv": 6.0, "d": 25.0, "sg": 6.0e-43, "h": 0.13, "mp": 1.673e-27, "eps": 0.70, "M": 800.0, "t": 5.0},
                   {"F": 7.0e19, "nv": 6.0, "d": 20.0, "sg": 6.0e-43, "h": 0.12, "mp": 1.673e-27, "eps": 0.65, "M": 600.0, "t": 4.0},
                   {"F": 1.1e20, "nv": 5.8, "d": 30.0, "sg": 6.2e-43, "h": 0.13, "mp": 1.673e-27, "eps": 0.75, "M": 1000.0, "t": 6.0},
                   {"F": 8.0e19, "nv": 6.0, "d": 40.0, "sg": 5.9e-43, "h": 0.14, "mp": 1.673e-27, "eps": 0.80, "M": 1200.0, "t": 8.0}))


def s578_stopped_muon_decays_in_a_time_window() -> Structure:
    return Structure(
        "S578", "Number of muon decays registered in a time window after the stop of each muon in a target during a run", "particle physics",
        "stopped_muon_decay_time_window_exponential_survival_difference_between_opening_and_closing_window_widened",
        (_in("Rs", "rate", "1/s", "number of muons that stop in the target each second", 150.0, (50.0, 500.0)),
         _in("T", "time", "h", "length of the run", 2.0, (1.0, 5.0)),
         _in("tau", "time", "μs", "mean lifetime of a muon at rest, a stated constant", 2.197, (2.19, 2.20), provenance="assumed"),
         _in("t0", "time", "μs", "time after its stop at which the window opens for a muon", 0.40, (0.2, 1.0)),
         _in("w", "time", "μs", "length of the window when today's session begins", 2.0, (1.0, 4.0)),
         _in("eps", "ratio", "1", "fraction of the decays inside the window that the detector registers", 0.60, (0.4, 0.8)),
         _co("Ns", "count", "1", "number of muons that stop in the target during the run", "Rs*T"),
         _co("p1", "probability", "1", "fraction of the stopped muons that have not decayed when the window opens", "exp(-t0/tau)"),
         _co("p2", "probability", "1", "fraction of the stopped muons that have not decayed when the window closes", "exp(-(t0 + w)/tau)"),
         _co("Nd", "count", "thousand", "number of decays registered during the run", "eps*Ns*(p1 - p2)")),
        "Nd",
        (Assumption("A-decay", "The stopped muons are positive and decay by the law of exponential decay with the stated mean lifetime, each measured from its own stop; the muons stop at the constant rate for the whole run, each is followed until it decays "
                               "even if that comes after the end of the run, and none is lost in any other way.", "modelling", ("Rs", "T", "tau")),
         Assumption("A-window", "For every stopped muon the detector measures the time from the stop to the decay and registers the decay with the stated efficiency only if that time lies inside the window, which opens at the stated time after the stop and closes after the length of the window; "
                                "a later closing, the opening staying where it is, adds its time to the length of the window.", "boundary_condition", ("t0", "w", "eps"))),
        _spec("Positive muons stop in a target at a constant rate of {Rs} per second throughout a run that lasts {T} h. A stopped muon decays by the law of exponential decay with a mean lifetime of {tau} μs measured from its own stop, no muon is lost in any other way, and every muon is followed until it decays, "
              "even if its decay comes after the end of the run. For each stopped muon a detector measures the time from the stop to the decay, and it registers the decay, with a probability {eps}, if that time lies inside a window that opens {t0} μs after the stop and has a length of {w} μs when today's session begins; "
              "it registers no other decay. The run has not started when today's session begins.",
              "How many decays does the detector register in all during the run, counting the window as it stands while the run lasts?",
              "number of decays registered by the detector", "thousand",
              "A separate detector B in another hall has registered {v} {u} of decays, but it is unrelated to this target.",
              "A reference detector B has registered {v} {u} of decays.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the decays.", "Hz", equivalent="million",
              formats={"Rs": ".3g", "T": ".3g", "tau": ".4g", "t0": ".3g", "w": ".3g", "eps": ".3g"}),
        ("w", 1.3), _solve_muon_window, 6,
        "the survivors from the decay equation dS/dt = -S/tau integrated numerically to the opening and to the closing of the window, the registered decays being the efficiency times the stops times their difference, instead of the closed exponentials",
        solver_rel_tol=1e-8,
        instances=({"Rs": 150.0, "T": 2.0, "tau": 2.197, "t0": 0.40, "w": 2.0, "eps": 0.60},
                   {"Rs": 200.0, "T": 1.5, "tau": 2.197, "t0": 0.50, "w": 2.5, "eps": 0.55},
                   {"Rs": 100.0, "T": 3.0, "tau": 2.197, "t0": 0.30, "w": 1.5, "eps": 0.65},
                   {"Rs": 250.0, "T": 1.0, "tau": 2.20, "t0": 0.60, "w": 3.0, "eps": 0.50}))


def s579_proton_recoil_energy_in_elastic_scattering() -> Structure:
    return Structure(
        "S579", "Kinetic energy of the recoil proton in elastic scattering of a proton beam from a hydrogen target, at the angle of a detector arm", "particle physics",
        "relativistic_elastic_proton_proton_scattering_recoil_kinetic_energy_at_laboratory_angle_detector_arm_swung",
        (_in("T", "energy", "GeV", "kinetic energy of each proton of the beam", 6.0, (2.0, 20.0)),
         _in("m", "energy", "MeV", "rest energy of the proton, a stated constant", 938.27, (938.0, 938.6), provenance="assumed"),
         _in("th", "angle", "deg", "angle between the line of the detector arm and the beam when today's session begins", 20.0, (10.0, 45.0)),
         _co("pc", "energy", "GeV", "momentum of a beam proton times the speed of light", "sqrt(T*(T + 2*m))"),
         _co("S", "energy", "GeV", "sum of the total energy of a beam proton and the rest energy of the target proton", "T + 2*m"),
         _co("pk", "energy", "GeV", "component of the momentum of a beam proton along the line of the detector arm times the speed of light", "pc*cos(th)"),
         _co("Tr", "energy", "MeV", "kinetic energy of the recoil proton that goes along the line of the detector arm", "2*m*pk**2/(S**2 - pk**2)")),
        "Tr",
        (Assumption("A-elastic", "The collision is elastic, between a beam proton and a free proton of the target at rest, so that the total energy and the momentum are conserved with two protons in the final state; the protons move as relativistic mechanics requires, "
                                 "and the recoil proton that is detected is the target proton, whose line of travel is along the arm.", "modelling", ("T", "m")),
         Assumption("A-arm", "The detector arm lies in the plane of the scattering through the target and the beam, and its angle is measured from the beam; swinging it farther away from the beam adds the angle to the angle between its line and the beam, "
                             "the beam and the target staying where they are.", "boundary_condition", ("th",))),
        _spec("A beam of protons, each with a kinetic energy of {T} GeV, strikes a hydrogen target in which the protons are free and at rest, and the protons scatter elastically from each other, moving as relativistic mechanics requires, with the rest energy of a proton {m} MeV. A detector arm, in the plane "
              "of the scattering, collects the target proton that recoils along the line of the arm, which makes an angle of {th} degrees with the beam when today's session begins, and the beam is not yet switched on.",
              "What is the kinetic energy of the recoil proton that the detector arm collects, counting the arm where it points while the beam strikes the target?",
              "kinetic energy of the recoil proton", "MeV",
              "A separate proton B in another target recoils with {v} {u}, but it is unrelated to this beam.",
              "A reference proton B recoils with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scattering.", "W", equivalent="GeV", formats={"T": ".3g", "m": ".5g", "th": ".3g"}),
        ("th", 1.3), _solve_pp_recoil, 3,
        "the recoil momentum found as the non-trivial root of the conservation of energy with the scattered proton at the beam momentum minus the recoil momentum, and the recoil kinetic energy from it, instead of the closed expression",
        solver_rel_tol=1e-8,
        instances=({"T": 6.0, "m": 938.27, "th": 20.0},
                   {"T": 4.0, "m": 938.27, "th": 25.0},
                   {"T": 10.0, "m": 938.27, "th": 15.0},
                   {"T": 8.0, "m": 938.3, "th": 30.0}))


def s580_neutral_pion_photon_shower_separation() -> Structure:
    return Structure(
        "S580", "Separation of the two photon showers on a calorimeter plane when a neutral pion in flight decays into two photons of equal energy", "particle physics",
        "neutral_pion_two_photon_decay_equal_energy_photons_smallest_opening_angle_separation_on_plane_calorimeter_moved_back",
        (_in("T", "energy", "GeV", "kinetic energy of the neutral pion", 2.0, (1.0, 5.0)),
         _in("m", "energy", "MeV", "rest energy of the neutral pion, a stated constant", 134.98, (134.5, 135.5), provenance="assumed"),
         _in("d", "length", "m", "distance from the point where the pion decays to the calorimeter plane when today's session begins", 3.0, (1.5, 6.0)),
         _co("E", "energy", "GeV", "total energy of the pion", "T + m"),
         _co("sh", "ratio", "1", "sine of half the angle between the two photons", "m/E"),
         _co("ta", "ratio", "1", "tangent of half the angle between the two photons", "sh/sqrt(1 - sh**2)"),
         _co("sp", "length", "cm", "separation of the two photon showers on the calorimeter plane", "2*d*ta")),
        "sp",
        (Assumption("A-decay", "The neutral pion decays into two photons in a decay in which they carry equal energies, which are therefore emitted at equal angles on opposite sides of the line of flight of the pion; the pion moves as relativistic mechanics requires and decays at a point on its line, "
                               "and the photons travel in straight lines.", "modelling", ("T", "m")),
         Assumption("A-plane", "The calorimeter plane is flat and perpendicular to the line of flight of the pion, and each photon makes a shower at the point where it strikes the plane; moving the plane farther back along the line adds the stretch to the distance from the decay point, "
                               "the pion and its decay staying where they are.", "boundary_condition", ("d",))),
        _spec("A neutral pion of rest energy {m} MeV and kinetic energy {T} GeV, moving as relativistic mechanics requires, decays in flight into two photons that carry equal energies, so that they leave on opposite sides of the line of flight of the pion at equal angles to it, and each photon travels "
              "on in a straight line. A flat calorimeter plane perpendicular to the line of flight of the pion makes a shower at each point where a photon strikes it. When today's session begins the plane is {d} m from the point where the pion decays, and the pion beam is not yet switched on.",
              "What is the separation of the two photon showers on the calorimeter plane, counting the plane where it is while the pion decays?",
              "separation of the two photon showers on the calorimeter plane", "cm",
              "A separate shower B in another calorimeter lies {v} {u} from its neighbour, but it is unrelated to this pion.",
              "A reference shower B lies {v} {u} from its neighbour.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="mm", formats={"T": ".3g", "m": ".5g", "d": ".3g"}),
        ("d", 1.3), _solve_pion_shower_separation, 3,
        "the two photons as the boost along the line of flight of two photons that leave the rest frame of the pion at right angles to it, with the transverse offset at the plane from the ratio of the transverse to the longitudinal momentum, instead of the closed expression through the half-angle",
        solver_rel_tol=1e-8,
        instances=({"T": 2.0, "m": 134.98, "d": 3.0},
                   {"T": 3.0, "m": 134.98, "d": 2.5},
                   {"T": 1.5, "m": 134.98, "d": 4.0},
                   {"T": 4.0, "m": 135.0, "d": 5.0}))


ALL = (s571_collider_events_recorded_in_a_run, s572_gas_cherenkov_threshold_momentum, s573_straw_tube_collected_charge, s574_kaon_pion_arrival_time_difference, s575_cherenkov_ring_radius_on_a_plane,
       s576_scintillator_paddle_zero_photoelectron_probability, s577_reactor_antineutrino_interactions, s578_stopped_muon_decays_in_a_time_window, s579_proton_recoil_energy_in_elastic_scattering, s580_neutral_pion_photon_shower_separation)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S571": "introductory", "S572": "introductory", "S573": "introductory", "S574": "intermediate", "S575": "intermediate",
    "S576": "intermediate", "S577": "upper-university", "S578": "upper-university", "S579": "upper-university", "S580": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S571": _plan(
        "S571",
        "The events produced in a period of data taking at constant luminosity are the luminosity times the cross-section times the length of the period; the detector records a fraction of them. Find the events produced, then the events recorded.",
        {"Ng": ("Events produced, N = L sigma t", "The rate of production is the luminosity times the cross-section, and it acts for the planned time."),
         "Nr": ("Events recorded, Nr = eps N", "The detector records the stated fraction of the events produced.")},
        "A longer period of data taking records more events in proportion to its length."),
    "S572": _plan(
        "S572",
        "The refractive index is n = 1 + kn P; light is given when the speed of the pion exceeds c/n, so the threshold is where beta = 1/n, that is p c = mc^2/sqrt(n^2 - 1). Find the excess of the index, then the threshold momentum.",
        {"dn": ("Excess of the index, dn = kn P", "The refractivity is proportional to the pressure of the gas."),
         "pc": ("Threshold momentum, p c = mc^2/sqrt(2 dn + dn^2)", "At threshold beta = 1/n, so gamma beta = 1/sqrt(n^2 - 1), and n^2 - 1 = 2 dn + dn^2.")},
        "More gas raises the pressure and the index, so the pion needs less momentum to go faster than the light in the gas."),
    "S573": _plan(
        "S573",
        "The energy lost along the whole length of the tube makes ion pairs at the mean energy per pair, and the gas gain multiplies each freed electron before it is collected with its charge e. Find the number of pairs, then the charge.",
        {"Np": ("Mean number of ion pairs, Np = dE x/W", "The energy deposited over the active length divided by the mean energy needed for one pair."),
         "Q": ("Charge collected, Q = G Np e", "Each pair frees one electron, the gain multiplies it by G, and each electron carries the charge e.")},
        "A longer tube collects more charge in proportion to its length, because the particle deposits more energy in it."),
    "S574": _plan(
        "S574",
        "For the same momentum the speed is beta = pc/sqrt((pc)^2 + (mc^2)^2); the time over a path L is L/(beta c); the kaon is slower, and the delay is the difference of the two times. Find the two speeds, then the delay.",
        {"bp": ("Speed of the pion, beta = pc/sqrt((pc)^2 + (mpi c^2)^2)", "From E^2 = (pc)^2 + (mc^2)^2 and beta = pc/E."),
         "bk": ("Speed of the kaon, beta = pc/sqrt((pc)^2 + (mK c^2)^2)", "The same relation with the rest energy of the kaon."),
         "dt": ("Delay, dt = (L/c)(1/beta_K - 1/beta_pi)", "The time over the path is the length over the speed, and the delay is the kaon time minus the pion time.")},
        "A longer flight path lets the slower kaon fall farther behind, so the delay grows in proportion to the path."),
    "S575": _plan(
        "S575",
        "The light is in a cone about the line of the pion with cos(theta) = 1/(n beta); the ring on a plane at a distance d has the radius d tan(theta). Find the speed of the pion, the cosine of the cone angle, then the radius.",
        {"b": ("Speed of the pion, beta = pc/sqrt((pc)^2 + (mc^2)^2)", "From E^2 = (pc)^2 + (mc^2)^2 and beta = pc/E."),
         "ct": ("Cosine of the cone angle, cos(theta) = 1/(n beta)", "The Cherenkov law for a particle faster than the light in the radiator."),
         "r": ("Radius of the ring, r = d tan(theta)", "The light goes on in straight lines in a cone, so the ring on a plane at the distance d has this radius, with tan = sqrt(1 - cos^2)/cos.")},
        "A longer expansion region lets the cone spread farther, so the radius of the ring grows in proportion to the distance."),
    "S576": _plan(
        "S576",
        "The energy deposited is the loss rate times the thickness; the mean number of photoelectrons is that energy times the light yield times the stated fraction; the probability of none from a Poisson distribution is exp(-mean). Find the energy, the mean, then the probability.",
        {"Ed": ("Energy deposited, E = dE x", "The muon loses energy at a constant rate along the thickness of the paddle."),
         "Npe": ("Mean photoelectrons, N = E Y f", "The photons made are E times the yield, and the fraction f of them give a photoelectron."),
         "P0": ("Probability of none, P0 = exp(-N)", "A Poisson distribution gives the probability of a count of zero as exp(-mean).")},
        "A thicker paddle deposits more energy, raising the mean number of photoelectrons, so the probability of none falls exponentially."),
    "S577": _plan(
        "S577",
        "The antineutrinos emitted each second spread over a sphere, giving the flux at the detector; the interactions each second are the flux times the cross-section times the number of free protons; the recorded number is the fraction recorded times that rate times the exposure. Find the emission rate, the flux, the number of free protons, the interaction rate, then the number recorded.",
        {"Nn": ("Emission rate of antineutrinos, Nn = nv F", "The fissions each second times the mean number of antineutrinos in one fission."),
         "Ph": ("Flux, Phi = Nn/(4 pi d^2)", "The emission is equal in all directions and none is lost, so the flux is the number emitted over the area of the sphere."),
         "Np": ("Free protons, Np = M h/mp", "The mass of the free protons over the mass of one proton."),
         "Rr": ("Interaction rate, R = Phi sigma Np", "Each free proton interacts at the rate flux times cross-section, and the flux is unweakened."),
         "Ne": ("Recorded interactions, N = eps R t", "The recorded fraction of the interactions in the exposure.")},
        "A longer exposure records more interactions in proportion to its length."),
    "S578": _plan(
        "S578",
        "The muons that stop in the run are the rate times the length of the run; each decays at the time given by the exponential law, so the fraction that decays inside the window is exp(-t0/tau) - exp(-(t0 + w)/tau); the registered decays are the efficiency times the stops times that fraction. Find the stops, the survivors at the opening and at the closing, then the registered decays.",
        {"Ns": ("Stopped muons in the run, Ns = Rs T", "The constant rate of stops acts for the whole run."),
         "p1": ("Survivors at the opening, p1 = exp(-t0/tau)", "The exponential law of decay, measured from the stop."),
         "p2": ("Survivors at the closing, p2 = exp(-(t0 + w)/tau)", "The same law at the later time."),
         "Nd": ("Registered decays, Nd = eps Ns (p1 - p2)", "The fraction that decays inside the window is the difference of the survivors, and the detector registers the stated fraction of them.")},
        "A later closing of the window lets in more of the decays, so the number grows but approaches the limit of the whole fraction that survives to the opening."),
    "S579": _plan(
        "S579",
        "For elastic scattering from a proton at rest the recoil proton at the laboratory angle theta has the kinetic energy 2 m (p c cos theta)^2 / ((E + m)^2 - (p c cos theta)^2), with E + m = T + 2 m. Find the momentum of the beam proton, the sum E + m, the momentum along the arm, then the kinetic energy.",
        {"pc": ("Beam momentum, p c = sqrt(T (T + 2 m))", "From E^2 = (pc)^2 + m^2 with E = T + m."),
         "S": ("Sum of the energies, E + m = T + 2 m", "The total energy of the beam proton plus the rest energy of the target proton."),
         "pk": ("Momentum along the arm, p c cos(theta)", "The component of the beam momentum along the line of the recoil."),
         "Tr": ("Recoil energy, Tr = 2 m (pk)^2/((E + m)^2 - (pk)^2)", "From the conservation of energy and momentum for the elastic collision, written in terms of the component of the beam momentum along the recoil.")},
        "Swinging the arm farther from the beam makes the recoil proton lose energy, since the proton that recoils at a larger angle takes less of the energy of the beam."),
    "S580": _plan(
        "S580",
        "Two photons of equal energy E/2 from a pion of rest energy m and total energy E leave at equal angles of half-angle alpha with sin(alpha) = m/E; the showers on a plane at a distance d from the decay point are 2 d tan(alpha) apart. Find the total energy, the sine of the half-angle, its tangent, then the separation.",
        {"E": ("Total energy of the pion, E = T + m", "The kinetic energy plus the rest energy."),
         "sh": ("Sine of the half-angle, sin(alpha) = m/E", "From m^2 = 2 E1 E2 (1 - cos(2 alpha)) with E1 = E2 = E/2."),
         "ta": ("Tangent of the half-angle, tan(alpha) = sin/sqrt(1 - sin^2)", "The tangent from the sine."),
         "sp": ("Separation, s = 2 d tan(alpha)", "Each photon goes in a straight line to the plane at the distance d, with the transverse offset d tan(alpha), on opposite sides.")},
        "A plane farther back lets the two photons spread farther apart, so the separation grows in proportion to the distance."),
}
