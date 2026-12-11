"""M500 phase 4, batch b22: ten new DECOY-v2 structures S611 to S620 in gravitation (the speed change of a planned burn that turns the plane of a circular orbit, the gain of the period of a pendulum gravimeter carried up a tower, the spin rate at which a laboratory centrifuge reproduces the surface gravity of Mars, the rise of the reading of a beam balance whose hanging brass sphere is pulled by a lead sphere on a jack, the difference of the gravitational accelerations at the two sensors of a gravity gradiometer, the far speed of a canister fired from a spring launcher on an asteroid, the deflection of a torsion balance whose twist constant follows from its free period, with the pull of the farther large spheres counted, the period of the orbit after a planned burn pointed away from the direction of flight, the propellant for an escape burn from a parking orbit, and the period of a torsion pendulum stiffened by the pull of two lead spheres on the line of its arm), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b20.py` and `lib_m250p4_b21.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the circular speed by root finding and the speed change as the length of the difference of two velocity vectors; the period gain as the
difference of the two periods at the two distances from the centre, taken from the circular-frequency relation of a pendulum; the spin rate by root finding; the pull of the lead sphere as the derivative of the potential energy, taken by a complex step; the difference of the accelerations as the integral of the gradient 2 G M / r^3 along the baseline; the far speed from the spring energy integrated over the stroke and the work of gravity integrated to infinity;
the deflection by root finding on the balance of the torques, with the twist constant from the period of the free swing; the period from the orbit integrated numerically over one revolution; the propellant from the rocket equation integrated as a differential equation of the mass; the stiffness from the second derivative of the potential energy of the four pulls, taken numerically), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (the spherically symmetric bodies acting as point masses, the neglected pulls of every other body, the circular or elliptical orbits, the short burns, the absent air and rotation, the light arms, fibres, strings and springs, the small turns and swings, the geometry of every sphere and sensor) is stated in the problem text, and every numeral of the text is an input.

Gravitation is the topic: orbits and transfers, tides (the gradient of the field, the tidal stiffness of a torsion pendulum), escape and Kepler's laws. Lab settings (a torsion balance, a beam balance, a gravimeter on a tower, a gradiometer, a centrifuge) and planned missions (a burn, a launch, a payload that are planned but not yet carried out) give every R quantity a value that can be changed and changed back on the same object. The batch avoids the programs of S371 (Cavendish angle from the fibre geometry), S372 (tether between two satellites), S373, S374, S378, S380 (falls, gravimeters and cables in inverse-square fields), S375 (spring balance on a spinning planet), S376, S377, S379, S251, S252, S280 (Hohmann total), S281 (escape speed from density) and S37 (period of a low orbit).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S611, S612, S613 introductory (two relations); S614, S615, S616 intermediate (three relations); S617, S618, S619, S620 upper-university (four relations each).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import cmath
import math

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, mass, time = dm.UNITS["m"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim
    extra = (("N*m^2/kg^2", length ** 3 / (mass * time ** 2), 1.0),
             ("mrad", dm.UNITS["rad"].dim, 1e-3),
             ("nm/s^2", length / time ** 2, 1e-9),
             ("μg", mass, 1e-9),
             ("μs/m", time / length, 1e-6),
             ("mg", mass, 1e-6),
             ("1/s^2", time ** -2, 1.0),
             ("1/m^2", length ** -2, 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _gc():
    return _in("G", "gravitational_constant", "N*m^2/kg^2", "gravitational constant, a stated constant", 6.674e-11, (6.6e-11, 6.8e-11), provenance="assumed")


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_plane_change(g, mass, radius, turn):
    # The circular speed by bracketing the balance of the pull and the centripetal force; the speed change as the length of the difference
    # of two velocity vectors of that size at the angle of the turn.
    v = brentq(lambda s: s * s / radius - g * mass / radius ** 2, 1.0, 1e5, xtol=1e-12, rtol=1e-15)
    return float(abs(cmath.rect(v, turn) - complex(v, 0.0)))


def _solve_tower_pendulum(g, mass, length, height):
    # The period at the distance r from the centre of a spherically symmetric earth, 2 pi sqrt(L r^2/(G M)), evaluated at an arbitrary
    # ground radius and at that radius plus the height of the platform; the gain is their difference, which does not depend on the radius.
    def period(r):
        return 2.0 * math.pi * math.sqrt(length * r * r / (g * mass))

    ground = 4.0e6  # any radius: the gain is the same
    return float(period(ground + height) - period(ground))


def _solve_centrifuge(g, mass, radius, arm):
    # The angular speed by bracketing omega^2 r = G M / R^2.
    surface = g * mass / radius ** 2
    return float(brentq(lambda w: w * w * arm - surface, 1e-6, 1e3, xtol=1e-15, rtol=1e-15))


def _solve_jolly(g, rho, a, m, g0, d):
    # The mass of the lead sphere by integrating its density over spherical shells; the pull as minus the derivative of the potential energy
    # -G M m / d, taken by a complex step; the rise of the reading as the pull over g.
    big, _ = quad(lambda s: rho * 4.0 * math.pi * s * s, 0.0, a, epsabs=0.0, epsrel=1e-13)

    def potential(x):
        return -g * big * m / x

    h = 1e-20
    pull = -(potential(complex(d, h)).imag / h)
    return float(abs(pull) / g0)


def _solve_gradiometer(g, mass, r_low, baseline):
    # The difference of the accelerations as the integral of the gradient 2 G M / r^3 from the lower to the upper sensor.
    diff, _ = quad(lambda r: 2.0 * g * mass / r ** 3, r_low, r_low + baseline, epsabs=0.0, epsrel=1e-13)
    return float(diff)


def _solve_canister(g, mass, radius, k, m, x):
    # The launch speed from the elastic energy integrated over the stroke; the far speed from the energy left after the work of gravity
    # integrated from the surface to infinity.
    elastic, _ = quad(lambda s: k * s, 0.0, x, epsabs=0.0, epsrel=1e-13)
    work, _ = quad(lambda r: g * mass * m / r ** 2, radius, math.inf, epsabs=0.0, epsrel=1e-13)
    return float(math.sqrt(2.0 * (elastic - work) / m))


def _solve_cavendish_period(g, big, length, period, d):
    # The torques of the four pulls on an arm of a trial mass of one kilogram per small sphere, summed as vector moments; the twist constant
    # from the free period with the same trial mass; the deflection by bracketing the balance of the two torques.
    trial = 1.0
    half = length / 2.0
    torque = 0.0
    for sign in (1.0, -1.0):
        small = complex(sign * half, 0.0)
        for big_at in (complex(half, d), complex(-half, -d)):
            sep = big_at - small
            force = g * big * trial / abs(sep) ** 2 * sep / abs(sep)
            torque += (small.conjugate() * force).imag
    kappa = 4.0 * math.pi ** 2 * (2.0 * trial * half * half) / period ** 2
    return float(brentq(lambda t: kappa * t - torque, 0.0, 1.0, xtol=1e-16, rtol=1e-15))


def _solve_burn_period(g, mass, radius, dv, phi):
    # The circular speed; the velocity after the burn as a vector (the forward and the outward parts); the orbit integrated in the plane
    # until the probe crosses the line of the burn point again, outward, giving the period numerically.
    gm = g * mass
    v = math.sqrt(gm / radius)
    state = (radius, 0.0, dv * math.sin(phi), v + dv * math.cos(phi))

    def rhs(_t, y):
        r3 = (y[0] * y[0] + y[1] * y[1]) ** 1.5
        return (y[2], y[3], -gm * y[0] / r3, -gm * y[1] / r3)

    def crossing(_t, y):
        return y[1]

    crossing.direction = 1.0
    t_end = 2.5 * 2.0 * math.pi * math.sqrt(radius ** 3 / gm)  # longer than the period of every orbit here
    sol = solve_ivp(rhs, (0.0, t_end), state, method="DOP853", rtol=1e-12, atol=1e-6, events=crossing)
    times = [t for t in sol.t_events[0] if t > 1.0]
    return float(times[0])


def _solve_escape_propellant(g, mass, radius, v_far, v_ex, dry):
    # The speed needed at the parking radius from the energy of the escape path; the speed change over the circular speed; the propellant
    # from integrating dm/dv = -m/v_ex backwards from the dry mass over the speed change.
    gm = g * mass
    v_c = math.sqrt(gm / radius)
    v_p = math.sqrt(v_far * v_far + 2.0 * gm / radius)
    dv = v_p - v_c
    sol = solve_ivp(lambda _v, y: (y[0] / v_ex,), (0.0, dv), (dry,), rtol=1e-13, atol=1e-12, method="DOP853")
    return float(sol.y[0, -1] - dry)


def _solve_torsion_period(g, big, small, arm, kappa, dist):
    # The stiffness of the four pulls as the second derivative of their potential energy with respect to the angle of the arm, by a
    # central difference; the period from the moment of inertia of the small spheres and the total stiffness.
    def energy(theta):
        total = 0.0
        for s in (1.0, -1.0):
            p = complex(s * arm * math.cos(theta), s * arm * math.sin(theta))
            for b in (complex(dist, 0.0), complex(-dist, 0.0)):
                total += -g * big * small / abs(b - p)
        return total

    h = 1e-3
    stiff = (energy(h) - 2.0 * energy(0.0) + energy(-h)) / (h * h)
    # Richardson step to remove the h^2 error of the central difference
    h2 = h / 2.0
    stiff2 = (energy(h2) - 2.0 * energy(0.0) + energy(-h2)) / (h2 * h2)
    stiff = (4.0 * stiff2 - stiff) / 3.0
    inertia = 2.0 * small * arm * arm
    return float(2.0 * math.pi * math.sqrt(inertia / (kappa + stiff)))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s611_speed_change_of_a_planned_plane_change_burn() -> Structure:
    return Structure(
        "S611", "Speed change of a planned burn that turns the plane of a circular orbit about a planet with the speed kept", "gravitation",
        "circular_orbit_speed_from_point_mass_pull_pure_plane_change_two_v_sine_half_angle_planned_turn_enlarged",
        (_gc(),
         _in("M", "mass", "kg", "mass of the planet", 5.972e24, (5.0e24, 7.0e24)),
         _in("r", "length", "km", "radius of the circular orbit, from the centre of the planet", 7000.0, (6800.0, 8000.0)),
         _in("di", "angle", "deg", "angle through which the planned burn turns the plane of the orbit, when today's session begins", 10.0, (5.0, 15.0)),
         _co("v", "speed", "m/s", "speed of the probe on the circular orbit", "sqrt(G*M/r)"),
         _co("dv", "speed", "m/s", "size of the velocity change of the burn", "2*v*sin(di/2)")),
        "dv",
        (Assumption("A-orbit", "The planet is spherically symmetric and pulls as a point mass at its centre, with no atmosphere; the probe's mass is negligible beside the planet's and every other pull is neglected; the orbit is circular, so v = sqrt(G M/r).", "modelling", ("G", "M", "r")),
         Assumption("A-burn", "The burn is short beside the period, at a point where the two planes cross, and turns the velocity through the angle of the turn with its size kept, so the change is 2 v sin(di/2).", "boundary_condition", ("di",))),
        _spec("A flight-dynamics team plans a burn for a probe that moves on a circular orbit of radius r = {r} km about the centre of a planet of mass M = {M} kg, a kilometre being a thousand metres. The planet is spherically symmetric, so it pulls as a point mass at its centre; it has no atmosphere and its surface lies below the orbit, the mass of the probe is negligible beside that of the planet, "
              "and the pull of every other body is neglected; take G = {G} N m²/kg². On the circular orbit the probe has the speed v at which the pull of the planet supplies the centripetal force. "
              "The burn is to turn the plane of the orbit through an angle Δi at a point where the old and the new planes cross, keeping the speed unchanged, so that the velocity turns through Δi with its size v kept; the burn is so short beside the period that the turn happens at a single point of the orbit. "
              "When today's session begins the plan calls for a turn of Δi = {di} degrees, and the burn has not started.",
              "What size of velocity change must the burn give the probe, counting the planned turn as it stands while the burn lasts?",
              "size of the velocity change of the burn", "m/s",
              "A separate probe B on another orbit needs {v} {u}, but it is unrelated to this probe.",
              "A reference probe B needs {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the burn.", "W", equivalent="km/s",
              formats={"G": ".4g", "M": ".4g", "r": ".4g", "di": ".3g"}),
        ("di", 1.3), _solve_plane_change, 4,
        "the circular speed found by bracketing the balance of the pull and the centripetal force, and the speed change as the length of the difference of two velocity vectors, instead of the closed 2 v sin(di/2)",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 5.972e24, "r": 7000.0, "di": 10.0},
                   {"G": 6.674e-11, "M": 5.972e24, "r": 7400.0, "di": 12.0},
                   {"G": 6.674e-11, "M": 6.42e24, "r": 7200.0, "di": 9.0},
                   {"G": 6.674e-11, "M": 5.972e24, "r": 6900.0, "di": 11.0}))


def s612_period_gain_of_a_pendulum_gravimeter_on_a_tower() -> Structure:
    return Structure(
        "S612", "Gain of the period of a pendulum gravimeter carried up a tower on a lift platform, in the inverse-square field of the Earth", "gravitation",
        "simple_pendulum_period_proportional_to_distance_from_centre_inverse_square_gain_linear_in_height_platform_raised",
        (_gc(),
         _in("M", "mass", "kg", "mass of the Earth", 5.972e24, (5.9e24, 6.0e24), provenance="assumed"),
         _in("Lp", "length", "m", "length of the pendulum from the pivot to the centre of the bob", 1.000, (0.5, 2.0)),
         _in("h", "length", "m", "height of the platform above the ground when today's session begins", 30.0, (10.0, 60.0)),
         _co("c", "time_per_length", "μs/m", "growth of the period of the pendulum per metre of distance from the centre of the Earth", "2*pi*sqrt(Lp/(G*M))"),
         _co("dT", "time", "μs", "amount by which the period on the platform exceeds the period at the ground", "c*h")),
        "dT",
        (Assumption("A-earth", "The Earth is spherically symmetric and does not rotate, so the acceleration at distance r from its centre is G M/r^2; the pull of the tower and of every other body is neglected; the ground is the surface of the Earth.", "modelling", ("G", "M")),
         Assumption("A-pendulum", "A simple pendulum of the stated length, swinging with a small amplitude in air whose drag and buoyancy are neglected, has the period 2 pi sqrt(L/g); the bob swings at the height of the platform.", "boundary_condition", ("Lp", "h"))),
        _spec("A pendulum gravimeter stands on a platform that a lift carries up the side of a tall steel tower. Its pendulum is a simple pendulum, a small heavy bob on a light string that does not stretch, of length L = {Lp} m from the pivot to the centre of the bob; it swings with a small amplitude, the drag and buoyancy of the air are neglected, and its period is two π times the square root of L over the gravitational acceleration where it swings. "
              "The Earth is taken as a spherically symmetric body that does not rotate, of mass M = {M} kg, so the gravitational acceleration at the distance r from its centre is G M / r², with G = {G} N m²/kg²; the pull of the tower and of every other body is neglected. "
              "The ground at the foot of the tower is the surface of the Earth, and the bob swings at the height of the platform above the ground. When today's session begins the platform stands h = {h} m above the ground, and the timing of the swings has not started.",
              "By how much is the period of the pendulum longer than it would be at the ground, counting the height of the platform as it stands while the timing lasts?",
              "amount by which the period exceeds its value at the ground", "μs",
              "A separate pendulum B on another tower gains {v} {u}, but it is unrelated to this pendulum.",
              "A reference pendulum B gains {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swings.", "W", equivalent="ms",
              formats={"G": ".4g", "M": ".4g", "Lp": ".4g", "h": ".3g"}),
        ("h", 1.3), _solve_tower_pendulum, 4,
        "the two periods 2 pi sqrt(L r^2/(G M)) evaluated at an arbitrary ground radius and at that radius plus the height, and their difference, instead of the closed 2 pi sqrt(L/(G M)) h",
        solver_rel_tol=1e-7,
        instances=({"G": 6.674e-11, "M": 5.972e24, "Lp": 1.000, "h": 30.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Lp": 0.800, "h": 40.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Lp": 1.200, "h": 25.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Lp": 1.000, "h": 45.0}))


def s613_spin_rate_of_a_centrifuge_for_the_surface_gravity_of_mars() -> Structure:
    return Structure(
        "S613", "Spin rate at which a laboratory centrifuge gives a sample the centripetal acceleration of the surface gravity of Mars", "gravitation",
        "surface_gravity_from_mass_and_radius_centripetal_match_spin_rate_in_revolutions_per_minute_holder_moved_out",
        (_gc(),
         _in("M", "mass", "kg", "mass of Mars", 6.417e23, (6.4e23, 6.45e23), provenance="assumed"),
         _in("Rm", "length", "km", "radius of Mars", 3390.0, (3380.0, 3400.0), provenance="assumed"),
         _in("r", "length", "cm", "distance of the sample holder from the axis when today's session begins", 150.0, (100.0, 200.0)),
         _co("gM", "acceleration", "m/s^2", "gravitational acceleration at the surface of Mars", "G*M/Rm**2"),
         _co("n", "angular_frequency", "rpm", "spin rate of the centrifuge", "sqrt(gM/r)")),
        "n",
        (Assumption("A-mars", "Mars is spherically symmetric, so the gravitational acceleration at its surface is G M/R^2; its rotation is ignored.", "modelling", ("G", "M", "Rm")),
         Assumption("A-arm", "The arm turns steadily about a vertical axis; the holder is small, so the sample moves on a circle of radius r; the centripetal acceleration is omega^2 r.", "boundary_condition", ("r",))),
        _spec("A test centrifuge in the laboratory has a horizontal arm that turns about a vertical axis at a steady rate. A small sample holder is clamped on the arm, and the sample in it moves on a circle whose radius is the distance r of the holder from the axis, so its centripetal acceleration is ω² r, where ω is the angular speed of the arm. "
              "The centrifuge is to turn at the steady rate at which this centripetal acceleration equals the gravitational acceleration at the surface of Mars, G M / R². Mars is taken as a spherically symmetric body of mass M = {M} kg and radius R = {Rm} km, its rotation is ignored, and G = {G} N m²/kg². "
              "A kilometre is a thousand metres, a centimetre a hundredth of a metre, and one revolution per minute is two π radians in sixty seconds. When today's session begins the holder is clamped r = {r} cm from the axis, and the centrifuge has not started.",
              "At what steady rate, in revolutions per minute, must the centrifuge turn, counting the distance of the holder as it stands while the spin lasts?",
              "spin rate of the centrifuge", "rpm",
              "A separate centrifuge B in another laboratory turns at {v} {u}, but it is unrelated to this centrifuge.",
              "A reference centrifuge B turns at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the spin.", "W", equivalent="rad/s",
              formats={"G": ".4g", "M": ".4g", "Rm": ".4g", "r": ".3g"}),
        ("r", 1.3), _solve_centrifuge, 4,
        "the angular speed found by bracketing omega^2 r = G M/R^2, instead of the closed square root",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 6.417e23, "Rm": 3390.0, "r": 150.0},
                   {"G": 6.674e-11, "M": 6.417e23, "Rm": 3390.0, "r": 120.0},
                   {"G": 6.674e-11, "M": 6.417e23, "Rm": 3390.0, "r": 175.0},
                   {"G": 6.674e-11, "M": 6.417e23, "Rm": 3390.0, "r": 135.0}))


def s614_rise_of_a_balance_reading_from_a_lead_sphere_on_a_jack() -> Structure:
    return Structure(
        "S614", "Rise of the reading of a beam balance whose hanging brass sphere is pulled down by a lead sphere on a jack beneath it", "gravitation",
        "mass_of_uniform_lead_sphere_from_density_newton_pull_between_spheres_balance_reading_pull_over_g_jack_lowered",
        (_gc(),
         _in("rho", "density", "g/cm^3", "density of the lead", 11.34, (11.3, 11.4), provenance="assumed"),
         _in("a", "length", "cm", "radius of the lead sphere", 20.0, (15.0, 25.0)),
         _in("m", "mass", "kg", "mass of the brass sphere", 2.00, (1.0, 3.0)),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration that the balance uses to show a pull as a mass, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("d", "length", "cm", "distance between the centres of the two spheres when today's session begins", 30.0, (25.0, 40.0)),
         _co("Mb", "mass", "kg", "mass of the lead sphere", "rho*4*pi*a**3/3"),
         _co("F", "force", "N", "pull of the lead sphere on the brass sphere", "G*Mb*m/d**2"),
         _co("dm", "mass", "μg", "rise of the reading of the balance", "F/g")),
        "dm",
        (Assumption("A-spheres", "Both spheres are uniform, so each pulls as a point mass at its centre; only the pull of the lead sphere on the brass sphere is counted.", "modelling", ("G", "rho", "a", "m")),
         Assumption("A-balance", "The brass sphere hangs at rest on its wire directly above the lead sphere; the balance shows the extra downward pull as a mass, the pull over g.", "boundary_condition", ("g", "d"))),
        _spec("In a laboratory, a brass sphere of mass m = {m} kg hangs at rest from one pan of a sensitive beam balance, on a fine wire that passes down through a hole in the floor into the room below. In that room a lead sphere of radius a = {a} cm rests on a jack directly beneath the brass sphere, its centre on the vertical line through the centre of the brass sphere; "
              "the lead has the density ρ = {rho} g/cm³, a gram per cubic centimetre being a thousand kilograms per cubic metre, and a centimetre is a hundredth of a metre. Both spheres are uniform, so each pulls as a point mass at its centre, and only the pull of the lead sphere on the brass sphere is counted, its pull on the wire and on the balance being neglected; take G = {G} N m²/kg². "
              "The balance shows the downward pull on its pan as a mass, the pull divided by g = {g} m/s². When today's session begins the jack holds the centre of the lead sphere d = {d} cm below the centre of the brass sphere, and the weighing has not started.",
              "By how much does the pull of the lead sphere raise the reading of the balance, counting the distance between the centres as it stands while the weighing lasts?",
              "rise of the reading of the balance", "μg",
              "A separate balance B in another laboratory rises by {v} {u}, but it is unrelated to this balance.",
              "A reference balance B rises by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the weighing.", "W", equivalent="mg",
              formats={"G": ".4g", "rho": ".4g", "a": ".3g", "m": ".3g", "g": ".3g", "d": ".3g"}),
        ("d", 1.3), _solve_jolly, 6,
        "the mass of the lead sphere by integrating its density over spherical shells and the pull as the derivative of the potential energy taken by a complex step, instead of the closed (4/3) pi rho a^3 and G M m/d^2",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "rho": 11.34, "a": 20.0, "m": 2.00, "g": 9.81, "d": 30.0},
                   {"G": 6.674e-11, "rho": 11.34, "a": 18.0, "m": 1.50, "g": 9.81, "d": 27.0},
                   {"G": 6.674e-11, "rho": 11.34, "a": 22.0, "m": 2.50, "g": 9.81, "d": 33.0},
                   {"G": 6.674e-11, "rho": 11.34, "a": 20.0, "m": 2.20, "g": 9.81, "d": 29.0}))


def s615_difference_of_gravity_at_the_two_sensors_of_a_gradiometer() -> Structure:
    return Structure(
        "S615", "Difference of the gravitational accelerations at the two sensors of a gravity gradiometer whose upper sensor is slid up its mast", "gravitation",
        "inverse_square_field_at_lower_sensor_fractional_fall_over_vertical_baseline_tidal_difference_sensor_raised",
        (_gc(),
         _in("M", "mass", "kg", "mass of the Earth", 5.972e24, (5.9e24, 6.0e24), provenance="assumed"),
         _in("Re", "length", "km", "distance of the lower sensor from the centre of the Earth", 6371.0, (6350.0, 6400.0)),
         _in("L", "length", "cm", "height of the upper sensor above the lower one when today's session begins", 80.0, (50.0, 150.0)),
         _co("g1", "acceleration", "m/s^2", "gravitational acceleration at the lower sensor", "G*M/Re**2"),
         _co("f", "ratio", "1", "fraction by which the acceleration at the upper sensor falls short of that at the lower one", "L*(2*Re + L)/(Re + L)**2"),
         _co("dg", "acceleration", "nm/s^2", "difference between the gravitational accelerations at the two sensors", "g1*f")),
        "dg",
        (Assumption("A-earth", "The Earth is spherically symmetric and does not rotate, so the acceleration at distance r from its centre is G M/r^2 towards the centre; the pull of the building, the Moon, the Sun and every other body is neglected.", "modelling", ("G", "M")),
         Assumption("A-mast", "The mast is vertical, the upper sensor directly above the lower one at the stated height; the gradiometer records the difference of the accelerations at the two sensors.", "boundary_condition", ("Re", "L"))),
        _spec("A gravity gradiometer in a basement laboratory has two acceleration sensors on a vertical mast, the upper one directly above the lower one, and it records the difference between the gravitational accelerations at the two sensors. "
              "The Earth is taken as a spherically symmetric body that does not rotate, of mass M = {M} kg, so the gravitational acceleration at the distance r from its centre is G M / r², directed to the centre, with G = {G} N m²/kg²; the pull of the building, of the Moon and the Sun and of every other body is neglected. "
              "The lower sensor sits at the distance R = {Re} km from the centre of the Earth, a kilometre being a thousand metres and a centimetre a hundredth of a metre. When today's session begins the upper sensor sits L = {L} cm above the lower one, and the recording has not started.",
              "What is the difference between the gravitational accelerations at the lower and the upper sensor, counting the height of the upper sensor as it stands while the recording lasts?",
              "difference between the gravitational accelerations at the two sensors", "nm/s^2",
              "A separate gradiometer B in another laboratory records {v} {u}, but it is unrelated to this gradiometer.",
              "A reference gradiometer B records {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the recording.", "W", equivalent="m/s^2",
              formats={"G": ".4g", "M": ".4g", "Re": ".4g", "L": ".3g"}),
        ("L", 1.3), _solve_gradiometer, 4,
        "the difference as the integral of the gradient 2 G M/r^3 along the baseline, instead of the closed difference of the two inverse squares",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 5.972e24, "Re": 6371.0, "L": 80.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Re": 6371.0, "L": 100.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Re": 6375.0, "L": 60.0},
                   {"G": 6.674e-11, "M": 5.972e24, "Re": 6368.0, "L": 120.0}))


def s616_far_speed_of_a_canister_from_a_spring_launcher_on_an_asteroid() -> Structure:
    return Structure(
        "S616", "Speed far from a small asteroid of a sample canister fired by a spring launcher on a lander anchored to its surface", "gravitation",
        "spring_elastic_energy_launch_speed_escape_speed_of_uniform_sphere_hyperbolic_excess_speed_spring_compressed_further",
        (_gc(),
         _in("M", "mass", "kg", "mass of the asteroid", 1.7e13, (1.4e13, 2.5e13)),
         _in("Ra", "length", "km", "radius of the asteroid", 2.00, (1.9, 2.3)),
         _in("k", "stiffness", "N/m", "stiffness of the spring of the launcher", 2000.0, (1800.0, 2600.0)),
         _in("m", "mass", "kg", "mass of the canister", 1.00, (0.9, 1.2)),
         _in("x", "length", "mm", "compression of the spring when today's session begins", 60.0, (55.0, 120.0)),
         _co("v0", "speed", "m/s", "speed of the canister as it leaves the launcher", "x*sqrt(k/m)"),
         _co("ve", "speed", "m/s", "escape speed from the surface of the asteroid", "sqrt(2*G*M/Ra)"),
         _co("vf", "speed", "m/s", "speed of the canister very far from the asteroid", "sqrt(v0**2 - ve**2)")),
        "vf",
        (Assumption("A-asteroid", "The asteroid is a uniform sphere that does not rotate and has no atmosphere; the lander is anchored so firmly and the asteroid is so heavy that neither moves when the launcher fires; every other pull is neglected.", "modelling", ("G", "M", "Ra")),
         Assumption("A-launcher", "The light spring obeys Hooke's law; all its elastic energy becomes kinetic energy of the canister, which leaves the surface at the distance R from the centre, pointing above the local horizontal; the stroke is so short that the pull during it is negligible.", "boundary_condition", ("k", "m", "x"))),
        _spec("A lander is anchored firmly to the surface of a small asteroid, which is taken as a uniform sphere of mass M = {M} kg and radius R = {Ra} km that does not rotate and has no atmosphere; the lander is anchored so firmly, and the asteroid is so heavy, that neither of them moves when the launcher fires, and the pull of every other body is neglected; take G = {G} N m²/kg², a kilometre being a thousand metres and a millimetre a thousandth of a metre. "
              "A spring launcher on the lander fires a sample canister of mass m = {m} kg away from the asteroid, pointing above the local horizontal. Its light spring, of stiffness k = {k} N/m, obeys Hooke's law and is latched with a compression; on release all the elastic energy of the spring becomes kinetic energy of the canister, "
              "and the stroke is so short that the canister leaves the surface, at the distance R from the centre, with the pull of the asteroid during the stroke negligible. When today's session begins the spring is latched with a compression of x = {x} mm, and the canister has not been launched.",
              "What speed does the canister have when it is very far from the asteroid, counting the compression as it stands while the launch lasts?",
              "speed of the canister very far from the asteroid", "m/s",
              "A separate canister B from another lander leaves at {v} {u}, but it is unrelated to this canister.",
              "A reference canister B leaves at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the launch.", "W", equivalent="cm/s",
              formats={"G": ".4g", "M": ".3g", "Ra": ".3g", "k": ".4g", "m": ".3g", "x": ".3g"}),
        ("x", 1.3), _solve_canister, 6,
        "the elastic energy integrated over the stroke and the work of gravity integrated from the surface to infinity, instead of the closed launch and escape speeds",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 1.7e13, "Ra": 2.00, "k": 2000.0, "m": 1.00, "x": 60.0},
                   {"G": 6.674e-11, "M": 1.5e13, "Ra": 1.90, "k": 2000.0, "m": 1.20, "x": 65.0},
                   {"G": 6.674e-11, "M": 2.0e13, "Ra": 2.20, "k": 2500.0, "m": 1.00, "x": 58.0},
                   {"G": 6.674e-11, "M": 1.7e13, "Ra": 2.00, "k": 1800.0, "m": 0.90, "x": 70.0}))


def s617_torsion_balance_deflection_from_its_free_period() -> Structure:
    return Structure(
        "S617", "Deflection of a torsion balance whose twist constant follows from its free period, with the pull of each large sphere on both small spheres counted", "gravitation",
        "torsion_balance_twist_constant_from_free_period_near_and_far_sphere_torques_small_mass_drops_out_spheres_slid_out",
        (_gc(),
         _in("M", "mass", "kg", "mass of each large lead sphere", 1.50, (1.0, 2.0)),
         _in("L", "length", "cm", "distance between the centres of the two small spheres", 10.0, (8.0, 15.0)),
         _in("T", "time", "s", "period of the free swing of the arm with the large spheres far away", 540.0, (400.0, 700.0)),
         _in("d", "length", "mm", "distance from the centre of each large sphere to the centre of its nearer small sphere when today's session begins", 46.5, (40.0, 80.0)),
         _co("w2", "angular_frequency_squared", "1/s^2", "square of the angular frequency of the free swing", "4*pi**2/T**2"),
         _co("a1", "acceleration", "m/s^2", "pull per unit mass of a large sphere on its nearer small sphere, square to the arm", "G*M/d**2"),
         _co("a2", "acceleration", "m/s^2", "part square to the arm of the pull per unit mass of a large sphere on its farther small sphere, against the turn", "G*M*d/(d**2 + L**2)**(3/2)"),
         _co("th", "angle", "mrad", "angle through which the arm turns", "2*(a1 - a2)/(w2*L)")),
        "th",
        (Assumption("A-balance", "The arm is light and the moment of inertia is that of the two small spheres as points at L/2; the fibre's torque is proportional to its twist and is zero with the large spheres far away; the air exerts no torque; so kappa = 4 pi^2 I/T^2.", "modelling", ("L", "T")),
         Assumption("A-pulls", "All spheres are uniform and pull as point masses; each large sphere pulls both small spheres, the arm and fibre being light; the arm has come to rest and its turn is small enough that the spheres keep their positions.", "boundary_condition", ("G", "M", "d"))),
        _spec("A torsion balance has a light horizontal arm that hangs at its middle from a vertical fibre, with a small lead sphere fixed at each end; the centres of the two small spheres are L = {L} cm apart, with the fibre halfway between them. With the large spheres far away the arm swings freely about the fibre with the period T = {T} s; "
              "the torque of the fibre is proportional to its twist and is zero where the arm then rests, the air exerts no torque, and the moment of inertia is that of the two small spheres alone, each a point at the distance L / two from the fibre. "
              "Two large lead spheres, each of mass M = {M} kg, sit on slides on opposite sides of the arm: the centre of each lies on the horizontal line that passes through the centre of one small sphere at right angles to the arm, at the distance d from it, and both large spheres turn the arm the same way. "
              "All the spheres are uniform, so each pulls as a point mass at its centre; the pull of each large sphere on both small spheres is counted, the arm and the fibre being light; the arm has come to rest, and its turn is so small that the spheres keep the positions just described. Take G = {G} N m²/kg². "
              "When today's session begins each large sphere sits d = {d} mm from the centre of its nearer small sphere, and the reading of the deflection has not started.",
              "Through what angle has the arm turned from where it rests with the large spheres far away, counting the distance of the large spheres as it stands while the reading lasts?",
              "angle through which the arm has turned", "mrad",
              "A separate arm B in another balance turns through {v} {u}, but it is unrelated to this arm.",
              "A reference arm B turns through {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="rad",
              formats={"G": ".4g", "M": ".3g", "L": ".3g", "T": ".3g", "d": ".3g"}),
        ("d", 1.3), _solve_cavendish_period, 5,
        "the torques of the four pulls summed as vector moments for a trial small-sphere mass, the twist constant from the free period with the same trial mass and the deflection by bracketing the torque balance, instead of the closed 2 (a1 - a2)/(omega^2 L)",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 1.50, "L": 10.0, "T": 540.0, "d": 46.5},
                   {"G": 6.674e-11, "M": 1.20, "L": 10.0, "T": 600.0, "d": 44.0},
                   {"G": 6.674e-11, "M": 1.80, "L": 12.0, "T": 480.0, "d": 50.0},
                   {"G": 6.674e-11, "M": 1.50, "L": 9.0, "T": 520.0, "d": 47.0}))


def s618_period_after_a_planned_burn_pointed_away_from_the_direction_of_flight() -> Structure:
    return Structure(
        "S618", "Period of the orbit of a probe about a moon after a planned burn pointed at an angle to its direction of flight", "gravitation",
        "circular_speed_burn_vector_law_of_cosines_vis_viva_semi_major_axis_keplers_third_law_burn_pointing_swung",
        (_gc(),
         _in("M", "mass", "kg", "mass of the moon", 7.35e22, (7.0e22, 8.0e22)),
         _in("r", "length", "km", "radius of the circular orbit, from the centre of the moon", 2000.0, (1900.0, 2200.0)),
         _in("dv", "speed", "m/s", "size of the velocity change of the planned burn", 200.0, (150.0, 250.0)),
         _in("phi", "angle", "deg", "angle of the planned burn from the direction of flight when today's session begins", 30.0, (15.0, 70.0)),
         _co("v", "speed", "m/s", "speed on the circular orbit", "sqrt(G*M/r)"),
         _co("v2", "speed", "m/s", "speed just after the burn", "sqrt(v**2 + dv**2 + 2*v*dv*cos(phi))"),
         _co("a", "length", "km", "semi-major axis of the orbit after the burn", "1/(2/r - v2**2/(G*M))"),
         _co("P", "time", "min", "period of the orbit after the burn", "2*pi*sqrt(a**3/(G*M))")),
        "P",
        (Assumption("A-moon", "The moon is spherically symmetric and pulls as a point mass, with no atmosphere; the probe's mass is negligible and every other pull is neglected; the new orbit is an ellipse that clears the surface.", "modelling", ("G", "M")),
         Assumption("A-burn", "The burn is short beside the period and adds a velocity change of the stated size in the plane of the orbit at the stated angle from the direction of flight, tilted outward.", "boundary_condition", ("r", "dv", "phi"))),
        _spec("A flight-dynamics team plans a burn for a probe that moves on a circular orbit of radius r = {r} km about the centre of a moon of mass M = {M} kg, a kilometre being a thousand metres. The moon is spherically symmetric, so it pulls as a point mass at its centre, and it has no atmosphere; the mass of the probe is negligible beside that of the moon, "
              "and the pull of every other body is neglected; take G = {G} N m²/kg². On the circular orbit the probe has the speed v at which the pull of the moon supplies the centripetal force. "
              "The burn is to add to the velocity of the probe a change of fixed size Δv = {dv} m/s, in the plane of the orbit, pointed at the angle φ from the direction of flight and tilted outward, away from the moon; the burn is so short beside the period that the velocity changes at a single point of the orbit. "
              "After the burn the probe moves on an ellipse that clears the surface of the moon, and its period follows from Kepler's third law, T = two π times the square root of (a³ / (G M)), where the semi-major axis a follows from the speed v' just after the burn by the energy relation v'² = G M (two / r − one / a). "
              "When today's session begins the plan points the burn at φ = {phi} degrees from the direction of flight, and the burn has not started.",
              "What is the period of the orbit after the burn, counting the planned pointing as it stands while the burn lasts?",
              "period of the orbit after the burn", "min",
              "A separate probe B about another moon has a period of {v} {u}, but it is unrelated to this probe.",
              "A reference probe B has a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the orbit.", "W", equivalent="h",
              formats={"G": ".4g", "M": ".3g", "r": ".4g", "dv": ".3g", "phi": ".3g"}),
        ("phi", 1.6), _solve_burn_period, 5,
        "the orbit after the burn integrated numerically in the plane until the probe crosses the line of the burn point again in the same sense, instead of the vis-viva semi-major axis and Kepler's third law",
        solver_rel_tol=1e-8,
        instances=({"G": 6.674e-11, "M": 7.35e22, "r": 2000.0, "dv": 200.0, "phi": 30.0},
                   {"G": 6.674e-11, "M": 7.35e22, "r": 2100.0, "dv": 180.0, "phi": 25.0},
                   {"G": 6.674e-11, "M": 7.35e22, "r": 1950.0, "dv": 220.0, "phi": 35.0},
                   {"G": 6.674e-11, "M": 7.35e22, "r": 2050.0, "dv": 160.0, "phi": 20.0}))


def s619_propellant_for_an_escape_burn_from_a_parking_orbit() -> Structure:
    return Structure(
        "S619", "Propellant that a probe must carry for one burn that sends it from a circular parking orbit onto an escape path with a set speed far from the planet", "gravitation",
        "parking_orbit_circular_speed_hyperbolic_periapsis_speed_from_excess_speed_tsiolkovsky_propellant_payload_bolted_on",
        (_gc(),
         _in("M", "mass", "kg", "mass of the planet", 5.972e24, (5.0e24, 7.0e24)),
         _in("r", "length", "km", "radius of the parking orbit, from the centre of the planet", 6700.0, (6600.0, 7000.0)),
         _in("vf", "speed", "km/s", "speed far from the planet that the plan calls for", 3.00, (2.0, 4.0)),
         _in("ve", "speed", "km/s", "exhaust speed of the engine relative to the probe", 3.20, (3.0, 3.5), provenance="assumed"),
         _in("md", "mass", "kg", "dry mass of the probe, its tanks empty, when today's session begins", 850.0, (600.0, 1200.0)),
         _co("vc", "speed", "m/s", "speed on the parking orbit", "sqrt(G*M/r)"),
         _co("vp", "speed", "m/s", "speed needed at the parking radius on the escape path", "sqrt(vf**2 + 2*G*M/r)"),
         _co("dv", "speed", "m/s", "speed change of the burn", "vp - vc"),
         _co("mp", "mass", "kg", "mass of propellant that the burn uses", "md*(exp(dv/ve) - 1)")),
        "mp",
        (Assumption("A-planet", "The planet is spherically symmetric and pulls as a point mass, with no atmosphere; every other pull is neglected; the parking orbit is circular.", "modelling", ("G", "M", "r")),
         Assumption("A-burn", "One short burn along the direction of flight gives the speed change at a single point; the exhaust speed is constant and the burn uses all the propellant loaded, so the mass after it is the dry mass; the rocket equation holds.", "boundary_condition", ("ve", "md", "vf"))),
        _spec("A probe stands in the integration hall, to be launched later into a circular parking orbit of radius r = {r} km about the centre of a planet of mass M = {M} kg, a kilometre being a thousand metres. The planet is spherically symmetric, so it pulls as a point mass at its centre, and it has no atmosphere; the pull of every other body is neglected; take G = {G} N m²/kg². "
              "From the parking orbit, where the pull of the planet supplies the centripetal force, one short burn of the engine along the direction of flight is to put the probe on an escape path on which its speed very far from the planet is v∞ = {vf} km/s; the burn is so short beside the period that the speed changes at a single point. "
              "The exhaust leaves the engine at the constant speed u = {ve} km/s relative to the probe, and the burn uses all the propellant loaded, so the mass of the probe after the burn is its dry mass, and the rocket equation gives the propellant as the dry mass times (exp(Δv / u) − one), where Δv is the speed change of the burn. "
              "When today's session begins the dry mass of the probe, with its tanks empty, is {md} kg, and the probe has not been fuelled.",
              "What mass of propellant must be loaded for the burn, counting the dry mass as it stands while the burn lasts?",
              "mass of propellant that the burn uses", "kg",
              "A separate probe B for another mission needs {v} {u}, but it is unrelated to this probe.",
              "A reference probe B needs {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the burn.", "W", equivalent="g",
              formats={"G": ".4g", "M": ".4g", "r": ".4g", "vf": ".3g", "ve": ".3g", "md": ".3g"}),
        ("md", 1.3), _solve_escape_propellant, 6,
        "the propellant from integrating dm/dv = -m/u backwards over the speed change from the dry mass, instead of the closed rocket equation",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 5.972e24, "r": 6700.0, "vf": 3.00, "ve": 3.20, "md": 850.0},
                   {"G": 6.674e-11, "M": 5.972e24, "r": 6800.0, "vf": 2.50, "ve": 3.20, "md": 900.0},
                   {"G": 6.674e-11, "M": 5.972e24, "r": 6650.0, "vf": 3.50, "ve": 3.40, "md": 700.0},
                   {"G": 6.674e-11, "M": 6.42e24, "r": 6900.0, "vf": 3.00, "ve": 3.10, "md": 1000.0}))


def s620_period_of_a_torsion_pendulum_between_two_lead_spheres() -> Structure:
    return Structure(
        "S620", "Period of a torsion pendulum stiffened by the pull of two lead spheres on the line of its arm", "gravitation",
        "torsion_pendulum_moment_of_inertia_gravity_gradient_stiffness_of_four_pulls_on_axis_period_spheres_slid_out",
        (_gc(),
         _in("M", "mass", "kg", "mass of each large lead sphere", 3.00, (2.0, 4.0)),
         _in("m", "mass", "g", "mass of each small lead sphere", 15.0, (10.0, 25.0)),
         _in("l", "length", "cm", "distance of the centre of each small sphere from the fibre", 5.00, (4.0, 7.0)),
         _in("kap", "torque", "N*m", "twist constant of the fibre, the torque per radian of twist", 3.0e-10, (2.0e-10, 5.0e-10)),
         _in("D", "length", "cm", "distance of the centre of each large sphere from the fibre when today's session begins", 10.5, (9.5, 14.0)),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the two small spheres about the fibre", "2*m*l**2"),
         _co("kgr", "torque", "N*m", "stiffness that the four pulls add, the restoring torque per radian", "2*G*M*m*D*l*(1/(D - l)**3 - 1/(D + l)**3)"),
         _co("kt", "torque", "N*m", "total restoring torque per radian", "kap + kgr"),
         _co("P", "time", "min", "period of the small swings of the arm", "2*pi*sqrt(I/kt)")),
        "P",
        (Assumption("A-pendulum", "The arm and fibre are light; the moment of inertia is that of the small spheres as points; the fibre is untwisted with the arm on the line of the large spheres; the swings are small and the air exerts no torque.", "modelling", ("m", "l", "kap")),
         Assumption("A-pulls", "All spheres are uniform and pull as point masses; the pulls of both large spheres on both small spheres are counted; the large spheres stay fixed.", "boundary_condition", ("G", "M", "D"))),
        _spec("A torsion pendulum has a light horizontal arm that hangs at its middle from a vertical fibre, with a small lead sphere of mass m = {m} g fixed at each end, its centre l = {l} cm from the fibre. The fibre is light, its torque is proportional to its twist, and its twist constant is κ = {kap} N m per radian. "
              "Two large lead spheres, each of mass M = {M} kg, sit on slides on the horizontal line through the fibre, one on each side and each at the distance D from the fibre, and stay fixed; the fibre is untwisted when the arm lies along that line, which is where the arm rests. "
              "All the spheres are uniform, so each pulls as a point mass at its centre; the pulls of both large spheres on both small spheres are counted, the arm and the fibre being light, and the moment of inertia is that of the small spheres alone. The arm swings about the fibre with a small amplitude about its rest position, and the air exerts no torque. "
              "Take G = {G} N m²/kg², a gram being a thousandth of a kilogram and a centimetre a hundredth of a metre. When today's session begins each large sphere sits D = {D} cm from the fibre, and the timing of the swings has not started.",
              "What is the period of the small swings of the arm, counting the distance of the large spheres as it stands while the timing lasts?",
              "period of the small swings of the arm", "min",
              "A separate pendulum B in another laboratory swings with {v} {u}, but it is unrelated to this pendulum.",
              "A reference pendulum B swings with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swings.", "W", equivalent="s",
              formats={"G": ".4g", "M": ".3g", "m": ".3g", "l": ".3g", "kap": ".3g", "D": ".3g"}),
        ("D", 1.2), _solve_torsion_period, 6,
        "the stiffness of the four pulls as the numerical second derivative of their potential energy with respect to the angle of the arm, instead of the closed derivative",
        solver_rel_tol=1e-7,
        instances=({"G": 6.674e-11, "M": 3.00, "m": 15.0, "l": 5.00, "kap": 3.0e-10, "D": 10.5},
                   {"G": 6.674e-11, "M": 2.50, "m": 15.0, "l": 5.00, "kap": 2.5e-10, "D": 11.0},
                   {"G": 6.674e-11, "M": 3.00, "m": 20.0, "l": 6.00, "kap": 4.0e-10, "D": 12.0},
                   {"G": 6.674e-11, "M": 3.00, "m": 12.0, "l": 4.50, "kap": 3.0e-10, "D": 10.0}))


ALL = (s611_speed_change_of_a_planned_plane_change_burn, s612_period_gain_of_a_pendulum_gravimeter_on_a_tower, s613_spin_rate_of_a_centrifuge_for_the_surface_gravity_of_mars,
       s614_rise_of_a_balance_reading_from_a_lead_sphere_on_a_jack, s615_difference_of_gravity_at_the_two_sensors_of_a_gradiometer, s616_far_speed_of_a_canister_from_a_spring_launcher_on_an_asteroid,
       s617_torsion_balance_deflection_from_its_free_period, s618_period_after_a_planned_burn_pointed_away_from_the_direction_of_flight, s619_propellant_for_an_escape_burn_from_a_parking_orbit,
       s620_period_of_a_torsion_pendulum_between_two_lead_spheres)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S611": "introductory", "S612": "introductory", "S613": "introductory", "S614": "intermediate", "S615": "intermediate",
    "S616": "intermediate", "S617": "upper-university", "S618": "upper-university", "S619": "upper-university", "S620": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S611": _plan(
        "S611",
        "On the circular orbit the pull supplies the centripetal force, giving v; a pure turn of the plane rotates the velocity through the angle with its size kept, so the change is the base of an isosceles triangle. Find v, then the speed change.",
        {"v": ("Circular speed, v = sqrt(G M / r)", "G M m / r^2 = m v^2 / r for a point-mass planet."),
         "dv": ("Speed change, dv = 2 v sin(di / 2)", "The difference of two vectors of length v at the angle di.")},
        "A turn of ten degrees costs about a sixth of the orbital speed."),
    "S612": _plan(
        "S612",
        "The period of a simple pendulum at the distance r from the centre is 2 pi sqrt(L/g) with g = G M/r^2, which is 2 pi sqrt(L/(G M)) times r; the period therefore grows in proportion to r, and the gain over the height h is that slope times h. Find the slope, then the gain.",
        {"c": ("Growth of the period per metre, c = 2 pi sqrt(L / (G M))", "T = 2 pi sqrt(L r^2 / (G M)) is proportional to r."),
         "dT": ("Gain of the period, dT = c h", "The platform is h farther from the centre than the ground.")},
        "The gain is the period times h over the radius of the Earth, a few microseconds for a few tens of metres; the radius itself drops out."),
    "S613": _plan(
        "S613",
        "The surface gravity of Mars follows from its mass and radius; the arm must give the sample omega^2 r equal to it. Find the surface gravity, then the rate.",
        {"gM": ("Surface gravity of Mars, g = G M / R^2", "A spherically symmetric body pulls as a point mass at its centre."),
         "n": ("Rate, omega = sqrt(g / r)", "omega^2 r = g; the rate in revolutions per minute is omega times sixty over two pi.")},
        "About fifteen revolutions per minute on an arm of a metre and a half."),
    "S614": _plan(
        "S614",
        "The mass of the uniform lead sphere follows from its density and radius; it pulls the brass sphere as a point mass by Newton's law; the balance shows that pull divided by g. Find the mass, the pull, then the rise of the reading.",
        {"Mb": ("Mass of the lead sphere, M = (4/3) pi rho a^3", "A uniform sphere of the stated radius and density."),
         "F": ("Pull of the lead sphere on the brass sphere, F = G M m / d^2", "Newton's law of gravitation; uniform spheres pull as point masses at their centres."),
         "dm": ("Rise of the reading, F / g", "The balance shows the extra downward pull as a mass.")},
        "A few tens of micrograms: the reason such experiments need very sensitive balances."),
    "S615": _plan(
        "S615",
        "The acceleration at the lower sensor is G M/R^2; at the upper sensor it is smaller by the factor R^2/(R + L)^2, so the difference is the lower value times L (2 R + L)/(R + L)^2. Find the lower value, the fraction, then the difference.",
        {"g1": ("Acceleration at the lower sensor, g1 = G M / R^2", "A spherically symmetric earth pulls as a point mass."),
         "f": ("Fraction, f = L (2 R + L) / (R + L)^2", "One minus R^2/(R + L)^2, written without a subtraction of nearly equal numbers."),
         "dg": ("Difference of the accelerations at the two sensors, dg = g1 f", "The acceleration at the upper sensor is g1 (1 - f), so the difference is g1 f.")},
        "Close to the free-air gradient 2 g / R, about 3.1 micrometres per second squared per metre, times the baseline."),
    "S616": _plan(
        "S616",
        "The spring energy becomes the kinetic energy of the canister; the energy per unit mass needed to escape from the surface is G M/R; whatever is left over is the kinetic energy far away. Find the launch speed, the escape speed, then the far speed.",
        {"v0": ("Launch speed, v0 = x sqrt(k / m)", "(1/2) k x^2 = (1/2) m v0^2."),
         "ve": ("Escape speed, ve = sqrt(2 G M / R)", "The kinetic energy that just reaches infinity with no speed left."),
         "vf": ("Far speed, vf = sqrt(v0^2 - ve^2)", "Energy conservation between the surface and infinity; the path points above the horizontal and never returns.")},
        "The launch speed is more than twice the escape speed, so the canister escapes with a speed of a few metres per second."),
    "S617": _plan(
        "S617",
        "The free period gives the twist constant kappa = 4 pi^2 I/T^2 with I = m L^2/2; each large sphere pulls its nearer small sphere square to the arm and its farther small sphere partly back; the deflection is the net torque over kappa, in which the small mass m cancels. Find omega^2, the two pulls per unit mass, then the angle.",
        {"w2": ("Square of the free angular frequency, omega^2 = 4 pi^2 / T^2", "kappa = I omega^2 with I = m L^2 / 2."),
         "a1": ("Near pull per unit mass, a1 = G M / d^2", "Square to the arm at the small sphere."),
         "a2": ("Far pull per unit mass, square to the arm, a2 = G M d / (d^2 + L^2)^(3/2)", "The farther large sphere is at the distance sqrt(d^2 + L^2); its pull has the part d over that distance square to the arm, against the turn."),
         "th": ("Deflection, theta = 2 (a1 - a2) / (omega^2 L)", "Net torque m L (a1 - a2) over kappa = m L^2 omega^2 / 2.")},
        "The far spheres cut the torque by several per cent, the classical correction of the Cavendish experiment."),
    "S618": _plan(
        "S618",
        "The circular speed follows from the pull; the burn adds a vector of fixed size at the angle phi, so the new speed follows from the law of cosines; the energy relation gives the semi-major axis and Kepler's third law the period. Find v, v', a, then T.",
        {"v": ("Circular speed, v = sqrt(G M / r)", "The pull supplies the centripetal force."),
         "v2": ("Speed after the burn, v' = sqrt(v^2 + dv^2 + 2 v dv cos(phi))", "The law of cosines for the sum of two velocity vectors."),
         "a": ("Semi-major axis, 1/a = 2/r - v'^2/(G M)", "The vis-viva energy relation at the burn point."),
         "P": ("Period of the new orbit, T = 2 pi sqrt(a^3 / (G M))", "Kepler's third law for an ellipse of semi-major axis a about a point mass.")},
        "Turning the burn away from the direction of flight puts less of it into the speed, so the orbit grows less and the period is shorter."),
    "S619": _plan(
        "S619",
        "The parking orbit gives the circular speed; energy conservation on the escape path gives the speed needed at the parking radius for the stated speed far away; the burn supplies the difference, and the rocket equation turns it into propellant. Find vc, vp, dv, then the propellant.",
        {"vc": ("Circular speed, vc = sqrt(G M / r)", "The pull supplies the centripetal force."),
         "vp": ("Speed needed, vp = sqrt(v_inf^2 + 2 G M / r)", "Energy: (1/2) vp^2 - G M / r = (1/2) v_inf^2."),
         "dv": ("Speed change, dv = vp - vc", "A short burn along the direction of flight."),
         "mp": ("Propellant, mp = m_dry (exp(dv / u) - 1)", "The rocket equation with the dry mass after the burn.")},
        "The propellant is about twice the dry mass; any extra dry mass needs propellant in the same proportion."),
    "S620": _plan(
        "S620",
        "The small spheres give the moment of inertia; turning the arm by a small angle brings each small sphere closer to one large sphere and farther from the other, and the second derivative of the potential energy of the four pulls adds a restoring stiffness to the fibre's; the period follows from the total stiffness. Find I, the added stiffness, the total, then the period.",
        {"I": ("Moment of inertia, I = 2 m l^2", "Two point masses at the distance l from the fibre; the arm is light."),
         "kgr": ("Added stiffness, k_g = 2 G M m D l (1/(D - l)^3 - 1/(D + l)^3)", "The second derivative at the rest position of -G M m/s summed over the near and the far pairs, s^2 = D^2 + l^2 -/+ 2 D l cos(theta)."),
         "kt": ("Total stiffness, k = kappa + k_g", "The fibre and the pulls act together."),
         "P": ("Period, T = 2 pi sqrt(I / k)", "Small swings of a torsion pendulum.")},
        "With the spheres close the pulls add more than half of the stiffness of the fibre; moving them out weakens the effect roughly as the cube of the gap."),
}
