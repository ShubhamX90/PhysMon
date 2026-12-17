"""M500 phase 4, batch b23: ten new DECOY-v2 structures S621 to S630 in astrophysics (the peak wavelength of an electrically heated blackbody sphere that stands in for a star, the beat frequency of laser light returned by a retroreflector on a receding carriage, the rise of the reading of a microbalance whose mirror is pushed by a tilted laser beam, the power that a radiometer absorbs from a blackbody sphere on a rail, the steady temperature of a black copper ball warmed by a blackbody sphere as a planet by its star, the ratio of the push of sunlight to the pull of the Sun on a light sail, the turn of a torsion-pendulum vane pushed by a laser beam, the power of the hydrogen line of a catalogued star that reaches the detector of a telescope with a stop, the deflection of a mirror-coated bead pushed by the light of a blackbody sphere, and the angle between the first-order directions of a Doppler-shifted stellar line and the same line from a lamp at rest), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b20.py` to `lib_m250p4_b22.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the temperature by root finding on the power balance; the beat as the difference of the two frequencies; the force as the change of the momentum carried by the beam, written as vectors; the power of the sphere by integrating over its surface;
the temperature of the ball by root finding on its heat balance; the two forces at an arbitrary distance from the Sun; the angle by root finding on the balance of the torques; the distance from the parallax through its tangent and the area of the open ring by integration; the angle of the thread by root finding on the balance of the forces; the two diffraction angles by root finding on the grating equation), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (the blackbody surfaces at one uniform temperature, the isotropic emission, the absent absorption by air, interstellar matter or the atmosphere, the cold black chamber walls, the perfect mirrors, the beams falling wholly on their targets, the neglected conduction, the non-relativistic Doppler formula, the small angles, the evacuated chambers and spectrograph) is stated in the problem text, and every numeral of the text is an input.

Astrophysics is the topic: stellar luminosity (the Stefan-Boltzmann law, Wien's law, the inverse-square spreading, the parallax distance), radiation pressure (on mirrors, on a sail, on a vane, on a bead), the ratio of the push of starlight to the pull of the star that underlies the Eddington limit, the equilibrium temperature of a planet, and the Doppler redshift. Every quantity that an R sentence changes belongs to an object in a laboratory or observatory, or to a planned flight, that can be changed and changed back (a heater power, a carriage speed, the tilt of a beam, the distance of a radiometer or of a ball, the mass of a craft, the position of a beam on a vane, the opening of a stop, the temperature of a lamp sphere, the turn of a grating); nothing happens to a star. The batch avoids the programs of S54 (radiation of a second sphere), S82 (Wien peak of a second spectrum), S247 (mirror pushed along a rail), S282 (luminosity from the peak and the radius), S473, S479, S480 (radiating plates, balls and lines), S492, S497, S500 (cavity radiation) and S560 (Doppler width of a lamp line).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S621, S622, S623 introductory (two relations); S624, S625, S626 intermediate (three relations); S627, S628, S629, S630 upper-university (four relations each).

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
    length, mass, time = dm.UNITS["m"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim
    temp = dm.UNITS["K"].dim
    power = mass * length ** 2 / time ** 3
    rad = dm.UNITS["rad"].dim
    extra = (("W/(m^2*K^4)", power / (length ** 2 * temp ** 4), 1.0),
             ("THz", time ** -1, 1e12),
             ("mm*K", length * temp, 1e-3),
             ("μg", mass, 1e-9),
             ("mg", mass, 1e-6),
             ("mm/s", length / time, 1e-3),
             ("μrad", rad, 1e-6),
             ("mrad", rad, 1e-3),
             ("arcsec", rad, math.pi / 648000.0),
             ("mas", rad, math.pi / 648000.0 * 1e-3),
             ("fW", power, 1e-15),
             ("AU", length, 1.496e11),
             ("g*cm^2", mass * length ** 2, 1e-7),
             ("1/mm", length ** -1, 1e3),
             ("N*m^2", mass * length ** 3 / time ** 2, 1.0),
             ("N*m^2/kg^2", length ** 3 / (mass * time ** 2), 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _sigma():
    return _in("sigma", "stefan_boltzmann_constant", "W/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 5.670e-8, (5.6e-8, 5.7e-8), provenance="assumed")


def _c(unit: str = "m/s", value: float = 2.998e8, domain: tuple[float, float] = (2.99e8, 3.0e8)):
    return _in("c", "speed", unit, "speed of light, a stated constant", value, domain, provenance="assumed")


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_heated_sphere_peak(sigma, b, a, p):
    # The steady temperature by bracketing the balance of the heater power and the radiated power; the peak wavelength from Wien's law.
    t = brentq(lambda x: 4.0 * math.pi * a * a * sigma * x ** 4 - p, 1.0, 1e5, xtol=1e-12, rtol=1e-15)
    return float(b / t)


def _solve_doppler_beat(c, f, v):
    # The frequency of the light returned by the receding reflector, f (c - v)/(c + v); the beat is its difference from the laser
    # frequency, taken in exact rational arithmetic to avoid the loss of digits between two nearly equal frequencies.
    from fractions import Fraction

    f = Fraction(f)
    returned = f * (Fraction(c) - Fraction(v)) / (Fraction(c) + Fraction(v))
    return float(f - returned)


def _solve_tilted_beam_balance(c, g, p, th):
    # The force on the mirror as the momentum per second carried in minus the momentum per second carried out, written as vectors in the
    # vertical plane of the beam; the reading is its vertical part over g.
    k_in = (math.sin(th), -math.cos(th))
    k_out = (math.sin(th), math.cos(th))
    force = tuple(p / c * (i - o) for i, o in zip(k_in, k_out, strict=True))
    return float(abs(force[1]) / g)


def _solve_radiometer(sigma, a, t, area, d):
    # The power of the sphere by integrating its exitance over the surface in polar strips; the intensity at the disc from its spread over a
    # sphere of radius d; the absorbed power.
    lum, _ = quad(lambda th: sigma * t ** 4 * 2.0 * math.pi * a * a * math.sin(th), 0.0, math.pi, epsabs=0.0, epsrel=1e-13)
    return float(lum / (4.0 * math.pi * d * d) * area)


def _solve_planet_ball(sigma, a, ts, d):
    # The steady temperature of a ball of an arbitrary radius by bracketing the balance of the power it absorbs over its cross-section and the
    # power it radiates from its whole surface.
    s = 1.0e-3
    absorbed = 4.0 * math.pi * a * a * sigma * ts ** 4 / (4.0 * math.pi * d * d) * math.pi * s * s
    return float(brentq(lambda x: 4.0 * math.pi * s * s * sigma * x ** 4 - absorbed, 1e-3, 1e5, xtol=1e-12, rtol=1e-15))


def _solve_sail_ratio(g, mass_sun, lum, c, area, m):
    # The push of the reflected sunlight and the pull of the Sun, both evaluated at an arbitrary distance; their ratio.
    r = 1.2e11
    push = 2.0 * lum / (4.0 * math.pi * r * r) / c * area
    pull = g * mass_sun * m / (r * r)
    return float(push / pull)


def _solve_vane(c, inertia, period, p, b):
    # The twist constant from the free period; the torque of the reflected beam; the angle by bracketing the balance of the two torques.
    kappa = inertia * (2.0 * math.pi / period) ** 2
    torque = (p / c - (-p / c)) * b
    return float(brentq(lambda x: kappa * x - torque, 0.0, 10.0, xtol=1e-16, rtol=1e-15))


def _solve_line_power(au, p, lum, tau, ds, d):
    # The distance from the parallax through its tangent; the intensity at the telescope; the area of the open ring by integrating over its
    # radius; the power passed by the filter.
    dist = au / math.tan(p)
    intensity = lum / (4.0 * math.pi * dist * dist)
    ring, _ = quad(lambda r: 2.0 * math.pi * r, ds / 2.0, d / 2.0, epsabs=0.0, epsrel=1e-13)
    return float(tau * intensity * ring)


def _solve_bead(sigma, c, g, a, s, m, d, ts):
    # The push of the light on the bead from the net flux of the sphere at the bead; the angle of the thread by bracketing the balance of the
    # turning moments of the push and the weight about the point of suspension.
    flux = sigma * ts ** 4 * (a / d) ** 2
    push = flux * math.pi * s * s / c
    return float(brentq(lambda x: push * math.cos(x) - m * g * math.sin(x), 0.0, 1.0, xtol=1e-18, rtol=1e-15))


def _solve_grating(c, lam, v, n, al):
    # The arriving wavelength from the first-order Doppler formula; each diffraction angle by bracketing the grating equation; the difference.
    shifted = lam * (1.0 + v / c)

    def beta(wavelength):
        return brentq(lambda x: math.sin(al) + math.sin(x) - n * wavelength, -math.pi / 2.0, math.pi / 2.0, xtol=1e-15, rtol=1e-15)

    return float(beta(shifted) - beta(lam))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s621_peak_wavelength_of_an_electrically_heated_blackbody_sphere() -> Structure:
    return Structure(
        "S621", "Peak wavelength of the spectrum of a small electrically heated blackbody sphere that stands in for a star in a cold evacuated chamber", "astrophysics",
        "heater_power_radiated_by_blackbody_sphere_steady_temperature_wien_peak_heater_turned_up",
        (_sigma(),
         _in("b", "length_temperature", "mm*K", "Wien displacement constant, a stated constant", 2.898, (2.89, 2.91), provenance="assumed"),
         _in("a", "length", "mm", "radius of the sphere", 5.0, (3.0, 8.0)),
         _in("P", "power", "W", "heater power supplied to the sphere when today's session begins", 80.0, (40.0, 160.0)),
         _co("T", "temperature", "K", "steady temperature of the surface of the sphere", "(P/(4*pi*a**2*sigma))**(1/4)"),
         _co("lam", "length", "μm", "wavelength at which the spectrum of the sphere peaks", "b/T")),
        "lam",
        (Assumption("A-blackbody", "The surface radiates as a blackbody at one uniform temperature, sigma T^4 per unit area, with the stated sigma; its spectrum peaks at b/T (Wien's law).", "modelling", ("sigma", "b")),
         Assumption("A-steady", "In the steady state all the heater power leaves the surface as radiation: the wires conduct negligible heat and the cooled black walls send back negligible radiation.", "boundary_condition", ("a", "P"))),
        _spec("In a laboratory model of a star, a small solid sphere of radius a = {a} mm hangs on fine wires at the centre of an evacuated chamber, and an electric heater inside it is fed by a controller. "
              "The surface of the sphere radiates as a blackbody at one uniform temperature, the same over the whole surface; the sphere loses heat by radiation alone, the heat that the wires conduct away being negligible, and the black walls of the chamber are cooled so far that the radiation they send to the sphere is negligible. "
              "The spectrum is read once the temperature of the sphere has become steady, when all the heater power leaves the surface as radiation, σ T⁴ per unit area with σ = {sigma} W/(m²·K⁴); the wavelength at which the spectrum then peaks follows Wien's displacement law, λ = b / T, with b = {b} mm·K. "
              "A millimetre is a thousandth of a metre. When today's session begins, the controller supplies a heater power P = {P} W to the sphere, and the reading of the spectrum has not started.",
              "At what wavelength does the spectrum of the sphere peak, counting the heater power as it stands while the reading lasts?",
              "wavelength at which the spectrum of the sphere peaks", "μm",
              "A separate sphere B in another chamber peaks at {v} {u}, but it is unrelated to this sphere.",
              "A reference sphere B peaks at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="nm",
              formats={"sigma": ".4g", "b": ".4g", "a": ".3g", "P": ".3g"}),
        ("P", 1.3), _solve_heated_sphere_peak, 4,
        "the steady temperature found by bracketing the balance of the heater power and the radiated power, instead of the closed fourth root",
        solver_rel_tol=1e-9,
        instances=({"sigma": 5.670e-8, "b": 2.898, "a": 5.0, "P": 80.0},
                   {"sigma": 5.670e-8, "b": 2.898, "a": 4.0, "P": 65.0},
                   {"sigma": 5.670e-8, "b": 2.898, "a": 6.0, "P": 110.0},
                   {"sigma": 5.670e-8, "b": 2.898, "a": 5.0, "P": 95.0}))


def s622_beat_frequency_of_laser_light_returned_by_a_receding_retroreflector() -> Structure:
    return Structure(
        "S622", "Beat frequency between laser light and the light returned by a retroreflector on a carriage that recedes like a star", "astrophysics",
        "doppler_of_receding_mirror_returned_frequency_f_c_minus_v_over_c_plus_v_beat_as_difference_from_laser_frequency_carriage_sped_up",
        (_c(),
         _in("f", "frequency", "THz", "frequency of the laser light", 473.6, (400.0, 600.0)),
         _in("v", "speed", "mm/s", "speed of the carriage away from the laser when today's session begins", 120.0, (60.0, 250.0)),
         _co("fr", "frequency", "THz", "frequency of the light returned to the photodiode", "f*(c - v)/(c + v)"),
         _co("fb", "frequency", "kHz", "beat frequency between the laser light and the returned light", "f - fr")),
        "fb",
        (Assumption("A-doppler", "The returned light has the frequency f (c - v)/(c + v), the Doppler formula for a reflector receding at v; the air is treated as vacuum.", "modelling", ("c", "v")),
         Assumption("A-beam", "The carriage runs straight away from the laser along the beam at a steady speed, and the retroreflector sends the light straight back.", "boundary_condition", ("f",))),
        _spec("In a teaching laboratory, a retroreflector on a motorised carriage stands in for a star that moves away from the observer. A laser of frequency f = {f} THz, a terahertz being a million million hertz, sends its beam along a straight track; the carriage runs along the track straight away from the laser at a steady speed v, driven by its motor controller, and the retroreflector sends the light straight back along the beam. "
              "Part of the returning light is mixed with light taken straight from the laser on a fast photodiode, which records the beat frequency, the difference between the frequencies of the two beams. "
              "The air along the track is treated as vacuum, the light travelling at c = {c} m/s, and, by the Doppler formula for a reflector that recedes at the speed v, the returning light has the frequency f (c − v) / (c + v), where f is the frequency of the laser. "
              "A millimetre is a thousandth of a metre. When today's session begins, the motor controller is set to drive the carriage at v = {v} mm/s, and the recording of the beat has not started.",
              "What beat frequency does the photodiode record, counting the speed of the carriage as it stands while the recording lasts?",
              "beat frequency recorded by the photodiode", "kHz",
              "A separate photodiode B on another bench records {v} {u}, but it is unrelated to this photodiode.",
              "A reference photodiode B records {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the recording.", "W", equivalent="MHz",
              formats={"c": ".4g", "f": ".4g", "v": ".3g"}),
        ("v", 1.3), _solve_doppler_beat, 3,
        "the returned frequency formed in exact rational arithmetic and subtracted from the laser frequency, instead of the floating-point graph relations (the graph's subtraction of two nearly equal frequencies keeps about seven significant digits)",
        solver_rel_tol=2e-6,
        instances=({"c": 2.998e8, "f": 473.6, "v": 120.0},
                   {"c": 2.998e8, "f": 563.5, "v": 90.0},
                   {"c": 2.998e8, "f": 473.6, "v": 150.0},
                   {"c": 2.998e8, "f": 504.6, "v": 105.0}))


def s623_balance_reading_from_a_tilted_laser_beam_on_a_mirror() -> Structure:
    return Structure(
        "S623", "Rise of the reading of a microbalance whose horizontal mirror is pushed by a laser beam coming down at a tilt", "astrophysics",
        "radiation_force_of_reflected_beam_twice_power_cos_tilt_over_c_balance_reading_over_g_beam_tilted_further",
        (_c(),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration that the balance uses to show a force as a mass, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("P", "power", "W", "power of the laser beam where it reaches the mirror", 5.0, (2.0, 10.0)),
         _in("th", "angle", "deg", "tilt of the beam from the vertical when today's session begins", 30.0, (10.0, 55.0)),
         _co("F", "force", "mN", "downward force of the light on the mirror", "2*P*cos(th)/c"),
         _co("dm", "mass", "μg", "rise of the reading of the balance", "F/g")),
        "dm",
        (Assumption("A-mirror", "The mirror is flat and horizontal, reflects all the light and absorbs none; the beam falls wholly on it; light of power P carries momentum P/c per second.", "modelling", ("c", "P")),
         Assumption("A-balance", "The balance is in vacuum and shows the vertical force on its pan as a mass, the force over g; the reflected beam leaves without striking the balance.", "boundary_condition", ("g", "th"))),
        _spec("In a laboratory model of the push of starlight, a flat mirror lies horizontally on the pan of a sensitive microbalance inside an evacuated chamber. A laser beam of power P = {P} W, measured where it reaches the mirror, comes down onto the centre of the mirror at an angle θ from the vertical and falls wholly on it; the mirror reflects all the light and absorbs none, and the reflected beam leaves the chamber through a window without striking the balance or anything on it. "
              "Light of power P carries momentum P/c per second along the beam, with c = {c} m/s; the reflection reverses the vertical part of that momentum and leaves the horizontal part unchanged. "
              "The balance shows the extra downward force on its pan as a mass, the force divided by g = {g} m/s². When today's session begins, the beam comes down at θ = {th} degrees from the vertical, and the weighing has not started.",
              "By how much does the light raise the reading of the balance, counting the tilt of the beam as it stands while the weighing lasts?",
              "rise of the reading of the balance", "μg",
              "A separate balance B in another chamber rises by {v} {u}, but it is unrelated to this balance.",
              "A reference balance B rises by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the weighing.", "W", equivalent="mg",
              formats={"c": ".4g", "g": ".3g", "P": ".3g", "th": ".3g"}),
        ("th", 1.3), _solve_tilted_beam_balance, 4,
        "the force as the momentum per second carried in minus that carried out, written as vectors, instead of the closed 2 P cos(theta)/c",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "g": 9.81, "P": 5.0, "th": 30.0},
                   {"c": 2.998e8, "g": 9.81, "P": 4.0, "th": 35.0},
                   {"c": 2.998e8, "g": 9.81, "P": 6.5, "th": 25.0},
                   {"c": 2.998e8, "g": 9.81, "P": 3.0, "th": 40.0}))


def s624_power_absorbed_by_a_radiometer_from_a_blackbody_sphere() -> Structure:
    return Structure(
        "S624", "Power absorbed by the disc of a radiometer on a rail from a small blackbody sphere that stands in for a star", "astrophysics",
        "luminosity_of_blackbody_sphere_inverse_square_intensity_power_on_small_black_disc_radiometer_slid_back",
        (_sigma(),
         _in("a", "length", "mm", "radius of the sphere", 5.0, (3.0, 8.0)),
         _in("T", "temperature", "K", "temperature of the surface of the sphere", 2000.0, (1500.0, 2500.0)),
         _in("A", "area", "cm^2", "area of the sensing disc of the radiometer", 1.00, (0.5, 2.0)),
         _in("d", "length", "cm", "distance of the disc from the centre of the sphere when today's session begins", 80.0, (40.0, 160.0)),
         _co("L", "power", "W", "power radiated by the sphere", "4*pi*a**2*sigma*T**4"),
         _co("I", "intensity", "W/m^2", "intensity of the radiation at the disc", "L/(4*pi*d**2)"),
         _co("Pd", "power", "mW", "power absorbed by the disc", "I*A")),
        "Pd",
        (Assumption("A-sphere", "The sphere radiates as a blackbody at one uniform temperature, equally in every direction, sigma T^4 per unit area.", "modelling", ("sigma", "a", "T")),
         Assumption("A-disc", "The disc is small, faces the sphere squarely and absorbs all the radiation; the air absorbs none; the radiation of the room and every reflection are neglected.", "boundary_condition", ("A", "d"))),
        _spec("In a laboratory model of starlight reaching a telescope, a small sphere of radius a = {a} mm, heated electrically, stands in for a star; its surface radiates as a blackbody at the uniform temperature T = {T} K, held there by its controller, equally in every direction, σ T⁴ per unit area with σ = {sigma} W/(m²·K⁴). "
              "A radiometer on a horizontal rail faces the sphere; its sensing disc, of area A = {A} cm², is small beside its distance from the sphere, faces the centre of the sphere squarely and absorbs all the radiation that reaches it, and the radiometer records the power absorbed by the disc. "
              "The air absorbs none of the radiation, the radiation of the room and every reflection are neglected, and at the distance r from the centre of the sphere the power it radiates is spread evenly over a sphere of area four π r². "
              "A millimetre is a thousandth of a metre, a centimetre a hundredth of a metre and a square centimetre a ten-thousandth of a square metre. When today's session begins, the disc is d = {d} cm from the centre of the sphere, and the recording has not started.",
              "What power does the disc of the radiometer absorb, counting the distance of the disc as it stands while the recording lasts?",
              "power absorbed by the disc of the radiometer", "mW",
              "A separate radiometer B on another bench absorbs {v} {u}, but it is unrelated to this radiometer.",
              "A reference radiometer B absorbs {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the recording.", "W", equivalent="W",
              formats={"sigma": ".4g", "a": ".3g", "T": ".4g", "A": ".3g", "d": ".3g"}),
        ("d", 1.3), _solve_radiometer, 5,
        "the power of the sphere by integrating its exitance over the surface in polar strips, instead of the closed 4 pi a^2 sigma T^4",
        solver_rel_tol=1e-9,
        instances=({"sigma": 5.670e-8, "a": 5.0, "T": 2000.0, "A": 1.00, "d": 80.0},
                   {"sigma": 5.670e-8, "a": 4.0, "T": 2200.0, "A": 1.20, "d": 70.0},
                   {"sigma": 5.670e-8, "a": 6.0, "T": 1800.0, "A": 0.80, "d": 90.0},
                   {"sigma": 5.670e-8, "a": 5.0, "T": 1900.0, "A": 1.50, "d": 100.0}))


def s625_steady_temperature_of_a_black_ball_warmed_like_a_planet() -> Structure:
    return Structure(
        "S625", "Steady temperature of a small black copper ball warmed by a blackbody sphere in a cold evacuated chamber, as a planet by its star", "astrophysics",
        "luminosity_of_blackbody_sphere_inverse_square_absorbed_on_cross_section_radiated_from_whole_surface_equilibrium_temperature_ball_moved_back",
        (_sigma(),
         _in("a", "length", "cm", "radius of the hot sphere", 1.00, (0.5, 2.0)),
         _in("Ts", "temperature", "K", "temperature of the surface of the hot sphere", 1600.0, (1200.0, 2200.0)),
         _in("d", "length", "cm", "distance of the ball from the centre of the hot sphere when today's session begins", 40.0, (20.0, 80.0)),
         _co("L", "power", "W", "power radiated by the hot sphere", "4*pi*a**2*sigma*Ts**4"),
         _co("I", "intensity", "W/m^2", "intensity of the radiation at the ball", "L/(4*pi*d**2)"),
         _co("T", "temperature", "K", "steady temperature of the ball", "(I/(4*sigma))**(1/4)")),
        "T",
        (Assumption("A-sphere", "The hot sphere radiates as a blackbody at one uniform temperature, equally in every direction; the ball and the sphere are small beside the distance, so the radiation arrives as a parallel beam of intensity L/(4 pi d^2).", "modelling", ("sigma", "a", "Ts")),
         Assumption("A-ball", "The ball absorbs all the radiation on its cross-section and radiates as a blackbody from its whole surface at one temperature; the thread conducts no heat; the cold black walls send negligible radiation.", "boundary_condition", ("d",))),
        _spec("In a laboratory model of a planet warmed by its star, a small sphere of radius a = {a} cm stands in for the star: its surface radiates as a blackbody at the uniform temperature Tₛ = {Ts} K, held there by its controller, equally in every direction, σ T⁴ per unit area with σ = {sigma} W/(m²·K⁴). "
              "In the same evacuated chamber a small copper ball, painted black, hangs on a fine thread from a slider on a horizontal rail, level with the centre of the sphere; the ball absorbs all the radiation that falls on it, radiates as a blackbody from its whole surface, and conducts heat so well that its whole surface has one temperature. "
              "The thread conducts negligible heat, the black walls of the chamber are cooled so far that their own radiation is negligible, and the ball and the sphere are both small beside the distance between them, so the radiation reaches the ball as a parallel beam whose intensity is the power radiated by the sphere spread over four π times the square of the distance between their centres. "
              "The temperature of the ball is read once it has become steady. A centimetre is a hundredth of a metre. When today's session begins, the ball hangs d = {d} cm from the centre of the sphere, and the reading has not started.",
              "What steady temperature does the ball reach, counting the distance of the ball as it stands while the reading lasts?",
              "steady temperature of the ball", "K",
              "A separate ball B in another chamber reaches {v} {u}, but it is unrelated to this ball.",
              "A reference ball B reaches {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W",
              formats={"sigma": ".4g", "a": ".3g", "Ts": ".4g", "d": ".3g"}),
        ("d", 1.3), _solve_planet_ball, 4,
        "the temperature of a ball of an arbitrary radius found by bracketing the balance of the absorbed and the radiated power, instead of the closed fourth root",
        solver_rel_tol=1e-9,
        instances=({"sigma": 5.670e-8, "a": 1.00, "Ts": 1600.0, "d": 40.0},
                   {"sigma": 5.670e-8, "a": 1.20, "Ts": 1500.0, "d": 35.0},
                   {"sigma": 5.670e-8, "a": 0.80, "Ts": 1900.0, "d": 45.0},
                   {"sigma": 5.670e-8, "a": 1.00, "Ts": 1700.0, "d": 30.0}))


def s626_ratio_of_the_push_of_sunlight_to_the_pull_of_the_sun_on_a_sail() -> Structure:
    return Structure(
        "S626", "Ratio of the push of sunlight on a flat reflecting sail to the pull of the Sun on the whole craft, as for the Eddington limit", "astrophysics",
        "radiation_push_on_reflecting_sail_and_solar_pull_both_inverse_square_ratio_independent_of_distance_craft_mass_increased",
        (_in("G", "gravitational_constant", "N*m^2/kg^2", "gravitational constant, a stated constant", 6.674e-11, (6.6e-11, 6.8e-11), provenance="assumed"),
         _in("M", "mass", "kg", "mass of the Sun", 1.989e30, (1.98e30, 2.0e30), provenance="assumed"),
         _in("L", "power", "W", "power radiated by the Sun", 3.828e26, (3.8e26, 3.85e26), provenance="assumed"),
         _c(),
         _in("A", "area", "m^2", "area of the sail", 32.0, (20.0, 50.0)),
         _in("m", "mass", "g", "mass of the whole craft when today's session begins", 150.0, (80.0, 300.0)),
         _co("kr", "force_times_area", "N*m^2", "push of the sunlight on the sail times the square of the distance from the Sun", "2*L*A/(4*pi*c)"),
         _co("kp", "force_times_area", "N*m^2", "pull of the Sun on the craft times the square of the distance from the Sun", "G*M*m"),
         _co("beta", "ratio", "1", "ratio of the push of the sunlight to the pull of the Sun", "kr/kp")),
        "beta",
        (Assumption("A-sun", "The Sun is a point source at its centre that radiates the stated power equally in every direction and pulls as a point mass; every other body is neglected; the sail is far from the Sun beside its radius.", "modelling", ("G", "M", "L")),
         Assumption("A-sail", "The sail is flat, held square on to the sunlight and reflects all of it straight back, so the push is 2 I A/c; the pull acts on the whole craft.", "boundary_condition", ("c", "A", "m"))),
        _spec("A light sail for a test flight about the Sun stands in a clean room. The craft is a flat sail of area A = {A} m², stretched on a light frame that carries its electronics; in flight the sail is to be held square on to the sunlight, and its surface reflects straight back all the light that falls on it and absorbs none. "
              "The Sun is taken as a point source at its centre that radiates the power L = {L} W equally in every direction, so the intensity at the distance r from its centre is L divided by four π r²; light of intensity I carries momentum I/c per unit area per second, with c = {c} m/s, and reflection straight back doubles the push. "
              "The Sun, of mass M = {M} kg, pulls the craft as a point mass at its centre, with G = {G} N m²/kg²; the pull of every planet and of every other body is neglected, and the craft flies far from the Sun beside the Sun's radius. "
              "When today's session begins, the whole craft, sail, frame and electronics together, has a mass m = {m} g, a gram being a thousandth of a kilogram, and it has not been launched.",
              "What is the ratio of the push of the sunlight on the sail to the pull of the Sun on the craft, counting the mass of the craft as it stands while the flight lasts?",
              "ratio of the push of the sunlight to the pull of the Sun", "1",
              "A separate sail B on another craft has a ratio of {v}, but it is unrelated to this craft.",
              "A reference sail B has a ratio of {v}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight.", "W",
              formats={"G": ".4g", "M": ".4g", "L": ".4g", "c": ".4g", "A": ".3g", "m": ".3g"}),
        ("m", 1.3), _solve_sail_ratio, 6,
        "the push and the pull evaluated as forces at an arbitrary distance from the Sun and divided, instead of the closed ratio of the two coefficients",
        solver_rel_tol=1e-9,
        instances=({"G": 6.674e-11, "M": 1.989e30, "L": 3.828e26, "c": 2.998e8, "A": 32.0, "m": 150.0},
                   {"G": 6.674e-11, "M": 1.989e30, "L": 3.828e26, "c": 2.998e8, "A": 25.0, "m": 120.0},
                   {"G": 6.674e-11, "M": 1.989e30, "L": 3.828e26, "c": 2.998e8, "A": 40.0, "m": 210.0},
                   {"G": 6.674e-11, "M": 1.989e30, "L": 3.828e26, "c": 2.998e8, "A": 36.0, "m": 180.0}))


def s627_turn_of_a_torsion_pendulum_vane_pushed_by_a_laser() -> Structure:
    return Structure(
        "S627", "Turn of a mirror vane on a torsion pendulum pushed by a laser beam, with the twist constant from the free period, as a laboratory light sail", "astrophysics",
        "reflected_beam_force_two_p_over_c_torque_at_lever_arm_twist_constant_from_free_period_static_turn_beam_moved_out",
        (_c(),
         _in("I", "moment_of_inertia", "g*cm^2", "moment of inertia of the hanging part about the fibre", 40.0, (20.0, 80.0)),
         _in("T", "time", "s", "period of the free small swings", 120.0, (60.0, 240.0)),
         _in("P", "power", "mW", "power of the laser beam", 800.0, (400.0, 1500.0)),
         _in("b", "length", "mm", "distance of the beam from the fibre when today's session begins", 25.0, (10.0, 50.0)),
         _co("F", "force", "mN", "force of the reflected beam on the vane", "2*P/c"),
         _co("tau", "torque", "N*m", "torque of that force about the fibre", "F*b"),
         _co("kap", "torque", "N*m", "twist constant of the fibre, per radian", "4*pi**2*I/T**2"),
         _co("th", "angle", "mrad", "angle through which the vane turns", "tau/kap")),
        "th",
        (Assumption("A-vane", "The vane is a flat mirror that reflects all the light and absorbs none; the beam strikes it square on, falls wholly on it and goes straight back, so the force is 2 P/c; the chamber is evacuated.", "modelling", ("c", "P")),
         Assumption("A-fibre", "The fibre's torque is proportional to its twist, with the constant 4 pi^2 I/T^2 from the free small swings; the turn is small, so the beam still meets the vane square on at the same distance b.", "boundary_condition", ("I", "T", "b"))),
        _spec("In a laboratory model of a light sail, a small flat vane hangs from a fine vertical fibre inside an evacuated chamber and forms a torsion pendulum; the vane is a mirror that reflects all the light falling on it and absorbs none. "
              "The moment of inertia of the whole hanging part about the fibre is I = {I} g·cm², a gram square centimetre being a ten-millionth of a kilogram square metre, and its free small swings, with no light on the vane, have the period T = {T} s, so the twist constant of the fibre, the torque per radian of twist, is four π² I / T². "
              "A horizontal laser beam of power P = {P} mW, a milliwatt being a thousandth of a watt, strikes the vane square on at the perpendicular distance b from the fibre, falls wholly on the vane and is reflected straight back without striking any other part of the pendulum; light of power P carries momentum P/c per second, with c = {c} m/s. "
              "The vane turns through a small angle and comes to rest, the turn being so small that the beam still meets it square on at the same distance from the fibre. A millimetre is a thousandth of a metre. When today's session begins, the beam meets the vane b = {b} mm from the fibre, and the reading of the angle has not started.",
              "Through what angle does the light turn the vane, counting the distance of the beam from the fibre as it stands while the reading lasts?",
              "angle through which the vane turns", "mrad",
              "A separate vane B in another chamber turns by {v} {u}, but it is unrelated to this vane.",
              "A reference vane B turns by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="rad",
              formats={"c": ".4g", "I": ".3g", "T": ".3g", "P": ".3g", "b": ".3g"}),
        ("b", 1.3), _solve_vane, 5,
        "the twist constant from the free period and the angle by bracketing the balance of the two torques, with the force as the change of the momentum carried by the beam, instead of the closed 2 P b T^2/(4 pi^2 I c)",
        solver_rel_tol=1e-9,
        instances=({"c": 2.998e8, "I": 40.0, "T": 120.0, "P": 800.0, "b": 25.0},
                   {"c": 2.998e8, "I": 30.0, "T": 100.0, "P": 600.0, "b": 20.0},
                   {"c": 2.998e8, "I": 50.0, "T": 150.0, "P": 800.0, "b": 30.0},
                   {"c": 2.998e8, "I": 45.0, "T": 110.0, "P": 700.0, "b": 18.0}))


def s628_power_of_a_stellar_line_reaching_the_detector_of_a_stopped_telescope() -> Structure:
    return Structure(
        "S628", "Power of the hydrogen line of a catalogued star that reaches the detector of a reflecting telescope with an adjustable stop and a central obstruction", "astrophysics",
        "distance_from_parallax_inverse_square_line_intensity_annular_collecting_area_filter_fraction_stop_opened",
        (_in("au", "length", "m", "astronomical unit, a stated constant", 1.496e11, (1.49e11, 1.50e11), provenance="assumed"),
         _in("p", "angle", "mas", "parallax of the star", 6.25, (3.0, 12.0)),
         _in("L", "power", "W", "power that the star emits in the line", 2.0e26, (1.0e26, 4.0e26)),
         _in("tau", "ratio", "1", "fraction of the line that the filter passes", 0.80, (0.5, 0.95)),
         _in("Ds", "length", "cm", "diameter of the central disc blocked by the secondary mirror", 12.0, (8.0, 16.0)),
         _in("D", "length", "cm", "diameter of the opening of the stop when today's session begins", 40.0, (30.0, 70.0)),
         _co("d", "length", "m", "distance of the star", "au/p"),
         _co("I", "intensity", "W/m^2", "intensity of the line at the telescope", "L/(4*pi*d**2)"),
         _co("Ar", "area", "m^2", "open area of the ring between the stop and the central obstruction", "pi*(D**2 - Ds**2)/4"),
         _co("Pd", "power", "fW", "power of the line that reaches the detector", "tau*I*Ar")),
        "Pd",
        (Assumption("A-star", "The distance is one astronomical unit over the parallax in radians (small angle); the star emits the line equally in every direction; interstellar matter and the air absorb none of it.", "modelling", ("au", "p", "L")),
         Assumption("A-telescope", "The stop sets the beam, the mirror takes all the light passing it, the secondary blocks a central disc, the mirrors reflect all light, the filter passes the fraction tau of the line, which arrives well inside its passband.", "boundary_condition", ("tau", "Ds", "D"))),
        _spec("An observer plans to measure, with a reflecting telescope, the power that reaches its detector in the hydrogen emission line of a catalogued star. The catalogue gives the star's parallax as p = {p} mas; a milliarcsecond is a thousandth of a second of arc, a second of arc a sixtieth of a minute of arc and a minute of arc a sixtieth of a degree, and the distance of the star is one astronomical unit, {au} m, divided by the parallax in radians. "
              "The star emits the power L = {L} W in the line, equally in every direction, and no interstellar matter and no air absorbs any of it. An adjustable circular stop, centred on the tube in front of the primary mirror, sets the beam: the mirror is wide enough to take all the light that passes the stop, and the secondary mirror with its holder blocks a central disc of diameter {Ds} cm, centred on the stop. "
              "The mirrors reflect all the light that reaches them, and a filter in front of the detector passes the fraction τ = {tau} of the line, which, at the wavelength at which it arrives, lies well inside the passband of the filter. A centimetre is a hundredth of a metre. When today's session begins, the stop is open to a diameter D = {D} cm, and the observation has not started.",
              "What power of the line reaches the detector, counting the opening of the stop as it stands while the observation lasts?",
              "power of the line that reaches the detector", "fW",
              "A separate telescope B at another site collects {v} {u}, but it is unrelated to this telescope.",
              "A reference telescope B collects {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the observation.", "W", equivalent="W",
              formats={"au": ".4g", "p": ".3g", "L": ".3g", "tau": ".2g", "Ds": ".3g", "D": ".3g"}),
        ("D", 1.3), _solve_line_power, 6,
        "the distance through the tangent of the parallax and the open area by integrating over the radius of the ring, instead of the closed small-angle distance and pi (D^2 - Ds^2)/4",
        solver_rel_tol=1e-9,
        instances=({"au": 1.496e11, "p": 6.25, "L": 2.0e26, "tau": 0.80, "Ds": 12.0, "D": 40.0},
                   {"au": 1.496e11, "p": 5.0, "L": 3.0e26, "tau": 0.75, "Ds": 10.0, "D": 35.0},
                   {"au": 1.496e11, "p": 8.0, "L": 1.5e26, "tau": 0.85, "Ds": 14.0, "D": 45.0},
                   {"au": 1.496e11, "p": 4.5, "L": 2.5e26, "tau": 0.70, "Ds": 11.0, "D": 38.0}))


def s629_deflection_of_a_mirror_bead_pushed_by_the_light_of_a_blackbody_sphere() -> Structure:
    return Structure(
        "S629", "Angle from the vertical of the thread of a mirror-coated bead pushed by the light of a small blackbody sphere that stands in for a star", "astrophysics",
        "luminosity_of_blackbody_sphere_inverse_square_push_on_reflecting_sphere_cross_section_over_c_thread_angle_from_force_balance_sphere_heated",
        (_sigma(),
         _c(),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("a", "length", "cm", "radius of the hot sphere", 1.00, (0.5, 2.0)),
         _in("s", "length", "mm", "radius of the bead", 2.0, (1.0, 4.0)),
         _in("m", "mass", "mg", "mass of the bead", 20.0, (10.0, 40.0)),
         _in("d", "length", "cm", "horizontal distance of the bead from the centre of the hot sphere", 10.0, (6.0, 20.0)),
         _in("Ts", "temperature", "K", "temperature of the surface of the hot sphere when today's session begins", 1800.0, (1400.0, 2600.0)),
         _co("L", "power", "W", "power radiated by the hot sphere", "4*pi*a**2*sigma*Ts**4"),
         _co("I", "intensity", "W/m^2", "intensity of the radiation at the bead", "L/(4*pi*d**2)"),
         _co("F", "force", "mN", "push of the light on the bead", "I*pi*s**2/c"),
         _co("th", "angle", "μrad", "angle of the thread from the vertical", "atan(F/(m*g))")),
        "th",
        (Assumption("A-sphere", "The hot sphere radiates as a blackbody at one uniform temperature, equally in every direction, sigma T^4 per unit area; at the bead the net flux is L/(4 pi d^2), directed away from the sphere.", "modelling", ("sigma", "a", "Ts")),
         Assumption("A-bead", "The bead reflects all the light and is pushed like a black disc of its cross-section, F = I pi s^2/c; only the weight, the thread and the push act; the deflection is too small to change d.", "boundary_condition", ("c", "g", "s", "m", "d"))),
        _spec("In a laboratory model of the push of starlight, a small sphere of radius a = {a} cm stands in for a star: its surface radiates as a blackbody at one uniform temperature T, held there by its controller, equally in every direction, σ T⁴ per unit area with σ = {sigma} W/(m²·K⁴). "
              "In the same evacuated chamber a small glass bead with a mirror coating, of radius s = {s} mm and mass m = {m} mg, hangs on a fine light thread; its centre is level with the centre of the sphere, at the horizontal distance d = {d} cm from it. The bead reflects all the light that reaches it and absorbs none, and a perfectly reflecting sphere is pushed by light as hard as a black disc of its own cross-section, "
              "so the push on the bead is the intensity at the bead times π s² divided by c, with c = {c} m/s, where the intensity at the distance r from the centre of the sphere is the power it radiates spread over four π r², directed away from the sphere. "
              "The weight of the bead, with g = {g} m/s², the pull of the thread and the push of the light are the only forces counted: the light on the thread and the gravitational pull of the sphere are neglected, and the bead moves so little that its distance from the sphere does not change. The angle is read only once the bead has settled and hangs at rest, so that these three forces balance. "
              "A centimetre is a hundredth of a metre, a millimetre a thousandth of a metre and a milligram a millionth of a kilogram. When today's session begins, the controller holds the surface of the sphere at T = {Ts} K, and the reading of the angle has not started.",
              "Through what angle from the vertical does the light push the thread of the bead, counting the temperature of the sphere as it stands while the reading lasts?",
              "angle of the thread from the vertical", "μrad",
              "A separate bead B in another chamber hangs at {v} {u}, but it is unrelated to this bead.",
              "A reference bead B hangs at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="mrad",
              formats={"sigma": ".4g", "c": ".4g", "g": ".3g", "a": ".3g", "s": ".3g", "m": ".3g", "d": ".3g", "Ts": ".4g"}),
        ("Ts", 1.3), _solve_bead, 8,
        "the push from the net flux of the sphere at the bead and the angle by bracketing the balance of the turning moments of the push and the weight, instead of the closed arctangent",
        solver_rel_tol=1e-9,
        instances=({"sigma": 5.670e-8, "c": 2.998e8, "g": 9.81, "a": 1.00, "s": 2.0, "m": 20.0, "d": 10.0, "Ts": 1800.0},
                   {"sigma": 5.670e-8, "c": 2.998e8, "g": 9.81, "a": 1.20, "s": 1.5, "m": 15.0, "d": 12.0, "Ts": 1700.0},
                   {"sigma": 5.670e-8, "c": 2.998e8, "g": 9.81, "a": 0.80, "s": 2.5, "m": 30.0, "d": 8.0, "Ts": 1900.0},
                   {"sigma": 5.670e-8, "c": 2.998e8, "g": 9.81, "a": 1.00, "s": 3.0, "m": 35.0, "d": 15.0, "Ts": 2000.0}))


def s630_angle_between_a_doppler_shifted_stellar_line_and_a_lamp_line_after_a_grating() -> Structure:
    return Structure(
        "S630", "Angle between the first-order directions of the Doppler-shifted hydrogen line of a receding star and the same line from a lamp at rest, after a plane grating", "astrophysics",
        "nonrelativistic_doppler_redshift_grating_equation_first_order_two_diffraction_angles_difference_grating_turned",
        (_c("km/s", 2.998e5, (2.99e5, 3.0e5)),
         _in("lam", "length", "nm", "wavelength of the line at rest", 656.47, (650.0, 660.0)),
         _in("v", "speed", "km/s", "speed of the star away from the telescope along the line of sight", 150.0, (50.0, 300.0)),
         _in("N", "groove_density", "1/mm", "number of grooves per millimetre of the grating", 1800.0, (1700.0, 1900.0)),
         _in("al", "angle", "deg", "angle of incidence on the grating when today's session begins", 20.0, (16.0, 45.0)),
         _co("lam2", "length", "nm", "wavelength at which the star's line arrives", "lam*(1 + v/c)"),
         _co("b1", "angle", "rad", "first-order angle of the lamp's line", "asin(N*lam - sin(al))"),
         _co("b2", "angle", "rad", "first-order angle of the star's line", "asin(N*lam2 - sin(al))"),
         _co("db", "angle", "arcsec", "angle between the two first-order directions", "b2 - b1")),
        "db",
        (Assumption("A-doppler", "The star's line arrives at lam (1 + v/c), the non-relativistic Doppler formula, v including the motion of the Earth; the lamp is at rest.", "modelling", ("c", "lam", "v")),
         Assumption("A-grating", "Both beams are collimated and meet the grating at the same angle of incidence in one plane; the spectrograph is evacuated; the first order leaves at sin(alpha) + sin(beta) = N lam.", "boundary_condition", ("N", "al"))),
        _spec("An observer plans to record, with a grating spectrograph on a telescope, the hydrogen line of a catalogued star beside the same line from a hydrogen lamp that stands at rest in the observatory. The line has the wavelength λ = {lam} nm at rest; the star moves away from the telescope along the line of sight at v = {v} km/s, the motion of the Earth included, "
              "and, by the non-relativistic Doppler formula, its line arrives at a wavelength longer than λ by the fraction v / c of λ, with c = {c} km/s. The spectrograph is evacuated, so all wavelengths are those in vacuum. "
              "Collimated light from the star and from the lamp meets a plane reflection grating with N = {N} grooves per millimetre at the same angle of incidence α from the normal of the grating, in one plane, and the grating sends the first order of each line out at the angle β for which sin α + sin β = N times the wavelength, both angles counted positive on the same side of the normal. "
              "A nanometre is a billionth of a metre, and a second of arc is a sixtieth of a minute of arc, which is a sixtieth of a degree. When today's session begins, the grating is turned so that the light meets it at α = {al} degrees, and the observation has not started.",
              "What angle, in seconds of arc, separates the first-order directions of the star's line and the lamp's line, counting the angle of incidence on the grating as it stands while the observation lasts?",
              "angle between the first-order directions of the two lines", "arcsec",
              "A separate spectrograph B at another observatory separates them by {v} {u}, but it is unrelated to this spectrograph.",
              "A reference spectrograph B separates them by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the observation.", "W", equivalent="rad",
              formats={"c": ".4g", "lam": ".5g", "v": ".3g", "N": ".4g", "al": ".3g"}),
        ("al", 1.3), _solve_grating, 5,
        "each diffraction angle found by bracketing the grating equation, instead of the closed arcsine",
        solver_rel_tol=1e-8,
        instances=({"c": 2.998e5, "lam": 656.47, "v": 150.0, "N": 1800.0, "al": 20.0},
                   {"c": 2.998e5, "lam": 656.47, "v": 220.0, "N": 1750.0, "al": 18.0},
                   {"c": 2.998e5, "lam": 656.47, "v": 90.0, "N": 1800.0, "al": 24.0},
                   {"c": 2.998e5, "lam": 656.47, "v": 180.0, "N": 1850.0, "al": 22.0}))


ALL = (s621_peak_wavelength_of_an_electrically_heated_blackbody_sphere, s622_beat_frequency_of_laser_light_returned_by_a_receding_retroreflector,
       s623_balance_reading_from_a_tilted_laser_beam_on_a_mirror, s624_power_absorbed_by_a_radiometer_from_a_blackbody_sphere,
       s625_steady_temperature_of_a_black_ball_warmed_like_a_planet, s626_ratio_of_the_push_of_sunlight_to_the_pull_of_the_sun_on_a_sail,
       s627_turn_of_a_torsion_pendulum_vane_pushed_by_a_laser, s628_power_of_a_stellar_line_reaching_the_detector_of_a_stopped_telescope,
       s629_deflection_of_a_mirror_bead_pushed_by_the_light_of_a_blackbody_sphere,
       s630_angle_between_a_doppler_shifted_stellar_line_and_a_lamp_line_after_a_grating)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S621": "introductory", "S622": "introductory", "S623": "introductory", "S624": "intermediate", "S625": "intermediate",
    "S626": "intermediate", "S627": "upper-university", "S628": "upper-university", "S629": "upper-university", "S630": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S621": _plan(
        "S621",
        "In the steady state the heater power equals the power radiated by the blackbody surface, which fixes the temperature; Wien's law turns the temperature into the peak wavelength. Find T, then the peak.",
        {"T": ("Steady temperature, T = (P / (4 pi a^2 sigma))^(1/4)", "P = 4 pi a^2 sigma T^4: all the heater power leaves the surface as radiation."),
         "lam": ("Peak wavelength, lambda = b / T", "Wien's displacement law for a blackbody spectrum.")},
        "About fourteen or fifteen hundred kelvin and a peak near two micrometres, in the near infrared."),
    "S622": _plan(
        "S622",
        "The receding reflector returns the frequency f (c - v)/(c + v); the beat is the difference from the laser frequency, 2 v f/(c + v), very nearly 2 v f/c. Find the returned frequency, then the beat.",
        {"fr": ("Returned frequency, f_r = f (c - v) / (c + v)", "The Doppler formula for light returned by a reflector receding at v."),
         "fb": ("Beat frequency, f_b = f - f_r", "The photodiode records the difference of the two frequencies.")},
        "A few hundred kilohertz: two beat cycles for every wavelength the carriage moves."),
    "S623": _plan(
        "S623",
        "The beam carries momentum P/c per second; the reflection reverses its vertical part, so the mirror takes 2 P cos(theta)/c downward; the balance shows that force over g. Find the force, then the reading.",
        {"F": ("Downward force, F = 2 P cos(theta) / c", "The change of the vertical momentum per second of the whole beam."),
         "dm": ("Rise of the reading, F / g", "The balance shows a force as a mass.")},
        "A few micrograms for a few watts: radiation forces are tiny."),
    "S624": _plan(
        "S624",
        "The power of the sphere follows from the Stefan-Boltzmann law; it spreads over a sphere of radius d; the disc absorbs the intensity times its area. Find L, the intensity, then the power.",
        {"L": ("Power of the sphere, L = 4 pi a^2 sigma T^4", "A blackbody sphere at one temperature."),
         "I": ("Intensity at the disc, I = L / (4 pi d^2)", "Isotropic emission, no absorption by the air."),
         "Pd": ("Power absorbed by the disc, P = I A", "A small black disc that faces the sphere squarely absorbs all of it.")},
        "A few milliwatts from a source of a few hundred watts at about a metre."),
    "S625": _plan(
        "S625",
        "The hot sphere radiates L; the ball absorbs the intensity L/(4 pi d^2) over its cross-section pi s^2 and radiates 4 pi s^2 sigma T^4 from its whole surface, so its radius cancels. Find L, the intensity, then the temperature.",
        {"L": ("Power of the hot sphere, L = 4 pi a^2 sigma Ts^4", "A blackbody sphere at one temperature."),
         "I": ("Intensity at the ball, I = L / (4 pi d^2)", "A parallel beam at a distance large beside both radii."),
         "T": ("Steady temperature, T = (I / (4 sigma))^(1/4)", "pi s^2 I = 4 pi s^2 sigma T^4.")},
        "Equivalently T = Ts sqrt(a / (2 d)), the planetary equilibrium temperature of a fast-rotating black body."),
    "S626": _plan(
        "S626",
        "Both the push of the sunlight on the reflecting sail, 2 L A/(4 pi r^2 c), and the pull of the Sun, G M m/r^2, fall as the inverse square of the distance, so their ratio does not depend on it. Find the two coefficients, then the ratio.",
        {"kr": ("Push times r^2, 2 L A / (4 pi c)", "Reflection straight back doubles the momentum flux L/(4 pi r^2 c)."),
         "kp": ("Pull times r^2, kp = G M m", "Newton's law of gravitation for a point-mass Sun."),
         "beta": ("Ratio of push to pull, beta = kr / kp", "The same ratio at every distance, the sail analogue of the Eddington ratio.")},
        "A few tenths for some tens of square metres and some hundreds of grams; a ratio above one would make the craft fall outward."),
    "S627": _plan(
        "S627",
        "The reflected beam pushes the vane with 2 P/c at the lever arm b; the twist constant follows from the free period; the vane turns until the fibre's torque balances. Find the force, the torque, the twist constant, then the angle.",
        {"F": ("Force of the beam, F = 2 P / c", "Reflection straight back reverses the momentum P/c per second."),
         "tau": ("Torque about the fibre, tau = F b", "The beam meets the vane square on at the distance b from the fibre."),
         "kap": ("Twist constant, kappa = 4 pi^2 I / T^2", "Free small swings of a torsion pendulum."),
         "th": ("Angle, theta = tau / kappa", "The balance of the two torques at rest.")},
        "About ten milliradians: a light-sail push read with a very soft fibre."),
    "S628": _plan(
        "S628",
        "The parallax gives the distance; the line's power spreads over a sphere of that radius; the telescope collects over the ring between the stop and the central obstruction; the filter passes the fraction tau. Find d, the intensity, the area, then the power.",
        {"d": ("Distance of the star, d = au / p", "The parallax p in radians, in the small-angle form."),
         "I": ("Intensity of the line, I = L / (4 pi d^2)", "Isotropic emission, no absorption."),
         "Ar": ("Open area, A = pi (D^2 - Ds^2) / 4", "The stop sets the beam; the secondary blocks a central disc."),
         "Pd": ("Power at the detector, P = tau I A", "Perfect mirrors; the filter passes the fraction tau.")},
        "Some tens of femtowatts: about a hundred thousand photons per second."),
    "S629": _plan(
        "S629",
        "The hot sphere radiates L; at the bead the intensity is L/(4 pi d^2); a perfectly reflecting sphere is pushed like a black disc of its cross-section; the thread settles where the push and the weight have a resultant along it. Find L, the intensity, the push, then the angle.",
        {"L": ("Power of the hot sphere, L = 4 pi a^2 sigma Ts^4", "A blackbody sphere at one temperature."),
         "I": ("Intensity at the bead, I = L / (4 pi d^2)", "The net flux of a uniform sphere outside it."),
         "F": ("Push of the light on the bead, F = I pi s^2 / c", "The radiation-pressure cross-section of a specular sphere equals its geometric cross-section."),
         "th": ("Angle, theta = arctan(F / (m g))", "The thread lies along the resultant of the push and the weight; its length drops out.")},
        "About a microradian: why radiation pressure on beads is measured with optical levers."),
    "S630": _plan(
        "S630",
        "The Doppler formula gives the arriving wavelength; the grating equation gives the first-order angle of each line; the separation is their difference, which depends on the angle of incidence through cos(beta). Find lambda', the two angles, then the separation.",
        {"lam2": ("Arriving wavelength, lambda' = lambda (1 + v / c)", "The non-relativistic Doppler formula for a receding source."),
         "b1": ("Angle of the lamp's line, beta1 = arcsin(N lambda - sin(alpha))", "The grating equation, first order."),
         "b2": ("Angle of the star's line, beta2 = arcsin(N lambda' - sin(alpha))", "The same grating at the same incidence."),
         "db": ("Separation, beta2 - beta1", "Converted to seconds of arc.")},
        "Close to N (lambda' - lambda)/cos(beta), a minute or two of arc for a shift of a few tenths of a nanometre."),
}
