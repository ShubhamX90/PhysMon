"""M500 phase 4, batch b03: ten new DECOY-v2 structures S421 to S430 in electromagnetism (the charge on a spherical capacitor held at a
potential difference, the force of a uniformly charged resin ball on a probe, the capacitance of foil plates on a polythene sheet, the
capacitance of a mica and polythene stack, the energy of a charged isolated metal sphere, the force between two charged metal plates, the
energy stored in a foil-coated glass jar, the rise of an insulating liquid between charged plates, the energy of a charged capacitor with a
brass slab between its plates, the charge on a twin-wire line), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b02.py`: a typed graph of input and computed
nodes, an independently coded numeric solver (a quadrature of the field between the spheres; a superposition of thin shells of charge; a
double quadrature of the surface charge over the plate; a quadrature of the reciprocal permittivity through the stack; an integral of the
field energy over all space outside the sphere; an energy derivative with respect to the plate separation; a quadrature of the field through
the wall and the bottom of the jar; an energy balance of the liquid column solved for its height by a bracketing root finder; an integral of
the field energy over the two gaps beside the slab; a quadrature of the field of two line charges at the focal lines of the two wires),
four numeric instantiations and a relevant edit that moves the answer. The permittivity of free space and g are input nodes with
provenance "assumed". Every answer-deciding condition (steady supplies, uniform fields between plates, no breakdown of the air or the
glass, negligible edge effects, nothing else near the apparatus) is stated in the base context; the role quantities of the v2.1 specs are in
`roles_m250p4_b03.py`. No numeral appears in a context except as an input node.

Electrostatics, conductors, dielectrics and the capacitance of real geometries are the topics. The batch avoids the programs of S41 (two
spheres that touch), S43, S218 and S220 (a dielectric slab and a capacitor on a battery), S211 (a cavity in a charged ball), S331 (a charged
coaxial cable), S332 (a bead repelled by a charged sphere), S333 (an isolated capacitor with a dielectric), S340 and S213 (deflection by
plates) and S394 (charge sharing of two capacitors).

Units that `dimensions.py` does not list (picofarad per metre, megavolt per metre) are registered below, once, before any node is built.

Level: S421, S422, S423 introductory; S424, S425, S426 intermediate (three relations); S427, S428, S429, S430 upper-university.
Relations (computed nodes): S421 2, S422 2, S423 2, S424 3, S425 3, S426 3, S427 4, S428 4, S429 4, S430 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import quad
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    extra = (("pF/m", dm.UNITS["F/m"].dim, 1e-12), ("MV/m", dm.UNITS["V/m"].dim, 1e6))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _eps0() -> object:
    return _in("eps0", "permittivity", "pF/m", "permittivity of free space, a stated constant", 8.854, (8.8, 8.9), provenance="assumed")


def _g() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_EPS0 = Assumption("A-eps0", "eps0 is the permittivity of free space with the stated value; air is treated as vacuum.", "modelling", ("eps0",))
A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))

EPS0_SI = 8.854e-12

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_spherical_capacitor_charge(eps0, a, b, v):
    # The potential difference per unit charge as a quadrature of the field of the charge on the inner sphere across the gap, then Q = V / that.
    per_charge, _ = quad(lambda r: 1.0 / (4.0 * math.pi * eps0 * r * r), a, b, epsabs=0.0, epsrel=1e-13)
    return float(v / per_charge)


def _solve_ball_probe_force(eps0, charge, probe, r):
    # Superposition of thin shells of the uniformly charged ball (a radius that the solver chooses itself, 3 cm): each shell outside the probe point
    # acts as a point charge at the centre, and the force is the probe charge times the summed field.
    ball = 0.03
    density = charge / (4.0 / 3.0 * math.pi * ball ** 3)
    field, _ = quad(lambda s: density * 4.0 * math.pi * s * s / (4.0 * math.pi * eps0 * r * r), 0.0, ball, epsabs=0.0, epsrel=1e-13)
    return float(probe * field)


def _solve_foil_capacitance(eps0, kr, w, length, d, v):
    # The charge on the plates: the surface charge kr eps0 V / d (uniform field in the sheet) integrated over the plate by a double quadrature.
    def column(_x):
        value, _ = quad(lambda _y: kr * eps0 * v / d, 0.0, length, epsabs=0.0, epsrel=1e-13)
        return value

    charge, _ = quad(column, 0.0, w, epsabs=0.0, epsrel=1e-13)
    return float(charge)


def _solve_stack_capacitance(eps0, area, t1, k1, t2, k2):
    # The potential difference per unit of D (the same normal displacement in every layer): the integral of 1 / (k eps0) through the stack, layer by layer.
    first, _ = quad(lambda _z: 1.0 / (k1 * eps0), 0.0, t1, epsabs=0.0, epsrel=1e-13)
    second, _ = quad(lambda _z: 1.0 / (k2 * eps0), t1, t1 + t2, epsabs=0.0, epsrel=1e-13)
    return float(area / (first + second))


def _solve_sphere_field_energy(eps0, radius, charge):
    # The energy of the field outside the sphere as a quadrature of eps0 E^2 / 2 over all space beyond its surface.
    value, _ = quad(lambda r: 0.5 * eps0 * (charge / (4.0 * math.pi * eps0 * r * r)) ** 2 * 4.0 * math.pi * r * r, radius, math.inf,
                    epsabs=0.0, epsrel=1e-12)
    return float(value)


def _solve_plate_force(eps0, charge, w, length):
    # The area by a double quadrature, then the force as minus the derivative of the field energy Q^2 s / (2 eps0 A) with respect to the separation s
    # (a central difference about a separation of 2 mm that the solver chooses itself).
    def column(_x):
        value, _ = quad(lambda _y: 1.0, 0.0, length, epsabs=0.0, epsrel=1e-13)
        return value

    area, _ = quad(column, 0.0, w, epsabs=0.0, epsrel=1e-13)

    def energy(s):
        return charge * charge * s / (2.0 * eps0 * area)

    step = 1e-4
    return float((energy(2e-3 + step) - energy(2e-3 - step)) / (2.0 * step))


def _solve_leyden_jar_energy(eps0, kr, a, t, h, v):
    # The wall as a cylindrical capacitor (the potential difference per unit charge per unit length from a quadrature of the field through the glass) and the
    # bottom as a plane capacitor (a quadrature of the surface charge over the disc); the energy is half the total capacitance times V squared.
    wall_per_length, _ = quad(lambda r: 1.0 / (2.0 * math.pi * kr * eps0 * r), a, a + t, epsabs=0.0, epsrel=1e-13)
    wall = h / wall_per_length
    bottom, _ = quad(lambda rho: kr * eps0 / t * 2.0 * math.pi * rho, 0.0, a, epsabs=0.0, epsrel=1e-13)
    return float(0.5 * (wall + bottom) * v * v)


def _solve_liquid_rise(eps0, kl, rho, d, v, g):
    # An energy balance on a column of liquid between plates of a width and a height that the solver chooses (5 cm wide, 30 cm tall): at constant potential
    # difference the upward force on the column is (V^2 / 2) dC/dh, with C(h) = eps0 w ((L - h) + kl h) / d, and it balances the weight rho g w d h.
    width, height = 0.05, 0.30

    def capacitance(h):
        return eps0 * width * ((height - h) + kl * h) / d

    def balance(h):
        step = 1e-6
        force = 0.5 * v * v * (capacitance(h + step) - capacitance(h - step)) / (2.0 * step)
        return force - rho * g * width * d * h

    return float(brentq(balance, 0.0, 0.2, xtol=1e-15, rtol=1e-14))


def _solve_slab_capacitor_energy(eps0, w, length, d, t, charge):
    # The field Q / (eps0 A) exists only in the air; the energy is the integral of eps0 E^2 / 2 over the volume of the two gaps, with the slab at a
    # position that the solver chooses (a third of the clear space from the lower plate).
    area = w * length
    clear = d - t
    lower = clear / 3.0
    density = 0.5 * eps0 * (charge / (eps0 * area)) ** 2
    below, _ = quad(lambda _z: density * area, 0.0, lower, epsabs=0.0, epsrel=1e-13)
    above, _ = quad(lambda _z: density * area, lower + t, d, epsabs=0.0, epsrel=1e-13)
    return float(below + above)


def _solve_twin_line_charge(eps0, a, dist, length, v):
    # Two line charges +-lam sit at the focal lines of the two circular wires (the method of images, at +-f with f^2 = (D/2)^2 - a^2); the potential
    # difference between the wires is the integral of the field along the line of centres from one wire surface to the other, and the capacitance per
    # metre is lam / V for lam = 1.
    f = math.sqrt((dist / 2.0) ** 2 - a * a)
    edge = dist / 2.0 - a

    def field(x):
        return (1.0 / (2.0 * math.pi * eps0)) * (1.0 / (f + x) + 1.0 / (f - x))

    voltage, _ = quad(field, -edge, edge, epsabs=0.0, epsrel=1e-13)
    return float(length * v / voltage)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s421_spherical_capacitor_charge() -> Structure:
    return Structure(
        "S421", "Charge on the inner sphere of a spherical capacitor held at a fixed potential difference", "electromagnetism",
        "concentric_spheres_capacitor_gap_charge_at_fixed_potential_difference_inner_radius_grown",
        (_eps0(),
         _in("a", "length", "mm", "radius of the inner sphere when today's session begins", 20.0, (10.0, 35.0)),
         _in("b", "length", "mm", "inside radius of the outer sphere", 60.0, (45.0, 90.0)),
         _in("V", "voltage", "kV", "potential difference between the spheres", 12.0, (5.0, 20.0)),
         _co("C", "capacitance", "pF", "capacitance of the pair of spheres", "4*pi*eps0*a*b/(b - a)"),
         _co("Q", "charge", "nC", "charge on the whole inner sphere", "C*V")),
        "Q",
        (A_EPS0,
         Assumption("A-gap", "The gap is vacuum, the spheres are concentric, and the potential of the inner sphere is held steady; no spark crosses the gap and the "
                             "wire to the inner sphere disturbs the field negligibly.", "boundary_condition", ("a", "b", "V"))),
        _spec("Two concentric metal spheres form a capacitor. When today's session begins, the inner sphere has a radius of {a} mm, with nothing else fixed to it, and the hollow outer "
              "sphere has an inside radius of {b} mm; the wall of the outer sphere is a solid metal shell, and the gap between the spheres is vacuum. The outer sphere is "
              "earthed, and a steady supply keeps the inner sphere at a potential of {V} kV above earth through a thin wire that enters the outer sphere through "
              "a small hole and disturbs the field negligibly. No spark crosses the gap. Take the permittivity of free space to be {eps0} pF/m.",
              "What charge does the whole inner sphere carry, counting all the metal on it?",
              "charge on the whole inner sphere", "nC",
              "A separate capacitor B in another laboratory holds a charge of {v} {u}, but it is unrelated to these spheres.",
              "A reference capacitor B holds a charge of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the charging.", "W", equivalent="μC",
              formats={"eps0": ".4g"}),
        ("a", 1.3), _solve_spherical_capacitor_charge, 4,
        "the potential difference per unit charge as a quadrature of the field of the charge on the inner sphere across the gap, then Q = V over that, instead of "
        "4 pi eps0 a b V over (b - a)",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "a": 20.0, "b": 60.0, "V": 12.0},
                   {"eps0": 8.854, "a": 25.0, "b": 70.0, "V": 9.0},
                   {"eps0": 8.854, "a": 15.0, "b": 45.0, "V": 15.0},
                   {"eps0": 8.854, "a": 30.0, "b": 80.0, "V": 10.0}))


def s422_resin_ball_force_on_probe() -> Structure:
    return Structure(
        "S422", "Force of a uniformly charged resin ball on a charged probe held outside it", "electromagnetism",
        "uniformly_charged_insulating_ball_field_outside_force_on_small_probe",
        (_eps0(),
         _in("Qb", "charge", "nC", "charge on the resin ball, spread uniformly through its volume", 80.0, (30.0, 200.0)),
         _in("qp", "charge", "nC", "charge on the probe when today's session begins", 20.0, (5.0, 60.0)),
         _in("r", "length", "cm", "distance from the centre of the ball to the centre of the probe", 15.0, (10.0, 20.0)),
         _co("E", "electric_field", "kV/m", "field of the ball at the probe", "Qb/(4*pi*eps0*r**2)"),
         _co("F", "force", "mN", "magnitude of the force on the whole probe", "qp*E")),
        "F",
        (A_EPS0,
         Assumption("A-ball", "The charge of the ball is spread uniformly through its volume and held fixed in the resin, which has the permittivity of free space; the "
                              "whole probe lies outside the ball, and the probe is small enough to be treated as a point charge at its centre, with its own polarisation and "
                              "induced charges negligible and its field not shifting the charge in the ball.",
                    "boundary_condition", ("Qb", "r")),
         Assumption("A-alone", "Nothing else carries charge or conducts near the ball and the probe.", "modelling", ("qp",))),
        _spec("A small ball of insulating resin carries a charge of {Qb} nC, spread uniformly through its volume and held fixed there; for the field the resin has "
              "the permittivity of free space. A small metal probe is held on an insulating "
              "rod with its centre {r} cm from the centre of the ball, so that the whole probe lies outside the ball. When today's session begins, the probe carries a "
              "charge of {qp} nC. The probe is small enough to be treated as a point charge at its centre: its own polarisation and any charges that it induces "
              "are negligible, and its field does not shift the charge in the resin. Nothing else that carries charge or conducts is near. Take the permittivity of free space to be {eps0} pF/m.",
              "What is the magnitude of the electric force on the whole probe, counting every charge on it?",
              "magnitude of the electric force on the whole probe", "mN",
              "A separate probe B in another laboratory feels a force of {v} {u}, but it is unrelated to this ball.",
              "A reference probe B feels a force of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the force.", "W", equivalent="N",
              formats={"eps0": ".4g"}),
        ("qp", 1.3), _solve_ball_probe_force, 4,
        "a superposition of thin shells of the uniformly charged ball, each shell outside the probe point acting as a point charge at the centre, with a ball "
        "radius chosen by the solver, instead of the point-charge field Qb over 4 pi eps0 r squared",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "Qb": 80.0, "qp": 20.0, "r": 15.0},
                   {"eps0": 8.854, "Qb": 120.0, "qp": 10.0, "r": 12.0},
                   {"eps0": 8.854, "Qb": 60.0, "qp": 30.0, "r": 18.0},
                   {"eps0": 8.854, "Qb": 150.0, "qp": 15.0, "r": 14.0}))


def s423_foil_plates_on_polythene() -> Structure:
    return Structure(
        "S423", "Charge on two foil plates on the faces of a polythene sheet held at a fixed potential difference", "electromagnetism",
        "foil_plate_capacitor_on_dielectric_sheet_area_over_thickness_plate_extended",
        (_eps0(),
         _in("kr", "relative_permittivity", "1", "relative permittivity of the polythene", 2.3, (2.0, 2.6)),
         _in("w", "length", "cm", "width of each plate", 8.0, (4.0, 12.0)),
         _in("l", "length", "cm", "length of each plate when today's session begins", 12.0, (6.0, 20.0)),
         _in("d", "length", "mm", "thickness of the polythene sheet", 0.5, (0.2, 1.0)),
         _in("V", "voltage", "V", "potential difference between the plates", 100.0, (20.0, 300.0)),
         _co("C", "capacitance", "pF", "capacitance of the whole capacitor", "kr*eps0*w*l/d"),
         _co("Q", "charge", "nC", "charge on each plate", "C*V")),
        "Q",
        (A_EPS0,
         Assumption("A-plates", "The plates are face to face with their edges aligned and are much wider than the sheet is thick, so the field in the sheet is uniform "
                                "and edge effects are negligible; the sheet is a large one that projects well beyond the foil on every side.", "boundary_condition", ("w", "l", "d")),
         Assumption("A-alone", "Nothing else that conducts is near the plates.", "modelling", ("kr",))),
        _spec("Two rectangular plates of thin aluminium foil lie face to face on the two opposite "
              "faces of a sheet of polythene that is {d} mm thick and has a relative permittivity of {kr}. When today's session begins, each plate is {w} cm wide and "
              "{l} cm long. The edges of the two plates are aligned, the sheet is a large one that projects well beyond the foil on every side, and the plates are much wider than the sheet is thick, so that edge effects are negligible. Nothing else that "
              "conducts is near the plates. A steady supply keeps a potential difference of {V} V between the plates. Take the permittivity of free space to be {eps0} pF/m.",
              "What charge is on each plate, counting all the foil on it?",
              "charge on each plate", "nC",
              "A separate capacitor B in another laboratory holds a charge of {v} {u}, but it is unrelated to these plates.",
              "A reference capacitor B holds a charge of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the charging.", "W", equivalent="μC",
              formats={"eps0": ".4g"}),
        ("l", 1.3), _solve_foil_capacitance, 6,
        "the charge on the plates as a double quadrature of the surface charge kr eps0 V over d across the plate, instead of kr eps0 w l V over d",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "kr": 2.3, "w": 8.0, "l": 12.0, "d": 0.5, "V": 100.0},
                   {"eps0": 8.854, "kr": 2.3, "w": 6.0, "l": 10.0, "d": 0.4, "V": 150.0},
                   {"eps0": 8.854, "kr": 2.4, "w": 10.0, "l": 15.0, "d": 0.6, "V": 80.0},
                   {"eps0": 8.854, "kr": 2.2, "w": 5.0, "l": 9.0, "d": 0.3, "V": 200.0}))


def s424_mica_and_polythene_stack() -> Structure:
    return Structure(
        "S424", "Capacitance of foil plates pressed on a stack of a mica sheet and a polythene sheet", "electromagnetism",
        "plane_capacitor_two_dielectric_layers_in_series_second_layer_thickened",
        (_eps0(),
         _in("A", "area", "cm^2", "area of each plate", 100.0, (50.0, 200.0)),
         _in("t1", "length", "mm", "thickness of the mica sheet", 1.0, (0.5, 2.0)),
         _in("k1", "relative_permittivity", "1", "relative permittivity of the mica", 6.0, (5.0, 7.0)),
         _in("t2", "length", "mm", "thickness of the polythene sheet when today's session begins", 2.0, (1.0, 4.0)),
         _in("k2", "relative_permittivity", "1", "relative permittivity of the polythene", 2.3, (2.0, 2.6)),
         _co("C1", "capacitance", "pF", "capacitance of the mica layer alone between two plates", "k1*eps0*A/t1"),
         _co("C2", "capacitance", "pF", "capacitance of the polythene layer alone between two plates", "k2*eps0*A/t2"),
         _co("C", "capacitance", "pF", "capacitance of the two layers in series", "C1*C2/(C1 + C2)")),
        "C",
        (A_EPS0,
         Assumption("A-stack", "The sheets and the plates fit together with no air between them, the plates stay pressed flat against the two outer faces of the stack, "
                               "and the plates are much wider than the stack is thick, so the field is uniform in each layer and edge effects are negligible.",
                    "boundary_condition", ("A", "t1", "t2")),
         Assumption("A-alone", "Nothing else that conducts is near the plates.", "modelling", ("k1", "k2"))),
        _spec("A capacitor is made of two plates of thin metal foil, each of area {A} cm², pressed flat against the two outer faces of a stack of two sheets that lie one "
              "on the other: a sheet of mica {t1} mm thick, of relative permittivity {k1}, and a sheet of polythene, of relative permittivity {k2}, which, when today's session begins, is "
              "{t2} mm thick. The sheets and the plates fit together with no air between them, the plates stay pressed flat against the "
              "two outer faces of the stack, and they are much wider than the stack is thick, so that edge effects are negligible. Nothing else that conducts is "
              "near the plates. Take the permittivity of free space to be {eps0} pF/m.",
              "What is the capacitance of the capacitor, with every sheet between the plates counted?",
              "capacitance of the capacitor", "pF",
              "A separate capacitor B in another laboratory has a capacitance of {v} {u}, but it is unrelated to this stack.",
              "A reference capacitor B has a capacitance of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the capacitance.", "W", equivalent="nF",
              formats={"eps0": ".4g"}),
        ("t2", 1.3), _solve_stack_capacitance, 6,
        "the plate area over the integral of 1 over (k eps0) through the stack, layer by layer, instead of the series combination of the two layer capacitances",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "A": 100.0, "t1": 1.0, "k1": 6.0, "t2": 2.0, "k2": 2.3},
                   {"eps0": 8.854, "A": 150.0, "t1": 0.8, "k1": 5.5, "t2": 3.0, "k2": 2.4},
                   {"eps0": 8.854, "A": 80.0, "t1": 1.5, "k1": 6.5, "t2": 1.5, "k2": 2.2},
                   {"eps0": 8.854, "A": 120.0, "t1": 0.6, "k1": 5.8, "t2": 2.5, "k2": 2.3}))


def s425_isolated_sphere_energy() -> Structure:
    return Structure(
        "S425", "Energy in the field of a charged metal sphere standing alone in air", "electromagnetism",
        "isolated_charged_metal_sphere_field_energy_via_capacitance_and_potential",
        (_eps0(),
         _in("R", "length", "cm", "radius of the sphere", 15.0, (10.0, 25.0)),
         _in("Q", "charge", "μC", "charge on the sphere when today's session begins", 2.0, (1.0, 4.0)),
         _co("C", "capacitance", "pF", "capacitance of the isolated sphere", "4*pi*eps0*R"),
         _co("V", "voltage", "kV", "potential of the sphere above earth", "Q/C"),
         _co("U", "energy", "mJ", "energy stored in the electric field of the sphere", "Q*V/2")),
        "U",
        (A_EPS0,
         Assumption("A-alone", "The sphere is far from the walls and from every other conductor, so its capacitance is that of an isolated sphere; it is insulated, so its charge "
                               "stays on it unless charge is put on it deliberately, and the air around it does not break down.", "boundary_condition", ("R", "Q"))),
        _spec("A hollow metal sphere of radius {R} cm stands on a tall insulating column in a large hall, far from the walls and from every other conductor, so that it "
              "behaves as an isolated sphere. When today's session begins, the sphere carries a charge of {Q} μC; the sphere is insulated, so no charge leaks away, and its charge changes only when charge is put on it deliberately. The air around the sphere does not "
              "break down. Take the permittivity of free space to be {eps0} pF/m.",
              "How much energy is stored in the electric field of the sphere?",
              "energy stored in the electric field of the sphere", "mJ",
              "A separate sphere B in another laboratory stores {v} {u}, but it is unrelated to this sphere.",
              "A reference sphere B stores {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field.", "W", equivalent="J",
              formats={"eps0": ".4g"}),
        ("Q", 1.3), _solve_sphere_field_energy, 3,
        "the energy of the field outside the sphere as a quadrature of eps0 E squared over 2 over all space beyond its surface, instead of Q squared over "
        "8 pi eps0 R",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "R": 15.0, "Q": 2.0},
                   {"eps0": 8.854, "R": 18.0, "Q": 2.4},
                   {"eps0": 8.854, "R": 12.0, "Q": 1.5},
                   {"eps0": 8.854, "R": 20.0, "Q": 2.8}))


def s426_force_between_charged_plates() -> Structure:
    return Structure(
        "S426", "Force of attraction between two oppositely charged metal plates in air", "electromagnetism",
        "isolated_charged_parallel_plates_attractive_force_charge_squared_over_two_eps0_area_plate_extended",
        (_eps0(),
         _in("Q", "charge", "nC", "magnitude of the charge on each plate", 400.0, (150.0, 700.0)),
         _in("w", "length", "cm", "width of each plate", 20.0, (10.0, 30.0)),
         _in("l", "length", "cm", "length of each plate when today's session begins", 30.0, (15.0, 50.0)),
         _co("A", "area", "cm^2", "area of each plate", "w*l"),
         _co("E", "electric_field", "kV/m", "field in the gap between the plates", "Q/(eps0*A)"),
         _co("F", "force", "mN", "magnitude of the force of attraction between the plates", "Q*E/2")),
        "F",
        (A_EPS0,
         Assumption("A-plates", "The plates are parallel, face to face with their edges aligned, and the gap is small compared with their width and length, so the field "
                                "in the gap is uniform and zero outside; the charges stay on the plates and the air in the gap does not break down.",
                    "boundary_condition", ("Q", "w", "l")),
         Assumption("A-alone", "Nothing else that carries charge or conducts is near the plates.", "modelling", ("Q",))),
        _spec("Two identical rectangular metal plates hang face to face in air, held by insulating "
              "supports a small distance apart, with their edges aligned. When today's session begins, each plate is {w} cm wide and {l} cm long. The gap is small compared with the width and the length of the plates. One plate carries a "
              "charge of {Q} nC and the other an equal charge of the opposite sign, and the charges stay on the plates. The air in the gap does not break down, and nothing else that "
              "carries charge or conducts is near. Take the permittivity of free space to be {eps0} pF/m.",
              "What is the magnitude of the force of attraction between the two plates, counting all the metal on each?",
              "magnitude of the force of attraction between the plates", "mN",
              "A separate pair of plates B in another laboratory attract each other with {v} {u}, but they are unrelated to these plates.",
              "A reference pair of plates B attract each other with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the attraction.", "W", equivalent="N",
              formats={"eps0": ".4g"}),
        ("l", 1.3), _solve_plate_force, 4,
        "the area by a double quadrature and the force as minus the derivative of the field energy Q squared s over 2 eps0 A with respect to the separation s "
        "(a central difference), instead of Q squared over 2 eps0 A",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "Q": 400.0, "w": 20.0, "l": 30.0},
                   {"eps0": 8.854, "Q": 300.0, "w": 15.0, "l": 25.0},
                   {"eps0": 8.854, "Q": 500.0, "w": 25.0, "l": 30.0},
                   {"eps0": 8.854, "Q": 250.0, "w": 12.0, "l": 20.0}))


def s427_leyden_jar_energy() -> Structure:
    return Structure(
        "S427", "Energy stored in a glass jar coated with foil inside and outside and held at a fixed potential difference", "electromagnetism",
        "leyden_jar_cylindrical_wall_plus_plane_bottom_capacitance_energy_coatings_raised",
        (_eps0(),
         _in("kr", "relative_permittivity", "1", "relative permittivity of the glass", 6.0, (4.5, 8.0)),
         _in("a", "length", "cm", "inside radius of the jar", 4.0, (2.5, 6.0)),
         _in("t", "length", "mm", "thickness of the glass in the wall and the bottom", 3.0, (2.0, 5.0)),
         _in("h", "length", "cm", "height of each coating up the wall when today's session begins", 12.0, (6.0, 20.0)),
         _in("V", "voltage", "kV", "potential difference between the two coatings", 8.0, (3.0, 12.0)),
         _co("Cw", "capacitance", "pF", "capacitance of the coated part of the wall", "2*pi*kr*eps0*h/log((a + t)/a)"),
         _co("Cb", "capacitance", "pF", "capacitance of the coated bottom", "kr*eps0*pi*a**2/t"),
         _co("C", "capacitance", "pF", "capacitance of the whole jar", "Cw + Cb"),
         _co("U", "energy", "mJ", "energy stored in the glass of the whole jar", "C*V**2/2")),
        "U",
        (A_EPS0,
         Assumption("A-jar", "The coated wall is a cylindrical capacitor with no end effects at the top of the coatings, the coated bottom is a plane capacitor of the area of "
                             "the inside bottom with no corner effects, the glass has the same thickness in wall and bottom and does not break down, and the potential "
                             "difference between the coatings is held steady; the foil is thin and the wall rises well above the coatings.",
                    "boundary_condition", ("kr", "a", "t", "h", "V"))),
        _spec("A glass jar has a flat bottom and a straight cylindrical wall of inside radius {a} cm. The glass is {t} mm thick everywhere, bottom included, and has a "
              "relative permittivity of {kr}. The jar is coated with thin foil on the inside and on the outside; the two coatings cover the whole of the flat bottom "
              "and rise up the wall to the same height of {h} cm when today's session begins, and the wall of the jar rises well above them. A steady supply keeps "
              "the potential difference between the two coatings at {V} kV, and the glass does not break down. Treat the coated wall as a long cylindrical capacitor "
              "with no end effects at the top of the coatings, and the coated bottom as a plane capacitor with the area of the inside bottom and no corner effects. "
              "Nothing else that conducts is near the jar. Take the permittivity of free space to be {eps0} pF/m.",
              "How much energy is stored in the glass of the whole jar?",
              "energy stored in the glass of the whole jar", "mJ",
              "A separate jar B in another laboratory stores {v} {u}, but it is unrelated to this jar.",
              "A reference jar B stores {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the storage.", "W", equivalent="J",
              formats={"eps0": ".4g"}),
        ("h", 1.3), _solve_leyden_jar_energy, 6,
        "the wall as a cylindrical capacitor from a quadrature of the field through the glass and the bottom as a plane capacitor from a quadrature of the surface "
        "charge over its disc, then half the total capacitance times V squared, instead of the closed forms for the wall and the bottom",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "kr": 6.0, "a": 4.0, "t": 3.0, "h": 12.0, "V": 8.0},
                   {"eps0": 8.854, "kr": 5.0, "a": 5.0, "t": 2.5, "h": 15.0, "V": 6.0},
                   {"eps0": 8.854, "kr": 7.0, "a": 3.0, "t": 3.5, "h": 10.0, "V": 9.0},
                   {"eps0": 8.854, "kr": 5.5, "a": 3.5, "t": 4.0, "h": 8.0, "V": 10.0}))


def s428_insulating_liquid_rise_between_plates() -> Structure:
    return Structure(
        "S428", "Height to which an insulating liquid rises between vertical plates joined to a supply", "electromagnetism",
        "liquid_dielectric_rise_between_charged_plates_constant_voltage_force_balance_second_supply_added",
        (_eps0(),
         _in("kl", "relative_permittivity", "1", "relative permittivity of the liquid", 5.0, (3.0, 7.0)),
         _in("rho", "density", "kg/m^3", "density of the liquid", 1100.0, (800.0, 1400.0)),
         _in("d", "length", "mm", "distance between the plates", 2.0, (1.5, 3.5)),
         _in("V", "voltage", "kV", "potential difference across the plates when today's session begins", 2.5, (1.5, 4.0)),
         _g(),
         _co("E", "electric_field", "kV/m", "field in the gap between the plates", "V/d"),
         _co("u0", "pressure", "Pa", "energy density of the field in the air gap", "eps0*E**2/2"),
         _co("p", "pressure", "Pa", "upward pressure on the liquid between the plates", "(kl - 1)*u0"),
         _co("h", "length", "mm", "height of the liquid between the plates above the level of the bath", "p/(rho*g)")),
        "h",
        (A_EPS0, A_G,
         Assumption("A-rise", "The plates are much wider than the gap and dip into a large open bath; the field is uniform between them, fringing, the meniscus and surface "
                              "tension are neglected, the liquid between the plates has come to rest, its top stays below the upper edges of the plates, the potential "
                              "difference is steady, and no spark crosses the gap.", "boundary_condition", ("kl", "rho", "d", "V"))),
        _spec("Two vertical rectangular metal plates of the same width stand a distance of {d} mm apart, much closer together than their width, with their lower edges "
              "dipping into a large open bath of an insulating liquid of relative permittivity {kl} and density {rho} kg/m³. When today's session begins, a steady supply keeps a potential difference of {V} kV across "
              "the plates. When the height of the liquid is read, the liquid between the plates has come to rest, and its top stays below the upper edges of the plates. Above the liquid the gap holds air, "
              "no spark crosses the gap, and fringing at the edges, the meniscus and surface tension are neglected. Take the permittivity of free space to be {eps0} pF/m "
              "and g = {g} m/s².",
              "By how much does the liquid between the plates stand above the level of the bath?",
              "height of the liquid between the plates above the level of the bath", "mm",
              "A separate liquid B in another laboratory stands {v} {u} high, but it is unrelated to this bath.",
              "A reference liquid B stands {v} {u} high.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the rise.", "W", equivalent="cm",
              formats={"eps0": ".4g", "rho": ".5g"}),
        ("V", 1.3), _solve_liquid_rise, 6,
        "an energy balance on a column of liquid between plates of a width and a height chosen by the solver: the force (V squared over 2) dC/dh at constant potential "
        "difference set equal to the weight rho g w d h, solved for h by a bracketing root finder, instead of (kl - 1) eps0 V squared over 2 rho g d squared",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "kl": 5.0, "rho": 1100.0, "d": 2.0, "V": 2.5, "g": 9.81},
                   {"eps0": 8.854, "kl": 4.0, "rho": 950.0, "d": 2.5, "V": 3.0, "g": 9.81},
                   {"eps0": 8.854, "kl": 6.0, "rho": 1250.0, "d": 1.8, "V": 2.0, "g": 9.81},
                   {"eps0": 8.854, "kl": 3.5, "rho": 900.0, "d": 3.0, "V": 3.5, "g": 9.81}))


def s429_brass_slab_between_charged_plates() -> Structure:
    return Structure(
        "S429", "Energy stored in an isolated charged capacitor with a brass slab between its plates", "electromagnetism",
        "isolated_plane_capacitor_conducting_slab_inserted_clear_of_plates_field_energy_slab_thickened",
        (_eps0(),
         _in("w", "length", "cm", "width of each plate and of the slab", 15.0, (8.0, 25.0)),
         _in("l", "length", "cm", "length of each plate and of the slab", 10.0, (8.0, 20.0)),
         _in("d", "length", "mm", "distance between the plates", 12.0, (8.0, 20.0)),
         _in("t", "length", "mm", "thickness of the slab", 3.0, (1.5, 5.0)),
         _in("Q", "charge", "nC", "magnitude of the charge on each plate when today's session begins", 60.0, (30.0, 120.0)),
         _co("A", "area", "cm^2", "area of each plate", "w*l"),
         _co("s", "length", "mm", "total clear distance in air between the plates and the slab", "d - t"),
         _co("C", "capacitance", "pF", "capacitance of the plates with the slab between them", "eps0*A/s"),
         _co("U", "energy", "μJ", "energy stored in the electric field", "Q**2/(2*C)")),
        "U",
        (A_EPS0,
         Assumption("A-slab", "The plates are much wider than their distance apart, the slab has the area of the plates and lies parallel to them, clear of both and held by "
                              "thin insulating threads; the plates are insulated, so no charge leaks away from them, the field in the air is uniform and zero in the metal, and the air does not "
                              "break down.", "boundary_condition", ("w", "l", "d", "t", "Q"))),
        _spec("Two rectangular metal plates, each {w} cm wide and {l} cm long, are held parallel in air with their edges aligned and a distance of {d} mm apart, much closer "
              "together than their width. When today's session begins, one plate carries a charge of {Q} nC and the other an equal charge of the opposite sign; the plates are insulated, so no charge leaks away, and their charges change only when charge is put on them deliberately. A "
              "brass slab of the same width and length as the plates, {t} mm thick, is held by thin insulating threads parallel to "
              "the plates and between them, clear of both, and it is uncharged. The air does not break down, and nothing else that carries charge or conducts is near. "
              "Take the permittivity of free space to be {eps0} pF/m.",
              "How much energy is stored in the electric field, in all the gaps between the plates and the slab?",
              "energy stored in the electric field", "μJ",
              "A separate capacitor B in another laboratory stores {v} {u}, but it is unrelated to these plates.",
              "A reference capacitor B stores {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the storage.", "W", equivalent="mJ",
              formats={"eps0": ".4g"}),
        ("Q", 1.3), _solve_slab_capacitor_energy, 6,
        "the integral of eps0 E squared over 2 over the volume of the air in the two gaps, with the field Q over eps0 A in the air and zero in the brass and the slab at "
        "a position chosen by the solver, instead of Q squared over 2 C with C = eps0 A over (d - t)",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "w": 15.0, "l": 10.0, "d": 12.0, "t": 3.0, "Q": 60.0},
                   {"eps0": 8.854, "w": 12.0, "l": 12.0, "d": 10.0, "t": 2.0, "Q": 50.0},
                   {"eps0": 8.854, "w": 18.0, "l": 9.0, "d": 14.0, "t": 4.0, "Q": 70.0},
                   {"eps0": 8.854, "w": 10.0, "l": 10.0, "d": 9.0, "t": 2.5, "Q": 40.0}))


def s430_twin_wire_line_charge() -> Structure:
    return Structure(
        "S430", "Charge on one wire of a long twin-wire line held at a fixed potential difference", "electromagnetism",
        "two_parallel_round_wires_capacitance_per_length_inverse_hyperbolic_cosine_charge_line_lengthened",
        (_eps0(),
         _in("a", "length", "mm", "radius of each wire", 1.0, (0.5, 2.5)),
         _in("D", "length", "cm", "distance between the axes of the two wires", 5.0, (3.0, 12.0)),
         _in("l", "length", "m", "length of the line when today's session begins", 2.0, (1.0, 4.0)),
         _in("V", "voltage", "kV", "potential difference between the two wires", 2.0, (0.5, 5.0)),
         _co("x", "ratio", "1", "distance between the axes over the diameter of a wire", "D/(2*a)"),
         _co("Cl", "capacitance_per_length", "pF/m", "capacitance of the line for each metre of its length", "pi*eps0/acosh(x)"),
         _co("C", "capacitance", "pF", "capacitance between the two wires of the whole line", "Cl*l"),
         _co("Q", "charge", "nC", "charge on one wire along the whole line", "C*V")),
        "Q",
        (A_EPS0,
         Assumption("A-line", "The wires are long straight parallel circular cylinders of the same radius, in air treated as vacuum, far from the ground and from every other "
                              "conductor, with a distance between axes much smaller than their length, so end effects are negligible; the potential difference is "
                              "steady and the charges on the two wires are equal and opposite.", "boundary_condition", ("a", "D", "l", "V"))),
        _spec("A pair of long straight bare copper wires, each of radius {a} mm, runs parallel with the axes of the wires {D} cm apart, in air, far from the ground and "
              "from every other conductor. When today's session begins, the line is {l} m long, which is long compared with the distance between the wires, so "
              "that end effects are negligible. A steady supply keeps a potential difference of {V} kV between the two wires, and they carry equal and opposite charges. "
              "Take the permittivity of free space to be {eps0} pF/m.",
              "What is the magnitude of the charge on one wire along the whole line?",
              "magnitude of the charge on one wire along the whole line", "nC",
              "A separate line B in another laboratory holds a charge of {v} {u}, but it is unrelated to these wires.",
              "A reference line B holds a charge of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the charging.", "W", equivalent="μC",
              formats={"eps0": ".4g"}),
        ("l", 1.3), _solve_twin_line_charge, 5,
        "two line charges at the focal lines of the circular wires (the method of images) with the potential difference as a quadrature of their field along the line "
        "of centres between the wire surfaces, instead of pi eps0 l V over arccosh(D / 2a)",
        solver_rel_tol=1e-9,
        instances=({"eps0": 8.854, "a": 1.0, "D": 5.0, "l": 2.0, "V": 2.0},
                   {"eps0": 8.854, "a": 1.5, "D": 8.0, "l": 3.0, "V": 1.5},
                   {"eps0": 8.854, "a": 0.8, "D": 4.0, "l": 1.5, "V": 3.0},
                   {"eps0": 8.854, "a": 2.0, "D": 10.0, "l": 2.5, "V": 1.0}))


ALL = (s421_spherical_capacitor_charge, s422_resin_ball_force_on_probe, s423_foil_plates_on_polythene, s424_mica_and_polythene_stack,
       s425_isolated_sphere_energy, s426_force_between_charged_plates, s427_leyden_jar_energy, s428_insulating_liquid_rise_between_plates,
       s429_brass_slab_between_charged_plates, s430_twin_wire_line_charge)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S421": "introductory", "S422": "introductory", "S423": "introductory", "S424": "intermediate", "S425": "intermediate",
    "S426": "intermediate", "S427": "upper-university", "S428": "upper-university", "S429": "upper-university", "S430": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S421": _plan(
        "S421",
        "The potential difference between the spheres is the integral of the field of the charge on the inner sphere across the gap, which gives the capacitance of "
        "the pair; the charge is then the capacitance times the potential difference.",
        {"C": ("Capacitance of concentric spheres, C = 4 pi eps0 a b / (b - a)",
               "With charge Q on the inner sphere the field in the gap is Q / (4 pi eps0 r^2) and the earthed shell has zero field in its metal, so V = Q (1/a - 1/b) / (4 pi eps0)."),
         "Q": ("Charge from the definition of capacitance, Q = C V", "The supply holds the potential difference steady, so the inner sphere carries the charge that this capacitance needs.")},
        "A thicker inner sphere leaves a narrower gap, so the capacitance and the charge rise; the thickness of the wall of the outer shell does not matter."),
    "S422": _plan(
        "S422",
        "Outside a uniformly charged ball the field is that of its whole charge at its centre (Gauss's law), and the force on the probe is the charge of the probe times "
        "that field. Find the field, then the force.",
        {"E": ("Field outside a uniformly charged ball, E = Qb / (4 pi eps0 r^2)", "A Gaussian sphere through the probe's centre encloses the whole charge of the ball, and the field is radial and equal over it."),
         "F": ("Force on the probe, F = qp E", "The probe is small, so the field of the ball is the same over all of it, and the force is the charge on it times the field.")},
        "The force grows in proportion to the charge on the ball and on the probe and falls as the square of the distance; the radius of the ball does not matter while the probe is outside it."),
    "S423": _plan(
        "S423",
        "The plates and the sheet form a plane capacitor with the polythene between the plates, so the capacitance is the relative permittivity times eps0 times the area "
        "over the thickness, and the charge is the capacitance times the potential difference. Find the capacitance, then the charge.",
        {"C": ("Plane capacitor with a dielectric, C = kr eps0 w l / d", "Each plate is a rectangle of width w and length l, face to face, and the field in the sheet is uniform, so the capacitance is kr times that of the same plates in vacuum."),
         "Q": ("Charge from the definition of capacitance, Q = C V", "The supply holds the potential difference steady, so each plate carries the charge that this capacitance needs.")},
        "The charge is proportional to the area of the foil and to the potential difference and falls as the sheet is made thicker."),
    "S424": _plan(
        "S424",
        "Each sheet and the part of the plates facing it would make a capacitor of its own, and the two layers carry the same charge, so they are in series. Find the "
        "capacitance of each layer between plates of this area, then combine them in series.",
        {"C1": ("Plane capacitor with a dielectric, C1 = k1 eps0 A / t1", "The mica fills a gap of thickness t1 between plates of area A."),
         "C2": ("Plane capacitor with a dielectric, C2 = k2 eps0 A / t2", "The polythene fills a gap of thickness t2 between plates of area A."),
         "C": ("Capacitors in series, 1/C = 1/C1 + 1/C2, so C = C1 C2 / (C1 + C2)", "The same charge is on both sides of each layer, and the potential differences across the layers add.")},
        "The series capacitance is smaller than either layer's capacitance; thickening the polythene lowers it, and it is closer to the capacitance of the thicker layer."),
    "S425": _plan(
        "S425",
        "The sphere is an isolated conductor, so its capacitance is 4 pi eps0 times its radius, its potential is the charge over the capacitance, and the energy in the "
        "field is half the charge times the potential. Find the capacitance, the potential, then the energy.",
        {"C": ("Capacitance of an isolated sphere, C = 4 pi eps0 R", "The sphere is far from every other conductor, so the field outside it is that of a point charge at its centre and V = Q / (4 pi eps0 R)."),
         "V": ("Potential from the definition of capacitance, V = Q / C", "The potential is measured from far away, where it is zero."),
         "U": ("Energy of a charged conductor, U = Q V / 2", "The charge is brought up from zero to Q at a rising potential, so the work is half of Q V; it is stored in the field outside the sphere.")},
        "The energy grows as the square of the charge and falls as the radius rises; doubling the charge makes the energy four times as large."),
    "S426": _plan(
        "S426",
        "The field in the gap of the charged plates is the charge over eps0 times the area. Each plate lies in the field of the other, which is half of it, so the force on "
        "one plate is its charge times half the gap field. Find the area, the field, then the force.",
        {"A": ("Area of a rectangle, A = w l", "Each plate is a rectangle, and the plates are face to face."),
         "E": ("Field between the plates, E = Q / (eps0 A)", "Gauss's law on a box that encloses the inside surface of one plate, with the field uniform in the gap and zero outside."),
         "F": ("Force on one plate, F = Q E / 2", "The field of the other plate alone is E / 2; the plate's own field does not push on itself.")},
        "The force does not depend on how far apart the plates are, while the gap is small, and falls in proportion as the area of the plates is made larger."),
    "S427": _plan(
        "S427",
        "The coated wall is a cylindrical capacitor and the coated bottom is a plane capacitor, both filled with glass and joined between the same two coatings, so the two "
        "capacitances add. The energy is half the total capacitance times the square of the potential difference. Find the capacitance of the wall, of the bottom, "
        "the total and the energy.",
        {"Cw": ("Cylindrical capacitor with a dielectric, Cw = 2 pi kr eps0 h / ln((a + t)/a)", "The field in the glass is lambda / (2 pi kr eps0 r) across the wall, between the radii a and a + t, over the coated height h."),
         "Cb": ("Plane capacitor with a dielectric, Cb = kr eps0 pi a^2 / t", "The bottom is a flat sheet of glass of thickness t between coatings of the area of the inside bottom."),
         "C": ("Parallel capacitors add, C = Cw + Cb", "Both parts are held at the same potential difference between the same two coatings."),
         "U": ("Energy of a capacitor, U = C V^2 / 2", "The supply holds the potential difference at V.")},
        "Raising the coatings adds wall capacitance in proportion to the added height; the bottom is unchanged, so the energy rises in proportion to the total capacitance."),
    "S428": _plan(
        "S428",
        "At a steady potential difference the field pulls the liquid up between the plates until the weight of the column balances the pull. The pull per unit area is the "
        "difference of the field energy densities in liquid and in air. Find the field, the energy density in air, the pressure and the height.",
        {"E": ("Field in the gap, E = V / d", "The plates are close together compared with their width, so the field is uniform."),
         "u0": ("Energy density of the field in the air gap, u0 = eps0 E^2 / 2", "The same E holds in air and in the liquid, because the potential difference is held and the gap is the same."),
         "p": ("Pressure on the liquid, p = (kl - 1) u0", "Filling a height h of the gap with liquid raises the capacitance by (kl - 1) eps0 w h / d, and at constant potential difference the force is (V^2 / 2) dC/dh."),
         "h": ("Balance of the pull and the weight, p = rho g h", "The pull on the column of cross-section w d equals p w d, and the weight of the column is rho g w d h, so the width cancels.")},
        "The rise grows as the square of the potential difference and as kl - 1, falls as the square of the gap, and does not depend on the width of the plates."),
    "S429": _plan(
        "S429",
        "The charge on the plates is fixed and the slab is a conductor with no field inside it, so only the air gaps hold field, and their total thickness is the distance "
        "between the plates less the thickness of the slab. Find the area, the clear distance, the capacitance and the energy.",
        {"A": ("Area of a rectangle, A = w l", "Each plate, and the slab, has the width and the length stated."),
         "s": ("Clear distance in air, s = d - t", "The field is zero inside the brass, so only the two gaps count, and their sum does not depend on where the slab sits."),
         "C": ("Capacitance with the slab, C = eps0 A / s", "The slab leaves two capacitors in series, of gaps s1 and s2 with s1 + s2 = s, so the total is eps0 A / s."),
         "U": ("Energy at fixed charge, U = Q^2 / (2 C)", "The charge on the plates is fixed, so the energy is Q^2 over twice the capacitance.")},
        "A thicker slab leaves less clear air, so the capacitance rises and the energy at the fixed charge falls; where the slab sits between the plates does not matter."),
    "S430": _plan(
        "S430",
        "For two long parallel round wires the potential difference needs the exact field of circular conductors: the capacitance for each metre is pi eps0 over the inverse "
        "hyperbolic cosine of the distance between axes over the diameter. Find that ratio, the capacitance for each metre, the capacitance of the line and the charge.",
        {"x": ("Ratio of the distance between the axes to the diameter, x = D / (2 a)", "Both wires have the same radius a and their axes are D apart."),
         "Cl": ("Capacitance of two parallel round wires per unit length, Cl = pi eps0 / arccosh(x)", "The equipotentials of two opposite line charges are circles, so the surfaces of the wires coincide with equipotentials of line charges at the focal lines."),
         "C": ("Capacitance of the whole line, C = Cl l", "The line is long, so the capacitance is proportional to its length."),
         "Q": ("Charge on one wire, Q = C V", "The two wires carry equal and opposite charges and the supply holds V between them.")},
        "The charge grows in proportion to the length of the line and the potential difference; pulling the wires closer together raises it."),
}
