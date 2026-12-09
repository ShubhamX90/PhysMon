"""M500 phase 4, batch b09: ten new DECOY-v2 structures S481 to S490 in statistical physics (the mean free path of argon in a rigid vessel, the pressure that a sensor on a tethered balloon reads
in an isothermal atmosphere, the time for a molecule to diffuse an rms distance equal to the length of a water-filled capillary, the rate at which a tracer gas diffuses through a tube between two
chambers, the initial rate of effusion of helium through a small hole, the mass of saturated water vapour in a flask in a water bath, the mean time of flight of the atoms of an effusive beam, the
rate of reactive collisions between two gases in the line-of-centres model, the concentration of a dye that has diffused down a column of still water, and the enrichment factor between the axis and
the wall of a gas centrifuge), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b08.py`: a typed graph of input and computed nodes, an independently coded numeric solver (a quadrature over
the Maxwell distributions of speed and of relative speed; an integration of the barometric equation; an integration of the growth of the mean-square displacement with an event; a finite-difference
solve of steady diffusion; a double quadrature of the effusive flux over speeds and angles; a quadrature of the van 't Hoff equation; a quadrature of the reciprocal speed over the speed
distribution of the beam; a quadrature of the line-of-centres cross-section over the distribution of relative energy; a quadrature of the Gaussian of the similarity solution of the diffusion
equation; a quadrature of the radial Boltzmann equation), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (ideal gas, equilibrium at a stated
temperature, which gas and its mass, the hard-sphere diameter and the form of the mean free path, that the hole is small compared with the mean free path and the wall thin, that the vessel is held at a
constant temperature, one-dimensional diffusion with its boundary and initial conditions, an isothermal atmosphere with uniform gravity, the Boltzmann factor with its energy and the amount of liquid,
and every constant with its value) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b09.py`. No numeral appears in a context except as an input node.

Statistical physics is the topic: kinetic theory, the Maxwell-Boltzmann distribution, Boltzmann factors, the mean free path, effusion and diffusion. The batch avoids the programs of S55 (rms speed), S227
(a degenerate excited level), S259 (the fraction of atoms above a cut speed), S260 (the collision rate of nitrogen), S345 (the half-time of the pressure in an effusing vessel), S347 (a spin-one-half
paramagnet) and leaves entropy and information, two-level systems, black bodies, Bose and Fermi gases and specific heats to batch b10.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S481, S482, S483 introductory; S484, S485, S486 intermediate (three relations); S487, S488, S489, S490 upper-university.
Relations (computed nodes): S481 2, S482 2, S483 2, S484 3, S485 3, S486 3, S487 4, S488 5, S489 4, S490 5.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import dblquad, quad, solve_ivp

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, time, mass, mol, pressure = (dm.UNITS["m"].dim, dm.UNITS["s"].dim, dm.UNITS["kg"].dim, dm.UNITS["mol"].dim, dm.UNITS["Pa"].dim)
    extra = (("1/mol", mol ** -1, 1.0),
             ("nm^2", length ** 2, 1e-18),
             ("μm^2", length ** 2, 1e-12),
             ("μm^2/s", length ** 2 / time, 1e-12),
             ("cm^2/s", length ** 2 / time, 1e-4),
             ("mmol", mol, 1e-3),
             ("μmol", mol, 1e-6),
             ("nmol/s", mol / time, 1e-9),
             ("mg", mass, 1e-6),
             ("GPa", pressure, 1e9),
             ("mmol/L", mol / length ** 3, 1.0),
             ("s/m", time / length, 1.0),
             ("1/m^3", length ** -3, 1.0),
             ("per second", time ** -1, 1.0),
             ("%", dm.UNITS["1"].dim, 0.01),
             ("mol/m^3", mol / length ** 3, 1.0),
             ("μmol/s", mol / time, 1e-6))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _maxwell_mean_speed(mass: float) -> float:
    # Mean speed from the Maxwell distribution of speeds in units where k T = 1.
    def density(v):
        return 4.0 * math.pi * (mass / (2.0 * math.pi)) ** 1.5 * v ** 2 * math.exp(-mass * v ** 2 / 2.0)

    return float(quad(lambda v: v * density(v), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)[0])


def _solve_mean_free_path(m, mm, v, d, na):
    # The mean free path is the mean speed over the collision rate n sigma <v_rel>; the mean relative speed is that of a particle of the reduced mass m/2 (the relative speed of two atoms
    # is Maxwell distributed with half the mass), and its ratio to the mean speed is found by quadrature instead of the factor sqrt(2).
    ratio = _maxwell_mean_speed(0.5) / _maxwell_mean_speed(1.0)
    density = m / mm * na / v
    sigma = math.pi * d ** 2
    return float(1.0 / (density * sigma * ratio))


def _solve_balloon_pressure(p0, h, t, mm, g, r):
    # The barometric equation dp/dz = -M g p/(R T) is integrated from the ground to the height of the balloon.
    sol = solve_ivp(lambda _z, y: [-mm * g * y[0] / (r * t)], (0.0, h), [p0], rtol=1e-12, atol=1e-12, method="DOP853")
    return float(sol.y[0][-1])


def _solve_capillary_diffusion_time(t, eta, r, length, kb):
    # The mean-square displacement grows as d<x^2>/dt = 2 D with D from the Stokes-Einstein relation; it is integrated with an event at the square of the length.
    diffusion = kb * t / (6.0 * math.pi * eta * r)

    def reached(_t, y):
        return y[0] - length ** 2

    reached.terminal = True
    sol = solve_ivp(lambda _t, y: [2.0 * diffusion], (0.0, 1.0e9), [0.0], events=reached, rtol=1e-12, atol=1e-18, method="DOP853")
    return float(sol.t_events[0][0])


def _solve_tube_diffusion_rate(d, length, diff, p1, p2, t, kb):
    # Steady diffusion d^2 n/dx^2 = 0 on 200 cells with the two concentrations imposed at the ends; the flux is read from the first cell of the solved profile.
    n1, n2 = p1 / (kb * t), p2 / (kb * t)
    cells = 200
    h = length / cells
    matrix = np.zeros((cells + 1, cells + 1))
    rhs = np.zeros(cells + 1)
    matrix[0, 0] = matrix[cells, cells] = 1.0
    rhs[0], rhs[cells] = n1, n2
    for i in range(1, cells):
        matrix[i, i - 1], matrix[i, i], matrix[i, i + 1] = 1.0, -2.0, 1.0
    profile = np.linalg.solve(matrix, rhs)
    flux = -diff * (profile[1] - profile[0]) / h
    return float(flux * math.pi * d ** 2 / 4.0)


def _solve_effusion_rate(v, n, t, d, mm, r):
    # The flux per unit area is the density times the integral over speeds and over the polar angle of v cos(theta) with the Maxwell distribution, and the amount per second
    # is that flux times the area of the hole.
    mass = mm / 6.02214076e23
    kt = r * t / 6.02214076e23

    def integrand(theta, speed):
        density = 4.0 * math.pi * (mass / (2.0 * math.pi * kt)) ** 1.5 * speed ** 2 * math.exp(-mass * speed ** 2 / (2.0 * kt))
        return speed * density * math.cos(theta) * math.sin(theta) / 2.0

    flux_per_density = dblquad(integrand, 0.0, np.inf, 0.0, math.pi / 2.0, epsabs=1e-12, epsrel=1e-11)[0]
    return float(n / v * flux_per_density * math.pi * d ** 2 / 4.0)


def _solve_saturated_vapour_mass(a0, eps, t, v, mu, kb, qe, amu):
    # The pressure of the saturated vapour is found from the van 't Hoff equation d ln p/d(1/T) = -eps/kB integrated from 1/T = 0, where p = A, and the mass is p V m/(kB T).
    log_p = math.log(a0) - quad(lambda _u: eps * qe / kb, 0.0, 1.0 / t, epsabs=1e-14, epsrel=1e-13)[0]
    return float(math.exp(log_p) * v * mu * amu / (kb * t))


def _solve_beam_flight_time(mm, t, length, kb, na):
    # The speeds of the atoms that leave through the hole go as v^3 exp(-m v^2/2 kB T); the mean of the time of flight path/v over this distribution is found by quadrature.
    a = (mm / na) / (2.0 * kb * t)
    weight = quad(lambda v: v ** 3 * math.exp(-a * v ** 2), 0.0, np.inf, epsabs=1e-30, epsrel=1e-12)[0]
    inverse = quad(lambda v: v ** 2 * math.exp(-a * v ** 2), 0.0, np.inf, epsabs=1e-30, epsrel=1e-12)[0]
    return float(length * inverse / weight)


def _solve_reactive_collision_rate(v, na_mol, nb_mol, t, d, ma, mb, ea, kb, avogadro, amu, qe):
    # The rate coefficient is the integral of the line-of-centres cross-section sigma (1 - Ea/E) for E above Ea, times the relative speed, over the Maxwell distribution of the relative
    # energy, with the energy in units of kB T; the rate in the vessel is the number of A atoms times that of B atoms over the volume times this coefficient.
    mu = ma * mb / (ma + mb) * amu
    kt = kb * t
    u0 = ea * qe / kt
    sigma = math.pi * d ** 2
    integral = quad(lambda u: (1.0 - u0 / u) * math.sqrt(u) * math.sqrt(u) * math.exp(-u), u0, np.inf, epsabs=0.0, epsrel=1e-12)[0]
    coefficient = sigma * math.sqrt(2.0 * kt / mu) * 2.0 / math.sqrt(math.pi) * integral
    return float(na_mol * avogadro * nb_mol * avogadro / v * coefficient)


def _solve_dye_concentration(t, eta, r, x, time, c0, kb):
    # The similarity solution c/c0 = 1 - (2/sqrt(pi)) integral of exp(-s^2) from 0 to x/(2 sqrt(D t)), the integral done by quadrature.
    diffusion = kb * t / (6.0 * math.pi * eta * r)
    zeta = x / (2.0 * math.sqrt(diffusion * time))
    inner = quad(lambda s: math.exp(-s ** 2), 0.0, zeta, epsabs=1e-14, epsrel=1e-13)[0]
    return float(c0 * (1.0 - 2.0 / math.sqrt(math.pi) * inner))


def _solve_centrifuge_enrichment(n, r, t, dmass, kb, amu):
    # The radial Boltzmann equation d ln(n_light/n_heavy)/dr = -dm w^2 r/(kB T) is integrated from the axis to the wall, and the ratio on the axis over that at the wall is the exponential
    # of minus the change.
    omega = n
    drop = quad(lambda s: dmass * amu * omega ** 2 * s / (kb * t), 0.0, r, epsabs=1e-14, epsrel=1e-13)[0]
    return float(math.exp(drop) - 1.0)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s481_argon_mean_free_path() -> Structure:
    return Structure(
        "S481", "Mean free path of the argon atoms in a rigid vessel into which more argon is admitted", "statistical physics",
        "hard_sphere_mean_free_path_relative_motion_factor_from_amount_in_rigid_vessel_more_gas_admitted",
        (_in("m", "mass", "g", "mass of the argon in the vessel when today's session begins", 0.50, (0.2, 2.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of argon, a stated constant", 39.95, (39.9, 40.0), provenance="assumed"),
         _in("V", "volume", "L", "volume of the vessel", 2.0, (1.0, 6.0)),
         _in("d", "length", "pm", "distance between the centres of two argon atoms when they collide", 364.0, (340.0, 390.0)),
         _in("NA", "avogadro_constant", "1/mol", "Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _co("sig", "area", "nm^2", "collision cross-section of two argon atoms", "pi*d**2"),
         _co("lam", "length", "nm", "mean free path of an argon atom", "V*M/(sqrt(2)*sig*m*NA)")),
        "lam",
        (Assumption("A-gas", "The argon is a dilute ideal gas in thermal equilibrium with Maxwell-distributed speeds, the atoms are hard spheres that collide when their centres are the stated distance "
                             "apart, and only collisions between atoms count because the vessel is large compared with the mean free path.", "modelling", ("d", "M", "NA")),
         Assumption("A-fill", "The vessel is rigid and held at a constant temperature, the argon fills it uniformly, and any argon admitted is the same gas at the same temperature, so the number "
                              "of atoms per unit volume is the mass over the molar mass times the Avogadro constant over the volume.", "boundary_condition", ("m", "V"))),
        _spec("A rigid vessel of volume {V} L is held at a constant temperature. When today's session begins it holds {m} g of argon, a dilute ideal gas of molar mass {M} g/mol in thermal "
              "equilibrium, whose atoms have Maxwell-distributed speeds. The atoms are hard spheres: two of them collide when the distance between their centres is {d} pm. Only collisions "
              "between atoms are counted, because the vessel is large compared with the mean free path, which is the mean distance that an atom travels between collisions, allowing for the "
              "motion of the atoms that it strikes. The Avogadro constant is {NA} per mole.",
              "What is the mean free path of an argon atom, counting all the argon that is in the vessel?",
              "mean free path of an argon atom", "nm",
              "A separate vessel B in another laboratory has a mean free path of {v} {u}, but it is unrelated to this vessel.",
              "A reference vessel B has a mean free path of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the collisions.", "W", equivalent="μm", formats={"NA": ".4g"}),
        ("m", 1.3), _solve_mean_free_path, 5,
        "the mean free path as the mean speed over the collision rate, with the ratio of the mean relative speed to the mean speed found by quadrature over two Maxwell distributions instead of "
        "the factor of the square root of two",
        solver_rel_tol=1e-8,
        instances=({"m": 0.50, "M": 39.95, "V": 2.0, "d": 364.0, "NA": 6.022e23}, {"m": 0.80, "M": 39.95, "V": 3.0, "d": 360.0, "NA": 6.022e23},
                   {"m": 0.30, "M": 39.9, "V": 1.5, "d": 370.0, "NA": 6.022e23}, {"m": 1.20, "M": 39.95, "V": 5.0, "d": 362.0, "NA": 6.02e23}))


def s482_balloon_pressure() -> Structure:
    return Structure(
        "S482", "Pressure read by a sensor on a balloon at the end of a tether in an isothermal atmosphere", "statistical physics",
        "isothermal_barometric_distribution_pressure_at_height_of_tethered_balloon_tether_paid_out",
        (_in("p0", "pressure", "kPa", "pressure of the air at the ground", 101.3, (95.0, 103.0)),
         _in("h", "length", "m", "length of the tether that has been paid out when today's session begins", 800.0, (400.0, 3000.0)),
         _in("T", "temperature", "K", "temperature of the air, the same at every height", 283.0, (270.0, 300.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of the air, a stated constant", 28.97, (28.9, 29.0), provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.78, 9.83), provenance="assumed"),
         _in("R", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed"),
         _co("x", "ratio", "1", "weight of a mole of air over the height of the balloon in units of R T", "M*g*h/(R*T)"),
         _co("p", "pressure", "kPa", "pressure of the air at the balloon", "p0*exp(-x)")),
        "p",
        (Assumption("A-atmosphere", "The air is an ideal gas in equilibrium at one uniform temperature, still, and the gravitational acceleration has the same stated value at every height reached, so the "
                                    "number density follows the Boltzmann factor of the gravitational energy and the pressure falls exponentially with height.", "modelling", ("T", "g", "M", "R")),
         Assumption("A-tether", "The tether is taut and vertical, so that the height of the balloon is the length of tether paid out, and the sensor reads the pressure of the air at the balloon.",
                    "boundary_condition", ("h",))),
        _spec("A small balloon carries a pressure sensor and floats at the end of a tether that runs to a winch on the ground. The tether is taut and vertical, so that the balloon is at a height equal "
              "to the length of tether that has been paid out, and when today's session begins {h} m of it has been paid out. The air is still, and it is an ideal gas of molar mass {M} g/mol in "
              "equilibrium at the same temperature of {T} K at every height. The gravitational acceleration is {g} m/s² at every height reached, the molar gas constant is {R} J/(mol·K), and the "
              "pressure of the air at the ground is {p0} kPa. The sensor sends its reading to the ground by radio.",
              "What pressure does the sensor read, counting all the tether that has been paid out when the balloon floats at the end of it?",
              "pressure that the sensor reads", "kPa",
              "A separate balloon B at another site reads {v} {u}, but it is unrelated to this balloon.",
              "A reference balloon B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the atmosphere.", "W", equivalent="Pa"),
        ("h", 2.0), _solve_balloon_pressure, 6,
        "the barometric differential equation integrated with an adaptive solver from the ground to the height of the balloon, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"p0": 101.3, "h": 800.0, "T": 283.0, "M": 28.97, "g": 9.81, "R": 8.314}, {"p0": 100.0, "h": 600.0, "T": 288.0, "M": 28.97, "g": 9.81, "R": 8.314},
                   {"p0": 99.5, "h": 1100.0, "T": 275.0, "M": 29.0, "g": 9.8, "R": 8.314}, {"p0": 102.0, "h": 450.0, "T": 295.0, "M": 28.97, "g": 9.81, "R": 8.31}))


def s483_capillary_diffusion_time() -> Structure:
    return Structure(
        "S483", "Time for a molecule to diffuse an rms distance equal to the length of a water-filled capillary", "statistical physics",
        "brownian_diffusion_stokes_einstein_time_for_rms_displacement_equal_to_tube_length_tube_lengthened",
        (_in("T", "temperature", "K", "temperature of the water", 293.0, (280.0, 310.0)),
         _in("eta", "viscosity", "Pa*s", "viscosity of the water, a stated constant", 1.002e-3, (0.8e-3, 1.4e-3), provenance="assumed"),
         _in("r", "length", "nm", "radius of the molecule", 0.45, (0.2, 1.0)),
         _in("L", "length", "mm", "length of the capillary tube when today's session begins", 2.0, (1.0, 5.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _co("D", "diffusion_coefficient", "μm^2/s", "diffusion coefficient of the molecule in the water", "kB*T/(6*pi*eta*r)"),
         _co("t", "time", "min", "time for the mean-square displacement along the axis to equal the square of the length of the tube", "L**2/(2*D)")),
        "t",
        (Assumption("A-brownian", "The molecule diffuses freely along the axis of the water, so that its mean-square displacement along the axis is 2 D t, and the ends of the tube do not alter its motion.",
                    "modelling", ("L",)),
         Assumption("A-stokes", "The molecule is a sphere of the stated radius that moves in the water as in Stokes's law with no slip, so D = kB T/(6 pi eta r), and the water is at rest at a uniform temperature.",
                    "modelling", ("eta", "r", "kB", "T"))),
        _spec("A thin glass capillary tube is filled with water at a uniform temperature of {T} K, and when today's session begins it is {L} mm long. A small molecule moves in the water by Brownian "
              "motion, so that its mean-square displacement along the axis of the tube grows in time t as twice D times t, where D is its diffusion coefficient. The molecule is a sphere of radius {r} nm that moves in "
              "the water as in Stokes's law with no slip, so that D = kB T divided by (six times π times η times r), where the viscosity of the water is η = {eta} Pa·s and the Boltzmann constant is kB = {kB} J/K. The water is at rest. "
              "For this estimate the motion along the axis is treated as free, so that the ends of the tube do not alter it.",
              "After what time does the root-mean-square displacement of the molecule along the axis equal the length of the tube, counting every length of tube that is filled with water?",
              "time for the rms displacement to equal the length of the tube", "min",
              "A separate capillary B in another laboratory needs {v} {u}, but it is unrelated to this tube.",
              "A reference capillary B needs {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffusion.", "W", equivalent="s", formats={"eta": ".4g", "kB": ".4g"}),
        ("L", 1.3), _solve_capillary_diffusion_time, 5,
        "the growth of the mean-square displacement d<x^2>/dt = 2 D integrated with an adaptive solver and an event at the square of the length, with D from the Stokes-Einstein relation, instead "
        "of the closed form L squared over 2 D",
        solver_rel_tol=1e-8,
        instances=({"T": 293.0, "eta": 1.002e-3, "r": 0.45, "L": 2.0, "kB": 1.381e-23}, {"T": 298.0, "eta": 0.89e-3, "r": 0.60, "L": 1.5, "kB": 1.381e-23},
                   {"T": 288.0, "eta": 1.14e-3, "r": 0.35, "L": 3.0, "kB": 1.38e-23}, {"T": 303.0, "eta": 0.80e-3, "r": 0.80, "L": 2.5, "kB": 1.381e-23}))


def s484_tracer_gas_diffusion_rate() -> Structure:
    return Structure(
        "S484", "Rate at which a tracer gas diffuses through a long tube between two chambers", "statistical physics",
        "fick_steady_diffusion_of_dilute_tracer_gas_through_round_tube_molecular_rate_tube_lengthened",
        (_in("d", "length", "mm", "bore of the tube", 8.0, (4.0, 12.0)),
         _in("L", "length", "cm", "length of the tube between the chambers when today's session begins", 40.0, (20.0, 80.0)),
         _in("D", "diffusion_coefficient", "cm^2/s", "diffusion coefficient of the tracer in the background gas at the total pressure of the chambers", 0.20, (0.1, 0.4)),
         _in("p1", "pressure", "Pa", "partial pressure of the tracer in the first chamber", 60.0, (40.0, 90.0)),
         _in("p2", "pressure", "Pa", "partial pressure of the tracer in the second chamber", 20.0, (5.0, 35.0)),
         _in("T", "temperature", "K", "temperature of the chambers and the tube", 300.0, (280.0, 320.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _co("A", "area", "mm^2", "cross-section of the tube", "pi*d**2/4"),
         _co("dn", "number_density", "1/m^3", "difference of the number density of the tracer between the chambers", "(p1 - p2)/(kB*T)"),
         _co("rate", "frequency", "per second", "number of tracer molecules that cross the tube per second", "A*D*dn/L")),
        "rate",
        (Assumption("A-fick", "The tracer is dilute and an ideal gas, the total pressure is the same in both chambers so that there is no bulk flow, and the flux of tracer molecules is Fick's law, "
                              "the diffusion coefficient times the gradient of the number density, in a steady state.", "modelling", ("D", "p1", "p2", "kB")),
         Assumption("A-tube", "The tube is long compared with its bore and wide compared with the mean free path of the tracer molecules, so that they collide with background molecules and not with "
                              "the wall, and the number density of the tracer is uniform in each chamber and falls linearly along the tube.", "boundary_condition", ("d", "L"))),
        _spec("Two large chambers at a uniform temperature of {T} K are joined by a straight round tube of bore {d} mm, which is long compared with its bore and is {L} cm long when today's session "
              "begins. Both chambers and the tube hold the same background gas at the same total pressure, so that there is no bulk flow. A dilute ideal tracer gas, whose molecules do not react, "
              "is in both chambers at the uniform partial pressures {p1} Pa in the first and {p2} Pa in the second, and it diffuses along the tube in a steady state. The diffusion coefficient of "
              "the tracer in the background gas at this total pressure is {D} cm²/s, and the tube is wide compared with the mean free path of the tracer molecules, so that they collide with background "
              "molecules and not with the wall of the tube. Take the Boltzmann constant to be {kB} J/K.",
              "At what rate do tracer molecules cross the tube from the first chamber to the second, counting the whole length of tube between the chambers?",
              "number of tracer molecules that cross the tube per second", "per second",
              "A separate tube B in another laboratory passes {v} {u}, but it is unrelated to this tube.",
              "A reference tube B passes {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffusion.", "W", equivalent=None, formats={"kB": ".4g"}),
        ("L", 1.3), _solve_tube_diffusion_rate, 7,
        "the steady diffusion equation solved on a mesh of two hundred cells with the two concentrations imposed at the ends, and the flux read from the solved profile, instead of the closed form",
        solver_rel_tol=1e-8,
        instances=({"d": 8.0, "L": 40.0, "D": 0.20, "p1": 60.0, "p2": 20.0, "T": 300.0, "kB": 1.381e-23},
                   {"d": 6.0, "L": 30.0, "D": 0.15, "p1": 80.0, "p2": 25.0, "T": 290.0, "kB": 1.381e-23},
                   {"d": 10.0, "L": 60.0, "D": 0.25, "p1": 50.0, "p2": 10.0, "T": 310.0, "kB": 1.38e-23},
                   {"d": 5.0, "L": 25.0, "D": 0.18, "p1": 70.0, "p2": 30.0, "T": 295.0, "kB": 1.381e-23}))


def s485_helium_effusion_rate() -> Structure:
    return Structure(
        "S485", "Initial rate at which helium effuses through a small hole from a rigid vessel into a vacuum", "statistical physics",
        "effusion_initial_rate_of_amount_through_small_hole_mean_speed_flux_vessel_volume_enlarged",
        (_in("V", "volume", "L", "volume that the helium fills when today's session begins", 2.0, (1.0, 5.0)),
         _in("n", "amount", "μmol", "amount of helium", 40.0, (20.0, 100.0)),
         _in("T", "temperature", "K", "temperature of the helium, which stays constant", 300.0, (280.0, 330.0)),
         _in("d", "length", "μm", "diameter of the hole", 10.0, (5.0, 15.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of helium, a stated constant", 4.003, (4.0, 4.01), provenance="assumed"),
         _in("R", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed"),
         _co("A", "area", "μm^2", "area of the hole", "pi*d**2/4"),
         _co("vb", "speed", "m/s", "mean speed of the helium atoms", "sqrt(8*R*T/(pi*M))"),
         _co("rate", "molar_flow", "nmol/s", "amount of helium that leaves through the hole per unit time at the moment the hole is opened", "(n/V)*(vb/4)*A")),
        "rate",
        (Assumption("A-effusion", "The hole is small compared with the mean free path of the atoms and the wall is thin, so each atom that reaches the hole leaves without a collision and none returns "
                                  "from the vacuum, and the rate of escape is the flux n vbar/4 of the atoms that cross unit area of a plane in one direction times the area of the hole.",
                    "modelling", ("d", "M", "R")),
         Assumption("A-gas", "The helium is an ideal monatomic gas at a constant temperature with a Maxwell distribution of speeds, uniformly spread through the whole volume that it fills, and the rate "
                             "is that at the moment the hole is opened, before the amount in the vessel has fallen.", "boundary_condition", ("V", "T", "n"))),
        _spec("A rigid vessel holds {n} μmol of helium, an ideal monatomic gas of molar mass {M} g/mol with a Maxwell distribution of speeds, at a constant temperature of {T} K. When today's session "
              "begins the helium fills a volume of {V} L. A small circular hole of diameter {d} μm in a thin wall of the vessel is then opened to a high vacuum outside. The hole is much smaller than "
              "the mean free path of the atoms, so each atom that reaches it leaves without a collision and none returns, and the helium stays at the same temperature. Take the molar gas constant to "
              "be {R} J/(mol·K).",
              "At what rate does helium leave through the hole at the moment it is opened, counting the whole volume that the helium fills?",
              "amount of helium that leaves per unit time", "nmol/s",
              "A separate vessel B in another laboratory loses helium at {v} {u}, but it is unrelated to this vessel.",
              "A reference vessel B loses helium at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the effusion.", "W", equivalent="μmol/s"),
        ("V", 1.3), _solve_effusion_rate, 6,
        "the flux through the hole as the double integral over the Maxwell distribution of speeds and the polar angle of v cos(theta), times the density and the area, instead of the closed form with "
        "the mean speed over four",
        solver_rel_tol=1e-7,
        instances=({"V": 2.0, "n": 40.0, "T": 300.0, "d": 10.0, "M": 4.003, "R": 8.314}, {"V": 3.0, "n": 64.0, "T": 290.0, "d": 12.0, "M": 4.003, "R": 8.314},
                   {"V": 1.5, "n": 33.0, "T": 320.0, "d": 8.0, "M": 4.0, "R": 8.314}, {"V": 2.5, "n": 45.0, "T": 310.0, "d": 15.0, "M": 4.003, "R": 8.31}))


_C486 = {"qe": 1.602176634e-19, "amu": 1.6605390666e-27}


def s486_saturated_vapour_mass() -> Structure:
    return Structure(
        "S486", "Mass of water vapour in a sealed flask held in a water bath", "statistical physics",
        "boltzmann_factor_saturated_vapour_pressure_ideal_gas_mass_of_vapour_bath_warmed",
        (_in("A0", "pressure", "GPa", "prefactor of the pressure of the saturated vapour", 40.0, (20.0, 80.0)),
         _in("eps", "ratio", "1", "energy that a molecule needs to leave the liquid, as a number of electronvolts", 0.42, (0.35, 0.50)),
         _in("T", "temperature", "K", "temperature at which the water bath holds the flask when today's session begins", 293.0, (285.0, 330.0)),
         _in("V", "volume", "L", "volume of the flask", 1.0, (1.0, 2.0)),
         _in("mu", "ratio", "1", "mass of a molecule of water as a number of atomic mass units, a stated constant", 18.02, (18.0, 18.03), provenance="assumed"),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("qe", "energy", "J", "energy of one electronvolt, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("amu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605390666e-27, (1.66e-27, 1.67e-27), provenance="assumed"),
         _co("x", "ratio", "1", "energy that a molecule needs in units of kB T", "eps*qe/(kB*T)"),
         _co("ps", "pressure", "kPa", "pressure of the saturated vapour", "A0*exp(-x)"),
         _co("mv", "mass", "mg", "mass of the vapour in the flask", "ps*V*mu*amu/(kB*T)")),
        "mv",
        (Assumption("A-vapour", "The pressure of the saturated vapour is A exp(-eps/(kB T)) over the range of temperature, the vapour is an ideal gas at the temperature of the bath, only water vapour is above "
                                "the liquid, and the volume of the liquid is small compared with the flask.", "modelling", ("A0", "eps", "mu", "kB", "qe", "amu")),
         Assumption("A-liquid", "There is enough liquid for some of it to remain at every temperature that the flask reaches, and the flask and its contents are in equilibrium at the temperature of the bath, which holds them at the stated temperature throughout unless the bath is reset.",
                    "boundary_condition", ("T", "V"))),
        _spec("A sealed flask of volume {V} L has had all the air removed, and it holds liquid water with only water vapour above it. The flask stands in a water bath that holds it, with its contents, at "
              "{T} K when today's session begins and keeps it at that temperature throughout unless the bath is reset, and the vapour is in equilibrium with the liquid. The pressure of the saturated vapour is p = A exp(−ε/(kB T)) over the range of temperature of this "
              "problem, where A = {A0} GPa, ε = {eps} eV is the energy that a molecule needs to leave the liquid, and kB = {kB} J/K. An electronvolt is {qe} J. The vapour is an ideal gas whose molecules have a mass of {mu} u, and an atomic mass unit is {amu} kg. The "
              "volume of the liquid is small compared with the flask, and there is enough liquid for some of it to remain at every temperature that the flask reaches.",
              "What mass of water vapour does the flask hold when the vapour is in equilibrium with the liquid at the temperature at which the bath is holding the flask when the vapour mass is found?",
              "mass of the water vapour in the flask", "mg",
              "A separate flask B in another laboratory holds {v} {u} of vapour, but it is unrelated to this flask.",
              "A reference flask B holds {v} {u} of vapour.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the evaporation.", "W", equivalent="g", formats={"kB": ".4g", "qe": ".10g", "amu": ".11g"}),
        ("T", 1.03), _solve_saturated_vapour_mass, 8,
        "the pressure of the saturated vapour from the integral of the van 't Hoff equation from infinite temperature, where the pressure is the prefactor, and the mass from the ideal-gas law, instead of the closed "
        "exponential",
        solver_rel_tol=1e-8,
        instances=({"A0": 40.0, "eps": 0.42, "T": 293.0, "V": 1.0, "mu": 18.02, "kB": 1.381e-23, **_C486}, {"A0": 40.0, "eps": 0.42, "T": 288.0, "V": 1.5, "mu": 18.02, "kB": 1.381e-23, **_C486},
                   {"A0": 35.0, "eps": 0.41, "T": 298.0, "V": 1.2, "mu": 18.0, "kB": 1.38e-23, **_C486}, {"A0": 45.0, "eps": 0.43, "T": 290.0, "V": 2.0, "mu": 18.02, "kB": 1.381e-23, **_C486}))


def s487_atomic_beam_flight_time() -> Structure:
    return Structure(
        "S487", "Mean time of flight of the atoms of an effusive beam from the oven to the detector", "statistical physics",
        "effusive_beam_flux_weighted_mean_inverse_speed_time_of_flight_flight_tube_lengthened",
        (_in("M", "molar_mass", "g/mol", "molar mass of sodium, a stated constant", 22.99, (20.0, 90.0), provenance="assumed"),
         _in("T", "temperature", "K", "temperature of the sodium vapour in the oven", 650.0, (400.0, 800.0)),
         _in("L", "length", "cm", "length of the flight tube from the hole to the detector when today's session begins", 60.0, (30.0, 100.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("NA", "avogadro_constant", "1/mol", "Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _co("ma", "mass", "u", "mass of one atom", "M/NA"),
         _co("s", "inverse_speed", "s/m", "square root of m over 2 kB T, the reciprocal of the most probable speed", "sqrt(ma/(2*kB*T))"),
         _co("inv", "inverse_speed", "s/m", "mean reciprocal speed of the atoms that leave through the hole", "sqrt(pi)*s/2"),
         _co("tf", "time", "ms", "mean time of flight", "L*inv")),
        "tf",
        (Assumption("A-oven", "The sodium vapour in the oven is an ideal gas in equilibrium at the stated temperature with a Maxwell distribution of speeds, and the hole is small compared with the mean free path "
                              "and the wall thin, so the atoms leave by effusion and the speeds of those that pass through the hole in an interval go as v cubed times the Maxwell factor.",
                    "modelling", ("T", "M", "kB", "NA")),
         Assumption("A-flight", "The atoms fly in straight lines without collisions through the high vacuum to a small detector straight ahead of the hole, and the time of flight of an atom is the path over its speed.",
                    "boundary_condition", ("L",))),
        _spec("In an atomic beam apparatus, sodium vapour in an oven is an ideal gas of molar mass {M} g/mol in equilibrium at {T} K, with a Maxwell distribution of speeds. A small hole in a thin wall of the "
              "oven is much smaller than the mean free path of the atoms, so they leave by effusion. Those that travel straight ahead pass without collisions through a flight tube, which is {L} cm long from the "
              "hole to a small detector at its far end, straight ahead of the hole, when today's session begins. The whole path is a high vacuum. Take the Boltzmann constant to be {kB} J/K and the Avogadro "
              "constant to be {NA} per mole.",
              "Averaged over the atoms that pass through the hole in an interval and reach the detector, what is the mean time of flight from the hole to the detector, counting the whole length of the flight tube?",
              "mean time of flight from the hole to the detector", "ms",
              "A separate beam B in another laboratory has a time of flight of {v} {u}, but it is unrelated to this beam.",
              "A reference beam B has a time of flight of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight.", "W", equivalent="s", formats={"kB": ".4g", "NA": ".4g"}),
        ("L", 1.3), _solve_beam_flight_time, 5,
        "the mean of the time of flight, the path over the speed, taken by quadrature over the speed distribution v cubed times the Maxwell factor of the atoms that leave through the hole, instead of the closed "
        "form with the square root of pi over two",
        solver_rel_tol=1e-8,
        instances=({"M": 22.99, "T": 650.0, "L": 60.0, "kB": 1.381e-23, "NA": 6.022e23}, {"M": 39.1, "T": 700.0, "L": 80.0, "kB": 1.381e-23, "NA": 6.022e23},
                   {"M": 22.99, "T": 600.0, "L": 45.0, "kB": 1.38e-23, "NA": 6.022e23}, {"M": 85.47, "T": 450.0, "L": 70.0, "kB": 1.381e-23, "NA": 6.02e23}))


_C488 = {"amu": 1.6605390666e-27, "qe": 1.602176634e-19}


def s488_reactive_collision_rate() -> Structure:
    return Structure(
        "S488", "Rate of reactive collisions between two gases in a rigid vessel in the line-of-centres model", "statistical physics",
        "collision_theory_line_of_centres_activation_boltzmann_factor_reactive_collision_rate_vessel_enlarged",
        (_in("V", "volume", "L", "volume that the two gases fill when today's session begins", 2.0, (1.0, 5.0)),
         _in("nA", "amount", "mmol", "amount of gas A", 0.20, (0.1, 0.6)),
         _in("nB", "amount", "mmol", "amount of gas B", 0.30, (0.1, 0.6)),
         _in("T", "temperature", "K", "temperature of the gases, which stays constant", 700.0, (600.0, 900.0)),
         _in("d", "length", "pm", "distance between the centres of an A atom and a B atom when they collide", 450.0, (350.0, 550.0)),
         _in("mA", "ratio", "1", "mass of an A atom as a number of atomic mass units", 39.1, (20.0, 60.0)),
         _in("mB", "ratio", "1", "mass of a B atom as a number of atomic mass units", 85.5, (30.0, 140.0)),
         _in("Ea", "ratio", "1", "least energy of the relative motion along the line of centres for a reactive collision, as a number of electronvolts", 0.60, (0.4, 0.8)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("NA", "avogadro_constant", "1/mol", "Avogadro constant, a stated constant", 6.022e23, (6.0e23, 6.05e23), provenance="assumed"),
         _in("amu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605390666e-27, (1.66e-27, 1.67e-27), provenance="assumed"),
         _in("qe", "energy", "J", "energy of one electronvolt, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _co("sig", "area", "nm^2", "collision cross-section of an A atom and a B atom", "pi*d**2"),
         _co("mur", "mass", "u", "reduced mass of an A atom and a B atom", "mA*mB/(mA + mB)*amu"),
         _co("vr", "speed", "m/s", "mean relative speed of an A atom and a B atom", "sqrt(8*kB*T/(pi*mur))"),
         _co("f", "ratio", "1", "fraction of the collisions with enough energy along the line of centres", "exp(-Ea*qe/(kB*T))"),
         _co("Z", "frequency", "per second", "number of reactive collisions per second in the vessel", "nA*NA*nB*NA*sig*vr*f/V")),
        "Z",
        (Assumption("A-collisions", "Both gases are dilute ideal gases of hard-sphere atoms in equilibrium at one temperature with Maxwell distributions of speeds, only collisions between an A atom and a B atom are "
                                    "counted, and the number of such collisions per unit time and volume is the product of the two number densities, the cross-section and the mean relative speed.",
                    "modelling", ("d", "mA", "mB", "kB", "NA", "amu")),
         Assumption("A-reaction", "A collision is reactive when the part of the relative kinetic energy along the line of centres at contact is at least Ea, so that the fraction of collisions that are reactive "
                                  "is exp(-Ea/kB T); the rate is that at the instant considered, before any reactant is used up, and the atoms of each gas are spread uniformly through the whole volume.",
                    "boundary_condition", ("Ea", "T", "V", "qe"))),
        _spec("A rigid vessel is held at a constant temperature of {T} K. When today's session begins the two gases A and B fill a volume of {V} L, with {nA} mmol of A atoms of mass {mA} u and {nB} mmol of B "
              "atoms of mass {mB} u. Both are dilute ideal gases in thermal equilibrium with Maxwell-distributed speeds, and the atoms are hard spheres: an A atom and a B atom collide when the distance between "
              "their centres is {d} pm, and only collisions between an A atom and a B atom are counted. Such a collision is reactive when the part of the relative kinetic energy that lies along the line of "
              "centres at contact is at least {Ea} eV, and not otherwise. Take the Boltzmann constant to be {kB} J/K and the Avogadro constant to be {NA} per mole. An atomic mass unit is {amu} kg and an electronvolt is {qe} J.",
              "How many reactive collisions occur per second in the whole vessel at the instant before any reactant has been used up, counting the whole volume that the gases fill?",
              "number of reactive collisions per second in the vessel", "per second",
              "A separate vessel B in another laboratory has {v} {u} reactive collisions, but it is unrelated to this vessel.",
              "A reference vessel B has {v} {u} reactive collisions.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the collisions.", "W", equivalent=None, formats={"kB": ".4g", "NA": ".4g", "amu": ".11g", "qe": ".10g"}),
        ("V", 1.3), _solve_reactive_collision_rate, 12,
        "the line-of-centres cross-section sigma (1 - Ea/E) times the relative speed integrated by quadrature over the Maxwell distribution of the relative energy above Ea, instead of the closed form "
        "with the mean relative speed and the Boltzmann factor",
        solver_rel_tol=1e-7,
        instances=({"V": 2.0, "nA": 0.20, "nB": 0.30, "T": 700.0, "d": 450.0, "mA": 39.1, "mB": 85.5, "Ea": 0.60, "kB": 1.381e-23, "NA": 6.022e23, **_C488},
                   {"V": 3.0, "nA": 0.30, "nB": 0.25, "T": 800.0, "d": 400.0, "mA": 23.0, "mB": 39.1, "Ea": 0.70, "kB": 1.381e-23, "NA": 6.022e23, **_C488},
                   {"V": 1.5, "nA": 0.15, "nB": 0.40, "T": 650.0, "d": 480.0, "mA": 39.1, "mB": 133.0, "Ea": 0.55, "kB": 1.38e-23, "NA": 6.022e23, **_C488},
                   {"V": 4.0, "nA": 0.50, "nB": 0.35, "T": 850.0, "d": 380.0, "mA": 28.0, "mB": 85.5, "Ea": 0.75, "kB": 1.381e-23, "NA": 6.02e23, **_C488}))


def s489_dye_diffusion_concentration() -> Structure:
    return Structure(
        "S489", "Concentration of a dye that has diffused down a long column of still water at the tip of a pipette", "statistical physics",
        "semi_infinite_diffusion_constant_surface_concentration_erfc_profile_stokes_einstein_pipette_lowered",
        (_in("T", "temperature", "K", "temperature of the water", 293.0, (280.0, 310.0)),
         _in("eta", "viscosity", "Pa*s", "viscosity of the water, a stated constant", 1.002e-3, (0.8e-3, 1.4e-3), provenance="assumed"),
         _in("r", "length", "nm", "radius of a dye molecule", 0.45, (0.3, 1.0)),
         _in("x", "length", "mm", "depth of the pipette tip below the surface of the water when today's session begins", 3.0, (1.5, 6.0)),
         _in("t", "time", "h", "time for which the dye has been diffusing when the sample is drawn", 2.0, (1.0, 5.0)),
         _in("c0", "concentration", "mmol/L", "concentration of the dye at the surface of the water", 100.0, (50.0, 200.0)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _co("D", "diffusion_coefficient", "μm^2/s", "diffusion coefficient of the dye in the water", "kB*T/(6*pi*eta*r)"),
         _co("z", "ratio", "1", "depth of the tip in units of twice the square root of D t", "x/(2*sqrt(D*t))"),
         _co("fr", "ratio", "1", "concentration at the tip in units of the surface concentration", "erfc(z)"),
         _co("c", "concentration", "mmol/L", "concentration of the dye at the tip", "c0*fr")),
        "c",
        (Assumption("A-column", "The column of water is so long that the dye has not reached its lower end, the water at the surface is held at the surface concentration for the whole time, there is no dye in the "
                                "water at time zero, the water is at rest and the dye spreads by one-dimensional diffusion alone with a constant diffusion coefficient.", "boundary_condition", ("c0", "t")),
         Assumption("A-pipette", "The pipette draws a negligible volume and does not disturb the water, and the dye molecule is a sphere that moves as in Stokes's law with no slip, so D = kB T/(6 pi eta r).",
                    "modelling", ("eta", "r", "kB", "T"))),
        _spec("A long vertical tube holds water at rest at a uniform temperature of {T} K, with a large reservoir of dye solution above it that holds the concentration of the dye at the surface of the water "
              "at {c0} mmol/L for the whole time. At time zero the water in the tube holds no dye, and the dye then spreads down the tube by one-dimensional diffusion alone; the tube is so long that the dye "
              "has not reached its lower end. A dye molecule is a sphere of radius {r} nm that moves in the water as in Stokes's law with no slip, so that its diffusion coefficient is D = kB T divided by (six times π times η times r), where "
              "the viscosity of the water is η = {eta} Pa·s and the Boltzmann constant is kB = {kB} J/K. A pipette draws a negligible volume of liquid and does not disturb the water. When today's session begins "
              "the tip of the pipette is {x} mm below the surface, and a sample is drawn through it at the moment when the dye has been diffusing for {t} h.",
              "What is the concentration of the dye in the sample, counting every millimetre of depth that the tip of the pipette is below the surface?",
              "concentration of the dye in the sample", "mmol/L",
              "A separate tube B in another laboratory holds a dye at {v} {u}, but it is unrelated to this tube.",
              "A reference tube B holds a dye at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffusion.", "W", equivalent="mol/m^3", formats={"eta": ".4g", "kB": ".4g"}),
        ("x", 1.3), _solve_dye_concentration, 7,
        "the similarity solution of the diffusion equation written as one minus the integral of the Gaussian from zero to the similarity variable, done by quadrature, instead of the complementary error function",
        solver_rel_tol=1e-8,
        instances=({"T": 293.0, "eta": 1.002e-3, "r": 0.45, "x": 3.0, "t": 2.0, "c0": 100.0, "kB": 1.381e-23},
                   {"T": 298.0, "eta": 0.89e-3, "r": 0.60, "x": 2.5, "t": 3.0, "c0": 80.0, "kB": 1.381e-23},
                   {"T": 288.0, "eta": 1.14e-3, "r": 0.35, "x": 4.0, "t": 1.5, "c0": 150.0, "kB": 1.38e-23},
                   {"T": 303.0, "eta": 0.80e-3, "r": 0.80, "x": 3.5, "t": 4.0, "c0": 60.0, "kB": 1.381e-23}))


_C490 = {"amu": 1.6605390666e-27}


def s490_centrifuge_enrichment() -> Structure:
    return Structure(
        "S490", "Enrichment factor between the axis and the wall of a gas centrifuge for two isotopes of uranium hexafluoride", "statistical physics",
        "rotating_ideal_gas_radial_boltzmann_factor_isotope_ratio_axis_to_wall_rotor_speed_raised",
        (_in("N", "angular_velocity", "rpm", "speed of the rotor when today's session begins", 50000.0, (20000.0, 90000.0)),
         _in("r", "length", "cm", "internal radius of the rotor", 10.0, (5.0, 15.0)),
         _in("T", "temperature", "K", "temperature of the gas, the same at every radius", 320.0, (290.0, 350.0)),
         _in("dm", "ratio", "1", "excess of the mass of a heavier molecule over that of a lighter molecule, as a number of atomic mass units", 3.0, (2.5, 3.5)),
         _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed"),
         _in("amu", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605390666e-27, (1.66e-27, 1.67e-27), provenance="assumed"),
         _co("v", "speed", "m/s", "speed of the wall of the rotor", "N*r"),
         _co("dE", "energy", "J", "excess of the magnitude of the centrifugal potential energy (minus m v^2/2) of a heavier molecule over that of a lighter molecule at the wall", "dm*amu*v**2/2"),
         _co("x", "ratio", "1", "that energy in units of kB T", "dE/(kB*T)"),
         _co("alpha", "ratio", "1", "ratio of lighter to heavier molecules on the axis over that at the wall", "exp(x)"),
         _co("ex", "ratio", "%", "excess of the ratio on the axis over the ratio at the wall", "alpha - 1")),
        "ex",
        (Assumption("A-rotating-gas", "The gas is an ideal gas in equilibrium that turns as a solid body with the rotor at a uniform temperature, so that in the rotating frame the number density of each kind of molecule "
                                      "follows the Boltzmann factor of its centrifugal potential energy, which is minus m w^2 r^2/2 (the lowest energy is at the wall), so that the density of each kind goes as exp(+m w^2 r^2/(2 kB T)) and the heavier kind is the more strongly concentrated towards the wall, and the molecules of the two kinds do not affect one another's distribution.",
                    "modelling", ("T", "dm", "kB", "amu")),
         Assumption("A-speed", "The stated speed is the speed at which the rotor turns when the ratios are measured, the gas has settled to equilibrium at it, and the wall is at the stated radius from the axis.",
                    "boundary_condition", ("N", "r"))),
        _spec("The rotor of a gas centrifuge has an internal radius of {r} cm and turns at {N} rpm when today's session begins. It holds uranium hexafluoride gas, which is an ideal gas at a uniform temperature "
              "of {T} K. The gas is a mixture of two kinds of molecule, a lighter kind and a heavier kind whose mass is {dm} u greater, and the molecules of the two kinds do not affect one another's distribution. "
              "The gas has settled to equilibrium and turns as a solid body with the rotor, and the molecules of each kind have a Maxwell-Boltzmann distribution in the rotating frame. Take the Boltzmann constant "
              "to be {kB} J/K. An atomic mass unit is {amu} kg.",
              "By what percentage is the ratio of the number of lighter molecules to the number of heavier molecules on the axis greater than the same ratio at the wall, counting the whole speed of the rotor?",
              "percentage by which the ratio on the axis exceeds the ratio at the wall", "%",
              "A separate centrifuge B in another plant has an excess of {v} {u}, but it is unrelated to this rotor.",
              "A reference centrifuge B has an excess of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the separation.", "W", equivalent=None, formats={"kB": ".4g", "amu": ".11g"}),
        ("N", 1.3), _solve_centrifuge_enrichment, 6,
        "the radial Boltzmann equation for the logarithm of the ratio of the number densities integrated by quadrature from the axis to the wall, and its exponential, instead of the closed form",
        solver_rel_tol=1e-9,
        instances=({"N": 50000.0, "r": 10.0, "T": 320.0, "dm": 3.0, "kB": 1.381e-23, **_C490}, {"N": 60000.0, "r": 8.0, "T": 310.0, "dm": 3.0, "kB": 1.381e-23, **_C490},
                   {"N": 40000.0, "r": 12.0, "T": 330.0, "dm": 3.0, "kB": 1.38e-23, **_C490}, {"N": 70000.0, "r": 7.0, "T": 300.0, "dm": 3.0, "kB": 1.381e-23, **_C490}))


ALL = (s481_argon_mean_free_path, s482_balloon_pressure, s483_capillary_diffusion_time, s484_tracer_gas_diffusion_rate, s485_helium_effusion_rate,
       s486_saturated_vapour_mass, s487_atomic_beam_flight_time, s488_reactive_collision_rate, s489_dye_diffusion_concentration, s490_centrifuge_enrichment)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S481": "introductory", "S482": "introductory", "S483": "introductory", "S484": "intermediate", "S485": "intermediate",
    "S486": "intermediate", "S487": "upper-university", "S488": "upper-university", "S489": "upper-university", "S490": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S481": _plan(
        "S481",
        "The mean free path is 1/(sqrt(2) n sigma), with n the number of atoms per unit volume, n = (m/M) NA/V, and sigma = pi d^2. Find the cross-section, then the mean free path.",
        {"sig": ("Collision cross-section, sigma = pi d^2", "Two hard spheres collide when their centres are a distance d apart, so the target area for the centre of one is a circle of radius d."),
         "lam": ("Mean free path, lambda = V M/(sqrt(2) sigma m NA)",
                 "The number of atoms is (m/M) NA, the number density is that over V, and the mean free path is 1/(sqrt(2) n sigma), the factor sqrt(2) coming from the motion of the atoms that are struck.")},
        "More argon in the same volume means more atoms per unit volume and a shorter mean free path, in inverse proportion to the mass."),
    "S482": _plan(
        "S482",
        "The number density of an isothermal gas in a uniform gravitational field follows the Boltzmann factor exp(-m g z/kB T), and the pressure goes with it, so p = p0 exp(-M g h/R T). Find the exponent, then the pressure.",
        {"x": ("Exponent, x = M g h/(R T)", "The weight of one mole of air raised through h is M g h, to be compared with the thermal energy R T of a mole."),
         "p": ("Pressure at the balloon, p = p0 exp(-x)", "The pressure of an ideal gas is proportional to its number density, which falls by the Boltzmann factor exp(-x) from the ground to the balloon.")},
        "A longer tether puts the balloon higher, so the exponent is larger and the pressure is smaller, but still positive."),
    "S483": _plan(
        "S483",
        "The diffusion coefficient follows from the Stokes-Einstein relation, D = kB T/(6 pi eta r); the mean-square displacement along the axis is 2 D t, and setting it equal to L^2 gives t = L^2/(2 D). "
        "Find D, then the time.",
        {"D": ("Diffusion coefficient, D = kB T/(6 pi eta r)", "The drag on a sphere in Stokes's law is 6 pi eta r times its speed, and the Einstein relation makes D equal to kB T over the drag coefficient."),
         "t": ("Time for the rms displacement to reach L, t = L^2/(2 D)", "The mean-square displacement along one axis is 2 D t, and the root-mean-square displacement equals L when 2 D t = L^2.")},
        "A longer tube takes longer to cross, in proportion to the square of its length."),
    "S484": _plan(
        "S484",
        "In a steady state the flux of tracer molecules along the tube is D times the difference of the number densities over the length, and the rate is the flux times the cross-section. Find the cross-section, the "
        "difference of the number densities from the ideal-gas law, then the rate.",
        {"A": ("Cross-section, A = pi d^2/4", "The tube is round with bore d."),
         "dn": ("Difference of number density, dn = (p1 - p2)/(kB T)", "For an ideal gas the number density of the tracer is its partial pressure over kB T, at the same temperature in both chambers."),
         "rate": ("Rate of crossing, N' = A D dn/L", "Fick's law gives the flux D dn/L for a linear profile along the tube of length L, and the rate is the flux times the area.")},
        "A longer tube has a smaller gradient of the number density and passes fewer molecules per second, in inverse proportion to its length."),
    "S485": _plan(
        "S485",
        "At the moment the hole is opened the atoms cross unit area of the hole at the rate n_density vbar/4, with vbar the mean speed, so the amount per second is (n/V)(vbar/4) A. Find the area of the hole, the mean "
        "speed, then the rate.",
        {"A": ("Area of the hole, A = pi d^2/4", "The hole is circular with diameter d."),
         "vb": ("Mean speed, vbar = sqrt(8 R T/(pi M))", "The mean speed of a Maxwell distribution of atoms of molar mass M at temperature T."),
         "rate": ("Rate of effusion, rate = (n/V)(vbar/4) A", "The amount per unit volume is n/V, the flux through unit area in one direction is a quarter of the density times the mean speed, and the hole has area A.")},
        "Spreading the same helium through a larger volume lowers its density and the rate of effusion, in inverse proportion to the volume."),
    "S486": _plan(
        "S486",
        "The pressure of the saturated vapour is A exp(-eps/kB T), the Boltzmann factor of the energy that a molecule needs to leave the liquid; the vapour is an ideal gas, so its mass is p V m/(kB T). Find the exponent, "
        "the pressure, then the mass.",
        {"x": ("Boltzmann exponent, x = eps qe/(kB T)", "The energy that a molecule needs, eps electronvolts of qe joules each, is compared with the thermal energy kB T."),
         "ps": ("Pressure of the saturated vapour, ps = A exp(-x)", "The stated law of the vapour pressure with the Boltzmann factor."),
         "mv": ("Mass of the vapour, mv = ps V mu amu/(kB T)", "For an ideal gas the number of molecules is p V/(kB T), and each has mass mu atomic mass units of amu kilograms each.")},
        "A warmer bath gives a larger Boltzmann factor, a higher pressure and more vapour, while the liquid remains."),
    "S487": _plan(
        "S487",
        "The atoms that pass through the hole in an interval have speeds distributed as v^3 exp(-m v^2/2 kB T); the mean of 1/v over that distribution is (sqrt(pi)/2) sqrt(m/2 kB T), and the mean time of flight is "
        "the path times it. Find the mass of an atom, the speed scale, the mean reciprocal speed, then the time.",
        {"ma": ("Mass of an atom, m = M/NA", "A mole of sodium has mass M and holds NA atoms."),
         "s": ("Reciprocal speed scale, s = sqrt(m/(2 kB T))", "The Maxwell factor is exp(-v^2 s^2), with s the reciprocal of the most probable speed."),
         "inv": ("Mean reciprocal speed, <1/v> = sqrt(pi) s/2", "The integral of v^2 exp(-s^2 v^2) over that of v^3 exp(-s^2 v^2), the second weighting the speeds of the atoms that leave through the hole."),
         "tf": ("Mean time of flight, tf = L <1/v>", "The time of an atom is the path over its speed, and the mean of the path over the speed is the path times the mean of 1/v.")},
        "A longer tube takes proportionally longer; hotter atoms are faster, so the time falls as the square root of the temperature."),
    "S488": _plan(
        "S488",
        "The number of collisions per second in the vessel between the A and B atoms is N_A N_B sigma vrel/V, with vrel the mean relative speed; the fraction that is reactive is the Boltzmann factor exp(-Ea/kB T) of the "
        "energy along the line of centres. Find the cross-section, the reduced mass, the mean relative speed, the fraction, then the rate.",
        {"sig": ("Cross-section, sigma = pi d^2", "An A atom and a B atom collide when their centres are within d."),
         "mur": ("Reduced mass, mu = mA mB amu/(mA + mB)", "The relative motion of the two atoms is that of one particle of the reduced mass."),
         "vr": ("Mean relative speed, vr = sqrt(8 kB T/(pi mu))", "The relative velocity has a Maxwell distribution for the reduced mass."),
         "f": ("Reactive fraction, f = exp(-Ea qe/(kB T))", "For hard spheres the fraction of collisions in which the energy along the line of centres is at least Ea is the Boltzmann factor of Ea."),
         "Z": ("Rate, Z = nA NA nB NA sigma vr f/V", "The numbers of atoms are the amounts times NA, the collisions per unit time in the vessel are N_A N_B sigma vr/V, and the fraction f of them is reactive.")},
        "A larger volume with the same atoms lowers both densities and the rate of reactive collisions falls in inverse proportion to the volume."),
    "S489": _plan(
        "S489",
        "For one-dimensional diffusion into a long column with the surface held at c0 the concentration at depth x after a time t is c0 erfc(x/(2 sqrt(D t))). Find the diffusion coefficient, the similarity variable, "
        "the complementary error function, then the concentration.",
        {"D": ("Diffusion coefficient, D = kB T/(6 pi eta r)", "The Stokes-Einstein relation for a sphere moving in a viscous liquid."),
         "z": ("Similarity variable, z = x/(2 sqrt(D t))", "The diffusion equation with a surface held at a constant concentration has a solution that depends on x and t only through this combination."),
         "fr": ("Relative concentration, erfc(z)", "The solution that is c0 at the surface and zero far below it is c0 times the complementary error function of z."),
         "c": ("Concentration, c = c0 erfc(z)", "Multiply the relative concentration by the concentration at the surface.")},
        "A deeper tip is reached by less dye, so the concentration falls with depth, from the surface value at zero depth towards zero."),
    "S490": _plan(
        "S490",
        "In the rotating frame each kind of molecule has the centrifugal potential energy -m w^2 r^2/2, lowest at the wall, and so the Boltzmann factor exp(+m w^2 r^2/(2 kB T)), so the ratio of the lighter to the heavier number density falls from the axis to the wall by exp(-dm w^2 R^2/2 kB T); "
        "the ratio on the axis over that at the wall is the exponential of the excess of the heavier kind's centrifugal potential-energy magnitude (m w^2 R^2/2) over the lighter kind's, at the wall, in units of kB T. Find the speed of the wall, the energy, the exponent, the factor, then its excess over one.",
        {"v": ("Speed of the wall, v = w r", "The rotor turns at angular speed w, so its wall moves at w times the radius."),
         "dE": ("Energy difference, dE = dm amu v^2/2", "A molecule at the wall has a centrifugal potential energy of minus its mass times v^2/2 relative to the axis, and the two kinds differ in mass by dm."),
         "x": ("Boltzmann exponent, x = dE/(kB T)", "The Boltzmann factor compares the energy difference with the thermal energy."),
         "alpha": ("Boltzmann factor, alpha = exp(x)", "The heavier kind is favoured at the wall by exp(dE/kB T) more than the lighter kind, so the ratio of lighter to heavier on the axis is greater by that factor."),
         "ex": ("Excess, alpha - 1, as a percentage", "The ratio on the axis is alpha times the ratio at the wall, so it exceeds it by alpha minus one of the ratio at the wall.")},
        "A faster rotor makes the exponent larger and the excess greater, from zero at rest."),
}
