"""M500 phase 4, batch b25: ten new DECOY-v2 structures S641 to S650 in mechanics (the period of a loaded pan on a spring that has a mass, the angular frequency of a bob damped by a vane in oil, the period of a sphere on a thread, the period of a torsion pendulum, the period of a rod with a clamped bob, the splitting of the normal modes of two coupled rods, the steady-state amplitude of a shaken damped oscillator, the frequency of a loaded steel strip, the period of a panel on a leaning hinge axis, and the slower normal mode of a double pendulum), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b22.py` to `lib_m250p4_b24.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the moving mass from the kinetic energy of a uniformly stretched spring; the roots of the characteristic equation of the damped bob; the moment of inertia of the sphere by integration over its slices; the stiffness of the wire and the moment of inertia of the disc by integration over their cross-sections; the moment of inertia and the centre of mass of the rod by integration along it; the normal modes of the coupled rods as a generalized eigenvalue problem; the steady-state amplitude from the complex impedance; the tip deflection and the effective mass of the strip by integration along it; the restoring torque of the leaning hinge by the complex-step derivative; the normal modes of the double pendulum as a generalized eigenvalue problem), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (Hooke's law, the uniform stretching of the spring, the linear drag of the vane, the small amplitudes, the absence of other friction and drag, the rigid thin suspension, the shape and the moment of inertia of every body, the equilibrium before the motion, the steady state of the driven carriage, the light springs, the light arms, the stated constants and their values) is stated in the problem text, and every numeral of the text is an input.

Mechanics of oscillations is the topic: oscillations of loaded springs, damping, driven and coupled oscillators, pendulums of real shape. Every quantity that an R sentence changes belongs to an object in a laboratory that can be changed and changed back (a load on a pan, the depth of a vane in oil, the length of a thread, the free length of a wire, the position of a clamped bob, the height of a coupling spring, a load bolted to a carriage, the free length of a strip, the lean of a hinge axis, the length of an arm). The batch avoids the programs of S04 (release from a stretched spring), S13 (small-amplitude pendulum), S35 (conical pendulum), S36 (rod pendulum about an off-centre pivot), S201 (force-driven amplitude), S203 (bead on a hoop), S210 (decay time), S235 (bobbing cylinder), S612 (pendulum gravimeter), S617 and S620 (torsion balances with lead spheres) and S627.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S641, S642, S643 introductory (two relations); S644, S645, S649 intermediate (three relations); S646, S647, S648, S650 upper-university (four or more relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, mass, time = dm.UNITS["m"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim
    pascal = dm.UNITS["Pa"].dim
    extra = (("GPa", pascal, 1e9),
             ("kg/(m*s)", mass / (length * time), 1.0),
             ("1/s^2", time ** -2, 1.0),
             ("1/s^4", time ** -4, 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g():
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_pan_period(k, ms, ml):
    # The kinetic energy of the uniformly stretched spring by integration along its length: the turn at the fraction s of the length moves with the
    # fraction s of the speed of the pan, so the energy is the integral of (1/2)(ms ds)(s v)^2; the moving mass is read off the total kinetic energy.
    spring_energy, _ = quad(lambda s: 0.5 * ms * s * s, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    moving = ml + 2.0 * spring_energy
    return float(2.0 * math.pi / math.sqrt(k / moving))


def _solve_damped_frequency(m, k, beta, h):
    # The roots of the characteristic equation m s^2 + b s + k = 0 of the damped bob; the angular frequency is the imaginary part of a root.
    roots = np.roots([m, beta * h, k])
    return float(abs(roots[0].imag))


def _solve_sphere_period(g, th, r):
    # The moment of inertia about the support and the distance of the centre of mass by integration over the slices of the sphere, each slice a disc
    # whose own moment about a diameter is pi rho^4/4 per unit density and whose distance from the support is l + u.
    ell = th + r
    density = 1.0 / (4.0 / 3.0 * math.pi * r ** 3)
    inertia, _ = quad(lambda u: density * (math.pi * (r * r - u * u) ** 2 / 4.0 + math.pi * (r * r - u * u) * (ell + u) ** 2), -r, r, epsabs=1e-15, epsrel=1e-13)
    first, _ = quad(lambda u: density * math.pi * (r * r - u * u) * (ell + u), -r, r, epsabs=1e-15, epsrel=1e-13)
    return float(2.0 * math.pi * math.sqrt(inertia / (g * first)))


def _solve_torsion_period(shear, rw, ell, md, rd):
    # The polar moment of the wire and the moment of inertia of the disc by integration over their cross-sections; the restoring torque per radian
    # is G J/L, and the period follows from the equation of motion I phi'' = -kappa phi.
    polar, _ = quad(lambda s: 2.0 * math.pi * s ** 3, 0.0, rw, epsabs=1e-30, epsrel=1e-13)
    inertia, _ = quad(lambda s: md / (math.pi * rd * rd) * 2.0 * math.pi * s ** 3, 0.0, rd, epsabs=1e-30, epsrel=1e-13)
    kappa = shear * polar / ell
    return float(2.0 * math.pi * math.sqrt(inertia / kappa))


def _solve_rod_bob_period(g, mr, lr, mb, b):
    # The moment of inertia about the pivot and the first moment of the mass by integration along the rod, plus the point mass of the bob.
    line = mr / lr
    inertia_rod, _ = quad(lambda x: line * x * x, 0.0, lr, epsabs=1e-15, epsrel=1e-13)
    first_rod, _ = quad(lambda x: line * x, 0.0, lr, epsabs=1e-15, epsrel=1e-13)
    inertia = inertia_rod + mb * b * b
    first = first_rod + mb * b
    return float(2.0 * math.pi * math.sqrt(inertia / (g * first)))


def _solve_coupled_rods(g, mass, ell, k, h):
    # The two normal modes as the generalized eigenvalue problem K theta = w^2 Mmat theta for the angles of the two rods; the stiffness matrix holds the
    # gravity torque of each rod and the torque of the spring, the inertia matrix the moment of inertia of each rod about its pivot.
    inertia = mass * ell * ell / 3.0
    gravity = mass * g * ell / 2.0
    stiff = np.array([[gravity + k * h * h, -k * h * h], [-k * h * h, gravity + k * h * h]])
    inert = np.array([[inertia, 0.0], [0.0, inertia]])
    values = eigh(stiff, inert, eigvals_only=True)
    return float(math.sqrt(values[1]) - math.sqrt(values[0]))


def _solve_shaken_amplitude(ml, k, c, ya, fd):
    # The complex amplitude of the steady-state motion of the carriage by the complex impedance: with the platform at Y exp(i omega t), the carriage
    # obeys M x'' = -k (x - y) - c (x' - y'), so that x = (k + i omega c) Y/(k - M omega^2 + i omega c).
    omega = 2.0 * math.pi * fd
    mtot = ml
    amplitude = (k + 1j * omega * c) * ya / (k - mtot * omega ** 2 + 1j * omega * c)
    return float(abs(amplitude))


def _solve_strip_frequency(young, rho, wd, t, ell, mtip):
    # The tip deflection under a unit force by integrating the curvature twice, y_tip = integral of (L - x)^2/(E I) dx, and the kinetic energy of the strip
    # in the shape of its static deflection y(x) = y_tip (3 L x^2 - x^3)/(2 L^3), integrated along the strip; the effective mass is read off that energy.
    area_moment = wd * t ** 3 / 12.0
    deflection, _ = quad(lambda x: (ell - x) ** 2 / (young * area_moment), 0.0, ell, epsabs=1e-30, epsrel=1e-13)
    stiffness = 1.0 / deflection
    shape, _ = quad(lambda x: rho * wd * t * ((3.0 * ell * x * x - x ** 3) / (2.0 * ell ** 3)) ** 2, 0.0, ell, epsabs=1e-30, epsrel=1e-13)
    return float(math.sqrt(stiffness / (mtip + shape)) / (2.0 * math.pi))


def _solve_panel_period(g, w, alpha):
    # The panel hangs on a hinge axis n tilted by alpha from the vertical; a strip of the panel at the distance x from the axis sits at x (cos phi e_a + sin phi e_b)
    # with e_a the unit vector of the plane perpendicular to the axis that points most steeply down, and e_b = n x e_a. The restoring torque about the axis is
    # n . (r_cm x m g), its slope at phi = 0 comes from the complex-step derivative, and the moment of inertia is the integral of x^2 dm along the width.
    n = np.array([math.sin(alpha), 0.0, math.cos(alpha)])
    e_a = np.array([math.cos(alpha), 0.0, -math.sin(alpha)])
    e_b = np.cross(n, e_a)
    first, _ = quad(lambda x: x / w, 0.0, w, epsabs=1e-15, epsrel=1e-13)  # distance of the centre of mass from the axis per unit mass
    inertia, _ = quad(lambda x: x * x / w, 0.0, w, epsabs=1e-15, epsrel=1e-13)  # moment of inertia per unit mass

    def torque(phi):
        position = first * (np.cos(phi) * e_a + np.sin(phi) * e_b)
        return complex(np.dot(n, np.cross(position, np.array([0.0, 0.0, -g]))))

    step = 1e-20
    slope = torque(1j * step).imag / step
    return float(2.0 * math.pi * math.sqrt(inertia / -slope))


def _solve_two_carts(kl, km, kr, ma, mb):
    # The generalized eigenvalue problem K x = lambda Mmat x for the displacements of the two carts, with the stiffness matrix of the three springs and the
    # diagonal mass matrix; the smaller eigenvalue is the squared angular frequency of the slower mode.
    stiff = np.array([[kl + km, -km], [-km, kr + km]])
    mass = np.array([[ma, 0.0], [0.0, mb]])
    values = eigh(stiff, mass, eigvals_only=True)
    return float(math.sqrt(values[0]))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s641_period_of_a_loaded_pan_on_a_spring_that_has_a_mass() -> Structure:
    return Structure(
        "S641", "Period of the vertical oscillation of a loaded pan on a coil spring whose own mass takes part in the motion", "mechanics",
        "loaded_pan_on_massive_spring_period_moving_mass_pan_plus_load_plus_one_third_spring_load_increased",
        (_in("k", "stiffness", "N/m", "stiffness of the coil spring", 85.0, (60.0, 120.0)),
         _in("ms", "mass", "kg", "mass of the coil spring", 0.090, (0.05, 0.15)),
         _in("ml", "mass", "kg", "mass of the iron weights lying on the pan when today's session begins", 0.400, (0.20, 0.60)),
         _co("meff", "mass", "kg", "moving mass of the oscillation: the weights and one third of the spring", "ml + ms/3"),
         _co("T", "time", "s", "period of the vertical oscillation of the pan with its weights", "2*pi*sqrt(meff/k)")),
        "T",
        (Assumption("A-spring", "The spring obeys Hooke's law with the stiffness k and never goes slack; it is stretched uniformly along its length, so the turn at the fraction s of the length moves with the fraction s of the speed of the pan, and its kinetic energy is that of one third of its mass moving with the pan.", "modelling", ("k", "ms")),
         Assumption("A-motion", "The pan is light, so that its mass is negligible against the weights; it moves only up and down about its equilibrium position with an amplitude small enough that the weights stay on it, in still air and with no friction in the spring; gravity only shifts the equilibrium.", "boundary_condition", ("ml",))),
        _spec("A pan hangs from the lower end of a coil spring whose upper end is fixed to a rigid support in a laboratory, and iron weights lie flat on the pan. "
              "The spring obeys Hooke's law with the stiffness k = {k} N/m and never goes slack, and its mass is m_s = {ms} kg. It is stretched uniformly along its length while the pan moves, so that the turn at a chosen fraction of the length moves with the same fraction of the speed of the pan, and the kinetic energy of the spring is that of one third of its mass moving with the pan. "
              "The pan is light, so that its mass is negligible against the weights. The pan moves only up and down about its equilibrium position, with an amplitude so small that the weights stay on it, in still air and with no friction in the spring; gravity only shifts the equilibrium position and does not change the period, which is two π times the square root of the moving mass over k, the moving mass being the weights and one third of the mass of the spring. "
              "When today's session begins, the weights on the pan have the total mass m_w = {ml} kg, the pan hangs at rest in equilibrium, and the oscillation has not started.",
              "What is the period of the vertical oscillation of the pan with its weights, counting the mass of the weights as it stands while the oscillation lasts?",
              "period of the vertical oscillation of the pan with its weights", "s",
              "A separate pendulum clock B at another bench has a period of {v} {u}, but it is unrelated to this pan.",
              "A reference clock B has a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the oscillation.", "W", equivalent="ms",
              formats={"k": ".3g", "ms": ".3g", "ml": ".3g"}),
        ("ml", 1.3), _solve_pan_period, 3,
        "the moving mass read off the kinetic energy of the uniformly stretched spring, obtained by integrating (1/2)(m_s ds)(s v)^2 along its length, instead of the closed addition of one third of the mass of the spring",
        solver_rel_tol=1e-9,
        instances=({"k": 85.0, "ms": 0.090, "ml": 0.400},
                   {"k": 72.0, "ms": 0.110, "ml": 0.350},
                   {"k": 98.0, "ms": 0.080, "ml": 0.480},
                   {"k": 90.0, "ms": 0.070, "ml": 0.300}))


def s642_angular_frequency_of_a_bob_damped_by_a_vane_in_oil() -> Structure:
    return Structure(
        "S642", "Angular frequency of the damped oscillation of a bob on a spring whose vane dips into oil", "mechanics",
        "damped_spring_bob_vane_in_oil_drag_proportional_to_depth_damped_angular_frequency_vane_lowered",
        (_in("M", "mass", "kg", "mass of the bob with its vane", 0.400, (0.30, 0.60)),
         _in("k", "stiffness", "N/m", "stiffness of the spring", 60.0, (45.0, 80.0)),
         _in("beta", "damping_per_depth", "kg/(m*s)", "drag constant of the vane in the oil, the drag force per unit speed and per unit depth", 220.0, (170.0, 250.0)),
         _in("h", "length", "mm", "depth of the vane in the oil when today's session begins", 20.0, (14.0, 26.0)),
         _co("b", "damping", "kg/s", "drag force of the oil on the vane per unit speed of the bob", "beta*h"),
         _co("wd", "angular_frequency", "rad/s", "angular frequency of the damped oscillation of the bob", "sqrt(k/M - (b/(2*M))**2)")),
        "wd",
        (Assumption("A-drag", "The drag force of the oil on the thin vane is directed against the velocity and is exactly proportional to the speed and to the depth, F = beta h v; buoyancy on the vane and the drag of the air are negligible, and the amplitude is small against the depth, so that the depth stays h.", "modelling", ("beta", "h")),
         Assumption("A-motion", "The bob moves only up and down about its equilibrium position, with small amplitude and a weak damping that leaves the motion oscillatory, so that the equation M x'' + b x' + k x = 0 gives the angular frequency sqrt(k/M - (b/(2M))^2).", "boundary_condition", ("M", "k"))),
        _spec("A brass bob of mass M = {M} kg, which includes a thin vane fixed to its lower side, hangs from a spring whose upper end is fixed to a rigid support in a laboratory. "
              "The spring obeys Hooke's law with the stiffness k = {k} N/m and has a negligible mass. The vane dips into a deep tank of oil, which stands on a lifting platform that sets the depth of the vane, and the drag force of the oil on the vane is directed against the velocity of the bob and equals β h v, exactly, where v is the speed of the bob, h is the depth of the vane in the oil, and β = {beta} kg/(m s) is a constant of the vane and the oil. "
              "The vane is thin, so that the buoyancy of the oil on it is negligible, and the oil is deep enough that the vane never reaches the surface or the bottom; the amplitude of the bob is so small against h that the depth stays equal to h, and the oil is not disturbed by the motion. "
              "The bob moves only up and down about its equilibrium position, with no other friction and no drag of the air, and the damping is weak enough that the bob oscillates, with the angular frequency the square root of k over M less the square of b over two M, where b = β h is the drag force per unit speed. "
              "A millimetre is a thousandth of a metre. When today's session begins, the vane dips to the depth h = {h} mm, the bob hangs at rest in equilibrium, and the oscillation has not started.",
              "What is the angular frequency of the damped oscillation of the bob, counting the depth of the vane in the oil as it stands while the oscillation lasts?",
              "angular frequency of the damped oscillation of the bob", "rad/s",
              "A separate oscillator B at another bench has an angular frequency of {v} {u}, but it is unrelated to this bob.",
              "A reference oscillator B has an angular frequency of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the oscillation.", "W", equivalent="rpm",
              formats={"M": ".3g", "k": ".3g", "beta": ".3g", "h": ".3g"}),
        ("h", 1.3), _solve_damped_frequency, 4,
        "the imaginary part of the root of the characteristic equation M s^2 + b s + k = 0 of the damped bob, instead of the closed square root of k/M less (b/(2M))^2",
        solver_rel_tol=1e-9,
        instances=({"M": 0.400, "k": 60.0, "beta": 220.0, "h": 20.0},
                   {"M": 0.500, "k": 50.0, "beta": 190.0, "h": 22.0},
                   {"M": 0.350, "k": 70.0, "beta": 240.0, "h": 18.0},
                   {"M": 0.450, "k": 55.0, "beta": 200.0, "h": 21.0}))


def s643_period_of_a_sphere_that_hangs_on_a_thread() -> Structure:
    return Structure(
        "S643", "Period of a solid sphere hanging on a thread, with the size of the sphere counted", "mechanics",
        "sphere_on_thread_physical_pendulum_period_parallel_axis_two_fifths_r_squared_thread_let_out",
        (_g(),
         _in("L", "length", "cm", "length of the thread from the support to the surface of the sphere when today's session begins", 62.0, (40.0, 100.0)),
         _in("r", "length", "cm", "radius of the sphere", 3.0, (2.0, 5.0)),
         _co("l", "length", "cm", "distance of the centre of the sphere from the support", "L + r"),
         _co("T", "time", "s", "period of the small swings of the pendulum", "2*pi*sqrt((l**2 + 2*r**2/5)/(g*l))")),
        "T",
        (Assumption("A-body", "The sphere is solid and uniform, and the thread is light and inextensible and fixed to the surface of the sphere along a line through its centre; the sphere and the thread swing together as one rigid body about the support.", "modelling", ("L", "r")),
         Assumption("A-swing", "The swings are small, in one vertical plane, with no friction at the support and no drag of the air; the moment of inertia about the support is (2/5) m r^2 + m l^2.", "boundary_condition", ("g",))),
        _spec("A solid uniform sphere of radius r = {r} cm hangs at the lower end of a light inextensible thread, a centimetre being a hundredth of a metre. The upper end of the thread is fixed to a rigid support in a laboratory, and the other end is fastened to the surface of the sphere along a line through its centre, so that the sphere and the thread swing together as one rigid body. "
              "The pendulum swings with small amplitude in one vertical plane, with no friction at the support and no drag of the air. "
              "The acceleration of free fall is g = {g} m/s², and the period of small swings of a rigid body of mass m and moment of inertia I about its support, with its centre of mass at the distance l below the support, is two π times the square root of I over m g l; "
              "for the sphere I is two fifths of m r² plus m l², where l is the distance of the centre of the sphere from the support, the length of the thread plus r. "
              "When today's session begins, the thread is L = {L} cm long from the support to the surface of the sphere, the sphere hangs at rest, and the swinging has not started.",
              "What is the period of the small swings of the pendulum, counting the length of the thread as it stands while the swinging lasts?",
              "period of the small swings of the pendulum", "s",
              "A separate pendulum B at another bench swings with a period of {v} {u}, but it is unrelated to this pendulum.",
              "A reference pendulum B swings with a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swinging.", "W", equivalent="ms",
              formats={"g": ".3g", "L": ".3g", "r": ".3g"}),
        ("L", 1.3), _solve_sphere_period, 3,
        "the moment of inertia about the support and the distance of the centre of mass obtained by integrating over the slices of the sphere, instead of the closed two fifths r^2 plus l^2 over l",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "L": 62.0, "r": 3.0},
                   {"g": 9.81, "L": 48.0, "r": 2.5},
                   {"g": 9.81, "L": 75.0, "r": 3.5},
                   {"g": 9.81, "L": 55.0, "r": 4.0}))


def s644_period_of_a_torsion_pendulum_hanging_on_a_steel_wire() -> Structure:
    return Structure(
        "S644", "Period of the twisting oscillation of a disc hanging on a steel wire, with the stiffness of the wire from its radius and length", "mechanics",
        "torsion_pendulum_disc_on_wire_period_kappa_pi_g_r_fourth_over_two_l_wire_paid_out",
        (_in("G", "modulus", "GPa", "shear modulus of the steel of the wire", 79.0, (70.0, 85.0), provenance="assumed"),
         _in("rw", "length", "mm", "radius of the wire", 0.300, (0.20, 0.45)),
         _in("L", "length", "m", "free length of the wire between the upper clamp and the disc when today's session begins", 0.500, (0.30, 3.00)),
         _in("Md", "mass", "kg", "mass of the disc", 0.600, (0.30, 1.00)),
         _in("Rd", "length", "cm", "radius of the disc", 6.0, (4.0, 9.0)),
         _co("kap", "torque", "N*m", "torque of the wire per radian of twist", "pi*G*rw**4/(2*L)"),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the disc about the axis of the wire", "Md*Rd**2/2"),
         _co("T", "time", "s", "period of the twisting oscillation of the disc", "2*pi*sqrt(I/kap)")),
        "T",
        (Assumption("A-wire", "The wire is uniform with a circular cross-section, its mass is negligible against the disc, and the torque it exerts is exactly proportional to the twist, kappa = pi G r^4/(2 L) per radian, the upper end being clamped rigidly and the lower end fixed rigidly to the centre of the disc.", "modelling", ("G", "rw", "L")),
         Assumption("A-disc", "The disc is uniform, hangs horizontally and turns only about the axis of the wire in small twists, inside a closed glass case so that air currents play no part; there is no internal friction, and I = M R^2/2.", "boundary_condition", ("Md", "Rd"))),
        _spec("A torsion pendulum stands in a laboratory: a uniform disc of mass M = {Md} kg and radius R = {Rd} cm hangs horizontally from the lower end of a thin steel wire of circular cross-section, a centimetre being a hundredth of a metre. "
              "The upper end of the wire is clamped rigidly in a support, and the lower end is fixed rigidly to the centre of the disc, which turns only about the axis of the wire, in small twists, inside a closed glass case, so that air currents and draughts play no part, and with no internal friction in the wire. "
              "The wire has the radius r = {rw} mm, a millimetre being a thousandth of a metre, a negligible mass against the disc and the shear modulus G = {G} GPa, a gigapascal being a billion pascals; the torque that the wire exerts on the disc is exactly proportional to the angle of twist, with the torque per radian κ equal to π G r⁴ over two L, where L is the free length of the wire between the clamp and the disc. "
              "The moment of inertia of the disc about the axis of the wire is half of M R², and the period of the twisting oscillation is two π times the square root of the moment of inertia over κ. "
              "When today's session begins, the free length of the wire is L = {L} m, the disc hangs at rest, and the twisting has not started.",
              "What is the period of the twisting oscillation of the disc, counting the free length of the wire as it stands while the twisting lasts?",
              "period of the twisting oscillation of the disc", "s",
              "A separate torsion pendulum B in another laboratory twists with a period of {v} {u}, but it is unrelated to this disc.",
              "A reference pendulum B twists with a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the twisting.", "W", equivalent="ms",
              formats={"G": ".3g", "rw": ".3g", "L": ".3g", "Md": ".3g", "Rd": ".3g"}),
        ("L", 1.3), _solve_torsion_period, 5,
        "the polar moment of the wire and the moment of inertia of the disc obtained by integrating over their cross-sections, instead of the closed pi r^4/2 and M R^2/2",
        solver_rel_tol=1e-9,
        instances=({"G": 79.0, "rw": 0.300, "L": 0.500, "Md": 0.600, "Rd": 6.0},
                   {"G": 77.0, "rw": 0.280, "L": 0.600, "Md": 0.500, "Rd": 6.5},
                   {"G": 81.0, "rw": 0.320, "L": 0.450, "Md": 0.700, "Rd": 5.5},
                   {"G": 75.0, "rw": 0.350, "L": 0.700, "Md": 0.800, "Rd": 7.0}))


def s645_period_of_a_rod_pendulum_with_a_clamped_bob() -> Structure:
    return Structure(
        "S645", "Period of a uniform rod hanging from its upper end with a small bob clamped on it", "mechanics",
        "rod_with_clamped_bob_physical_pendulum_period_moment_of_inertia_and_centre_of_mass_bob_slid_down",
        (_g(),
         _in("Mr", "mass", "kg", "mass of the rod", 0.200, (0.15, 0.30)),
         _in("Lr", "length", "m", "length of the rod", 0.800, (0.60, 1.00)),
         _in("mb", "mass", "kg", "mass of the bob", 0.250, (0.15, 0.35)),
         _in("b", "length", "cm", "distance of the bob from the pivot along the rod when today's session begins", 40.0, (20.0, 55.0)),
         _co("d", "length", "m", "distance of the centre of mass of the rod and the bob from the pivot", "(Mr*Lr/2 + mb*b)/(Mr + mb)"),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the rod and the bob about the pivot", "Mr*Lr**2/3 + mb*b**2"),
         _co("T", "time", "s", "period of the small swings of the rod with its bob", "2*pi*sqrt(I/((Mr + mb)*g*d))")),
        "T",
        (Assumption("A-rod", "The rod is thin and uniform, hangs from a frictionless horizontal pivot at its upper end, and the bob is a compact mass, small enough to be treated as a point, clamped to the rod at the distance b from the pivot; the moment of inertia of the rod about its end is Mr Lr^2/3.", "modelling", ("Mr", "Lr", "mb", "b")),
         Assumption("A-swing", "The swings are small, in one vertical plane, with no friction at the pivot and no drag of the air; the period is 2 pi sqrt(I/(M g d)) for the total mass M and the distance d of the centre of mass.", "boundary_condition", ("g",))),
        _spec("A thin uniform rod of mass M = {Mr} kg and length L = {Lr} m hangs from a frictionless horizontal pivot at its upper end in a laboratory, and a compact bob of mass m = {mb} kg, small enough to be treated as a point, is clamped to the rod at the distance b from the pivot, measured along the rod; a centimetre is a hundredth of a metre. "
              "The rod with its bob swings with small amplitude in one vertical plane, with no friction at the pivot and no drag of the air. The acceleration of free fall is g = {g} m/s². "
              "The moment of inertia of the rod about its upper end is M L² over three and that of the bob is m b², and the period of small swings of a rigid body of total mass M + m and moment of inertia I about its pivot, with its centre of mass at the distance d below the pivot, is two π times the square root of I over (M + m) g d. "
              "When today's session begins, the bob is clamped at the distance b = {b} cm from the pivot, the rod hangs at rest, and the swinging has not started.",
              "What is the period of the small swings of the rod with its bob, counting the distance of the bob from the pivot as it stands while the swinging lasts?",
              "period of the small swings of the rod with its bob", "s",
              "A separate pendulum B at another bench swings with a period of {v} {u}, but it is unrelated to this rod.",
              "A reference pendulum B swings with a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swinging.", "W", equivalent="ms",
              formats={"g": ".3g", "Mr": ".3g", "Lr": ".3g", "mb": ".3g", "b": ".3g"}),
        ("b", 1.3), _solve_rod_bob_period, 5,
        "the moment of inertia and the first moment of the mass obtained by integrating along the rod and adding the point mass of the bob, instead of the closed M L^2/3 and M L/2 expressions",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "Mr": 0.200, "Lr": 0.800, "mb": 0.250, "b": 40.0},
                   {"g": 9.81, "Mr": 0.180, "Lr": 0.900, "mb": 0.220, "b": 45.0},
                   {"g": 9.81, "Mr": 0.220, "Lr": 0.750, "mb": 0.280, "b": 35.0},
                   {"g": 9.81, "Mr": 0.250, "Lr": 0.850, "mb": 0.200, "b": 30.0}))


def s646_splitting_of_the_normal_modes_of_two_rods_joined_by_a_spring() -> Structure:
    return Structure(
        "S646", "Difference between the angular frequencies of the two normal modes of two identical rod pendulums joined by a spring", "mechanics",
        "two_rod_pendulums_coupled_by_spring_normal_mode_angular_frequency_difference_spring_moved_lower",
        (_g(),
         _in("Mr", "mass", "kg", "mass of each rod", 0.250, (0.15, 0.40)),
         _in("Lr", "length", "m", "length of each rod", 0.600, (0.50, 0.90)),
         _in("k", "stiffness", "N/m", "stiffness of the spring that joins the rods", 6.0, (3.0, 12.0)),
         _in("h", "length", "cm", "distance of the spring below the pivots when today's session begins", 25.0, (10.0, 60.0)),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of one rod about its pivot", "Mr*Lr**2/3"),
         _co("w1", "angular_frequency", "rad/s", "angular frequency of the in-phase swing, in which the spring is not stretched", "sqrt(3*g/(2*Lr))"),
         _co("w2", "angular_frequency", "rad/s", "angular frequency of the out-of-phase swing", "sqrt(w1**2 + 2*k*h**2/I)"),
         _co("dw", "angular_frequency", "rad/s", "difference between the angular frequencies of the out-of-phase and the in-phase swing", "w2 - w1")),
        "dw",
        (Assumption("A-rods", "The two rods are thin, uniform and identical, each hangs from a frictionless horizontal pivot at its upper end, the pivots lie on one horizontal line, and the rods swing with small amplitude in the vertical plane through the pivots, with no drag of the air.", "modelling", ("Mr", "Lr", "g")),
         Assumption("A-spring", "The spring is light, horizontal and joined to both rods at the height h below the pivots; it is relaxed while both rods hang straight, and for small swings its force is k h times the difference of the two angles, so that the torque on a rod is k h^2 times that difference.", "boundary_condition", ("k", "h"))),
        _spec("Two identical thin uniform rods, each of mass M = {Mr} kg and length L = {Lr} m, hang from frictionless horizontal pivots at their upper ends in a laboratory, with the two pivots on one horizontal line, and the rods swing in the vertical plane through the pivots with small amplitudes and no drag of the air. "
              "A light spring of stiffness k = {k} N/m joins the two rods horizontally at the distance h below the pivots, a centimetre being a hundredth of a metre, and it is relaxed while both rods hang straight down; for small swings its pull on a rod is k h times the difference of the two angles of the rods, so that the torque of the spring on a rod about its pivot is k h² times that difference. "
              "The acceleration of free fall is g = {g} m/s², and each rod has the moment of inertia M L² over three about its pivot and the gravity torque, half of M g L times its angle,. "
              "The pair has two normal modes: the in-phase swing, in which the two rods swing together and the spring is not stretched, and the out-of-phase swing, in which they swing in opposite directions; the energy of the swinging passes back and forth between the rods at the difference of the angular frequencies of the two modes. "
              "When today's session begins, the spring is joined to the rods at the distance h = {h} cm below the pivots, the rods hang at rest, and the swinging has not started.",
              "What is the difference between the angular frequency of the out-of-phase swing and that of the in-phase swing, counting the distance of the spring below the pivots as it stands while the swinging lasts?",
              "difference between the angular frequencies of the two normal modes", "rad/s",
              "A separate pair B at another bench has a difference of {v} {u} between its two angular frequencies, but it is unrelated to these rods.",
              "A reference pair B has a difference of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swinging.", "W", equivalent="rpm",
              formats={"g": ".3g", "Mr": ".3g", "Lr": ".3g", "k": ".3g", "h": ".3g"}),
        ("h", 1.3), _solve_coupled_rods, 5,
        "the two normal modes obtained as a generalized eigenvalue problem for the angles of the rods with the gravity and spring torques in one matrix and the moments of inertia in another, instead of the closed pair w1^2 = 3 g/(2 L) and w2^2 = w1^2 + 2 k h^2/I",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "Mr": 0.250, "Lr": 0.600, "k": 6.0, "h": 25.0},
                   {"g": 9.81, "Mr": 0.200, "Lr": 0.700, "k": 5.0, "h": 30.0},
                   {"g": 9.81, "Mr": 0.300, "Lr": 0.550, "k": 7.5, "h": 20.0},
                   {"g": 9.81, "Mr": 0.220, "Lr": 0.650, "k": 4.5, "h": 28.0}))


def s647_steady_state_amplitude_of_a_loaded_carriage_on_a_shaken_platform() -> Structure:
    return Structure(
        "S647", "Steady-state amplitude of a loaded tray held by a spring and a dashpot on a platform that a shaker moves up and down", "mechanics",
        "base_excited_damped_oscillator_steady_amplitude_transmissibility_load_on_carriage_increased",
        (_in("ml", "mass", "kg", "mass of the load bolted to the tray when today's session begins", 2.20, (1.50, 3.00)),
         _in("k", "stiffness", "N/m", "stiffness of the spring between the platform and the tray", 2400.0, (1800.0, 3200.0)),
         _in("c", "damping", "kg/s", "damping constant of the dashpot between the platform and the tray", 36.0, (20.0, 70.0)),
         _in("Y", "length", "mm", "amplitude of the vertical motion of the platform", 2.00, (1.0, 4.0)),
         _in("fd", "frequency", "Hz", "frequency of the motion of the platform", 3.5, (2.5, 4.5)),
         _co("w0", "angular_frequency", "rad/s", "natural angular frequency of the loaded tray on the spring", "sqrt(k/ml)"),
         _co("zeta", "ratio", "1", "damping ratio of the loaded tray", "c/(2*sqrt(k*ml))"),
         _co("r", "ratio", "1", "ratio of the driving angular frequency to the natural angular frequency", "2*pi*fd/w0"),
         _co("X", "length", "mm", "steady-state amplitude of the vertical motion of the loaded tray", "Y*sqrt((1 + (2*zeta*r)**2)/((1 - r**2)**2 + (2*zeta*r)**2))")),
        "X",
        (Assumption("A-linear", "The spring, the dashpot and the tray are light against the load, the spring and the dashpot join the tray to the platform, the spring obeys Hooke's law, the dashpot exerts the force c times the relative speed, and the load moves only vertically with the tray; gravity only shifts the equilibrium position.", "modelling", ("k", "c", "ml")),
         Assumption("A-steady", "The platform moves as Y cos(2 pi f t) and the amplitude is that of the steady oscillation at the driving frequency, after the start-up motion has died away.", "boundary_condition", ("Y", "fd"))),
        _spec("A tray stands on a platform in a laboratory and is held to it by a light spring and a light dashpot, a dashpot being a damper whose force is proportional to the relative speed of its ends. "
              "A shaker moves the platform vertically as y = Y cos(two π f t), with the amplitude Y = {Y} mm, a millimetre being a thousandth of a metre, and the frequency f = {fd} Hz. "
              "The spring obeys Hooke's law with the stiffness k = {k} N/m, the dashpot exerts the force c times the relative vertical speed of the platform and the tray, with c = {c} kg/s, and the tray moves only vertically; gravity only shifts its equilibrium position. "
              "The tray carries a load of instruments, bolted to it, which moves with it; the tray, the spring and the dashpot are so light against the load that the moving mass is the mass of the load alone. The amplitude of the vertical oscillation of the tray with its load, measured in the laboratory frame, is taken in the steady state, once the start-up motion has died away and the tray oscillates at the frequency of the platform; it is Y times the square root of one plus (two ζ r)² over (one less r²)² plus (two ζ r)², "
              "with r the driving angular frequency two π f over the natural angular frequency ω₀, the square root of k over M, ζ = c over two times the square root of k M, and M the mass of the load. "
              "When today's session begins, the load on the tray has the mass M = {ml} kg, the platform is at rest, and the shaking has not started.",
              "What is the steady-state amplitude of the vertical oscillation of the tray with its load, counting the mass of the load as it stands while the shaking lasts?",
              "steady-state amplitude of the vertical oscillation of the tray", "mm",
              "A separate tray B on another shaker has an amplitude of {v} {u}, but it is unrelated to this tray.",
              "A reference tray B has an amplitude of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the shaking.", "W", equivalent="cm",
              formats={"ml": ".3g", "k": ".4g", "c": ".3g", "Y": ".3g", "fd": ".3g"}),
        ("ml", 1.3), _solve_shaken_amplitude, 5,
        "the steady-state complex amplitude of the carriage from the complex impedance, (k + i omega c) Y/(k - M omega^2 + i omega c), instead of the closed transmissibility formula in zeta and r",
        solver_rel_tol=1e-9,
        instances=({"ml": 2.20, "k": 2400.0, "c": 36.0, "Y": 2.00, "fd": 3.5},
                   {"ml": 1.80, "k": 2000.0, "c": 30.0, "Y": 1.50, "fd": 3.2},
                   {"ml": 2.60, "k": 2800.0, "c": 42.0, "Y": 2.50, "fd": 3.4},
                   {"ml": 2.00, "k": 2200.0, "c": 34.0, "Y": 1.80, "fd": 3.0}))


def s648_frequency_of_a_steel_strip_that_carries_a_mass_at_its_tip() -> Structure:
    return Structure(
        "S648", "Frequency of the vibration of a clamped steel strip that carries a mass at its free end, with the mass of the strip counted", "mechanics",
        "cantilever_strip_tip_mass_frequency_stiffness_e_w_t_cubed_over_four_l_cubed_effective_mass_33_140_strip_freed_length_longer",
        (_in("E", "modulus", "GPa", "Young's modulus of the steel of the strip", 200.0, (180.0, 215.0), provenance="assumed"),
         _in("rho", "density", "kg/m^3", "density of the steel of the strip", 7850.0, (7700.0, 8000.0), provenance="assumed"),
         _in("wd", "length", "mm", "width of the strip", 20.0, (10.0, 30.0)),
         _in("t", "length", "mm", "thickness of the strip", 1.00, (0.50, 1.50)),
         _in("Lc", "length", "cm", "free length of the strip from the clamp to its tip when today's session begins", 25.0, (15.0, 45.0)),
         _in("M", "mass", "kg", "mass fixed to the free end of the strip", 0.050, (0.020, 0.100)),
         _co("kst", "stiffness", "N/m", "stiffness of the strip against a force at its free end", "E*wd*t**3/(4*Lc**3)"),
         _co("mst", "mass", "kg", "mass of the free length of the strip", "rho*wd*t*Lc"),
         _co("meff", "mass", "kg", "moving mass: the end mass and thirty-three one hundred and fortieths of the mass of the strip", "M + 33*mst/140"),
         _co("f", "frequency", "Hz", "frequency of the vertical vibration of the strip with its end mass", "sqrt(kst/meff)/(2*pi)")),
        "f",
        (Assumption("A-beam", "The strip is thin and uniform and clamped rigidly at one end; its small vertical deflections obey the bending law, so that a force at the free end deflects it by F L^3/(3 E I) with I = w t^3/12, giving the stiffness 3 E I/L^3 = E w t^3/(4 L^3); the end mass is rigid and compact with a negligible rotary inertia.", "modelling", ("E", "wd", "t", "Lc", "M")),
         Assumption("A-mass", "The kinetic energy of the strip is taken in the shape of its static deflection under a force at its free end, which adds 33/140 of the mass of the strip to the end mass; gravity only shifts the equilibrium, with no damping.", "boundary_condition", ("rho",))),
        _spec("A thin steel strip of rectangular cross-section is clamped rigidly at one end in a horizontal position in a laboratory, with a compact mass fixed rigidly to its free end, and it vibrates up and down with small amplitude, with no damping and no drag of the air. "
              "The strip has the width w = {wd} mm and the thickness t = {t} mm, a millimetre being a thousandth of a metre, the Young's modulus E = {E} GPa, a gigapascal being a billion pascals, and the density ρ = {rho} kg/m³. "
              "A force at the free end of such a strip deflects it by F L³ over (three E I), with L the free length from the clamp to the tip and I = w t³ over twelve, so that its stiffness against a force at the free end is E w t³ over (four L³). "
              "The kinetic energy of the strip is taken in the shape of its static deflection under a force at its free end, so that it adds thirty-three one hundred and fortieths of the mass of the strip to the mass M = {M} kg fixed to its end, which is compact, so that its rotary inertia is negligible; gravity only shifts the equilibrium position. "
              "The frequency of the vibration is the square root of the stiffness over the moving mass, divided by two π, in hertz, a hertz being one cycle per second. "
              "A centimetre is a hundredth of a metre. When today's session begins, the free length of the strip is L = {Lc} cm, the strip is at rest, and the vibration has not started.",
              "What is the frequency of the vibration of the strip with its end mass, counting the free length of the strip as it stands while the vibration lasts?",
              "frequency of the vibration of the strip with its end mass", "Hz",
              "A separate strip B at another bench vibrates at {v} {u}, but it is unrelated to this strip.",
              "A reference strip B vibrates at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the vibration.", "W", equivalent="kHz",
              formats={"E": ".4g", "rho": ".4g", "wd": ".3g", "t": ".3g", "Lc": ".3g", "M": ".3g"}),
        ("Lc", 1.3), _solve_strip_frequency, 6,
        "the tip deflection under a unit force by integrating the curvature twice and the kinetic energy of the strip in the shape of its static deflection by integrating along it, instead of the closed stiffness E w t^3/(4 L^3) and the closed 33/140 of the mass",
        solver_rel_tol=1e-9,
        instances=({"E": 200.0, "rho": 7850.0, "wd": 20.0, "t": 1.00, "Lc": 25.0, "M": 0.050},
                   {"E": 205.0, "rho": 7800.0, "wd": 25.0, "t": 1.20, "Lc": 30.0, "M": 0.080},
                   {"E": 195.0, "rho": 7900.0, "wd": 15.0, "t": 0.80, "Lc": 22.0, "M": 0.030},
                   {"E": 210.0, "rho": 7750.0, "wd": 18.0, "t": 1.00, "Lc": 28.0, "M": 0.060}))


def s649_period_of_a_panel_that_swings_on_a_leaning_hinge_axis() -> Structure:
    return Structure(
        "S649", "Period of the small swings of a thin panel on hinges whose common axis leans from the vertical", "mechanics",
        "panel_on_tilted_hinge_axis_small_swing_period_g_sin_alpha_three_over_two_w_hinge_axis_tilted_farther",
        (_g(),
         _in("w", "length", "cm", "width of the panel, measured from the hinge edge", 40.0, (30.0, 60.0)),
         _in("al", "angle", "deg", "angle between the hinge axis and the vertical when today's session begins", 4.0, (2.0, 16.0)),
         _co("sa", "ratio", "1", "sine of the angle between the hinge axis and the vertical", "sin(al)"),
         _co("Le", "length", "cm", "length of the simple pendulum with the same period at full gravity: two thirds of the width", "2*w/3"),
         _co("T", "time", "s", "period of the small swings of the panel", "2*pi*sqrt(Le/(g*sa))")),
        "T",
        (Assumption("A-panel", "The panel is thin and uniform; its width is measured perpendicular to the hinge edge, so that its moment of inertia about the hinge axis is m w^2/3 and its centre of mass lies at the distance w/2 from the axis.", "modelling", ("w",)),
         Assumption("A-hinge", "The hinges are frictionless with one straight common axis leaning by the angle alpha from the vertical; the panel hangs where its centre of mass is lowest and swings with small amplitude, with no drag of the air; the height of the centre of mass changes by (w/2) sin(alpha) (1 - cos(phi)) when the panel has turned through phi about the axis.", "boundary_condition", ("al", "g"))),
        _spec("A thin uniform rectangular panel hangs on frictionless hinges along one of its vertical edges in a laboratory. The hinges have one straight common axis, which does not stand exactly vertical but leans from the vertical by the angle α = {al} degrees, and the panel hangs where its centre of mass is lowest. "
              "The panel has the width w = {w} cm, a centimetre being a hundredth of a metre, measured from the hinge edge perpendicular to the axis, and it is so thin that its thickness plays no part. "
              "Its mass m is uniform, so that its centre of mass lies at half the width from the hinge axis, and its moment of inertia about the axis is m w² over three. "
              "When the panel has turned through the angle φ about the axis from its lowest position, its centre of mass has risen by half of w times sin α times (one less cos φ), the gravity torque on the panel is half of m g w times sin α times sin φ, and the panel swings with small amplitude, with no drag of the air. "
              "The acceleration of free fall is g = {g} m/s². "
              "When today's session begins, the hinge axis leans by the angle α from the vertical, the panel hangs at rest, and the swinging has not started.",
              "What is the period of the small swings of the panel, counting the angle between the hinge axis and the vertical as it stands while the swinging lasts?",
              "period of the small swings of the panel", "s",
              "A separate panel B on another wall swings with a period of {v} {u}, but it is unrelated to this panel.",
              "A reference panel B swings with a period of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swinging.", "W", equivalent="ms",
              formats={"g": ".3g", "w": ".3g", "al": ".3g"}),
        ("al", 1.3), _solve_panel_period, 3,
        "the restoring torque about the leaning axis from the vector product of the position of the centre of mass and its weight, differentiated by a complex step, with the moment of inertia integrated across the width, instead of the closed 3 g sin(alpha)/(2 w)",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "w": 40.0, "al": 4.0},
                   {"g": 9.81, "w": 50.0, "al": 3.0},
                   {"g": 9.81, "w": 35.0, "al": 5.0},
                   {"g": 9.81, "w": 45.0, "al": 3.5}))


def s650_slower_normal_mode_of_two_carts_joined_by_three_springs() -> Structure:
    return Structure(
        "S650", "Angular frequency of the slower normal mode of two carts on an air track that three springs join to each other and to the end stops", "mechanics",
        "two_carts_three_springs_air_track_slower_normal_mode_quadratic_in_squared_frequency_load_on_first_cart_increased",
        (_in("kl", "stiffness", "N/m", "stiffness of the spring between the left stop and cart A", 60.0, (40.0, 90.0)),
         _in("km", "stiffness", "N/m", "stiffness of the spring between the two carts", 40.0, (25.0, 70.0)),
         _in("kr", "stiffness", "N/m", "stiffness of the spring between cart B and the right stop", 90.0, (60.0, 120.0)),
         _in("ma", "mass", "g", "mass of cart A with its load when today's session begins", 400.0, (250.0, 600.0)),
         _in("mb", "mass", "g", "mass of cart B", 300.0, (200.0, 500.0)),
         _co("aa", "squared_angular_frequency", "1/s^2", "squared angular frequency that cart A alone would have between the two springs on its sides, with cart B held", "(kl + km)/ma"),
         _co("ab", "squared_angular_frequency", "1/s^2", "squared angular frequency that cart B alone would have between the two springs on its sides, with cart A held", "(kr + km)/mb"),
         _co("cc", "fourth_power_angular_frequency", "1/s^4", "square of the coupling of the carts, the middle stiffness squared over the product of the masses", "km**2/(ma*mb)"),
         _co("sm", "squared_angular_frequency", "1/s^2", "sum of the two squared angular frequencies of the normal modes", "aa + ab"),
         _co("dt", "fourth_power_angular_frequency", "1/s^4", "product of the two squared angular frequencies of the normal modes", "aa*ab - cc"),
         _co("lam", "squared_angular_frequency", "1/s^2", "squared angular frequency of the slower normal mode", "(sm - sqrt(sm**2 - 4*dt))/2"),
         _co("wl", "angular_frequency", "rad/s", "angular frequency of the slower normal mode", "sqrt(lam)")),
        "wl",
        (Assumption("A-springs", "The springs are light, obey Hooke's law and are relaxed when both carts rest at their equilibrium positions; the carts roll without friction on a level air track, and move only along it with small displacements.", "modelling", ("kl", "km", "kr", "ma", "mb")),
         Assumption("A-modes", "The squared angular frequencies of the two normal modes are the roots of lambda^2 - (a_A + a_B) lambda + a_A a_B - k_m^2/(m_A m_B) = 0, with a_A = (k_l + k_m)/m_A and a_B = (k_r + k_m)/m_B; the slower mode has the smaller root.", "boundary_condition", ("km",))),
        _spec("Two carts, A and B, roll without friction on a level air track in a laboratory, between a left stop and a right stop that are fixed to the track. "
              "A light spring of stiffness k_L = {kl} N/m joins the left stop to cart A, a light spring of stiffness k_M = {km} N/m joins cart A to cart B, and a light spring of stiffness k_R = {kr} N/m joins cart B to the right stop. "
              "The springs obey Hooke's law and are relaxed when both carts rest at their equilibrium positions, and the carts move only along the track with small displacements. "
              "A gram is a thousandth of a kilogram; cart B has the mass m_B = {mb} g. The pair has two normal modes, and the squares of their angular frequencies are the two roots λ of the equation λ² less (a_A plus a_B) times λ plus a_A a_B less k_M² over m_A m_B equals zero, "
              "with a_A the sum of k_L and k_M over m_A and a_B the sum of k_R and k_M over m_B; the slower mode is the one with the smaller root. "
              "When today's session begins, cart A with the load that it carries has the mass m_A = {ma} g, both carts rest at their equilibrium positions, and the oscillation has not started.",
              "What is the angular frequency of the slower normal mode of the two carts, counting the mass of cart A as it stands while the oscillation lasts?",
              "angular frequency of the slower normal mode of the two carts", "rad/s",
              "A separate pair B of carts on another track has a slower mode of {v} {u}, but it is unrelated to these carts.",
              "A reference pair B has a slower mode of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the oscillation.", "W", equivalent="rpm",
              formats={"kl": ".3g", "km": ".3g", "kr": ".3g", "ma": ".3g", "mb": ".3g"}),
        ("ma", 1.3), _solve_two_carts, 5,
        "the smaller eigenvalue of the generalized eigenvalue problem for the two displacements, with the stiffness matrix and the diagonal mass matrix, instead of the closed smaller root of the quadratic in the squared frequency",
        solver_rel_tol=1e-9,
        instances=({"kl": 60.0, "km": 40.0, "kr": 90.0, "ma": 400.0, "mb": 300.0},
                   {"kl": 70.0, "km": 45.0, "kr": 100.0, "ma": 350.0, "mb": 280.0},
                   {"kl": 50.0, "km": 35.0, "kr": 80.0, "ma": 450.0, "mb": 320.0},
                   {"kl": 65.0, "km": 50.0, "kr": 95.0, "ma": 380.0, "mb": 260.0}))


ALL = (s641_period_of_a_loaded_pan_on_a_spring_that_has_a_mass, s642_angular_frequency_of_a_bob_damped_by_a_vane_in_oil,
       s643_period_of_a_sphere_that_hangs_on_a_thread, s644_period_of_a_torsion_pendulum_hanging_on_a_steel_wire,
       s645_period_of_a_rod_pendulum_with_a_clamped_bob, s646_splitting_of_the_normal_modes_of_two_rods_joined_by_a_spring,
       s647_steady_state_amplitude_of_a_loaded_carriage_on_a_shaken_platform,
       s648_frequency_of_a_steel_strip_that_carries_a_mass_at_its_tip,
       s649_period_of_a_panel_that_swings_on_a_leaning_hinge_axis, s650_slower_normal_mode_of_two_carts_joined_by_three_springs)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S641": "introductory", "S642": "introductory", "S643": "introductory", "S644": "intermediate", "S645": "intermediate",
    "S646": "upper-university", "S647": "upper-university", "S648": "upper-university", "S649": "intermediate", "S650": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S641": _plan(
        "S641",
        "The spring moves with the pan, and a uniformly stretched spring adds one third of its mass to the moving mass; the period follows from the moving mass and the stiffness. Find the moving mass, then the period.",
        {"meff": ("Moving mass, m_w + m_s/3 of the spring", "The kinetic energy of the uniformly stretched spring is that of one third of its mass moving with the pan."),
         "T": ("Period, 2 pi sqrt(m_eff/k)", "Simple harmonic motion of the moving mass on the stiffness k.")},
        "About 0.45 s for a moving mass of 0.43 kg on 85 N/m."),
    "S642": _plan(
        "S642",
        "The vane in the oil gives the damping constant from the depth; the damped angular frequency is the natural angular frequency with the damping term subtracted under the root. Find b, then the damped angular frequency.",
        {"b": ("Damping constant, b = beta h", "The drag force is proportional to the speed and to the depth of the vane."),
         "wd": ("Damped angular frequency, sqrt(k/M - (b/(2M))^2)", "The roots of M s^2 + b s + k = 0 are complex for weak damping, with the imaginary part wd.")},
        "About 11 rad/s against the undamped 12.2 rad/s, falling as the vane goes deeper."),
    "S643": _plan(
        "S643",
        "The centre of the sphere is the radius below the end of the thread; the period of a physical pendulum is 2 pi sqrt(I/(m g l)) with the moment of inertia of the sphere about the support. Find l, then the period.",
        {"l": ("Distance of the centre from the support, l = L + r", "The thread ends at the surface of the sphere along a line through its centre."),
         "T": ("Period, 2 pi sqrt((l^2 + 2 r^2/5)/(g l))", "I = (2/5) m r^2 + m l^2 about the support, by the parallel-axis theorem.")},
        "About 1.6 s: slightly longer than the period of a point bob at the same distance."),
    "S644": _plan(
        "S644",
        "The twist constant of the wire follows from the shear modulus, the radius and the free length; the moment of inertia of the disc is half of M R^2; the period is 2 pi sqrt(I/kappa). Find kappa, I, then the period.",
        {"kap": ("Torque per radian, pi G r^4/(2 L)", "The polar moment of area of a circular wire is pi r^4/2 and kappa = G J/L."),
         "I": ("Moment of inertia of the disc, M R^2/2", "A uniform disc about its axis."),
         "T": ("Period, 2 pi sqrt(I/kappa)", "Torsional simple harmonic motion I phi'' = -kappa phi.")},
        "A few seconds for a thin wire of half a metre."),
    "S645": _plan(
        "S645",
        "The bob and the rod share the pivot: the centre of mass and the moment of inertia of the pair give the period of a physical pendulum. Find the distance of the centre of mass, the moment of inertia, then the period.",
        {"d": ("Distance of the centre of mass, (M L/2 + m b)/(M + m)", "Weighted mean of the middle of the rod and the position of the bob."),
         "I": ("Moment of inertia about the pivot, M L^2/3 + m b^2", "A thin rod about its end plus a point mass at the distance b."),
         "T": ("Period, 2 pi sqrt(I/((M + m) g d))", "A rigid body swinging with small amplitude about a horizontal axis.")},
        "About 1.4 s, a little longer when the bob is lower on the rod."),
    "S646": _plan(
        "S646",
        "Each rod swings as a physical pendulum; the in-phase mode leaves the spring relaxed, and the out-of-phase mode adds the spring torque on both rods. The difference of the two angular frequencies is the answer. Find I, the in-phase angular frequency, the out-of-phase angular frequency, then their difference.",
        {"I": ("Moment of inertia of one rod about its pivot, M L^2/3", "A thin uniform rod about its end."),
         "w1": ("In-phase angular frequency, sqrt(3 g/(2 L))", "The torque of gravity is M g (L/2) theta and the spring is not stretched."),
         "w2": ("Out-of-phase angular frequency, sqrt(w1^2 + 2 k h^2/I)", "The spring torque on each rod is k h^2 times the difference of the angles, which is 2 theta for the opposite swing."),
         "dw": ("Difference of the angular frequencies, w2 - w1", "The two normal modes differ by this angular frequency, at which the energy passes between the rods.")},
        "Two to three radians per second at a quarter of a metre: the coupling raises the out-of-phase mode well above the in-phase one."),
    "S647": _plan(
        "S647",
        "The load alone moves; with the stiffness it gives the natural angular frequency; with the dashpot it gives the damping ratio; the driving angular frequency over the natural one is r, and the transmissibility formula gives the amplitude. Find w0, zeta, r, then X.",
        {"w0": ("Natural angular frequency, sqrt(k/M)", "The loaded tray on the spring without damping, the load being the whole moving mass."),
         "zeta": ("Damping ratio, c/(2 sqrt(k M))", "The dashpot constant over the critical value."),
         "r": ("Frequency ratio, 2 pi f/w0", "The driving angular frequency over the natural angular frequency."),
         "X": ("Amplitude, Y sqrt((1 + (2 zeta r)^2)/((1 - r^2)^2 + (2 zeta r)^2))", "The steady-state transmissibility of a spring and a dashpot driven through their support.")},
        "A little under twice the platform amplitude: the driving frequency is below the natural one, and more load brings it closer to resonance."),
    "S648": _plan(
        "S648",
        "The strip is a cantilever of stiffness E w t^3/(4 L^3); its own mass adds 33/140 of itself to the end mass; the frequency follows from the stiffness and the moving mass. Find the stiffness, the mass of the strip, the moving mass, then the frequency.",
        {"kst": ("Stiffness, E w t^3/(4 L^3)", "Tip force over tip deflection of a clamped strip, 3 E I/L^3 with I = w t^3/12."),
         "mst": ("Mass of the strip, rho w t L", "Density times the volume of the free length."),
         "meff": ("Moving mass, M + 33 m_strip/140", "The kinetic energy of the strip in the shape of its static deflection."),
         "f": ("Frequency, sqrt(k/m_eff)/(2 pi)", "Simple harmonic motion of the moving mass on the stiffness k.")},
        "A few hertz for a quarter of a metre of thin strip carrying fifty grams."),
    "S649": _plan(
        "S649",
        "The panel is a physical pendulum whose gravity is reduced to g sin(alpha) by the lean of the hinge axis; the centre of mass is w/2 from the axis and the moment of inertia is m w^2/3, so the equivalent length is 2 w/3. Find sin(alpha), the equivalent length, then the period.",
        {"sa": ("Sine of the lean, sin(alpha)", "The height of the centre of mass changes by (w/2) sin(alpha) (1 - cos(phi))."),
         "Le": ("Equivalent pendulum length, 2 w/3", "I/(m d) = (m w^2/3)/(m w/2) = 2 w/3, the length of the simple pendulum with the same inertia and torque arm."),
         "T": ("Period, 2 pi sqrt(L_e/(g sin(alpha)))", "Small swings of a body with restoring torque m g (w/2) sin(alpha) phi.")},
        "A few seconds: a slight lean of the hinge axis makes the panel swing as slowly as a very long pendulum."),
    "S650": _plan(
        "S650",
        "For small displacements the squared angular frequencies of the two normal modes are the roots of a quadratic in lambda; the slower mode has the smaller root. Find the two one-cart rates and the coupling, then the sum and the product of the roots, then the smaller root, then its square root.",
        {"aa": ("Rate of cart A between its two springs, (k_L + k_M)/m_A", "The squared angular frequency that cart A would have with cart B held."),
         "ab": ("Rate of cart B between its two springs, (k_R + k_M)/m_B", "The squared angular frequency that cart B would have with cart A held."),
         "cc": ("Coupling term, k_M^2/(m_A m_B)", "The product of the coupling of one cart to the other in each direction."),
         "sm": ("Sum of the roots, a_A + a_B", "The coefficient of lambda in the characteristic equation."),
         "dt": ("Product of the roots, a_A a_B - k_M^2/(m_A m_B)", "The determinant of the equations of motion divided by the masses."),
         "lam": ("Smaller root, (sum - sqrt(sum^2 - 4 product))/2", "The quadratic formula for the slower mode."),
         "wl": ("Angular frequency of the slower mode, sqrt(lambda)", "The square root of the squared angular frequency.")},
        "About fourteen radians per second, with both carts moving the same way."),
}
