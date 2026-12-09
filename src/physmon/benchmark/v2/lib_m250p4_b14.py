"""M500 phase 4, batch b14: ten new DECOY-v2 structures S531 to S540 in acoustics (the intensity level of a loudspeaker at a distance in a free field, the lowest resonance of a pipe open at both ends, the beat between two tuning forks one of which carries a lump of clay, the intensity level behind a limp partition, the Doppler shift of the echo from a bead carried on a belt, the intensity level behind a foam plug in a duct, the pressure level of a sound projector at sea, the reverberation time of a lecture room, the level of two loudspeakers driven in phase and the attenuation of a Herschel-Quincke tube), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b13.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the intensity from the power through the area of the sphere found by quadrature; the lowest resonance of the pipe from the root of sin(k L_eff) = 0; the transmission through the limp partition from the complex amplitudes of the incident, reflected and transmitted waves; the echo frequency from the arrival times of successive wavefronts at the probe, found by root finding; the intensity of the plug from the exponential law integrated along the foam; the level at sea from the spreading area and an absorption integrated along the range; the reverberation time from the decay of the energy of the room, integrated numerically; the pressure of two sources as the sum of the two complex pressures; the transmitted amplitude of the tube as the mean of the two complex path factors), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (free field, point source, no absorption unless a coefficient is stated; the reference intensity or the reference pressure; still air with the stated speed of sound; the model of the partition, the plug, the sea, the room, the two sources and the tube; which mode and which end correction) and every constant with its value is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b14.py`. No numeral appears in a context except as an input node.

Acoustics is the topic: intensity and decibels, Doppler, pipes and resonators, beats and absorption. The batch avoids the programs of S21 (the frequency heard from an approaching source), S63 (the resonance of a closed pipe), S236 (the resonance of a flask with a narrow neck), S253 (sound transmitted from air into water), S254 (the intensity at a distance from a siren with air absorption), S269 (the beat between a fork and a closed pipe), S270 (the echo from a receding lorry), S271 (a Kundt tube), S272 and S329 (resonance tubes), S321 and S322 (the buzzer on an arm and the car horn), S326 (two loudspeakers on hard ground), S328 (the beat between two strings), S330 (the sonic boom), S231 (the echo beat from a moving wall) and S13 of the waves batches.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S531, S532, S535 introductory (two relations); S533, S534, S536 intermediate (three relations); S537, S538, S539, S540 upper-university (four relations).
Relations (computed nodes): S531 2, S532 2, S533 3, S534 3, S535 2, S536 3, S537 4, S538 4, S539 4, S540 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import cmath
import math

from scipy.integrate import quad
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, time, mass = dm.UNITS["m"].dim, dm.UNITS["s"].dim, dm.UNITS["kg"].dim
    power = dm.UNITS["W"].dim
    extra = (("dB", dm.DIMLESS, 1.0),
             ("dB/km", length ** -1, 1e-3),
             ("mm/s", length / time, 1e-3),
             ("W/cm^2", power / length ** 2, 1e4),
             ("μPa", mass / (length * time ** 2), 1e-6),
             ("s/m", time / length, 1.0),
             ("g/cm^3", mass / length ** 3, 1e3))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

C_AIR = 343.0
RHO_AIR = 1.20


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_speaker_level(power, r, i0):
    # The intensity is the power over the area of the sphere of radius r, the area found as the integral of 2 pi r^2 sin(theta); the level is ten times the common logarithm of I/I0.
    area = quad(lambda th: 2.0 * math.pi * r ** 2 * math.sin(th), 0.0, math.pi, epsabs=0.0, epsrel=1e-13)[0]
    return float(10.0 * math.log10(power / area / i0))


def _solve_open_pipe(c, length, radius):
    # The lowest wave number at which the pressure vanishes at both ends of the effective length, sin(k L_eff) = 0, found by root finding; the frequency is c k / 2 pi.
    leff = length + 1.2 * radius
    k = brentq(lambda kk: math.sin(kk * leff), 0.5 * math.pi / leff, 1.5 * math.pi / leff, xtol=1e-16, rtol=1e-14)
    return float(c * k / (2.0 * math.pi))


def _solve_partition_level(l_in, rho_w, d, f, rho, c):
    # The limp partition of surface mass m = rho_w d separates two half-spaces of air; the amplitude transmission coefficient follows from the continuity of the particle velocity and the equation
    # of motion of the sheet, t = 2 Z/(2 Z + i w m) with Z = rho c, and the level behind it is the incident level plus ten times the common logarithm of |t|^2.
    z = rho * c
    mass = rho_w * d
    t = 2.0 * z / (2.0 * z + 1j * 2.0 * math.pi * f * mass)
    return float(l_in + 10.0 * math.log10(abs(t) ** 2))


def _solve_belt_shift(f0, c, v):
    # Wavefronts leave the probe at t_n = n/f0; the bead moves straight towards the probe along the line joining them, so its distance from the probe is d0 - v t exactly, it meets front n at t
    # with c (t - t_n) = d0 - v t, and the reflected front is back at the probe at t + (d0 - v t)/c; the echo frequency is the number of fronts divided by the time between the arrival of the
    # first and of the last; the wavelength of each sound is c over its frequency, and the shortening is the wavelength sent minus that of the echo.
    u = v
    d0 = 50.0

    def arrival(n):
        tn = n / f0
        t_hit = brentq(lambda t: c * (t - tn) - (d0 - u * t), tn, tn + 2.0 * d0 / c, xtol=1e-18, rtol=1e-15)
        return t_hit + (d0 - u * t_hit) / c

    n_fronts = 400000
    echo = n_fronts / (arrival(n_fronts) - arrival(0))
    return float(c / f0 - c / echo)


def _solve_fork_beat(f0, m_e, m_c):
    # The loaded fork is a mass on a spring of unchanged stiffness k, f = sqrt(k/m)/(2 pi) with k fixed by the unloaded fork; the beat frequency is the difference of the two frequencies.
    k = m_e * (2.0 * math.pi * f0) ** 2
    f1 = math.sqrt(k / (m_e + m_c)) / (2.0 * math.pi)
    return float(f0 - f1)


def _solve_foam_level(l_in, alpha, d):
    # The intensity falls as exp(-alpha x) along the foam; the intensity at the far face is the entrance intensity times the exponential integrated from 0 to d, 1 - alpha integral of exp(-alpha x) dx.
    fraction = 1.0 - alpha * quad(lambda x: math.exp(-alpha * x), 0.0, d, epsabs=0.0, epsrel=1e-13)[0]
    return float(l_in + 10.0 * math.log10(fraction))


def _solve_sea_level(power, r, alpha, rho, c, pref):
    # The intensity spread over the sphere, then the loss accumulated as the integral of the absorption along the range; the pressure from I = p^2/(rho c) and the level from p/p_ref.
    intensity = power / (4.0 * math.pi * r ** 2)
    loss_db = quad(lambda x: alpha, 0.0, r, epsabs=0.0, epsrel=1e-13)[0]
    intensity *= 10.0 ** (-loss_db / 10.0)
    p = math.sqrt(intensity * rho * c)
    return float(20.0 * math.log10(p / pref))


def _solve_reverberation(v, s, st, ap, at, ks):
    # The energy of a diffuse field decays as exp(-c A t/(4 V)); Sabine's constant ks = 24 ln(10)/c fixes the speed of sound c that goes with it, and the time for a fall of sixty decibels is found by root finding.
    absorption = ap * (s - st) + at * st
    c_sound = 24.0 * math.log(10.0) / ks
    rate = c_sound * absorption / (4.0 * v)
    return float(brentq(lambda t: math.exp(-rate * t) - 1.0e-6, 1e-6, 1e4, xtol=1e-14, rtol=1e-14))


def _solve_pair_level(power, s, x, rho, c, p0):
    # Each loudspeaker alone gives the rms pressure sqrt(rho c P/(4 pi d^2)) at the distance d; the two are in phase at the point on the bisector, so the complex pressures add; the level is 20 log10(p/p0).
    d = math.hypot(x, s / 2.0)
    p1 = math.sqrt(rho * c * power / (4.0 * math.pi * d ** 2))
    total = abs(p1 * cmath.exp(-0.7j) + p1 * cmath.exp(-0.7j))
    return float(20.0 * math.log10(total / p0))


def _solve_hq_attenuation(f, c, g, l_short, l_long):
    # The two branches carry half of the wave each, each losing amplitude as exp(-g l); at the outlet the amplitude is the mean of the two complex path factors exp(-(g + i k) l), and the attenuation is minus ten times the
    # common logarithm of the squared modulus of that mean.
    k = 2.0 * math.pi * f / c
    mean = 0.5 * (cmath.exp(-(g + 1j * k) * l_short) + cmath.exp(-(g + 1j * k) * l_long))
    return float(-10.0 * math.log10(abs(mean) ** 2))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s531_speaker_level_free_field() -> Structure:
    return Structure(
        "S531", "Intensity level read by a microphone at a distance from a small loudspeaker in a free field", "acoustics",
        "point_source_free_field_intensity_level_decibel_inverse_square_microphone_moved_back",
        (_in("P", "power", "W", "acoustic power radiated by the loudspeaker", 0.040, (0.01, 0.2)),
         _in("r", "length", "m", "distance of the microphone from the loudspeaker when today's session begins", 2.5, (1.0, 12.0)),
         _in("I0", "intensity", "W/m^2", "reference intensity of the decibel scale, a stated constant", 1.0e-12, (0.9e-12, 1.1e-12), provenance="assumed"),
         _co("I", "intensity", "W/m^2", "intensity of the sound at the microphone", "P/(4*pi*r**2)"),
         _co("L", "level", "dB", "intensity level of the sound at the microphone", "10*log(I/I0)/log(10)")),
        "L",
        (Assumption("A-field", "The loudspeaker is a point source in a free field: it radiates equally in all directions, no wall, floor or ceiling reflects sound to the microphone, and the air absorbs none of it, so that the intensity is "
                               "the acoustic power over the area of the sphere 4 pi r^2.", "modelling", ("P", "r")),
         Assumption("A-level", "The intensity level is 10 log10(I/I0) with the stated reference intensity I0.", "modelling", ("I0",)),
         Assumption("A-line", "Moved back along the same straight line directly away from the loudspeaker, the microphone adds its displacement to its distance from the loudspeaker.", "boundary_condition", ("r",))),
        _spec("A small loudspeaker hangs on a long cable in a large hall, far from every wall, from the floor and from the ceiling, so that no reflected sound reaches the microphone. The loudspeaker is small compared "
              "with every distance used here and radiates a steady acoustic power of {P} W equally in all directions, and the air absorbs none of the sound. A microphone on a stand, level with the loudspeaker, reads the "
              "intensity level of the sound. When today's session begins the microphone is {r} m from the loudspeaker. The intensity of the sound at a distance r from the loudspeaker is its acoustic power divided by the area of "
              "a sphere of radius r. The intensity level in decibels is ten times the common logarithm of the intensity divided by the reference intensity {I0} W/m².",
              "What intensity level does the microphone read, counting its distance from the loudspeaker as it stands when the level is read?",
              "intensity level read by the microphone", "dB",
              "A separate microphone B in another hall reads {v} {u}, but it is unrelated to this loudspeaker.",
              "A reference microphone B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m", formats={"I0": ".1e"}),
        ("r", 2.5), _solve_speaker_level, 3,
        "the intensity from the area of the sphere found as the integral of 2 pi r^2 sin(theta), instead of 4 pi r^2, then the level 10 log10(I/I0)",
        solver_rel_tol=1e-9,
        instances=({"P": 0.040, "r": 2.5, "I0": 1.0e-12}, {"P": 0.025, "r": 1.8, "I0": 1.0e-12},
                   {"P": 0.060, "r": 4.0, "I0": 1.0e-12}, {"P": 0.032, "r": 3.2, "I0": 1.0e-12}))


def s532_open_pipe_resonance() -> Structure:
    return Structure(
        "S532", "Lowest resonance frequency of an organ pipe open at both ends, with its end corrections", "acoustics",
        "open_open_pipe_lowest_resonance_end_correction_point_six_radii_each_end_pipe_lengthened",
        (_in("c", "speed", "m/s", "speed of sound in the air of the pipe, a stated constant", 343.0, (330.0, 350.0), provenance="assumed"),
         _in("L", "length", "cm", "length of the pipe, measured along its axis, when today's session begins", 60.0, (40.0, 100.0)),
         _in("a", "length", "cm", "inner radius of the pipe", 2.0, (1.0, 3.0)),
         _co("Le", "length", "m", "effective length of the air column, the length of the pipe plus the end correction at both ends", "L + 1.2*a"),
         _co("f", "frequency", "Hz", "frequency of the lowest resonance of the pipe", "c/(2*Le)")),
        "f",
        (Assumption("A-pipe", "The pipe is a straight cylinder, open at both ends, its air at rest and at one temperature, with a rigid wall and no loss; its lowest mode has a pressure node a distance 0.6 a beyond each open end, "
                              "so that half a wavelength fits in the effective length L + 1.2 a; the radius is small compared with the wavelength.", "modelling", ("c", "L", "a")),
         Assumption("A-join", "A further length of the same pipe, of the same radius, joined on at one end with no step in the bore, adds its length to the length of the pipe.", "boundary_condition", ("L",))),
        _spec("An organ pipe is a straight cylindrical tube of inner radius {a} cm, open at both ends, and the air in it is at rest and at one uniform temperature. The speed of sound in the air is {c} m/s. "
              "When today's session begins the pipe is {L} cm long, measured along its axis. The pipe is blown so that it sounds its lowest resonance, in which the air vibrates as in a column with a pressure node "
              "a distance of six tenths of the radius beyond each open end, so that half a wavelength fits in the length of the pipe plus twelve tenths of the radius. The radius is small compared with the wavelength, and the wall "
              "of the pipe is rigid and loses no sound.",
              "What is the frequency of the lowest resonance of the pipe, counting the whole pipe as it stands when it is blown?",
              "frequency of the lowest resonance of the pipe", "Hz",
              "A separate organ B in another hall sounds a note of {v} {u}, but it is unrelated to this pipe.",
              "A reference organ B sounds a note of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m", equivalent="kHz"),
        ("L", 1.4), _solve_open_pipe, 3,
        "the lowest wave number at which sin(k Le) = 0, found by root finding, and the frequency c k/(2 pi), instead of the closed form c/(2 Le)",
        solver_rel_tol=1e-9,
        instances=({"c": 343.0, "L": 60.0, "a": 2.0}, {"c": 340.0, "L": 45.0, "a": 1.5}, {"c": 345.0, "L": 80.0, "a": 2.5}, {"c": 343.0, "L": 95.0, "a": 1.2}))


def s533_partition_level() -> Structure:
    return Structure(
        "S533", "Intensity level behind a limp partition of board for a plane sound wave at normal incidence", "acoustics",
        "limp_wall_mass_law_normal_incidence_transmission_loss_decibel_board_thickened",
        (_in("Lin", "level", "dB", "intensity level of the incident sound on the loud side", 86.0, (70.0, 100.0)),
         _in("rw", "density", "kg/m^3", "density of the board", 700.0, (500.0, 900.0)),
         _in("d", "length", "cm", "thickness of the board when today's session begins", 2.0, (1.0, 4.0)),
         _in("f", "frequency", "Hz", "frequency of the sound", 500.0, (300.0, 800.0)),
         _in("rho", "density", "kg/m^3", "density of the air, a stated constant", 1.20, (1.15, 1.25), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of sound in the air, a stated constant", 343.0, (330.0, 350.0), provenance="assumed"),
         _co("x", "ratio", "1", "ratio of the inertia of the board to the acoustic impedance of the air, pi f rw d/(rho c)", "pi*f*rw*d/(rho*c)"),
         _co("TL", "level", "dB", "transmission loss of the partition", "10*log(1 + x**2)/log(10)"),
         _co("Lout", "level", "dB", "intensity level of the transmitted sound on the quiet side", "Lin - TL")),
        "Lout",
        (Assumption("A-limp", "The partition is a thin, limp sheet of board, large in extent and with every part moving together, so that the only property that counts is its surface mass rw d; a plane wave meets it at normal incidence, "
                              "the air on each side has the density rho and the sound speed c, and no sound goes round it or through gaps.", "modelling", ("rw", "d", "rho", "c")),
         Assumption("A-law", "With the particle velocity continuous through the sheet and the sheet obeying Newton's second law, the transmitted intensity is the fraction 1/(1 + x^2) of the incident intensity with "
                             "x = pi f rw d/(rho c), so that the transmission loss is 10 log10(1 + x^2).", "modelling", ("f",)),
         Assumption("A-layer", "A further layer of the same board bonded to the partition in perfect contact, so that the two move as one sheet, adds its thickness to the thickness of the board.", "boundary_condition", ("d",))),
        _spec("A thin sheet of board of density {rw} kg/m³ stands as a partition across a large opening, with air on both sides. The air has density {rho} kg/m³ and the speed of sound in it is {c} m/s. When today's session begins "
              "the board is {d} cm thick. A plane sound wave of frequency {f} Hz meets the board at normal incidence, and the intensity level of the incident wave on the loud side is {Lin} dB. The board is limp and "
              "large, every part of it moves together as one sheet, no sound goes round it or through gaps in it, and the only property of the board that counts is its mass for each square metre. The velocity of "
              "the air is the same on both sides of the board, and the board obeys Newton's second law, so that the intensity transmitted is the incident intensity divided by one plus x squared, where x is π times the frequency times the "
              "density of the board times its thickness, divided by the density of the air times the speed of sound in it. The intensity level is ten times the common logarithm of the intensity.",
              "What is the intensity level of the transmitted sound on the quiet side, counting the whole board as it stands when the sound meets it?",
              "intensity level of the transmitted sound on the quiet side", "dB",
              "A separate meter B in another room reads {v} {u}, but it is unrelated to this partition.",
              "A reference meter B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the transmission.", "m"),
        ("d", 1.5), _solve_partition_level, 6,
        "the amplitude transmission coefficient 2 Z/(2 Z + i w m) of the sheet from the continuity of the particle velocity, and the level behind it as the incident level plus 10 log10 of its squared modulus, instead of 10 log10(1 + x^2)",
        solver_rel_tol=1e-9,
        instances=({"Lin": 86.0, "rw": 700.0, "d": 2.0, "f": 500.0, "rho": 1.20, "c": 343.0}, {"Lin": 92.0, "rw": 650.0, "d": 1.5, "f": 400.0, "rho": 1.20, "c": 343.0},
                   {"Lin": 78.0, "rw": 800.0, "d": 2.5, "f": 600.0, "rho": 1.20, "c": 343.0}, {"Lin": 95.0, "rw": 600.0, "d": 3.0, "f": 350.0, "rho": 1.20, "c": 343.0}))


def s534_belt_doppler() -> Structure:
    return Structure(
        "S534", "Shortening of the wavelength of the ultrasound echoed by a small bead carried towards the probe on a belt in a water tank", "acoustics",
        "ultrasonic_echo_from_moving_reflector_exact_doppler_wavelength_shortening_straight_towards_probe_belt_speed_raised",
        (_in("f0", "frequency", "MHz", "frequency of the ultrasound sent by the probe", 5.0, (2.0, 10.0)),
         _in("c", "speed", "m/s", "speed of sound in the water, a stated constant", 1480.0, (1450.0, 1500.0), provenance="assumed"),
         _in("v", "speed", "mm/s", "speed of the belt, and so of the bead, when today's session begins", 60.0, (30.0, 120.0)),
         _co("fe", "frequency", "MHz", "frequency of the echo received at the probe", "f0*(c + v)/(c - v)"),
         _co("le", "length", "mm", "wavelength of the echo in the water", "c/fe"),
         _co("dl", "length", "nm", "shortening of the wavelength, the wavelength sent minus the wavelength of the echo", "c/f0 - le")),
        "dl",
        (Assumption("A-doppler", "The water is at rest, the probe is fixed, and the bead is a small point reflector that moves in a straight line at a constant speed well below the speed of sound; the sound reflected by a reflector "
                                 "approaching the probe at the speed v along the line joining them has the frequency f0 (c + v)/(c - v), and the wavelength of each sound in the water is c over its frequency.", "modelling", ("c", "f0", "v")),
         Assumption("A-belt", "The belt carries the bead at a steady speed straight towards the probe along the line joining them, so that the distance of the bead from the probe falls by exactly v each second; the further speed of the belt adds to its speed and the bead moves with the belt.", "boundary_condition", ("v",))),
        _spec("A fixed ultrasonic probe in a large tank of still water sends a continuous sound of frequency {f0} MHz towards a small bead that is carried by a belt straight towards the probe, along the line joining the bead to the probe, and reflects the sound back to the "
              "probe, which also receives it. The speed of sound in the water, c, is {c} m/s. When today's session begins the belt, and so the bead, moves at {v} mm/s, steadily, the bead approaching the probe along that line. "
              "The bead is so small that it reflects like a point and its speed is far below the speed of sound. The echo has the frequency sent times the sum of c and the speed of the bead divided by the difference of c "
              "and the speed of the bead, and the wavelength of each sound in the water is c divided by its frequency.",
              "By how much is the wavelength of the echo shorter than the wavelength sent, counting the belt speed as it stands when the echo is received?",
              "shortening of the wavelength of the echo compared with the wavelength sent", "nm",
              "A separate probe B in another tank shows a shortening of {v} {u}, but it is unrelated to this bead.",
              "A reference probe B shows a shortening of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the echo.", "W", equivalent="pm"),
        ("v", 1.5), _solve_belt_shift, 3,
        "the arrival times at the probe of successive wavefronts reflected by the moving bead, each found by root finding, and the echo frequency as the number of fronts over the time between the first and the last arrival, minus f0, instead of the closed form",
        solver_rel_tol=1e-6,
        instances=({"f0": 5.0, "c": 1480.0, "v": 60.0}, {"f0": 4.0, "c": 1500.0, "v": 80.0},
                   {"f0": 7.5, "c": 1470.0, "v": 45.0}, {"f0": 3.0, "c": 1490.0, "v": 100.0}))


def s535_fork_beat_clay() -> Structure:
    return Structure(
        "S535", "Beat frequency between two identical tuning forks when one carries a lump of modelling clay on a prong", "acoustics",
        "beat_between_two_forks_one_loaded_with_clay_mass_on_spring_frequency_ratio_square_root_clay_added",
        (_in("f0", "frequency", "Hz", "frequency of each fork when unloaded", 128.0, (100.0, 260.0)),
         _in("me", "mass", "g", "effective vibrating mass of a fork, referred to the tips of its prongs", 50.0, (35.0, 70.0)),
         _in("mc", "mass", "g", "mass of the lump of modelling clay on the prong of the first fork when today's session begins", 1.5, (0.8, 3.0)),
         _co("f1", "frequency", "Hz", "frequency of the first fork with its clay", "f0*sqrt(me/(me + mc))"),
         _co("fb", "frequency", "Hz", "beat frequency of the two forks sounded together", "f0 - f1")),
        "fb",
        (Assumption("A-mass", "Each fork is a mass on a spring: its frequency is sqrt(k/m)/(2 pi) with the same stiffness k for both forks and the effective mass me referred to the tips; the clay is pressed on the tip of a prong, "
                              "so that it adds its whole mass to the effective mass, and it does not change the stiffness; the amplitude is small and the damping is negligible.", "modelling", ("me", "mc", "f0")),
         Assumption("A-beat", "The two forks are sounded together with comparable loudness, and the beat frequency is the difference of their two frequencies.", "modelling", ("f0",)),
         Assumption("A-clay", "A further mass of the same clay pressed on to the same lump, at the same tip, adds its mass to the lump.", "boundary_condition", ("mc",))),
        _spec("Two identical tuning forks each sound a frequency of {f0} Hz when unloaded. Each fork vibrates like a mass on a spring of the same stiffness, with an effective vibrating mass of {me} g referred to the tips "
              "of its prongs, and its stiffness stays the same when mass is added at the tip. When today's session begins a lump of modelling clay of mass {mc} g is pressed on the tip of one prong of the first fork, and the "
              "second fork carries nothing. The amplitudes are small and the damping is negligible. The two forks are sounded together with comparable loudness, and the beat frequency is the difference of their two frequencies.",
              "What is the beat frequency of the two forks, counting the whole lump of clay as it stands when they are sounded?",
              "beat frequency of the two forks", "Hz",
              "A separate pair of organ pipes B in another hall beats at {v} {u}, but it is unrelated to these forks.",
              "A reference pair of organ pipes B beats at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the beats.", "m"),
        ("mc", 1.5), _solve_fork_beat, 3,
        "the spring stiffness fixed by the unloaded fork, k = me (2 pi f0)^2, the frequency of the loaded fork sqrt(k/(me + mc))/(2 pi), and the beat as the difference, instead of the closed form f0 (1 - sqrt(me/(me + mc)))",
        solver_rel_tol=1e-9,
        instances=({"f0": 128.0, "me": 50.0, "mc": 1.5}, {"f0": 192.0, "me": 45.0, "mc": 1.0}, {"f0": 160.0, "me": 60.0, "mc": 2.0}, {"f0": 200.0, "me": 55.0, "mc": 1.2}))


def s536_foam_plug_level() -> Structure:
    return Structure(
        "S536", "Intensity level at the far end of a plug of porous foam that fills a sound duct", "acoustics",
        "plane_wave_in_duct_through_absorbing_foam_plug_exponential_intensity_decay_level_drop_foam_lengthened",
        (_in("Lin", "level", "dB", "intensity level of the sound at the entrance face of the foam", 92.0, (70.0, 105.0)),
         _in("al", "wavenumber", "1/m", "absorption coefficient of the foam for the intensity of the sound", 14.0, (8.0, 25.0)),
         _in("d", "length", "cm", "length of the plug of foam along the duct when today's session begins", 20.0, (10.0, 40.0)),
         _co("xx", "ratio", "1", "product of the absorption coefficient and the length of the plug", "al*d"),
         _co("tr", "ratio", "1", "fraction of the entrance intensity that reaches the far face", "exp(-xx)"),
         _co("Lout", "level", "dB", "intensity level of the sound at the far face of the foam", "Lin + 10*log(tr)/log(10)")),
        "Lout",
        (Assumption("A-duct", "The sound is a plane wave in a straight duct of rigid walls that loses nothing to the walls, the foam fills the cross-section of the duct, and its faces are matched to the air so that no sound is reflected "
                              "at either face; inside the foam the intensity falls as exp(-al x) along the duct.", "modelling", ("Lin", "al")),
         Assumption("A-foam", "A further length of the same foam pushed into the duct against the plug, filling the cross-section with no gap, adds its length to the plug.", "boundary_condition", ("d",))),
        _spec("A plane sound wave travels along a straight duct of rigid walls that lose no sound, and meets a plug of porous foam that fills the whole cross-section of the duct. The faces of the foam reflect no sound. "
              "Inside the foam the intensity of the sound falls with the distance x along the duct as the exponential of minus {al} per metre times x. When today's session begins the plug is {d} cm long, measured along the duct. "
              "At the entrance face of the foam the intensity level of the sound is {Lin} dB. The intensity level is ten times the common logarithm of the intensity.",
              "What is the intensity level of the sound at the far face of the foam, counting the whole plug as it stands when the sound passes?",
              "intensity level of the sound at the far face of the foam", "dB",
              "A separate duct B in another building shows a level of {v} {u}, but it is unrelated to this plug.",
              "A reference duct B shows a level of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m"),
        ("d", 1.5), _solve_foam_level, 3,
        "the intensity at the far face as the entrance intensity times one minus the absorption coefficient times the integral of exp(-al x) from 0 to d, the level then 10 log10 of that fraction, instead of exp(-al d)",
        solver_rel_tol=1e-9,
        instances=({"Lin": 92.0, "al": 14.0, "d": 20.0}, {"Lin": 85.0, "al": 10.0, "d": 30.0}, {"Lin": 98.0, "al": 18.0, "d": 15.0}, {"Lin": 80.0, "al": 22.0, "d": 12.0}))


def s537_sea_pressure_level() -> Structure:
    return Structure(
        "S537", "Pressure level of the sound of a projector at a hydrophone hanging on a cable in deep sea water", "acoustics",
        "point_source_spherical_spreading_with_absorption_in_sea_water_pressure_level_re_one_micropascal_tow_cable_paid_out",
        (_in("P", "power", "W", "acoustic power radiated by the projector", 600.0, (200.0, 1500.0)),
         _in("r", "length", "m", "range of the hydrophone from the projector, equal to the length of the cable paid out when today's session begins", 350.0, (200.0, 1300.0)),
         _in("al", "attenuation_coefficient", "dB/km", "absorption of the sound by the sea water, in decibels of intensity for each kilometre of range", 12.0, (6.0, 25.0)),
         _in("rho", "density", "kg/m^3", "density of the sea water, a stated constant", 1025.0, (1020.0, 1030.0), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of sound in the sea water, a stated constant", 1500.0, (1480.0, 1520.0), provenance="assumed"),
         _in("pr", "pressure", "μPa", "reference pressure of the decibel scale for sound in water, a stated constant", 1.0, (0.9, 1.1), provenance="assumed"),
         _co("Is", "intensity", "W/m^2", "intensity of the sound at the range r with the power spread over the sphere and no absorption", "P/(4*pi*r**2)"),
         _co("I", "intensity", "W/m^2", "intensity of the sound at the hydrophone, with the absorption", "Is*10**(-al*r/10)"),
         _co("p", "pressure", "Pa", "root-mean-square pressure of the sound at the hydrophone", "sqrt(I*rho*c)"),
         _co("L", "level", "dB", "pressure level of the sound at the hydrophone", "20*log(p/pr)/log(10)")),
        "L",
        (Assumption("A-spread", "The projector is a point source radiating equally in all directions in water that is deeper than the range, so that no surface or floor confines the sound and the intensity before absorption is "
                                "the power over the area of the sphere 4 pi r^2; the hydrophone is at the same depth as the projector, on a straight cable, so that the range equals the length of cable paid out.", "modelling", ("P", "r")),
         Assumption("A-absorb", "The sea absorbs the sound uniformly, so that the intensity is reduced by the stated number of decibels for each kilometre of range, a factor 10^(-(al/1000) r/10), with al in decibels for each kilometre of range, so that al/1000 is in decibels for each metre, and r in metres.", "modelling", ("al",)),
         Assumption("A-pressure", "In the far field of the source the rms pressure follows from I = p^2/(rho c), the pressure level is 20 log10(p/pr), and the constants rho, c and pr are the stated ones.", "modelling", ("rho", "c", "pr")),
         Assumption("A-cable", "A further length of the same cable paid out straight along the same line, the hydrophone staying at the same depth, adds its length to the range.", "boundary_condition", ("r",))),
        _spec("A sound projector hangs at a fixed depth from a drifting buoy in the open sea, and a hydrophone hangs at the same depth on a cable run out straight away from it, the cable drum being locked between pay-outs, so "
              "that the hydrophone hangs still when the level is recorded and no further cable is paid out except where this is stated. The projector is small compared with the range and "
              "radiates a steady acoustic power of {P} W equally in all directions. The water is deeper than any range at which the hydrophone hangs in this session, so that the surface and the floor of the sea do not confine the sound, "
              "which spreads out as a sphere, and the intensity before absorption is the acoustic power divided by the area of a sphere of radius equal to the range. The sea water absorbs the sound steadily, reducing its "
              "intensity by {al} dB for each kilometre of range, that is by a thousandth of that number of decibels for each metre of range. When today's session begins {r} m of cable have been paid out, and the cable is straight, so that the range of the hydrophone equals the length of cable "
              "paid out. The root-mean-square pressure of the sound is found from the intensity as the square root of the intensity times the density of the water times the speed of sound in it, where the density "
              "is {rho} kg/m³ and the speed of sound is {c} m/s. The pressure level in decibels is twenty times the common logarithm of that pressure divided by the reference pressure {pr} μPa.",
              "What pressure level does the hydrophone record, counting the whole length of cable as it stands when the level is recorded?",
              "pressure level recorded by the hydrophone", "dB",
              "A separate hydrophone B in another sea records {v} {u}, but it is unrelated to this projector.",
              "A reference hydrophone B records {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m"),
        ("r", 3.0), _solve_sea_level, 6,
        "the intensity spread over the sphere and reduced by the absorption integrated along the range, then the pressure from I = p^2/(rho c) and the level 20 log10(p/pr), instead of the chained closed forms",
        solver_rel_tol=1e-9,
        instances=({"P": 600.0, "r": 350.0, "al": 12.0, "rho": 1025.0, "c": 1500.0, "pr": 1.0}, {"P": 400.0, "r": 300.0, "al": 15.0, "rho": 1025.0, "c": 1500.0, "pr": 1.0},
                   {"P": 900.0, "r": 420.0, "al": 10.0, "rho": 1025.0, "c": 1500.0, "pr": 1.0}, {"P": 500.0, "r": 270.0, "al": 14.0, "rho": 1025.0, "c": 1500.0, "pr": 1.0}))


def s538_reverberation_time() -> Structure:
    return Structure(
        "S538", "Reverberation time of a lecture room with absorber boards hung on its walls", "acoustics",
        "sabine_reverberation_time_room_with_absorber_boards_over_bare_plaster_area_of_boards_increased",
        (_in("V", "volume", "m^3", "volume of the room", 240.0, (150.0, 450.0)),
         _in("S", "area", "m^2", "total area of the interior surfaces of the room, the boards included", 236.0, (180.0, 360.0)),
         _in("St", "area", "m^2", "area of the walls covered by absorber boards when today's session begins", 18.0, (10.0, 30.0)),
         _in("ap", "ratio", "1", "absorption coefficient of the surfaces that are not covered by boards", 0.05, (0.03, 0.08)),
         _in("at", "ratio", "1", "absorption coefficient of the boards", 0.65, (0.5, 0.8)),
         _in("ks", "ratio", "s/m", "constant of Sabine's formula, a stated constant", 0.161, (0.160, 0.162), provenance="assumed"),
         _co("Ap", "area", "m^2", "absorption of the surfaces that are not covered by boards", "ap*(S - St)"),
         _co("At", "area", "m^2", "absorption of the boards", "at*St"),
         _co("A", "area", "m^2", "total absorption of the room", "Ap + At"),
         _co("T", "time", "s", "reverberation time of the room", "ks*V/A")),
        "T",
        (Assumption("A-sabine", "The sound field in the room is diffuse, every surface absorbs in proportion to its area with its own coefficient, the absorption of the air is negligible and the room is not heavily damped (the mean "
                                "absorption coefficient is below 0.2), so that Sabine's formula T = 0.161 V/A holds for the time for the level to fall by sixty decibels, with A the sum of the area of each surface times its coefficient.", "modelling", ("V", "S", "ks")),
         Assumption("A-boards", "A further area of the same boards hung on the walls over bare plaster covers that area of the surfaces not yet covered, and the area of the boards is part of the stated total area of the surfaces, so that it replaces "
                                "plaster of coefficient ap by board of coefficient at.", "boundary_condition", ("St",))),
        _spec("A lecture room has a volume of {V} m³ and a total interior surface area of {S} m², counting every wall, the floor and the ceiling and the boards. Absorber boards hang on the walls over bare plaster, and when "
              "today's session begins they cover {St} m² of the walls. The absorption coefficient of the boards is {at} and that of all the other surfaces, the furnishings included, is {ap}. The sound field in the "
              "room is diffuse, the air absorbs a negligible amount, and the room is not heavily damped, with a mean absorption coefficient below one fifth. The reverberation time, the time for the sound level to fall by "
              "sixty decibels once the source stops, is found from Sabine's formula: the constant {ks} s/m times the volume of the room, divided by the total absorption, which is the sum over the surfaces of the area of each times its absorption coefficient.",
              "What is the reverberation time of the room, counting the whole area of the boards as it stands when the room is measured?",
              "reverberation time of the room", "s",
              "A separate hall B in another town has a reverberation time of {v} {u}, but it is unrelated to this room.",
              "A reference hall B has a reverberation time of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay of the sound.", "m", equivalent="ms"),
        ("St", 1.5), _solve_reverberation, 6,
        "the decay of the energy of a diffuse field, exp(-c A t/(4 V)) with c fixed by Sabine's constant, and the time for a fall to a millionth found by root finding, instead of T = ks V/A",
        solver_rel_tol=1e-9,
        instances=({"V": 240.0, "S": 236.0, "St": 18.0, "ap": 0.05, "at": 0.65, "ks": 0.161}, {"V": 300.0, "S": 280.0, "St": 24.0, "ap": 0.04, "at": 0.70, "ks": 0.161},
                   {"V": 180.0, "S": 200.0, "St": 12.0, "ap": 0.06, "at": 0.60, "ks": 0.161}, {"V": 420.0, "S": 340.0, "St": 30.0, "ap": 0.05, "at": 0.55, "ks": 0.161}))


def s539_two_speakers_in_phase() -> Structure:
    return Structure(
        "S539", "Intensity level at a microphone equidistant from two loudspeakers driven in phase", "acoustics",
        "two_coherent_in_phase_point_sources_equidistant_point_pressures_add_level_perpendicular_bisector_microphone_moved_back",
        (_in("P", "power", "W", "acoustic power of the point source that each loudspeaker is equivalent to", 2.0e-4, (5.0e-5, 5.0e-3)),
         _in("s", "length", "m", "distance between the two loudspeakers", 1.6, (0.6, 3.0)),
         _in("x", "length", "m", "distance of the microphone from the line joining the loudspeakers, along its perpendicular bisector, when today's session begins", 1.0, (0.6, 12.0)),
         _in("rho", "density", "kg/m^3", "density of the air, a stated constant", 1.20, (1.15, 1.25), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of sound in the air, a stated constant", 343.0, (330.0, 350.0), provenance="assumed"),
         _in("p0", "pressure", "μPa", "reference pressure of the decibel scale, a stated constant", 20.0, (19.0, 21.0), provenance="assumed"),
         _co("d", "length", "m", "distance of the microphone from each loudspeaker", "sqrt(x**2 + (s/2)**2)"),
         _co("p1", "pressure", "Pa", "root-mean-square pressure at the microphone of the sound of one loudspeaker alone", "sqrt(rho*c*P/(4*pi*d**2))"),
         _co("p", "pressure", "Pa", "root-mean-square pressure at the microphone of the sound of both loudspeakers", "2*p1"),
         _co("L", "level", "dB", "sound pressure level at the microphone", "20*log(p/p0)/log(10)")),
        "L",
        (Assumption("A-field", "The two loudspeakers are small, in a free field with no reflection and no absorption; the sound that each sends out is that of a point source of the stated acoustic power, unchanged by the presence of the "
                               "other, and the root-mean-square pressure of a point source of power P at a distance d is sqrt(rho c P/(4 pi d^2)).", "modelling", ("P", "rho", "c")),
         Assumption("A-level", "The sound pressure level is 20 log10(p/p0) with the stated reference pressure p0.", "modelling", ("p0",)),
         Assumption("A-phase", "Both are driven by the same sinusoidal signal and send out sound of the same frequency, amplitude and phase; the microphone is on the perpendicular bisector of the line joining them, so that the two distances are "
                               "equal, the two pressures reach it in phase and add: p = 2 p1.", "modelling", ("s", "x")),
         Assumption("A-back", "Moved back along the same perpendicular bisector, away from the line joining the loudspeakers, the microphone adds its displacement to its distance from that line and stays equidistant from the two.", "boundary_condition", ("x",))),
        _spec("Two small loudspeakers stand {s} m apart in a large hall, far from every wall, from the floor and from the ceiling, so that no reflected sound reaches the microphone, and the air absorbs none of the "
              "sound. Both are driven by the same sinusoidal signal, so that they send out sound of the same frequency, the same amplitude and the same phase. The sound that each sends out is that of a point source of "
              "acoustic power {P} W radiating equally in all directions, and it is not changed by the presence of the other loudspeaker. A microphone on a stand, level with the loudspeakers, stands on the "
              "perpendicular bisector of the line joining them, and when today's session begins it is {x} m from that line, so that it is the same distance from each loudspeaker. The root-mean-square pressure of the sound of one "
              "loudspeaker at a distance d is the square root of the density of the air times the speed of sound times the acoustic power, divided by four times π times the square of d, where the density is {rho} kg/m³ and the speed of sound "
              "is {c} m/s. The pressures of the two loudspeakers reach the microphone in phase and add. The sound pressure level in decibels is twenty times the common logarithm of the root-mean-square pressure of both together "
              "divided by the reference pressure {p0} μPa.",
              "What sound pressure level does the microphone read, counting its distance from the line joining the loudspeakers as it stands when the level is read?",
              "sound pressure level read by the microphone", "dB",
              "A separate microphone B in another hall reads {v} {u}, but it is unrelated to these loudspeakers.",
              "A reference microphone B reads {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m"),
        ("x", 2.5), _solve_pair_level, 6,
        "the rms pressure of one loudspeaker from the intensity of a point source and I = p^2/(rho c), the two complex pressures added as phasors, and the level 20 log10(p/p0), instead of 2 p1 in closed form",
        solver_rel_tol=1e-9,
        instances=({"P": 2.0e-4, "s": 1.6, "x": 1.0, "rho": 1.20, "c": 343.0, "p0": 20.0}, {"P": 3.0e-4, "s": 1.2, "x": 1.4, "rho": 1.20, "c": 343.0, "p0": 20.0},
                   {"P": 1.5e-4, "s": 2.0, "x": 1.2, "rho": 1.20, "c": 343.0, "p0": 20.0}, {"P": 2.5e-4, "s": 1.8, "x": 1.6, "rho": 1.20, "c": 343.0, "p0": 20.0}))


def s540_quincke_tube() -> Structure:
    return Structure(
        "S540", "Attenuation of a sound by a Herschel-Quincke tube whose longer branch is lengthened", "acoustics",
        "herschel_quincke_tube_two_branches_with_wall_loss_path_difference_interference_attenuation_longer_branch_lengthened",
        (_in("f", "frequency", "Hz", "frequency of the sound", 300.0, (200.0, 350.0)),
         _in("c", "speed", "m/s", "speed of sound in the air of the pipe, a stated constant", 343.0, (330.0, 350.0), provenance="assumed"),
         _in("g", "wavenumber", "1/m", "loss of amplitude of the wave along a branch, the amplitude falling as the exponential of minus this number times the length", 0.40, (0.2, 0.8)),
         _in("l1", "length", "cm", "length of the shorter branch", 80.0, (60.0, 100.0)),
         _in("l2", "length", "cm", "length of the longer branch when today's session begins", 110.0, (85.0, 145.0)),
         _co("dl", "length", "m", "difference of the lengths of the two branches", "l2 - l1"),
         _co("ph", "angle", "rad", "half of the phase difference of the two waves where the branches rejoin", "pi*f*dl/c"),
         _co("tt", "ratio", "1", "ratio of the intensity leaving to the intensity entering", "(exp(-2*g*l1) + exp(-2*g*l2) + 2*exp(-g*(l1 + l2))*cos(2*ph))/4"),
         _co("att", "level", "dB", "attenuation of the sound, the fall in the intensity level from the inlet to the outlet", "-10*log(tt)/log(10)")),
        "att",
        (Assumption("A-model", "The sound is a plane wave of one frequency in pipes narrow compared with the wavelength; the pipe divides into two branches that carry half of the wave each and rejoin, the junctions reflect nothing, the "
                               "air is at rest, and the wave leaving is the mean of the two waves that have gone through the branches, so that its amplitude is the modulus of (exp(-(g + i k) l1) + exp(-(g + i k) l2))/2 with k = 2 pi f/c.", "modelling", ("f", "c", "l1", "l2")),
         Assumption("A-loss", "The only loss is the wall loss, which lowers the amplitude along a branch as exp(-g l) with the stated g, the same for both branches.", "modelling", ("g",)),
         Assumption("A-branch", "A further length of the same pipe, of the same bore, joined into the longer branch with no step and no leak, adds its length to the longer branch, while the shorter branch is unchanged.", "boundary_condition", ("l2",))),
        _spec("A sound of one frequency, {f} Hz, travels as a plane wave along a pipe that is narrow compared with the wavelength. The pipe divides into two branches that rejoin further on: the shorter branch is {l1} cm "
              "long and, when today's session begins, the longer branch is {l2} cm long, both measured along the pipe. The air is at rest and the speed of sound in it is {c} m/s. Each branch carries half of the wave, "
              "the junctions reflect nothing, and the wall of each branch lowers the amplitude of the wave in it by the factor exponential of minus {g} per metre times the length of the branch, with no other loss. The wave leaving the second "
              "junction is the average of the two waves that have come through the branches, each delayed by the phase of two π times its length divided by the wavelength. The attenuation is ten times the common logarithm "
              "of the intensity entering divided by the intensity leaving.",
              "By how many decibels is the intensity level of the sound leaving the second junction below that of the sound entering the first, counting the longer branch as it stands when the sound passes?",
              "fall in the intensity level from the inlet to the outlet", "dB",
              "A separate silencer B in another pipe attenuates by {v} {u}, but it is unrelated to this tube.",
              "A reference silencer B attenuates by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sound.", "m"),
        ("l2", 1.2), _solve_hq_attenuation, 5,
        "the outlet amplitude as the mean of the two complex path factors exp(-(g + i k) l) and the attenuation -10 log10 of its squared modulus, instead of the closed form with cos(2 ph)",
        solver_rel_tol=1e-9,
        instances=({"f": 300.0, "c": 343.0, "g": 0.40, "l1": 80.0, "l2": 110.0}, {"f": 250.0, "c": 340.0, "g": 0.50, "l1": 90.0, "l2": 125.0},
                   {"f": 350.0, "c": 345.0, "g": 0.30, "l1": 60.0, "l2": 85.0}, {"f": 200.0, "c": 343.0, "g": 0.60, "l1": 100.0, "l2": 140.0}))


ALL = (s531_speaker_level_free_field, s532_open_pipe_resonance, s533_partition_level, s534_belt_doppler, s535_fork_beat_clay, s536_foam_plug_level,
       s537_sea_pressure_level, s538_reverberation_time, s539_two_speakers_in_phase, s540_quincke_tube)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S531": "introductory", "S532": "introductory", "S535": "introductory", "S533": "intermediate", "S534": "intermediate",
    "S536": "intermediate", "S537": "upper-university", "S538": "upper-university", "S539": "upper-university", "S540": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S531": _plan(
        "S531",
        "The intensity is the power over the area of a sphere of the microphone's distance; the level is ten times the common logarithm of the intensity over the reference. Find the intensity, then the level.",
        {"I": ("Intensity at the microphone, I = P/(4 pi r^2)", "The power spreads over the sphere of radius r in a free field."),
         "L": ("Intensity level, L = 10 log10(I/I0)", "The decibel scale compares the intensity with the reference intensity.")},
        "Moving the microphone back lowers the intensity and so the level; each doubling of the distance lowers it by about six decibels."),
    "S532": _plan(
        "S532",
        "The pipe is open at both ends, so half a wavelength fits in the effective length, the length of the pipe plus 0.6 radius at each end. Find the effective length, then the frequency.",
        {"Le": ("Effective length, Le = L + 1.2 a", "The pressure nodes lie 0.6 a beyond each open end."),
         "f": ("Lowest resonance, f = c/(2 Le)", "Half a wavelength fits in the effective length: lambda = 2 Le.")},
        "A longer pipe sounds a lower note."),
    "S533": _plan(
        "S533",
        "The limp board transmits the fraction 1/(1 + x^2) of the intensity, with x = pi f rw d/(rho c); the transmission loss is 10 log10(1 + x^2) and the level behind the board is the incident level minus it. Find x, the loss, then the level.",
        {"x": ("Mass ratio, x = pi f rw d/(rho c)", "The inertia of the board per unit area over the impedance of the air, with the factor from the two sides."),
         "TL": ("Transmission loss, TL = 10 log10(1 + x^2)", "The transmitted fraction of the intensity is 1/(1 + x^2)."),
         "Lout": ("Level behind the board, Lout = Lin - TL", "The transmitted level is the incident level less the transmission loss.")},
        "A thicker board is heavier and transmits less, so the level behind it falls."),
    "S534": _plan(
        "S534",
        "A reflector approaching the probe at the speed v along the line joining them returns the frequency f0 (c + v)/(c - v); the wavelength of each sound is c over its frequency, and the shortening is the wavelength sent minus that of the echo. Find the echo frequency, its wavelength, then the shortening.",
        {"fe": ("Echo frequency, fe = f0 (c + v)/(c - v)", "The bead is first an approaching observer and then an approaching source."),
         "le": ("Wavelength of the echo, le = c/fe", "The echo travels back through the water at the speed c."),
         "dl": ("Shortening, dl = c/f0 - le", "The wavelength sent is c over f0, and the echo is shorter.")},
        "A faster belt gives a larger shift of the frequency and so a larger shortening of the wavelength."),
    "S535": _plan(
        "S535",
        "The loaded fork has the frequency f0 sqrt(me/(me + mc)); the beat frequency is the difference of the two frequencies. Find the frequency of the loaded fork, then the beat.",
        {"f1": ("Loaded fork, f1 = f0 sqrt(me/(me + mc))", "The frequency of a mass on a spring varies as the inverse square root of the mass."),
         "fb": ("Beat frequency, fb = f0 - f1", "The beat is the difference of the two frequencies.")},
        "More clay lowers the loaded fork further and raises the beat."),
    "S536": _plan(
        "S536",
        "The intensity falls as exp(-al x) along the foam, so a plug of length d passes the fraction exp(-al d); the level falls by ten times the common logarithm of its inverse. Find al d, the fraction, then the level.",
        {"xx": ("Optical-depth product, al d", "The exponent of the decay along the plug."),
         "tr": ("Fraction transmitted, exp(-al d)", "The intensity at the far face over that at the entrance."),
         "Lout": ("Level at the far face, Lout = Lin + 10 log10(tr)", "The level changes by ten times the logarithm of the intensity ratio.")},
        "A longer plug absorbs more, so the level at the far face falls."),
    "S537": _plan(
        "S537",
        "The power spreads over a sphere of the range, the absorption lowers the intensity by 10^(-(al/1000) r/10) with al in decibels for each kilometre and r in metres, the pressure is the square root of I rho c and the level is 20 log10(p/pr). Find the spread intensity, the absorbed intensity, the pressure, then the level.",
        {"Is": ("Intensity without absorption, Is = P/(4 pi r^2)", "The power spreads over the sphere of the range."),
         "I": ("Intensity after absorption, I = Is 10^(-(al/1000) r/10)", "The sea removes al decibels for each kilometre, so al/1000 decibels for each metre, and r is in metres."),
         "p": ("Rms pressure, p = sqrt(I rho c)", "In the far field I = p^2/(rho c)."),
         "L": ("Pressure level, L = 20 log10(p/pr)", "The pressure level compares the rms pressure with the reference pressure.")},
        "A longer range lowers the intensity through both the spreading and the absorption."),
    "S538": _plan(
        "S538",
        "Sabine's formula gives the reverberation time as 0.161 V over the total absorption, the sum of the area of each surface times its coefficient. Find the absorption of the plaster, that of the boards, the total, then the time.",
        {"Ap": ("Absorption of the other surfaces, Ap = ap (S - St)", "The surfaces not covered by boards have the coefficient ap."),
         "At": ("Absorption of the boards, At = at St", "The boards have the coefficient at over the area St."),
         "A": ("Total absorption, A = Ap + At", "Absorptions of the surfaces add."),
         "T": ("Reverberation time, T = ks V/A", "Sabine's formula for the time of fall by sixty decibels in a diffuse field.")},
        "More board raises the absorption and shortens the reverberation time."),
    "S539": _plan(
        "S539",
        "The microphone is the same distance from both loudspeakers; the pressure of each is sqrt(rho c P/(4 pi d^2)), and in phase they add; the level is 20 log10(p/p0). Find the distance, the pressure of one, the total, then the level.",
        {"d": ("Distance to each loudspeaker, d = sqrt(x^2 + (s/2)^2)", "The microphone is x from the middle of the line and s/2 along it from each loudspeaker."),
         "p1": ("Pressure of one loudspeaker, p1 = sqrt(rho c P/(4 pi d^2))", "I = P/(4 pi d^2) and p = sqrt(rho c I)."),
         "p": ("Pressure of both, p = 2 p1", "The two pressures are in phase at the equidistant point, so they add."),
         "L": ("Level, L = 20 log10(p/p0)", "The pressure level compares the rms pressure with the reference.")},
        "Moving the microphone back lowers both pressures, and the level falls."),
    "S540": _plan(
        "S540",
        "The two waves arrive with a phase difference k times the difference of the lengths and with amplitudes lowered by the wall loss; the intensity ratio is the squared modulus of their mean. Find the difference, the half phase, the ratio, then the attenuation.",
        {"dl": ("Difference of the branch lengths, dl = l2 - l1", "The longer branch delays its wave."),
         "ph": ("Half the phase difference, ph = pi f dl/c", "k dl/2 with k = 2 pi f/c."),
         "tt": ("Intensity ratio, tt = (exp(-2 g l1) + exp(-2 g l2) + 2 exp(-g (l1 + l2)) cos(2 ph))/4", "The squared modulus of the mean of the two complex amplitudes."),
         "att": ("Attenuation, att = -10 log10(tt)", "The level falls by ten times the common logarithm of the inverse ratio.")},
        "A longer branch moves the phase difference towards a half cycle, where the two waves nearly cancel, and so raises the attenuation."),
}
