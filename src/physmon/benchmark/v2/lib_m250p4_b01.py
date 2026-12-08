"""M500 phase 4, batch b01: ten new DECOY-v2 structures S401 to S410 in rigid-body mechanics (a thin-walled pipe rolling down a ramp, the
spin-up of a rim flywheel by a pulled cord, the tip speed of a hinged bar swinging down, the precession period of a gyroscope wheel, the
descent time of a Maxwell wheel, the impulse at the pivot of a struck bar, the spin of a stool after dumbbells are pulled in, the
acceleration of a ball on a hinged rod at release, the slow steady precession of a top, the tension in the cord that drags a rolling
cylinder up an incline), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p3_grav.py`: a typed graph of input and computed
nodes, an independently coded numeric solver (a linear system for the rolling constraint and an ODE with a stopping event for the roll
down the ramp, the descent of the Maxwell wheel and the swing of the bar; an ODE for the spin-up; the vector torque equation for the
gyroscope; a three-unknown linear system for the impulse; an ODE for the pull-in of the dumbbells; a two-unknown linear system for the
hinged rod; a bracketing root finder for the steady precession of the top; a four-unknown linear system for the cylinder and bucket),
four numeric instantiations and a relevant edit that moves the answer. Every stated physical constant (g) is an input node with
provenance "assumed". Every answer-deciding condition (rigid and uniform bodies, rolling without slipping, light cords and axles,
frictionless pivots, no air resistance, steady precession) is stated in the base context; the role quantities of the v2.1 specs are in
`roles_m250p4_b01.py`. No numeral appears in a context except as an input node.

Rigid-body rotation is the topic of every structure here, and the batch avoids the programs of S01, S05, S34, S36, S38, S208 and S209
(the massive-pulley Atwood machine, the disc under a torque, the sphere rolled up an incline, the physical pendulum, the ladder and the two
colliding discs and the rod struck by clay).

Units that `dimensions.py` does not list (mass per metre) are registered below, once, before any node is built.

Level: S401, S402, S403 introductory; S405, S407, S410 intermediate (three relations); S404, S406, S408, S409 upper-university.
Relations (computed nodes): S401 2, S402 2, S403 2, S404 4, S405 3, S406 5, S407 3, S408 4, S409 5, S410 3.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    extra = (("kg/m", dm.dim(M=1) / dm.dim(L=1), 1.0),)
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_pipe_roll_time(g, theta, s):
    # Per unit mass and unit radius: translation along the slope, the torque of the friction on the rim (I = m R^2) and the rolling
    # constraint as a linear system in (a, f, alpha); then the run of length s as an ODE stopped by an event.
    matrix = np.array([[1.0, 1.0, 0.0], [0.0, -1.0, 1.0], [1.0, 0.0, -1.0]])
    rhs = np.array([g * math.sin(theta), 0.0, 0.0])
    a = float(np.linalg.solve(matrix, rhs)[0])

    def rhs_ode(t, y):
        return [y[1], a]

    def foot(t, y):
        return y[0] - s

    foot.terminal = True
    sol = solve_ivp(rhs_ode, (0.0, 1.0e4), [0.0, 0.0], events=foot, method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.t_events[0][0])


def _solve_flywheel_spin(mass, radius, force, t):
    # The angular speed as the integral of the angular acceleration (torque F R over I = M R^2) over the time of the pull.
    def rhs(_t, y):
        return [force * radius / (mass * radius * radius)]

    sol = solve_ivp(rhs, (0.0, t), [0.0], method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.y[0][-1])


def _solve_bar_tip_speed(g, length):
    # The swing as an ODE for the angle below the horizontal (angular acceleration 3 g cos(phi) / (2 L) from the torque of the weight over
    # I = m L^2 / 3) stopped by an event at the vertical; the tip speed is the angular speed times the length.
    def rhs(_t, y):
        return [y[1], 1.5 * g * math.cos(y[0]) / length]

    def vertical(_t, y):
        return y[0] - math.pi / 2.0

    vertical.terminal = True
    sol = solve_ivp(rhs, (0.0, 1.0e3), [0.0, 0.0], events=vertical, method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.y_events[0][0][1] * length)


def _solve_gyro_period(g, mass, radius, spin, arm):
    # The vector torque equation: the angular momentum of the wheel along the axle plus the vertical part, the rate of change of which
    # for a steady precession Omega about the vertical is Omega z x L; the precession rate is the root of the balance with the torque of
    # the weight about the pivot, found by bracketing, and the period is 2 pi over it.
    axis_inertia = mass * radius * radius
    ex, ez = np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])
    torque = np.cross(arm * ex, -mass * g * ez)

    def mismatch(omega):
        angular_momentum = axis_inertia * spin * ex + (0.5 * axis_inertia + mass * arm * arm) * omega * ez
        return float(np.cross(omega * ez, angular_momentum)[1] - torque[1])

    precession = brentq(mismatch, 1e-9, 1.0e3, xtol=1e-14, rtol=1e-14)
    return float(2.0 * math.pi / precession)


def _solve_maxwell_time(g, wheel_radius, axle_radius, s):
    # Per unit mass: the downward motion of the wheel, the tension of the two strings and the rolling constraint of the unwinding on the
    # axle as a linear system in (a, T, alpha); then the descent of length s as an ODE stopped by an event.
    inertia = 0.5 * wheel_radius ** 2
    matrix = np.array([[1.0, 1.0, 0.0], [0.0, axle_radius, -inertia], [1.0, 0.0, -axle_radius]])
    rhs = np.array([g, 0.0, 0.0])
    a = float(np.linalg.solve(matrix, rhs)[0])

    def rhs_ode(_t, y):
        return [y[1], a]

    def end(_t, y):
        return y[0] - s

    end.terminal = True
    sol = solve_ivp(rhs_ode, (0.0, 1.0e5), [0.0, 0.0], events=end, method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.t_events[0][0])


def _solve_struck_bar_pivot_impulse(lam, length, impulse, y):
    # The three unknowns (impulse of the pivot, speed of the centre, angular speed) from the linear momentum, the angular momentum about
    # the centre and the condition that the pivot point does not move.
    mass = lam * length
    inertia_cm = mass * length * length / 12.0
    half = 0.5 * length
    # unknowns (p, vc, w): p is the pivot impulse along the blow; the impulse balance p + J = m vc, the angular impulse about the centre
    # (positive when the lower end moves with the blow) J (y - L/2) - p L/2 = I_cm w, and the pivot point at rest, vc = w L/2
    matrix = np.array([[1.0, -mass, 0.0], [-half, 0.0, -inertia_cm], [0.0, 1.0, -half]])
    rhs = np.array([-impulse, -impulse * (y - half), 0.0])
    p, _vc, _w = np.linalg.solve(matrix, rhs)
    return float(-p)


def _solve_dumbbell_spin(i0, mass, r1, r2, n1):
    # The pull-in as a continuous change of the radius from r1 to r2, with the angular momentum of the stool, the student and the two
    # dumbbells conserved: d(I w)/dt = 0 integrated for the angular speed.
    def inertia(r):
        return i0 + 2.0 * mass * r * r

    def rhs(frac, y):
        r = r1 + (r2 - r1) * frac
        d_inertia = 4.0 * mass * r * (r2 - r1)
        return [-y[0] * d_inertia / inertia(r)]

    sol = solve_ivp(rhs, (0.0, 1.0), [n1], method="DOP853", rtol=1e-12, atol=1e-12)
    return float(sol.y[0][-1])


def _solve_hinged_rod_ball_acceleration(g, lam, length, ball):
    # The two unknowns (angular acceleration, upward force of the hinge) from the vertical motion of the centre of mass of the rod and
    # the ball together and the torque about that centre of mass.
    rod = lam * length
    total = rod + ball
    centre = (rod * length / 2.0 + ball * length) / total
    inertia_hinge = rod * length * length / 3.0 + ball * length * length
    inertia_cm = inertia_hinge - total * centre * centre
    # total * (alpha * centre) + H = total * g ; inertia_cm * alpha - H * centre = 0
    matrix = np.array([[total * centre, 1.0], [inertia_cm, -centre]])
    rhs = np.array([total * g, 0.0])
    alpha = float(np.linalg.solve(matrix, rhs)[0])
    return float(alpha)


def _solve_top_precession_period(g, radius, arm, spin, theta):
    # Per unit mass: the steady-precession condition g r = I3 w3 Omega - I1 Omega^2 cos(theta) as a quadratic in Omega; its smaller root lies
    # between zero and the vertex of the parabola, found by bracketing; the period is 2 pi over it.
    i3 = 0.5 * radius * radius
    i1 = 0.25 * radius * radius + arm * arm
    c = math.cos(theta)

    def balance(omega):
        return i3 * spin * omega - i1 * omega * omega * c - g * arm

    vertex = i3 * spin / (2.0 * i1 * c)
    omega = brentq(balance, 1e-12, vertex, xtol=1e-14, rtol=1e-14)
    return float(2.0 * math.pi / omega)


def _solve_cylinder_bucket_tension(g, mass, theta, bucket):
    # Four unknowns (acceleration, tension, friction, angular acceleration) from the motion of the cylinder along the incline, the torque
    # of the friction about its axis (I = M R^2 / 2, R = 1), the rolling constraint and the motion of the bucket.
    s = math.sin(theta)
    matrix = np.array([
        [mass, -1.0, 1.0, 0.0],  # M a - T + f = - M g sin(theta)
        [0.0, 0.0, 1.0, -0.5 * mass],  # f R = I alpha
        [1.0, 0.0, 0.0, -1.0],  # a = alpha R
        [bucket, 1.0, 0.0, 0.0],  # m a + T = m g
    ])
    rhs = np.array([-mass * g * s, 0.0, 0.0, bucket * g])
    return float(np.linalg.solve(matrix, rhs)[1])


# --- structures ---------------------------------------------------------------------------------------------------------------


def s401_pipe_rolls_down_ramp() -> Structure:
    return Structure(
        "S401", "Time for a thin-walled pipe to roll down a ramp", "mechanics", "thin_walled_pipe_rolls_from_rest_down_ramp_time_to_foot",
        (_g(),
         _in("theta", "angle", "deg", "angle of the ramp with the horizontal", 30.0, (15.0, 40.0)),
         _in("s", "length", "m", "length of the ramp along its slope", 6.0, (2.0, 12.0)),
         _co("a", "acceleration", "m/s^2", "acceleration of the axis of the pipe along the ramp", "g*sin(theta)/2"),
         _co("t", "time", "s", "time the pipe takes to reach the foot of the ramp", "sqrt(2*s/a)")),
        "t",
        (A_G,
         Assumption("A-pipe", "The pipe is a uniform thin-walled hollow cylinder, so all of its mass lies at its radius and its moment of inertia is m R squared; "
                              "it rolls without slipping, so the friction does no work and the contact point is at rest.", "modelling", ("theta",)),
         Assumption("A-ramp", "The ramp is straight and rough enough to prevent slipping; the pipe starts from rest at the top, its axis horizontal and at right "
                              "angles to the slope; rolling resistance and air resistance are neglected.", "boundary_condition", ("s",))),
        _spec("A thin-walled hollow cylinder, a pipe whose whole mass lies at its radius, is released from rest at the top of a straight ramp "
              "that makes an angle of {theta} degrees with the horizontal. When today's session begins, the ramp is {s} m long, measured along its slope. "
              "The pipe is uniform, lies on the ramp with its axis horizontal and at right angles to the slope, and rolls without slipping, because "
              "the ramp is rough enough to prevent slipping. Rolling resistance and air resistance are ignored. Take g = {g} m/s².",
              "How long does the pipe take to reach the foot of the ramp?", "time the pipe takes to reach the foot of the ramp", "s",
              "A separate hoop B on another ramp takes {v} {u} to reach its foot, but it is unrelated to this pipe.",
              "A reference pipe B takes {v} {u} to roll down its ramp.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the rolling.", "W", equivalent="ms"),
        ("s", 1.3), _solve_pipe_roll_time, 3,
        "the translation along the slope, the torque of the friction on the rim and the rolling constraint as a linear system, then the run along the ramp as an ODE stopped by an event at the foot",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "theta": 30.0, "s": 6.0},
                   {"g": 9.81, "theta": 28.0, "s": 8.0},
                   {"g": 9.81, "theta": 32.0, "s": 5.0},
                   {"g": 9.81, "theta": 35.0, "s": 7.5}))


def s402_flywheel_cord_pull() -> Structure:
    return Structure(
        "S402", "Angular speed of a rim flywheel after a cord wound on it is pulled", "mechanics", "rim_flywheel_constant_tangential_pull_spin_up_speed",
        (_in("M", "mass", "kg", "mass of the rim of the flywheel, with nothing else fixed to it", 3.2, (1.0, 10.0)),
         _in("R", "length", "cm", "radius of the rim", 25.0, (10.0, 60.0)),
         _in("F", "force", "N", "force with which the cord is pulled", 18.0, (5.0, 60.0)),
         _in("t", "time", "s", "time for which the cord is pulled", 2.5, (1.0, 8.0)),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the flywheel about its axle", "M*R**2"),
         _co("om", "angular_frequency", "rad/s", "angular speed of the flywheel when the pull stops", "F*R*t/I")),
        "om",
        (Assumption("A-rim", "The rim is a uniform thin ring, so all of its mass lies at the radius R and its moment of inertia about the axle is M R squared; "
                             "the spokes and the hub have negligible mass.", "modelling", ("M", "R")),
         Assumption("A-pull", "The cord is light, wound on the rim without slipping and pulled at a tangent to the rim with a constant force, so the torque is F R "
                              "throughout the pull; the flywheel starts from rest and turns on a frictionless axle with no air resistance.",
                    "boundary_condition", ("F", "t"))),
        _spec("A flywheel is a thin rim, of mass {M} kg and radius {R} cm, joined to its hub by spokes of negligible mass; when today's session begins, nothing else is fixed to the flywheel. The rim is uniform "
              "and thin enough that all of its mass lies at its radius. The flywheel turns on a fixed horizontal axle through its hub without friction "
              "and starts from rest. A light cord wound round the rim does not slip on it, and is pulled with a constant force of {F} N, directed "
              "along the cord at a tangent to the rim, for {t} s, the cord being long enough to stay on the rim throughout. Air resistance is ignored.",
              "At what angular speed is the flywheel turning when the pull stops?", "angular speed of the flywheel when the pull stops", "rad/s",
              "A separate wheel B on another axle turns at {v} {u}, but it is unrelated to this flywheel.",
              "A reference flywheel B turns at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="rpm"),
        ("M", 1.3), _solve_flywheel_spin, 4,
        "the angular speed as the integral of the angular acceleration F R / I over the time of the pull, instead of the product of the angular acceleration and the time",
        solver_rel_tol=1e-9,
        instances=({"M": 3.2, "R": 25.0, "F": 18.0, "t": 2.5},
                   {"M": 4.5, "R": 30.0, "F": 25.0, "t": 3.0},
                   {"M": 2.6, "R": 20.0, "F": 12.0, "t": 2.0},
                   {"M": 5.8, "R": 35.0, "F": 30.0, "t": 4.0}))


def s403_hinged_bar_tip_speed() -> Structure:
    return Structure(
        "S403", "Speed of the free end of a hinged bar as it swings through the vertical", "mechanics",
        "uniform_bar_hinged_at_end_released_horizontal_tip_speed_at_vertical",
        (_g(),
         _in("L", "length", "m", "length of the bar", 1.2, (0.4, 3.0)),
         _co("om", "angular_frequency", "rad/s", "angular speed of the bar as it passes through the vertical", "sqrt(3*g/L)"),
         _co("v", "speed", "m/s", "speed of the free end of the bar as it passes through the vertical", "om*L")),
        "v",
        (A_G,
         Assumption("A-bar", "The bar is uniform, rigid and thin, so its moment of inertia about the hinged end is m L squared over three and its weight acts at its middle.",
                    "modelling", ("L",)),
         Assumption("A-swing", "The bar is released from rest in the horizontal position and swings in a vertical plane about a fixed frictionless horizontal pivot at one end; "
                               "air resistance is neglected.", "boundary_condition", ("L",))),
        _spec("A uniform thin bar is hinged at one end to a fixed horizontal pivot, about which "
              "it turns without friction. When today's session begins, the bar is {L} m long. The bar is rigid, and thin enough to be treated as a thin rod. It is held horizontal and released from rest, "
              "and it swings down in a vertical plane. Air resistance is ignored. Take g = {g} m/s².",
              "What is the speed of the free end of the bar as the bar passes through the vertical?",
              "speed of the free end of the bar as the bar passes through the vertical", "m/s",
              "A separate pendulum B on another bench has a tip moving at {v} {u}, but it is unrelated to this bar.",
              "A reference bar B has an end that moves at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the swing.", "W", equivalent="km/h"),
        ("L", 1.3), _solve_bar_tip_speed, 2,
        "the swing as an ODE for the angle below the horizontal with angular acceleration 3 g cos(phi) / (2 L) stopped by an event at the vertical, instead of conservation of energy",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "L": 1.2},
                   {"g": 9.81, "L": 0.8},
                   {"g": 9.81, "L": 1.8},
                   {"g": 9.81, "L": 2.4}))


def s404_gyroscope_precession_period() -> Structure:
    return Structure(
        "S404", "Time for the axle of a gyroscope wheel to precess once round the vertical", "mechanics",
        "hoop_gyroscope_horizontal_axle_steady_precession_period_from_weight_torque",
        (_g(),
         _in("m", "mass", "kg", "mass of the wheel", 0.9, (0.3, 3.0)),
         _in("R", "length", "cm", "radius of the wheel", 28.0, (10.0, 40.0)),
         _in("n", "angular_frequency", "rpm", "rate at which the wheel turns about its axle", 900.0, (300.0, 3000.0)),
         _in("r", "length", "cm", "distance of the wheel from the pivot along the axle", 20.0, (8.0, 40.0)),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the wheel about its axle", "m*R**2"),
         _co("Ls", "angular_momentum", "kg*m^2/s", "angular momentum of the wheel about its axle", "I*n"),
         _co("Om", "angular_frequency", "rad/s", "angular speed of the precession about the vertical", "m*g*r/Ls"),
         _co("T", "time", "s", "time the axle takes to turn once round the vertical", "2*pi/Om")),
        "T",
        (A_G,
         Assumption("A-wheel", "The wheel is a uniform thin hoop with spokes and hub of negligible mass, so its moment of inertia about its axle is m R squared; the axle is "
                               "light and straight and the wheel is fixed at its outer end.", "modelling", ("m", "R")),
         Assumption("A-precession", "The axle is horizontal and turns steadily about the vertical line through the pivot with the wheel turning about the axle at the stated rate "
                                    "relative to the axle; the weight of the wheel is the only torque about the pivot, and the angular momentum of the wheel along its "
                                    "axle changes only in direction.", "boundary_condition", ("n", "r"))),
        _spec("A gyroscope wheel is a thin hoop of mass {m} kg and radius {R} cm, with spokes and a hub of negligible mass. It is fixed at the outer "
              "end of a light straight axle. When today's session begins, the axle is {r} cm long from a fixed pivot to the wheel. The inner end of the "
              "axle rests on the pivot, which holds it without friction and lets it turn in any direction. The wheel turns about its axle at {n} rpm relative "
              "to the axle. The axle stays horizontal while it turns steadily about the vertical line through the pivot, and the weight of the wheel is the "
              "only torque about the pivot. Air resistance is ignored. Take g = {g} m/s².",
              "How long does the axle take to turn once round the vertical line through the pivot?", "time the axle takes to turn once round the vertical", "s",
              "A separate top B on another table precesses once in {v} {u}, but it is unrelated to this wheel.",
              "A reference gyroscope B precesses once in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="min", formats={"n": ".0f"}),
        ("r", 1.3), _solve_gyro_period, 5,
        "the vector torque equation with the angular momentum along the axle and the vertical part, the precession rate found as the root of the balance with the torque of the weight, instead of the formula m g r over I n",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "m": 0.9, "R": 28.0, "n": 900.0, "r": 20.0},
                   {"g": 9.81, "m": 1.4, "R": 22.0, "n": 1200.0, "r": 15.0},
                   {"g": 9.81, "m": 0.6, "R": 32.0, "n": 700.0, "r": 25.0},
                   {"g": 9.81, "m": 2.0, "R": 26.0, "n": 1500.0, "r": 18.0}))


def s405_maxwell_wheel_descent() -> Structure:
    return Structure(
        "S405", "Time for a Maxwell wheel to descend as its strings unwind", "mechanics", "maxwell_wheel_disc_on_thin_axle_descent_time_two_strings",
        (_g(),
         _in("Rw", "length", "cm", "radius of the disc of the wheel", 4.0, (2.0, 10.0)),
         _in("ra", "length", "mm", "radius of the axle", 2.5, (1.0, 6.0)),
         _in("s", "length", "m", "length of each string", 1.0, (0.3, 3.0)),
         _co("k", "dimensionless", "1", "ratio of the moment of inertia of the wheel to its mass times the square of the radius of the axle", "Rw**2/(2*ra**2)"),
         _co("a", "acceleration", "m/s^2", "downward acceleration of the wheel", "g/(1 + k)"),
         _co("t", "time", "s", "time the wheel takes to descend until the strings are fully unwound", "sqrt(2*s/a)")),
        "t",
        (A_G,
         Assumption("A-wheel", "The wheel is a uniform solid disc fixed to a thin axle of negligible mass and moment of inertia, so its moment of inertia about its axis is "
                               "m Rw squared over two.", "modelling", ("Rw", "ra")),
         Assumption("A-strings", "The two strings are light and inextensible, hang vertically and unwind from the axle without slipping, keeping the effective radius of the axle "
                                 "fixed at the stated value, the axle stays horizontal, the wheel starts from rest and air resistance is neglected.",
                    "boundary_condition", ("ra", "s"))),
        _spec("A Maxwell wheel is a uniform solid disc of radius {Rw} cm fixed to a thin horizontal axle of radius {ra} mm, whose own mass and moment of "
              "inertia are negligible. Two light inextensible strings are fixed at their upper ends to a "
              "horizontal bar and wound entirely onto the axle, one on each side of the disc. When today's session begins, each string is {s} m long. The wheel is released from rest with the strings fully "
              "wound and descends as they unwind without slipping, with the strings hanging vertically and the axle staying horizontal. The thickness "
              "of the wound string is ignored, so the radius of the axle stays constant, and air resistance is ignored. Take g = {g} m/s².",
              "How long does the wheel take to descend until the strings are fully unwound?", "time the wheel takes to descend until the strings are fully unwound", "s",
              "A separate yo-yo B on another string descends in {v} {u}, but it is unrelated to this wheel.",
              "A reference wheel B takes {v} {u} to descend.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the descent.", "W", equivalent="ms", formats={"ra": ".1f"}),
        ("s", 1.3), _solve_maxwell_time, 4,
        "the downward motion of the wheel, the tension of the strings and the rolling constraint on the axle as a linear system, then the descent along the string as an ODE stopped by an event",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "Rw": 4.0, "ra": 2.5, "s": 1.0},
                   {"g": 9.81, "Rw": 5.0, "ra": 3.0, "s": 0.8},
                   {"g": 9.81, "Rw": 3.5, "ra": 2.0, "s": 1.2},
                   {"g": 9.81, "Rw": 6.0, "ra": 4.0, "s": 1.5}))


def s406_struck_bar_pivot_impulse() -> Structure:
    return Structure(
        "S406", "Impulse that the pivot exerts on a hanging bar struck by a hammer", "mechanics", "hanging_bar_horizontal_blow_pivot_impulse_centre_of_percussion",
        (_in("lam", "linear_density", "kg/m", "mass of the bar for each metre of its length", 2.4, (0.5, 6.0)),
         _in("L", "length", "m", "length of the bar", 1.2, (1.0, 3.0)),
         _in("J", "impulse", "N*s", "impulse of the blow", 3.0, (0.5, 20.0)),
         _in("y", "length", "m", "distance of the point struck below the pivot", 0.5, (0.2, 0.6)),
         _co("m", "mass", "kg", "mass of the bar", "lam*L"),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the bar about the pivot", "m*L**2/3"),
         _co("om", "angular_frequency", "rad/s", "angular speed of the bar just after the blow", "J*y/I"),
         _co("vc", "speed", "m/s", "speed of the middle of the bar just after the blow", "om*L/2"),
         _co("Jp", "impulse", "N*s", "magnitude of the impulse that the pivot exerts on the bar", "J - m*vc")),
        "Jp",
        (Assumption("A-bar", "The bar is uniform, rigid and thin, so its moment of inertia about the pivot is m L squared over three and its weight acts at its middle.",
                    "modelling", ("lam", "L")),
         Assumption("A-blow", "The bar hangs at rest from a smooth horizontal pivot at its upper end and is struck horizontally, in its vertical plane, below the pivot "
                              "(at less than two thirds of its length); the blow is so short that the bar does not move and the impulse of the weight is negligible, "
                              "and the pivot exerts an impulse along the line of the blow.", "boundary_condition", ("J", "y"))),
        _spec("A uniform thin bar has a mass of {lam} kg for each metre of its length and, when today's session begins, is {L} m long. It hangs "
              "at rest from a smooth horizontal pivot at its upper end. A hammer strikes it horizontally, in the vertical plane of the bar, at a "
              "point {y} m below the pivot and delivers an impulse of {J} N·s to it. The bar is rigid and thin. The blow is so short that the bar "
              "does not move while it lasts and the impulse of its weight is negligible, and the pivot exerts an impulse on the bar along the line of "
              "the blow during it.",
              "What is the magnitude of the horizontal impulse that the pivot exerts on the bar during the blow?",
              "magnitude of the impulse that the pivot exerts on the bar", "N*s",
              "A separate bat B in another hall receives a pivot impulse of {v} {u}, but it is unrelated to this bar.",
              "A reference bar B receives an impulse of {v} {u} at its pivot.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the blow.", "W", equivalent=None),
        ("L", 1.3), _solve_struck_bar_pivot_impulse, 4,
        "the impulse balance, the angular impulse about the centre of the bar and the condition that the pivot does not move as a linear system for the three unknowns, instead of the chain of the moment of inertia and the angular speed",
        solver_rel_tol=1e-9,
        instances=({"lam": 2.4, "L": 1.2, "J": 3.0, "y": 0.5},
                   {"lam": 1.6, "L": 1.0, "J": 2.0, "y": 0.4},
                   {"lam": 3.0, "L": 1.5, "J": 5.0, "y": 0.6},
                   {"lam": 2.0, "L": 1.1, "J": 4.0, "y": 0.35}))


def s407_stool_dumbbells_pulled_in() -> Structure:
    return Structure(
        "S407", "Rate of turning of a stool after a student pulls two dumbbells in", "mechanics", "free_stool_two_dumbbells_pulled_in_angular_momentum_conservation",
        (_in("I0", "moment_of_inertia", "kg*m^2", "moment of inertia of the student and the stool together", 2.0, (0.5, 6.0)),
         _in("m", "mass", "kg", "mass of each dumbbell with no plates on it", 2.5, (0.5, 8.0)),
         _in("r1", "length", "cm", "distance of each dumbbell from the axis with the arms outstretched", 65.0, (30.0, 90.0)),
         _in("r2", "length", "cm", "distance of each dumbbell from the axis when pulled in", 20.0, (5.0, 40.0)),
         _in("n1", "angular_frequency", "rpm", "rate of turning of the stool with the arms outstretched", 12.0, (4.0, 40.0)),
         _co("I1", "moment_of_inertia", "kg*m^2", "moment of inertia of the whole system with the arms outstretched", "I0 + 2*m*r1**2"),
         _co("I2", "moment_of_inertia", "kg*m^2", "moment of inertia of the whole system with the dumbbells pulled in", "I0 + 2*m*r2**2"),
         _co("n2", "angular_frequency", "rpm", "rate of turning of the stool after the dumbbells are pulled in", "n1*I1/I2")),
        "n2",
        (Assumption("A-dumbbells", "Each dumbbell is small compared with its distance from the axis and is treated as a point mass; the moment of inertia of the student and the stool "
                                   "together has the same value before and after the dumbbells are pulled in.", "modelling", ("I0", "m")),
         Assumption("A-free", "The stool turns freely about a vertical axis with negligible friction, so no external torque acts about the axis and the angular momentum of "
                              "the student, the stool and the dumbbells is conserved.", "boundary_condition", ("r1", "r2", "n1"))),
        _spec("A student sits on a stool that turns freely about a vertical axis through its centre, with negligible friction. The student and the "
              "stool together have a moment of inertia of {I0} kg·m² about this axis, and this value is the same whether the arms are stretched out or "
              "pulled in. When today's session begins, each dumbbell has no plates on it and a mass of {m} kg. The student holds one in each hand with the arms "
              "outstretched, so that each dumbbell is "
              "{r1} cm from the axis, and the stool is set turning at {n1} rpm. The student then pulls both dumbbells in to {r2} cm from the axis. Each dumbbell "
              "is small compared with its distance from the axis, so it is treated as a point mass, and no external torque acts about the axis.",
              "At what rate does the stool turn after the dumbbells are pulled in?", "rate of turning of the stool after the dumbbells are pulled in", "rpm",
              "A separate turntable B in another room turns at {v} {u}, but it is unrelated to this stool.",
              "A reference stool B turns at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the turning.", "W", equivalent="rad/s", formats={"n1": ".1f"}),
        ("m", 1.3), _solve_dumbbell_spin, 5,
        "the pull-in as a continuous change of the radius with d(I w)/dt = 0 integrated for the angular speed, instead of the ratio of the two moments of inertia",
        solver_rel_tol=1e-8,
        instances=({"I0": 2.0, "m": 2.5, "r1": 65.0, "r2": 20.0, "n1": 12.0},
                   {"I0": 2.4, "m": 3.0, "r1": 70.0, "r2": 25.0, "n1": 10.0},
                   {"I0": 1.8, "m": 2.0, "r1": 60.0, "r2": 15.0, "n1": 15.0},
                   {"I0": 3.0, "m": 4.0, "r1": 75.0, "r2": 30.0, "n1": 8.0}))


def s408_hinged_rod_ball_release() -> Structure:
    return Structure(
        "S408", "Angular acceleration of a hinged rod carrying a ball at its end at the instant of release", "mechanics",
        "hinged_uniform_rod_with_end_ball_released_horizontal_angular_acceleration",
        (_g(),
         _in("lam", "linear_density", "kg/m", "mass of the rod for each metre of its length", 0.6, (0.2, 2.0)),
         _in("L", "length", "m", "length of the rod from the pivot to the ball", 0.9, (0.3, 2.0)),
         _in("mb", "mass", "kg", "mass of the ball", 0.25, (0.05, 1.0)),
         _co("M", "mass", "kg", "mass of the rod", "lam*L"),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the rod and the ball about the pivot", "M*L**2/3 + mb*L**2"),
         _co("tau", "torque", "N*m", "torque of the weights of the rod and the ball about the pivot", "(M/2 + mb)*g*L"),
         _co("al", "angular_acceleration", "rad/s^2", "angular acceleration of the rod and the ball at the instant of release", "tau/I")),
        "al",
        (A_G,
         Assumption("A-rod", "The rod is uniform, rigid and thin and the ball is small and fixed at the end of the rod, so it is a point mass at the distance L from the pivot; "
                             "the moment of inertia of the rod about its end is M L squared over three.", "modelling", ("lam", "L", "mb")),
         Assumption("A-release", "The rod is held horizontal and released from rest, so at the instant of release its angular speed is zero; the pivot is fixed and frictionless and "
                                 "air resistance is neglected.",
                    "boundary_condition", ("L",))),
        _spec("A thin uniform rod has a mass of {lam} kg for each metre of its length and, when today's session begins, is {L} m long. It is hinged at "
              "one end to a fixed horizontal pivot about which it turns without friction. A small ball of mass {mb} kg is fixed at the other end of the rod, "
              "and is treated as a point mass at that end. The rod is rigid. It is held horizontal and released from rest. Air resistance is ignored. "
              "Take g = {g} m/s².",
              "What is the angular acceleration of the rod at the instant of release?", "angular acceleration of the rod at the instant of release", "rad/s^2",
              "A separate arm B on another machine has an angular acceleration of {v} {u}, but it is unrelated to this rod.",
              "A reference rod B has an angular acceleration of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the release.", "W", equivalent=None),
        ("L", 1.3), _solve_hinged_rod_ball_acceleration, 4,
        "the vertical motion of the centre of mass and the torque about it, solved with the force of the hinge as a two-unknown linear system, instead of the torque about the pivot over the moment of inertia",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "lam": 0.6, "L": 0.9, "mb": 0.25},
                   {"g": 9.81, "lam": 0.8, "L": 0.7, "mb": 0.15},
                   {"g": 9.81, "lam": 0.5, "L": 1.2, "mb": 0.35},
                   {"g": 9.81, "lam": 1.0, "L": 0.6, "mb": 0.40}))


def s409_top_slow_precession() -> Structure:
    return Structure(
        "S409", "Time for a tilted top to precess once round the vertical", "mechanics", "disc_top_tilted_steady_precession_slow_root_period",
        (_g(),
         _in("a", "length", "cm", "radius of the disc", 10.0, (7.0, 10.0)),
         _in("r", "length", "cm", "distance of the centre of the disc from the pivot along the stem", 8.0, (4.0, 12.0)),
         _in("n", "angular_frequency", "rpm", "component of the angular velocity of the disc along the stem", 3000.0, (2000.0, 4500.0)),
         _in("theta", "angle", "deg", "angle between the stem and the upward vertical", 30.0, (20.0, 45.0)),
         _co("i3", "specific_moment", "m^2", "moment of inertia of the disc about the stem for each kilogram of its mass", "a**2/2"),
         _co("i1", "specific_moment", "m^2", "moment of inertia of the disc about a horizontal line through the pivot for each kilogram of its mass", "a**2/4 + r**2"),
         _co("x", "dimensionless", "1", "the number 4 g r cos(theta) i1 over (i3 n) squared", "4*g*r*cos(theta)*i1/(i3*n)**2"),
         _co("Om", "angular_frequency", "rad/s", "angular speed of the slow steady precession", "i3*n*(1 - sqrt(1 - x))/(2*i1*cos(theta))"),
         _co("T", "time", "s", "time the stem takes to turn once round the vertical", "2*pi/Om")),
        "T",
        (A_G,
         Assumption("A-top", "The disc is uniform and thin, so its moments of inertia are m a squared over two about the stem and m a squared over four plus m r squared about a "
                             "horizontal line through the pivot; the stem is light and the pivot is a fixed frictionless point.", "modelling", ("a", "r")),
         Assumption("A-steady", "The top precesses steadily about the vertical through the pivot with the stem at a constant angle to the vertical and a constant component n of the "
                                "angular velocity along the stem; of the two steady precession rates that satisfy m g r = I3 n Omega - I1 Omega squared cos(theta), "
                                "the slower is taken.", "boundary_condition", ("n", "theta"))),
        _spec("A top is a thin uniform disc of radius {a} cm, fixed at right angles to a light straight stem at the upper end of the stem. When today's session begins, the stem is "
              "{r} cm long from its lower end to the centre of the disc. The lower end of the stem rests on a fixed point "
              "pivot without friction, about which the top can turn in any direction. The top precesses steadily about the vertical line through the pivot with "
              "the stem at a constant angle of {theta} degrees to the upward vertical, and the component of the angular velocity of the disc along the stem "
              "is {n} rpm. Of the two steady precession rates that are possible for these conditions, the slower one occurs. Air resistance is ignored. "
              "Take g = {g} m/s².",
              "How long does the stem take to turn once round the vertical line through the pivot?", "time the stem takes to turn once round the vertical", "s",
              "A separate spinning toy B on another table precesses once in {v} {u}, but it is unrelated to this top.",
              "A reference top B precesses once in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the precession.", "W", equivalent="ms", formats={"n": ".0f"}),
        ("r", 1.3), _solve_top_precession_period, 5,
        "the steady-precession condition as a quadratic in the precession rate whose smaller root is found by bracketing between zero and the vertex of the parabola, instead of the closed-form slow root",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "a": 10.0, "r": 8.0, "n": 3000.0, "theta": 30.0},
                   {"g": 9.81, "a": 8.0, "r": 9.0, "n": 3500.0, "theta": 25.0},
                   {"g": 9.81, "a": 9.0, "r": 7.0, "n": 2800.0, "theta": 40.0},
                   {"g": 9.81, "a": 7.5, "r": 8.5, "n": 4000.0, "theta": 35.0}))


def s410_cylinder_dragged_up_by_bucket() -> Structure:
    return Structure(
        "S410", "Tension in the cord that drags a rolling cylinder up an incline", "mechanics", "rolling_cylinder_up_incline_pulled_by_hanging_bucket_cord_tension",
        (_g(),
         _in("M", "mass", "kg", "mass of the cylinder", 1.5, (0.5, 6.0)),
         _in("theta", "angle", "deg", "angle of the incline with the horizontal", 25.0, (10.0, 45.0)),
         _in("mb", "mass", "kg", "own mass of the bucket", 3.0, (0.5, 8.0)),
         _co("me", "mass", "kg", "effective inertial mass of the cylinder and the bucket, counting the rotation of the cylinder as 1/2 M", "mb + 3*M/2"),
         _co("a", "acceleration", "m/s^2", "acceleration of the bucket", "(mb - M*sin(theta))*g/me"),
         _co("T", "force", "N", "tension in the cord", "mb*(g - a)")),
        "T",
        (A_G,
         Assumption("A-cyl", "The cylinder is uniform and solid, so its moment of inertia about its axis is M R squared over two; it rolls without slipping, so the friction at the "
                             "contact does no work.", "modelling", ("M",)),
         Assumption("A-cord", "The cord is light and inextensible, fixed to the axle of the cylinder by a light yoke and parallel to the incline; the pulley is light and "
                              "frictionless; the system starts from rest with the bucket moving down; rolling resistance and air resistance are neglected.",
                    "boundary_condition", ("theta", "mb"))),
        _spec("A uniform solid cylinder of mass {M} kg lies on a straight incline that makes an angle of {theta} degrees with the horizontal, with its axis "
              "horizontal. A light inextensible cord is fixed to the axle of the cylinder by a light yoke, runs up the incline parallel to it, passes "
              "over a light pulley that turns without friction at the top of the incline and carries a bucket that hangs freely from its other end. "
              "When today's session begins, the bucket is empty and its own mass is {mb} kg. The system is released from rest and the bucket moves down, so the cylinder rolls up the incline without slipping, "
              "because the incline is rough enough to prevent slipping. Rolling resistance and air resistance are ignored. Take g = {g} m/s².",
              "What is the tension in the cord while the cylinder rolls up the incline?", "tension in the cord while the cylinder rolls up the incline", "N",
              "A separate rope B on another machine carries a tension of {v} {u}, but it is unrelated to this cord.",
              "A reference cord B carries a tension of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pull.", "W", equivalent="mN"),
        ("mb", 1.3), _solve_cylinder_bucket_tension, 4,
        "the motion of the cylinder, the torque of the friction on it, the rolling constraint and the motion of the bucket as a four-unknown linear system, instead of the effective-mass formula",
        solver_rel_tol=1e-9,
        instances=({"g": 9.81, "M": 1.5, "theta": 25.0, "mb": 3.0},
                   {"g": 9.81, "M": 2.0, "theta": 30.0, "mb": 3.5},
                   {"g": 9.81, "M": 1.2, "theta": 20.0, "mb": 2.6},
                   {"g": 9.81, "M": 2.4, "theta": 28.0, "mb": 4.0}))


ALL = (s401_pipe_rolls_down_ramp, s402_flywheel_cord_pull, s403_hinged_bar_tip_speed, s404_gyroscope_precession_period,
       s405_maxwell_wheel_descent, s406_struck_bar_pivot_impulse, s407_stool_dumbbells_pulled_in, s408_hinged_rod_ball_release,
       s409_top_slow_precession, s410_cylinder_dragged_up_by_bucket)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S401": "introductory", "S402": "introductory", "S403": "introductory", "S404": "upper-university", "S405": "intermediate",
    "S406": "upper-university", "S407": "intermediate", "S408": "upper-university", "S409": "upper-university", "S410": "intermediate",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S401": _plan(
        "S401",
        "The pipe rolls without slipping, so its weight along the slope is shared between the motion of its axis and its turning. Find the acceleration "
        "of the axis, then the time to cover the length of the ramp from rest.",
        {"a": ("Newton's second law for the axis, m a = m g sin(theta) - f, with the torque equation f R = I alpha, I = m R^2 and the rolling condition a = alpha R",
               "The friction does no work and supplies the torque that turns the pipe, so a = g sin(theta) / (1 + I / (m R^2)) = g sin(theta) / 2, whatever the mass and radius."),
         "t": ("Uniform acceleration from rest, s = a t^2 / 2",
               "The axis moves a distance s along the ramp from rest with a constant acceleration, so t = sqrt(2 s / a).")},
        "The pipe is slower than a sliding block on the same ramp, which would have g sin(theta), by the factor of two that the turning takes, and a ramp that "
        "is twice as long takes the square root of two longer."),
    "S402": _plan(
        "S402",
        "The pull of the cord applies a constant torque to the rim, so the flywheel gains angular speed at a constant rate. Find the moment of inertia of the "
        "rim, then the angular speed after the time of the pull.",
        {"I": ("Moment of inertia of a thin ring about its axis, I = M R^2", "All the mass of the rim lies at the radius R, and the spokes and the hub carry none."),
         "om": ("Angular impulse and angular momentum, F R t = I omega from rest", "The force acts at a tangent at the radius R for the time t, so the torque is F R and the flywheel starts from rest.")},
        "The angular speed is F t / (M R), which rises with the force and the time and falls in proportion to the mass and to the radius of the rim."),
    "S403": _plan(
        "S403",
        "The bar swings down from rest, so the fall of its centre of mass gives the kinetic energy of its turning about the pivot. Find the angular speed at the "
        "vertical, then the speed of the free end.",
        {"om": ("Conservation of energy, (1/2) I omega^2 = m g L / 2 with I = m L^2 / 3",
                "The weight does work through the fall of the middle of the bar by L / 2, and the pivot does none, so omega = sqrt(3 g / L), whatever the mass."),
         "v": ("Speed of a point on a rotating body, v = omega L", "The free end is at the distance L from the pivot, so its speed is the angular speed times L.")},
        "The end moves faster than a freely falling mass would after falling L (speed sqrt(2 g L)) by the factor sqrt(3/2), because the end is carried down by the bar."),
    "S404": _plan(
        "S404",
        "The weight of the wheel exerts a torque about the pivot that turns the angular momentum of the wheel, which points along the axle, so the axle precesses. "
        "Find the moment of inertia and the angular momentum of the wheel, then the precession rate and its period.",
        {"I": ("Moment of inertia of a thin hoop about its axis, I = m R^2", "All the mass of the wheel lies at the radius R, and the spokes and the hub carry none."),
         "Ls": ("Angular momentum of a spinning body about its axis, L = I omega with omega the rate in radians per second",
                "The wheel turns about its axle at the stated rate, and the axle is horizontal."),
         "Om": ("Rate of change of angular momentum equals torque, Omega L = m g r",
                "For a steady precession the horizontal angular momentum turns about the vertical at the rate Omega, and the torque of the weight about the pivot is m g r."),
         "T": ("Period of a steady turning, T = 2 pi / Omega", "The axle turns once round the vertical in the time that an angle of 2 pi takes at the rate Omega.")},
        "The precession is slow compared with the turning of the wheel and its sense follows the torque; doubling the rate at which the wheel turns halves the "
        "precession rate."),
    "S405": _plan(
        "S405",
        "The wheel descends as the strings unwind, so its weight supplies both the downward acceleration and the angular acceleration of the disc. Find the ratio "
        "of the moment of inertia to the mass times the square of the radius of the axle, then the acceleration, then the time for the length of the string.",
        {"k": ("Moment of inertia of a uniform disc, I = m Rw^2 / 2, divided by m ra^2", "The string unwinds at the radius of the axle, so it is the ratio to m ra^2 that sets the acceleration."),
         "a": ("Newton's second law for the descent and the rotational law with the rolling condition on the axle, a = g / (1 + I / (m ra^2))",
               "The tension of the strings supplies the torque that turns the wheel, and the unwinding string moves with the rim of the axle."),
         "t": ("Uniform acceleration from rest, s = a t^2 / 2", "The wheel descends the length s of the string from rest at a constant acceleration, so t = sqrt(2 s / a).")},
        "The acceleration is a small fraction of g, because the disc is much larger than the axle, which is why the descent is slow enough to time with a stopwatch."),
    "S406": _plan(
        "S406",
        "The blow gives the bar an angular impulse about the pivot, and the centre of the bar then moves, so the pivot must supply the rest of the linear impulse. "
        "Find the mass and moment of inertia, the angular speed and the speed of the middle just after the blow, then the impulse of the pivot.",
        {"m": ("Mass of a uniform bar, m = lam L", "The bar has a uniform mass for each metre."),
         "I": ("Moment of inertia of a thin uniform rod about its end, I = m L^2 / 3", "The pivot is at the upper end of the bar."),
         "om": ("Angular impulse about the pivot, J y = I omega", "The pivot exerts no torque about itself, the blow is short, and the bar starts at rest."),
         "vc": ("Velocity of the middle of a bar turning about its end, vc = omega L / 2", "The middle is at L / 2 from the pivot."),
         "Jp": ("Linear impulse, J + Jp = m vc along the line of the blow, so the pivot impulse is J - m vc in magnitude",
                "The blow and the pivot together change the momentum of the bar; for a blow nearer to the pivot than two thirds of the length the pivot pushes against the blow.")},
        "The pivot impulse is J (1 - 3 y / (2 L)): it vanishes when the blow is struck at two thirds of the length (the centre of percussion) and equals J for a blow at the pivot."),
    "S407": _plan(
        "S407",
        "No external torque acts about the axis, so the angular momentum of the student, the stool and the dumbbells is conserved. Find the moment of inertia with the "
        "arms stretched out and with the dumbbells pulled in, then the final rate of turning.",
        {"I1": ("Moment of inertia of the system, I0 plus two point masses m at r1, I1 = I0 + 2 m r1^2", "The student and the stool have the moment of inertia I0 and each dumbbell is a point mass at the distance r1."),
         "I2": ("Moment of inertia of the system, I2 = I0 + 2 m r2^2", "The same system with the dumbbells at the distance r2 from the axis."),
         "n2": ("Conservation of angular momentum, I1 n1 = I2 n2", "The rate of turning is in the same units before and after, so the ratio of the moments of inertia gives the ratio of the rates.")},
        "The rate rises when the dumbbells come in, since I2 is less than I1, and it would be unchanged if the dumbbells had no mass."),
    "S408": _plan(
        "S408",
        "At the instant of release the weights of the rod and the ball turn the system about the pivot while the rate of turning is still zero. Find the mass of the rod, "
        "the moment of inertia, the torque of the weights, the angular acceleration, and then the acceleration of the ball.",
        {"M": ("Mass of a uniform rod, M = lam L", "The rod has a uniform mass for each metre."),
         "I": ("Moment of inertia about the pivot, I = M L^2 / 3 + mb L^2", "The rod is a thin uniform rod turning about its end and the ball is a point mass at the distance L."),
         "tau": ("Torque of the weights about the pivot, (M / 2 + mb) g L", "The weight of the rod acts at its middle and that of the ball at the distance L, both at right angles to the horizontal rod."),
         "al": ("Rotational form of Newton's second law, alpha = tau / I", "The torque about a fixed axis turns the rigid system with the angular acceleration tau over I."),
         "a": ("Tangential acceleration of a point on a turning body, a = alpha L", "The ball is at the distance L and the rate of turning is zero at release, so there is no centripetal part.")},
        "With a ball of negligible mass the acceleration of the end is 3 g / 2, more than g, and a heavy ball brings it down towards g."),
    "S409": _plan(
        "S409",
        "The weight gives a torque about the pivot that is balanced by the rate of change of the angular momentum of a steadily precessing top. Find the two moments of "
        "inertia for each kilogram, the number that decides whether a steady precession exists, then the slower precession rate and its period.",
        {"i3": ("Moment of inertia of a thin uniform disc about its axis, I3 / m = a^2 / 2", "The stem is along the axis of the disc and carries no mass."),
         "i1": ("Perpendicular axis and parallel axis theorems, I1 / m = a^2 / 4 + r^2", "The moment about a diameter of the disc is a^2 / 4 for each kilogram, and the pivot is at the distance r from the centre of the disc."),
         "x": ("Discriminant of the steady-precession condition, x = 4 g r cos(theta) I1 / (I3 n)^2 per unit mass",
               "The condition g r = I3 n Omega - I1 Omega^2 cos(theta) is a quadratic in the precession rate, which has two real roots when x is below one."),
         "Om": ("Smaller root of the quadratic, Omega = (I3 n / (2 I1 cos(theta))) (1 - sqrt(1 - x))", "The slower of the two steady precession rates is the one that the problem selects."),
         "T": ("Period of a steady turning, T = 2 pi / Omega", "The stem turns once round the vertical when the angle 2 pi has been turned at the rate Omega.")},
        "For a fast spin (x much less than one) the slow root tends to g r / (I3 n / m), the gyroscope formula, and the mass of the disc has cancelled throughout."),
    "S410": _plan(
        "S410",
        "The cord links the bucket to the axle of the cylinder, which rolls up the incline, so the bucket's weight accelerates the bucket, the cylinder and the turning of the "
        "cylinder together. Find the effective mass, the acceleration, then the tension from the motion of the bucket.",
        {"me": ("Effective inertial mass, the bucket plus the cylinder plus I / R^2 = M / 2", "The friction does no work in rolling, so the turning of the solid cylinder adds M / 2 to the mass that the net force must accelerate."),
         "a": ("Newton's second law for the whole system, (mb g - M g sin(theta)) = me a", "The driving force is the weight of the bucket less the component of the weight of the cylinder down the incline."),
         "T": ("Newton's second law for the bucket, mb g - T = mb a", "The bucket moves down with the acceleration a under its weight and the tension of the cord.")},
        "With a cylinder of negligible mass the tension would be zero and the bucket would fall freely; with a bucket just heavy enough to hold the cylinder in equilibrium "
        "the tension equals the weight of the bucket."),
}
