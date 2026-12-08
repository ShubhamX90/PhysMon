"""M500 phase 4, batch b02: ten new DECOY-v2 structures S411 to S420 in electromagnetism (the inductance of a long solenoid, the emf of a rod
turned in a field, the net force on a wire bent into a semicircle with two straight leads, the emf in a pickup coil inside a solenoid whose
current is ramped, the magnetic energy stored in a coaxial cable, the distance in which a copper frame is stopped by the edge of a field, the
time for an eddy-current brake on a copper disc to slow it, the rise time of the current in a solenoid on a battery, the swing of a rod
kicked by a pulse of current in a field, the deflection of a mirror galvanometer hung on a quartz fibre), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p3_em.py` and `lib_m250p4_b01.py`: a typed graph of
input and computed nodes, an independently coded numeric solver (an energy integral over the interior of the solenoid; an integral of the
velocity cross the field along the rod; an integral of the current element cross the field along the whole wire; a flux integral over the
pickup turns; an energy integral over the gap of the cable; a two-stage differential equation for the slide down a ramp and the braking in the
field; a torque integral and a spin-down differential equation with a stopping event for the disc; a differential equation for the current in
the coil circuit with a stopping event; a pendulum differential equation with a turning-point event; a torsion integral over the fibre with a
root of the torque balance), four numeric instantiations and a relevant edit that moves the answer. Every stated physical constant (g, mu0)
is an input node with provenance "assumed". Every answer-deciding condition (steady currents, uniform fields, no magnetic material, thin
wires, negligible self-inductance where it is neglected, no friction) is stated in the base context; the role quantities of the v2.1 specs
are in `roles_m250p4_b02.py`. No numeral appears in a context except as an input node.

Magnetostatics: S413 (net force on a bent wire), S415 (energy in a coaxial cable), S420 (galvanometer coil on a fibre). Induction: S412
(rod turned in a field), S414 (pickup coil in a solenoid), S416 (frame entering a field). Inductance: S411, S418. Eddy-current braking: S416,
S417. Force on a current pulse: S419.

Units that `dimensions.py` does not list (microhenry, gigapascal, nanoohm metre) are registered below, once, before any node is built.

Level: S411, S412, S413 introductory; S414, S415, S416 intermediate (three relations); S417, S418, S419, S420 upper-university.
Relations (computed nodes): S411 2, S412 2, S413 2, S414 3, S415 3, S416 3, S417 5, S418 5, S419 4, S420 5.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    henry = dm.dim(M=1, L=2, T=-2, I=-2)
    pascal = dm.dim(M=1, L=-1, T=-2)
    ohm_metre = dm.dim(M=1, L=3, T=-3, I=-2)
    extra = (("μH", henry, 1e-6), ("GPa", pascal, 1e9), ("nΩ*m", ohm_metre, 1e-9))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


def _mu0() -> object:
    return _in("mu0", "permeability", "T*m/A", "permeability of free space, a stated constant", 1.2566e-6, (1.25e-6, 1.26e-6),
               provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))
A_MU0 = Assumption("A-mu0", "mu0 is the permeability of free space with the stated value; there is no magnetic material.", "modelling", ("mu0",))

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_solenoid_inductance(mu0, n, r, length):
    # The magnetic energy of the interior for a unit current, by a double quadrature of B^2 / (2 mu0) over radius and length, then L = 2 U / I^2.
    current = 1.0
    field = mu0 * n * current
    per_length, _ = quad(lambda rho: field * field / (2.0 * mu0) * 2.0 * math.pi * rho, 0.0, r, epsabs=0.0, epsrel=1e-13)
    energy, _ = quad(lambda _x: per_length, 0.0, length, epsabs=0.0, epsrel=1e-13)
    return float(2.0 * energy / current ** 2)


def _solve_rod_emf(b, omega, length):
    # The emf as the line integral of (v cross B) along the rod, with the local speed omega * rho.
    value, _ = quad(lambda rho: omega * rho * b, 0.0, length, epsabs=0.0, epsrel=1e-13)
    return float(value)


def _solve_bent_wire_force(b, s, current):
    # The vector sum of I dl cross B along the whole wire (a lead, the semicircle, a lead), each piece by quadrature; the leads have a length that
    # the solver chooses itself, because the net force does not depend on it.
    a = s / math.pi
    lead = 0.173
    field = np.array([0.0, 0.0, b])

    def piece(position, tangent, lo, hi):
        total = np.zeros(3)
        for axis in (0, 1):
            def component(t, axis=axis):
                dl = np.array([tangent(t)[0], tangent(t)[1], 0.0])
                return float(np.cross(dl, field)[axis])
            total[axis], _ = quad(component, lo, hi, epsabs=1e-12, epsrel=1e-12)
        return current * total

    lead_in = piece(None, lambda t: (0.0, 1.0), -lead, 0.0)  # up the left lead, y from -lead to 0
    arc = piece(None, lambda t: (-a * math.sin(t), a * math.cos(t)), math.pi, 0.0)  # over the top from left to right
    lead_out = piece(None, lambda t: (0.0, 1.0), 0.0, -lead)  # down the right lead
    return float(np.linalg.norm(lead_in + arc + lead_out))


def _solve_pickup_emf(mu0, n, wire, r2, current, dt):
    # The turns from the wire length and the circumference, the flux through one turn as a quadrature of the uniform field over the disc of the
    # turn, and the emf as the number of turns times the rate of change of that flux over the steady ramp.
    turns = wire / (2.0 * math.pi * r2)
    flux, _ = quad(lambda rho: mu0 * n * current * 2.0 * math.pi * rho, 0.0, r2, epsabs=0.0, epsrel=1e-13)
    return float(turns * flux / dt)


def _solve_coax_energy(mu0, length, a, b, current):
    # The magnetic energy as the quadrature of B^2 / (2 mu0) over the shells of the gap, with B = mu0 I / (2 pi r) from Ampere's law.
    value, _ = quad(lambda r: (mu0 * current / (2.0 * math.pi * r)) ** 2 / (2.0 * mu0) * 2.0 * math.pi * r * length, a, b, epsabs=0.0, epsrel=1e-13)
    return float(value)


def _solve_frame_penetration(g, h, m, b, w, resistance):
    # Two stages as differential equations: the slide down a frictionless ramp of an angle that the solver chooses (30 degrees), stopped by an
    # event at the drop h; then the braking, m dv/dt = -(B w)^2 v / R, integrated until the speed is negligible.
    slope = math.radians(30.0)

    def down(_t, y):
        return [y[1], g * math.sin(slope)]

    def foot(_t, y):
        return y[0] - h / math.sin(slope)

    foot.terminal = True
    first = solve_ivp(down, (0.0, 1.0e3), [0.0, 0.0], events=foot, method="DOP853", rtol=1e-12, atol=1e-12)
    speed = float(first.y_events[0][0][1])
    drag = (b * w) ** 2 / resistance

    def brake(_t, y):
        return [y[1], -drag * y[1] / m]

    sol = solve_ivp(brake, (0.0, 80.0 * m / drag), [0.0, speed], method="DOP853", rtol=1e-12, atol=1e-14)
    return float(sol.y[0][-1])


def _solve_disc_brake_time(b, a, mass, rho, wire, area, fraction):
    # The torque coefficient from two radial quadratures (the emf per unit angular speed, then the torque of the current on each radial element), the
    # resistance of the wire, and the spin-down as a differential equation stopped by an event at the stated fraction of the first speed.
    resistance = rho * wire / area
    emf_per_omega, _ = quad(lambda r: b * r, 0.0, a, epsabs=0.0, epsrel=1e-13)
    torque_per_current, _ = quad(lambda r: b * r, 0.0, a, epsabs=0.0, epsrel=1e-13)
    coefficient = torque_per_current * emf_per_omega / resistance
    inertia = 0.5 * mass * a * a
    omega0 = 50.0

    def rhs(_t, y):
        return [-coefficient * y[0] / inertia]

    def target(_t, y):
        return y[0] - fraction * omega0

    target.terminal = True
    sol = solve_ivp(rhs, (0.0, 1.0e6), [omega0], events=target, method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.t_events[0][0])


def _solve_rl_rise_time(mu0, n, r, length, rho, area_wire, series, fraction):
    # The inductance as the number of turns times the flux of one turn (a quadrature of the interior field), the resistance of the winding from the
    # length of wire in its turns, then the current as a differential equation for a unit emf, stopped by an event at the stated fraction of its
    # final value.
    turns = n * length
    flux, _ = quad(lambda rho_r: mu0 * n * 2.0 * math.pi * rho_r, 0.0, r, epsabs=0.0, epsrel=1e-13)
    inductance = turns * flux
    resistance = rho * turns * 2.0 * math.pi * r / area_wire + series
    emf = 1.0

    def rhs(_t, y):
        return [(emf - resistance * y[0]) / inductance]

    def event(_t, y):
        return y[0] - fraction * emf / resistance

    event.terminal = True
    sol = solve_ivp(rhs, (0.0, 1.0e3 * inductance / resistance), [0.0], events=event, method="DOP853", rtol=1e-12, atol=1e-14)
    return float(sol.t_events[0][0])


def _solve_pulse_swing_angle(g, b, current, length, dt, mass, wire):
    # The impulse of the magnetic force on the rod during the pulse gives the first speed; the swing is then the pendulum differential equation of the
    # rod on its wires, stopped at the turning point.
    speed = b * current * length * dt / mass

    def rhs(_t, y):
        return [y[1], -(g / wire) * math.sin(y[0])]

    def turning(_t, y):
        return y[1]

    turning.terminal = True
    turning.direction = -1
    sol = solve_ivp(rhs, (0.0, 1.0e3), [0.0, speed / wire], events=turning, method="DOP853", rtol=1e-12, atol=1e-13)
    return float(sol.y_events[0][0][0])


def _solve_galvanometer_angle(wire, b, height, width, current, shear, radius, fibre):
    # The turns from the wire length and the perimeter of one turn, the torsion constant of the fibre as a quadrature of the shear stress torque over its
    # cross-section (G r'^2 times r' dr' times 2 pi, over the length), then the angle as the root of the torque balance between the magnetic torque of the
    # coil and the torque of the twisted fibre.
    turns = wire / (2.0 * (height + width))
    kappa, _ = quad(lambda rr: shear * rr * rr * 2.0 * math.pi * rr / fibre, 0.0, radius, epsabs=0.0, epsrel=1e-13)
    area = height * width

    def balance(theta):
        return turns * b * area * current - kappa * theta

    return float(brentq(balance, 0.0, 1.0e12, xtol=1e-14, rtol=1e-14))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s411_solenoid_self_inductance() -> Structure:
    return Structure(
        "S411", "Self-inductance of a long solenoid wound on a plastic tube", "electromagnetism", "long_air_core_solenoid_self_inductance_n2_area_length",
        (_mu0(),
         _in("n", "turns_per_length", "1/m", "turns in each metre of the winding", 1200.0, (400.0, 4000.0)),
         _in("r", "length", "cm", "radius of the tube and of every turn", 2.5, (1.0, 6.0)),
         _in("l", "length", "cm", "length of the winding when today's session begins", 60.0, (30.0, 120.0)),
         _co("A", "area", "cm^2", "cross-section of the tube", "pi*r**2"),
         _co("L", "inductance", "mH", "self-inductance of the whole winding", "mu0*n**2*A*l")),
        "L",
        (A_MU0,
         Assumption("A-long", "The solenoid is long compared with its radius, so the field is uniform inside it and zero outside and end effects are negligible; "
                              "the turns are evenly spaced and every turn has the radius of the tube.", "boundary_condition", ("n", "r", "l"))),
        _spec("A long straight solenoid is wound in a single close layer of thin wire on a hollow plastic tube of radius {r} cm, with {n} turns in each metre "
              "of its length and the turns evenly spaced. When today's session begins, the winding is {l} cm long, and it is long compared with the radius of the "
              "tube, so that end effects are negligible; the wire is thin enough that every turn has the radius of the tube. There is no magnetic material in or "
              "near the solenoid. Take the permeability of free space to be {mu0} T m/A.",
              "What is the self-inductance of the whole winding, counting every turn between its two ends?",
              "self-inductance of the whole winding", "mH",
              "A separate coil B in another laboratory has an inductance of {v} {u}, but it is unrelated to this solenoid.",
              "A reference coil B has an inductance of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the winding.", "W", equivalent="H",
              formats={"mu0": ".5g", "n": ".4g"}),
        ("l", 1.3), _solve_solenoid_inductance, 4,
        "the magnetic energy of the interior for a unit current as a double quadrature of B squared over 2 mu0 over radius and length, then L = 2 U / I squared, "
        "instead of mu0 n squared times the area times the length",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "n": 1200.0, "r": 2.5, "l": 60.0},
                   {"mu0": 1.2566e-6, "n": 900.0, "r": 3.0, "l": 45.0},
                   {"mu0": 1.2566e-6, "n": 1500.0, "r": 2.0, "l": 80.0},
                   {"mu0": 1.2566e-6, "n": 1000.0, "r": 3.5, "l": 55.0}))


def s412_rod_turned_in_field() -> Structure:
    return Structure(
        "S412", "Potential difference between the ends of a rod turned in a uniform magnetic field", "electromagnetism",
        "rod_turned_about_one_end_in_uniform_field_motional_emf",
        (_in("B", "magnetic_field", "mT", "flux density of the field between the pole faces", 200.0, (60.0, 400.0)),
         _in("n", "angular_frequency", "rpm", "rate at which the rod turns", 300.0, (120.0, 600.0)),
         _in("L", "length", "cm", "length of the rod when today's session begins", 8.0, (5.0, 11.0)),
         _co("v", "speed", "m/s", "speed of the free end of the rod", "n*L"),
         _co("V", "voltage", "mV", "potential difference between the axle end and the free end of the whole rod", "B*L*v/2")),
        "V",
        (Assumption("A-field", "The field is uniform and vertical between the pole faces, zero outside them, and steady; it covers the whole circle that the rod sweeps.",
                    "boundary_condition", ("B", "L")),
         Assumption("A-rod", "The rod is thin, straight and uniform, a good conductor, and turns at a constant rate about the axle at one end; the voltmeter draws "
                             "negligible current, so the potential difference equals the induced emf and the contacts add no emf.", "modelling", ("n", "L"))),
        _spec("A thin straight metal rod is pivoted at one end on a vertical axle and turned at a constant rate of "
              "{n} rpm in a horizontal plane. When today's session begins, the rod is {L} cm long. The field of a magnet, steady, uniform and vertical, fills the gap between its two circular pole faces, which "
              "are centred on the axle, and is zero outside them; the flux density in the gap is {B} mT, and the gap covers the whole circle that the rod "
              "sweeps. A voltmeter that draws negligible current is joined to the two ends of the rod by sliding contacts and leads that generate no emf of "
              "their own.",
              "What potential difference does the voltmeter read between the axle end and the free end of the whole rod?",
              "potential difference between the axle end and the free end of the whole rod", "mV",
              "A separate rod B in another laboratory shows a potential difference of {v} {u}, but it is unrelated to this rod.",
              "A reference rod B shows a potential difference of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="V"),
        ("L", 1.3), _solve_rod_emf, 3,
        "the line integral of the local speed times B along the rod as a quadrature, instead of B omega L squared over 2",
        solver_rel_tol=1e-9,
        instances=({"B": 200.0, "n": 300.0, "L": 8.0},
                   {"B": 150.0, "n": 240.0, "L": 10.0},
                   {"B": 260.0, "n": 180.0, "L": 7.0},
                   {"B": 120.0, "n": 360.0, "L": 9.0}))


def s413_bent_wire_net_force() -> Structure:
    return Structure(
        "S413", "Net force on a wire bent into a semicircle with two straight leads in a uniform field", "electromagnetism",
        "bent_current_wire_net_force_end_to_end_chord_uniform_field",
        (_in("B", "magnetic_field", "mT", "flux density of the field", 120.0, (50.0, 300.0)),
         _in("s", "length", "cm", "length of the semicircular part of the wire along its arc", 31.0, (20.0, 60.0)),
         _in("I", "current", "A", "current in the wire", 8.5, (2.0, 20.0)),
         _co("a", "length", "cm", "radius of the semicircular part", "s/pi"),
         _co("F", "force", "mN", "magnitude of the net force on the whole wire", "2*B*I*a")),
        "F",
        (Assumption("A-field", "The field is uniform and steady, perpendicular to the plane of the wire, and acts over the whole wire including its leads; the "
                               "wires that bring the current to the free ends of the leads lie outside the field.", "boundary_condition", ("B",)),
         Assumption("A-shape", "The wire is held in shape: a semicircle of the stated arc length with two straight, parallel leads of equal length at right "
                               "angles to its diameter, all in one plane.", "modelling", ("s",))),
        _spec("A flexible metal wire is held in shape by a plastic support in a single plane, and when today's session begins it carries a steady current of {I} A. Its middle part is a "
              "semicircle whose length along the arc is {s} cm. From the two ends of the semicircle the wire continues as two straight leads of equal "
              "length, parallel to each other, at right angles to the diameter of the semicircle and running away from the side on which the arc bulges. "
              "The plane of the wire is perpendicular to a uniform steady magnetic field of {B} mT that acts on the whole of the wire, leads included; the "
              "wires that bring the current to the free ends of the leads lie outside the field and are not counted as part of this wire.",
              "What is the magnitude of the net magnetic force on the whole wire, leads included?",
              "magnitude of the net magnetic force on the whole wire", "mN",
              "A separate wire B in another laboratory feels a force of {v} {u}, but it is unrelated to this wire.",
              "A reference wire B feels a force of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the force.", "W", equivalent="N"),
        ("I", 1.5), _solve_bent_wire_force, 3,
        "the vector sum of the current element cross the field, I dl x B, along the leads and the semicircle by quadrature with a lead length chosen by the "
        "solver, instead of the end-to-end chord 2 a times B I",
        solver_rel_tol=1e-9,
        instances=({"B": 120.0, "s": 31.0, "I": 8.5},
                   {"B": 90.0, "s": 40.0, "I": 12.0},
                   {"B": 150.0, "s": 25.0, "I": 6.0},
                   {"B": 70.0, "s": 50.0, "I": 15.0}))


def s414_pickup_coil_in_solenoid() -> Structure:
    return Structure(
        "S414", "Emf in a pickup coil near the middle of a solenoid whose current is ramped", "electromagnetism",
        "pickup_coil_inside_long_solenoid_mutual_inductance_emf_linear_current_ramp",
        (_mu0(),
         _in("n", "turns_per_length", "1/m", "turns in each metre of the solenoid", 800.0, (300.0, 2000.0)),
         _in("Lw", "length", "m", "length of wire in the pickup coil when today's session begins", 6.0, (3.0, 10.0)),
         _in("r2", "length", "cm", "radius of every turn of the pickup coil", 1.8, (1.0, 2.5)),
         _in("Ifin", "current", "A", "current in the solenoid at the end of the ramp", 4.0, (1.0, 8.0)),
         _in("dt", "time", "ms", "time over which the current rises steadily from zero", 25.0, (10.0, 60.0)),
         _co("N2", "count", "1", "number of turns of the pickup coil", "Lw/(2*pi*r2)"),
         _co("M", "inductance", "mH", "mutual inductance between the solenoid and the whole pickup coil", "mu0*n*N2*pi*r2**2"),
         _co("emf", "voltage", "mV", "emf induced in the whole pickup coil during the ramp", "M*Ifin/dt")),
        "emf",
        (A_MU0,
         Assumption("A-inside", "The pickup coil is short, coaxial with the solenoid, near its middle and wholly inside it, so every turn links the uniform field "
                                "mu0 n I of the long solenoid; the ramp is steady so the emf is constant.", "boundary_condition", ("n", "r2", "Ifin", "dt")),
         Assumption("A-thin", "The wire is thin and close-wound in turns of one radius; the voltmeter draws negligible current.", "modelling", ("Lw", "r2"))),
        _spec("A long straight solenoid is wound in a single close layer on a plastic tube, with {n} turns in each metre of its length. It is much longer than "
              "its radius. A pickup coil lies near its middle, coaxial with it and wholly inside it, far from both ends. When today's session begins, the pickup coil is "
              "close-wound from {Lw} m of thin insulated wire, in circular turns of radius {r2} cm laid side by side along the axis, "
              "so that the coil is short compared with the solenoid. The current in the solenoid rises steadily from zero to {Ifin} A in {dt} ms. There is no "
              "magnetic material in or near either winding, and a voltmeter that draws negligible current is joined to the ends of the pickup coil. Take the "
              "permeability of free space to be {mu0} T m/A.",
              "What emf is induced in the whole pickup coil while the current rises?",
              "emf induced in the whole pickup coil", "mV",
              "A separate coil B in another laboratory has an emf of {v} {u}, but it is unrelated to this pickup coil.",
              "A reference coil B has an emf of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the induction.", "W", equivalent="V",
              formats={"mu0": ".5g", "n": ".4g"}),
        ("Lw", 1.3), _solve_pickup_emf, 6,
        "the number of turns from the wire length, the flux of one turn as a quadrature of the uniform field over its disc and the emf as the number of turns "
        "times the flux over the ramp time, instead of the mutual inductance mu0 n N pi r squared times dI/dt",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "n": 800.0, "Lw": 6.0, "r2": 1.8, "Ifin": 4.0, "dt": 25.0},
                   {"mu0": 1.2566e-6, "n": 1000.0, "Lw": 5.0, "r2": 1.5, "Ifin": 3.0, "dt": 20.0},
                   {"mu0": 1.2566e-6, "n": 600.0, "Lw": 8.0, "r2": 2.0, "Ifin": 5.0, "dt": 40.0},
                   {"mu0": 1.2566e-6, "n": 900.0, "Lw": 4.5, "r2": 1.2, "Ifin": 2.5, "dt": 15.0}))


def s415_coaxial_cable_magnetic_energy() -> Structure:
    return Structure(
        "S415", "Magnetic energy stored in the gap of a coaxial cable that carries a steady current", "electromagnetism",
        "coaxial_cable_gap_magnetic_energy_inductance_per_length_ampere_law",
        (_mu0(),
         _in("l", "length", "m", "length of the cable when today's session begins", 3.5, (1.0, 8.0)),
         _in("a", "length", "mm", "radius of the inner conductor", 1.2, (0.5, 2.5)),
         _in("b", "length", "mm", "radius of the outer conductor", 4.8, (3.0, 9.0)),
         _in("I", "current", "A", "current along the inner conductor, returning along the outer one", 25.0, (5.0, 60.0)),
         _co("lnr", "ratio", "1", "natural logarithm of the ratio of the two radii", "log(b/a)"),
         _co("Lc", "inductance", "μH", "inductance of the whole cable from the field in its gap", "mu0*l*lnr/(2*pi)"),
         _co("W", "energy", "μJ", "magnetic energy stored in the gap of the whole cable", "Lc*I**2/2")),
        "W",
        (A_MU0,
         Assumption("A-gap", "The gap between the conductors is vacuum; the current is steady and the same at every point of the cable; the field in the gap is "
                             "azimuthal, mu0 I / (2 pi r), and the field outside the outer conductor is zero.", "boundary_condition", ("a", "b", "I")),
         Assumption("A-energy", "Only the field in the gap between the two conductors is counted; the field inside the inner conductor is not part of the question.",
                    "modelling", ("a",))),
        _spec("A long straight coaxial cable has a solid inner conductor of radius {a} mm and a thin outer conductor of radius {b} mm, with vacuum between "
              "them. When today's session begins, the cable is {l} m long. A steady current of {I} A runs along the inner conductor and returns along the outer "
              "one, and it is the same at every point of the cable. There is no magnetic material in or near the cable. Take the permeability of free space to "
              "be {mu0} T m/A.",
              "How much energy is stored in the magnetic field in the gap between the inner and the outer conductor over the whole cable?",
              "magnetic energy stored in the gap of the whole cable", "μJ",
              "A separate cable B in another laboratory stores {v} {u}, but it is unrelated to this cable.",
              "A reference cable B stores {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the field.", "W", equivalent="mJ",
              formats={"mu0": ".5g"}),
        ("l", 1.5), _solve_coax_energy, 5,
        "the energy as a quadrature of B squared over 2 mu0 over the cylindrical shells of the gap, with B from Ampere's law, instead of mu0 l ln(b/a) I squared "
        "over 4 pi",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "l": 3.5, "a": 1.2, "b": 4.8, "I": 25.0},
                   {"mu0": 1.2566e-6, "l": 5.0, "a": 1.0, "b": 5.0, "I": 18.0},
                   {"mu0": 1.2566e-6, "l": 2.4, "a": 1.5, "b": 6.0, "I": 32.0},
                   {"mu0": 1.2566e-6, "l": 4.2, "a": 0.9, "b": 4.5, "I": 22.0}))


def s416_frame_stopped_by_field_edge() -> Structure:
    return Structure(
        "S416", "Distance a copper frame travels into a magnetic field before it comes to rest", "electromagnetism",
        "sliding_frame_enters_field_edge_motional_emf_linear_drag_stopping_distance",
        (_g(),
         _in("h", "length", "cm", "height of the centre of mass of the frame above the track at release", 12.0, (6.0, 25.0)),
         _in("m", "mass", "g", "mass of the frame when today's session begins, with nothing else fixed to it", 85.0, (40.0, 200.0)),
         _in("B", "magnetic_field", "mT", "flux density of the field", 700.0, (300.0, 1200.0)),
         _in("w", "length", "cm", "width of the frame, the length of its leading side", 8.0, (4.0, 12.0)),
         _in("Rf", "resistance", "mΩ", "total resistance of the wire of the frame", 3.0, (1.0, 8.0)),
         _co("v0", "speed", "m/s", "speed of the frame when it reaches the edge of the field", "sqrt(2*g*h)"),
         _co("kd", "mass_flow_rate", "kg/s", "constant in the magnetic drag force, drag = kd v", "B**2*w**2/Rf"),
         _co("x", "length", "cm", "distance the leading side travels into the field before the frame is at rest", "m*v0/kd")),
        "x",
        (A_G,
         Assumption("A-drag", "Only the leading side is in the field while the frame is stopping; the emf B w v drives a current B w v / Rf through the frame, so the "
                              "force on the leading side is (B w)^2 v / Rf, opposite to the motion; the forces on the sides parallel to the motion cancel; the "
                              "self-inductance is negligible.", "modelling", ("B", "w", "Rf")),
         Assumption("A-slide", "The ramp and the track are smooth and insulating, the frame slides without friction and without turning, and air resistance is "
                               "neglected; the field begins at a sharp straight edge across the track, extends across the whole width of the frame and beyond the "
                               "stopping point; the trailing side of the frame is outside the field when the frame comes to rest.", "boundary_condition",
                    ("g", "h", "m"))),
        _spec("A rectangular frame of copper wire is {w} cm wide, with a total resistance of {Rf} mΩ. When today's session begins, nothing else is fixed to the "
              "frame, and its mass is {m} g. It is released from rest on a smooth insulating ramp with its centre of mass {h} cm above a smooth horizontal insulating track, slides "
              "down the ramp and then along the track without friction and without turning, with its leading side, one of the two sides of its width, at right angles to "
              "the track, and air resistance is ignored. Across the track there is a sharp straight edge, beyond which a steady uniform magnetic field of "
              "{B} mT, perpendicular to the plane of the frame, extends over the whole width of the frame and far beyond the point where the frame stops. The "
              "frame is long enough in the direction of travel that its trailing side is still outside the field when the frame has come to rest. The "
              "self-inductance of the frame is negligible. Take g = {g} m/s².",
              "How far has the leading side of the frame travelled into the field when the frame has come to rest?",
              "distance the leading side of the frame has travelled into the field", "cm",
              "A separate frame B on another track comes to rest after {v} {u}, but it is unrelated to this frame.",
              "A reference frame B comes to rest after {v} {u} in the field.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sliding.", "W", equivalent="m"),
        ("m", 1.3), _solve_frame_penetration, 6,
        "two differential equations: the slide down a ramp of an angle chosen by the solver, stopped by an event at the drop h, then the braking m dv/dt = -(B w)^2 v "
        "/ R integrated until the speed is negligible, instead of m sqrt(2 g h) R / (B w)^2",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "h": 12.0, "m": 85.0, "B": 700.0, "w": 8.0, "Rf": 3.0},
                   {"g": 9.81, "h": 10.0, "m": 70.0, "B": 650.0, "w": 7.0, "Rf": 2.5},
                   {"g": 9.81, "h": 14.0, "m": 110.0, "B": 800.0, "w": 9.0, "Rf": 4.0},
                   {"g": 9.81, "h": 9.0, "m": 95.0, "B": 600.0, "w": 6.0, "Rf": 1.8}))


def s417_eddy_current_brake_disc() -> Structure:
    return Structure(
        "S417", "Time for an eddy-current brake on a conducting disc to slow it to a fraction of its speed", "electromagnetism",
        "conducting_disc_in_uniform_field_with_load_wire_exponential_spin_down_time_to_fraction",
        (_in("B", "magnetic_field", "mT", "flux density of the field over the disc", 900.0, (400.0, 1400.0)),
         _in("a", "length", "cm", "radius of the disc", 12.0, (6.0, 14.0)),
         _in("M", "mass", "kg", "mass of the disc", 0.80, (0.2, 1.5)),
         _in("rho", "resistivity", "nΩ*m", "resistivity of the wire", 17.0, (15.0, 20.0)),
         _in("lw", "length", "m", "length of the wire when today's session begins", 1.2, (0.5, 2.5)),
         _in("Aw", "area", "mm^2", "cross-section of the wire", 0.5, (0.3, 1.0)),
         _in("f", "ratio", "1", "fraction of its first angular speed to which the disc slows", 0.25, (0.05, 0.6)),
         _co("Rl", "resistance", "Ω", "resistance of the wire", "rho*lw/Aw"),
         _co("J", "moment_of_inertia", "kg*m^2", "moment of inertia of the disc about its axle", "M*a**2/2"),
         _co("kb", "torque_per_angular_speed", "J*s", "braking torque per unit angular speed", "B**2*a**4/(4*Rl)"),
         _co("tau", "time", "s", "time constant of the spin-down", "J/kb"),
         _co("t", "time", "s", "time for the disc to slow to the stated fraction of its first speed", "tau*log(1/f)")),
        "t",
        (Assumption("A-disc", "The disc is a thin uniform conductor turning on a fixed axle; its own resistance, that of the brushes and of the leads are negligible "
                              "compared with the wire; the self-inductance of the circuit is negligible; friction and air resistance are absent, so the only torque "
                              "is that of the magnetic force on the current.", "modelling", ("M", "a", "rho")),
         Assumption("A-field", "The field is uniform, steady and perpendicular to the disc over its whole area; the emf between the axle and the rim is B omega a^2 / 2 "
                               "and the current runs radially, so the torque is B I a^2 / 2; the wire lies far from the magnet.", "boundary_condition", ("B", "a"))),
        _spec("A thin uniform conducting disc of mass {M} kg and radius {a} cm turns on a fixed axle through its centre. A steady uniform magnetic field of {B} mT, "
              "perpendicular to the disc, fills the gap between two circular pole faces centred on the axle and is zero outside them; the gap covers the whole "
              "disc. Sliding brushes touch the axle and the rim and are joined through a coil of resistance wire of cross-section {Aw} mm² "
              "and resistivity {rho} nΩ m, which lies far from the magnet. When today's session begins, the wire is {lw} m long. The resistance of the disc, the brushes and the leads "
              "is negligible, the self-inductance of the circuit is negligible, and bearings and air exert no torque. The disc is turning when the circuit is "
              "closed.",
              "How long does the disc take, from the instant the circuit is closed, to slow to {f} of its angular speed at that instant?",
              "time for the disc to slow to the stated fraction of its first angular speed", "s",
              "A separate disc B on another axle takes {v} {u} to slow, but it is unrelated to this disc.",
              "A reference disc B takes {v} {u} to slow.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the braking.", "W", equivalent="min",
              formats={"rho": ".4g"}),
        ("lw", 1.3), _solve_disc_brake_time, 7,
        "the emf per unit angular speed and the torque per unit current as two radial quadratures, then the spin-down as a differential equation stopped by an event "
        "at the stated fraction of the first speed, instead of (J / kb) ln(1 / f)",
        solver_rel_tol=1e-9,
        instances=({"B": 900.0, "a": 12.0, "M": 0.80, "rho": 17.0, "lw": 1.2, "Aw": 0.5, "f": 0.25},
                   {"B": 700.0, "a": 10.0, "M": 0.50, "rho": 17.0, "lw": 0.9, "Aw": 0.6, "f": 0.5},
                   {"B": 1100.0, "a": 13.0, "M": 1.10, "rho": 17.0, "lw": 1.8, "Aw": 0.4, "f": 0.2},
                   {"B": 800.0, "a": 9.0, "M": 0.35, "rho": 17.0, "lw": 0.7, "Aw": 0.8, "f": 0.1}))


def s418_solenoid_current_rise_time() -> Structure:
    return Structure(
        "S418", "Time for the current in a solenoid on a battery to reach a fraction of its final value", "electromagnetism",
        "rl_circuit_air_core_solenoid_winding_resistance_time_to_fraction_of_final_current",
        (_mu0(),
         _in("n", "turns_per_length", "1/m", "turns in each metre of the winding", 1800.0, (1000.0, 3000.0)),
         _in("r", "length", "cm", "radius of the tube and of every turn", 3.0, (1.5, 5.0)),
         _in("l", "length", "cm", "length of the winding when today's session begins", 50.0, (30.0, 90.0)),
         _in("rho", "resistivity", "nΩ*m", "resistivity of the wire", 17.0, (15.0, 20.0)),
         _in("Aw", "area", "mm^2", "cross-section of the wire", 0.2, (0.1, 0.4)),
         _in("Rs", "resistance", "Ω", "resistance of the resistor in series with the winding", 6.0, (2.0, 12.0)),
         _in("f", "ratio", "1", "fraction of the final current", 0.90, (0.5, 0.99)),
         _co("A", "area", "cm^2", "cross-section of the tube", "pi*r**2"),
         _co("L", "inductance", "mH", "self-inductance of the whole winding", "mu0*n**2*A*l"),
         _co("Rc", "resistance", "Ω", "resistance of the whole winding, N turns each of length 2 pi r", "rho*(n*l)*2*pi*r/Aw"),
         _co("tau", "time", "ms", "time constant of the circuit", "L/(Rc + Rs)"),
         _co("t", "time", "ms", "time for the current to reach the stated fraction of its final value", "tau*log(1/(1 - f))")),
        "t",
        (A_MU0,
         Assumption("A-rl", "The battery has a constant emf and negligible internal resistance; the current is zero until the switch is closed and then obeys "
                            "L dI/dt + R I = emf with L the inductance of the winding and R the resistance of the winding plus the resistor; the leads and the switch "
                            "have negligible resistance and inductance.", "modelling", ("Rs", "f")),
         Assumption("A-long", "The solenoid is long compared with its radius, so L = mu0 n^2 pi r^2 l; the turns are evenly spaced, every turn has the radius of the tube "
                              "and the wire length of the winding is N times 2 pi r; the resistivity does not change as the winding warms.", "boundary_condition",
                    ("n", "r", "l", "rho", "Aw"))),
        _spec("A long solenoid is wound in a single close layer of thin copper wire on a hollow plastic tube of radius {r} cm, with {n} turns in each metre of "
              "its length and the turns evenly spaced. When today's session begins, the winding is {l} cm long, and it is long compared with the radius of the "
              "tube, so that end effects are negligible; every turn has the radius of the tube, and the wire has a cross-section of {Aw} mm² and a resistivity "
              "of {rho} nΩ m, which does not change as it warms. The solenoid is joined in series with a resistor of {Rs} Ω and a battery of constant emf and "
              "negligible internal resistance, through a switch and leads of negligible resistance and inductance. The current is zero until the switch is closed. "
              "There is no magnetic material in or near the solenoid. Take the permeability of free space to be {mu0} T m/A.",
              "How long after the switch is closed does the current in the circuit reach {f} of its final value?",
              "time for the current to reach the stated fraction of its final value", "ms",
              "A separate circuit B in another laboratory takes {v} {u} to settle, but it is unrelated to this solenoid.",
              "A reference circuit B takes {v} {u} to settle.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the current.", "W", equivalent="s",
              formats={"mu0": ".5g", "n": ".4g"}),
        ("l", 1.3), _solve_rl_rise_time, 8,
        "the inductance as the number of turns times the flux of one turn from a quadrature of the interior field, the resistance of the winding from its wire length, "
        "then the current as a differential equation for a unit emf stopped by an event at the stated fraction of its final value, instead of (L / R) ln(1 / (1 - f))",
        solver_rel_tol=1e-9,
        instances=({"mu0": 1.2566e-6, "n": 1800.0, "r": 3.0, "l": 50.0, "rho": 17.0, "Aw": 0.2, "Rs": 6.0, "f": 0.90},
                   {"mu0": 1.2566e-6, "n": 1500.0, "r": 2.5, "l": 40.0, "rho": 17.0, "Aw": 0.25, "Rs": 5.0, "f": 0.95},
                   {"mu0": 1.2566e-6, "n": 1200.0, "r": 2.0, "l": 60.0, "rho": 17.0, "Aw": 0.4, "Rs": 8.0, "f": 0.80},
                   {"mu0": 1.2566e-6, "n": 1600.0, "r": 3.5, "l": 45.0, "rho": 17.0, "Aw": 0.25, "Rs": 4.0, "f": 0.99}))


def s419_rod_kicked_by_current_pulse() -> Structure:
    return Structure(
        "S419", "Largest angle through which a rod on wires swings after a pulse of current in a magnetic field", "electromagnetism",
        "rod_on_wires_magnetic_impulse_current_pulse_ballistic_swing_angle",
        (_g(),
         _in("B", "magnetic_field", "mT", "flux density of the field at the rod", 800.0, (600.0, 1000.0)),
         _in("I", "current", "A", "current in the rod during the pulse", 60.0, (45.0, 75.0)),
         _in("l", "length", "cm", "length of the rod in the field", 12.0, (9.0, 15.0)),
         _in("dt", "time", "ms", "duration of the pulse", 8.0, (6.0, 10.0)),
         _in("m", "mass", "g", "mass of the rod when today's session begins, with nothing else fixed to it", 45.0, (35.0, 62.0)),
         _in("Lw", "length", "cm", "length of each supporting wire", 60.0, (45.0, 75.0)),
         _co("J", "impulse", "N*s", "impulse of the magnetic force on the rod during the pulse", "B*I*l*dt"),
         _co("v0", "speed", "m/s", "speed of the rod at the end of the pulse", "J/m"),
         _co("hh", "length", "cm", "height through which the rod rises", "v0**2/(2*g)"),
         _co("th", "angle", "deg", "largest angle of the supporting wires from the vertical", "acos(1 - hh/Lw)")),
        "th",
        (A_G,
         Assumption("A-pulse", "The pulse is so short compared with the swing period that the rod does not move appreciably while it lasts, the current is constant "
                               "during it, and the field acts at right angles to the rod and the current; the impulse is B I l dt.", "boundary_condition",
                    ("B", "I", "l", "dt")),
         Assumption("A-pendulum", "The rod hangs level from two light, flexible, equal wires that are vertical and parallel when the rod is at rest, swings as a simple pendulum of the length of the wires in a vertical "
                                  "plane with the wires taut, and air resistance is neglected.", "modelling", ("m", "Lw"))),
        _spec("A straight copper rod hangs level from two long, light, flexible wires, each {Lw} cm long, which hang vertical and parallel to each other "
              "when the rod is at rest. When today's session begins, nothing else is fixed to the rod, and its mass is {m} g. A steady vertical magnetic field of {B} mT, uniform and at right angles to the rod, acts over a length of {l} cm "
              "of the rod and nowhere else. A constant current of {I} A is sent along the rod through the wires, which lie outside the field and exert no magnetic force, "
              "for {dt} ms, after which the circuit is open. Just before the pulse, the rod hangs at rest with both wires vertical and parallel. This pulse is so short compared with the period of a swing that the rod does not move appreciably while "
              "it lasts. The rod then swings in a vertical plane with the wires taut, and air resistance is ignored. Take g = {g} m/s².",
              "What is the largest angle that the supporting wires make with the vertical during the swing?",
              "largest angle of the supporting wires from the vertical", "deg",
              "A separate rod B on other wires swings out to {v} {u}, but it is unrelated to this rod.",
              "A reference rod B swings out to {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swing.", "W", equivalent="rad"),
        ("m", 1.3), _solve_pulse_swing_angle, 7,
        "the speed from the impulse B I l dt over the mass, then the pendulum differential equation of the rod on its wires with an event at the turning point, instead "
        "of arccos(1 - v squared over 2 g L)",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "B": 800.0, "I": 60.0, "l": 12.0, "dt": 8.0, "m": 45.0, "Lw": 60.0},
                   {"g": 9.81, "B": 700.0, "I": 50.0, "l": 10.0, "dt": 9.0, "m": 40.0, "Lw": 50.0},
                   {"g": 9.81, "B": 900.0, "I": 70.0, "l": 14.0, "dt": 7.0, "m": 50.0, "Lw": 70.0},
                   {"g": 9.81, "B": 650.0, "I": 48.0, "l": 9.0, "dt": 10.0, "m": 36.0, "Lw": 46.0}))


def s420_mirror_galvanometer_on_fibre() -> Structure:
    return Structure(
        "S420", "Steady angle of a mirror galvanometer coil hung on a quartz fibre", "electromagnetism",
        "moving_coil_radial_field_torque_balances_quartz_fibre_torsion_from_shear_modulus",
        (_in("Wc", "length", "m", "length of wire in the coil when today's session begins", 15.0, (8.0, 30.0)),
         _in("B", "magnetic_field", "mT", "flux density of the radial field in the gap", 120.0, (50.0, 300.0)),
         _in("hc", "length", "cm", "height of every turn of the coil", 3.0, (2.0, 5.0)),
         _in("wc", "length", "cm", "width of every turn of the coil", 2.0, (1.0, 4.0)),
         _in("I", "current", "μA", "current in the coil", 1.0, (0.3, 3.0)),
         _in("G", "pressure", "GPa", "shear modulus of the fibre", 31.0, (25.0, 35.0)),
         _in("r", "length", "μm", "radius of the fibre", 15.0, (10.0, 25.0)),
         _in("Lf", "length", "cm", "length of the fibre", 10.0, (5.0, 20.0)),
         _co("A", "area", "cm^2", "area of one turn of the coil", "hc*wc"),
         _co("Nt", "count", "1", "number of turns of the coil", "Wc/(2*(hc + wc))"),
         _co("kap", "torsion_constant", "N*m", "torque of the fibre for a twist of one radian", "pi*G*r**4/(2*Lf)"),
         _co("tq", "torque", "N*m", "magnetic torque on the coil", "Nt*B*A*I"),
         _co("th", "angle", "deg", "steady angle through which the coil turns", "tq/kap")),
        "th",
        (Assumption("A-radial", "The field is radial and of constant magnitude over the whole sweep of the coil, so the torque N B A I does not depend on the angle; "
                                "every turn is a rectangle of the same size and its two sides of height hc are the ones in the gap; the wire is thin enough for the "
                                "thickness of the winding to be negligible.", "boundary_condition", ("Wc", "B", "hc", "wc", "I")),
         Assumption("A-fibre", "The fibre is a uniform cylinder that is twisted elastically and within its elastic limit, the restoring torque is kappa times the angle "
                               "with kappa = pi G r^4 / (2 L), and the only restoring torque is that of the fibre; the coil has settled and the current is steady.",
                    "modelling", ("G", "r", "Lf"))),
        _spec("A mirror galvanometer has a rectangular coil hung from a quartz fibre in the gap between curved pole pieces. When today's session begins, the coil is "
              "close-wound from {Wc} m of thin insulated wire, in turns {hc} cm high and {wc} cm wide, and the wire is thin enough for the thickness of the "
              "winding to be negligible. The field in the gap is radial and has the same flux density of {B} mT at every angle through which the coil turns, "
              "so the field always lies in the plane of the coil and acts on the two vertical sides of every turn. The fibre is a uniform cylinder of radius "
              "{r} μm and shear modulus {G} GPa, {Lf} cm long, and it is twisted elastically, within its elastic limit; it is the only thing that turns the "
              "coil back. A steady current of {I} μA is passed through the coil and the coil has settled.",
              "Through what angle does the coil turn from its position at zero current?",
              "angle through which the coil turns", "deg",
              "A separate galvanometer B in another laboratory turns through {v} {u}, but it is unrelated to this coil.",
              "A reference galvanometer B turns through {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the deflection.", "W", equivalent="rad"),
        ("Wc", 1.3), _solve_galvanometer_angle, 8,
        "the number of turns from the wire length and the perimeter of a turn, the torsion constant of the fibre as a quadrature of the shear torque over its "
        "cross-section, then the angle as the root of the torque balance of the magnetic torque against the twisted fibre, instead of N B A I over pi G r to the "
        "fourth over 2 L",
        solver_rel_tol=1e-9,
        instances=({"Wc": 15.0, "B": 120.0, "hc": 3.0, "wc": 2.0, "I": 1.0, "G": 31.0, "r": 15.0, "Lf": 10.0},
                   {"Wc": 17.2, "B": 100.0, "hc": 2.5, "wc": 1.8, "I": 0.8, "G": 30.0, "r": 12.0, "Lf": 7.0},
                   {"Wc": 11.4, "B": 150.0, "hc": 3.5, "wc": 2.2, "I": 1.5, "G": 32.0, "r": 18.0, "Lf": 12.0},
                   {"Wc": 22.0, "B": 90.0, "hc": 2.8, "wc": 1.6, "I": 0.6, "G": 29.0, "r": 14.0, "Lf": 9.0}))


ALL = (s411_solenoid_self_inductance, s412_rod_turned_in_field, s413_bent_wire_net_force, s414_pickup_coil_in_solenoid,
       s415_coaxial_cable_magnetic_energy, s416_frame_stopped_by_field_edge, s417_eddy_current_brake_disc, s418_solenoid_current_rise_time,
       s419_rod_kicked_by_current_pulse, s420_mirror_galvanometer_on_fibre)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S411": "introductory", "S412": "introductory", "S413": "introductory", "S414": "intermediate", "S415": "intermediate",
    "S416": "intermediate", "S417": "upper-university", "S418": "upper-university", "S419": "upper-university", "S420": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S411": _plan(
        "S411",
        "The field inside a long solenoid is uniform, so the flux through every turn is the same and the self-inductance is the number of turns times that flux "
        "per unit current. Find the cross-section of the tube, then the inductance.",
        {"A": ("Area of a circle, A = pi r^2", "Every turn has the radius of the tube, so each turn is crossed by the field over this area."),
         "L": ("Flux linkage per unit current, L = N Phi / I with N = n l and Phi = mu0 n I A, so L = mu0 n^2 A l",
               "Ampere's law gives B = mu0 n I inside the long solenoid and zero outside, and all N = n l turns link the same flux B A.")},
        "The inductance grows in proportion to the length of the winding and as the square of the turns per metre; a winding twice as long has twice the inductance."),
    "S412": _plan(
        "S412",
        "Each element of the rod moves at right angles to the field with a speed proportional to its distance from the axle, so the emf of an element is B v dr and the "
        "emf of the rod is the sum over the rod. Find the speed of the free end, then the emf with the average speed along the rod.",
        {"v": ("Speed of a point on a body turning at the angular speed omega, v = omega L at the distance L", "The free end moves on a circle of radius L about the axle."),
         "V": ("Motional emf of a rod turned about one end in a uniform field, V = integral of B omega r dr = B L v / 2",
               "The speed rises linearly from zero at the axle to v at the free end, so the average speed along the rod is v / 2 and the emf is B L times that.")},
        "The emf grows as the square of the length of the rod and in proportion to the rate of turning and to the field; a rod twice as long gives four times the emf."),
    "S413": _plan(
        "S413",
        "The magnetic force on a current-carrying wire in a uniform field depends only on the vector from one end of the wire to the other, so the two equal leads cancel "
        "and the semicircle gives the force of its diameter. Find the radius from the arc length, then the force.",
        {"a": ("Arc of a semicircle, s = pi a, so a = s / pi", "The semicircular part is a half circle of radius a."),
         "F": ("Force on a wire in a uniform field, F = I (end-to-end vector) x B, here F = B I (2 a)",
               "Along each straight lead the force is B I times the length and the two forces are equal and opposite, and the semicircle gives I times the diameter 2 a, "
               "at right angles to B.")},
        "The leads are not needed: a longer lead adds equal and opposite forces. A straight wire of length 2 a carrying the same current gives the same force."),
    "S414": _plan(
        "S414",
        "The long solenoid has the uniform field mu0 n I inside it, which links every turn of the pickup coil, so the emf is the number of turns times the area times the "
        "rate of change of that field. Find the number of turns, the mutual inductance, then the emf for the steady ramp.",
        {"N2": ("Turns from the wire length, N2 = Lw / (2 pi r2)", "The wire is wound in circles of radius r2, each using the circumference 2 pi r2 of wire."),
         "M": ("Mutual inductance, M = N2 Phi / I = mu0 n N2 pi r2^2", "Each turn of the pickup coil is crossed by the flux mu0 n I times its area, and the coil is wholly inside the solenoid."),
         "emf": ("Faraday's law with a steady ramp, emf = M dI/dt = M Ifin / dt", "The current rises at the constant rate Ifin / dt, so the emf is constant.")},
        "The emf grows in proportion to the wire in the coil (the number of turns times the area per turn), to the turns per metre and to the rate of rise of the current."),
    "S415": _plan(
        "S415",
        "Ampere's law gives the field in the gap, and the energy is the integral of the energy density B squared over 2 mu0 over the gap, which equals half the inductance "
        "times the current squared. Find the logarithm of the radius ratio, the inductance of the gap, then the energy.",
        {"lnr": ("Logarithm of the ratio of the radii, ln(b / a)", "The field falls as 1 / r, so the integral over the gap is a logarithm of the ratio of the radii."),
         "Lc": ("Inductance from the energy in the gap, Lc = mu0 l ln(b / a) / (2 pi)", "With B = mu0 I / (2 pi r), the energy is (mu0 I^2 l / (4 pi)) ln(b / a) = Lc I^2 / 2."),
         "W": ("Magnetic energy, W = Lc I^2 / 2", "The energy of the gap field is half the inductance times the square of the current.")},
        "The energy is proportional to the length of the cable and to the square of the current and grows only as the logarithm of the ratio of the radii."),
    "S416": _plan(
        "S416",
        "The frame reaches the field with the speed of a frictionless slide. In the field the emf of the leading side drives a current whose force is proportional to the speed, "
        "so the frame loses speed in proportion to the distance, and the stopping distance is the momentum over the drag constant. Find the speed, the drag constant, then "
        "the distance.",
        {"v0": ("Energy conservation on the smooth ramp, v0 = sqrt(2 g h)", "The centre of mass drops the height h and no friction acts, so the kinetic energy at the track equals the lost potential energy."),
         "kd": ("Drag constant, emf = B w v, I = B w v / Rf, force = B I w = (B^2 w^2 / Rf) v, so kd = B^2 w^2 / Rf",
                "Only the leading side is in the field, and the forces on the sides parallel to the motion cancel."),
         "x": ("Stopping distance with linear drag, m dv/dt = -kd v gives v = v0 - (kd / m) x, so x = m v0 / kd",
               "The speed falls linearly with the distance travelled into the field, reaching zero at the stopping distance.")},
        "The distance is proportional to the mass and to the speed at the edge and falls as the square of the field and of the width; a frame of twice the mass goes twice as far."),
    "S417": _plan(
        "S417",
        "The disc turns in the uniform field between axle and rim, so it is a generator whose current runs through the wire and whose magnetic torque slows it in "
        "proportion to its angular speed; the angular speed therefore decays exponentially. Find the resistance of the wire, the moment of inertia, the braking "
        "torque per unit angular speed, the time constant and the time to the stated fraction.",
        {"Rl": ("Resistance of a wire, R = rho l / A", "The wire carries the whole current and the disc, brushes and leads have negligible resistance."),
         "J": ("Moment of inertia of a uniform disc about its axis, J = M a^2 / 2", "The disc is thin and uniform and turns about its centre."),
         "kb": ("Braking torque per unit angular speed, emf = B omega a^2 / 2, I = emf / R, torque = B I a^2 / 2, so kb = B^2 a^4 / (4 R)",
                "The current runs radially, and the force on a radial element is B I dr at the radius r, with torque B I r dr, integrated from 0 to a."),
         "tau": ("Time constant, J domega/dt = -kb omega gives tau = J / kb", "The only torque is the magnetic one, proportional to the angular speed."),
         "t": ("Exponential decay, omega = omega0 exp(-t / tau), so t = tau ln(1 / f)", "The angular speed falls to the fraction f of its first value at this time, whatever the first value was.")},
        "The time constant falls as the square of the field and as the inverse of the resistance and grows with the mass; the time to a fraction does not depend on how fast the disc "
        "was turning."),
    "S418": _plan(
        "S418",
        "The coil and the resistor in series obey L dI/dt + R I = emf, so the current rises exponentially to its final value with the time constant L / R. Find the "
        "cross-section, the inductance, the resistance of the winding, the time constant and the time to the stated fraction.",
        {"A": ("Area of a circle, A = pi r^2", "Every turn has the radius of the tube."),
         "L": ("Self-inductance of a long solenoid, L = mu0 n^2 A l", "Ampere's law gives B = mu0 n I inside, and all n l turns link the flux B A."),
         "Rc": ("Resistance of the winding, R = rho (wire length) / Aw with N = n l turns of length 2 pi r each", "The winding is a single layer in which every turn has the radius of the tube."),
         "tau": ("Time constant of an RL circuit, tau = L / (Rc + Rs)", "The winding and the resistor are in series, so the total resistance is the sum."),
         "t": ("Rise of the current, I = I_final (1 - exp(-t / tau)) = f I_final gives t = tau ln(1 / (1 - f))", "The current starts from zero when the switch is closed, and the battery emf is constant.")},
        "The time constant is the inductance over the total resistance; a longer winding raises both, so the time constant changes little when the resistor is large "
        "compared with the winding, and by a factor close to the inductance ratio when it is small."),
    "S419": _plan(
        "S419",
        "The pulse gives the rod an impulse that the field delivers to the length of rod in it, which sets the speed of the rod, and the swing is then a pendulum from that "
        "speed. Find the impulse, the speed, the height of the rise and the angle.",
        {"J": ("Impulse of the magnetic force, J = B I l dt", "The force B I l is constant during the short pulse, and the rod does not move appreciably meanwhile."),
         "v0": ("Impulse and momentum, m v0 = J", "The rod starts from rest and the supporting wires exert no horizontal impulse during the pulse."),
         "hh": ("Conservation of energy in the swing, m g h = m v0^2 / 2", "Only gravity does work on the swinging rod, with the wires taut and no air resistance."),
         "th": ("Geometry of the pendulum, cos(theta) = 1 - h / Lw", "The rod rises by h = Lw (1 - cos theta) when the wires have swung through the angle theta from the vertical.")},
        "The angle falls as the mass of the rod rises and grows with the field, the current and the duration of the pulse; a rod of twice the mass has half the speed and a quarter of the rise."),
    "S420": _plan(
        "S420",
        "The radial field gives the coil a torque N B A I that does not depend on the angle, and the twisted fibre pulls back with a torque proportional to the angle, "
        "so the coil settles where the two are equal. Find the area of a turn, the number of turns, the torsion constant of the fibre, the magnetic torque and the angle.",
        {"A": ("Area of a rectangle, A = hc wc", "Every turn is rectangular, with height hc and width wc."),
         "kap": ("Torsion constant of a cylindrical fibre, kappa = pi G r^4 / (2 L)", "The shear torque of a twist per unit length, integrated over the cross-section, gives pi G r^4 / 2 divided by the length."),
         "Nt": ("Turns from the wire length, N = Wc / (2 (hc + wc))", "Each turn is a rectangle of perimeter 2 (hc + wc) and uses that length of wire."),
         "tq": ("Torque on a coil in a radial field, tau = N B A I", "Each of the two sides in the gap has the force N B I hc at the arm wc / 2 on either side of the axis, and the field is always in the plane of the coil."),
         "th": ("Torque balance, kappa theta = N B A I", "The coil settles where the restoring torque of the fibre equals the magnetic torque.")},
        "The angle is proportional to the current and to the length of the fibre and falls as the fourth power of its radius; twice the fibre length gives twice the angle."),
}
