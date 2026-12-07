"""M250 phase 3, batch em: ten new structures S331 to S340 (electromagnetism, not circuits) and their gold plans.

Same pattern as `lib_m250p3_optics.py`: a typed graph, an independently coded numeric solver (a quadrature of the field of a charged
cylinder, a quadrature of the work done on a bead, a capacitance route with a hidden plate gap, the Biot-Savart integral over the sides of
a polygon, a loop integral of the field of a toroid, the Biot-Savart field of long wires by quadrature, a differential equation of the
braking of a rod on rails, the root-mean-square of a differentiated flux, a force balance and a trajectory in a velocity selector, a
time-stepped electron in a deflecting field), at least four numeric instantiations and a relevant edit that moves the answer.

Electrostatics: S331 (potential difference across a coaxial cable, Gauss's law for a cylinder), S332 (speed of a bead repelled by a charged
insulating sphere), S333 (field in the dielectric of an isolated capacitor). Magnetostatics: S334 (field at the centre of a polygon loop,
Biot-Savart), S335 (field inside a toroid), S336 (force on the middle one of three wires). Induction: S337 (charge driven by a rod that
brakes on rails), S338 (rms emf of a rotating coil). Charged particles: S339 (a velocity selector followed by a magnetic arc), S340
(deflection of an electron beam between plates).

Every answer-deciding condition is stated in the prompt; the prompt carries no numeral that is not a graph input. Admission status:
agent-verified, not expert-reviewed.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

U_KG = 1.66053906660e-27  # the atomic mass unit as `dimensions.py` converts it


def _eps0_node():
    return _in("eps0", "permittivity", "F/m", "permittivity of free space, a stated constant", 8.854e-12, (8.80e-12, 8.90e-12),
               provenance="assumed")


def _mu0_node():
    return _in("mu0", "permeability", "T*m/A", "permeability of free space, a stated constant", 1.2566e-6, (1.25e-6, 1.26e-6),
               provenance="assumed")


def _e_node():
    return _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.61e-19), provenance="assumed")


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_coax_voltage(q, length, a, b, eps0):
    # Integrate the Gauss-law field of the charged inner conductor, E(r) = Q / (2 pi eps0 L r), from the inner to the outer conductor.
    value, _ = quad(lambda r: q / (2.0 * math.pi * eps0 * length * r), a, b, epsabs=0.0, epsrel=1e-13)
    return float(value)


def _solve_sphere_bead_speed(eps0, big_q, q, m, d):
    # Work done by the repulsive force on the bead from the release point out to infinity, then the kinetic energy.
    work, _ = quad(lambda r: big_q * q / (4.0 * math.pi * eps0 * r * r), d, math.inf, epsabs=0.0, epsrel=1e-13)
    return float(math.sqrt(2.0 * work / m))


def _solve_dielectric_field(eps0, area, kappa, q):
    # The capacitance route with a plate gap chosen inside the solver (the answer does not depend on it): C = kappa eps0 A / g,
    # V = Q / C, and the uniform field is V / g.
    gap = 1.0e-3
    cap = kappa * eps0 * area / gap
    return float((q / cap) / gap)


def _solve_polygon_field(mu0, n, rho, current):
    # Biot-Savart integral over each straight side, dB = mu0 I h dl / (4 pi (h^2 + l^2)^(3/2)), summed over the sides (all add at the centre).
    th = math.pi / n
    h = rho * math.cos(th)
    half = rho * math.sin(th)
    side, _ = quad(lambda s: mu0 * current * h / (4.0 * math.pi * (h * h + s * s) ** 1.5), -half, half, epsabs=0.0, epsrel=1e-13)
    return float(n * side)


def _solve_toroid_field(mu0, n, current, r):
    # Ampere's law on a circle of radius r: the loop integral of B dl (a quadrature over the angle) equals mu0 times the enclosed current.
    loop, _ = quad(lambda phi: r, 0.0, 2.0 * math.pi, epsabs=0.0, epsrel=1e-13)
    return float(mu0 * n * current / loop)


def _solve_three_wire_force(mu0, i1, i2, i3, d1, d3):
    # Field of each outer wire at the middle wire from a Biot-Savart quadrature along the wire, then the force per length I2 (B3 - B1).
    def field(i_w, dist):
        value, _ = quad(lambda z: mu0 * i_w * dist / (4.0 * math.pi * (dist * dist + z * z) ** 1.5), -math.inf, math.inf,
                        epsabs=0.0, epsrel=1e-13)
        return value

    return float(i2 * (field(i3, d3) - field(i1, d1)))


def _solve_rod_charge(m, ks, x, b, length):
    # The launch speed from the energy of the spring, (1/2) k x^2 = (1/2) m v0^2; then the braking of the rod and the current as a
    # differential equation integrated through a circuit resistance of an arbitrary 2.5 ohm (the answer does not depend on it); the
    # charge is the integral of the current.
    v0 = math.sqrt(2.0 * (0.5 * ks * x * x) / m)
    res = 2.5
    k = (b * length) ** 2 / (m * res)

    def rhs(_t, y):
        return [-k * y[0], b * length * y[0] / res]

    sol = solve_ivp(rhs, (0.0, 60.0 / k), [v0, 0.0], method="DOP853", rtol=1e-12, atol=1e-16)
    return float(sol.y[1, -1])


def _solve_rotating_coil_rms(n, b, area, f):
    # Differentiate the flux linkage N B A cos(2 pi f t) numerically over one period and take the root mean square of the emf.
    period = 1.0 / f
    count = 4000
    t = np.arange(count) * period / count
    h = period * 1.0e-6

    def flux(tt):
        return n * b * area * np.cos(2.0 * math.pi * f * tt)

    emf = -(flux(t + h) - flux(t - h)) / (2.0 * h)
    return float(math.sqrt(np.mean(emf ** 2)))


def _solve_selector_radius(e, field, b1, b2, m):
    # Speed at which the electric and magnetic forces cancel (root of the net force), then the radius of the circle from a trajectory in the
    # second field (half the largest sideways excursion).
    speed = brentq(lambda v: e * field - e * v * b1, 1.0, 1.0e9, xtol=1e-12, rtol=1e-14)
    omega = e * b2 / m
    scale = speed / omega

    def rhs(_t, y):  # dimensionless: lengths in units of v / omega, time in units of 1 / omega
        return [y[2], y[3], y[3], -y[2]]

    sol = solve_ivp(rhs, (0.0, math.pi), [0.0, 0.0, 1.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    ts = np.linspace(0.0, math.pi, 20001)
    ymax = float(np.max(-sol.sol(ts)[1]))
    return float(0.5 * ymax * scale)


def _solve_electron_deflection(e, me, field, ell, v):
    # Time-stepped motion through the field region of length ell: the sideways speed grows at e E / m while the electron advances at v.
    accel = e * field / me
    t_end = ell / v

    def rhs(_t, y):  # x, y, vy
        return [v, y[2], accel]

    res = solve_ivp(rhs, (0.0, t_end), [0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-18)
    vy = res.y[2, -1]
    return float(math.atan2(vy, v))


# --- structures --------------------------------------------------------------------------------------------------------------


def s331_coax_potential_difference() -> Structure:
    return Structure(
        "S331", "Potential difference between the conductors of a charged coaxial cable", "electromagnetism",
        "gauss_cylinder_coaxial_potential_difference",
        (_in("Q", "charge", "nC", "charge on the inner conductor over the stretch", 12.0, (1.0, 60.0)),
         _in("L", "length", "m", "length of the stretch of cable", 2.0, (0.5, 5.0)),
         _in("a", "length", "mm", "radius of the inner conductor", 1.2, (0.8, 2.0)),
         _in("b", "length", "mm", "radius of the outer conductor", 7.5, (5.0, 12.0)),
         _eps0_node(),
         _co("Ea", "electric_field", "V/m", "electric field at the surface of the inner conductor", "Q/(2*pi*eps0*L*a)"),
         _co("phi", "voltage", "V", "product of the radius and the field, which is the same at every radius in the gap", "Ea*a"),
         _co("V", "voltage", "V", "potential difference between the inner and the outer conductor", "phi*log(b/a)")),
        "V",
        (Assumption("A-vacuum", "The gap between the conductors is vacuum, the charges are at rest and spread uniformly along the stretch, "
                                "and end effects are negligible because the cable is much longer than the stretch.", "modelling",
                    ("Q", "L", "eps0")),
         Assumption("A-gauss", "The field in the gap is radial and depends only on the distance from the axis, so Gauss's law on a "
                               "coaxial cylinder applies.", "boundary_condition", ("a", "b"))),
        _spec("A long straight coaxial cable has a solid cylindrical inner conductor of radius {a} mm and a thin cylindrical outer "
              "conductor of radius {b} mm, with vacuum between them. Over a stretch of the cable {L} m long, the inner conductor carries "
              "a charge of {Q} nC and the outer conductor carries an equal and opposite charge, each spread uniformly along the stretch. "
              "Whatever the charge on the inner conductor over the stretch, the outer conductor over that stretch carries the equal "
              "and opposite charge. The charges are at rest, and the cable is much longer than the stretch, so end effects are negligible. Take the "
              "permittivity of free space to be {eps0} F/m.",
              "What is the potential difference between the inner and the outer conductor?",
              "potential difference between the inner and the outer conductor", "V",
              "A separate cable B in another laboratory has a potential difference of {v} {u}, but it is unrelated to this cable.",
              "A reference cable B has a potential difference of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field of the cable.", "W", equivalent="mV",
              formats={"eps0": ".4g"}),
        ("Q", 1.5), _solve_coax_voltage, 5,
        "a quadrature of the Gauss-law field Q / (2 pi eps0 L r) from the inner to the outer radius, instead of the closed form with the logarithm",
        solver_rel_tol=1e-9,
        instances=({"Q": 12.0, "L": 2.0, "a": 1.2, "b": 7.5, "eps0": 8.854e-12},
                   {"Q": 25.0, "L": 3.5, "a": 1.0, "b": 9.0, "eps0": 8.854e-12},
                   {"Q": 8.0, "L": 1.2, "a": 1.5, "b": 6.0, "eps0": 8.854e-12},
                   {"Q": 40.0, "L": 4.0, "a": 0.9, "b": 10.5, "eps0": 8.854e-12}))


def s332_bead_repelled_by_sphere() -> Structure:
    return Structure(
        "S332", "Speed of a charged bead repelled far away by a charged insulating sphere", "electromagnetism",
        "coulomb_potential_energy_bead_released_outside_charged_sphere",
        (_eps0_node(),
         _in("Q", "charge", "nC", "total charge of the sphere", 40.0, (5.0, 100.0)),
         _in("qb", "charge", "nC", "charge of the bead", 2.0, (0.5, 10.0)),
         _in("m", "mass", "g", "mass of the bead", 0.8, (0.2, 5.0)),
         _in("d", "length", "cm", "distance of the release point from the centre of the sphere", 10.0, (7.0, 16.0)),
         _co("k", "coulomb_constant", "N*m^2/C^2", "Coulomb constant", "1/(4*pi*eps0)"),
         _co("U", "energy", "mJ", "electric potential energy of the bead at the release point", "k*Q*qb/d"),
         _co("v", "speed", "m/s", "speed of the bead when it is very far from the sphere", "sqrt(2*U/m)")),
        "v",
        (Assumption("A-fixed", "The sphere is an insulator whose charge is fixed and uniformly spread through its volume, the sphere does "
                               "not move, and the bead does not disturb it.", "modelling", ("Q", "eps0")),
         Assumption("A-energy", "Only the electric force does work: the bead starts from rest, gravity and radiation are neglected, and "
                                "the potential energy at a great distance is zero.", "boundary_condition", ("m", "d"))),
        _spec("A small bead of mass {m} g carries a charge of {qb} nC. It is released from rest at a point outside a uniformly charged "
              "insulating sphere, at a distance of {d} cm from the centre of the sphere. The sphere is held fixed and its charge does not "
              "change while the bead moves; it carries a total charge of {Q} nC of the same sign as the charge of the bead, and any "
              "charge it carries is spread uniformly through its volume. The bead moves "
              "in vacuum with no other charge near it, and gravity and radiation are neglected. Take the permittivity of free space to be "
              "{eps0} F/m.",
              "What is the speed of the bead when it is very far from the sphere?", "speed of the bead very far from the sphere", "m/s",
              "A separate bead B in another experiment leaves with a speed of {v} {u}, but it is unrelated to this bead.",
              "A reference bead B reaches a speed of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the motion of the bead.", "W", equivalent="cm/s",
              formats={"eps0": ".4g"}),
        ("Q", 1.5), _solve_sphere_bead_speed, 5,
        "the work done by the repulsive force from the release point to infinity as a quadrature, then the speed from the kinetic energy, instead of the "
        "energy kQq/d written in one step",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854e-12, "Q": 40.0, "qb": 2.0, "m": 0.8, "d": 10.0},
                   {"eps0": 8.854e-12, "Q": 75.0, "qb": 3.5, "m": 1.5, "d": 9.5},
                   {"eps0": 8.854e-12, "Q": 20.0, "qb": 1.2, "m": 0.5, "d": 9.0},
                   {"eps0": 8.854e-12, "Q": 60.0, "qb": 5.0, "m": 2.5, "d": 9.2}))


def s333_isolated_capacitor_field() -> Structure:
    return Structure(
        "S333", "Electric field inside the dielectric of an isolated charged capacitor", "electromagnetism",
        "isolated_parallel_plate_dielectric_field_from_free_charge",
        (_eps0_node(),
         _in("A", "area", "cm^2", "area of each plate", 150.0, (60.0, 400.0)),
         _in("kappa", "relative_permittivity", "1", "relative permittivity of the dielectric", 4.0, (1.5, 10.0)),
         _in("Q", "charge", "nC", "magnitude of the charge on each plate", 8.0, (1.0, 30.0)),
         _co("E0", "electric_field", "kV/m", "electric field that the plate charge would give in vacuum", "Q/(eps0*A)"),
         _co("Ed", "electric_field", "kV/m", "electric field inside the dielectric", "E0/kappa")),
        "Ed",
        (Assumption("A-linear", "The dielectric is uniform, linear and fills the gap completely, and it holds no free charge.",
                    "modelling", ("kappa", "eps0")),
         Assumption("A-isolated", "The plates are isolated, so no charge leaks away from them, and the plates are so close together compared with "
                                  "their width that fringing is negligible.", "boundary_condition", ("Q", "A"))),
        _spec("An isolated parallel-plate capacitor has plates of area {A} cm², and the gap between them is completely filled by a uniform "
              "slab of dielectric of relative permittivity {kappa}. One plate carries a charge of {Q} nC and the other an equal and "
              "opposite charge. The plates are isolated, so no charge leaks away from them, they are so close together compared with their "
              "width that fringing is negligible, and the dielectric holds no free charge. Take the permittivity of free space to be "
              "{eps0} F/m.",
              "What is the strength of the electric field inside the dielectric slab?", "strength of the electric field inside the dielectric slab",
              "kV/m",
              "A separate slab B in another capacitor has a field of {v} {u}, but it is unrelated to this slab.",
              "A reference slab B has a field of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field.", "W", equivalent="V/m",
              formats={"eps0": ".4g"}),
        ("Q", 1.5), _solve_dielectric_field, 4,
        "the capacitance kappa eps0 A / g with a plate gap g chosen inside the solver, V = Q / C and E = V / g, instead of Gauss's law written as Q / (kappa eps0 A)",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854e-12, "A": 150.0, "kappa": 4.0, "Q": 8.0},
                   {"eps0": 8.854e-12, "A": 240.0, "kappa": 2.3, "Q": 15.0},
                   {"eps0": 8.854e-12, "A": 90.0, "kappa": 6.5, "Q": 5.0},
                   {"eps0": 8.854e-12, "A": 320.0, "kappa": 3.1, "Q": 20.0}))


def s334_polygon_loop_field() -> Structure:
    return Structure(
        "S334", "Magnetic flux density at the centre of a polygon of current-carrying wire", "electromagnetism",
        "biot_savart_regular_polygon_centre_field",
        (_mu0_node(),
         _in("N", "count", "1", "number of equal straight sides of the polygon", 6.0, (3.0, 12.0)),
         _in("rho", "length", "cm", "distance of each corner from the centre", 5.0, (3.0, 12.0)),
         _in("I", "current", "A", "current in the wire", 20.0, (2.0, 60.0)),
         _co("th", "angle", "rad", "half the angle that one side subtends at the centre", "pi/N"),
         _co("h", "length", "cm", "distance of each side from the centre", "rho*cos(th)"),
         _co("Bs", "magnetic_field", "mT", "flux density at the centre due to one side", "mu0*I*sin(th)/(2*pi*h)"),
         _co("B", "magnetic_field", "mT", "flux density at the centre of the polygon", "N*Bs")),
        "B",
        (Assumption("A-vacuum", "The loop lies in vacuum, far from any other current and from any magnetic material, and the current is "
                                "steady.", "modelling", ("I", "mu0")),
         Assumption("A-thin", "The wire is thin, so each side is a straight line current, and the polygon is flat with its corners on a "
                              "circle about the centre.", "boundary_condition", ("N", "rho"))),
        _spec("A single wire carrying a steady current of {I} A is bent into a flat regular polygon with {N} equal straight sides, closed "
              "on itself, with each corner at a distance of {rho} cm from the centre of the polygon. The wire is thin, and the loop lies in "
              "vacuum, far from any other current and from any magnetic material. Take the permeability of free space to be {mu0} T m/A.",
              "What is the magnetic flux density at the centre of the polygon?", "magnetic flux density at the centre of the polygon", "mT",
              "A separate loop B in another laboratory gives a flux density of {v} {u}, but it is unrelated to this polygon.",
              "A reference loop B gives a flux density of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field.", "W", equivalent="T",
              formats={"mu0": ".5g", "N": ".4g"}),
        ("I", 1.5), _solve_polygon_field, 4,
        "a Biot-Savart quadrature along one straight side, summed over the sides, instead of the closed form N mu0 I tan(pi/N) / (2 pi rho)",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "N": 6.0, "rho": 5.0, "I": 20.0}, {"mu0": 1.2566e-6, "N": 4.0, "rho": 8.0, "I": 15.0},
                   {"mu0": 1.2566e-6, "N": 8.0, "rho": 6.0, "I": 30.0}, {"mu0": 1.2566e-6, "N": 5.0, "rho": 4.0, "I": 12.0}))


def s335_toroid_field() -> Structure:
    return Structure(
        "S335", "Magnetic flux density inside the winding of a toroidal coil", "electromagnetism",
        "amperian_loop_toroid_field_inside_winding",
        (_mu0_node(),
         _in("N", "count", "1", "number of turns of the winding", 800.0, (200.0, 3000.0)),
         _in("I", "current", "A", "current in the winding", 2.0, (0.5, 10.0)),
         _in("r", "length", "cm", "distance of the point P from the axis of the ring", 8.0, (7.0, 15.0)),
         _co("Ienc", "current", "A", "total current that passes through a circle of radius r about the axis", "N*I"),
         _co("B", "magnetic_field", "mT", "magnetic flux density at the point P", "mu0*Ienc/(2*pi*r)")),
        "B",
        (Assumption("A-winding", "The winding is uniform and so close that it is a continuous sheet of current, the ring is not magnetic, "
                                 "and the current is steady.", "modelling", ("N", "I", "mu0")),
         Assumption("A-symmetry", "By the symmetry of the winding the field lines are circles about the axis, and the point P lies on "
                                  "the middle plane of the ring, within the winding.", "boundary_condition", ("r",))),
        _spec("A toroidal coil of {N} turns is wound uniformly and closely on a non-magnetic ring and carries a steady current of {I} A. "
              "The turns are so close that the winding is a continuous sheet of current, and the ring lies in vacuum, far from any other "
              "current. A point P lies within the winding, on the middle plane of the ring, at a distance of {r} cm from the axis of the "
              "ring. Take the permeability of free space to be {mu0} T m/A.",
              "What is the magnetic flux density at the point P?", "magnetic flux density at the point P", "mT",
              "A separate coil B in another laboratory gives a flux density of {v} {u}, but it is unrelated to this ring.",
              "A reference coil B gives a flux density of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field.", "W", equivalent="T",
              formats={"mu0": ".5g", "N": ".4g"}),
        ("I", 1.5), _solve_toroid_field, 4,
        "Ampere's law on a circle through P with the loop integral of B dl as a quadrature over the angle, instead of the closed form mu0 N I / (2 pi r)",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "N": 800.0, "I": 2.0, "r": 8.0}, {"mu0": 1.2566e-6, "N": 1200.0, "I": 1.5, "r": 9.5},
                   {"mu0": 1.2566e-6, "N": 500.0, "I": 4.0, "r": 7.5}, {"mu0": 1.2566e-6, "N": 2000.0, "I": 0.8, "r": 11.0}))


def s336_three_wire_force() -> Structure:
    return Structure(
        "S336", "Net force per unit length on the middle one of three parallel wires", "electromagnetism",
        "parallel_wires_superposed_force_per_length",
        (_mu0_node(),
         _in("I1", "current", "A", "current in the left-hand wire", 8.0, (2.0, 25.0)),
         _in("I2", "current", "A", "current in the middle wire", 10.0, (2.0, 25.0)),
         _in("I3", "current", "A", "current in the right-hand wire", 15.0, (2.0, 40.0)),
         _in("d1", "length", "cm", "distance from the middle wire to the left-hand wire", 3.0, (2.0, 8.0)),
         _in("d3", "length", "cm", "distance from the middle wire to the right-hand wire", 4.0, (2.0, 8.0)),
         _co("F1", "force_per_length", "N/m", "force per unit length on the middle wire from the left-hand wire, towards the left",
             "mu0*I1*I2/(2*pi*d1)"),
         _co("F3", "force_per_length", "N/m", "force per unit length on the middle wire from the right-hand wire, towards the right",
             "mu0*I3*I2/(2*pi*d3)"),
         _co("F", "force_per_length", "N/m", "net force per unit length on the middle wire, positive towards the right", "F3 - F1")),
        "F",
        (Assumption("A-long", "The wires are thin, straight and much longer than their separations, so each gives the field of an infinite "
                              "straight current, and the currents are steady.", "modelling", ("I1", "I3", "mu0")),
         Assumption("A-vacuum", "The three wires lie in one plane in vacuum, with no other current or magnetic material nearby, and carry "
                                "their currents in the same direction.", "boundary_condition", ("d1", "d3"))),
        _spec("Three long, thin, straight, parallel wires lie in one plane in vacuum, far from any other current or magnetic material. "
              "The middle wire carries a steady current of {I2} A. The wire on its left, {d1} cm away, carries a steady current of {I1} A, "
              "and the wire on its right, {d3} cm away, carries a steady current of {I3} A, all three currents flowing in the same "
              "direction. The wires are much longer than their separations. Take the permeability of free space to be {mu0} T m/A.",
              "What is the net magnetic force per unit length on the middle wire, counted as positive if it points towards the "
              "right-hand wire?", "net magnetic force per unit length on the middle wire", "N/m",
              "A separate wire B in another laboratory feels a force per unit length of {v} {u}, but it is unrelated to these wires.",
              "A reference wire B feels a force per unit length of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the force.", "W", equivalent=None,
              formats={"mu0": ".5g"}),
        ("I3", 1.5), _solve_three_wire_force, 6,
        "the field of each outer wire at the middle wire from a Biot-Savart quadrature along the wire, then the force per length I2 (B3 - B1), instead of mu0 I I / (2 pi d)",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "I1": 8.0, "I2": 10.0, "I3": 15.0, "d1": 3.0, "d3": 4.0},
                   {"mu0": 1.2566e-6, "I1": 6.0, "I2": 12.0, "I3": 20.0, "d1": 4.0, "d3": 5.0},
                   {"mu0": 1.2566e-6, "I1": 6.0, "I2": 8.0, "I3": 12.0, "d1": 2.5, "d3": 3.5},
                   {"mu0": 1.2566e-6, "I1": 5.0, "I2": 15.0, "I3": 18.0, "d1": 3.5, "d3": 6.0}))


def s337_rod_braking_charge() -> Structure:
    return Structure(
        "S337", "Charge driven round a circuit by a spring-launched rod that brakes to rest on rails", "electromagnetism",
        "spring_launched_rod_on_rails_impulse_charge_independent_of_resistance",
        (_in("m", "mass", "g", "mass of the rod", 120.0, (40.0, 400.0)),
         _in("ks", "spring_constant", "N/m", "force constant of the spring", 150.0, (50.0, 500.0)),
         _in("x", "length", "cm", "compression of the spring before its release", 4.0, (2.0, 10.0)),
         _in("B", "magnetic_field", "T", "magnetic flux density of the uniform vertical field", 0.8, (0.3, 1.5)),
         _in("L", "length", "m", "length of the rod between the rails", 0.3, (0.15, 0.6)),
         _co("v0", "speed", "m/s", "speed with which the rod leaves the spring", "x*sqrt(ks/m)"),
         _co("p0", "momentum", "kg*m/s", "momentum of the rod when it enters the field", "m*v0"),
         _co("Qc", "charge", "C", "charge that flows round the circuit while the rod comes to rest", "p0/(B*L)")),
        "Qc",
        (Assumption("A-braking", "The only force on the rod along the rails once it is in the field is the magnetic force on the current "
                                 "that its motion drives; the rails are frictionless and long enough for the rod to come to rest on them.",
                    "modelling", ("m", "ks")),
         Assumption("A-circuit", "The circuit has a fixed resistance and a negligible self-inductance, the field is uniform and vertical "
                                 "over the region beyond the spring, and all of the energy of the spring becomes kinetic energy of the "
                                 "rod before the rod reaches the field.", "boundary_condition", ("B", "L", "x"))),
        _spec("A straight metal rod of mass {m} g and length {L} m lies across two long, horizontal, parallel, frictionless rails, "
              "perpendicular to them and in contact with both. A light spring of force constant {ks} N/m, compressed by {x} cm against "
              "a catch, is released and launches the rod along the rails; all of the energy stored in the spring becomes kinetic energy "
              "of the rod before the rod reaches the region beyond the spring, where a uniform vertical magnetic field of {B} T fills "
              "the space. The rails are joined at one end through a resistor beyond that region. The rod then slides with no applied "
              "force, slowing only because of the current that its motion drives round the circuit. The self-inductance of the "
              "circuit is negligible, and the rails are long enough for the rod to come to rest on them.",
              "How much charge flows round the circuit while the rod slows to rest?", "charge that flows round the circuit", "C",
              "A separate circuit B in another laboratory carries a charge of {v} {u}, but it is unrelated to this rod.",
              "A reference circuit B carries a charge of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the braking.", "W", equivalent="mC"),
        ("m", 1.5), _solve_rod_charge, 5,
        "the launch speed from the energy of the spring, then the braking of the rod and the current as a differential equation integrated to rest through a "
        "circuit resistance chosen inside the solver, instead of the impulse equation m v0 = B L Q",
        solver_rel_tol=1e-8,
        instances=({"m": 120.0, "ks": 150.0, "x": 4.0, "B": 0.8, "L": 0.3}, {"m": 200.0, "ks": 300.0, "x": 5.0, "B": 1.1, "L": 0.4},
                   {"m": 80.0, "ks": 200.0, "x": 3.0, "B": 0.5, "L": 0.25}, {"m": 300.0, "ks": 100.0, "x": 6.0, "B": 0.9, "L": 0.5}))


def s338_rotating_coil_rms_emf() -> Structure:
    return Structure(
        "S338", "Root-mean-square emf of a coil rotating in a uniform magnetic field", "electromagnetism",
        "rotating_coil_sinusoidal_emf_rms",
        (_in("N", "count", "1", "number of turns of the coil", 200.0, (50.0, 1000.0)),
         _in("B", "magnetic_field", "mT", "magnetic flux density of the uniform field", 50.0, (10.0, 200.0)),
         _in("A", "area", "cm^2", "area of the coil", 60.0, (20.0, 200.0)),
         _in("f", "frequency", "Hz", "number of revolutions of the coil per second", 50.0, (10.0, 120.0)),
         _co("w", "angular_frequency", "rad/s", "angular speed of the coil", "2*pi*f"),
         _co("Epk", "voltage", "V", "peak emf across the open ends of the coil", "N*B*A*w"),
         _co("Erms", "voltage", "V", "root-mean-square emf across the open ends of the coil", "Epk/sqrt(2)")),
        "Erms",
        (Assumption("A-open", "The coil is on open circuit, so no current flows in it and its own field is absent; the field, the area and the "
                              "rotation rate stay constant.", "modelling", ("N", "f")),
         Assumption("A-axis", "The axis lies in the plane of the coil and is perpendicular to the uniform field, and the emf is that of "
                              "Faraday's law for the flux linkage.", "boundary_condition", ("B", "A"))),
        _spec("A flat coil of {N} turns and area {A} cm² rotates at {f} revolutions per second about an axis that lies in its "
              "plane and is perpendicular to a uniform magnetic field of {B} mT, the only magnetic field present. The coil is turned by an "
              "external agent and its ends are on open circuit, so no current flows in it. The field, the area and the rotation rate stay "
              "constant while the emf is measured.",
              "What is the root-mean-square value of the emf across the open ends of the coil?",
              "root-mean-square value of the emf across the open ends of the coil", "V",
              "A separate coil B in another laboratory gives an emf of {v} {u}, but it is unrelated to this coil.",
              "A reference coil B gives an rms emf of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the emf.", "W", equivalent="mV",
              formats={"N": ".4g"}),
        ("f", 1.5), _solve_rotating_coil_rms, 4,
        "the flux linkage N B A cos(2 pi f t) differentiated numerically over one period and the root mean square of the emf, instead of N B A w / sqrt(2)",
        solver_rel_tol=1e-8,
        instances=({"N": 200.0, "B": 50.0, "A": 60.0, "f": 50.0}, {"N": 400.0, "B": 30.0, "A": 100.0, "f": 30.0},
                   {"N": 150.0, "B": 120.0, "A": 40.0, "f": 60.0}, {"N": 600.0, "B": 20.0, "A": 150.0, "f": 40.0}))


def s339_velocity_selector_radius() -> Structure:
    return Structure(
        "S339", "Radius of the circular path of ions that pass a velocity selector", "electromagnetism",
        "velocity_selector_then_magnetic_arc_radius",
        (_e_node(),
         _in("E", "electric_field", "kV/m", "electric field strength between the plates of the selector", 6.0, (2.0, 15.0)),
         _in("B1", "magnetic_field", "mT", "magnetic flux density in the selector", 60.0, (30.0, 120.0)),
         _in("B2", "magnetic_field", "mT", "magnetic flux density in the region after the selector", 250.0, (100.0, 500.0)),
         _in("mi", "mass", "u", "mass of one ion", 40.0, (10.0, 150.0)),
         _co("vs", "speed", "km/s", "speed of the ions that pass the selector undeflected", "E/B1"),
         _co("p", "momentum", "kg*m/s", "momentum of one ion", "mi*vs"),
         _co("r", "length", "cm", "radius of the circular path of the ions in the second field", "p/(e*B2)")),
        "r",
        (Assumption("A-singly", "Each ion carries the charge e, and the motion is non-relativistic, in vacuum, with gravity neglected.",
                    "modelling", ("e", "mi")),
         Assumption("A-fields", "The fields are uniform and static within their regions, mutually perpendicular in the selector, and the "
                                "second field is perpendicular to the velocity of the ions.", "boundary_condition", ("E", "B1", "B2"))),
        _spec("A beam of singly charged ions, each of mass {mi} u and charge e, passes through a velocity selector, in which a uniform "
              "electric field of {E} kV/m between two flat parallel plates is crossed with a uniform magnetic field of {B1} mT, both "
              "perpendicular to the beam and to each other. The ions that leave the selector undeflected then enter a region of uniform "
              "magnetic field of {B2} mT perpendicular to their velocity, where they move on a circle. The motion is in vacuum and "
              "non-relativistic, gravity is neglected, the fields are static, and no other field acts on the ions. Take e = {e} C.",
              "What is the radius of the circular path of these ions in the second field?",
              "radius of the circular path of these ions in the second field", "cm",
              "A separate beam B in another instrument moves on a circle of radius {v} {u}, but it is unrelated to this beam.",
              "A reference beam B moves on a circle of radius {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the motion of the ions.", "W", equivalent="m",
              formats={"e": ".4g"}),
        ("E", 1.5), _solve_selector_radius, 5,
        "the speed from the root of the net force in the selector and the radius from a time-stepped trajectory in the second field, instead of m E / (e B1 B2)",
        solver_rel_tol=1e-8,
        instances=({"e": 1.602e-19, "E": 6.0, "B1": 60.0, "B2": 250.0, "mi": 40.0},
                   {"e": 1.602e-19, "E": 9.0, "B1": 75.0, "B2": 300.0, "mi": 23.0},
                   {"e": 1.602e-19, "E": 4.0, "B1": 50.0, "B2": 180.0, "mi": 84.0},
                   {"e": 1.602e-19, "E": 12.0, "B1": 90.0, "B2": 400.0, "mi": 133.0}))


def s340_electron_deflection_angle() -> Structure:
    return Structure(
        "S340", "Angle through which an electron beam is deflected by a uniform electric field", "electromagnetism",
        "electron_beam_deflection_angle_in_plate_field",
        (_e_node(),
         _in("me", "mass", "kg", "mass of an electron, a stated constant", 9.109e-31, (9.10e-31, 9.12e-31), provenance="assumed"),
         _in("E", "electric_field", "kV/m", "electric field strength between the plates", 4.0, (1.0, 10.0)),
         _in("ell", "length", "cm", "length of the plates along the beam", 5.0, (3.0, 8.0)),
         _in("v", "speed", "km/s", "speed of the electrons as they enter the plates", 20000.0, (12000.0, 30000.0)),
         _co("t", "time", "ns", "time that an electron spends between the plates", "ell/v"),
         _co("vy", "speed", "km/s", "sideways speed of an electron on leaving the plates", "e*E*t/me"),
         _co("th", "angle", "deg", "angle through which the beam is deflected", "atan(vy/v)")),
        "th",
        (Assumption("A-newton", "The speed of the electrons is far below that of light, so Newtonian mechanics applies; gravity is neglected "
                                "and the region is evacuated.", "modelling", ("v", "me", "e")),
         Assumption("A-field", "The field is uniform and perpendicular to the beam between the plates and absent outside them, and the "
                               "electrons enter midway between the plates and leave them without touching either.",
                    "boundary_condition", ("E", "ell"))),
        _spec("A beam of electrons, each of charge of magnitude e and mass {me} kg, enters at a speed of {v} km/s midway between two flat "
              "parallel plates and moves parallel to them. Over a length of {ell} cm of the beam there is a uniform electric field of "
              "{E} kV/m between the plates, perpendicular to the beam, and there is none outside this length. The electrons leave "
              "the plates without touching either of them. Their speed is far below that of light, so Newtonian mechanics applies; "
              "the region is evacuated, gravity is neglected, and no other field acts on the electrons. Take e = {e} C.",
              "Through what angle is the beam deflected from its original direction on leaving the plates?",
              "angle through which the beam is deflected", "deg",
              "A separate beam B in another tube is deflected through {v} {u}, but it is unrelated to this beam.",
              "A reference beam B is deflected through {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the deflection.", "W", equivalent="rad",
              formats={"e": ".4g", "me": ".4g"}),
        ("E", 1.5), _solve_electron_deflection, 5,
        "a time-stepped integration of the electron through the field region, with the deflection read from the ratio of the sideways to the forward speed, instead of "
        "atan(e E ell / (m v^2))",
        solver_rel_tol=1e-8,
        instances=({"e": 1.602e-19, "me": 9.109e-31, "E": 4.0, "ell": 5.0, "v": 20000.0},
                   {"e": 1.602e-19, "me": 9.109e-31, "E": 3.0, "ell": 4.0, "v": 15000.0},
                   {"e": 1.602e-19, "me": 9.109e-31, "E": 6.0, "ell": 6.0, "v": 25000.0},
                   {"e": 1.602e-19, "me": 9.109e-31, "E": 2.5, "ell": 4.5, "v": 18000.0}))


ALL = (s331_coax_potential_difference, s332_bead_repelled_by_sphere, s333_isolated_capacitor_field, s334_polygon_loop_field,
       s335_toroid_field, s336_three_wire_force, s337_rod_braking_charge, s338_rotating_coil_rms_emf, s339_velocity_selector_radius,
       s340_electron_deflection_angle)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}


PLANS: dict[str, Plan] = {
    "S331": Plan(
        approach="Gauss's law on a coaxial cylinder gives the field in the gap from the charge per length; the potential difference is the "
                 "integral of that field from the inner to the outer conductor. Find the field at the inner surface, the radius-times-field "
                 "product that stays constant, and then the logarithmic integral.",
        steps=(
            Step("Ea", "Gauss's law on a cylinder of radius r and length L, E 2 pi r L = Q / eps0, evaluated at r = a",
                 "The field in the gap is radial by symmetry and only the inner conductor's charge lies inside a Gaussian cylinder in the gap, "
                 "so E(r) = Q / (2 pi eps0 L r); at the inner surface r = a."),
            Step("phi", "The product E r = E_a a is the same at every radius in the gap",
                 "Since E falls as 1 / r, the product r E(r) is constant, which turns the integral of E into a logarithm."),
            Step("V", "Potential difference as the line integral of the field, V = integral of E dr from a to b = (E a) ln(b / a)",
                 "The inner conductor is at the higher potential, and the integral of (E a) / r from a to b is (E a) ln(b / a)."),
        ),
        check="Limiting cases: the potential difference grows with the charge and falls as the stretch gets longer for the same charge; "
              "as b tends to a it tends to zero. Order of magnitude: a few nanocoulombs on a metre gives hundreds of volts."),
    "S332": Plan(
        approach="Outside a uniformly charged sphere the field is that of a point charge at the centre, so the potential energy of the bead "
                 "is that of two point charges. Energy conservation then gives the speed far away, where the potential energy is zero.",
        steps=(
            Step("k", "Coulomb constant from the permittivity of free space, k = 1 / (4 pi eps0)",
                 "The force between charges in vacuum is written with this constant."),
            Step("U", "Potential energy of two point charges, U = k Q q / d (Gauss's law makes the sphere act as a point charge outside it)",
                 "The bead starts outside the sphere, where the field of the uniformly charged insulating sphere is that of its whole charge at "
                 "its centre."),
            Step("v", "Conservation of energy, U = (1/2) m v^2 with zero potential energy at infinity",
                 "Only the electric force does work and the bead starts from rest, so all of U becomes kinetic energy far away."),
        ),
        check="Limiting cases: the speed rises with the charges and falls with the mass and with the distance; for opposite signs there would be "
              "no escape. Order of magnitude: microjoule energies on a gram give speeds of centimetres to tenths of a metre per second."),
    "S333": Plan(
        approach="The free charge on the plates fixes the displacement field, which does not depend on the dielectric. The dielectric then "
                 "divides the field it would have had in vacuum by its relative permittivity.",
        steps=(
            Step("E0", "Gauss's law for the plates, E in vacuum = Q / (eps0 A)",
                 "The charge Q on a plate of area A gives a surface charge density Q / A and a field of that density over eps0 between the "
                 "plates, when there is no dielectric."),
            Step("Ed", "Field in a linear dielectric with fixed free charge, E = E_0 / kappa",
                 "The plates are isolated, so the free charge is the same with the slab in, and the polarisation of the dielectric reduces "
                 "the field by the factor kappa."),
        ),
        check="Limiting case: kappa = 1 gives the vacuum field; the field does not depend on the plate separation, which is not needed."),
    "S334": Plan(
        approach="Each straight side of the polygon gives the same field at the centre, in the same direction, from the Biot-Savart law. Find the "
                 "half-angle of a side, its distance from the centre, the field of one side, and add the N sides.",
        steps=(
            Step("th", "Geometry of a regular polygon, each side subtends the angle 2 pi / N at the centre, so its half is pi / N",
                 "The corners lie on a circle about the centre, and each side is a chord of that circle."),
            Step("h", "Distance of a chord from the centre, h = rho cos(pi / N)",
                 "The perpendicular from the centre to a side bisects it and makes the half-angle with the line to a corner."),
            Step("Bs", "Biot-Savart field of a straight segment, B = mu0 I (sin(theta_2) - sin(theta_1)) / (4 pi h) = mu0 I sin(pi / N) / (2 pi h)",
                 "The two ends of the side are seen from the centre at angles of plus and minus pi / N from the perpendicular."),
            Step("B", "Superposition of the N equal contributions, B = N B_s",
                 "The current circulates one way round the polygon, so the field of every side at the centre points the same way."),
        ),
        check="Limiting case: for large N the polygon tends to a circle and B tends to mu0 I / (2 rho). For N = 4 the result is 2 sqrt(2) mu0 I / (pi * side)."),
    "S335": Plan(
        approach="By symmetry the field lines are circles about the axis, so Ampere's law on a circle through the point gives the field from the "
                 "current through the circle, which is all N turns.",
        steps=(
            Step("Ienc", "Current through the circle, I_enc = N I",
                 "A circle of radius r through P within the winding passes round every turn once, so all N conductors carry the current "
                 "through the surface that it bounds."),
            Step("B", "Ampere's law, B 2 pi r = mu0 I_enc",
                 "B has the same magnitude all round the circle and lies along it, so the loop integral is B 2 pi r."),
        ),
        check="Limiting case: the field falls as 1 / r across the winding, and it is zero for a circle that lies in the hole of the ring or outside "
              "the ring, where it encloses no net current."),
    "S336": Plan(
        approach="Each outer wire makes a field at the middle wire, and the middle wire feels the force I L B from each. Currents in the same direction "
                 "attract, so the two forces point towards the two outer wires and the net force is their difference.",
        steps=(
            Step("F1", "Force per length between parallel currents, F / L = mu0 I1 I2 / (2 pi d1), towards the left-hand wire",
                 "The field of a long straight wire is mu0 I / (2 pi d), and the middle wire carries I2 across it."),
            Step("F3", "The same law for the right-hand wire, F / L = mu0 I3 I2 / (2 pi d3), towards the right-hand wire",
                 "The currents are in the same direction, so the force is an attraction towards the right."),
            Step("F", "Net force per length as the difference of the two opposite pulls, F = F3 - F1",
                 "The two forces act along the same line in opposite senses, so the net is positive towards the right when F3 exceeds F1."),
        ),
        check="Limiting cases: with I1 = I3 and d1 = d3 the net force is zero by symmetry; if one outer wire is removed the result is the "
              "familiar force between two wires."),
    "S337": Plan(
        approach="The magnetic force on the rod is B L times the current, so the impulse that stops the rod is B L times the charge that has flowed. "
                 "Equate that impulse to the initial momentum; the resistance does not enter.",
        steps=(
            Step("v0", "Energy of the spring becomes kinetic energy, (1/2) k x^2 = (1/2) m v0^2, so v0 = x sqrt(k / m)",
                 "The spring is released outside the field and gives all of its stored energy to the rod."),
            Step("p0", "Momentum of the launched rod, p = m v0",
                 "The rod comes to rest, so this is the momentum that the magnetic force must remove."),
            Step("Qc", "Impulse of the magnetic force, integral of B L i dt = B L Q, equal to p",
                 "The force on the rod is B i L along the rails and opposes the motion, so its impulse over the whole stop is B L times the "
                 "charge, whatever the resistance and however long the stop takes."),
        ),
        check="Limiting case: a heavier or faster rod passes more charge, a stronger field or a longer rod passes less; a larger resistance "
              "only spreads the same charge over a longer distance and time."),
    "S338": Plan(
        approach="A rotating coil in a uniform field has a sinusoidal flux linkage, so Faraday's law gives a sinusoidal emf. Find the angular "
                 "speed, the peak emf and then the root-mean-square value.",
        steps=(
            Step("w", "Angular speed from the number of revolutions per second, w = 2 pi f",
                 "One revolution is 2 pi radians of turn of the coil."),
            Step("Epk", "Faraday's law for the flux linkage N B A cos(w t), emf = N B A w sin(w t), so the peak is N B A w",
                 "The coil is on open circuit, so the emf across its ends is the rate of change of its flux linkage."),
            Step("Erms", "Root-mean-square of a sinusoid, E_rms = E_peak / sqrt(2)",
                 "The mean of sin squared over whole revolutions is one half."),
        ),
        check="Limiting cases: the emf is proportional to the number of turns, the field, the area and the rotation rate. Order of magnitude: "
              "a coil of a few hundred turns at mains frequency in a few hundredths of a tesla gives some tens of volts."),
    "S339": Plan(
        approach="Ions pass the selector undeflected when the electric and magnetic forces cancel, which fixes their speed. In the second field "
                 "the magnetic force is the centripetal force, which gives the radius from the momentum.",
        steps=(
            Step("vs", "Balance of forces in the selector, e E = e v B1, so v = E / B1",
                 "Only ions with this speed feel no net force, whatever their mass, and leave the selector undeflected."),
            Step("p", "Momentum of one ion, p = m v",
                 "The mass of an ion is given in atomic mass units and its speed is that of the selector."),
            Step("r", "Circular motion in a magnetic field, e v B2 = m v^2 / r, so r = p / (e B2)",
                 "The magnetic force is perpendicular to the velocity, so it acts as the centripetal force and the ions move on a circle."),
        ),
        check="Limiting cases: r is proportional to the mass and to E, and inversely proportional to the two magnetic fields; heavier ions "
              "of the same charge move on larger circles."),
    "S340": Plan(
        approach="Between the plates the electron has a constant sideways acceleration while it keeps its forward speed. Find the time between "
                 "the plates, the sideways speed gained, and then the angle.",
        steps=(
            Step("t", "Time between the plates at the constant forward speed, t = ell / v",
                 "The field is perpendicular to the beam, so the forward speed does not change while the electron crosses the plates."),
            Step("vy", "Newton's second law with the force e E, v_y = (e E / m) t",
                 "The electron starts with no sideways speed and gains it at the constant rate e E / m for the time t."),
            Step("th", "Angle of the velocity on leaving, tan(theta) = v_y / v",
                 "The angle between the final and the original direction of motion follows from the two components."),
        ),
        check="Limiting cases: the deflection is zero without a field and grows with the field and the length and falls as the speed rises; "
              "for small angles theta is about e E ell / (m v^2)."),
}

LEVELS: dict[str, str] = {
    "S331": "upper_university", "S332": "intro_university", "S333": "intro_university", "S334": "upper_university",
    "S335": "intro_university", "S336": "intro_university", "S337": "upper_university", "S338": "intro_university",
    "S339": "upper_university", "S340": "upper_university",
}

TOPICS: dict[str, str] = {
    "S331": "Gauss's law for a cylinder and the potential difference between the conductors of a coaxial cable",
    "S332": "Coulomb potential energy of a bead outside a uniformly charged insulating sphere and its speed far away",
    "S333": "electric field in the dielectric of an isolated charged parallel-plate capacitor",
    "S334": "Biot-Savart field at the centre of a regular polygon loop of current",
    "S335": "Ampere's law for the field inside the winding of a toroidal coil",
    "S336": "superposition of the magnetic forces between three parallel current-carrying wires",
    "S337": "motional emf, magnetic braking of a rod on rails and the charge that flows from its impulse",
    "S338": "Faraday's law for a coil rotating in a uniform field and the rms emf",
    "S339": "crossed-field velocity selector followed by circular motion in a magnetic field",
    "S340": "deflection of an electron beam by a uniform transverse electric field",
}
