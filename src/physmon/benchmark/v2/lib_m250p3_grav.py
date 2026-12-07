"""M250 phase 3, grav batch: ten new DECOY-v2 structures S371 to S380 (a Cavendish torsion balance, the tension in a gravity-gradient
tether, the impact energy of a probe dropped onto an airless moon, a gravimeter lowered from a hovering platform towards an asteroid, a
spring balance at the equator of a spinning planet, the release speed at the top of a space-elevator cable, the angular momentum of a
satellite, the pull of a straight truss on a probe beyond its end, a lunar mass driver, a cable hanging from a hovering platform), with
gold solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_thermostat.py`: a typed graph of input and
computed nodes, an independently coded numeric solver (an ODE for the fall of the probe and the run along the rail, quadrature of the
twist of the fibre, of the pull of the truss and of the weight of the cable, an integral of the field gradient, bracketing root finders for
the circular-orbit condition, an exact rigid-body force balance for the tether), four numeric instantiations and a relevant edit that
moves the answer. Every stated physical constant is an input node with provenance "assumed". Every answer-deciding condition (the
inverse-square law, point masses or uniform spheres, circular orbit, no atmosphere, the pull of other bodies ignored, non-relativistic
motion) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p3_grav.py`. No numeral appears in a
context except as an input node.

Gravitation is the domain of every structure here, and the batch avoids the programs of S37, S251, S252, S280 and S281 (a low-orbit
period, the height of a vertical launch, the work of raising an orbit, the Hohmann transfer and the escape speed from the density).

Units that `dimensions.py` does not list (the gravitational constant, the shear modulus in GPa, the milliradian, mass per metre and
nanometres per second squared) are registered below, once, before any node is built; nothing else in the module touches that table.

Level: S373, S375, S379, S380 introductory; S371, S372, S374, S376, S377, S378 upper-university. Relations (computed nodes): S371 4,
S372 3, S373 3, S374 4, S375 3, S376 5, S377 3, S378 3, S379 3, S380 3.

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
    length, mass, time = dm.dim(L=1), dm.dim(M=1), dm.dim(T=1)
    extra = (
        ("N*m^2/kg^2", dm.dim(M=-1, L=3, T=-2), 1.0),
        ("GPa", mass / (length * time ** 2), 1e9),
        ("mrad", dm.DIMLESS, 1e-3),
        ("kg/m", mass / length, 1.0),
        ("nm/s^2", length / time ** 2, 1e-9),
    )
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _gc() -> object:
    return _in("G", "gravitational_constant", "N*m^2/kg^2", "gravitational constant, a stated constant", 6.674e-11, (6.6e-11, 6.8e-11),
               provenance="assumed")


A_PLANET = "The planet is a uniform sphere whose pull follows the inverse-square law outside it, with the stated surface value of the gravitational acceleration and the stated radius."

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------


def _solve_cavendish_angle(g, big, small, d, ell, length, rf, gs):
    # The twist of the fibre as the integral along its length of the torque over the shear modulus times the polar moment of area
    # (J = pi r^4 / 2), with the torque from the pull of each large sphere on its nearer small sphere acting at the arm ell.
    torque = 2.0 * (g * big * small / (d * d)) * ell
    polar = math.pi * rf ** 4 / 2.0
    twist, _ = quad(lambda z: torque / (gs * polar), 0.0, length, epsabs=0.0, epsrel=1e-13)
    return float(twist)


def _solve_tether_tension(g0, planet, h, m, length):
    # The exact force balance of two equal masses on a rigid radial rod rotating about the planet: the rate of turning follows from the
    # radial forces on the pair adding to zero, then the tension is the net outward force on the outer mass, instead of the first-order
    # gradient formula.
    gm = g0 * planet * planet
    r, half = planet + h, 0.5 * length
    w2 = gm / (2.0 * r) * (1.0 / (r + half) ** 2 + 1.0 / (r - half) ** 2)
    return float(m * (w2 * (r + half) - gm / (r + half) ** 2))


def _solve_drop_energy(g0, moon, h, m):
    # The fall as an ODE for the radius and the speed under the inverse-square pull, stopped by an event at the surface.
    gm = g0 * moon * moon

    def rhs(t, y):
        return [y[1], -gm / (y[0] * y[0])]

    def ground(t, y):
        return y[0] - moon

    ground.terminal = True
    ground.direction = -1
    sol = solve_ivp(rhs, (0.0, 1.0e6), [moon + h, 0.0], events=ground, method="DOP853", rtol=1e-12, atol=1e-9)
    speed = float(sol.y_events[0][0][1])
    return float(0.5 * m * speed * speed)


def _solve_lowered_gravimeter(g, mass, gp, length):
    # The distance of the platform from the field there (r0 = sqrt(G M / gp)), then the field at the platform plus the integral of the field
    # gradient 2 G M / s^3 over the distance from the gravimeter up to the platform.
    r0 = math.sqrt(g * mass / gp)
    r = r0 - length
    gradient, _ = quad(lambda s: 2.0 * g * mass / s ** 3, r, r0, epsabs=0.0, epsrel=1e-13)
    return float(gp + gradient)


def _solve_equator_balance(g0, radius, period, m):
    # The sample moves on a circle of the radius of the planet at the speed of the surface; the net force towards the axis is the mass times
    # the speed squared over the radius, and the balance reads the pull of the planet less that net force.
    speed = 2.0 * math.pi * radius / period
    return float(m * g0 - m * speed * speed / radius)


def _solve_elevator_release(g0, radius, period, length):
    # The speed of the top of the cable from the circumference of its circle over the period; the circular-orbit speed from a bracketing
    # root finder on the balance of the pull and the centripetal force at that radius.
    r = radius + length
    top = 2.0 * math.pi * r / period
    circular = brentq(lambda v: g0 * radius * radius / (r * r) - v * v / r, 1.0, 1.0e7, xtol=1e-12, rtol=1e-15)
    return float(top - circular)


def _solve_orbit_angular_momentum(g, mass, r, m):
    # The speed of the circular orbit from a bracketing root finder on the balance of the pull and the centripetal force, then m v r.
    speed = brentq(lambda v: g * mass / (r * r) - v * v / r, 1.0, 1.0e7, xtol=1e-12, rtol=1e-15)
    return float(m * speed * r)


def _solve_truss_pull(g, lam, length, x):
    # The pull of a line of mass as the integral of the pull of each element, G lam dz / (x + z)^2 over the length of the truss.
    value, _ = quad(lambda z: g * lam / (x + z) ** 2, 0.0, length, epsabs=0.0, epsrel=1e-13)
    return float(value)


def _solve_mass_driver_time(g0, moon, s):
    # The escape speed as the root of the energy condition v^2/2 = g0 R (zero total energy at the surface), then the run along the rail
    # as an ODE under the constant acceleration that reaches that speed at the end of the rail, stopped by an event at the length s.
    vesc = brentq(lambda v: 0.5 * v * v - g0 * moon, 1.0, 1.0e7, xtol=1e-12, rtol=1e-15)
    acc = vesc * vesc / (2.0 * s)

    def rhs(t, y):
        return [y[1], acc]

    def end(t, y):
        return y[0] - s

    end.terminal = True
    sol = solve_ivp(rhs, (0.0, 1.0e6), [0.0, 0.0], events=end, method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.t_events[0][0])


def _solve_hanging_cable_tension(g0, planet, h, length, lam):
    # The weight of the cable as the integral of the weight of each element, lam g(r) dr with g(r) = g0 R^2 / r^2, from the lower end to the top.
    top = planet + h
    # the radius in units of the radius of the planet keeps the integrand of order one
    value, _ = quad(lambda u: 1.0 / (u * u), (top - length) / planet, top / planet, epsabs=0.0, epsrel=1e-11)
    return float(lam * g0 * planet * value)


# --- structures ---------------------------------------------------------------------------------------


def s371_cavendish_deflection() -> Structure:
    return Structure(
        "S371", "Angle through which a Cavendish torsion balance turns", "gravitation", "cavendish_torsion_balance_deflection_pull_over_twist_constant",
        (_in("G", "gravitational_constant", "N*m^2/kg^2", "gravitational constant, a stated constant", 6.674e-11, (6.6e-11, 6.8e-11), provenance="assumed"),
         _in("M", "mass", "kg", "mass of each large sphere", 15.0, (10.0, 30.0)),
         _in("m", "mass", "g", "mass of each small sphere", 20.0, (10.0, 50.0)),
         _in("d", "length", "cm", "distance between the centre of a large sphere and the centre of its nearer small sphere", 10.0, (8.0, 15.0)),
         _in("ell", "length", "cm", "distance of each small sphere from the fibre", 12.0, (8.0, 20.0)),
         _in("L", "length", "cm", "length of the fibre", 50.0, (30.0, 100.0)),
         _in("rf", "length", "μm", "radius of the fibre", 25.0, (20.0, 40.0)),
         _in("Gs", "pressure", "GPa", "shear modulus of the material of the fibre, a stated constant", 160.0, (150.0, 170.0), provenance="assumed"),
         _co("F", "force", "N", "pull of a large sphere on its nearer small sphere", "G*M*m/d**2"),
         _co("tau", "torque", "N*m", "torque of the two pulls on the beam", "2*F*ell"),
         _co("kappa", "torque", "N*m", "torque that the fibre exerts for a twist of one radian", "pi*Gs*rf**4/(2*L)"),
         _co("theta", "angle", "mrad", "angle through which the beam turns", "tau/kappa")),
        "theta",
        (Assumption("A-point", "Each uniform sphere acts as a point mass at its centre; only the pull of each large sphere on its nearer small sphere is counted, and the beam and the air exert no torque.",
                    "modelling", ("G", "M", "m", "d", "ell")),
         Assumption("A-fibre", "The fibre is a uniform wire of circular cross-section that obeys Hooke's law in torsion with the stated shear modulus, it carries no twist before the large spheres are placed, its twist is the turning of its lower end relative to its fixed upper end, and the turning is small enough that each pull stays at right angles to the beam.",
                    "boundary_condition", ("L", "rf", "Gs")),
         Assumption("A-rest", "The beam has come to rest, so the torque of the pulls equals the torque of the fibre.", "boundary_condition", ("L",))),
        _spec("A Cavendish torsion balance has a light horizontal beam that hangs at its middle from the lower end of a vertical fibre of length "
              "{L} cm, the upper end of the fibre being fixed. A small lead sphere of mass {m} g is fixed at each end of the beam, {ell} cm from "
              "the fibre. Two large lead spheres, each of mass {M} kg, are placed so that the centre of each is {d} cm from the centre of the "
              "nearer small sphere, along a line at right angles to the beam, and each large sphere pulls its nearer small sphere in the sense "
              "that turns the beam the same way. The fibre is uniform and has a circular cross-section, of radius {rf} μm and shear modulus "
              "{Gs} GPa, and the torque it exerts is proportional to its twist. The spheres are uniform, so each acts as a point mass at its "
              "centre, the pull of each large sphere on the farther small sphere is ignored, the beam is light, the air does not move it, and "
              "the turning is so small that each pull stays at right angles to the beam. The fibre carries no twist before the large spheres are placed, so the "
              "angle through which the beam turns is the twist of the fibre when the beam comes to rest. Take G = {G} N·m²/kg².",
              "Through what angle does the beam turn when it comes to rest?", "angle through which the beam turns", "mrad",
              "A separate balance B in another laboratory turns through {v} {u}, but it is unrelated to this balance.",
              "A reference balance B turns through {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="rad",
              formats={"Gs": ".0f", "G": ".4g"}),
        ("L", 1.3), _solve_cavendish_angle, 8,
        "the twist of the fibre as the integral along its length of the torque over the shear modulus times the polar moment of area, instead of the torsion constant pi G r^4 / (2 L)",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 15.0, "m": 20.0, "d": 10.0, "ell": 12.0, "L": 50.0, "rf": 25.0, "Gs": 160.0},
                   {"G": 6.674e-11, "M": 12.0, "m": 25.0, "d": 9.0, "ell": 10.0, "L": 60.0, "rf": 30.0, "Gs": 161.0},
                   {"G": 6.67e-11, "M": 20.0, "m": 15.0, "d": 11.0, "ell": 14.0, "L": 40.0, "rf": 22.0, "Gs": 160.0},
                   {"G": 6.674e-11, "M": 18.0, "m": 30.0, "d": 12.0, "ell": 15.0, "L": 80.0, "rf": 28.0, "Gs": 159.0}))


def s372_tether_tension() -> Structure:
    return Structure(
        "S372", "Tension in a gravity-gradient tether between two satellites", "gravitation", "radial_tether_two_satellites_gravity_gradient_tension",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface of the planet, a stated constant", 9.81, (1.5, 10.0), provenance="assumed"),
         _in("Rp", "length", "km", "radius of the planet, a stated constant", 6371.0, (1500.0, 7000.0), provenance="assumed"),
         _in("h", "length", "km", "altitude of the centre of the tether above the surface", 600.0, (300.0, 2000.0)),
         _in("m", "mass", "kg", "mass of each satellite", 400.0, (100.0, 1000.0)),
         _in("L", "length", "m", "length of the tether", 800.0, (200.0, 2000.0)),
         _co("r", "length", "km", "radius of the orbit of the centre of the tether", "Rp + h"),
         _co("om", "angular_frequency", "rad/s", "angular speed of the orbit", "sqrt(g0*Rp**2/r**3)"),
         _co("T", "force", "N", "tension in the tether", "3*m*om**2*L/2")),
        "T",
        (Assumption("A-planet", A_PLANET, "modelling", ("g0", "Rp")),
         Assumption("A-pair", "The two satellites have equal masses, the tether is light and straight and kept along the line to the centre of the planet, and the pair turns once about the planet in each orbit; the length of the tether is so small compared with the radius of the orbit that the pull of the planet on each satellite is taken to first order in its distance from the centre of the tether.",
                    "boundary_condition", ("m", "L")),
         Assumption("A-orbit", "The centre of the tether moves on a circle about the centre of the planet; no atmosphere, no other body and no force between the satellites other than the tether.",
                    "boundary_condition", ("h",))),
        _spec("Two small satellites, each of mass {m} kg, are joined by a light tether that is {L} m long as made, before any splice. They move together in a circular orbit "
              "about a planet, at an altitude of {h} km above its surface, which is the altitude of the centre of the tether. The planet has a "
              "radius of {Rp} km and a gravitational acceleration of {g0} m/s² at its surface. The tether is kept taut along the line to the centre "
              "of the planet, so that the pair turns once about the planet in each orbit with the tether always pointing at it. The tether is "
              "short compared with the radius of the orbit, so the pull of the planet on each satellite is taken to first order in its distance "
              "from the centre of the tether. The planet is a uniform sphere with no atmosphere, and the pull of any other body and of one "
              "satellite on the other is ignored.",
              "What is the tension in the tether?", "tension in the tether", "N",
              "A separate cable B on another spacecraft carries a tension of {v} {u}, but it is unrelated to this tether.",
              "A reference tether B carries a tension of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the orbit.", "W", equivalent="mN",
              formats={"Rp": ".0f", "h": ".0f"}),
        ("L", 1.3), _solve_tether_tension, 5,
        "the exact force balance of two equal masses on a rigid radial rod rotating about the planet, the turning rate from the radial forces adding to zero and the tension from the net outward force on the outer mass, instead of the first-order gradient formula",
        solver_rel_tol=1e-5,
        instances=({"g0": 9.81, "Rp": 6371.0, "h": 600.0, "m": 400.0, "L": 800.0},
                   {"g0": 9.81, "Rp": 6371.0, "h": 400.0, "m": 250.0, "L": 600.0},
                   {"g0": 3.71, "Rp": 3390.0, "h": 500.0, "m": 300.0, "L": 700.0},
                   {"g0": 1.62, "Rp": 1737.0, "h": 300.0, "m": 150.0, "L": 400.0}))


def s373_drop_energy() -> Structure:
    return Structure(
        "S373", "Kinetic energy of a probe dropped from a height onto an airless moon", "gravitation", "inverse_square_fall_from_rest_impact_kinetic_energy",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface of the moon, a stated constant", 1.62, (0.2, 10.0), provenance="assumed"),
         _in("Rm", "length", "km", "radius of the moon, a stated constant", 1737.0, (400.0, 7000.0), provenance="assumed"),
         _in("h", "length", "km", "altitude from which the probe is released", 400.0, (50.0, 800.0)),
         _in("m", "mass", "kg", "mass of the probe", 85.0, (20.0, 400.0)),
         _co("r", "length", "km", "distance of the release point from the centre of the moon", "Rm + h"),
         _co("v", "speed", "m/s", "speed of the probe on reaching the surface", "sqrt(2*g0*Rm**2*(1/Rm - 1/r))"),
         _co("Ek", "energy", "kJ", "kinetic energy of the probe on reaching the surface", "m*v**2/2")),
        "Ek",
        (Assumption("A-moon", "The moon is a uniform sphere that does not rotate, whose pull follows the inverse-square law from the surface to the release point, with the stated surface value of the gravitational acceleration and the stated radius; it has no atmosphere and no other body acts on the probe.",
                    "modelling", ("g0", "Rm")),
         Assumption("A-fall", "The probe is released from rest and falls straight down the line to the centre of the moon; its own pull on the moon is negligible.",
                    "boundary_condition", ("h", "m"))),
        _spec("A probe of mass {m} kg is released from rest at an altitude of {h} km above the surface of an airless moon and falls straight "
              "down. The moon is a uniform sphere of radius {Rm} km that does not rotate, and its gravitational acceleration at its surface is "
              "{g0} m/s². The pull of the moon follows the inverse-square law all the way down, and the pull of any other body is ignored.",
              "What is the kinetic energy of the probe when it reaches the surface?", "kinetic energy of the probe on reaching the surface", "kJ",
              "A separate lander B on another moon strikes the ground with {v} {u}, but it is unrelated to this probe.",
              "A reference probe B reaches the surface with a kinetic energy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the fall.", "W", equivalent="J",
              formats={"Rm": ".0f", "h": ".0f"}),
        ("m", 1.3), _solve_drop_energy, 4,
        "the fall as an ODE for the radius and the speed under the inverse-square pull stopped by an event at the surface, instead of the energy difference of the potential",
        solver_rel_tol=1e-9,
        instances=({"g0": 1.62, "Rm": 1737.0, "h": 400.0, "m": 85.0},
                   {"g0": 3.71, "Rm": 3390.0, "h": 300.0, "m": 120.0},
                   {"g0": 3.70, "Rm": 2440.0, "h": 500.0, "m": 60.0},
                   {"g0": 0.28, "Rm": 470.0, "h": 200.0, "m": 40.0}))


def s374_lowered_gravimeter() -> Structure:
    return Structure(
        "S374", "Gravitational acceleration at a gravimeter lowered on a cable towards an asteroid", "gravitation",
        "hovering_platform_cable_gravimeter_inverse_square_field_uniform_sphere",
        (_gc(),
         _in("M", "mass", "kg", "mass of the asteroid", 2.0e14, (1.0e14, 6.0e14)),
         _in("gp", "acceleration", "cm/s^2", "gravitational acceleration at the platform", 0.0371, (0.02, 0.06)),
         _in("L", "length", "m", "length of the cable", 1100.0, (500.0, 1500.0)),
         _co("r0", "length", "m", "distance of the platform from the centre of the asteroid", "sqrt(G*M/gp)"),
         _co("r", "length", "m", "distance of the gravimeter from the centre of the asteroid", "r0 - L"),
         _co("ratio", "dimensionless", "1", "factor by which the acceleration at the gravimeter exceeds that at the platform", "(r0/r)**2"),
         _co("g", "acceleration", "cm/s^2", "gravitational acceleration at the gravimeter", "gp*ratio")),
        "g",
        (Assumption("A-asteroid", "The asteroid is a uniform sphere whose pull follows the inverse-square law at and beyond the position of the gravimeter; it does not rotate, and the pull of the platform, of the cable and of any other body is ignored.",
                    "modelling", ("G", "M", "gp")),
         Assumption("A-cable", "The cable is straight and has negligible mass, it hangs from the hovering platform along the line to the centre of the asteroid, and the platform keeps its distance from the centre of the asteroid.",
                    "boundary_condition", ("L",))),
        _spec("A platform hovers above a small asteroid, which is a uniform sphere of mass {M} kg that does not rotate, and holds itself at a "
              "fixed distance from the centre of the asteroid, at a place where the gravitational acceleration due to the asteroid is {gp} cm/s². "
              "A gravimeter hangs at the lower end of a cable of length {L} m that is let down from the platform straight towards the centre of "
              "the asteroid. The cable has negligible mass, the platform and the gravimeter are always outside the asteroid, and the pull of the platform and of any other "
              "body is ignored. Take G = {G} N·m²/kg².",
              "What gravitational acceleration does the gravimeter measure?", "gravitational acceleration at the gravimeter", "cm/s^2",
              "A separate probe B near another asteroid measures {v} {u}, but it is unrelated to this gravimeter.",
              "A reference gravimeter B measures {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the measurement.", "W", equivalent="m/s^2",
              formats={"L": ".0f", "G": ".4g", "M": ".2g"}),
        ("L", 1.3), _solve_lowered_gravimeter, 4,
        "the distance of the platform from the field there, then the field at the platform plus the integral of the field gradient 2 G M / s^3 over the distance from the gravimeter up to the platform, instead of the factor (r0 / r)^2",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 2.0e14, "gp": 0.0371, "L": 1100.0},
                   {"G": 6.674e-11, "M": 1.0e14, "gp": 0.0267, "L": 800.0},
                   {"G": 6.67e-11, "M": 4.0e14, "gp": 0.0475, "L": 1500.0},
                   {"G": 6.674e-11, "M": 1.5e14, "gp": 0.0435, "L": 700.0}))


def s375_equator_balance() -> Structure:
    return Structure(
        "S375", "Reading of a spring balance at the equator of a spinning planet", "gravitation", "equatorial_spring_balance_pull_less_centripetal_force",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface due to the pull of the planet alone, a stated constant", 7.40, (2.0, 10.0),
             provenance="assumed"),
         _in("Rp", "length", "km", "radius of the planet, a stated constant", 5200.0, (2000.0, 7000.0), provenance="assumed"),
         _in("Tr", "time", "h", "time the planet takes to turn once about its axis", 10.5, (8.0, 30.0)),
         _in("m", "mass", "kg", "mass of the sample", 2.5, (1.0, 5.0)),
         _co("om", "angular_frequency", "rad/s", "angular speed of the planet", "2*pi/Tr"),
         _co("ac", "acceleration", "m/s^2", "centripetal acceleration of the sample", "om**2*Rp"),
         _co("W", "force", "N", "force that the spring balance reads", "m*(g0 - ac)")),
        "W",
        (Assumption("A-planet", "The planet is a uniform sphere that turns at a constant rate about a fixed axis; its pull alone gives the stated gravitational acceleration at its surface; it has no atmosphere and no other body acts.",
                    "modelling", ("g0", "Rp")),
         Assumption("A-balance", "The sample and the balance are at rest relative to the ground at the equator, the sample hangs directly below the hook, and the balance reads the force that its hook exerts on whatever hangs from it.",
                    "boundary_condition", ("Tr", "m"))),
        _spec("A sample of mass {m} kg hangs from the hook of a spring balance at the equator of a planet, which is a uniform sphere of "
              "radius {Rp} km that turns once about its axis in {Tr} h. The pull of the planet alone would give a gravitational acceleration of "
              "{g0} m/s² at its surface. The balance and the sample are at rest relative to the ground, with the sample directly below the hook. "
              "The planet has no atmosphere, and the pull of any other body is ignored.",
              "What force does the spring balance read?", "force that the spring balance reads", "N",
              "A separate balance B on another planet reads {v} {u}, but it is unrelated to this balance.",
              "A reference balance B reads a force of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="kN",
              formats={"Rp": ".0f"}),
        ("m", 1.3), _solve_equator_balance, 4,
        "the sample as a body moving on a circle at the speed of the surface, the net force towards the axis as m v^2 / R, and the reading as the pull less that force, instead of the effective acceleration g0 - omega^2 R",
        solver_rel_tol=1e-9,
        instances=({"g0": 7.40, "Rp": 5200.0, "Tr": 10.5, "m": 2.5},
                   {"g0": 3.72, "Rp": 3396.0, "Tr": 24.62, "m": 1.8},
                   {"g0": 9.82, "Rp": 6378.0, "Tr": 23.93, "m": 3.0},
                   {"g0": 5.60, "Rp": 4100.0, "Tr": 9.2, "m": 2.0}))


def s376_elevator_release() -> Structure:
    return Structure(
        "S376", "Excess of the release speed at the top of a space-elevator cable over the circular orbital speed", "gravitation",
        "space_elevator_top_speed_less_circular_orbit_speed_rotating_planet",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface of the planet, a stated constant", 9.81, (1.5, 12.0), provenance="assumed"),
         _in("Rp", "length", "km", "radius of the planet, a stated constant", 6371.0, (1500.0, 8000.0), provenance="assumed"),
         _in("Tr", "time", "h", "time the planet takes to turn once about its axis", 23.93, (6.0, 40.0)),
         _in("L", "length", "km", "length of the cable", 40000.0, (3000.0, 60000.0)),
         _co("r", "length", "km", "distance of the top of the cable from the centre of the planet", "Rp + L"),
         _co("om", "angular_frequency", "rad/s", "angular speed of the planet", "2*pi/Tr"),
         _co("vt", "speed", "m/s", "speed of the top of the cable", "om*r"),
         _co("vc", "speed", "m/s", "speed of a circular orbit at the distance of the top of the cable", "sqrt(g0*Rp**2/r)"),
         _co("dv", "speed", "m/s", "excess of the speed of the top of the cable over the circular orbital speed", "vt - vc")),
        "dv",
        (Assumption("A-planet", A_PLANET + " It turns at a constant rate about a fixed axis, has no atmosphere, and no other body acts.", "modelling", ("g0", "Rp", "Tr")),
         Assumption("A-cable", "The cable is rigid and straight, stands along a radius at the equator and turns with the planet; the payload leaves the top moving with it, measured from a frame that does not turn with the planet.",
                    "boundary_condition", ("L",)),
         Assumption("A-orbit", "The comparison speed is that of a circular orbit about the centre of the planet at the distance of the top of the cable, found from the pull of the planet alone.",
                    "modelling", ("g0", "Rp"))),
        _spec("A space elevator has a straight rigid cable of length {L} km that stands along a radius at the equator of a planet and turns "
              "with it. The planet is a uniform sphere of radius {Rp} km that turns once about its axis in {Tr} h, and the pull of the planet "
              "alone gives a gravitational acceleration of {g0} m/s² at its surface. A payload is released from the top of the cable, moving "
              "with the speed of the top of the cable measured from a frame that does not turn with the planet. The planet has no atmosphere, "
              "and the pull of any other body is ignored.",
              "By how much does the speed of the released payload exceed the speed of a circular orbit about the centre of the planet at the height "
              "of the top of the cable?",
              "excess of the speed of the payload over the circular orbital speed", "m/s",
              "A separate payload B released from another elevator exceeds the orbital speed by {v} {u}, but it is unrelated to this payload.",
              "A reference payload B exceeds the circular orbital speed by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the release.", "W", equivalent="km/s",
              formats={"Rp": ".0f", "L": ".0f"}),
        ("L", 1.3), _solve_elevator_release, 4,
        "the circular-orbit speed from a bracketing root finder on the balance of the pull and the centripetal force at the distance of the top, subtracted from the speed of the top of the cable",
        solver_rel_tol=1e-9,
        instances=({"g0": 9.81, "Rp": 6371.0, "Tr": 23.93, "L": 40000.0},
                   {"g0": 3.71, "Rp": 3390.0, "Tr": 24.62, "L": 20000.0},
                   {"g0": 4.20, "Rp": 2800.0, "Tr": 9.9, "L": 9000.0},
                   {"g0": 7.20, "Rp": 4200.0, "Tr": 11.5, "L": 15000.0}))


def s377_satellite_angular_momentum() -> Structure:
    return Structure(
        "S377", "Angular momentum of a satellite in a circular orbit about a planet", "gravitation", "circular_orbit_angular_momentum_from_planet_mass",
        (_gc(),
         _in("M", "mass", "kg", "mass of the planet", 6.4e23, (1.0e23, 3.0e25)),
         _in("r", "length", "km", "radius of the circular orbit, measured from the centre of the planet", 12000.0, (7000.0, 20000.0)),
         _in("m", "mass", "kg", "mass of the satellite", 1200.0, (200.0, 3000.0)),
         _co("v", "speed", "m/s", "speed in the circular orbit", "sqrt(G*M/r)"),
         _co("p", "momentum", "kg*m/s", "momentum of the satellite", "m*v"),
         _co("Lz", "angular_momentum", "kg*m^2/s", "angular momentum of the satellite about the centre of the planet", "p*r")),
        "Lz",
        (Assumption("A-planet", "The planet is a uniform sphere whose pull follows the inverse-square law at the orbit; the orbit is circular and lies above the surface, and no drag and no other body act on the satellite.",
                    "modelling", ("G", "M", "r")),
         Assumption("A-satellite", "The satellite is small compared with the orbit and treated as a point mass; its own pull on the planet is negligible; all of its mass, including whatever it carries, moves on the orbit.",
                    "boundary_condition", ("m",))),
        _spec("A satellite of total mass {m} kg moves in a circular orbit of radius {r} km about the centre of a planet of mass "
              "{M} kg, which is a uniform sphere, and the orbit lies entirely outside the planet. The satellite is small compared with the orbit and "
              "treated as a point mass, its own pull on the planet is negligible, and the pull of any other body and any drag are ignored. Take G = {G} N·m²/kg².",
              "What is the angular momentum of the satellite about the centre of the planet?", "angular momentum of the satellite", "kg*m^2/s",
              "A separate satellite B around another planet has an angular momentum of {v} {u}, but it is unrelated to this satellite.",
              "A reference satellite B has an angular momentum of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the orbit.", "W", equivalent=None,
              formats={"r": ".0f", "G": ".4g", "M": ".3g"}),
        ("m", 1.3), _solve_orbit_angular_momentum, 4,
        "the speed of the circular orbit from a bracketing root finder on the balance of the pull and the centripetal force, then the angular momentum m v r",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 6.4e23, "r": 12000.0, "m": 1200.0},
                   {"G": 6.674e-11, "M": 5.97e24, "r": 9000.0, "m": 800.0},
                   {"G": 6.67e-11, "M": 4.9e24, "r": 12500.0, "m": 1500.0},
                   {"G": 6.674e-11, "M": 3.3e23, "r": 8000.0, "m": 400.0}))


def s378_truss_pull() -> Structure:
    return Structure(
        "S378", "Acceleration of a free-floating probe on the line of a long truss, beyond its end", "gravitation",
        "uniform_line_of_mass_end_on_pull_on_a_probe",
        (_gc(),
         _in("lam", "linear_density", "kg/m", "mass of the truss for each metre of its length", 800.0, (400.0, 1500.0)),
         _in("L", "length", "m", "length of the truss", 20.0, (10.0, 60.0)),
         _in("x", "length", "m", "distance of the probe from the nearer end of the truss", 12.0, (5.0, 20.0)),
         _co("Mt", "mass", "kg", "mass of the truss", "lam*L"),
         _co("x2", "length", "m", "distance of the probe from the farther end of the truss", "x + L"),
         _co("a", "acceleration", "nm/s^2", "acceleration of the probe", "G*Mt/(x*x2)")),
        "a",
        (Assumption("A-line", "The truss is a straight rod of uniform mass for each metre of length, thin enough to be treated as a line of mass; the probe is a point mass on the line of the truss; the pull of the truss is the only force on the probe.",
                    "modelling", ("G", "lam", "L", "x")),
         Assumption("A-space", "The truss and the probe float in space far from every other body, the pull of the probe on the truss is negligible, and the probe is at rest relative to the truss at the instant considered.",
                    "boundary_condition", ("x",))),
        _spec("A straight truss of length {L} m, with a uniform mass of {lam} kg for each metre of its length, floats in space far from every "
              "planet and star. A small free-floating probe lies on the line of the truss, at a distance of {x} m beyond its nearer end. The truss is "
              "thin enough to be treated as a line of mass, the probe is small enough to be treated as a point, the pull of the truss is the only "
              "force on the probe, and the probe's own pull on the truss is negligible. Take G = {G} N·m²/kg².",
              "What is the magnitude of the acceleration of the probe?", "acceleration of the probe", "nm/s^2",
              "A separate probe B near another truss accelerates at {v} {u}, but it is unrelated to this probe.",
              "A reference probe B accelerates at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pull.", "W", equivalent="m/s^2", formats={"G": ".4g"}),
        ("L", 1.3), _solve_truss_pull, 4,
        "the pull of a line of mass as the integral of the pull of each element G lam dz / (x + z)^2 along the truss, instead of G M / (x (x + L))",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "lam": 800.0, "L": 20.0, "x": 12.0},
                   {"G": 6.674e-11, "lam": 600.0, "L": 16.0, "x": 9.0},
                   {"G": 6.67e-11, "lam": 1000.0, "L": 30.0, "x": 15.0},
                   {"G": 6.674e-11, "lam": 900.0, "L": 14.0, "x": 6.0}))


def s379_mass_driver_time() -> Structure:
    return Structure(
        "S379", "Time on the rail of a lunar mass driver that launches a payload at the escape speed", "gravitation",
        "mass_driver_rail_constant_acceleration_to_escape_speed_time",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface of the moon, a stated constant", 1.62, (0.2, 10.0), provenance="assumed"),
         _in("Rm", "length", "km", "radius of the moon, a stated constant", 1737.0, (400.0, 3500.0), provenance="assumed"),
         _in("s", "length", "km", "length of the rail", 10.0, (2.0, 40.0)),
         _co("vesc", "speed", "m/s", "escape speed from the surface of the moon", "sqrt(2*g0*Rm)"),
         _co("a", "acceleration", "m/s^2", "constant acceleration of the payload along the rail", "vesc**2/(2*s)"),
         _co("t", "time", "s", "time the payload takes to travel along the rail", "vesc/a")),
        "t",
        (Assumption("A-escape", "The moon is a uniform sphere that does not rotate and has no atmosphere; escape is from the surface to infinity with just enough speed to arrive at rest, using the stated surface value of the gravitational acceleration and the stated radius.",
                    "modelling", ("g0", "Rm")),
         Assumption("A-rail", "The rail is straight and horizontal, so short compared with the radius of the moon that the surface along it is flat; the payload starts from rest, the acceleration is constant, and the pull of the moon is at right angles to the rail and does not change the motion along it.",
                    "boundary_condition", ("s",))),
        _spec("A launcher on the surface of an airless moon is a straight horizontal rail of length {s} km. A payload starts from rest at one end "
              "of the rail and is accelerated at a constant rate along it, the rate being set so that it leaves the other end at exactly the "
              "escape speed from the surface of the moon. The moon is a uniform sphere of radius {Rm} km that does not rotate, and its gravitational acceleration at its surface "
              "is {g0} m/s². The rail is so short compared with the radius that the surface along it is taken as flat and horizontal, and the pull "
              "of any other body is ignored.",
              "How long does the payload take to travel along the rail?", "time the payload takes to travel along the rail", "s",
              "A separate payload B on another launcher takes {v} {u}, but it is unrelated to this payload.",
              "A reference payload B takes {v} {u} to travel along its rail.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the launch.", "W", equivalent="ms",
              formats={"Rm": ".0f"}),
        ("s", 1.3), _solve_mass_driver_time, 3,
        "the escape speed as the root of the zero-energy condition, then the run along the rail as an ODE under the constant acceleration that reaches that speed at the end of the rail, stopped by an event at its length",
        solver_rel_tol=1e-9,
        instances=({"g0": 1.62, "Rm": 1737.0, "s": 10.0},
                   {"g0": 3.71, "Rm": 3390.0, "s": 25.0},
                   {"g0": 3.70, "Rm": 2440.0, "s": 15.0},
                   {"g0": 0.28, "Rm": 470.0, "s": 3.0}))


def s380_hanging_cable_tension() -> Structure:
    return Structure(
        "S380", "Tension at the top of a long cable hanging from a hovering platform above a planet", "gravitation",
        "hanging_cable_weight_inverse_square_field_integral",
        (_in("g0", "acceleration", "m/s^2", "gravitational acceleration at the surface of the planet, a stated constant", 9.81, (1.5, 10.0), provenance="assumed"),
         _in("Rp", "length", "km", "radius of the planet, a stated constant", 6371.0, (1500.0, 7000.0), provenance="assumed"),
         _in("h", "length", "km", "altitude of the platform above the surface", 1500.0, (300.0, 3000.0)),
         _in("L", "length", "km", "length of the cable", 800.0, (200.0, 1200.0)),
         _in("lam", "linear_density", "kg/m", "mass of the cable for each metre of its length", 0.45, (0.1, 2.0)),
         _co("rt", "length", "km", "distance of the platform from the centre of the planet", "Rp + h"),
         _co("rb", "length", "km", "distance of the lower end of the cable from the centre of the planet", "rt - L"),
         _co("T", "force", "kN", "tension at the top of the cable", "lam*g0*Rp**2*(1/rb - 1/rt)")),
        "T",
        (Assumption("A-planet", "The planet is a uniform sphere that does not rotate and has no atmosphere; its pull follows the inverse-square law with the stated surface value of the gravitational acceleration and the stated radius, and no other body acts.",
                    "modelling", ("g0", "Rp")),
         Assumption("A-cable", "The cable is thin, uniform and straight, hangs freely along the line to the centre of the planet and is at rest relative to the platform, which hovers at a fixed distance from the centre; the tension at the top is the weight of the whole cable.",
                    "boundary_condition", ("h", "L", "lam"))),
        _spec("A platform hovers at an altitude of {h} km above the surface of a planet, holding itself at a fixed distance from the centre of the "
              "planet. A thin uniform cable of length {L} km, with a mass of {lam} kg for each metre of its length, hangs from the platform along the "
              "line to the centre of the planet and is at rest relative to the platform, and bears no load other than its own weight. The planet is a uniform "
              "sphere of radius {Rp} km that does not rotate and has no atmosphere, and its gravitational acceleration at its surface is {g0} m/s². "
              "The pull of the planet follows the inverse-square law along the whole cable, and the pull of any other body is ignored.",
              "What is the tension in the cable at the platform?", "tension in the cable at the platform", "kN",
              "A separate cable B on another platform carries a tension of {v} {u}, but it is unrelated to this cable.",
              "A reference cable B carries a tension of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the hanging.", "W", equivalent="N",
              formats={"Rp": ".0f", "h": ".0f", "L": ".0f"}),
        ("L", 1.3), _solve_hanging_cable_tension, 5,
        "the weight of the cable as the integral of the weight of each element lam g(r) dr with the inverse-square g(r) from the lower end to the top, instead of lam g0 R^2 (1/r_b - 1/r_t)",
        solver_rel_tol=1e-9,
        instances=({"g0": 9.81, "Rp": 6371.0, "h": 1500.0, "L": 800.0, "lam": 0.45},
                   {"g0": 3.71, "Rp": 3390.0, "h": 900.0, "L": 500.0, "lam": 0.30},
                   {"g0": 1.62, "Rp": 1737.0, "h": 600.0, "L": 400.0, "lam": 0.80},
                   {"g0": 3.70, "Rp": 2440.0, "h": 1200.0, "L": 700.0, "lam": 0.25}))


ALL = (s371_cavendish_deflection, s372_tether_tension, s373_drop_energy, s374_lowered_gravimeter, s375_equator_balance,
       s376_elevator_release, s377_satellite_angular_momentum, s378_truss_pull, s379_mass_driver_time, s380_hanging_cable_tension)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S371": "upper-university", "S372": "upper-university", "S373": "introductory", "S374": "upper-university", "S375": "introductory",
    "S376": "upper-university", "S377": "upper-university", "S378": "upper-university", "S379": "introductory", "S380": "introductory",
}

# --- gold solution plans ---------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S371": _plan(
        "S371",
        "The beam comes to rest when the torque of the two gravitational pulls equals the torque of the twisted fibre. Find the pull, the torque "
        "of the pulls, the torsion constant of the fibre, and then the angle as the torque over the constant.",
        {"F": ("Newton's law of gravitation, F = G M m / d^2, with the spheres as point masses", "Each large sphere pulls its nearer small sphere with a force along the line of centres, at right angles to the beam."),
         "tau": ("Torque of a force at right angles to an arm, tau = 2 F ell for the two equal and opposite pulls", "The two pulls act at the two ends of the beam in opposite directions, so their torques add about the fibre."),
         "kappa": ("Torsion of a uniform circular wire, kappa = pi G_s r^4 / (2 L)", "The torque of the wire is proportional to the twist, with a constant that follows from the shear modulus, the radius and the length."),
         "theta": ("Equilibrium of the beam, kappa theta = tau, so theta = tau / kappa", "At rest the torque of the fibre balances the torque of the pulls, and the angle is small so the pulls stay at right angles to the beam.")},
        "The angle is proportional to the masses and the arm and to the length of the fibre, and falls with the fourth power of its radius; "
        "a few milliradians is the right order for a lead-sphere balance with a fibre this fine."),
    "S372": _plan(
        "S372",
        "The tether is stretched by the difference between the pull of the planet and the centripetal force at each satellite. Find the radius of "
        "the orbit, the angular speed of the orbit, and then the tension from the first-order difference.",
        {"r": ("Radius of the orbit, the radius of the planet plus the altitude", "The pull of the planet depends on the distance from its centre, which is measured to the centre of the tether."),
         "om": ("Circular orbit, omega^2 = G M / r^3 with G M = g0 R^2", "The centre of the tether moves on a circle under the pull of the planet, which gives the angular speed of the whole pair."),
         "T": ("Gravity gradient, for a satellite at distance L/2 from the centre the pull falls short of the centripetal force by 3 m omega^2 (L/2), so T = 3 m omega^2 L / 2", "To first order in the length, the outer satellite is pulled less than it needs to stay on its circle, and the tether supplies the difference; the inner satellite is the same in reverse.")},
        "The tension grows in proportion to the length and the mass and with the square of the angular speed; for a tether of a couple of "
        "kilometres on satellites of a few hundred kilograms it is of the order of a newton."),
    "S373": _plan(
        "S373",
        "The probe falls from rest in the inverse-square pull, so its kinetic energy at the surface equals the work done by the pull. Find the "
        "distance of the release point from the centre, the speed from the change of the potential, and then the kinetic energy.",
        {"r": ("Distance from the centre, the radius of the moon plus the altitude", "The pull of the moon depends on the distance from its centre, and the fall starts at this distance."),
         "v": ("Conservation of energy in the inverse-square field, v^2 / 2 = G M (1/R - 1/r) with G M = g0 R^2", "The pull is conservative and the probe starts at rest, so the work of the pull from the release point to the surface is the kinetic energy per kilogram."),
         "Ek": ("Kinetic energy, E = m v^2 / 2", "The kinetic energy is for the whole mass of the probe, with the speed found at the surface.")},
        "The energy is less than the value m g0 h of a uniform field because the pull weakens with height, and it tends to that value when "
        "the altitude is small compared with the radius."),
    "S374": _plan(
        "S374",
        "The gravimeter is closer to the centre of the asteroid than the platform by the length of the cable. Find the distance of the platform from "
        "the field there, the distance of the gravimeter, the factor by which the inverse-square law raises the field, and then the field at the gravimeter.",
        {"r0": ("Newton's law of gravitation for a uniform sphere, g = G M / r^2, solved for the distance, r0 = sqrt(G M / gp)", "Outside the asteroid the pull is that of a point mass at its centre, so the field at the platform fixes its distance from the centre."),
         "r": ("Distance of the gravimeter from the centre, the distance of the platform less the length of the cable", "The cable hangs along the line to the centre of the asteroid, so the gravimeter is nearer by its length."),
         "ratio": ("Inverse-square law, g is proportional to 1 / r^2, so the ratio is (r0 / r)^2", "The acceleration at the gravimeter is the acceleration at the platform times the square of the ratio of the distances."),
         "g": ("Product of the acceleration at the platform and the ratio", "The gravimeter measures the gravitational acceleration at its own position.")},
        "The acceleration at the gravimeter is larger than at the platform and tends to it as the cable gets short; it is of the order of "
        "a few ten-thousandths of a metre per second squared for an asteroid a few kilometres across."),
    "S375": _plan(
        "S375",
        "The sample moves on a circle with the planet, so the net force on it points to the axis. Find the angular speed, the centripetal "
        "acceleration, and then the reading as the pull less the force that supplies the circular motion.",
        {"om": ("Angular speed of the planet, omega = 2 pi / T", "The sample turns with the planet once in the turning period."),
         "ac": ("Centripetal acceleration of circular motion, a = omega^2 R", "The sample is on the equator, at the full radius of the planet from the axis."),
         "W": ("Newton's second law along the radius, m g0 - W = m a, so W = m (g0 - a)", "The pull of the planet and the force of the balance on the sample together supply the net force towards the axis.")},
        "The reading is a little less than the pull m g0 and tends to it for a slowly turning planet; it would reach zero when the surface "
        "speed equals the speed of a circular orbit at the surface."),
    "S376": _plan(
        "S376",
        "The released payload keeps the speed of the top of the cable, and a circular orbit at that distance has the speed set by the pull. Find "
        "the distance of the top from the centre, the angular speed of the planet, the two speeds, and then their difference.",
        {"r": ("Distance of the top of the cable from the centre, the radius of the planet plus the length of the cable", "The cable stands along a radius, so its top is the length of the cable beyond the surface."),
         "om": ("Angular speed of the planet, omega = 2 pi / T", "The cable turns rigidly with the planet once in the turning period."),
         "vt": ("Speed of circular motion, v = omega r", "The top of the cable moves on a circle of radius r at the angular speed of the planet."),
         "vc": ("Circular orbit, m v^2 / r = m g0 R^2 / r^2, so v = sqrt(g0 R^2 / r)", "The orbit at that distance has the speed at which the pull alone supplies the centripetal force."),
         "dv": ("Difference of the two speeds, vt - vc", "The payload keeps the speed of the top, so the difference measures how much faster it moves than a circular orbit at that distance.")},
        "The excess is zero when the top is at the distance where the planet's turning period equals the orbital period, and it grows "
        "with the length beyond that distance."),
    "S377": _plan(
        "S377",
        "A circular orbit has its speed fixed by the pull of the planet. Find that speed, the momentum of the satellite, and then its angular "
        "momentum about the centre of the planet.",
        {"v": ("Circular orbit, m v^2 / r = G M m / r^2, so v = sqrt(G M / r)", "The pull of the planet supplies the centripetal force, and the mass of the satellite cancels."),
         "p": ("Definition of momentum, p = m v for the whole satellite", "The momentum is that of the whole satellite, bus and anything docked, moving at the orbital speed."),
         "Lz": ("Angular momentum of a point mass moving at right angles to the radius, L = p r", "In a circular orbit the velocity is at right angles to the radius, so the angular momentum is the momentum times the radius.")},
        "The angular momentum grows in proportion to the mass of the satellite and as the square root of the radius of the orbit and of the "
        "mass of the planet."),
    "S378": _plan(
        "S378",
        "The pull on the probe is the sum of the pulls of the elements of the truss along the same line. Find the mass of the truss, the "
        "distance to its far end, and then the acceleration from the integral of the pulls.",
        {"Mt": ("Mass of a uniform rod, M = lam L", "The mass of the truss is its mass for each metre times its length."),
         "x2": ("Distance to the far end, x + L", "The probe is on the line of the truss, so the far end is the length of the truss beyond the near end."),
         "a": ("Newton's law of gravitation summed over the elements, a = G lam integral from 0 to L of dz / (x + z)^2 = G M / (x (x + L))", "The elements are all on one side of the probe on one line, so their pulls add as numbers; each is an inverse-square pull at its own distance.")},
        "For a probe far from a short truss the result tends to G M / x^2 of a point mass, and it is smaller than G M / x^2 because the "
        "mass of the truss is spread farther away."),
    "S379": _plan(
        "S379",
        "The payload must leave at the escape speed, reached from rest with a constant acceleration over the length of the rail. Find the escape "
        "speed, the acceleration needed, and then the time as the speed over the acceleration.",
        {"vesc": ("Escape speed from the surface, v = sqrt(2 G M / R) with G M = g0 R^2", "Escape needs just enough kinetic energy to climb out of the inverse-square well to infinity."),
         "a": ("Kinematics at constant acceleration from rest, v^2 = 2 a s", "The payload reaches the escape speed over the length of the rail, which fixes the acceleration."),
         "t": ("Kinematics at constant acceleration from rest, v = a t", "The time is the final speed over the acceleration.")},
        "The time equals 2 s / v, the length over the mean speed of a uniform acceleration from rest, which is several seconds for a rail of "
        "ten kilometres on a small moon."),
    "S380": _plan(
        "S380",
        "The tension at the top supports the whole cable, whose weight is the sum of the weights of its elements in the inverse-square field. "
        "Find the distance of the top and of the lower end from the centre, and then the weight as an integral.",
        {"rt": ("Distance of the platform from the centre, the radius of the planet plus the altitude", "The pull on each element depends on its distance from the centre of the planet."),
         "rb": ("Distance of the lower end from the centre, the distance of the top less the length of the cable", "The cable hangs along the line to the centre, so its lower end is nearer by its length."),
         "T": ("Weight of a hanging line of mass in the inverse-square field, T = integral of lam g0 R^2 / r^2 dr = lam g0 R^2 (1/r_b - 1/r_t)", "The cable is at rest, so the tension at the top equals the weight of every element below it, each weighing lam g(r) dr.")},
        "The tension is a little less than the value lam L g0 of a uniform field at the surface, because the pull weakens with distance, and "
        "it is more than lam L g at the platform."),
}
