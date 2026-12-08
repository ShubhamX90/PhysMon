"""M500 phase 4, batch b06: ten new DECOY-v2 structures S451 to S460 in optics (the subject distance for a lens on extension tubes, the diameter of the
Sun's image in a pinhole box, the shift of the focus caused by filter glass in a converging beam, the total magnification of a compound microscope, the
pulse spreading of a step-index fibre, the distance from the first lens to the focus of a pair of lenses held apart by a spacer ring, the image distance of a thick plano-convex
lens, the print width of a darkroom enlarger, the height of a ray in a graded-index rod, the spherical aberration that a cover glass adds to a focused
beam), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b05.py`: a typed graph of input and computed nodes, an
independently coded numeric solver (ray-transfer matrices with a root finder for the image condition; a ray traced to the screen of a pinhole box; the
path of the steepest guided ray found from the condition for total internal reflection; an integration of the paraxial ray equation of a graded-index
rod; exact Snell refraction of a marginal ray), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition
(thin lenses, paraxial rays, the refractive indices and the surrounding air, the sign convention where it matters, which ray is meant) is stated in the base
context; the role quantities of the v2.1 specs are in `roles_m250p4_b06.py`. No numeral appears in a context except as an input node.

Geometric optics is the topic: thick lenses, instruments, fibres and aberration estimates. The batch avoids the programs of S301 (the sideways shift of a ray
across a plate), S302 (the apparent depth under two layers), S303 (the disc of light above a lamp under water), S304 (a lens with a plane mirror behind it),
S305 (the deviation of a prism), S64 (the image of two thin lenses), S65 (the acceptance angle of a fibre), S234 (the transit time of a pulse along a rod)
and S20 (the image distance of a thin lens).

Units that `dimensions.py` does not list are registered below, once, before any node is built (none are needed in this batch).

Level: S451, S452, S453 introductory; S454, S455, S456 intermediate (three relations); S457, S458, S459, S460 upper-university.
Relations (computed nodes): S451 2, S452 2, S453 2, S454 3, S455 3, S456 3, S457 4, S458 4, S459 4, S460 5.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _gap(length):
    return np.array([[1.0, length], [0.0, 1.0]])


def _lens(focal):
    return np.array([[1.0, 0.0], [-1.0 / focal, 1.0]])


def _solve_extension_tube_subject(f, e):
    # Ray-transfer matrices of the object gap, the thin lens and the gap to the sensor (the lens-to-sensor distance is the focal length plus the tubes); the subject
    # distance is the root of the B element, which vanishes when the sensor is conjugate to the subject.
    v = f + e
    return float(brentq(lambda u: float((_gap(v) @ _lens(f) @ _gap(u))[0, 1]), f * (1.0 + 1e-9), 1.0e6 * (f + v), xtol=1e-15, rtol=1e-14))


def _solve_pinhole_image(theta, length):
    # The rays from the two limbs of the Sun's disc go straight through the pinhole at the origin; each is followed to the plane of the screen and the distance between
    # the two points where they cross it is the diameter of the image.
    half = theta / 2.0
    upper = np.array([math.cos(half), math.sin(half)])
    lower = np.array([math.cos(half), -math.sin(half)])
    return float(abs(upper[1] * (length / upper[0]) - lower[1] * (length / lower[0])))


def _solve_filter_glass_shift(t, n):
    # A parallel beam leaves a thin lens of focal length one tenth of a metre (a length that the solver chooses itself) and crosses a plate that starts three centimetres
    # behind it. In reduced distances the plate counts as t/n of air, and the image is where the height of the ray vanishes; the shift is the physical lens-to-image
    # distance minus the focal length.
    focal, gap = 0.1, 0.03

    def height(s2):
        return float((_gap(gap + t / n + s2) @ _lens(focal) @ np.array([1.0, 0.0]))[0])

    s2 = brentq(height, 0.0, 10.0 * focal, xtol=1e-16, rtol=1e-14)
    return float(gap + t + s2 - focal)


def _solve_microscope_magnification(fo, fe, tube, near):
    # Ray-transfer matrices of the object gap, the objective, the lens separation and the eyepiece. The object distance is the root of the D element (all rays from one
    # point of the object leave parallel, so that the final image is at infinity); the angle of the emergent rays is then the C element times the height of the object,
    # compared with the angle height/near that the unaided eye sees.
    separation = fo + tube + fe

    def system(u):
        return _lens(fe) @ _gap(separation) @ _lens(fo) @ _gap(u)

    u = brentq(lambda x: float(system(x)[1, 1]), fo * (1.0 + 1e-9), 3.0 * fo, xtol=1e-15, rtol=1e-14)
    return float(abs(system(u)[1, 0]) * near)


def _solve_fibre_spread(length, n1, step, speed):
    # The steepest guided ray makes the angle alpha with the axis at which its angle of incidence on the cladding, 90 degrees minus alpha, just meets n1 sin(incidence)
    # = n2, found with a root finder; each ray covers the fibre along a path length/cos(alpha) at the speed c/n1, and the spread is the later arrival minus the arrival of
    # the ray along the axis.
    n2 = n1 - step
    alpha = brentq(lambda a: n1 * math.cos(a) - n2, 0.0, 0.5 * math.pi, xtol=1e-16, rtol=1e-14)
    return float(length * n1 / (speed * math.cos(alpha)) - length * n1 / speed)


def _solve_doublet_back_focus(f1, f2, spacing):
    # A parallel ray at unit height is followed through the first lens, the spacer and the second lens; the distance behind the second lens at which it meets the axis is
    # minus its height over its slope, and the focus lies that far beyond the second lens, which is one spacing behind the first.
    height, slope = _lens(f2) @ _gap(spacing) @ _lens(f1) @ np.array([1.0, 0.0])
    return float(spacing - height / slope)


def _solve_plano_convex_image(radius, n, u, t):
    # Ray-transfer matrices in reduced angles: the object gap in air, the curved face (air to glass), the glass counted as t/n of air, the flat face (no power) and a gap
    # in air to the image, which is where the B element vanishes.
    curved = np.array([[1.0, 0.0], [-(n - 1.0) / radius, 1.0]])

    def system(s):
        return _gap(s) @ _gap(t / n) @ curved @ _gap(u)

    return float(brentq(lambda s: float(system(s)[0, 1]), 0.0, 100.0 * (u + radius), xtol=1e-15, rtol=1e-14))


def _solve_enlarger_print(focal, distance, width):
    # Ray-transfer matrices of the object gap, the thin lens and the gap to the baseboard, with the two gaps adding up to the carrier-to-baseboard distance. The lens
    # position is the root of the B element that lies nearer the negative (the position that enlarges); the magnification is the A element, and the print is that many
    # times the width of the negative.
    def system(u):
        return _gap(distance - u) @ _lens(focal) @ _gap(u)

    u = brentq(lambda x: float(system(x)[0, 1]), focal * (1.0 + 1e-9), 0.5 * distance, xtol=1e-15, rtol=1e-14)
    return float(abs(system(u)[0, 0]) * width)


def _solve_grin_rod_height(gradient, y0, slope0, length):
    # An integration of the paraxial ray equation d2y/dz2 = -g^2 y along the rod from the entry height and slope, instead of the closed form with the cosine and the sine.
    solution = solve_ivp(lambda z, y: [y[1], -gradient ** 2 * y[0]], (0.0, length), [y0, slope0], rtol=1e-12, atol=1e-16, method="DOP853")
    return float(solution.y[0][-1])


def _solve_cover_glass_aberration(thickness, n, aperture):
    # Exact Snell refraction of the marginal ray (sine of its angle in air equal to the numerical aperture) and of a ray at a tiny angle (a paraxial ray that the solver
    # chooses itself): for each, the glass moves the point where the ray meets the axis back by t (1 - tan(refracted)/tan(incident)); the aberration is the difference.
    def shift(sine):
        incident = math.asin(sine)
        refracted = math.asin(sine / n)
        return thickness * (1.0 - math.tan(refracted) / math.tan(incident))

    return float(shift(aperture) - shift(1.0e-5))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s451_extension_tube_subject_distance() -> Structure:
    return Structure(
        "S451", "Distance of the subject in sharp focus for a lens on a stack of extension tubes", "optics",
        "thin_lens_on_extension_tubes_subject_distance_from_infinity_setting_tubes_lengthened",
        (_in("f", "length", "mm", "focal length of the lens", 50.0, (35.0, 200.0)),
         _in("e", "length", "mm", "total length of the extension tubes when today's session begins", 20.0, (5.0, 60.0)),
         _co("v", "length", "mm", "distance from the lens to the sensor", "f + e"),
         _co("u", "length", "mm", "distance from the lens to the subject in sharp focus", "v*f/(v - f)")),
        "u",
        (Assumption("A-thin", "The lens is thin and works with paraxial rays, the sensor is flat and perpendicular to the axis of the lens, the tubes contain no glass, and "
                              "the air has a refractive index of one.", "modelling", ("f", "e")),
         Assumption("A-infinity", "The focusing ring stays at its infinity mark and is not turned, so that the lens-to-sensor distance is the focal length plus the total "
                                  "length of the extension tubes.", "boundary_condition", ("e",))),
        _spec("A camera lens of focal length {f} mm is mounted on a camera body through a stack of extension tubes, which are hollow rings that only add spacing between "
              "the lens and the flat sensor of the body. When today's session begins, the extension tubes have a total length of {e} mm. The focusing ring of the lens stays "
              "at its infinity mark, where the lens would be exactly one focal length from the sensor with no tube in place, and it is not turned again. The lens is thin, "
              "the rays are paraxial, the sensor is perpendicular to the axis of the lens, the tubes contain no glass, and the lens-to-sensor distance is the focal length "
              "plus the total length of the tubes.",
              "How far in front of the lens is the subject that is in sharp focus on the sensor, counting every extension tube between the lens and the camera body?",
              "distance from the lens to the subject in sharp focus", "mm",
              "A separate lens B in another laboratory has a subject {v} {u} away, but it is unrelated to this lens.",
              "A reference lens B has a subject {v} {u} away.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="cm"),
        ("e", 1.3), _solve_extension_tube_subject, 2,
        "ray-transfer matrices of the object gap, the thin lens and the gap to the sensor, with the subject distance found as the root of the B element, instead of the "
        "closed form v f over v minus f",
        solver_rel_tol=1e-9,
        instances=({"f": 50.0, "e": 20.0}, {"f": 100.0, "e": 35.0}, {"f": 35.0, "e": 12.0}, {"f": 135.0, "e": 60.0}))


def s452_pinhole_box_sun_image() -> Structure:
    return Structure(
        "S452", "Diameter of the image of the Sun on the screen of a pinhole box", "optics",
        "pinhole_camera_solar_image_diameter_angular_size_times_depth_box_lengthened",
        (_in("th", "angle", "deg", "angle that the disc of the Sun subtends at the pinhole", 0.53, (0.50, 0.56)),
         _in("L", "length", "cm", "distance from the pinhole to the screen when today's session begins", 60.0, (40.0, 150.0)),
         _co("hf", "angle", "deg", "half of the angle that the Sun subtends", "th/2"),
         _co("D", "length", "mm", "diameter of the image of the Sun on the screen", "2*L*tan(hf)")),
        "D",
        (Assumption("A-point", "The pinhole is small enough to be treated as a point, light travels in straight lines, and the sunlight is a bundle of rays from the whole "
                               "disc of the Sun.", "modelling", ("th", "L")),
         Assumption("A-screen", "The screen is flat and perpendicular to the line from the pinhole to the centre of the Sun's disc.", "boundary_condition", ("L",))),
        _spec("Sunlight falls through a tiny pinhole in the front of a closed cardboard box, and an image of the Sun forms on a flat white screen at the back of the box, "
              "perpendicular to the line through the pinhole and the centre of the Sun's disc. When today's session begins, the distance from the pinhole to the screen is "
              "{L} cm. The disc of the Sun subtends an angle of {th} degrees at the pinhole. The pinhole is small enough to be treated as a point, light travels in straight "
              "lines, and the sunlight is a bundle of rays from the whole disc of the Sun.",
              "What is the diameter of the image of the Sun on the screen, counting every section of the box between the pinhole and the screen?",
              "diameter of the image of the Sun on the screen", "mm",
              "A separate box B in another laboratory shows an image {v} {u} across, but it is unrelated to this box.",
              "A reference box B shows an image {v} {u} across.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="cm"),
        ("L", 1.3), _solve_pinhole_image, 2,
        "the rays from the two limbs of the Sun's disc followed through the pinhole to the plane of the screen, and the distance between their points on it, instead of "
        "twice the length times the tangent of the half-angle",
        solver_rel_tol=1e-9,
        instances=({"th": 0.53, "L": 60.0}, {"th": 0.52, "L": 45.0}, {"th": 0.54, "L": 90.0}, {"th": 0.53, "L": 120.0}))


def s453_filter_glass_focus_shift() -> Structure:
    return Structure(
        "S453", "Distance by which filter glass in a converging beam moves the sharp image back", "optics",
        "plane_parallel_plate_in_converging_beam_paraxial_focus_shift_glass_thickened",
        (_in("t", "length", "mm", "thickness of the filter glass in the beam when today's session begins", 4.0, (1.0, 12.0)),
         _in("n", "refractive_index", "1", "refractive index of the filter glass", 1.52, (1.45, 1.6)),
         _co("ta", "length", "mm", "thickness of air that is equivalent to the glass for the converging beam", "t/n"),
         _co("s", "length", "mm", "distance by which the sharp image is farther from the lens than it would be with no glass", "t - ta")),
        "s",
        (Assumption("A-paraxial", "The rays of the converging beam make only small angles with the axis, so that sine, tangent and angle are equal, and the air has a "
                                  "refractive index of one.", "modelling", ("t", "n")),
         Assumption("A-flat", "The filter glass is a stack of parallel-sided plates perpendicular to the axis of the beam, all of the same glass and all lying between the "
                              "lens and the sensor.", "boundary_condition", ("t",))),
        _spec("A thin lens focuses the light of a distant subject on a flat sensor that is perpendicular to the axis of the lens. Between the lens and the sensor lies flat "
              "filter glass, in parallel-sided plates of refractive index {n} that are perpendicular to the axis, so that the converging beam passes straight through them. "
              "When today's session begins, the filter glass in the beam is {t} mm thick, measured along the axis. The air has a refractive index of one, the rays make only "
              "small angles with the axis, and the sensor is moved until the image on it is sharp.",
              "By how much farther from the lens is the sensor than it would be with no glass in the beam, counting every plate of filter glass in the beam?",
              "distance by which the sharp image is farther from the lens than it would be with no glass", "mm",
              "A separate lens B in another laboratory moves its image back by {v} {u}, but it is unrelated to this lens.",
              "A reference lens B moves its image back by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="μm"),
        ("t", 1.3), _solve_filter_glass_shift, 2,
        "a parallel beam followed through a thin lens, a gap, the glass counted as t/n of air in reduced distances and a root-found gap to the image, with the shift read as "
        "the physical lens-to-image distance minus the focal length, instead of t minus t over n",
        solver_rel_tol=1e-9,
        instances=({"t": 4.0, "n": 1.52}, {"t": 6.0, "n": 1.5}, {"t": 3.0, "n": 1.46}, {"t": 8.0, "n": 1.58}))


def s454_microscope_total_magnification() -> Structure:
    return Structure(
        "S454", "Total angular magnification of a compound microscope with its final image at infinity", "optics",
        "compound_microscope_tube_length_over_focal_length_times_near_point_over_eyepiece_focal_length_tube_lengthened",
        (_in("fo", "length", "mm", "focal length of the objective", 4.0, (2.0, 16.0)),
         _in("fe", "length", "mm", "focal length of the eyepiece", 25.0, (10.0, 40.0)),
         _in("Lt", "length", "mm", "distance from the rear focal point of the objective to the front focal point of the eyepiece when today's session begins", 160.0,
             (100.0, 260.0)),
         _in("Dn", "length", "mm", "least distance of distinct vision of the observer, a stated constant", 250.0, (240.0, 260.0)),
         _co("Mo", "magnification", "1", "lateral magnification of the objective", "Lt/fo"),
         _co("Me", "magnification", "1", "angular magnification of the eyepiece", "Dn/fe"),
         _co("M", "magnification", "1", "total angular magnification of the microscope", "Mo*Me")),
        "M",
        (Assumption("A-thin", "The objective and the eyepiece are thin lenses working with paraxial rays, and the specimen is a small flat object perpendicular to the axis.",
                    "modelling", ("fo", "fe")),
         Assumption("A-infinity", "The specimen is placed so that the final image is at infinity, and the total magnification is the angle of the emergent rays divided by "
                                  "the angle that the specimen subtends at the least distance of distinct vision.", "boundary_condition", ("Lt", "Dn"))),
        _spec("A compound microscope has an objective of focal length {fo} mm and an eyepiece of focal length {fe} mm, both thin lenses fixed in the two ends of a draw tube on one axis. The specimen is a small "
              "flat object perpendicular to the axis, and it is placed so that the final image is at infinity, for an observer with a relaxed eye. When today's session begins, "
              "the distance from the rear focal point of the objective to the front focal point of the eyepiece is {Lt} mm. The observer's least distance of distinct vision "
              "is {Dn} mm, and the rays are paraxial.",
              "What is the total angular magnification of the microscope, the angle subtended by the final image divided by the angle that the specimen subtends at the least "
              "distance of distinct vision, counting every section of tube between the two focal points?",
              "total angular magnification of the microscope", "1",
              "A separate microscope B in another laboratory has a total magnification of {v}, but it is unrelated to this microscope.",
              "A reference microscope B has a total magnification of {v}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W"),
        ("Lt", 1.3), _solve_microscope_magnification, 4,
        "ray-transfer matrices of the object gap, the objective, the lens separation and the eyepiece, with the object distance found as the root of the D element and the "
        "magnification read from the C element, instead of the product of tube length over objective focal length and near point over eyepiece focal length",
        solver_rel_tol=1e-9,
        instances=({"fo": 4.0, "fe": 25.0, "Lt": 160.0, "Dn": 250.0}, {"fo": 8.0, "fe": 20.0, "Lt": 170.0, "Dn": 250.0}, {"fo": 2.5, "fe": 30.0, "Lt": 150.0, "Dn": 250.0},
                   {"fo": 10.0, "fe": 12.5, "Lt": 180.0, "Dn": 250.0}))


def s455_fibre_pulse_spreading() -> Structure:
    return Structure(
        "S455", "Spreading in time of a pulse in a step-index fibre between the axial ray and the slowest guided ray", "optics",
        "step_index_fibre_intermodal_delay_axial_against_critical_ray_fibre_lengthened",
        (_in("L", "length", "m", "length of the fibre when today's session begins", 250.0, (100.0, 2000.0)),
         _in("n1", "refractive_index", "1", "refractive index of the core", 1.48, (1.44, 1.52)),
         _in("dn", "refractive_index_step", "1", "amount by which the refractive index of the cladding is below that of the core", 0.02, (0.005, 0.03)),
         _in("c", "speed", "km/s", "speed of light in vacuum, a stated constant", 299800.0, (299000.0, 300000.0), provenance="assumed"),
         _co("t0", "time", "ns", "time taken by the ray along the axis", "L*n1/c"),
         _co("t1", "time", "ns", "time taken by the slowest guided ray, which just meets the condition for total reflection", "L*n1**2/(c*(n1 - dn))"),
         _co("dt", "time", "ns", "later arrival of the slowest guided ray than the ray along the axis", "t1 - t0")),
        "dt",
        (Assumption("A-meridional", "Only rays in a plane through the axis of the fibre are considered, the fibre is straight and has no loss, and each ray travels in straight "
                                    "lines in the core at the speed of light in the core.", "modelling", ("n1", "dn", "c")),
         Assumption("A-cone", "The source sends light into the end face at every angle that the fibre can guide, so that the slowest guided ray is the one that just meets the "
                              "condition for total reflection at the boundary with the cladding.", "boundary_condition", ("n1", "dn", "c"))),
        _spec("A straight step-index optical fibre has a core of refractive index {n1} surrounded by a cladding whose refractive index is lower than that of the core by {dn}. When today's session begins, the fibre "
              "is {L} m long. The end face of the fibre is in air, of refractive index one, and any angle of light outside the fibre is measured from the axis of the fibre. The end face of the fibre is lit by a light source that is wide enough to send light into the core at every angle that the fibre can guide, and a "
              "short pulse is sent in. The rays considered lie in a plane through the axis of the fibre and travel in straight lines in the core at the speed of light in the "
              "core, the fibre has no loss, and the speed of light in vacuum is {c} km/s.",
              "How much later does the pulse in the slowest guided ray, the ray that just stays totally reflected at the boundary with the cladding, reach the far end than "
              "the pulse in the ray along the axis, counting every length of fibre in the run?",
              "later arrival of the slowest guided ray than the ray along the axis", "ns",
              "A separate fibre B in another laboratory spreads its pulse by {v} {u}, but it is unrelated to this fibre.",
              "A reference fibre B spreads its pulse by {v} {u}.",
              "A separate rod B is {v} {u} long, but it plays no part in the transmission.", "m", equivalent="μs"),
        ("L", 1.3), _solve_fibre_spread, 4,
        "the steepest guided ray found as the root of n1 cos(alpha) = n1 - dn and the path length over cos(alpha) at the speed c/n1 for both rays, instead of the closed form "
        "L n1 over c times n1 over (n1 - dn) minus one",
        solver_rel_tol=1e-9,
        instances=({"L": 250.0, "n1": 1.48, "dn": 0.02, "c": 299800.0}, {"L": 320.0, "n1": 1.49, "dn": 0.015, "c": 299800.0},
                   {"L": 400.0, "n1": 1.46, "dn": 0.025, "c": 299800.0}, {"L": 500.0, "n1": 1.52, "dn": 0.02, "c": 299800.0}))


def s456_spaced_doublet_back_focus() -> Structure:
    return Structure(
        "S456", "Distance from the first lens to the focus for two thin lenses held apart by a spacer ring", "optics",
        "two_thin_lenses_separated_focus_distance_from_first_lens_parallel_beam_spacer_thickened",
        (_in("f1", "length", "mm", "focal length of the first lens", 40.0, (30.0, 80.0)),
         _in("f2", "length", "mm", "focal length of the second lens", 30.0, (20.0, 60.0)),
         _in("d", "length", "mm", "thickness of the spacer ring between the lenses when today's session begins", 5.0, (2.0, 12.0)),
         _co("P", "power", "1/m", "power of the pair of lenses", "1/f1 + 1/f2 - d/(f1*f2)"),
         _co("fe", "length", "mm", "effective focal length of the pair", "1/P"),
         _co("xf", "length", "mm", "distance from the first lens to the point where a parallel beam is brought to a focus", "d + fe*(1 - d/f1)")),
        "xf",
        (Assumption("A-thin", "Both lenses are thin, the rays are paraxial, the lenses share one axis, and the spacing of the lenses equals the thickness of the ring between "
                              "them.", "modelling", ("f1", "f2", "d")),
         Assumption("A-beam", "The beam from the distant source is parallel to the axis, enters the first lens and leaves through the second lens, and the ring is thin-walled "
                              "and blocks no ray of the beam.", "boundary_condition", ("d",))),
        _spec("Two thin converging lenses, of focal lengths {f1} mm and {f2} mm, share one axis and are held apart by a spacer ring, so that the distance between the lenses "
              "equals the thickness of the ring. When today's session begins, the spacer ring is {d} mm thick. A beam of parallel light from a distant source enters the first "
              "lens along the axis and leaves through the second lens. The rays are paraxial, and the ring is thin-walled and blocks no ray of the beam.",
              "How far behind the first lens does the beam come to a focus, counting every spacer ring between the lenses?",
              "distance from the first lens to the focus of the beam", "mm",
              "A separate pair of lenses B in another laboratory has a focus {v} {u} behind its first lens, but it is unrelated to these lenses.",
              "A reference pair of lenses B has a focus {v} {u} behind its first lens.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="cm"),
        ("d", 1.3), _solve_doublet_back_focus, 3,
        "a parallel ray followed through the first lens, the spacer and the second lens by ray-transfer matrices, with the focus where the ray meets the axis, instead of the "
        "closed form d plus f2 (f1 minus d) over f1 plus f2 minus d",
        solver_rel_tol=1e-9,
        instances=({"f1": 40.0, "f2": 30.0, "d": 5.0}, {"f1": 60.0, "f2": 45.0, "d": 8.0}, {"f1": 35.0, "f2": 25.0, "d": 3.0}, {"f1": 75.0, "f2": 50.0, "d": 10.0}))


def s457_plano_convex_image_distance() -> Structure:
    return Structure(
        "S457", "Distance behind the flat face at which a thick plano-convex lens forms the image of an object on its axis", "optics",
        "thick_plano_convex_lens_curved_face_first_paraxial_image_behind_flat_face_glass_thickened",
        (_in("Rc", "length", "mm", "radius of curvature of the curved face", 40.0, (25.0, 60.0)),
         _in("n", "refractive_index", "1", "refractive index of the glass", 1.52, (1.45, 1.6)),
         _in("u", "length", "mm", "distance of the object from the vertex of the curved face", 500.0, (500.0, 1000.0)),
         _in("t", "length", "mm", "thickness of the lens on the axis when today's session begins", 30.0, (10.0, 50.0)),
         _co("Vs", "power", "1/m", "power of the curved face, (n - 1)/Rc", "(n - 1)/Rc"),
         _co("v1", "length", "mm", "distance behind the curved face at which the image would form if the glass continued", "n/(Vs - 1/u)"),
         _co("sg", "length", "mm", "distance of that image beyond the flat back face, measured in the glass", "v1 - t"),
         _co("s", "length", "mm", "distance behind the flat back face at which the image forms in air", "sg/n")),
        "s",
        (Assumption("A-paraxial", "The rays make only small angles with the axis, the curved face is a spherical cap, the flat face is perpendicular to the axis, and the "
                                  "air has a refractive index of one.", "modelling", ("Rc", "n", "u")),
         Assumption("A-real", "The image that the curved face alone would form in the glass lies beyond the flat back face, so that the light leaves the flat face still "
                              "converging and a real image forms in air.", "boundary_condition", ("t", "u"))),
        _spec("A thick plano-convex lens of glass of refractive index {n} has a curved face of radius of curvature {Rc} mm and a flat face perpendicular to the axis. A small "
              "bright object stands on the axis, {u} mm in front of the vertex of the curved face, which faces the object. When today's session begins, the lens is {t} mm "
              "thick along the axis. The rays are paraxial, the air has a refractive index of one, and the light converges after the curved face, so that it is still "
              "converging when it reaches the flat face.",
              "How far behind the flat back face of the whole lens does the image form, counting any plate of glass cemented flat onto the flat face?",
              "distance behind the flat back face at which the image forms", "mm",
              "A separate lens B in another laboratory forms its image {v} {u} behind its back face, but it is unrelated to this lens.",
              "A reference lens B forms an image {v} {u} behind its back face.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="cm"),
        ("t", 1.3), _solve_plano_convex_image, 4,
        "ray-transfer matrices in reduced angles for the object gap, the curved face, the glass counted as t/n of air, the flat face and a gap to the image, with the image at "
        "the root of the B element, instead of the chain of refractions n/v1 = (n - 1)/Rc - 1/u, v1 - t and division by n",
        solver_rel_tol=1e-9,
        instances=({"Rc": 40.0, "n": 1.52, "u": 500.0, "t": 30.0}, {"Rc": 50.0, "n": 1.5, "u": 600.0, "t": 35.0}, {"Rc": 60.0, "n": 1.6, "u": 800.0, "t": 40.0},
                   {"Rc": 30.0, "n": 1.46, "u": 600.0, "t": 25.0}))


def s458_enlarger_print_width() -> Structure:
    return Structure(
        "S458", "Width of the print that an enlarger projects, with its lens set for a sharp enlarged image", "optics",
        "enlarger_conjugate_distance_quadratic_magnification_print_width_column_lengthened",
        (_in("f", "length", "mm", "focal length of the lens", 40.0, (30.0, 70.0)),
         _in("T", "length", "cm", "distance from the negative carrier to the baseboard when today's session begins", 60.0, (35.0, 90.0)),
         _in("w", "length", "mm", "width of the picture area of the negative", 24.0, (24.0, 60.0)),
         _co("r", "ratio", "1", "carrier-to-baseboard distance over the focal length, minus two", "T/f - 2"),
         _co("sq", "ratio", "1", "square root of r squared minus four", "sqrt(r**2 - 4)"),
         _co("m", "magnification", "1", "lateral magnification of the print", "(r + sq)/2"),
         _co("pw", "length", "cm", "width of the print on the baseboard", "m*w")),
        "pw",
        (Assumption("A-thin", "The lens is thin and works with paraxial rays, the negative and the baseboard are flat, parallel to each other and perpendicular to the axis of "
                              "the lens, and the air has a refractive index of one.", "modelling", ("f", "T")),
         Assumption("A-enlarge", "The lens is set at the one of its two sharp positions that gives a print larger than the negative.", "boundary_condition", ("f", "T"))),
        _spec("A darkroom enlarger projects an image of a negative on the flat baseboard below it. The head of the enlarger, which holds the negative carrier and the lens, is "
              "carried by a vertical column above the baseboard, and sits at the top of the column, so that a section added to the column raises the head, and with it the carrier and the lens, by exactly the length of the section, while the baseboard stays where it is. The lens has a focal length of {f} mm and is thin. The negative and the baseboard are parallel to each other "
              "and perpendicular to the axis of the lens, and when today's session begins the distance from the negative carrier to the baseboard is {T} cm. The picture area "
              "of the negative is {w} mm wide. The rays are paraxial, and the lens is set between the carrier and the baseboard at the one of its two sharp positions that gives "
              "a print larger than the negative.",
              "How wide is the print on the baseboard, counting any section added to the column?",
              "width of the print on the baseboard", "cm",
              "A separate enlarger B in another laboratory makes a print {v} {u} wide, but it is unrelated to this enlarger.",
              "A reference enlarger B makes a print {v} {u} wide.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="mm"),
        ("T", 1.3), _solve_enlarger_print, 3,
        "ray-transfer matrices of the object gap, the thin lens and the image gap, with the two gaps adding up to the carrier-to-baseboard distance and the enlarging lens "
        "position at the root of the B element, instead of the quadratic closed form for the magnification",
        solver_rel_tol=1e-9,
        instances=({"f": 40.0, "T": 60.0, "w": 24.0}, {"f": 50.0, "T": 70.0, "w": 24.0}, {"f": 45.0, "T": 65.0, "w": 30.0}, {"f": 60.0, "T": 80.0, "w": 36.0}))


def s459_graded_index_rod_ray_height() -> Structure:
    return Structure(
        "S459", "Height above the axis of a ray at the far end of a graded-index rod", "optics",
        "parabolic_graded_index_rod_paraxial_ray_height_cosine_sine_solution_rod_lengthened",
        (_in("g", "inverse_length", "1/m", "gradient constant of the glass", 40.0, (20.0, 80.0)),
         _in("y0", "length", "mm", "height of the ray above the axis at the first end", 0.3, (0.1, 0.5)),
         _in("th0", "angle", "deg", "angle of the ray to the axis at the first end, rising away from the axis", 1.2, (0.5, 2.0)),
         _in("L", "length", "mm", "length of the rod when today's session begins", 60.0, (30.0, 100.0)),
         _co("ph", "angle", "rad", "phase of the ray along the rod, g L", "g*L"),
         _co("A1", "length", "mm", "part of the height that comes from the starting height", "y0*cos(ph)"),
         _co("A2", "length", "mm", "part of the height that comes from the starting angle", "th0/g*sin(ph)"),
         _co("y", "length", "mm", "height of the ray above the axis at the far end of the rod", "A1 + A2")),
        "y",
        (Assumption("A-paraxial", "The ray lies in a plane through the axis, stays close to the axis and makes only small angles with it, so that its slope equals its angle in "
                                  "radians and the refractive index on the axis, which drops out of the ray equation, may be treated as constant along the ray.", "modelling",
                    ("g", "y0", "th0")),
         Assumption("A-profile", "The refractive index at distance r from the axis is the index on the axis times one minus half of g squared times r squared, out to a radius "
                                 "much larger than the height of the ray, and the ends are flat and perpendicular to the axis.", "boundary_condition", ("g", "L"))),
        _spec("A rod of graded-index glass has flat ends perpendicular to its axis. At distance r from the axis the refractive index is the index on the axis times one minus "
              "half of g squared times r squared, where the gradient constant g is {g} per metre, out to a radius much larger than any height considered here. A ray in a plane "
              "through the axis starts inside the glass at the first end of the rod, at a height of {y0} mm above the axis, and travels at an angle of {th0} degrees to the axis, "
              "rising away from it. When today's session begins, the rod is {L} mm long. The ray makes only small angles with the axis, so that its slope equals its angle in "
              "radians.",
              "At what height above the axis is the ray when it reaches the far end of the rod, counting any piece joined on at that end, with a negative height meaning below "
              "the axis?",
              "height of the ray above the axis at the far end of the rod", "mm",
              "A separate rod B in another laboratory has a ray at a height of {v} {u} at its far end, but it is unrelated to this rod.",
              "A reference rod B has a ray at a height of {v} {u} at its far end.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="μm"),
        ("L", 1.3), _solve_grin_rod_height, 4,
        "an integration of the paraxial ray equation d2y/dz2 = -g squared times y along the rod from the starting height and slope, instead of the closed form with a cosine "
        "and a sine of g L",
        solver_rel_tol=1e-7,
        instances=({"g": 40.0, "y0": 0.3, "th0": 1.2, "L": 60.0}, {"g": 50.0, "y0": 0.2, "th0": 1.5, "L": 45.0}, {"g": 30.0, "y0": 0.4, "th0": 0.8, "L": 80.0},
                   {"g": 60.0, "y0": 0.15, "th0": 1.2, "L": 35.0}))


def s460_cover_glass_spherical_aberration() -> Structure:
    return Structure(
        "S460", "Spherical aberration that a cover glass adds to a focused beam: marginal focus against paraxial focus", "optics",
        "plane_parallel_plate_in_converging_beam_longitudinal_spherical_aberration_marginal_ray_cover_glass_thickened",
        (_in("t", "length", "μm", "thickness of the cover glass over the specimen when today's session begins", 170.0, (100.0, 300.0)),
         _in("n", "refractive_index", "1", "refractive index of the cover glass", 1.52, (1.45, 1.6)),
         _in("NA", "ratio", "1", "numerical aperture of the objective, the sine of the half-angle of its cone in air", 0.65, (0.4, 0.8)),
         _co("ct", "ratio", "1", "cosine of the angle of the marginal ray in air", "sqrt(1 - NA**2)"),
         _co("cr", "ratio", "1", "refractive index times the cosine of the angle of the marginal ray in the glass", "sqrt(n**2 - NA**2)"),
         _co("zm", "length", "μm", "distance by which the glass moves the focus of the marginal rays back", "t*(1 - ct/cr)"),
         _co("z0", "length", "μm", "distance by which the glass moves the focus of the rays close to the axis back", "t*(1 - 1/n)"),
         _co("la", "length", "μm", "distance by which the focus of the marginal rays lies behind the focus of the rays close to the axis", "zm - z0")),
        "la",
        (Assumption("A-cone", "The beam is a cone about the axis that is focused by the objective through the cover glass, all rays pass through the whole thickness of the "
                              "cover glass, and the air between the objective and the cover glass and the region beyond the cover glass, where the rays meet, have a refractive index of one.", "modelling", ("NA", "n")),
         Assumption("A-flat", "The cover glass is a parallel-sided plate perpendicular to the axis, of one glass, and without the glass all rays of the cone would meet at "
                              "a single point on the axis.", "boundary_condition", ("t",))),
        _spec("A microscope objective focuses a beam of light to a spot on a dry specimen that lies a little below a flat cover glass of refractive index {n}. The beam is a cone about the "
              "axis of the objective, and the sine of its half-angle in the air above the glass, the numerical aperture of the objective, is {NA}. The cover glass is a "
              "parallel-sided plate perpendicular to the axis, and all the rays of the cone cross its whole thickness. When today's session begins, the cover glass over the "
              "specimen is {t} μm thick. The air between the objective and the cover glass has a refractive index of one, the region beyond the cover glass, where the rays meet, is air "
              "of refractive index one as well, and without the glass all the rays of the cone would meet at one point on the axis.",
              "By how much does the point where the marginal rays of the cone meet the axis lie farther behind the glass than the point where the rays close to the axis meet "
              "it, counting every layer of cover glass that the cone crosses?",
              "distance by which the focus of the marginal rays lies behind the focus of the rays close to the axis", "μm",
              "A separate objective B in another laboratory has a marginal focus {v} {u} behind its paraxial focus, but it is unrelated to this objective.",
              "A reference objective B has a marginal focus {v} {u} behind its paraxial focus.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the imaging.", "W", equivalent="mm"),
        ("t", 1.3), _solve_cover_glass_aberration, 3,
        "exact Snell refraction of the marginal ray and of a ray at a tiny angle that the solver chooses, each shifted by t (1 - tan(refracted)/tan(incident)), and their "
        "difference, instead of the closed form with the cosine over the square root of n squared minus the numerical aperture squared",
        solver_rel_tol=1e-6,
        instances=({"t": 170.0, "n": 1.52, "NA": 0.65}, {"t": 130.0, "n": 1.5, "NA": 0.5}, {"t": 220.0, "n": 1.55, "NA": 0.75}, {"t": 150.0, "n": 1.48, "NA": 0.6}))


ALL = (s451_extension_tube_subject_distance, s452_pinhole_box_sun_image, s453_filter_glass_focus_shift, s454_microscope_total_magnification, s455_fibre_pulse_spreading,
       s456_spaced_doublet_back_focus, s457_plano_convex_image_distance, s458_enlarger_print_width, s459_graded_index_rod_ray_height, s460_cover_glass_spherical_aberration)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S451": "introductory", "S452": "introductory", "S453": "introductory", "S454": "intermediate", "S455": "intermediate",
    "S456": "intermediate", "S457": "upper-university", "S458": "upper-university", "S459": "upper-university", "S460": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S451": _plan(
        "S451",
        "The lens stays at its infinity mark, so the sensor is one focal length plus the tube length behind it; the thin-lens equation then gives the distance of the subject "
        "that is sharp on the sensor. Find the sensor distance, then the subject distance.",
        {"v": ("Lens-to-sensor distance, v = f + e", "At the infinity mark the lens is one focal length from the sensor, and every tube adds its length to that distance."),
         "u": ("Subject distance, u = v f/(v - f)", "The thin-lens equation 1/u + 1/v = 1/f for the real image on the sensor, solved for u.")},
        "A longer stack of tubes moves the sensor farther from the lens and brings the sharp subject closer to it."),
    "S452": _plan(
        "S452",
        "Rays from the two limbs of the Sun's disc cross at the pinhole and reach the screen on opposite sides of the line through it, each at a height of the length times the "
        "tangent of the half-angle. Find the half-angle, then the diameter.",
        {"hf": ("Half of the angle that the Sun subtends, hf = th/2", "The two limbs of the Sun lie on opposite sides of the centre of the disc, each at half of the angle that the whole disc subtends."),
         "D": ("Image diameter, D = 2 L tan(hf)", "Each limb ray goes straight through the pinhole and meets the screen at L tan(hf) from the line, on opposite sides.")},
        "A longer box makes a proportionally larger image, because the image diameter is the length times the angle that the Sun subtends."),
    "S453": _plan(
        "S453",
        "In a converging beam the glass counts as a smaller thickness of air, t/n, so the beam needs the full thickness t of space to travel a distance that would otherwise be "
        "t/n; the image moves back by the difference. Find the equivalent thickness of air, then the shift.",
        {"ta": ("Equivalent air thickness, ta = t/n", "For paraxial rays, a distance t in glass of index n has the same effect on the focus as a distance t/n in air."),
         "s": ("Shift of the image, s = t - ta", "The glass fills a thickness t but acts as ta of air, so the image lies farther back by t minus ta.")},
        "A thicker glass or a higher index moves the image back by more; with no glass or with an index of one the shift is zero."),
    "S454": _plan(
        "S454",
        "The objective forms a real intermediate image at the front focal point of the eyepiece; its magnification is the tube length over the focal length of the objective. "
        "The eyepiece, with the final image at infinity, has angular magnification near point over its focal length. Find the two magnifications, then their product.",
        {"Mo": ("Objective magnification, Mo = Lt/fo", "The object lies just outside the front focal point, and the intermediate image lies Lt beyond the rear focal point, so the magnification is Lt/fo."),
         "Me": ("Eyepiece magnification, Me = Dn/fe", "The intermediate image is at the front focal point of the eyepiece, and the angle of the emergent rays is height/fe against height/Dn."),
         "M": ("Total magnification, M = Mo Me", "The intermediate image height is Mo times the specimen height, and the eyepiece multiplies the angle that it subtends by Me.")},
        "A longer tube raises the objective magnification in proportion; the total magnification is the product of the two stages."),
    "S455": _plan(
        "S455",
        "The ray along the axis travels the length of the fibre at the speed of light in the core. The slowest guided ray meets the boundary at the critical angle and covers a "
        "path longer by the factor n1/(n1 - dn). Find the two times, then their difference.",
        {"t0": ("Time of the ray along the axis, t0 = L n1/c", "The ray along the axis covers the whole length L of the fibre at the speed c/n1 of light in the core."),
         "t1": ("Time of the slowest guided ray, t1 = L n1^2/(c (n1 - dn))", "Its angle to the axis has cosine (n1 - dn)/n1, so its path is L n1/(n1 - dn) long, covered at c/n1."),
         "dt": ("Later arrival, dt = t1 - t0", "The pulse in the slowest guided ray arrives later than the pulse in the ray along the axis by the difference of the two times.")},
        "A longer fibre spreads the pulse in proportion to its length, and a smaller index step spreads it less."),
    "S456": _plan(
        "S456",
        "For thin lenses a distance d apart, the power is 1/f1 + 1/f2 - d/(f1 f2); the effective focal length is its reciprocal, and the focus lies behind the second lens by the "
        "effective focal length times one minus d/f1, that is d + fe (1 - d/f1) behind the first lens. Find the power, the effective focal length, then the distance from the first lens.",
        {"P": ("Power of the pair, P = 1/f1 + 1/f2 - d/(f1 f2)", "The combined power of two thin lenses separated by d, from the ray-transfer matrix of the pair."),
         "fe": ("Effective focal length, fe = 1/P", "The focal length of the pair is the reciprocal of its power."),
         "xf": ("Distance from the first lens, xf = d + fe (1 - d/f1)", "The rear principal plane lies fe d/f1 in front of the second lens, so the focus lies fe(1 - d/f1) behind it, and the second lens lies d behind the first.")},
        "A thicker spacer moves the second lens, and with it the focus, farther from the first lens; with no spacer the distance is the effective focal length."),
    "S457": _plan(
        "S457",
        "The curved face refracts the light from the object into the glass; the image that it alone would form lies beyond the flat face, which only refracts the converging "
        "light again, so the final distance behind the flat face is the remaining distance in the glass divided by n. Find the power of the curved face, the image distance in "
        "the glass, the remaining distance, then the image distance in air.",
        {"Vs": ("Power of the curved face, Vs = (n - 1)/Rc", "Refraction at a spherical surface from air into glass of index n."),
         "v1": ("Distance behind the curved face, v1 = n/(Vs - 1/u)", "The refraction equation n/v + 1/u = (n - 1)/Rc for a real object at distance u."),
         "sg": ("Remaining distance, sg = v1 - t", "The flat face lies a thickness t behind the vertex, so the image would lie sg beyond it in the glass."),
         "s": ("Image distance in air, s = sg/n", "At the flat face the apparent distance in glass is divided by the index n to give the distance in air.")},
        "A thicker plate of glass moves the image closer to the back face, because the glass counts as t/n of air."),
    "S458": _plan(
        "S458",
        "With the thin-lens equation and the carrier-to-baseboard distance T = u + v, the magnification m satisfies m + 1/m = T/f - 2, whose root larger than one gives the "
        "enlarged print. Find r = T/f - 2, the square root, the magnification, then the print width.",
        {"r": ("Carrier distance over focal length minus two, r = T/f - 2", "From T = u + v and the thin-lens equation 1/u + 1/v = 1/f one finds T/f = 2 + v/u + u/v, which is 2 + m + 1/m."),
         "sq": ("Square root, sq = sqrt(r^2 - 4)", "The quadratic m^2 - r m + 1 = 0 has the discriminant r^2 - 4."),
         "m": ("Magnification, m = (r + sq)/2", "The larger root of the quadratic gives the print larger than the negative."),
         "pw": ("Print width as magnification times negative width, pw = m w", "The print is the image of the picture area of the negative, so it is m times as wide as that area.")},
        "A longer column raises the magnification and the print width; a print can be sharp only if T is at least four focal lengths."),
    "S459": _plan(
        "S459",
        "Close to the axis the ray equation is y'' = -g^2 y, so the height is a cosine of g z for the starting height plus a sine of g z for the starting slope. Find the phase, the "
        "two parts, then the height.",
        {"ph": ("Phase of the ray along the rod, ph = g L", "The solution of the ray equation y'' = -g^2 y oscillates with the phase g z along the rod, which is g L at the far end of it."),
         "A1": ("Starting-height part, A1 = y0 cos(ph)", "The solution with the starting height y0 and zero slope is y0 cos(g z)."),
         "A2": ("Starting-angle part, A2 = (th0/g) sin(ph)", "The solution with zero height and the starting slope th0 is (th0/g) sin(g z)."),
         "y": ("Height as the sum of the two parts, y = A1 + A2", "The ray equation is linear in y, so the solution for the starting height and the solution for the starting angle simply add.")},
        "The ray oscillates about the axis with a period of 2 pi/g along the rod, so a further length of rod moves the end height round the cycle."),
    "S460": _plan(
        "S460",
        "A ray at angle theta to the axis crossing a plate of thickness t moves its meeting point with the axis back by t (1 - cos(theta)/sqrt(n^2 - sin^2(theta))). Find the "
        "cosine in air and the glass term for the marginal ray, the shift of the marginal focus, the shift of the paraxial focus, then their difference.",
        {"ct": ("Cosine in air, ct = sqrt(1 - NA^2)", "The sine of the marginal angle in air is the numerical aperture."),
         "cr": ("Glass term, cr = sqrt(n^2 - NA^2)", "Snell's law gives n cos(theta') = sqrt(n^2 - sin^2(theta))."),
         "zm": ("Shift of the marginal focus, zm = t (1 - ct/cr)", "The ray crosses t of glass at tan(theta') instead of tan(theta) per unit depth, so it meets the axis later by t(1 - tan(theta')/tan(theta))."),
         "z0": ("Shift of the paraxial focus, z0 = t (1 - 1/n)", "For rays close to the axis the ratio tan(theta')/tan(theta) tends to 1/n."),
         "la": ("Aberration as the difference of the two shifts, la = zm - z0", "The marginal rays are shifted back by more than the rays close to the axis, so their focus lies farther behind the glass by the difference.")},
        "A thicker glass or a larger numerical aperture increases the aberration; it vanishes for rays close to the axis and for no glass."),
}
