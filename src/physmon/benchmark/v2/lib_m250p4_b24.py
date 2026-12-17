"""M500 phase 4, batch b24: ten new DECOY-v2 structures S631 to S640 in special relativity (the distance between two wire scanners in the rest frame of an electron beam, the laboratory lifetime of pions that pass a momentum slit, the wavelength of laser light in the rest frame of an ion beam, the wavelength of the forward radiation of an electron beam in a weak undulator, the force of a pulsed electron beam on its dump, the number of revolutions that a muon makes in one laboratory lifetime in a storage ring, the share of the particles of an asymmetric collider that decay before a detector plane, the Doppler-shifted Lyman-alpha line of a hydrogen beam seen by a detector arm, the spots of the two electrons of a symmetric elastic collision on a screen, and the proper time of a muon that crosses a flight tube), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b21.py` to `lib_m250p4_b23.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the contracted distance from the speed obtained through the momentum; the mean lifetime from the total energy of the pion; the frequency of the light in the rest frame by the Lorentz transformation of the wave vector; the wavelength from the spacing of the crests that an electron leaves behind; the momentum from the total energy; the revolution period from the cyclotron frequency exact in the total energy; the speed of the centre-of-momentum frame as the total momentum over the total energy; the line from the aberration of the photon from the frame of the atom to the laboratory; the angle of the outgoing electrons by root finding on the balance of momentum; the proper time as the integral of the contracted time of flight), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (the frame of every quantity, the exact relativistic formulas, the vacuum, the absence of energy loss, the electrons that start from rest, the free electrons at rest in the foil, the equal sharing of the energy, the weak undulator whose sideways motion is negligible, the momentum that the dump takes up, the products that have no momentum in the centre-of-momentum frame, the stated rest masses, rest energies, the charge and the speed of light) is stated in the problem text, and every numeral of the text is an input.

Special relativity is the topic: length contraction, time dilation, the relativistic Doppler effect, energy and momentum, and elastic collisions. Every quantity that an R sentence changes belongs to an object in a laboratory that can be changed and changed back (a distance along a beam line, a magnet current, a laser wavelength setting, an accelerating potential difference, a pulse current, the distance of a plane or a screen, the angle of a detector arm, the length of a flight tube). The batch avoids the programs of S81 (proper lifetime from the flight distance), S86 (speed from the kinetic energy), S244 (annihilation in flight), S249 (cyclotron frequency), S250 (Bragg angle of electrons), S277 (survival in a decay tube), S278 (threshold), S279 (transverse Doppler shift of a rotor), S381 to S390 and S571 to S580.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S631, S633, S640 introductory (two relations); S632, S634, S639 intermediate (three relations); S635, S636, S637, S638 upper-university (four or more relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, mass, time = dm.UNITS["m"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim
    current = dm.UNITS["A"].dim
    volt = dm.UNITS["V"].dim
    tesla = dm.UNITS["T"].dim
    extra = (("MV", volt, 1e6),
             ("ps", time, 1e-12),
             ("T/A", tesla / current, 1.0),
             ("kg*m/s", mass * length / time, 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _c(unit: str = "m/s", value: float = 2.998e8, domain: tuple[float, float] = (2.99e8, 3.0e8)):
    return _in("c", "speed", unit, "speed of light, a stated constant", value, domain, provenance="assumed")


def _e():
    return _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.6e-19, 1.61e-19), provenance="assumed")


def _me():
    return _in("me", "mass", "kg", "rest mass of the electron, a stated constant", 9.109e-31, (9.1e-31, 9.12e-31), provenance="assumed")


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_scanner_distance(c, e, me, u, d):
    # The speed from the momentum of the electron, beta = p c/(T + m c^2) with (p c)^2 = T^2 + 2 T m c^2; the contracted distance d sqrt(1 - beta^2).
    t = e * u
    mc2 = me * c * c
    pc = math.sqrt(t * t + 2.0 * t * mc2)
    beta = pc / (t + mc2)
    return float(d * math.sqrt(1.0 - beta * beta))


def _solve_pion_lifetime(c, e, mpi, tau0, kap, rho, cur):
    # The momentum from the field and the radius, the total energy E = sqrt((p c)^2 + (m c^2)^2), the Lorentz factor as E over the rest energy.
    p = e * kap * cur * rho
    energy = math.sqrt((p * c) ** 2 + (mpi * c * c) ** 2)
    return float(energy / (mpi * c * c) * tau0)


def _solve_ion_wavelength(c, v, lam):
    # The wave four-vector of the laser light in the laboratory, (omega, k) with k pointing against the velocity of the ions, Lorentz transformed to the
    # frame of the ions: omega' = gamma (omega - v k_x); the wavelength is c over the frequency there.
    gamma = 1.0 / math.sqrt(1.0 - (v / c) ** 2)
    omega = 2.0 * math.pi * c / lam
    kx = -omega / c
    omega_ion = gamma * (omega - v * kx)
    return float(2.0 * math.pi * c / omega_ion)


def _solve_undulator_wavelength(c, e, me, u, lu):
    # The speed from the total energy; the electron emits a crest each time it has advanced one period, so successive crests leave a time lu/(beta c)
    # apart and are separated along the axis by c times that time less the distance the electron has gone.
    mc2 = me * c * c
    total = e * u + mc2
    beta = math.sqrt(total * total - mc2 * mc2) / total
    dt = lu / (beta * c)
    return float(c * dt - lu)


def _solve_dump_force(c, e, me, u, cur):
    # The momentum from the total energy, p c = sqrt(E^2 - (m c^2)^2); the force as the momentum delivered per second, the number of electrons per second
    # (the current over the charge) times the momentum of one.
    mc2 = me * c * c
    total = e * u + mc2
    p = math.sqrt(total * total - mc2 * mc2) / c
    return float(cur / e * p)


def _solve_ring_turns(c, e, mmu, tau0, kap, ring, cur):
    # The momentum e B R, the total energy, the exact angular frequency of the orbit omega = e B c^2/E, so that the revolution time is 2 pi/omega; the laboratory
    # lifetime is E/(m c^2) tau0.
    b = kap * cur
    p = e * b * ring
    mc2 = mmu * c * c
    energy = math.sqrt((p * c) ** 2 + mc2 * mc2)
    omega = e * b * c * c / energy
    return float(energy / mc2 * tau0 / (2.0 * math.pi / omega))


def _solve_collider_fraction(c, mc2, e1, e2, tau, d):
    # The speed of the centre-of-momentum frame as the total momentum over the total energy; the decay length gamma beta c tau by time dilation; the share of
    # the particles that have decayed before the plane from the exponential law.
    p1 = math.sqrt(e1 * e1 - mc2 * mc2)
    p2 = math.sqrt(e2 * e2 - mc2 * mc2)
    beta = (p1 - p2) / (e1 + e2)
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    length = gamma * beta * c * tau
    return float(1.0 - math.exp(-d / length))


def _solve_lyman(c, e, mp, u, lam0, th):
    # The speed from the total energy; the photon is moved from the frame of the atom to the laboratory by the aberration of its direction and the Doppler
    # factor, E = gamma E' (1 + beta cos theta'), with cos theta' = (cos theta - beta)/(1 - beta cos theta) the emission direction in the frame of the atom.
    mc2 = mp * c * c
    total = e * u + mc2
    gamma = total / mc2
    beta = math.sqrt(total * total - mc2 * mc2) / total
    cos_rest = (math.cos(th) - beta) / (1.0 - beta * math.cos(th))
    return float(lam0 / (gamma * (1.0 + beta * cos_rest)))


def _solve_moller_separation(c, e, me, u, screen):
    # The angle of each outgoing electron by bracketing the balance of the momentum along the beam, 2 p' cos(theta) = p, with the energy shared equally, E' = (E + m c^2)/2.
    mc2 = me * c * c
    total = e * u + mc2
    p = math.sqrt(total * total - mc2 * mc2)
    shared = (total + mc2) / 2.0
    p_out = math.sqrt(shared * shared - mc2 * mc2)
    theta = brentq(lambda x: 2.0 * p_out * math.cos(x) - p, 0.0, math.pi / 2.0, xtol=1e-15, rtol=1e-15)
    return float(2.0 * screen * math.tan(theta))


def _solve_muon_proper_time(c, v, length):
    # The time of flight in the laboratory and the proper time as its integral weighted by the rate sqrt(1 - v^2/c^2) at which the clock of the muon runs.
    flight = length / v
    return float(flight * math.sqrt(1.0 - (v / c) ** 2))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s631_distance_between_wire_scanners_in_the_rest_frame_of_an_electron_beam() -> Structure:
    return Structure(
        "S631", "Distance between two wire scanners on an electron beam line, as measured in the frame in which the electrons are at rest", "special relativity",
        "length_contraction_lorentz_factor_from_gun_voltage_distance_between_scanners_in_electron_rest_frame_second_scanner_moved_out",
        (_c(), _e(), _me(),
         _in("U", "voltage", "kV", "potential difference through which the gun accelerates the electrons from rest", 300.0, (150.0, 500.0)),
         _in("d", "length", "m", "distance between the two scanners along the line in the laboratory when today's session begins", 2.40, (1.5, 4.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the electrons", "1 + e*U/(me*c**2)"),
         _co("Lp", "length", "m", "distance between the scanners in the frame in which the electrons are at rest", "d/gam")),
        "Lp",
        (Assumption("A-gun", "The electrons start from rest, gain exactly the kinetic energy e U, (gamma - 1) m c^2 in the relativistic form, and then fly at a constant speed along the axis of the evacuated line.", "modelling", ("e", "U", "me", "c")),
         Assumption("A-frame", "The scanners are at rest in the laboratory on the axis of the line; their distance in the frame of the electrons is the length d divided by gamma, measured at one instant of that frame.", "boundary_condition", ("d",))),
        _spec("An electron beam line stands in a laboratory, with its axis straight and its tube evacuated. A gun accelerates electrons from rest through the potential difference U = {U} kV, a kilovolt being a thousand volts; each electron gains the kinetic energy e U, with e = {e} C, and then flies at a constant speed straight down the line. "
              "An electron has the rest mass m = {me} kg, the speed of light is c = {c} m/s, and the kinetic energy of an electron is (γ − one) m c², where γ is the Lorentz factor, one divided by the square root of one less v²/c², for the speed v of the electron. "
              "Two wire scanners are fixed in the laboratory on the axis of the line, and the distance between them, measured along the line in the laboratory frame, is d, the distance of the downstream scanner from the upstream one. In the frame in which the electrons are at rest the scanners move past at the speed of the beam, and the distance between them there is measured at one instant of that frame, the same instant at both scanners; it is shorter than the distance in the laboratory by the factor one over γ. "
              "When today's session begins, the downstream scanner stands d = {d} m down the line from the upstream scanner, and the flight of the electron pulse has not started.",
              "What is the distance between the two scanners in the frame in which the electrons are at rest, counting the distance between the scanners in the laboratory as it stands while the flight lasts?",
              "distance between the two scanners in the frame of the electrons", "m",
              "A separate beam line B in another hall has scanners {v} {u} apart in the frame of its electrons, but it is unrelated to this line.",
              "A reference line B has scanners {v} {u} apart.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight.", "W", equivalent="cm",
              formats={"c": ".4g", "e": ".4g", "me": ".4g", "U": ".4g", "d": ".3g"}),
        ("d", 1.3), _solve_scanner_distance, 5,
        "the speed of the electrons from their momentum, beta = p c/(T + m c^2), and the contracted distance d sqrt(1 - beta^2), instead of the Lorentz factor taken from the kinetic energy and the division d/gamma",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 300.0, "d": 2.40},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 250.0, "d": 1.80},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 350.0, "d": 3.10},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 420.0, "d": 2.70}))


def s632_laboratory_lifetime_of_pions_that_pass_a_momentum_slit() -> Structure:
    return Structure(
        "S632", "Mean lifetime, in the laboratory frame, of charged pions that pass the slit of a bending magnet", "special relativity",
        "time_dilation_pion_momentum_from_magnet_field_and_arc_radius_lorentz_factor_laboratory_mean_lifetime_magnet_current_raised",
        (_c(), _e(),
         _in("mpi", "mass", "kg", "rest mass of the charged pion, a stated constant", 2.488e-28, (2.4e-28, 2.6e-28), provenance="assumed"),
         _in("tau0", "time", "ns", "mean lifetime of a pion in its own rest frame, a stated constant", 26.0, (25.0, 27.0), provenance="assumed"),
         _in("kap", "field_per_current", "T/A", "field of the bending magnet per ampere of coil current", 0.0300, (0.02, 0.04)),
         _in("rho", "length", "m", "radius of the arc that the pions follow from the magnet to the slit", 1.20, (0.8, 2.0)),
         _in("I", "current", "A", "current in the coil of the bending magnet when today's session begins", 45.0, (30.0, 70.0)),
         _co("xi", "ratio", "1", "momentum of a pion in units of its rest mass times c", "e*kap*I*rho/(mpi*c)"),
         _co("gam", "ratio", "1", "Lorentz factor of the pions", "sqrt(1 + xi**2)"),
         _co("tau", "time", "ns", "mean lifetime of the pions in the laboratory frame", "gam*tau0")),
        "tau",
        (Assumption("A-orbit", "A pion of charge e moves on a circular arc of radius rho in the uniform field B = kappa I, perpendicular to its velocity, in vacuum and with no energy loss, so that its momentum is exactly p = e B rho; the slit passes the pions that follow that arc.", "modelling", ("e", "kap", "I", "rho")),
         Assumption("A-dilation", "The mean lifetime of a moving pion, as timed by laboratory clocks from its production to its decay, is gamma times tau_0, gamma = sqrt(1 + (p/(m c))^2).", "boundary_condition", ("mpi", "tau0", "c"))),
        _spec("A beam of charged pions leaves a production target in a laboratory and enters the evacuated gap of a bending magnet. The field of the magnet is uniform, perpendicular to the beam and proportional to the current in its coil, with the field κ = {kap} T/A per ampere of that current; a tesla is the unit of magnetic field. "
              "A slit, fixed in the laboratory, passes the pions that have followed a circular arc of radius ρ = {rho} m in the field from the magnet to the slit, without any loss of energy; each pion has the charge e = {e} C, so that its momentum is p = e B ρ, exactly, where B is the field, and its rest mass is m = {mpi} kg. "
              "A pion at rest decays after the mean time τ₀ = {tau0} ns, a nanosecond being a billionth of a second; the mean time that a moving pion lives from its production to its decay, measured by laboratory clocks, is γ times τ₀, with γ the square root of one plus the square of p/(m c), where c = {c} m/s is the speed of light. "
              "When today's session begins, the coil carries the current I = {I} A, and the run has not started.",
              "What is the mean lifetime in the laboratory frame of the pions that pass the slit, counting the current in the coil as it stands while the run lasts?",
              "mean lifetime in the laboratory frame of the pions that pass the slit", "ns",
              "A separate pion beam B at another laboratory has a mean lifetime of {v} {u} in its frame, but it is unrelated to this beam.",
              "A reference beam B has a mean lifetime of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the run.", "W", equivalent="μs",
              formats={"c": ".4g", "e": ".4g", "mpi": ".4g", "tau0": ".3g", "kap": ".3g", "rho": ".3g", "I": ".3g"}),
        ("I", 1.3), _solve_pion_lifetime, 7,
        "the Lorentz factor as the total energy of the pion over its rest energy, with the total energy from the momentum, instead of the closed square root of one plus the square of p/(m c)",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "mpi": 2.488e-28, "tau0": 26.0, "kap": 0.0300, "rho": 1.20, "I": 45.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mpi": 2.488e-28, "tau0": 26.0, "kap": 0.0250, "rho": 1.50, "I": 40.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mpi": 2.488e-28, "tau0": 26.0, "kap": 0.0350, "rho": 1.00, "I": 55.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mpi": 2.488e-28, "tau0": 26.0, "kap": 0.0300, "rho": 1.60, "I": 35.0}))


def s633_wavelength_of_laser_light_in_the_rest_frame_of_an_ion_beam() -> Structure:
    return Structure(
        "S633", "Wavelength of laser light in the frame in which the ions of a head-on ion beam are at rest", "special relativity",
        "relativistic_doppler_head_on_ion_beam_laser_wavelength_in_ion_rest_frame_exact_factor_laser_tuned_longer",
        (_c("km/s", 2.998e5, (2.99e5, 3.0e5)),
         _in("v", "speed", "km/s", "speed of the ions in the laboratory frame, directed toward the laser", 90000.0, (60000.0, 120000.0)),
         _in("lam", "length", "nm", "vacuum wavelength of the laser light in the laboratory frame when today's session begins", 600.0, (400.0, 900.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the ions", "1/sqrt(1 - v**2/c**2)"),
         _co("lamp", "length", "nm", "wavelength of the laser light in the frame in which the ions are at rest", "lam/(gam*(1 + v/c))")),
        "lamp",
        (Assumption("A-doppler", "The light is a plane wave in vacuum travelling along the axis against the velocity of the ions; its frequency in the frame of the ions is gamma (1 + v/c) times its laboratory frequency, and the wavelength in each frame is c over the frequency in that frame.", "modelling", ("c", "v")),
         Assumption("A-beam", "The ions fly straight and at a constant speed along the axis toward the laser, the beam and the light being head-on and the line evacuated.", "boundary_condition", ("lam",))),
        _spec("In a laboratory, a laser sends a beam of light of vacuum wavelength λ = {lam} nm, a nanometre being a billionth of a metre, along the axis of a straight evacuated beam line toward an ion source, and a beam of ions flies along the same axis toward the laser, head-on to the light, at the constant speed v = {v} km/s in the laboratory frame, a kilometre being a thousand metres. "
              "The speed of light is c = {c} km/s. In the frame in which the ions are at rest, the frequency of the light is γ times (one plus v/c) times its frequency in the laboratory, exactly, where γ is one divided by the square root of one less v²/c², and in each frame the wavelength is the speed of light divided by the frequency in that frame. "
              "When today's session begins, the laser is set to the wavelength λ, and the measurement of the absorption of its light by the ions has not started.",
              "What wavelength does the laser light have in the frame in which the ions are at rest, counting the wavelength of the laser as it stands while the measurement lasts?",
              "wavelength of the laser light in the frame of the ions", "nm",
              "A separate laser B at another bench has a wavelength of {v} {u} in its ion frame, but it is unrelated to this laser.",
              "A reference laser B has a wavelength of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the measurement.", "W", equivalent="μm",
              formats={"c": ".4g", "v": ".4g", "lam": ".4g"}),
        ("lam", 1.3), _solve_ion_wavelength, 3,
        "the wave four-vector of the light Lorentz transformed to the frame of the ions, instead of the closed Doppler factor over the Lorentz factor",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e5, "v": 90000.0, "lam": 600.0},
                   {"c": 2.998e5, "v": 75000.0, "lam": 580.0},
                   {"c": 2.998e5, "v": 105000.0, "lam": 640.0},
                   {"c": 2.998e5, "v": 80000.0, "lam": 560.0}))


def s634_forward_wavelength_of_the_radiation_of_electrons_in_a_weak_undulator() -> Structure:
    return Structure(
        "S634", "Wavelength of the radiation that fast electrons send forward along the axis of a weak undulator", "special relativity",
        "undulator_forward_wavelength_period_times_one_over_beta_minus_one_gamma_from_gun_voltage_second_section_switched_on",
        (_c(), _e(), _me(),
         _in("U", "voltage", "kV", "potential difference through which the main section of the accelerating column raises the electrons from rest when today's session begins", 500.0, (300.0, 800.0)),
         _in("lu", "length", "cm", "period of the undulator", 3.00, (2.0, 5.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the electrons", "1 + e*U/(me*c**2)"),
         _co("bet", "ratio", "1", "speed of the electrons in units of the speed of light", "sqrt(1 - 1/gam**2)"),
         _co("lam", "length", "mm", "wavelength of the radiation sent forward along the axis", "lu*(1 - bet)/bet")),
        "lam",
        (Assumption("A-undulator", "The field is so weak that the sideways motion of the electrons is negligible: they fly straight along the axis at the constant speed beta c, and each electron emits one crest of radiation forward along the axis each time it has advanced by one period.", "modelling", ("lu",)),
         Assumption("A-crests", "A crest travels along the axis at the speed of light in vacuum; the wavelength is the distance between neighbouring crests along the axis at one instant of the laboratory frame, lu (1 - beta)/beta.", "boundary_condition", ("c", "e", "me", "U"))),
        _spec("A beam of electrons is accelerated from rest through the potential difference U of the main section of an accelerating column, in vacuum and without loss, and then flies at a constant speed along the axis of a weak undulator, a row of magnets of alternating polarity with the period λᵤ = {lu} cm along the axis, a centimetre being a hundredth of a metre. "
              "A potential difference of U = {U} kV, a kilovolt being a thousand volts, gives each electron the kinetic energy e U, with e = {e} C, equal to (γ − one) m c² for the rest mass m = {me} kg of the electron, γ being one divided by the square root of one less β², and β the speed of the electron in units of the speed of light c = {c} m/s. "
              "The field of the undulator is so weak that the sideways motion of the electrons is negligible: each electron flies straight along the axis at the speed β c and sends one crest of its radiation forward along the axis each time it has advanced by one period. "
              "A crest travels along the axis in vacuum at the speed c, and the wavelength of the radiation is the distance between neighbouring crests along the axis at one instant of the laboratory frame. "
              "When today's session begins, the main section of the column is the only section that is switched on, and the recording of the radiation has not started.",
              "What is the wavelength of the radiation that the electrons send forward along the axis, counting the potential difference of the column as it stands while the recording lasts?",
              "wavelength of the radiation sent forward along the axis", "mm",
              "A separate undulator B in another hall radiates at {v} {u}, but it is unrelated to this undulator.",
              "A reference undulator B radiates at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the recording.", "W", equivalent="cm",
              formats={"c": ".4g", "e": ".4g", "me": ".4g", "U": ".4g", "lu": ".3g"}),
        ("U", 1.3), _solve_undulator_wavelength, 5,
        "the speed from the total energy and the wavelength as the distance between neighbouring crests, c times the time between emissions less the distance flown, instead of the closed lu (1 - beta)/beta from the Lorentz factor",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 500.0, "lu": 3.00},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 400.0, "lu": 2.50},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 600.0, "lu": 3.50},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 450.0, "lu": 4.00}))


def s635_force_of_a_pulsed_electron_beam_on_its_dump() -> Structure:
    return Structure(
        "S635", "Force that a pulsed electron beam exerts on the dump that stops it, from the relativistic momentum of the electrons", "special relativity",
        "relativistic_momentum_from_gun_voltage_electrons_per_second_from_current_force_on_dump_pulse_current_raised",
        (_c(), _e(), _me(),
         _in("U", "voltage", "kV", "potential difference through which the gun accelerates the electrons from rest", 400.0, (200.0, 800.0)),
         _in("I", "current", "A", "current of the beam during a pulse when today's session begins", 1.50, (0.8, 3.0)),
         _co("kr", "ratio", "1", "kinetic energy of an electron in units of its rest energy", "e*U/(me*c**2)"),
         _co("p", "momentum", "kg*m/s", "momentum of one electron", "me*c*sqrt(kr*(kr + 2))"),
         _co("N", "rate", "1/s", "number of electrons that reach the dump each second during a pulse", "I/e"),
         _co("F", "force", "mN", "force of the beam on the dump during a pulse", "N*p")),
        "F",
        (Assumption("A-momentum", "Each electron starts from rest, gains the kinetic energy e U and has the relativistic momentum p with (p c)^2 = T^2 + 2 T m c^2, where T = e U.", "modelling", ("e", "U", "me", "c")),
         Assumption("A-dump", "The beam strikes the dump head-on along its axis; every electron stops in it, none is scattered back, and the momentum that secondary electrons and radiation carry out of the dump is negligible, so the force on the dump is the momentum that the beam delivers per second.", "boundary_condition", ("I",))),
        _spec("A pulsed electron beam is stopped in a dump in a laboratory. A gun accelerates the electrons from rest through the potential difference U = {U} kV, a kilovolt being a thousand volts, in vacuum and without loss, and each electron, of charge e = {e} C and rest mass m = {me} kg, gains the kinetic energy T = e U; "
              "the momentum p of an electron then follows from the exact relativistic relation (p c)² = T² + two T m c², with the speed of light c = {c} m/s. "
              "During a pulse the beam is steady and carries the current I = {I} A, an ampere being a coulomb per second, so that I/e electrons reach the dump each second. "
              "The beam strikes the dump head-on along the axis of the dump, every electron stops in it, none is scattered back, and the momentum that secondary electrons and radiation carry out of the dump is negligible, so that the force of the beam on the dump is the momentum that the electrons deliver to it per second. "
              "A millinewton is a thousandth of a newton. When today's session begins, the gun delivers the current I during a pulse, and the pulse has not started.",
              "What force does the beam exert on the dump, counting the current of the beam as it stands while the pulse lasts?",
              "force of the beam on the dump", "mN",
              "A separate beam B at another laboratory presses on its dump with {v} {u}, but it is unrelated to this beam.",
              "A reference beam B presses on its dump with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pulse.", "W", equivalent="N",
              formats={"c": ".4g", "e": ".4g", "me": ".4g", "U": ".4g", "I": ".3g"}),
        ("I", 1.3), _solve_dump_force, 5,
        "the momentum from the total energy, p c = sqrt(E^2 - (m c^2)^2), and the force as the current over the charge times that momentum, instead of the momentum from the kinetic energy through T^2 + 2 T m c^2",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 400.0, "I": 1.50},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 350.0, "I": 1.20},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 500.0, "I": 2.00},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 300.0, "I": 1.80}))


def s636_revolutions_of_a_muon_in_one_laboratory_lifetime_in_a_storage_ring() -> Structure:
    return Structure(
        "S636", "Number of revolutions that a muon makes in a storage ring during one mean lifetime in the laboratory frame", "special relativity",
        "time_dilation_muon_ring_momentum_e_b_r_lorentz_factor_laboratory_lifetime_over_revolution_time_dipole_current_raised",
        (_c(), _e(),
         _in("mmu", "mass", "kg", "rest mass of the muon, a stated constant", 1.884e-28, (1.8e-28, 1.9e-28), provenance="assumed"),
         _in("tau0", "time", "μs", "mean lifetime of a muon in its own rest frame, a stated constant", 2.197, (2.1, 2.3), provenance="assumed"),
         _in("kap", "field_per_current", "T/A", "field of the dipole magnets of the ring per ampere of winding current", 0.0500, (0.03, 0.08)),
         _in("R", "length", "m", "radius of the circular orbit of the muons", 7.11, (3.0, 12.0)),
         _in("I", "current", "A", "current in the windings of the dipole magnets when today's session begins", 29.0, (15.0, 45.0)),
         _co("B", "field", "T", "magnetic field in the dipole magnets", "kap*I"),
         _co("gam", "ratio", "1", "Lorentz factor of the muons", "sqrt(1 + (e*B*R/(mmu*c))**2)"),
         _co("bet", "ratio", "1", "speed of the muons in units of the speed of light", "sqrt(1 - 1/gam**2)"),
         _co("tl", "time", "μs", "mean lifetime of a muon in the laboratory frame", "gam*tau0"),
         _co("Tr", "time", "ns", "time of one revolution in the laboratory frame", "2*pi*R/(bet*c)"),
         _co("N", "count", "1", "number of revolutions made in one mean laboratory lifetime", "tl/Tr")),
        "N",
        (Assumption("A-orbit", "The muons circle in vacuum on an orbit of radius R in the uniform field B perpendicular to their velocity, with no energy loss, so p = e B R exactly; the revolution time is the circumference over the speed.", "modelling", ("e", "kap", "I", "R")),
         Assumption("A-dilation", "The mean lifetime of a muon in the laboratory frame is gamma tau_0, gamma = sqrt(1 + (p/(m c))^2); the number of revolutions is that lifetime divided by the revolution time, a quotient that need not be a whole number.", "boundary_condition", ("mmu", "tau0", "c"))),
        _spec("Muons circulate in a storage ring in a laboratory. The vacuum tube of the ring runs in a circle of radius R = {R} m through dipole magnets whose field is uniform, perpendicular to the velocity of the muons and proportional to the current in their windings, with κ = {kap} T/A of field per ampere of that current; a tesla is the unit of magnetic field. "
              "Each muon has the charge e = {e} C and the rest mass m = {mmu} kg, and follows the orbit of radius R without any loss of energy, so that its momentum is p = e B R, exactly, with B the field; the speed of light is c = {c} m/s, and γ is the square root of one plus the square of p/(m c). "
              "A muon at rest decays after the mean time τ₀ = {tau0} μs, a microsecond being a millionth of a second; the mean time that a circulating muon lives, measured by laboratory clocks, is γ times τ₀, and the time of one revolution in the laboratory frame is the circumference of the orbit divided by the speed of the muon, β c, with β the square root of one less one over γ². "
              "The number of revolutions asked for is the mean lifetime in the laboratory frame divided by the time of one revolution, and need not be a whole number. "
              "When today's session begins, the windings carry the current I = {I} A, and the run has not started.",
              "How many revolutions does a muon make in one mean lifetime in the laboratory frame, counting the winding current of the ring as it stands while the run lasts?",
              "number of revolutions made in one mean laboratory lifetime", "1",
              "A separate ring B at another laboratory gives a count of {v} revolutions, but it is unrelated to this ring.",
              "A reference ring B gives a count of {v} revolutions.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the run.", "W",
              formats={"c": ".4g", "e": ".4g", "mmu": ".4g", "tau0": ".4g", "kap": ".3g", "R": ".3g", "I": ".3g"}),
        ("I", 1.3), _solve_ring_turns, 7,
        "the revolution time from the exact angular frequency of the orbit, omega = e B c^2/E with E the total energy, and the lifetime as E over the rest energy times tau_0, instead of the speed beta from the Lorentz factor and the circumference over the speed",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "mmu": 1.884e-28, "tau0": 2.197, "kap": 0.0500, "R": 7.11, "I": 29.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mmu": 1.884e-28, "tau0": 2.197, "kap": 0.0400, "R": 6.00, "I": 32.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mmu": 1.884e-28, "tau0": 2.197, "kap": 0.0600, "R": 8.50, "I": 24.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mmu": 1.884e-28, "tau0": 2.197, "kap": 0.0500, "R": 5.00, "I": 36.0}))


def s637_share_of_particles_that_decay_before_a_plane_at_an_asymmetric_collider() -> Structure:
    return Structure(
        "S637", "Share of the short-lived particles made at the collision point of an asymmetric electron-positron collider that decay before they reach a detector plane", "special relativity",
        "asymmetric_collider_total_momentum_over_invariant_mass_boost_decay_length_exponential_share_before_plane_plane_moved_out",
        (_c(),
         _in("mc2", "energy", "MeV", "rest energy of the electron and of the positron, a stated constant", 0.511, (0.5, 0.52), provenance="assumed"),
         _in("E1", "energy", "GeV", "total energy of each electron of the electron beam", 8.00, (6.0, 10.0)),
         _in("E2", "energy", "GeV", "total energy of each positron of the positron beam", 3.50, (2.0, 5.0)),
         _in("tau", "time", "ps", "mean lifetime of the particle X in its own rest frame, a stated constant", 180.0, (100.0, 300.0), provenance="assumed"),
         _in("D", "length", "cm", "distance of the detector plane from the collision point along the beam axis when today's session begins", 2.00, (1.0, 4.0)),
         _co("pe", "energy", "GeV", "momentum of an electron times c", "sqrt(E1**2 - mc2**2)"),
         _co("pp", "energy", "GeV", "momentum of a positron times c", "sqrt(E2**2 - mc2**2)"),
         _co("W", "energy", "GeV", "energy of the colliding pair in the centre-of-momentum frame", "sqrt((E1 + E2)**2 - (pe - pp)**2)"),
         _co("bg", "ratio", "1", "total momentum times c over the energy in the centre-of-momentum frame", "(pe - pp)/W"),
         _co("Ld", "length", "cm", "mean distance that a particle X flies in the laboratory before it decays", "bg*c*tau"),
         _co("frac", "ratio", "1", "share of the particles X that decay before the plane", "1 - exp(-D/Ld)")),
        "frac",
        (Assumption("A-kinematics", "One electron and one positron collide head-on along the beam axis with the stated total energies; the total momentum is pe - pp along the direction of the electron, and the particle X moves with the velocity of the centre-of-momentum frame, having no momentum in that frame.", "modelling", ("E1", "E2", "mc2")),
         Assumption("A-decay", "The particles X decay with a probability exponential in their own time; by time dilation the mean laboratory flight distance is beta gamma c tau, and the share that has decayed within the distance D is one minus exp(-D/L).", "boundary_condition", ("tau", "c", "D"))),
        _spec("An electron-positron collider in a laboratory brings a beam of electrons and a beam of positrons into head-on collision at one point along a straight beam axis, in vacuum. The rest energy of the electron and of the positron is mc² = {mc2} MeV, and the speed of light is c = {c} m/s; a gigaelectronvolt, GeV, is a thousand megaelectronvolts, MeV. "
              "Each electron has the total energy E₁ = {E1} GeV, its rest energy included, and each positron has the total energy E₂ = {E2} GeV; the momentum p of a particle follows from the exact relation (p c)² = E² − (mc²)². "
              "In each collision a neutral particle X is made at the collision point, with no momentum in the frame of the centre of momentum of the colliding pair, so that it moves along the axis with the velocity of that frame, in the direction of the electron; that velocity, as a fraction of c, is the total momentum of the pair times c over the total energy of the pair, and the product β γ of the particle X is the total momentum times c over the energy of the pair in the centre-of-momentum frame; its mean lifetime in its own rest frame is τ = {tau} ps, a picosecond being a millionth of a millionth of a second, and it decays with a probability that is exponential in its own time. "
              "A detector plane stands square across the axis, on the side toward which the particles X fly, and the share of the particles X that have decayed before they reach it is wanted. A centimetre is a hundredth of a metre. "
              "When today's session begins, the plane stands at the distance D = {D} cm from the collision point along the axis, and the taking of data has not started.",
              "What share of the particles X decay before they reach the plane, counting the distance of the plane from the collision point as it stands while the data taking lasts?",
              "share of the particles X that decay before the plane", "1",
              "A separate collider B in another laboratory has a share of {v} of its particles decaying before its plane, but it is unrelated to this collider.",
              "A reference collider B has a share of {v}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the taking of data.", "W",
              formats={"c": ".4g", "mc2": ".3g", "E1": ".3g", "E2": ".3g", "tau": ".3g", "D": ".3g"}),
        ("D", 1.3), _solve_collider_fraction, 6,
        "the speed of the centre-of-momentum frame as the total momentum over the total energy, the decay length as gamma beta c tau and the share from the exponential law, instead of the ratio of the momentum to the invariant energy of the pair",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "mc2": 0.511, "E1": 8.00, "E2": 3.50, "tau": 180.0, "D": 2.00},
                   {"c": 2.998e8, "mc2": 0.511, "E1": 9.00, "E2": 3.10, "tau": 150.0, "D": 1.60},
                   {"c": 2.998e8, "mc2": 0.511, "E1": 7.00, "E2": 4.00, "tau": 220.0, "D": 2.50},
                   {"c": 2.998e8, "mc2": 0.511, "E1": 8.50, "E2": 3.00, "tau": 200.0, "D": 3.00}))


def s638_wavelength_of_the_lyman_alpha_line_of_a_hydrogen_beam_seen_by_a_detector_arm() -> Structure:
    return Structure(
        "S638", "Wavelength of the Lyman-alpha line of a fast hydrogen beam as recorded by a detector arm at an angle to the beam", "special relativity",
        "relativistic_doppler_moving_emitter_lorentz_factor_from_proton_voltage_factor_gamma_one_minus_beta_cos_theta_detector_arm_swung_round",
        (_c(), _e(),
         _in("mp", "mass", "kg", "rest mass of the proton, a stated constant", 1.673e-27, (1.66e-27, 1.69e-27), provenance="assumed"),
         _in("U", "voltage", "MV", "potential difference through which the protons are accelerated from rest", 11.0, (6.0, 20.0)),
         _in("lam0", "length", "nm", "wavelength of the Lyman-alpha line in the rest frame of a hydrogen atom, a stated constant", 121.57, (121.0, 122.0), provenance="assumed"),
         _in("th", "angle", "deg", "angle between the direction of the beam and the direction from the emitting region to the detector, in the laboratory frame, when today's session begins", 60.0, (30.0, 120.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the protons and of the atoms", "1 + e*U/(mp*c**2)"),
         _co("bet", "ratio", "1", "speed of the atoms in units of the speed of light", "sqrt(1 - 1/gam**2)"),
         _co("dop", "ratio", "1", "factor by which the wavelength in the laboratory exceeds the wavelength in the frame of the atoms", "gam*(1 - bet*cos(th))"),
         _co("lam", "length", "nm", "wavelength of the line at the detector", "lam0*dop")),
        "lam",
        (Assumption("A-doppler", "The detector looks at the light that atoms emit in a small region behind the cell, at the angle theta between the beam direction and the line of sight, both in the laboratory frame; the wavelength there is lambda_0 gamma (1 - beta cos theta), exactly.", "modelling", ("lam0", "th")),
         Assumption("A-beam", "The protons are accelerated from rest through U in vacuum; the capture of an electron in the gas cell leaves their speed unchanged, so the atoms move with the speed of the protons.", "boundary_condition", ("e", "U", "mp", "c"))),
        _spec("In a laboratory, protons of rest mass m = {mp} kg and charge e = {e} C are accelerated from rest through the potential difference U = {U} MV, a megavolt being a million volts, in vacuum and without loss, so that each proton gains the kinetic energy e U, equal to (γ − one) m c² with c = {c} m/s the speed of light and γ the Lorentz factor, one divided by the square root of one less β². "
              "Behind the accelerator the beam passes a thin gas cell in which some of the protons capture an electron into the excited level whose decay gives the Lyman-alpha line; this leaves their speed βc unchanged, and the atoms fly on in a straight line in vacuum and emit the Lyman-alpha line, which has the wavelength λ₀ = {lam0} nm in the rest frame of a hydrogen atom, a nanometre being a billionth of a metre. "
              "A detector arm in the laboratory looks at the light that the atoms send out from a small region just behind the cell, along a line that makes the angle θ with the direction of the beam, both directions taken in the laboratory frame. "
              "The wavelength of the light that reaches the detector in the laboratory frame is λ₀ times γ times one less β times the cosine of θ, exactly. "
              "When today's session begins, the arm stands at the angle θ = {th} degrees, and the observation of the line has not started.",
              "What wavelength does the detector record for the line, counting the angle of the arm as it stands while the observation lasts?",
              "wavelength of the line at the detector", "nm",
              "A separate detector B at another accelerator records {v} {u}, but it is unrelated to this detector.",
              "A reference detector B records {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the observation.", "W", equivalent="μm",
              formats={"c": ".4g", "e": ".4g", "mp": ".4g", "U": ".4g", "lam0": ".5g", "th": ".3g"}),
        ("th", 1.5), _solve_lyman, 6,
        "the line from the aberration of the photon between the frame of the atom and the laboratory, lambda_0/(gamma (1 + beta cos theta')) with cos theta' the emission direction in the frame of the atom, instead of the closed gamma (1 - beta cos theta)",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "mp": 1.673e-27, "U": 11.0, "lam0": 121.57, "th": 60.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mp": 1.673e-27, "U": 9.0, "lam0": 121.57, "th": 50.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mp": 1.673e-27, "U": 14.0, "lam0": 121.57, "th": 70.0},
                   {"c": 2.998e8, "e": 1.602e-19, "mp": 1.673e-27, "U": 12.0, "lam0": 121.57, "th": 40.0}))


def s639_spots_of_the_two_electrons_of_a_symmetric_elastic_collision_on_a_screen() -> Structure:
    return Structure(
        "S639", "Distance between the two spots that the electrons of a symmetric elastic collision make on a screen behind a thin foil", "special relativity",
        "elastic_collision_equal_masses_target_at_rest_equal_energy_sharing_tan_squared_theta_two_over_gamma_plus_one_screen_moved_back",
        (_c(), _e(), _me(),
         _in("U", "voltage", "MV", "potential difference through which the gun accelerates the electrons from rest", 1.80, (1.0, 3.0)),
         _in("L", "length", "cm", "distance of the screen from the foil along the beam axis when today's session begins", 30.0, (20.0, 60.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the beam electrons", "1 + e*U/(me*c**2)"),
         _co("tth", "ratio", "1", "tangent of the angle of each outgoing electron to the beam axis", "sqrt(2/(gam + 1))"),
         _co("sep", "length", "cm", "distance between the two spots on the screen", "2*L*tth")),
        "sep",
        (Assumption("A-collision", "A beam electron collides elastically with a free electron at rest in the foil (binding, spin and identity neglected); the two outgoing electrons share the energy equally, so each has the energy (E + m c^2)/2 and they leave at equal angles on opposite sides of the axis in one plane.", "modelling", ("e", "U", "me", "c")),
         Assumption("A-screen", "The screen stands square across the axis in vacuum at the distance L from the foil; each electron flies straight from the foil to it, so the spots lie at L tan(theta) on opposite sides of the axis.", "boundary_condition", ("L",))),
        _spec("In a laboratory, a gun accelerates electrons from rest through the potential difference U = {U} MV, a megavolt being a million volts, in vacuum and without loss; each electron, of charge e = {e} C and rest mass m = {me} kg, gains the kinetic energy e U, equal to (γ − one) m c² with c = {c} m/s the speed of light and γ the Lorentz factor. "
              "The beam hits a very thin foil, in which a beam electron sometimes collides elastically with an electron of the foil; the electron of the foil is treated as free and at rest before the collision, and spin and the identity of the electrons are neglected. "
              "A coincidence circuit selects the collisions in which the two electrons leave the foil with equal energies, so that they fly out at equal angles to the beam axis, on opposite sides of it and in one plane with it. "
              "Energy and momentum are conserved exactly. A flat screen stands square across the axis in vacuum, and each electron flies straight from the foil to the screen and makes a spot on it; a centimetre is a hundredth of a metre. "
              "When today's session begins, the screen stands at the distance L = {L} cm from the foil along the axis, and the pulse of the beam has not been fired and the flight has not started.",
              "What is the distance between the two spots of one collision on the screen, counting the distance of the screen from the foil as it stands while the flight lasts?",
              "distance between the two spots on the screen", "cm",
              "A separate screen B in another laboratory shows two spots {v} {u} apart, but it is unrelated to this screen.",
              "A reference screen B shows two spots {v} {u} apart.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight of the beam.", "W", equivalent="m",
              formats={"c": ".4g", "e": ".4g", "me": ".4g", "U": ".3g", "L": ".3g"}),
        ("L", 1.3), _solve_moller_separation, 5,
        "the angle of each outgoing electron by bracketing the balance of the momentum along the beam, 2 p' cos(theta) = p with the energy shared equally, instead of the closed tan^2(theta) = 2/(gamma + 1)",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 1.80, "L": 30.0},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 1.50, "L": 25.0},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 2.20, "L": 40.0},
                   {"c": 2.998e8, "e": 1.602e-19, "me": 9.109e-31, "U": 2.60, "L": 35.0}))


def s640_proper_time_of_a_muon_that_crosses_a_flight_tube() -> Structure:
    return Structure(
        "S640", "Time that passes on the clock of a muon while it crosses an evacuated flight tube at a fixed speed", "special relativity",
        "time_dilation_proper_time_of_flight_tube_length_over_gamma_speed_flight_tube_lengthened",
        (_c("km/s", 2.998e5, (2.99e5, 3.0e5)),
         _in("v", "speed", "km/s", "speed of the muons in the laboratory frame", 285000.0, (250000.0, 290000.0)),
         _in("L", "length", "m", "length of the flight tube in the laboratory when today's session begins", 12.0, (6.0, 25.0)),
         _co("gam", "ratio", "1", "Lorentz factor of the muons", "1/sqrt(1 - v**2/c**2)"),
         _co("tp", "time", "ns", "time that passes on the clock of a muon while it crosses the tube", "L/(gam*v)")),
        "tp",
        (Assumption("A-flight", "The muons fly straight along the axis of the evacuated tube at the constant speed v in the laboratory frame; the time between entering and leaving, as timed by laboratory clocks, is L/v.", "modelling", ("v", "L")),
         Assumption("A-clock", "A clock carried with a muon runs slow by the factor 1/gamma, so the time that passes on it is L/(gamma v).", "boundary_condition", ("c",))),
        _spec("In a laboratory, a bunch of muons flies at the constant speed v = {v} km/s, a kilometre being a thousand metres, in the laboratory frame straight along the axis of a long evacuated tube, entering at one end and leaving at the other, with the speed of light c = {c} km/s. "
              "A clock is carried with each muon; the time that passes on it between the entry and the exit is the time that laboratory clocks show for the passage, the length of the tube divided by v, divided by γ, where γ is one divided by the square root of one less v²/c². "
              "A nanosecond is a billionth of a second. When today's session begins, the tube is L = {L} m long in the laboratory, and the flight of the bunch has not started.",
              "What time passes on the clock of a muon while it crosses the tube, counting the length of the tube as it stands while the flight lasts?",
              "time that passes on the clock of a muon while it crosses the tube", "ns",
              "A separate muon source B in another laboratory has a clock time of {v} {u} for its tube, but it is unrelated to this tube.",
              "A reference tube B has a clock time of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight.", "W", equivalent="μs",
              formats={"c": ".4g", "v": ".4g", "L": ".3g"}),
        ("L", 1.3), _solve_muon_proper_time, 3,
        "the time of flight in the laboratory times the rate sqrt(1 - v^2/c^2) at which the clock of the muon runs, instead of the division of the length by gamma times the speed",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e5, "v": 285000.0, "L": 12.0},
                   {"c": 2.998e5, "v": 280000.0, "L": 9.0},
                   {"c": 2.998e5, "v": 288000.0, "L": 15.0},
                   {"c": 2.998e5, "v": 270000.0, "L": 18.0}))


ALL = (s631_distance_between_wire_scanners_in_the_rest_frame_of_an_electron_beam, s632_laboratory_lifetime_of_pions_that_pass_a_momentum_slit,
       s633_wavelength_of_laser_light_in_the_rest_frame_of_an_ion_beam, s634_forward_wavelength_of_the_radiation_of_electrons_in_a_weak_undulator,
       s635_force_of_a_pulsed_electron_beam_on_its_dump, s636_revolutions_of_a_muon_in_one_laboratory_lifetime_in_a_storage_ring,
       s637_share_of_particles_that_decay_before_a_plane_at_an_asymmetric_collider,
       s638_wavelength_of_the_lyman_alpha_line_of_a_hydrogen_beam_seen_by_a_detector_arm,
       s639_spots_of_the_two_electrons_of_a_symmetric_elastic_collision_on_a_screen, s640_proper_time_of_a_muon_that_crosses_a_flight_tube)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S631": "introductory", "S632": "intermediate", "S633": "introductory", "S634": "intermediate", "S635": "upper-university",
    "S636": "upper-university", "S637": "upper-university", "S638": "upper-university", "S639": "intermediate", "S640": "introductory",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S631": _plan(
        "S631",
        "The kinetic energy e U gives the Lorentz factor; a distance at rest in the laboratory is shorter by the factor 1/gamma in the frame of the electrons. Find gamma, then the distance.",
        {"gam": ("Lorentz factor, gamma = 1 + e U / (m c^2)", "The kinetic energy of an electron that starts from rest is (gamma - 1) m c^2 = e U."),
         "Lp": ("Distance in the frame of the electrons, d / gamma", "Length contraction of a length at rest in the laboratory, measured along the motion at one instant of that frame.")},
        "About one and a half metres for two and a half metres in the laboratory: gamma is about 1.6 at 300 kV."),
    "S632": _plan(
        "S632",
        "The field and the arc radius fix the momentum, p = e kappa I rho; the Lorentz factor follows from p/(m c); time dilation gives the laboratory lifetime. Find p/(m c), gamma, then the lifetime.",
        {"xi": ("Momentum over m c, xi = e kappa I rho / (m c)", "p = e B rho with B = kappa I, exactly, for the arc through the slit."),
         "gam": ("Lorentz factor, gamma = sqrt(1 + xi^2)", "(E/(m c^2))^2 = 1 + (p/(m c))^2."),
         "tau": ("Laboratory lifetime, gamma tau_0", "Time dilation of the mean lifetime of a moving pion.")},
        "Several tens of nanoseconds, a few times the 26 ns at rest: gamma is near 3.6 for a momentum near 490 MeV/c."),
    "S633": _plan(
        "S633",
        "The ions fly toward the laser, so in their frame the frequency of the light is multiplied by gamma (1 + v/c); the wavelength is divided by that factor. Find gamma, then the wavelength.",
        {"gam": ("Lorentz factor, gamma = 1 / sqrt(1 - v^2/c^2)", "The ions move at the speed v in the laboratory frame."),
         "lamp": ("Wavelength in the frame of the ions, lambda / (gamma (1 + v/c))", "Head-on relativistic Doppler effect; the wavelength in each frame is c over the frequency in that frame.")},
        "Shorter than the laboratory wavelength, by the factor sqrt((1 - v/c)/(1 + v/c)): about 0.73 for v = 0.3 c."),
    "S634": _plan(
        "S634",
        "The potential difference gives the Lorentz factor and the speed; the crests of one electron are a time lu/(beta c) apart, and meanwhile the electron has gone lu, so their distance is lu (1/beta - 1). Find gamma, beta, then the wavelength.",
        {"gam": ("Lorentz factor, gamma = 1 + e U / (m c^2)", "The kinetic energy of an electron that starts from rest is (gamma - 1) m c^2 = e U."),
         "bet": ("Speed, beta = sqrt(1 - 1/gamma^2)", "The definition of the Lorentz factor."),
         "lam": ("Wavelength, lambda = lu (1 - beta)/beta", "One crest per period; the crest travels c, the source beta c, in the same direction.")},
        "A few millimetres for an undulator period of three centimetres at half a megavolt: microwaves, roughly lu/(2 gamma^2) times a factor of order one at these modest speeds."),
    "S635": _plan(
        "S635",
        "The kinetic energy in units of the rest energy gives the momentum of one electron; the current over the charge gives the electrons per second; the force is the momentum delivered per second. Find T/(m c^2), p, the rate, then the force.",
        {"kr": ("Kinetic energy over the rest energy, e U/(m c^2)", "The electron starts from rest."),
         "p": ("Momentum of one electron, p = m c sqrt(kr (kr + 2))", "(p c)^2 = T^2 + 2 T m c^2."),
         "N": ("Electrons per second, N = I/e", "The current is the charge per second."),
         "F": ("Force on the dump, F = N p", "Each electron delivers its whole momentum to the dump.")},
        "A few millinewtons for an ampere of electrons at four hundred kilovolts: about 4 x 10^-22 kg m/s each, 10^19 electrons per second."),
    "S636": _plan(
        "S636",
        "The current gives the field; the orbit radius and the field give the momentum and the Lorentz factor; time dilation gives the laboratory lifetime; the revolution time is the circumference over the speed; their quotient is the count. Find B, gamma, beta, the lifetime, the period, then N.",
        {"B": ("Field of the dipole magnets, B = kappa I", "The field of the dipole magnets is proportional to the current in their windings."),
         "gam": ("Lorentz factor, gamma = sqrt(1 + (e B R/(m c))^2)", "p = e B R exactly on the orbit of radius R."),
         "bet": ("Speed, beta = sqrt(1 - 1/gamma^2)", "The definition of the Lorentz factor."),
         "tl": ("Laboratory lifetime, gamma tau_0", "Time dilation of the mean lifetime."),
         "Tr": ("Revolution time, 2 pi R/(beta c)", "The circumference over the speed."),
         "N": ("Number of revolutions, tl / Tr", "The mean laboratory lifetime divided by the time of one revolution.")},
        "About four hundred revolutions, equal to e B tau_0/(2 pi m): the radius and gamma drop out of the quotient."),
    "S637": _plan(
        "S637",
        "The momenta of the two beams give the total momentum; with the total energy they give the speed of the centre-of-momentum frame, which the particle X shares; time dilation gives the decay length and the exponential law the share. Find the momenta, the invariant energy, beta gamma, the length, then the share.",
        {"pe": ("Electron momentum times c, sqrt(E1^2 - (mc^2)^2)", "(p c)^2 = E^2 - (m c^2)^2."),
         "pp": ("Positron momentum times c, sqrt(E2^2 - (mc^2)^2)", "The same relation for the positron, which travels the other way."),
         "W": ("Energy of the pair in the centre-of-momentum frame, sqrt((E1 + E2)^2 - (pe - pp)^2)", "The invariant energy, the square root of the total energy squared less the total momentum squared times c squared."),
         "bg": ("beta gamma of the centre-of-momentum frame, (pe - pp)/W", "The total momentum times c over the invariant energy."),
         "Ld": ("Decay length, beta gamma c tau", "Time dilation: the proper lifetime tau becomes gamma tau in the laboratory, flown at beta c."),
         "frac": ("Share decayed before the plane, 1 - exp(-D/Ld)", "Exponential decay along the flight, in terms of the distance flown.")},
        "A decay length of a couple of centimetres and a share of the order of one half to three quarters at two centimetres; the invariant energy is near 10.6 GeV."),
    "S638": _plan(
        "S638",
        "The potential difference gives the Lorentz factor and the speed of the atoms; the wavelength at the detector is the rest wavelength times gamma (1 - beta cos theta). Find gamma, beta, the factor, then the line.",
        {"gam": ("Lorentz factor, gamma = 1 + e U / (m c^2)", "The kinetic energy of a proton that starts from rest is (gamma - 1) m c^2 = e U."),
         "bet": ("Speed, beta = sqrt(1 - 1/gamma^2)", "The definition of the Lorentz factor."),
         "dop": ("Factor, gamma (1 - beta cos theta)", "The relativistic Doppler factor for an emitter that moves at beta c, with theta the laboratory angle between its velocity and the line of sight."),
         "lam": ("Wavelength at the detector, lambda_0 times the factor", "Rest wavelength of the line times the factor.")},
        "A few percent below the rest wavelength at sixty degrees, and equal to gamma lambda_0 at ninety degrees, the transverse Doppler shift."),
    "S639": _plan(
        "S639",
        "Energy and momentum are conserved when a beam electron of total energy E hits an electron at rest and the two share the energy equally; the two angles are equal and satisfy tan^2(theta) = 2/(gamma + 1); the spots are L tan(theta) from the axis on opposite sides. Find gamma, tan(theta), then the separation.",
        {"gam": ("Lorentz factor, gamma = 1 + e U / (m c^2)", "The kinetic energy of an electron that starts from rest is (gamma - 1) m c^2 = e U."),
         "tth": ("Tangent of the angle, sqrt(2/(gamma + 1))", "Each outgoing electron has gamma' = (gamma + 1)/2; momentum along the beam gives cos^2(theta) = (gamma + 1)/(gamma + 3)."),
         "sep": ("Separation, 2 L tan(theta)", "The two spots lie at L tan(theta) on opposite sides of the axis.")},
        "About 1.2 L for gamma near 4.5: each electron leaves at about thirty degrees, far from the forty-five degrees of the slow collision."),
    "S640": _plan(
        "S640",
        "The speed gives the Lorentz factor; the laboratory time of the passage is L/v; the clock of the muon shows that time divided by gamma. Find gamma, then the time on the clock.",
        {"gam": ("Lorentz factor, gamma = 1 / sqrt(1 - v^2/c^2)", "The muons move at the speed v in the laboratory frame."),
         "tp": ("Time on the clock, L / (gamma v)", "Time dilation: the laboratory time L/v is longer than the proper time by gamma.")},
        "A few tens of nanoseconds: the laboratory time L/v is about 42 ns and gamma is about 3.2."),
}
