"""M500 phase 4, batch b07: ten new DECOY-v2 structures S461 to S470 in optics (the width of the central band of a single-slit pattern, the first dark fringe of an
oil wedge, the power that passes the analyser behind a tube of sugar solution, the fringe width of a Fresnel biprism, the first bright fringe of a Lloyd's mirror, the
smallest wavelength difference that a grating resolves, the longest wavelength that a coating reflects least, the width of a transmission peak of a Fabry-Perot etalon, the
brightest point of the fringes of two beams of unequal strength, and the number of fringes counted while a gas cell of a Michelson interferometer fills), with gold
solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b06.py`: a typed graph of input and computed nodes, an independently coded
numeric solver (a root finder on the Fraunhofer amplitude of the slit; the minimum of the intensity along an oil wedge; a product of small rotations followed by a
projection; exact path differences from two virtual sources; exact path differences of a source and its image; the first zero of the N-slit pattern of a grating; the minimum of the
reflectance of a layer from its characteristic matrix; the half-maximum of the Airy transmission; the phase that maximises the sum of two fields; a count from number densities),
four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (normal incidence, the wavelength in vacuum, the indices and which
surfaces give a half-wave change, small angles or exact, Fraunhofer conditions, ideal analysers, the polarisation of the two beams, the coherence of the light) is stated in the
base context; the role quantities of the v2.1 specs are in `roles_m250p4_b07.py`. No numeral appears in a context except as an input node.

Wave optics is the topic: interference, thin films, diffraction, gratings, polarization and coherence. The batch avoids the programs of S61 (a bright fringe of a double slit),
S62 (three polarisers), S66 (two lines in a grating order), S67 (a glass plate with multiple reflections), S306 (a grating maximum on a screen), S307 (a film over one slit),
S308 (the power reflected by a coating), S309 (the Rayleigh limit of a telescope), S310 (Brewster's angle), S233 (p-polarised power into glass) and S239 (a wave plate between
crossed polarisers), and it does not use the geometric optics of S451 to S460.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S461, S462, S463 introductory; S464, S465, S467 intermediate (three relations); S466, S468, S469, S470 upper-university.
Relations (computed nodes): S461 2, S462 2, S463 2, S464 3, S465 3, S466 4, S467 3, S468 4, S469 4, S470 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    extra = (("deg/cm", dm.UNITS["deg"].dim / dm.UNITS["m"].dim, dm.UNITS["deg"].factor / dm.UNITS["cm"].factor),
             ("1/mm", dm.UNITS["1/m"].dim, 1.0 / dm.UNITS["mm"].factor))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_slit_central_width(lam, a, length):
    # The Fraunhofer amplitude at the height y on the screen is the integral of cos(k x y / L) across the slit; the first dark minimum is its first zero, found with a
    # bracketing root finder, and the central band is twice that height wide.
    k = 2.0 * math.pi / lam

    def amplitude(y):
        return quad(lambda x: math.cos(k * x * y / length), -a / 2.0, a / 2.0, epsabs=1e-18, epsrel=1e-13)[0]

    guess = lam * length / a
    return float(2.0 * brentq(amplitude, 0.6 * guess, 1.4 * guess, xtol=1e-18, rtol=1e-14))


def _solve_oil_wedge_dark_fringe(lam, n, h, lw):
    # The two reflected waves differ by the phase 4 pi n t / lam of the round trip through the oil plus one half-wave change at the denser top face; the reflected intensity
    # is proportional to 1 - cos(4 pi n t / lam) with t = x h / lw. Its first minimum beyond the edge is where the derivative, sin(4 pi n t / lam), crosses zero from below
    # at a phase of 2 pi, found with a bracketing root finder.
    guess = lam * lw / (2.0 * n * h)
    return float(brentq(lambda x: math.sin(4.0 * math.pi * n * x * h / (lw * lam)), 0.75 * guess, 1.25 * guess, xtol=1e-18, rtol=1e-14))


def _solve_polarimeter_power(rate, length, power):
    # The plane of polarisation is turned in two thousand equal small steps, each a rotation matrix; the field that enters the analyser, parallel to the starting direction, is
    # projected onto that direction and the power is the square of the projection.
    steps = 2000
    angle = rate * length / steps
    step = np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]])
    field = np.array([1.0, 0.0])
    for _ in range(steps):
        field = step @ field
    return float(power * field[0] ** 2)


def _solve_biprism_fringe_width(lam, a, b, n, alpha):
    # Each half of the thin biprism deflects the light through (n - 1) alpha, so the two virtual sources are displaced a distance a times that angle to either side of the axis. The
    # two spherical waves are followed to the screen with their Fresnel (parabolic) phases k (D + (y -+ s)^2 / (2 D)); the intensity is 2 + 2 cos(k * phase difference), and the
    # fringe width is the height of its first maximum beyond the axis, found as the zero of the derivative with a bracketing root finder.
    half = a * (n - 1.0) * alpha
    distance = a + b
    k = 2.0 * math.pi / lam

    def slope(y):
        phase_difference = k * ((y + half) ** 2 - (y - half) ** 2) / (2.0 * distance)
        return math.sin(phase_difference)

    guess = lam * distance / (2.0 * half)
    return float(brentq(slope, 1.5 * guess / 2.0, 2.5 * guess / 2.0, xtol=1e-18, rtol=1e-14))


def _solve_lloyd_first_bright(lam, h, screen):
    # The source and its image in the mirror lie at heights h and -h above the mirror plane at the foot of the screen; the first bright fringe above the mirror is where the exact
    # path difference of the two is half a wavelength (one half-wave change on reflection), found with a root finder.
    def path_difference(y):
        return math.hypot(screen, y + h) - math.hypot(screen, y - h)

    guess = lam * screen / (4.0 * h)
    return float(brentq(lambda y: path_difference(y) - lam / 2.0, 0.5 * guess, 1.5 * guess, xtol=1e-18, rtol=1e-14))


def _solve_grating_resolution(lam, rho, width, order):
    # The N-slit intensity of the line of wavelength lam has its first zero next to the maximum of order m where N times the phase beyond the maximum is pi; that angle is found with
    # a root finder, and the wavelength whose own maximum of order m falls there is lam' = d sin(theta) / m. The resolved difference is lam' - lam.
    d = 1.0 / rho
    lines = width / d
    theta_m = math.asin(order * lam / d)

    def zero_function(theta):
        return math.sin(lines * (math.pi * d * math.sin(theta) / lam - math.pi * order))

    low = theta_m + 1e-12
    high = theta_m + 2.0 * math.pi / (lines * math.pi * d * math.cos(theta_m) / lam)
    theta_zero = brentq(zero_function, low, high, xtol=1e-18, rtol=1e-14)
    return float(d * math.sin(theta_zero) / order - lam)


def _reflectance(film_index, thickness, lam, substrate=1.52):
    # The characteristic matrix of the single layer on a substrate of index 1.52 (an index that this solver chooses itself, above that of any film in the batch).
    delta = 2.0 * math.pi * film_index * thickness / lam
    m11, m12 = math.cos(delta), 1j * math.sin(delta) / film_index
    m21, m22 = 1j * film_index * math.sin(delta), math.cos(delta)
    b = m11 + m12 * substrate
    c = m21 + m22 * substrate
    r = (b - c) / (b + c)
    return float(abs(r) ** 2)


def _solve_coating_longest_minimum(film_index, thickness):
    # The reflectance of the coated surface is minimised over the wavelength near four optical thicknesses with a bounded scalar search, then refined as the zero of the
    # central difference of the reflectance.
    guess = 4.0 * film_index * thickness
    found = minimize_scalar(lambda lam: _reflectance(film_index, thickness, lam), bounds=(0.8 * guess, 1.2 * guess), method="bounded", options={"xatol": 1e-15 * guess})
    step = 1e-5 * guess
    root = brentq(lambda lam: _reflectance(film_index, thickness, lam + step) - _reflectance(film_index, thickness, lam - step), found.x * 0.999, found.x * 1.001, xtol=1e-18, rtol=1e-14)
    return float(root)


def _solve_etalon_peak_width(speed, gap, reflectance):
    # The Airy transmission 1/(1 + F sin^2(phi)) with F = 4R/(1 - R)^2 and phi = 2 pi nu gap / c: the half-maximum is found as the root of T - 1/2 on the rising side of the peak
    # at phi = k pi, as a fraction of the free spectral range, and the full width is twice that distance.
    coefficient = 4.0 * reflectance / (1.0 - reflectance) ** 2
    fsr = speed / (2.0 * gap)

    def transmission_minus_half(s):
        return 1.0 / (1.0 + coefficient * math.sin(math.pi * s) ** 2) - 0.5

    half = brentq(transmission_minus_half, 1e-9, 0.5, xtol=1e-18, rtol=1e-14)
    return float(2.0 * half * fsr)


def _solve_two_beam_brightest(i1, i2, alpha, thickness):
    # The intensity of beam 2 is followed through the glass by integrating dI/dz = -alpha I; the two fields add with a relative phase phi, I(phi) = I1 + I2' + 2 sqrt(I1 I2') cos(phi),
    # and the brightest point is the maximum over phi, found with a bounded scalar search.
    sol = solve_ivp(lambda z, y: [-alpha * y[0]], (0.0, thickness), [i2], rtol=1e-12, atol=1e-15, method="DOP853")
    i2f = float(sol.y[0][-1])
    best = minimize_scalar(lambda phi: -(i1 + i2f + 2.0 * math.sqrt(i1 * i2f) * math.cos(phi)), bounds=(-1.0, 1.0), method="bounded", options={"xatol": 1e-9})
    return float(-best.fun)


def _solve_michelson_gas_fringes(lam, length, excess_stp, pressure, temperature, pressure_stp, temperature_stp):
    # The refractive index is found from the number density of an ideal gas, p/(k T), against the number density at the standard conditions, and the count is the extra round-trip
    # optical path divided by the wavelength.
    boltzmann = 1.380649e-23
    density = pressure / (boltzmann * temperature)
    density_stp = pressure_stp / (boltzmann * temperature_stp)
    excess = excess_stp * density / density_stp
    return float(2.0 * length * excess / lam)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s461_single_slit_central_band() -> Structure:
    return Structure(
        "S461", "Width of the central bright band of a single-slit pattern on a screen at the end of a rail", "optics",
        "single_slit_fraunhofer_central_band_width_rail_lengthened",
        (_in("lam", "length", "nm", "wavelength of the light in vacuum", 633.0, (450.0, 700.0)),
         _in("a", "length", "mm", "width of the slit", 0.20, (0.1, 0.4)),
         _in("L", "length", "m", "length of the rail from the slit to the screen when today's session begins", 2.0, (1.0, 4.0)),
         _co("th", "angle", "rad", "angle of the first dark minimum from the axis", "lam/a"),
         _co("W", "length", "mm", "width of the central bright band between the first dark minima", "2*L*th")),
        "W",
        (Assumption("A-fraunhofer", "The light is a plane monochromatic wave at normal incidence, the slit is much longer than it is wide, the screen is far enough away for the "
                                    "far-field (Fraunhofer) pattern, and all angles are small.", "modelling", ("lam", "a")),
         Assumption("A-screen", "The screen is flat, perpendicular to the axis and mounted at the end of the rail, so that its distance from the slit is the length of the rail.",
                    "boundary_condition", ("L",))),
        _spec("Light of wavelength {lam} nm in vacuum falls at normal incidence, as a parallel beam, on a single slit {a} mm wide, cut between two straight blades that are much "
              "longer than the gap is wide. A flat screen, perpendicular to the axis of the beam, is mounted at the end of a rail on the bench, and when today's session begins "
              "the rail between the slit and the screen is {L} m long. The screen is far enough from the slit for the pattern to be the far-field (Fraunhofer) pattern, and all "
              "angles are small.",
              "How wide is the central bright band on the screen, between its first dark minima on either side of the centre, counting every section of rail between the slit and the screen?",
              "width of the central bright band", "mm",
              "A separate slit B in another laboratory gives a central band {v} {u} wide, but it is unrelated to this slit.",
              "A reference slit B gives a central band {v} {u} wide.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", equivalent="cm"),
        ("L", 1.3), _solve_slit_central_width, 3,
        "the first zero of the Fraunhofer amplitude of the slit, the integral of cos(k x y / L) across the width, found with a bracketing root finder, instead of the closed form "
        "2 lambda L over a",
        solver_rel_tol=1e-9,
        instances=({"lam": 633.0, "a": 0.20, "L": 2.0}, {"lam": 532.0, "a": 0.15, "L": 1.5}, {"lam": 589.0, "a": 0.25, "L": 2.5}, {"lam": 650.0, "a": 0.30, "L": 3.0}))


def s462_oil_wedge_first_dark_fringe() -> Structure:
    return Structure(
        "S462", "Distance from the contact edge to the first dark fringe of an oil wedge between two glass plates", "optics",
        "oil_wedge_between_plates_first_dark_fringe_foil_stack_thickened",
        (_in("lam", "length", "nm", "wavelength of the light in vacuum", 589.0, (450.0, 700.0)),
         _in("n", "refractive_index", "1", "refractive index of the oil", 1.60, (1.55, 1.70)),
         _in("h", "length", "μm", "thickness of the stack of foils when today's session begins", 60.0, (30.0, 120.0)),
         _in("Lw", "length", "mm", "distance from the contact edge to the stack of foils", 80.0, (50.0, 150.0)),
         _co("th", "angle", "rad", "angle of the wedge between the plates", "h/Lw"),
         _co("x", "length", "mm", "distance from the contact edge to the first dark fringe beyond it", "lam/(2*n*th)")),
        "x",
        (Assumption("A-wedge", "The wedge angle is small, the light falls at normal incidence, and only the light reflected at the two faces that bound the oil is considered, "
                               "the plates being thick so that the light reflected from their outer faces does not take part in the fringes.", "modelling", ("lam", "n", "h", "Lw")),
         Assumption("A-phase", "Both plates are of glass of lower refractive index than the oil, so that the wave reflected at the top face of the oil changes phase by half a "
                               "wavelength and the wave reflected at the bottom face does not, and the plates touch along the edge.", "boundary_condition", ("n",))),
        _spec("Two flat glass plates lie one on the other and touch along one straight edge. Both are of glass whose refractive index is lower than that of the oil used here, "
              "and a drop of oil of refractive index {n} fills the wedge between them. At a distance of {Lw} mm from the contact edge a stack of foils holds the plates apart, "
              "and when today's session begins the stack is {h} μm thick. The wedge angle is small. Light of wavelength {lam} nm in vacuum falls at normal incidence from above, "
              "and the fringes are seen in the light reflected at the two faces that bound the oil; the plates are thick, and the light reflected from their outer faces is not "
              "considered.",
              "How far from the contact edge, measured along the plates, is the first dark fringe beyond the edge, counting every foil in the stack?",
              "distance from the contact edge to the first dark fringe", "mm",
              "A separate wedge B in another laboratory has a fringe {v} {u} from its edge, but it is unrelated to these plates.",
              "A reference wedge B has a first dark fringe {v} {u} from its edge.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the interference.", "W", equivalent="cm"),
        ("h", 1.3), _solve_oil_wedge_dark_fringe, 4,
        "the reflected intensity 1 - cos(4 pi n t / lambda) along the wedge, with its first minimum beyond the edge found as the zero of the derivative with a bracketing root "
        "finder, instead of the closed form lambda over 2 n times the wedge angle",
        solver_rel_tol=1e-9,
        instances=({"lam": 589.0, "n": 1.60, "h": 60.0, "Lw": 80.0}, {"lam": 546.0, "n": 1.65, "h": 45.0, "Lw": 100.0}, {"lam": 633.0, "n": 1.58, "h": 80.0, "Lw": 120.0},
                   {"lam": 500.0, "n": 1.70, "h": 100.0, "Lw": 60.0}))


def s463_sugar_tube_analyser_power() -> Structure:
    return Structure(
        "S463", "Power that passes the analyser behind a tube of sugar solution that turns the plane of polarisation", "optics",
        "optical_rotation_of_solution_then_malus_analyser_power_tube_lengthened",
        (_in("r", "rotatory_power", "deg/cm", "angle through which the solution turns the plane of polarisation per centimetre of tube", 2.0, (0.5, 2.5)),
         _in("L", "length", "cm", "length of the tube of solution in the beam when today's session begins", 8.0, (4.0, 20.0)),
         _in("P0", "power", "mW", "power of the beam that enters the tube", 40.0, (10.0, 100.0)),
         _co("ang", "angle", "deg", "angle through which the plane of polarisation has been turned at the analyser", "r*L"),
         _co("P", "power", "mW", "power that passes the analyser", "P0*cos(ang)**2")),
        "P",
        (Assumption("A-rotation", "The solution turns the plane of polarisation steadily and always in the same sense, the windows, the solution and the analyser lose no light "
                                  "except what the analyser blocks, and reflection at the windows is ignored.", "modelling", ("r", "L")),
         Assumption("A-analyser", "The analyser is ideal, with its transmission axis parallel to the plane of polarisation of the light that enters the tube.", "boundary_condition", ("P0",))),
        _spec("A beam of linearly polarised light, of power {P0} mW, passes along a glass tube of sugar solution with plane windows at its ends and then through an ideal analyser. "
              "The solution turns the plane of polarisation steadily, in the same sense all along the tube, through {r} degrees per centimetre of tube. When today's session begins, "
              "one tube of length {L} cm is in the beam, and the transmission axis of the analyser is parallel to the plane of polarisation of the light that enters the tube. The "
              "windows, the solution and the analyser lose no light except what the analyser blocks, and reflection at the windows is ignored.",
              "What power passes the analyser, counting every length of tube of solution between the source and the analyser?",
              "power that passes the analyser", "mW",
              "A separate beam B in another laboratory passes its analyser with a power of {v} {u}, but it is unrelated to this beam.",
              "A reference beam B passes its analyser with a power of {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the polarisation.", "Hz", equivalent="W"),
        ("L", 1.5), _solve_polarimeter_power, 3,
        "the plane of polarisation turned in two thousand equal small steps by rotation matrices, the field projected onto the analyser axis and squared, instead of the closed form "
        "P0 cos squared of rate times length",
        solver_rel_tol=1e-9,
        instances=({"r": 2.0, "L": 8.0, "P0": 40.0}, {"r": 1.5, "L": 12.0, "P0": 60.0}, {"r": 2.5, "L": 6.0, "P0": 25.0}, {"r": 1.2, "L": 15.0, "P0": 80.0}))


def s464_biprism_fringe_width() -> Structure:
    return Structure(
        "S464", "Width of the fringes of a Fresnel biprism on a screen behind it", "optics",
        "fresnel_biprism_fringe_width_two_virtual_sources_slit_distance_lengthened",
        (_in("lam", "length", "nm", "wavelength of the light in vacuum", 589.0, (450.0, 700.0)),
         _in("a", "length", "cm", "distance from the slit to the biprism when today's session begins", 20.0, (10.0, 40.0)),
         _in("b", "length", "cm", "distance from the biprism to the screen", 80.0, (60.0, 150.0)),
         _in("n", "refractive_index", "1", "refractive index of the glass of the biprism", 1.52, (1.45, 1.62)),
         _in("alpha", "angle", "deg", "refracting angle of each half of the biprism", 0.50, (0.3, 0.7)),
         _co("dev", "angle", "rad", "angle through which each half deflects the light towards the axis", "(n - 1)*alpha"),
         _co("d", "length", "mm", "separation of the two virtual sources of the slit", "2*a*dev"),
         _co("beta", "length", "mm", "distance between neighbouring bright fringes on the screen", "lam*(a + b)/d")),
        "beta",
        (Assumption("A-thin", "The biprism is thin and its refracting angles are small, so that each half deflects light through its refracting angle times the refractive index minus one; the light is "
                              "monochromatic, the slit is narrow, and the fringes are seen where the two deflected beams overlap.", "modelling", ("n", "alpha", "lam")),
         Assumption("A-rail", "The slit and the biprism are mounted on one rail with the flat face of the biprism towards the slit, so that the distance from the slit to the biprism "
                              "is the length of the rail between them.", "boundary_condition", ("a", "b"))),
        _spec("Light of wavelength {lam} nm in vacuum from a narrow slit passes through a thin glass biprism of refractive index {n}, a prism whose two halves each have a refracting "
              "angle of {alpha} degrees, with its flat face towards the slit and its ridge parallel to the slit and in line with it. The slit and the biprism are mounted on one rail, "
              "and when today's session begins the slit is {a} cm in front of the biprism. A screen stands {b} cm behind the biprism. The angles are small, so that each half deflects "
              "the light towards the axis through its refracting angle times the refractive index of the glass minus one, and the fringes are formed where the two deflected beams overlap.",
              "What is the distance between neighbouring bright fringes on the screen, counting every section of rail between the slit and the biprism?",
              "distance between neighbouring bright fringes", "mm",
              "A separate biprism B in another laboratory gives fringes {v} {u} apart, but it is unrelated to this biprism.",
              "A reference biprism B gives fringes {v} {u} apart.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the interference.", "W", equivalent="cm"),
        ("a", 1.3), _solve_biprism_fringe_width, 5,
        "the two virtual sources placed at a times the deflection to either side of the axis, and the first intensity maximum beyond the axis found as the zero of the derivative of "
        "the two-wave intensity with a root finder, instead of the closed form lambda (a + b) over 2 a (n - 1) alpha",
        solver_rel_tol=1e-9,
        instances=({"lam": 589.0, "a": 20.0, "b": 80.0, "n": 1.52, "alpha": 0.50}, {"lam": 546.0, "a": 25.0, "b": 100.0, "n": 1.50, "alpha": 0.40},
                   {"lam": 633.0, "a": 15.0, "b": 120.0, "n": 1.55, "alpha": 0.60}, {"lam": 500.0, "a": 30.0, "b": 90.0, "n": 1.60, "alpha": 0.35}))


def s465_lloyd_mirror_first_bright_fringe() -> Structure:
    return Structure(
        "S465", "Height above the mirror of the first bright fringe of a Lloyd's mirror", "optics",
        "lloyds_mirror_first_bright_fringe_half_wave_on_reflection_slit_raised",
        (_in("lam", "length", "nm", "wavelength of the light in vacuum", 532.0, (450.0, 700.0)),
         _in("h", "length", "μm", "height of the slit above the surface of the mirror when today's session begins", 250.0, (150.0, 600.0)),
         _in("D", "length", "m", "distance from the slit to the screen", 1.5, (1.0, 3.0)),
         _co("sep", "length", "μm", "separation of the slit and its image in the mirror", "2*h"),
         _co("sp", "length", "mm", "distance between neighbouring bright fringes", "lam*D/sep"),
         _co("y1", "length", "mm", "height of the first bright fringe above the surface of the mirror", "sp/2")),
        "y1",
        (Assumption("A-grazing", "The light reaches the screen at small grazing angles, directly and after reflection from the flat glass mirror; the reflection changes the phase "
                                 "of the light by half a wavelength; the screen is perpendicular to the mirror and the surface of the mirror continues to the foot of the screen.",
                    "modelling", ("lam", "h", "D")),
         Assumption("A-shims", "The slit is horizontal and parallel to the mirror, held at its height by shims under its holder, so that the height of the slit is the thickness "
                               "of the shims.", "boundary_condition", ("h",))),
        _spec("A narrow horizontal slit, lit by a laser of wavelength {lam} nm in vacuum, is held parallel to the flat surface of a glass mirror by a holder that rests on shims on "
              "the mirror. When today's session begins the shims are {h} μm thick, which sets the height of the slit above the mirror. A vertical screen, perpendicular to the mirror, stands "
              "{D} m from the slit, and the surface of the mirror continues to the foot of the screen. Light reaches the screen at small grazing angles, directly from the slit and "
              "after reflection from the mirror, and the reflection changes the phase of the light by half a wavelength.",
              "At what height above the surface of the mirror is the lowest bright fringe on the screen, counting every shim under the holder of the slit?",
              "height of the lowest bright fringe above the surface of the mirror", "mm",
              "A separate mirror B in another laboratory has a fringe {v} {u} above its surface, but it is unrelated to this mirror.",
              "A reference mirror B has a first bright fringe {v} {u} above its surface.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the interference.", "W", equivalent="cm"),
        ("h", 1.5), _solve_lloyd_first_bright, 3,
        "the exact path difference between the slit and its image in the mirror at the foot of the screen, set equal to half a wavelength and solved with a bracketing root finder, "
        "instead of the closed form lambda D over 4 h",
        solver_rel_tol=1e-5,
        instances=({"lam": 532.0, "h": 250.0, "D": 1.5}, {"lam": 633.0, "h": 300.0, "D": 2.0}, {"lam": 589.0, "h": 200.0, "D": 1.2}, {"lam": 500.0, "h": 400.0, "D": 2.5}))


def s466_grating_resolution() -> Structure:
    return Structure(
        "S466", "Smallest wavelength difference that a grating with a partly uncovered ruled area resolves", "optics",
        "grating_resolving_power_order_times_lines_lit_mask_opened_wider",
        (_in("lam", "length", "nm", "mean wavelength of the two lines in vacuum", 589.0, (500.0, 650.0)),
         _in("rho", "line_density", "1/mm", "number of rulings per millimetre of the grating", 500.0, (300.0, 700.0)),
         _in("w", "length", "mm", "ruled width that the mask leaves uncovered when today's session begins", 12.0, (6.0, 25.0)),
         _in("m", "coefficient", "1", "order of the maxima that are used", 2.0, (1.0, 2.0)),
         _co("d", "length", "μm", "spacing of the rulings", "1/rho"),
         _co("N", "count", "1", "number of rulings that are lit", "w/d"),
         _co("Rp", "resolving_power", "1", "resolving power in the order used", "m*N"),
         _co("dl", "length", "pm", "smallest wavelength difference that is resolved", "lam/Rp")),
        "dl",
        (Assumption("A-ideal", "The grating is plane and ideal, with equally spaced rulings, the light falls on it at normal incidence as a parallel beam, and the order used exists for "
                               "this wavelength.", "modelling", ("rho", "lam", "m")),
         Assumption("A-rayleigh", "Two lines are just resolved when the maximum of one falls on the first minimum of the other, and the rulings that are lit are those in the uncovered "
                                  "strip, the beam being wide enough to flood the whole strip.", "boundary_condition", ("w",))),
        _spec("A collimated beam from a sodium lamp, which contains two close lines of mean wavelength {lam} nm in vacuum, falls at normal incidence on a plane transmission grating with "
              "{rho} rulings per millimetre. A mask covers all of the ruled area except a strip, and when today's session begins the uncovered strip is {w} mm wide across the rulings. "
              "The beam is wide enough to flood the whole uncovered strip. The grating is ideal, the light is examined in order {m}, which exists for this wavelength, and two lines are "
              "just resolved when the maximum of one falls on the first minimum of the other.",
              "What is the smallest difference of wavelength near this wavelength that the grating can resolve, counting every part of the ruled area that the mask uncovers?",
              "smallest resolved wavelength difference", "pm",
              "A separate spectrometer B in another laboratory resolves lines {v} {u} apart, but it is unrelated to this grating.",
              "A reference grating B resolves lines {v} {u} apart.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", equivalent="nm"),
        ("w", 1.5), _solve_grating_resolution, 4,
        "the first zero of the N-ruling intensity next to the maximum of order m found with a bracketing root finder, and the wavelength whose own maximum falls there from the grating "
        "equation, instead of the closed form lambda over m N",
        solver_rel_tol=1e-9,
        instances=({"lam": 589.0, "rho": 500.0, "w": 12.0, "m": 2.0}, {"lam": 589.0, "rho": 600.0, "w": 11.0, "m": 2.0}, {"lam": 546.0, "rho": 400.0, "w": 15.0, "m": 2.0},
                   {"lam": 633.0, "rho": 700.0, "w": 8.0, "m": 1.0}))


def s467_coating_longest_minimum() -> Structure:
    return Structure(
        "S467", "Longest wavelength that a coated lens reflects least", "optics",
        "single_layer_coating_longest_reflection_minimum_film_index_below_glass_layer_thickened",
        (_in("nf", "refractive_index", "1", "refractive index of the coating", 1.38, (1.25, 1.45)),
         _in("t", "length", "nm", "thickness of the coating when today's session begins", 85.0, (50.0, 200.0)),
         _co("oo", "length", "nm", "optical thickness of the coating", "nf*t"),
         _co("rt", "length", "nm", "extra optical path of the light reflected at the glass over the light reflected at the front of the coating", "2*oo"),
         _co("lam", "length", "nm", "longest wavelength in vacuum for which the reflected light is a minimum", "2*rt")),
        "lam",
        (Assumption("A-normal", "The light falls at normal incidence from air, whose refractive index is one; the coating is uniform and does not absorb light; only the light "
                                "reflected at the front of the coating and at its boundary with the glass is considered, and the refractive index of the coating is independent of the "
                                "wavelength.", "modelling", ("nf", "t")),
         Assumption("A-phase", "The glass has a higher refractive index than the coating, so that the light reflected at the front of the coating and the light reflected at the glass both "
                               "change phase by half a wavelength, and the reflected light is a minimum when the extra optical path of the second is half a wavelength.",
                    "boundary_condition", ("nf",))),
        _spec("A lens of glass carries a single uniform coating of a transparent material of refractive index {nf} on its front surface; the glass has a higher refractive index than the "
              "coating. When today's session begins the coating is {t} nm thick. White light falls on the coated surface at normal incidence from air, whose refractive index is one. "
              "The coating does not absorb light and its refractive index does not depend on the wavelength, and only the light reflected at the front of the coating and the light "
              "reflected at the boundary between the coating and the glass is considered. Both reflections change the phase of the light by half a wavelength, so that the reflected "
              "light is a minimum when the extra optical path of the second wave is half a wavelength.",
              "What is the longest wavelength in vacuum for which the light reflected from the coated surface is a minimum, counting every layer of the coating?",
              "longest wavelength of minimum reflection", "nm",
              "A separate lens B in another laboratory reflects least at a wavelength of {v} {u}, but it is unrelated to this lens.",
              "A reference lens B reflects least at a wavelength of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reflection.", "W", equivalent="μm"),
        ("t", 1.3), _solve_coating_longest_minimum, 2,
        "the reflectance of the layer on a substrate from its characteristic matrix, minimised over the wavelength with a bounded search and refined as the zero of its central "
        "difference, instead of the closed form of four optical thicknesses",
        solver_rel_tol=1e-6,
        instances=({"nf": 1.38, "t": 85.0}, {"nf": 1.30, "t": 100.0}, {"nf": 1.42, "t": 70.0}, {"nf": 1.35, "t": 110.0}))


def s468_etalon_peak_width() -> Structure:
    return Structure(
        "S468", "Width in frequency of a transmission peak of an air-spaced Fabry-Perot etalon", "optics",
        "fabry_perot_airy_peak_full_width_half_maximum_spacer_thickened",
        (_in("c", "speed", "km/s", "speed of light in vacuum, a stated constant", 299800.0, (299000.0, 300000.0), provenance="assumed"),
         _in("L", "length", "mm", "thickness of the spacer between the mirrors when today's session begins", 5.0, (2.0, 10.0)),
         _in("Rm", "reflectance", "1", "power reflectance of each mirror", 0.90, (0.7, 0.97)),
         _co("fsr", "frequency", "GHz", "free spectral range, the spacing of neighbouring transmission peaks", "c/(2*L)"),
         _co("bnd", "ratio", "1", "one over the square root of the coefficient of finesse, (1 - R)/(2 sqrt(R))", "(1 - Rm)/(2*sqrt(Rm))"),
         _co("ph", "angle", "rad", "round-trip half-phase at which the transmission falls to half of its peak value", "asin(bnd)"),
         _co("dnu", "frequency", "MHz", "full width of a transmission peak at half of its maximum height", "2*fsr*ph/pi")),
        "dnu",
        (Assumption("A-airy", "The mirrors are plane, parallel and identical, they absorb nothing, the light is a plane monochromatic wave at normal incidence, and the transmission is "
                              "the multiple-beam (Airy) sum 1/(1 + F sin^2(phi)) with F = 4R/(1 - R)^2 and phi = 2 pi nu L / c.", "modelling", ("Rm", "L", "c")),
         Assumption("A-gap", "The space between the mirrors is air with a refractive index of one, and its width is the thickness of the spacer.", "boundary_condition", ("L",))),
        _spec("An air-spaced Fabry-Perot etalon has two identical plane mirrors, each of power reflectance {Rm}, held parallel by a spacer between them; the mirrors absorb nothing. When "
              "today's session begins the spacer is {L} mm thick, and the refractive index of the air between the mirrors is one. A plane monochromatic wave falls on the etalon at "
              "normal incidence, the transmission peaks have the shape that the multiple-beam sum of the waves gives, and the speed of light in vacuum is {c} km/s.",
              "What is the full width, in frequency, of one transmission peak of the etalon at half of its maximum height, counting every shim in the spacer?",
              "full width of a transmission peak at half maximum", "MHz",
              "A separate etalon B in another laboratory has peaks {v} {u} wide, but it is unrelated to this etalon.",
              "A reference etalon B has peaks {v} {u} wide.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the transmission.", "W", equivalent="GHz"),
        ("L", 1.3), _solve_etalon_peak_width, 3,
        "the Airy transmission 1/(1 + F sin^2(phi)), with its half-maximum found as the root of T minus one half on the rising side of a peak, instead of the closed form with the "
        "arcsine of (1 - R)/(2 sqrt(R))",
        solver_rel_tol=1e-9,
        instances=({"c": 299800.0, "L": 5.0, "Rm": 0.90}, {"c": 299800.0, "L": 4.0, "Rm": 0.85}, {"c": 299800.0, "L": 6.0, "Rm": 0.95}, {"c": 299800.0, "L": 8.0, "Rm": 0.80}))


def s469_two_beam_brightest_point() -> Structure:
    return Structure(
        "S469", "Intensity at the brightest point of the fringes of two beams, one of them passing filter glass", "optics",
        "two_coherent_beams_unequal_intensity_brightest_point_absorbing_glass_thickened",
        (_in("I1", "intensity", "W/m^2", "intensity of beam 1 at the screen", 40.0, (10.0, 100.0)),
         _in("I2", "intensity", "W/m^2", "intensity beam 2 would have at the screen without the filter glass", 160.0, (50.0, 300.0)),
         _in("alpha", "absorption_coefficient", "1/mm", "absorption coefficient of the filter glass for the light", 0.15, (0.1, 0.3)),
         _in("t", "length", "mm", "thickness of the filter glass in beam 2 when today's session begins", 6.0, (2.0, 12.0)),
         _co("x", "optical_depth", "1", "optical depth of the filter glass, the absorption coefficient times the thickness", "alpha*t"),
         _co("Tr", "transmittance", "1", "fraction of the intensity of beam 2 that the filter glass transmits", "exp(-x)"),
         _co("I2f", "intensity", "W/m^2", "intensity of beam 2 at the screen after the filter glass", "I2*Tr"),
         _co("Im", "intensity", "W/m^2", "intensity at the brightest point of the fringe pattern", "(sqrt(I1) + sqrt(I2f))**2")),
        "Im",
        (Assumption("A-coherent", "The two beams come from one laser and are linearly polarised in the same direction; their paths differ in length by so little compared with the "
                                  "coherence length of the laser that they are treated as fully coherent, and each is uniform over the overlap.", "modelling", ("I1", "I2")),
         Assumption("A-glass", "The filter glass has plane parallel faces perpendicular to beam 2 and absorbs it according to exp(-alpha z); reflection at its faces and the small extra "
                               "optical path in it are ignored, and the fringes include a point where the two fields are in phase.", "boundary_condition", ("alpha", "t"))),
        _spec("A beam from a laser is split into two beams, which are brought together again on a screen, where they overlap and form fringes. The first beam reaches the screen with an intensity "
              "of {I1} W/m². The second beam would reach it with an intensity of {I2} W/m² if it passed no glass, but it passes a slab of absorbing filter glass with plane parallel faces, "
              "perpendicular to the beam; the glass absorbs the light with an absorption coefficient of {alpha} per millimetre, and when today's session begins the slab is {t} mm "
              "thick. Reflection at its faces and the small extra optical path in it are ignored. The two beams are linearly polarised in the same direction and uniform over the overlap, "
              "and their paths differ in length by only a few centimetres, which is so much shorter than the coherence length of the laser that the two beams are treated as fully coherent.",
              "What is the intensity at the brightest point of the fringe pattern, counting all of the filter glass that the second beam passes?",
              "intensity at the brightest point of the fringe pattern", "W/m^2",
              "A separate screen B in another laboratory has a brightest point of {v} {u}, but it is unrelated to this screen.",
              "A reference screen B has a brightest point of {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the interference.", "Hz"),
        ("t", 1.5), _solve_two_beam_brightest, 4,
        "beam 2 followed through the glass by integrating dI/dz = -alpha I, and the maximum over the relative phase of the sum of the two fields found with a bounded search, "
        "instead of the closed form (sqrt(I1) + sqrt(I2 exp(-alpha t))) squared",
        solver_rel_tol=1e-8,
        instances=({"I1": 40.0, "I2": 160.0, "alpha": 0.15, "t": 6.0}, {"I1": 25.0, "I2": 90.0, "alpha": 0.20, "t": 5.0},
                   {"I1": 60.0, "I2": 200.0, "alpha": 0.12, "t": 8.0}, {"I1": 30.0, "I2": 120.0, "alpha": 0.18, "t": 4.0}))


def s470_michelson_gas_cell_fringes() -> Structure:
    return Structure(
        "S470", "Number of fringes counted while a gas cell in one arm of a Michelson interferometer is filled", "optics",
        "michelson_gas_cell_fringe_count_refractive_index_proportional_to_density_cell_lengthened",
        (_in("lam", "length", "nm", "wavelength of the light in vacuum", 589.0, (450.0, 700.0)),
         _in("L", "length", "cm", "length of the gas cell when today's session begins", 10.0, (5.0, 30.0)),
         _in("d0", "refractive_index_excess", "1", "amount by which the refractive index of the gas exceeds one at the standard conditions", 0.000293, (0.0001, 0.0006)),
         _in("P", "pressure", "kPa", "pressure to which the cell is filled", 80.0, (20.0, 101.0)),
         _in("T", "temperature", "K", "temperature of the gas in the cell", 293.0, (270.0, 320.0)),
         _in("p0", "pressure", "kPa", "pressure at the standard conditions, a stated constant", 101.325, (101.0, 101.5), provenance="assumed"),
         _in("T0", "temperature", "K", "temperature at the standard conditions, a stated constant", 273.15, (273.0, 274.0), provenance="assumed"),
         _co("rr", "ratio", "1", "density of the gas in the cell relative to its density at the standard conditions", "(P/p0)*(T0/T)"),
         _co("dn", "refractive_index_excess", "1", "amount by which the refractive index of the gas in the cell exceeds one", "d0*rr"),
         _co("ph", "length", "μm", "extra round-trip optical path in the filled cell over the evacuated cell", "2*L*dn"),
         _co("N", "count", "1", "number of fringes that pass the detector while the cell fills", "ph/lam")),
        "N",
        (Assumption("A-gas", "The amount by which the refractive index exceeds one is proportional to the density of the gas, and the gas follows the ideal-gas law; the cell is evacuated "
                             "before it is filled, so that its refractive index is one at the start.", "modelling", ("d0", "P", "T")),
         Assumption("A-std", "The standard conditions are the stated pressure and temperature, which are constants.", "modelling", ("p0", "T0")),
         Assumption("A-count", "The light crosses the length of the cell twice, to the end mirror and back, the windows are plane and parallel and nothing else in the interferometer "
                               "changes, and fractions of a fringe are counted.", "boundary_condition", ("L", "lam"))),
        _spec("One arm of a Michelson interferometer holds a gas cell of length {L} cm when today's session begins; the windows of the cell are plane and parallel, and the light passes "
              "along the cell twice, to the end mirror and back. The cell is first evacuated, so that its refractive index is one, and is then filled slowly with a gas to a pressure of "
              "{P} kPa at a temperature of {T} K, while the fringes that pass the detector are counted, fractions of a fringe included. At the standard conditions of {T0} K and {p0} kPa "
              "the refractive index of the gas exceeds one by {d0}; the amount by which it exceeds one is proportional to the density of the gas, which follows the ideal-gas law. The "
              "light has a wavelength of {lam} nm in vacuum, and nothing else in the interferometer changes while the cell fills.",
              "How many fringes pass the detector while the cell fills, counting every section of cell in the arm?",
              "number of fringes that pass the detector", "1",
              "A separate interferometer B in another laboratory counts {v} fringes, but it is unrelated to this interferometer.",
              "A reference interferometer B counts {v} fringes.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the interference.", "W", formats={"p0": ".6g", "T0": ".5g"}),
        ("L", 1.5), _solve_michelson_gas_fringes, 7,
        "the refractive index from the number density of an ideal gas, p over k T, against the number density at the standard conditions, and the count as the extra round-trip optical "
        "path over the wavelength, instead of the closed form with the pressure and temperature ratios",
        solver_rel_tol=1e-9,
        instances=({"lam": 589.0, "L": 10.0, "d0": 0.000293, "P": 80.0, "T": 293.0, "p0": 101.325, "T0": 273.15},
                   {"lam": 633.0, "L": 15.0, "d0": 0.00045, "P": 60.0, "T": 300.0, "p0": 101.325, "T0": 273.15},
                   {"lam": 546.0, "L": 8.0, "d0": 0.000293, "P": 95.0, "T": 285.0, "p0": 101.325, "T0": 273.15},
                   {"lam": 500.0, "L": 20.0, "d0": 0.00022, "P": 40.0, "T": 310.0, "p0": 101.325, "T0": 273.15}))


ALL = (s461_single_slit_central_band, s462_oil_wedge_first_dark_fringe, s463_sugar_tube_analyser_power, s464_biprism_fringe_width, s465_lloyd_mirror_first_bright_fringe,
       s466_grating_resolution, s467_coating_longest_minimum, s468_etalon_peak_width, s469_two_beam_brightest_point, s470_michelson_gas_cell_fringes)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S461": "introductory", "S462": "introductory", "S463": "introductory", "S464": "intermediate", "S465": "intermediate",
    "S466": "upper-university", "S467": "intermediate", "S468": "upper-university", "S469": "upper-university", "S470": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S461": _plan(
        "S461",
        "The first dark minimum of a single slit lies where the path difference across the slit is one wavelength, at the small angle lambda over a; the central band is twice as wide "
        "as the distance of that minimum from the axis. Find the angle, then the width.",
        {"th": ("Angle of the first minimum, th = lam/a", "The first minimum of the far-field pattern of a slit of width a has a sine of the angle equal to lambda over a, which for small angles is the angle."),
         "W": ("Width of the central band, W = 2 L th", "The two first minima lie at the height L tan(th), which is L th for small angles, on either side of the axis.")},
        "A longer rail spreads the same angular pattern over a wider screen, so the central band grows in proportion to the length of the rail."),
    "S462": _plan(
        "S462",
        "The oil between the plates is a wedge of angle h over Lw. A wave reflected at the top face of the oil changes phase by half a wavelength and the wave reflected at the bottom "
        "face does not, so the edge is dark and the next dark fringe is where the round trip through the oil is one wavelength. Find the wedge angle, then the distance.",
        {"th": ("Wedge angle between the plates, th = h/Lw", "The plates touch at the edge and are h apart at the distance Lw, so for small angles the angle between them is h over Lw."),
         "x": ("Distance of the first dark fringe, x = lam/(2 n th)", "At the distance x the oil is x th thick, the extra path of the second wave is 2 n x th, and with one half-wave change the dark fringes are where that path is a whole number of wavelengths in vacuum; the first beyond the edge has one.")},
        "A thicker stack of foils makes the wedge steeper, so the fringes crowd closer to the edge."),
    "S463": _plan(
        "S463",
        "The plane of polarisation is turned by the rotatory power times the length of solution, and the ideal analyser, parallel to the starting plane, passes the fraction cos squared "
        "of that angle (Malus's law). Find the angle, then the power.",
        {"ang": ("Angle turned by the plane of polarisation, ang = r L", "The solution turns the plane steadily in one sense, so the angle at the analyser is the rotation per centimetre times the length of tube."),
         "P": ("Power passed, P = P0 cos^2(ang)", "The component of the field along the analyser axis is cos(ang) times the field, and the power is the square of it times the entering power.")},
        "A longer tube turns the plane farther from the analyser axis, so less power passes, as long as the total turn stays below a right angle."),
    "S464": _plan(
        "S464",
        "Each half of the thin biprism deflects the light towards the axis by (n - 1) times its refracting angle, so the slit seems to have two virtual sources a distance 2 a times "
        "that angle apart, and the fringes are those of two sources seen on a screen a + b from them. Find the deflection, the separation, then the fringe width.",
        {"dev": ("Deflection of each half, dev = (n - 1) alpha", "The deviation of a thin prism of small angle alpha and index n is (n - 1) alpha."),
         "d": ("Separation of the virtual sources, d = 2 a dev", "Each half of the biprism makes the slit seem displaced by a dev to its own side, so the two virtual sources are 2 a dev apart."),
         "beta": ("Fringe width, beta = lam (a + b)/d", "Two sources a distance d apart seen on a screen the distance a + b away give fringes lambda (a + b) over d apart.")},
        "A longer run from the slit to the biprism moves the virtual sources farther apart, so the fringes narrow towards lambda over 2 (n - 1) alpha."),
    "S465": _plan(
        "S465",
        "The light that reaches the screen directly and the light reflected from the mirror behave like light from the slit and from its image below the mirror, 2 h apart, with an extra "
        "half-wave change on reflection. Find the separation, the fringe spacing, then the height of the first bright fringe, which is half a spacing above the mirror.",
        {"sep": ("Separation of the slit and its image, sep = 2 h", "The image of a slit at the height h above the mirror lies h below it, so the two are 2 h apart."),
         "sp": ("Fringe spacing, sp = lam D/sep", "Two sources a distance sep apart seen on a screen D away give fringes lambda D over sep apart."),
         "y1": ("Height of the first bright fringe, y1 = sp/2", "The half-wave change on reflection makes the surface of the mirror dark, so the first bright fringe is half a spacing above it.")},
        "A thicker stack of shims raises the slit, so the fringes crowd closer to the surface of the mirror."),
    "S466": _plan(
        "S466",
        "The resolving power of a grating is the order times the number of rulings that are lit, and two lines are just resolved when their difference is the wavelength over that "
        "resolving power. Find the spacing of the rulings, the number lit, the resolving power, then the difference.",
        {"d": ("Spacing of the rulings, d = 1/rho", "The spacing is the reciprocal of the number of rulings per unit length."),
         "N": ("Number of rulings lit, N = w/d", "The strip is w wide across the rulings and the beam floods all of it, so w over d rulings are lit."),
         "Rp": ("Resolving power, Rp = m N", "The maximum of order m of N rulings is as narrow as 1/(mN) of the wavelength, so the resolving power is mN."),
         "dl": ("Smallest resolved difference, dl = lam/Rp", "Two lines are just resolved when the maximum of one falls on the first minimum of the other, which is a difference of lambda over the resolving power.")},
        "A wider uncovered strip lights more rulings, so lines closer together are resolved."),
    "S467": _plan(
        "S467",
        "The wave reflected at the glass has travelled an extra round trip through the coating, of optical path 2 n t, and both reflections change phase by half a wavelength, so the "
        "reflected light is a minimum when that extra path is half a wavelength; the longest such wavelength has exactly half a wavelength in the extra path. Find the optical "
        "thickness, the extra path, then the wavelength.",
        {"oo": ("Optical thickness, oo = nf t", "The light crosses the coating of thickness t and index nf, an optical path of nf t."),
         "rt": ("Extra optical path, rt = 2 oo", "The light reflected at the glass crosses the coating twice more than the light reflected at the front."),
         "lam": ("Longest wavelength of minimum reflection, lam = 2 rt", "The two reflected waves cancel when the extra path is half a wavelength in vacuum, so the longest such wavelength is twice the extra path.")},
        "A thicker coating moves the minimum to a longer wavelength, in proportion to its optical thickness."),
    "S468": _plan(
        "S468",
        "The Airy transmission falls to half of its peak where sin squared of the half-phase is one over the coefficient of finesse; that half-phase, converted to frequency by the free "
        "spectral range, gives the half width, and the full width is twice it. Find the free spectral range, the quantity one over the square root of the coefficient of finesse, "
        "the half-phase, then the full width.",
        {"fsr": ("Free spectral range, fsr = c/(2 L)", "Successive peaks are where the round-trip phase differs by 2 pi, which is a frequency step of c over twice the gap."),
         "bnd": ("Reflectance quantity, bnd = (1 - R)/(2 sqrt(R))", "This is one over the square root of the coefficient of finesse 4R/(1 - R)^2."),
         "ph": ("Half-phase at half maximum, ph = asin(bnd)", "The transmission is one half where sin(phi) equals one over the square root of the coefficient of finesse."),
         "dnu": ("Full width, dnu = 2 fsr ph/pi", "A change of the half-phase of pi is one free spectral range, so the half width in frequency is fsr times ph over pi, and the full width is twice that.")},
        "A thicker spacer packs the peaks closer together and makes each of them narrower in proportion."),
    "S469": _plan(
        "S469",
        "The filter glass reduces the intensity of beam 2 by the factor exp(-alpha t). The two coherent, equally polarised beams add as fields, so at the brightest point their amplitudes "
        "add. Find the optical depth, the transmittance, the intensity of beam 2 at the screen, then the brightest intensity.",
        {"x": ("Optical depth, x = alpha t", "The intensity falls as exp(-alpha z) along the glass, so the total exponent is alpha times the thickness."),
         "Tr": ("Transmittance, Tr = exp(-x)", "The fraction of the intensity that the glass transmits is the exponential of minus the optical depth."),
         "I2f": ("Intensity of beam 2 at the screen, I2f = I2 Tr", "The transmitted fraction of the intensity that beam 2 would have without the glass."),
         "Im": ("Brightest intensity, Im = (sqrt(I1) + sqrt(I2f))^2", "At the brightest point the fields are in phase, so the amplitudes add, and the intensity is the square of the sum of the square roots.")},
        "A thicker slab weakens beam 2, so the brightest point falls towards the intensity of beam 1 alone."),
    "S470": _plan(
        "S470",
        "The refractive index of the gas exceeds one by an amount proportional to its density, which follows the pressure and the temperature; the light crosses the cell twice, so the "
        "extra round-trip optical path is 2 L times that excess, and each wavelength of it is one fringe. Find the density ratio, the excess of the index, the extra path, then the count.",
        {"rr": ("Density ratio, rr = (P/p0)(T0/T)", "For an ideal gas the density is proportional to the pressure and inversely proportional to the temperature."),
         "dn": ("Excess of the refractive index, dn = d0 rr", "The excess is proportional to the density, so it is the excess at the standard conditions times the density ratio."),
         "ph": ("Extra round-trip optical path, ph = 2 L dn", "The light crosses the cell twice, and in each crossing the gas adds L times the excess of the index to the optical path."),
         "N": ("Number of fringes, N = ph/lam", "Each wavelength of extra optical path moves the pattern by one fringe.")},
        "A longer cell adds optical path in proportion to its length, so more fringes pass."),
}
