"""M500 phase 4, batch b13: ten new DECOY-v2 structures S521 to S530 in waves (the time a small pulse takes to run along a string held taut by a hanging load, the time an ultrasonic echo takes to return from the
surface of the water in a test tank, the mean power of a sinusoidal wave on a loaded string, the lowest standing-wave frequency of a string with one fixed end and one free end, the time a crest takes to run to the end board of a shallow-water channel and back, the time a short light pulse takes to cross a length of dispersive glass at the group speed, the load that makes a driven string vibrate in a given number of loops, the power carried by
a deep-water wave train, the group speed of a wave on a chain of beads, and the time a microwave pulse takes to cross a column of plasma), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b11.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the time as a quadrature of the
distance over the local wave speed with the tension found from the equilibrium of the load; the same quadrature taken up and down the water of the tank; the power as the mean over one period of the product of the
transverse force and the transverse velocity of the string; the lowest wave number at which the slope of the mode vanishes at the free end, found by root finding; the same quadrature out to the end board and back;
the group index found from the numerical derivative of the refractive index and the time from it; the tension at which the lowest-order standing wave of the string has the driving frequency, found by root finding; the
group speed of the water waves as the numerical derivative of the angular frequency with respect to the wave number; the wave number of the chain found by root finding and the group speed as the numerical derivative of the
angular frequency; the group speed of the plasma wave as the numerical derivative of the dispersion relation), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (ideal,
perfectly flexible, uniform string of small amplitude with no loss; the tension equal to the weight of a load at rest; the boundary condition at each end and the mode that is excited; the wave that travels one way only; the
long-wave and the deep-water conditions with the speed law that applies; the glass index law with its constants; the chain of beads with massless string between them; the cold, collisionless, unmagnetised plasma with its
dispersion relation) and every constant with its value is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b13.py`. No numeral appears in a context except as an input node (laws with
fractional powers and the numbers in a law are written in words).

Waves is the topic: strings, standing waves, wave speed in media, dispersion, group velocity and energy transport. The batch avoids the programs of S22 (the fundamental frequency of a stretched string), S232 (the group
speed of ripples on deep water), S237 (the crossing time of a tsunami over a sloping shelf), S323 (the pulse on a heavy hanging rope), S324 (the power passing a knot between two strings), S325 (a rail against the air),
S327 (the travel time of an ocean swell), S328 (the beat between two strings), S234 (the transit time of light along a glass rod by total internal reflection) and S329 (the resonances of a closed tube).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S521, S522, S523 introductory (two relations); S524, S525, S526 intermediate (three relations); S527, S528, S529, S530 upper-university (four relations).
Relations (computed nodes): S521 2, S522 2, S523 2, S524 3, S525 3, S526 3, S527 4, S528 4, S529 4, S530 4.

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
    length, time, mass = dm.UNITS["m"].dim, dm.UNITS["s"].dim, dm.UNITS["kg"].dim
    force = dm.UNITS["N"].dim
    extra = (("g/m", mass / length, 1e-3),
             ("W/m", dm.UNITS["W"].dim / length, 1.0),
             ("mW/m", dm.UNITS["W"].dim / length, 1e-3),
             ("N*mm^2", force * length ** 2, 1e-6),
             ("N*m^2", force * length ** 2, 1.0),
             ("μm^2", length ** 2, 1e-12),
             ("Mm/s", length / time, 1e6),
             ("m^-3", length ** -3, 1.0),
             ("J/m^2", dm.UNITS["J"].dim / length ** 2, 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g9() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))


def _derivative(func, x: float) -> float:
    """Central difference with two Richardson extrapolations (error of order h^6), used as an independent route to a derivative."""

    def central(step: float) -> float:
        return (func(x + step) - func(x - step)) / (2.0 * step)

    h = x * 1e-2
    d1, d2, d3 = central(h), central(h / 2.0), central(h / 4.0)
    r1, r2 = (4.0 * d2 - d1) / 3.0, (4.0 * d3 - d2) / 3.0
    return (16.0 * r2 - r1) / 15.0


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_pulse_time(mu, m, length, g):
    # The tension follows from the equilibrium of the load; the time is the quadrature of dx over the local wave speed sqrt(T/mu) from the clamp to the pulley.
    tension = m * g
    return float(quad(lambda x: 1.0 / math.sqrt(tension / mu), 0.0, length, epsabs=0.0, epsrel=1e-13)[0])


def _solve_echo_time(rho, bulk, depth):
    # The pulse climbs and returns through the depth; each leg is the quadrature of dz over the local speed sqrt(B/rho).
    speed = math.sqrt(bulk / rho)
    up = quad(lambda z: 1.0 / speed, 0.0, depth, epsabs=0.0, epsrel=1e-13)[0]
    down = quad(lambda z: 1.0 / speed, 0.0, depth, epsabs=0.0, epsrel=1e-13)[0]
    return float(up + down)


def _solve_string_power(mu, m, amp, f, g):
    # The wave y = A cos(kx - w t) is sent along a string of tension m g; the power through x = 0 is the transverse force -T dy/dx times the transverse velocity dy/dt, averaged over one period by quadrature.
    tension = m * g
    omega = 2.0 * math.pi * f
    k = omega * math.sqrt(mu / tension)
    period = 1.0 / f

    def power(t):
        slope = amp * k * math.sin(omega * t)  # -dy/dx at x = 0 for y = A cos(kx - w t)
        velocity = amp * omega * math.sin(omega * t)  # dy/dt at x = 0
        return tension * slope * velocity

    return float(quad(power, 0.0, period, epsabs=0.0, epsrel=1e-12, limit=200)[0] / period)


def _solve_fixed_free_frequency(mu, length, tension):
    # The lowest wave number at which the mode sin(kx) has a node at the wall and a zero slope at the ring, cos(kL) = 0, found by root finding; the frequency is k v / 2 pi.
    k = brentq(lambda kk: math.cos(kk * length), 0.1 * math.pi / length, 0.9 * math.pi / length, xtol=1e-16, rtol=1e-14)
    return float(k * math.sqrt(tension / mu) / (2.0 * math.pi))


def _solve_crest_time(h, xw, g):
    # The crest advances at the shallow-water speed sqrt(g h) out to the end board and back at the same speed; the time is the quadrature of dx over that speed along the whole path.
    speed = math.sqrt(g * h)
    out = quad(lambda x: 1.0 / speed, 0.0, xw, epsabs=0.0, epsrel=1e-13)[0]
    back = quad(lambda x: 1.0 / speed, 0.0, xw, epsabs=0.0, epsrel=1e-13)[0]
    return float(out + back)


def _solve_group_index_time(lam, a, b, c, length):
    # The group index n - lam dn/dlam from the numerical derivative of the Cauchy law (lam in micrometres in the law), then the time L n_g / c.
    def index(wavelength):
        return a + b / wavelength ** 2

    n_group = index(lam) - lam * _derivative(index, lam)
    return float(length * n_group / c)


def _solve_loop_load(f, length, mu, n, g):
    # The lowest-order wave of the string pinned at both ends with n loops has the frequency (n/2L) sqrt(T/mu); the tension that gives the driving frequency is found by root finding, and the load is T/g.
    tension = brentq(lambda t: n / (2.0 * length) * math.sqrt(t / mu) - f, 1e-9, 1e7, xtol=1e-14, rtol=1e-14)
    return float(tension / g)


def _solve_swell_power(rho, lam, amp, g):
    # The group speed is the numerical derivative of w = sqrt(g k) with respect to k, and the power per metre of crest is the energy per unit area, rho g A^2/2, times it.
    cg = _derivative(lambda k: math.sqrt(g * k), 2.0 * math.pi / lam)
    return float(rho * g * amp ** 2 / 2.0 * cg)


def _solve_bead_group_speed(tension, a, mb, f):
    # The wave number of the chain is found by root finding on w = 2 w0 sin(k a/2); the group speed is the numerical derivative of w with respect to k.
    w0 = math.sqrt(tension / (mb * a))
    omega = 2.0 * math.pi * f
    k = brentq(lambda kk: 2.0 * w0 * math.sin(kk * a / 2.0) - omega, 1e-9 / a, math.pi / a, xtol=1e-16, rtol=1e-14)
    return float(_derivative(lambda kk: 2.0 * w0 * math.sin(kk * a / 2.0), k))


def _solve_plasma_delay(n, e, eps0, me, c, f, length):
    # The wave number follows from w^2 = wp^2 + c^2 k^2; the group speed is the numerical derivative of w(k) there, and the time is L over it.
    omega_p2 = n * e ** 2 / (eps0 * me)
    omega = 2.0 * math.pi * f
    k = math.sqrt(omega ** 2 - omega_p2) / c
    vg = _derivative(lambda kk: math.sqrt(omega_p2 + (c * kk) ** 2), k)
    return float(length / vg)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s521_pulse_time_loaded_string() -> Structure:
    return Structure(
        "S521", "Time for a small pulse to run along a horizontal string held taut by a hanging load", "waves",
        "transverse_pulse_transit_time_horizontal_string_tension_from_hanging_load_over_pulley_string_lengthened",
        (_in("mu", "linear_density", "g/m", "linear density of the string", 6.0, (3.0, 12.0)),
         _in("m", "mass", "kg", "mass of the load tied to the end of the string", 2.0, (1.0, 4.0)),
         _in("L", "length", "m", "length of the horizontal part of the string, from the clamp to the pulley, when today's session begins", 3.5, (2.0, 6.0)),
         _g9(),
         _co("v", "speed", "m/s", "speed of a transverse pulse on the string", "sqrt(m*g/mu)"),
         _co("t", "time", "ms", "time for the pulse to run from the clamp to the pulley", "L/v")),
        "t",
        (A_G, Assumption("A-string", "The string is uniform, perfectly flexible and does not stretch; its horizontal part is straight and level, its own weight and sag are negligible beside the weight of the load, the pulley is light "
                                     "and turns without friction and the load hangs at rest, so that the tension all along the horizontal part is the weight of the load and a pulse of small amplitude runs at the speed "
                                     "sqrt(T/mu) without loss.", "modelling", ("mu", "m")),
         Assumption("A-splice", "A further length of the same string spliced in at the clamp end, with no knot, has the same linear density and the clamp is moved out to keep the string straight and level, the load unchanged, so that "
                                "the tension stays the weight of the load.", "boundary_condition", ("L",))),
        _spec("A uniform, perfectly flexible string of linear density {mu} g/m is stretched horizontally from a fixed clamp to a light pulley that turns without friction. It passes over the pulley and hangs down on the far "
              "side, where a load of {m} kg is tied to its end and hangs at rest. When today's session begins the horizontal part of the string is {L} m long, measured from the clamp to the pulley. The horizontal "
              "part is straight and level, and its own weight and sag are negligible beside the weight of the load, so that its tension is the weight of the load. The string does not stretch and loses no energy. A pulse of "
              "small amplitude is sent from the clamp along the string, and its speed is the square root of the tension divided by the linear density. Take g = {g} m/s².",
              "How long does the pulse take to run from the clamp to the pulley, counting the whole horizontal part of the string as it stands when the pulse is sent?",
              "time for the pulse to run from the clamp to the pulley", "ms",
              "A separate rope B on another site is crossed by a pulse in {v} {u}, but it is unrelated to this string.",
              "A reference rope B is crossed by a pulse in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pulse.", "W", equivalent="s"),
        ("L", 1.4), _solve_pulse_time, 4,
        "the time as the quadrature of dx over the local wave speed sqrt(T/mu), with the tension found from the equilibrium of the load, instead of the closed form L sqrt(mu/(m g))",
        solver_rel_tol=1e-9,
        instances=({"mu": 6.0, "m": 2.0, "L": 3.5, "g": 9.81}, {"mu": 4.5, "m": 3.0, "L": 5.0, "g": 9.8},
                   {"mu": 8.0, "m": 2.5, "L": 2.4, "g": 9.81}, {"mu": 7.5, "m": 2.5, "L": 4.2, "g": 9.8}))


def s522_echo_time_test_tank() -> Structure:
    return Structure(
        "S522", "Time for an ultrasonic pulse to return to its transducer from the surface of the water in a test tank", "waves",
        "sound_pulse_round_trip_time_water_depth_from_bulk_modulus_and_density_tank_deepened",
        (_in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("B", "pressure", "MPa", "adiabatic bulk modulus of the water", 2200.0, (2100.0, 2300.0)),
         _in("h", "length", "cm", "depth of the water in the tank when today's session begins", 85.0, (50.0, 150.0)),
         _co("c", "speed", "m/s", "speed of sound in the water", "sqrt(B/rho)"),
         _co("t", "time", "ms", "time for the pulse to return to the transducer", "2*h/c")),
        "t",
        (Assumption("A-sound", "The water is at rest and at one uniform temperature and the pulse is a short plane pulse of small amplitude, so that it travels at the speed sqrt(B/rho) with the adiabatic bulk modulus B and "
                               "the density rho of the water, and the free surface reflects it straight back; no wall of the tank reflects an echo before it and the delay in the transducer is negligible.", "modelling",
                    ("rho", "B")),
         Assumption("A-depth", "A further depth of the same water at the same temperature, run into the tank and coming to rest with the transducer staying on the floor, adds its depth to the depth of the water above the transducer.",
                    "boundary_condition", ("h",))),
        _spec("An ultrasonic transducer lies on the flat floor of a test tank and sends a short plane pulse of sound straight up through the water to the free surface, which reflects the pulse straight back down to "
              "the transducer. The water is at rest and at one uniform temperature. Its density is {rho} kg/m³ and its adiabatic bulk modulus is {B} MPa, and the speed of sound in it is the square root of the bulk "
              "modulus divided by the density. When today's session begins the water in the tank is {h} cm deep. The tank is so wide that the pulse meets no wall, and the delay in the transducer itself is negligible.",
              "How long after it is sent does the pulse arrive back at the transducer, counting the whole depth of the water as it stands when the pulse is sent?",
              "time for the pulse to return to the transducer", "ms",
              "A separate sounder B on another lake returns its pulse after {v} {u}, but it is unrelated to this tank.",
              "A reference sounder B returns its pulse after {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sounding.", "W", equivalent="s"),
        ("h", 1.5), _solve_echo_time, 3,
        "the round trip as the quadrature of dz over the local speed sqrt(B/rho) up through the depth and down again, instead of the closed form 2 h sqrt(rho/B)",
        solver_rel_tol=1e-9,
        instances=({"rho": 998.0, "B": 2200.0, "h": 85.0}, {"rho": 996.0, "B": 2250.0, "h": 120.0},
                   {"rho": 999.0, "B": 2150.0, "h": 60.0}, {"rho": 997.0, "B": 2300.0, "h": 140.0}))


def s523_string_wave_power() -> Structure:
    return Structure(
        "S523", "Mean power carried along a loaded string by a sinusoidal transverse wave", "waves",
        "mean_power_of_sinusoidal_transverse_wave_on_string_half_mu_omega_squared_amplitude_squared_speed_load_increased",
        (_in("mu", "linear_density", "g/m", "linear density of the string", 6.2, (3.0, 12.0)),
         _in("m", "mass", "kg", "mass of the load at the end of the string when today's session begins", 2.55, (1.5, 4.0)),
         _in("A", "length", "mm", "amplitude of the transverse motion that the vibrator gives the string", 1.0, (0.5, 2.0)),
         _in("f", "frequency", "Hz", "frequency of the vibrator", 400.0, (250.0, 600.0)),
         _g9(),
         _co("v", "speed", "m/s", "speed of the wave on the string", "sqrt(m*g/mu)"),
         _co("P", "power", "W", "mean power carried by the wave", "2*pi**2*mu*f**2*A**2*v")),
        "P",
        (A_G, Assumption("A-wave", "The string is uniform and perfectly flexible, its horizontal part is straight and level with a tension equal to the weight of the load at rest, and the wave is a plane transverse "
                                   "wave of small amplitude that travels away from the vibrator without loss and without reflection, so that the mean power is the energy for each metre, mu omega^2 A^2/2, "
                                   "times the speed of the wave.", "modelling", ("mu", "A", "f")),
         Assumption("A-load", "A further mass tied on beneath the load adds its mass to the load, which hangs at rest again, while the vibrator keeps its amplitude and frequency.", "boundary_condition", ("m",))),
        _spec("A long, uniform, perfectly flexible string of linear density {mu} g/m is stretched horizontally from a vibrator over a light pulley that turns without friction. It hangs down on the far side of the "
              "pulley, where a load is tied to its end and hangs at rest. When today's session begins the load is {m} kg. The horizontal part of the string is straight and level, and its own weight and sag are negligible "
              "beside the weight of the load, so that its tension is the weight of the load. The vibrator drives its end of the string transversely with a sinusoidal motion of amplitude {A} mm and frequency {f} Hz, and "
              "it keeps that amplitude and that frequency throughout the session. The amplitude is small compared with the wavelength, the string is so long that the wave has not yet reached the pulley, so that only the "
              "wave travelling away from the vibrator is present, and no energy is lost along the string. The speed of the wave is the square root of the tension divided by the linear density. The energy of the wave "
              "for each metre of string is the linear density times the square of the angular frequency times the square of the amplitude, divided by two. Take g = {g} m/s².",
              "What mean power does the wave carry along the string, averaged over many periods, counting the whole load as it stands when the power is measured?",
              "mean power carried by the wave", "W",
              "A separate string B in another laboratory carries a mean power of {v} {u}, but it is unrelated to this string.",
              "A reference string B carries a mean power of {v} {u}.",
              "A separate clock B has a pendulum of length {v} {u}, but it plays no part in the vibration.", "m", equivalent="mW"),
        ("m", 1.4), _solve_string_power, 5,
        "the power as the mean over one period, by quadrature, of the product of the transverse force -T dy/dx and the transverse velocity dy/dt at a point of the string, instead of the closed form mu omega^2 A^2 v/2",
        solver_rel_tol=1e-8,
        instances=({"mu": 6.2, "m": 2.55, "A": 1.0, "f": 400.0, "g": 9.81}, {"mu": 4.0, "m": 2.0, "A": 1.5, "f": 300.0, "g": 9.8},
                   {"mu": 9.0, "m": 3.5, "A": 0.8, "f": 450.0, "g": 9.81}, {"mu": 7.5, "m": 1.8, "A": 1.2, "f": 350.0, "g": 9.8}))


def s524_fixed_free_string() -> Structure:
    return Structure(
        "S524", "Lowest standing-wave frequency of a string fixed at one end and tied to a free ring at the other", "waves",
        "quarter_wave_standing_wave_string_fixed_at_wall_free_ring_on_smooth_rod_frequency_tightened_by_peg",
        (_in("mu", "linear_density", "g/m", "linear density of the string", 6.0, (3.0, 10.0)),
         _in("L", "length", "cm", "length of the string, measured from the wall to the rod", 75.0, (50.0, 120.0)),
         _in("T", "force", "N", "tension of the string when today's session begins", 150.0, (80.0, 250.0)),
         _co("v", "speed", "m/s", "speed of a transverse wave on the string", "sqrt(T/mu)"),
         _co("lam", "length", "m", "wavelength of the lowest standing wave", "4*L"),
         _co("f", "frequency", "Hz", "frequency of the lowest standing wave", "v/lam")),
        "f",
        (Assumption("A-ends", "The string is fixed at the wall, so that the wall is a node, and ends in a ring of negligible mass that slides without friction on a smooth rod perpendicular to the string, so that the ring is "
                              "a free end and an antinode; the lowest mode has a quarter of a wavelength between the wall and the ring.", "boundary_condition", ("L",)),
         Assumption("A-ideal", "The string is uniform, perfectly flexible and loses no energy, the motion has a small transverse amplitude, and its length and linear density stay the same at every tension used, "
                               "so that a turn of the peg changes only the tension.", "modelling", ("mu", "T"))),
        _spec("A uniform string of linear density {mu} g/m is stretched along a horizontal line between a fixed wall and a light ring that slides without friction on a smooth vertical rod. The rod stands perpendicular "
              "to the string and holds the ring against the pull of the string, but leaves the ring free to move up and down. The string is {L} cm long, measured from the wall to the rod. It is perfectly flexible, its own weight and sag are negligible, it loses "
              "no energy and is so nearly inextensible that its length and linear density stay the same at any tension used here, and when today's session begins its tension is {T} N. The ring has negligible mass. "
              "The string is sounded so that it vibrates in its lowest standing-wave mode with a small transverse amplitude, with a node at the wall and an antinode at the ring, and the speed of a transverse wave on it is "
              "the square root of the tension divided by the linear density.",
              "What is the frequency of the lowest standing-wave mode of the string, counting the whole tension as it stands when the string is sounded?",
              "frequency of the lowest standing-wave mode", "Hz",
              "A separate violin B in another room sounds a note of {v} {u}, but it is unrelated to this string.",
              "A reference violin B sounds a note of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the vibration.", "W", equivalent="kHz"),
        ("T", 1.4), _solve_fixed_free_frequency, 3,
        "the lowest wave number at which the mode sin(kx) has zero slope at the ring, cos(kL) = 0, found by root finding, and the frequency from k and the wave speed, instead of f = (1/4L) sqrt(T/mu)",
        solver_rel_tol=1e-9,
        instances=({"mu": 6.0, "L": 75.0, "T": 150.0}, {"mu": 4.5, "L": 90.0, "T": 120.0}, {"mu": 8.0, "L": 60.0, "T": 200.0}, {"mu": 5.0, "L": 100.0, "T": 100.0}))


def s525_crest_time_shallow_channel() -> Structure:
    return Structure(
        "S525", "Time for a wave crest to run from the paddle to the end board of a long channel of shallow water and back", "waves",
        "shallow_water_long_wave_crest_round_trip_time_paddle_to_reflecting_end_board_uniform_depth_channel_board_moved_on",
        (_in("h", "length", "cm", "depth of the water in the channel", 24.0, (15.0, 40.0)),
         _in("xw", "length", "m", "distance of the end board from the paddle when today's session begins", 24.0, (15.0, 40.0)),
         _g9(),
         _co("D", "length", "m", "distance that the crest runs, from the paddle to the end board and back", "2*xw"),
         _co("c", "speed", "m/s", "speed of a crest", "sqrt(g*h)"),
         _co("t", "time", "s", "time for the crest to run from the paddle to the end board and back", "D/c")),
        "t",
        (A_G, Assumption("A-long", "The waves are of small amplitude and their wavelength is more than twenty times the depth, so that the shallow-water speed sqrt(g h) applies to each crest, which it does to better "
                                   "than two per cent for such waves; the water is at rest and the end board reflects the crest completely, the crest returning at the same speed.", "modelling", ("h",)),
         Assumption("A-board", "The end board stands upright across the whole width of the channel, and moved further along the axis of the channel away from the paddle it still stands in water of the same depth.",
                    "boundary_condition", ("xw",))),
        _spec("A long horizontal channel holds still water of uniform depth {h} cm, which it keeps throughout the session. A paddle at one end of the channel sends a wave of small amplitude along it. An upright "
              "end board that spans the whole width of the channel and reflects the wave completely stands in the water, and when today's session begins it is {xw} m from the paddle, a distance of several wavelengths "
              "the wavelength. The wave is long compared with the depth: its wavelength is more than twenty times the depth, so that each crest travels at the shallow-water speed, the square root of g times the depth, "
              "which holds to better than two per cent for such a wave, and the reflected crest returns at the same speed. Take g = {g} m/s².",
              "How long does the crest take to run from the paddle to the end board and back to the paddle, counting the distance to the board as it stands when the crest is sent?",
              "time for the crest to run from the paddle to the end board and back", "s",
              "A separate river B in another valley carries a flood crest between two posts in {v} {u}, but it is unrelated to this channel.",
              "A reference river B carries a crest between two posts in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the waves.", "W", equivalent="ms"),
        ("xw", 1.3), _solve_crest_time, 3,
        "the time as the quadrature of dx over the crest speed sqrt(g h) along the path out to the end board and back, instead of the closed form 2 xw/sqrt(g h)",
        solver_rel_tol=1e-9,
        instances=({"h": 24.0, "xw": 24.0, "g": 9.81}, {"h": 20.0, "xw": 20.0, "g": 9.8}, {"h": 28.0, "xw": 30.0, "g": 9.81}, {"h": 16.0, "xw": 36.0, "g": 9.8}))


def s526_group_delay_glass() -> Structure:
    return Structure(
        "S526", "Time for a short pulse of light to cross a length of dispersive glass at the group speed", "waves",
        "light_pulse_group_index_cauchy_dispersion_transit_time_through_glass_fibre_fibre_lengthened",
        (_in("lam", "length", "nm", "vacuum wavelength at the centre of the spectrum of the pulse", 850.0, (700.0, 1100.0)),
         _in("A", "ratio", "1", "constant term of the refractive index of the glass", 1.458, (1.44, 1.52), provenance="assumed"),
         _in("B", "area", "μm^2", "coefficient of the term in the inverse square of the wavelength in the refractive index of the glass", 0.00354, (0.003, 0.01), provenance="assumed"),
         _in("c", "speed", "Mm/s", "speed of light in vacuum, a stated constant", 299.8, (299.0, 300.0), provenance="assumed"),
         _in("L", "length", "m", "length of the fibre, measured along it, when today's session begins", 120.0, (50.0, 300.0)),
         _co("ng", "ratio", "1", "group index of the glass at the wavelength of the pulse", "A + 3*B/lam**2"),
         _co("vg", "speed", "m/s", "group speed of the pulse in the glass", "c/ng"),
         _co("t", "time", "ns", "time for the pulse to cross the fibre", "L/vg")),
        "t",
        (Assumption("A-c", "The speed of light in vacuum is the stated constant.", "modelling", ("c",)),
         Assumption("A-group", "The pulse has a narrow spectrum about the stated wavelength, so that it keeps its shape and travels at the group speed c/(n - lam dn/dlam); with n = A + B/lam^2 the group index is A + 3 B/lam^2.",
                    "modelling", ("lam", "A", "B")),
         Assumption("A-fibre", "The light travels in the fibre as in bulk glass, the guiding adding no delay, loss or reflection, and a further length of the same fibre spliced on in perfect contact, with the same glass, "
                               "adds its length to the path.", "boundary_condition", ("L",))),
        _spec("A short pulse of light, whose spectrum is a narrow band about a vacuum wavelength of {lam} nm, travels along a straight optical fibre of uniform glass. The light travels in the fibre as in bulk glass, "
              "the guiding adding no delay, loss or reflection, and the spectrum of the pulse is so narrow that the pulse keeps its shape and travels at the group speed, which is the speed of light in vacuum "
              "divided by the group index, the refractive index minus the vacuum wavelength times the derivative of the index with respect to the wavelength. The refractive index of the glass depends on the vacuum wavelength "
              "λ as n = {A} + {B}/λ², where λ in this formula is measured in micrometres and the coefficient is in square micrometres. The speed of light in vacuum is {c} Mm/s. When today's session begins the "
              "fibre is {L} m long, measured along it.",
              "How long does the pulse take to travel from one end of the fibre to the other, counting the whole fibre as it stands when the pulse is sent?",
              "time for the pulse to cross the fibre", "ns",
              "A separate cable B in another building passes a pulse in {v} {u}, but it is unrelated to this fibre.",
              "A reference cable B passes a pulse in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the transit.", "W", equivalent="μs"),
        ("L", 1.4), _solve_group_index_time, 5,
        "the group index from the numerical derivative of the Cauchy law, n - lam dn/dlam, and the time L n_g/c, instead of the closed form n_g = A + 3 B/lam^2",
        solver_rel_tol=1e-9,
        instances=({"lam": 850.0, "A": 1.458, "B": 0.00354, "c": 299.8, "L": 120.0}, {"lam": 1000.0, "A": 1.46, "B": 0.0040, "c": 299.8, "L": 200.0},
                   {"lam": 780.0, "A": 1.452, "B": 0.0035, "c": 299.8, "L": 90.0}, {"lam": 950.0, "A": 1.465, "B": 0.0045, "c": 299.8, "L": 150.0}))


def s527_driven_string_loops() -> Structure:
    return Structure(
        "S527", "Load that makes a driven string vibrate in a given number of loops", "waves",
        "melde_string_driven_at_fixed_frequency_standing_wave_loops_required_load_from_tension_string_lengthened",
        (_in("f", "frequency", "Hz", "frequency of the vibrator", 60.0, (40.0, 120.0)),
         _in("L", "length", "cm", "length of the horizontal part of the string, from the vibrator to the pulley, when today's session begins", 150.0, (100.0, 220.0)),
         _in("mu", "linear_density", "g/m", "linear density of the string", 1.8, (1.0, 4.0)),
         _in("n", "ratio", "1", "number of loops of the standing wave", 4.0, (2.0, 6.0)),
         _g9(),
         _co("lam", "length", "m", "wavelength of the standing wave", "2*L/n"),
         _co("v", "speed", "m/s", "speed of a transverse wave on the string", "f*lam"),
         _co("T", "force", "N", "tension of the string", "mu*v**2"),
         _co("M", "mass", "g", "mass of the load", "T/g")),
        "M",
        (A_G, Assumption("A-nodes", "The string passes over a bridge at the vibrator and over the pulley, which hold it without clamping, so that each is a node and the string turns freely there; the amplitude at the vibrator is "
                                    "very small beside the amplitude of the loops, and n loops are n half-wavelengths between the vibrator and the pulley.", "boundary_condition", ("L", "n")),
         Assumption("A-tension", "The string is uniform and perfectly flexible, its horizontal part is straight and level with a tension equal to the weight of the load at rest, and a further length of the same string spliced "
                                 "in with the pulley moved out to keep it straight and level has the same linear density.", "modelling", ("mu", "L"))),
        _spec("A uniform, perfectly flexible string of linear density {mu} g/m runs horizontally from a vibrator to a light pulley that turns without friction. It hangs down on the far side of the pulley, where a "
              "load is tied to its end and hangs at rest. The string passes over a bridge at the vibrator and over the pulley, which hold it without clamping, so that the vibrator end and the pulley are each a node and "
              "the string turns freely there, the amplitude at the vibrator being very small beside the amplitude of the loops. When today's session begins the horizontal part of the string is {L} cm long, "
              "measured from the vibrator to the pulley. The horizontal part is straight and level, and its own weight and sag are negligible beside the weight of the load, so that its tension is the weight of the load. "
              "The vibrator drives the string transversely at {f} Hz, and the load is adjusted until the string vibrates in a standing wave of exactly {n} loops, each loop being half a wavelength long, between the vibrator "
              "and the pulley. The speed of a transverse wave on the string is the square root of the tension divided by the linear density. Take g = {g} m/s².",
              "What mass must the load have for the string to vibrate in exactly that number of loops, counting the whole horizontal part of the string as it stands when the load is adjusted?",
              "mass of the load", "g",
              "A separate rig B in another laboratory needs a load of {v} {u}, but it is unrelated to this string.",
              "A reference rig B needs a load of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the vibration.", "W", equivalent="kg"),
        ("L", 1.3), _solve_loop_load, 5,
        "the tension found by root finding so that the lowest-order wave of the string pinned at both ends, with n loops, has the frequency (n/2L) sqrt(T/mu) equal to the driving frequency, then the load as T/g",
        solver_rel_tol=1e-9,
        instances=({"f": 60.0, "L": 150.0, "mu": 1.8, "n": 4.0, "g": 9.81}, {"f": 80.0, "L": 120.0, "mu": 2.4, "n": 3.0, "g": 9.8},
                   {"f": 50.0, "L": 180.0, "mu": 1.5, "n": 5.0, "g": 9.81}, {"f": 100.0, "L": 140.0, "mu": 3.0, "n": 6.0, "g": 9.8}))


def s528_deep_water_wave_power() -> Structure:
    return Structure(
        "S528", "Mean power carried along a deep wave tank by a regular train of water waves", "waves",
        "deep_water_wave_energy_flux_per_metre_of_crest_energy_density_times_group_speed_wavelength_lengthened",
        (_in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1030.0)),
         _in("lam", "length", "cm", "wavelength of the waves when today's session begins", 200.0, (150.0, 300.0)),
         _in("A", "length", "mm", "amplitude of the waves", 15.0, (8.0, 20.0)),
         _g9(),
         _co("c", "speed", "m/s", "phase speed of the waves", "sqrt(g*lam/(2*pi))"),
         _co("cg", "speed", "m/s", "group speed of the waves", "c/2"),
         _co("E", "energy_per_area", "J/m^2", "energy of the waves for each square metre of the surface", "rho*g*A**2/2"),
         _co("P", "power_per_length", "W/m", "mean power carried for each metre of the width of the tank", "E*cg")),
        "P",
        (A_G, Assumption("A-deep", "The tank is deeper than one wavelength, so that the waves are deep-water waves with the phase speed sqrt(g lam/2 pi) and the group speed half of it; the waves are of small steepness, so that linear "
                                   "theory holds, they are uniform across the width of the tank, travel only away from the paddle, and lose no energy, surface tension being negligible.", "modelling",
                    ("rho", "lam", "A")),
         Assumption("A-paddle", "A paddle that is slowed, with its stroke adjusted to keep the amplitude, makes waves that are longer by the stated further length, in the same deep water.", "boundary_condition", ("lam",))),
        _spec("A paddle at one end of a long wave tank makes a regular train of sinusoidal waves on the surface of water of density {rho} kg/m³. The tank is deep, its depth being greater than the wavelength of any wave used here, so "
              "that the waves are deep-water waves, and their phase speed is the square root of g times the wavelength divided by two π. The waves are of small steepness, so that linear wave theory holds, they are "
              "uniform across the width of the tank, they travel only away from the paddle, because a beach at the far end absorbs them, and surface tension and viscosity are negligible. When today's session begins the "
              "waves have a wavelength of {lam} cm, set by the frequency of the paddle, and an amplitude of {A} mm, which the paddle keeps at any frequency. The energy of the waves for each square metre of the surface is the "
              "density times g times the square of the amplitude, divided by two, and it travels along the tank at the group speed, which for deep-water waves is half the phase speed. Take g = {g} m/s².",
              "What mean power does the wave train carry along the tank for each metre of the width of the tank, counting the whole wavelength as it stands when the power is measured?",
              "mean power carried for each metre of the width of the tank", "W/m",
              "A separate coast B on another sea receives a mean power of {v} {u} from its swell, but it is unrelated to this tank.",
              "A reference coast B receives a mean power of {v} {u}.",
              "A separate clock B has a pendulum of length {v} {u}, but it plays no part in the waves.", "m", equivalent="mW/m"),
        ("lam", 1.3), _solve_swell_power, 4,
        "the group speed as the numerical derivative of w = sqrt(g k) with respect to the wave number, times the energy for each square metre, instead of the closed form (rho g A^2/2) (1/2) sqrt(g lam/(2 pi))",
        solver_rel_tol=1e-9,
        instances=({"rho": 998.0, "lam": 200.0, "A": 15.0, "g": 9.81}, {"rho": 1000.0, "lam": 160.0, "A": 12.0, "g": 9.8},
                   {"rho": 1025.0, "lam": 240.0, "A": 18.0, "g": 9.81}, {"rho": 997.0, "lam": 180.0, "A": 10.0, "g": 9.8}))


def s529_bead_chain_group_speed() -> Structure:
    return Structure(
        "S529", "Group speed of a transverse wave along a chain of beads on a stretched string", "waves",
        "loaded_string_lattice_dispersion_group_speed_a_omega_zero_sqrt_one_minus_sine_squared_each_bead_loaded_further",
        (_in("T", "force", "N", "tension of the string", 200.0, (120.0, 300.0)),
         _in("a", "length", "cm", "distance between neighbouring beads", 10.0, (5.0, 15.0)),
         _in("mb", "mass", "g", "mass of each bead when today's session begins", 40.0, (25.0, 60.0)),
         _in("f", "frequency", "Hz", "frequency of the wave", 20.0, (10.0, 30.0)),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the wave", "2*pi*f"),
         _co("w0", "angular_frequency", "rad/s", "frequency scale of the chain, sqrt(T/(m a))", "sqrt(T/(mb*a))"),
         _co("s", "ratio", "1", "sine of half the phase advance between neighbouring beads", "w/(2*w0)"),
         _co("vg", "speed", "m/s", "group speed of the wave along the chain", "a*w0*sqrt(1 - s**2)")),
        "vg",
        (Assumption("A-chain", "The string between the beads is massless and straight, each bead is a point mass pulled only by the two segments of string next to it, the tension T is not changed by the small transverse "
                               "motion, the chain is infinitely long or ends in a perfect damper, and the beads are spaced equally, so that the equation of the n-th bead is m y'' = T (y[n+1] + y[n-1] - 2 y[n])/a "
                               "and the dispersion relation is w = 2 w0 sin(k a/2), whose group speed d w/d k is a w0 cos(k a/2).", "modelling", ("T", "a", "mb")),
         Assumption("A-band", "The frequency lies in the band of the chain, below the highest frequency 2 w0 that it can carry, and a further mass clipped rigidly on each bead adds to its mass without changing the spacing "
                              "or the tension.", "boundary_condition", ("mb", "f"))),
        _spec("A long chain of identical small beads is strung on a very light string at equal intervals of {a} cm. The string is stretched straight and horizontal at a tension of {T} N, which the small motion does "
              "not change, and when today's session begins each bead has a mass of {mb} g. The mass of the string between the beads is negligible, and each bead is a point mass that is pulled only by the two straight "
              "segments of string next to it. A vibrator at one end of the string drives the beads in the transverse direction, in a plane, with a sinusoidal wave of small amplitude and frequency {f} Hz that travels along "
              "the chain away from the vibrator; the chain is so long, or ends in a perfect damper, that no wave comes back, and no energy is lost. The frequency lies in the band of the chain, below the highest "
              "frequency that the chain can carry.",
              "At what speed does the energy of the wave travel along the chain, counting the whole mass of each bead as it stands when the wave passes?",
              "speed at which the energy of the wave travels along the chain", "m/s",
              "A separate cable B in another laboratory passes its signal at {v} {u}, but it is unrelated to this chain.",
              "A reference cable B passes its signal at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the wave.", "W", equivalent="cm/s"),
        ("mb", 1.5), _solve_bead_group_speed, 4,
        "the wave number found by root finding on w = 2 w0 sin(k a/2), and the group speed as the numerical derivative of w with respect to k, instead of the closed form a w0 sqrt(1 - (w/2 w0)^2)",
        solver_rel_tol=1e-9,
        instances=({"T": 200.0, "a": 10.0, "mb": 40.0, "f": 20.0}, {"T": 150.0, "a": 8.0, "mb": 30.0, "f": 15.0},
                   {"T": 250.0, "a": 12.0, "mb": 50.0, "f": 18.0}, {"T": 180.0, "a": 6.0, "mb": 35.0, "f": 25.0}))


def s530_plasma_group_delay() -> Structure:
    return Structure(
        "S530", "Time for a pulse of microwaves to cross a column of cold plasma at the group speed", "waves",
        "cold_plasma_group_speed_dispersion_omega_squared_equals_plasma_frequency_squared_plus_c_squared_k_squared_delay_column_lengthened",
        (_in("n", "number_density", "m^-3", "number density of the free electrons in the plasma", 4.0e16, (2.0e16, 6.0e16)),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.61e-19), provenance="assumed"),
         _in("eps0", "permittivity", "F/m", "permittivity of free space, a stated constant", 8.854e-12, (8.80e-12, 8.90e-12), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.10e-31, 9.12e-31), provenance="assumed"),
         _in("c", "speed", "Mm/s", "speed of light in vacuum, a stated constant", 299.8, (299.0, 300.0), provenance="assumed"),
         _in("f", "frequency", "GHz", "carrier frequency of the pulse", 3.0, (2.5, 5.0)),
         _in("L", "length", "cm", "length of the column of plasma, measured along the tube, when today's session begins", 60.0, (30.0, 120.0)),
         _co("wp", "angular_frequency", "rad/s", "plasma angular frequency", "sqrt(n*e**2/(eps0*me))"),
         _co("w", "angular_frequency", "rad/s", "angular carrier frequency of the pulse", "2*pi*f"),
         _co("vg", "speed", "m/s", "group speed of the pulse in the plasma", "c*sqrt(1 - (wp/w)**2)"),
         _co("t", "time", "ns", "time for the pulse to cross the column", "L/vg")),
        "t",
        (Assumption("A-constants", "c, e, eps0 and me are the stated constants.", "modelling", ("c",)),
         Assumption("A-plasma", "The plasma is cold, collisionless and unmagnetised, with immobile ions and a uniform electron density, and the column is so wide that the waves cross it as in an unbounded plasma, with the "
                                "dispersion relation w^2 = wp^2 + c^2 k^2 and the plasma angular frequency wp^2 = n e^2/(eps0 me); the carrier frequency is above the plasma frequency, and the pulse has a narrow spectrum, "
                                "so that it keeps its shape and travels at the group speed d w/d k = c sqrt(1 - wp^2/w^2).", "modelling", ("n", "e", "eps0", "me", "f")),
         Assumption("A-column", "Reflection and delay at the ends of the column are negligible, and a further length of the same tube, filled with the same plasma at the same density and joined end to end with no step, "
                                "adds its length to the path of the pulse.", "boundary_condition", ("L",))),
        _spec("A pulse of microwaves with a narrow spectrum about a carrier frequency of {f} GHz crosses a column of uniform plasma that fills a tube, entering at one end and leaving at the other. The plasma is cold, "
              "collisionless and unmagnetised, with {n} free electrons in each cubic metre and immobile ions, and the column is so wide that the waves cross it as in an unbounded plasma, with the dispersion "
              "relation ω² = ωp² + c²k², where ω is two π times the frequency of the wave and the square of the plasma angular frequency is ωp² = n e²/(ε₀ me), n being the number density of the electrons. The carrier frequency is above the plasma frequency. The "
              "pulse keeps its shape and travels at the group speed dω/dk, and the reflection and the delay at the two ends of the column are negligible. When today's session begins the column is {L} cm long, measured "
              "along the tube. Take c = {c} Mm/s, e = {e} C, ε₀ = {eps0} F/m and me = {me} kg.",
              "How long does the pulse take to cross the column from one end to the other, counting the whole column as it stands when the pulse is sent?",
              "time for the pulse to cross the column", "ns",
              "A separate link B in another laboratory delays its pulse by {v} {u}, but it is unrelated to this column.",
              "A reference link B delays its pulse by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the crossing.", "W", equivalent="μs",
              formats={"n": ".3g", "e": ".4g", "eps0": ".4g", "me": ".4g"}),
        ("L", 1.4), _solve_plasma_delay, 7,
        "the wave number from the dispersion relation and the group speed as the numerical derivative of w(k) there, then the time L/vg, instead of the closed form vg = c sqrt(1 - (wp/w)^2)",
        solver_rel_tol=1e-9,
        instances=({"n": 4.0e16, "e": 1.602e-19, "eps0": 8.854e-12, "me": 9.109e-31, "c": 299.8, "f": 3.0, "L": 60.0},
                   {"n": 5.0e16, "e": 1.602e-19, "eps0": 8.854e-12, "me": 9.109e-31, "c": 299.8, "f": 3.5, "L": 45.0},
                   {"n": 3.0e16, "e": 1.602e-19, "eps0": 8.854e-12, "me": 9.109e-31, "c": 299.8, "f": 2.8, "L": 80.0},
                   {"n": 6.0e16, "e": 1.602e-19, "eps0": 8.854e-12, "me": 9.109e-31, "c": 299.8, "f": 4.0, "L": 50.0}))


ALL = (s521_pulse_time_loaded_string, s522_echo_time_test_tank, s523_string_wave_power, s524_fixed_free_string, s525_crest_time_shallow_channel, s526_group_delay_glass,
       s527_driven_string_loops, s528_deep_water_wave_power, s529_bead_chain_group_speed, s530_plasma_group_delay)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S521": "introductory", "S522": "introductory", "S523": "introductory", "S524": "intermediate", "S525": "intermediate",
    "S526": "intermediate", "S527": "upper-university", "S528": "upper-university", "S529": "upper-university", "S530": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S521": _plan(
        "S521",
        "The tension in the horizontal part is the weight of the load; a pulse runs at the square root of the tension over the linear density; the time is the length over that speed. Find the speed, then the time.",
        {"v": ("Pulse speed, v = sqrt(m g/mu)", "The tension is m g, and a transverse pulse on a string runs at sqrt(T/mu)."),
         "t": ("Time of the pulse, t = L/v", "The pulse covers the horizontal length L at a constant speed.")},
        "A longer string takes proportionally longer to cross at the same tension."),
    "S522": _plan(
        "S522",
        "Sound runs at the square root of the bulk modulus over the density; the pulse crosses the depth twice. Find the speed of sound, then the round-trip time.",
        {"c": ("Speed of sound, c = sqrt(B/rho)", "The wave speed in a fluid is the square root of the bulk modulus over the density."),
         "t": ("Round-trip time of the echo, t = 2 h/c", "The pulse climbs the depth h to the surface and returns the same distance.")},
        "A deeper tank lengthens the round trip in proportion to the depth."),
    "S523": _plan(
        "S523",
        "The tension is the weight of the load and the wave speed is sqrt(T/mu); the energy of the wave for each metre is mu omega^2 A^2/2 and it travels at the wave speed. Find the speed, then the mean power.",
        {"v": ("Wave speed, v = sqrt(m g/mu)", "The tension is m g, and the speed of a transverse wave is sqrt(T/mu)."),
         "P": ("Mean power, P = mu omega^2 A^2 v/2 = 2 pi^2 mu f^2 A^2 v", "The energy for each metre of the wave, kinetic and elastic together, is mu omega^2 A^2/2, and it advances at the speed v.")},
        "A heavier load raises the tension and the wave speed, so the same vibration carries more power, in proportion to the square root of the load."),
    "S524": _plan(
        "S524",
        "With a node at the wall and an antinode at the ring a quarter of a wavelength fits in the string; the wave speed is sqrt(T/mu). Find the speed, the wavelength, then the frequency.",
        {"v": ("Wave speed, v = sqrt(T/mu)", "The speed of a transverse wave on a string is sqrt(T/mu)."),
         "lam": ("Wavelength of the lowest mode, lam = 4 L", "A node at one end and an antinode at the other leave a quarter of a wavelength between them in the lowest mode."),
         "f": ("Frequency of the lowest mode, f = v/lam", "The frequency is the wave speed over the wavelength.")},
        "A tighter string raises the wave speed and so the frequency, in proportion to the square root of the tension."),
    "S525": _plan(
        "S525",
        "A crest of a long wave runs at the shallow-water speed; it runs from the paddle to the end board and back, a distance twice that of the board. Find the distance, the speed, then the time.",
        {"D": ("Distance run by the crest, D = 2 xw", "The crest runs out to the end board, which is a distance xw from the paddle, and back the same distance."),
         "c": ("Crest speed, c = sqrt(g h)", "The speed of long waves in water of depth h."),
         "t": ("Round-trip time of the crest, t = D/c", "The crest covers the whole distance out and back at a constant speed.")},
        "Moving the end board further from the paddle lengthens the distance and so the time."),
    "S526": _plan(
        "S526",
        "A narrow-band pulse travels at c divided by the group index n - lam dn/dlam, which for n = A + B/lam^2 is A + 3 B/lam^2. Find the group index, the group speed, then the time.",
        {"ng": ("Group index, n_g = A + 3 B/lam^2", "n - lam dn/dlam with n = A + B/lam^2 and dn/dlam = -2 B/lam^3."),
         "vg": ("Group speed of the pulse, v_g = c/n_g", "The envelope of a narrow-band pulse travels at the group speed."),
         "t": ("Transit time of the pulse, t = L/v_g", "The pulse covers the fibre length L at the group speed.")},
        "A longer fibre takes proportionally longer to cross."),
    "S527": _plan(
        "S527",
        "A standing wave of n loops has a wavelength 2 L/n; the wave speed is the frequency times the wavelength; the tension is mu v^2 and the load is T/g. Find the wavelength, the speed, the tension, then the load.",
        {"lam": ("Wavelength of the wave, lam = 2 L/n", "n loops are n half-wavelengths between the two nodes a distance L apart."),
         "v": ("Wave speed from f and lam, v = f lam", "The wave speed is the frequency times the wavelength."),
         "T": ("Tension of the string, T = mu v^2", "The speed of a transverse wave on a string is sqrt(T/mu)."),
         "M": ("Mass of the load, M = T/g", "The tension is the weight of the load at rest.")},
        "A longer string needs a heavier load for the same loops, because the wavelength and so the speed grow with the length."),
    "S528": _plan(
        "S528",
        "A deep-water wave has the phase speed sqrt(g lam/2 pi) and the group speed half of it; the energy for each square metre is rho g A^2/2; the power for each metre of width is that energy times the group speed. "
        "Find the phase speed, the group speed, the energy, then the power.",
        {"c": ("Phase speed, c = sqrt(g lam/(2 pi))", "The deep-water relation w^2 = g k with k = 2 pi/lam gives w/k = sqrt(g/k)."),
         "cg": ("Group speed of the waves, c_g = c/2", "d w/d k of sqrt(g k) is half of w/k."),
         "E": ("Energy for each square metre, E = rho g A^2/2", "Kinetic and potential energy of the waves together."),
         "P": ("Power for each metre of width, P = E c_g", "The energy of a wave train is carried at the group speed.")},
        "Longer waves of the same amplitude travel faster, so they carry more power."),
    "S529": _plan(
        "S529",
        "For a chain of beads the equation of each bead gives w = 2 w0 sin(k a/2) with w0 = sqrt(T/(m a)); the group speed is d w/d k = a w0 cos(k a/2). Find the angular frequency, w0, the sine of half the phase advance, then the group speed.",
        {"w": ("Angular frequency, w = 2 pi f", "The angular frequency of the vibrator."),
         "w0": ("Frequency scale, w0 = sqrt(T/(m a))", "Each bead of mass m is pulled by two string segments of tension T over a spacing a."),
         "s": ("Sine of half the phase advance, s = w/(2 w0)", "From w = 2 w0 sin(k a/2)."),
         "vg": ("Group speed, v_g = a w0 sqrt(1 - s^2)", "d w/d k = a w0 cos(k a/2) with cos(k a/2) = sqrt(1 - s^2).")},
        "A heavier bead lowers the frequency scale and so the group speed."),
    "S530": _plan(
        "S530",
        "The dispersion relation w^2 = wp^2 + c^2 k^2 gives the group speed c sqrt(1 - wp^2/w^2); the time is the length over it. Find the plasma frequency, the carrier angular frequency, the group speed, then the time.",
        {"wp": ("Plasma angular frequency, wp = sqrt(n e^2/(eps0 me))", "The electrons oscillate against the immobile ions at this frequency."),
         "w": ("Carrier angular frequency, w = 2 pi f", "The angular frequency of the carrier."),
         "vg": ("Group speed, v_g = c sqrt(1 - (wp/w)^2)", "d w/d k of sqrt(wp^2 + c^2 k^2) is c^2 k/w, which is c sqrt(1 - wp^2/w^2)."),
         "t": ("Crossing time of the pulse, t = L/v_g", "The pulse covers the length L of the column at the group speed.")},
        "A longer column delays the pulse in proportion to its length."),
}
