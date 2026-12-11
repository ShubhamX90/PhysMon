"""M500 phase 4, batch b21: ten new DECOY-v2 structures S601 to S610 in solid-state physics (the extension of a steel wire in a Searle's apparatus, the pull between the pole faces of an electromagnet whose gap is widened, the mean number of phonons in the optical mode of a silicon crystal on a temperature-controlled stage, the deflection of a clamped steel strip at a hanger slid along it, the force of a heated aluminium rod on the rigid walls that hold it, the radius of a powder-diffraction ring of silicon on a flat detector, the frequency shift of the Brillouin line of a fused silica cylinder, the fall of a Bragg angle of silicon on a heating stage, the Debye heat capacity of a silicon crystal from its sound speeds, and the rise of the reading of a Gouy balance holding a paramagnetic salt), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b19.py` and `lib_m250p4_b20.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the extension from the stress and the strain; the force as the derivative of the magnetic co-energy with respect to the gap, taken by a complex step,
with the field from the circuital law solved by root finding; the mean phonon number as the summed Boltzmann series; the deflection from the beam equation integrated along the strip; the force from the compatibility of the free expansion and the elastic shortening for a rod of an arbitrary length, solved by root finding; the Bragg angle by root finding; the phonon wave vector as the vector difference of the two light wave vectors;
the lattice constant integrated in temperature and the two Bragg angles by root finding; the heat capacity from the full Debye integral; the force as the integral of the magnetic force density along a column in a smoothly falling field), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the linear laws with their constants, the held temperatures, the rigid walls and frames, the free crystal, the first-order reflections and the named planes,
the beams square to the surfaces, the isotropic glass, the low-temperature limit, the negligible air and glass, the field at the column's two ends) is stated in the problem text, and every numeral of the text is an input.

Solid-state physics is the topic: elasticity, thermal expansion, lattices and diffraction, phonons and the magnetism of materials. The batch avoids the programs of S255 (bimetallic strip), S369 (rods meeting across a gap), S370 and S493 (Einstein solid), S499 (heat in the Debye T-cubed regime), S347 (spin excess in a paramagnet), S79, S250, S585 and S588 (Bragg angles of X-ray spectra and electrons), S271 and S325 (sound in rods), the fibre torsion of b02 and the structures of b19 and b20.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S601, S602, S603 introductory (two relations); S604, S605, S606 intermediate (three relations); S607, S608, S609, S610 upper-university (four, five, four and four relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import cmath
import math

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, mass, time = dm.UNITS["m"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim
    tesla, ampere, kelvin = dm.UNITS["T"].dim, dm.UNITS["A"].dim, dm.UNITS["K"].dim
    pressure = dm.UNITS["Pa"].dim
    deg = dm.UNITS["deg"]
    extra = (("GPa", pressure, 1e9),
             ("1/cm", length ** -1, 1e2),
             ("mT/A", tesla / ampere, 1e-3),
             ("mJ/K", dm.UNITS["J"].dim / kelvin, 1e-3),
             ("mg", mass, 1e-6),
             ("mdeg", deg.dim, deg.factor * 1e-3),
             ("1/m^3", length ** -3, 1.0),
             ("rad/m", length ** -1, 1.0),
             ("mm^4", length ** 4, 1e-12))
    _ = time
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_searle_extension(length, area, modulus, g, mass):
    # The stress F/A, the strain as stress over Young's modulus, and the extension as the strain times the length.
    stress = mass * g / area
    return float(stress / modulus * length)


def _solve_pole_pull(area, turns, current, mu_r, path, mu0, gap):
    # The field from the circuital law H_iron l + H_gap g = N I with B the same in iron and gap, solved for B by bracketing; the force as minus the derivative of the
    # co-energy (1/2) L I^2 with respect to the gap at constant current, taken by a complex step, and checked against the bracketed field.
    field = brentq(lambda b: b / (mu0 * mu_r) * path + b / mu0 * gap - turns * current, 0.0, 10.0, xtol=1e-15, rtol=1e-14)

    def coenergy(x):
        inductance = turns * turns * mu0 * area / (x + path / mu_r)
        return 0.5 * inductance * current * current

    h = 1e-20
    force = -(coenergy(complex(gap, h)).imag / h)
    assert math.isclose(abs(force), field * field * area / (2.0 * mu0), rel_tol=1e-9)
    return float(abs(force))


def _solve_phonon_number(nu, h, c, k_b, temp):
    # The mean occupation as the Boltzmann series sum over k >= 1 of exp(-k x), summed until the terms vanish.
    x = h * c * nu / (k_b * temp)
    total, k = 0.0, 1
    while True:
        term = math.exp(-k * x)
        total += term
        if term < 1e-18 * total:
            return float(total)
        k += 1


def _solve_cantilever(width, thick, mass, modulus, g, a):
    # The beam equation E I y'' = F (a - x) for the strip clamped at x = 0 (y = y' = 0), integrated from the clamp to the hanger.
    inertia = width * thick ** 3 / 12.0
    force = mass * g
    sol = solve_ivp(lambda x, y: (y[1], force * (a - x) / (modulus * inertia)), (0.0, a), (0.0, 0.0), rtol=1e-12, atol=1e-16, method="DOP853")
    return float(sol.y[0, -1])


def _solve_clamped_rod(diameter, alpha, modulus, rise):
    # For a rod of an arbitrary length the walls allow no change of length: the free expansion alpha L dT must equal the elastic shortening F L/(E A); solved for F by bracketing.
    rod = 0.137
    area = math.pi * diameter * diameter / 4.0
    free = alpha * rod * rise
    return float(brentq(lambda f: free - f * rod / (modulus * area), 0.0, 1e7, xtol=1e-12, rtol=1e-14))


def _solve_powder_ring(lam, a, dist):
    # The Bragg angle by bracketing 2 d sin(theta) = lambda with d = a/sqrt(8); the ring radius from the cone of half-angle 2 theta.
    d = a / math.sqrt(8.0)
    theta = brentq(lambda t: 2.0 * d * math.sin(t) - lam, 0.0, math.pi / 2.0, xtol=1e-15, rtol=1e-14)
    return float(dist * math.tan(2.0 * theta))


def _solve_brillouin(lam, n, v, theta):
    # The incident and scattered wave vectors in the plane, each of magnitude 2 pi n / lambda; the phonon wave vector is their difference; the shift is v |q| / (2 pi).
    k = 2.0 * math.pi * n / lam
    ki = complex(k, 0.0)
    ks = cmath.rect(k, theta)
    q = abs(ks - ki)
    return float(v * q / (2.0 * math.pi))


def _solve_bragg_shift(a0, alpha, lam, rise):
    # The lattice constant integrated from da/dT = alpha a0 over the rise; the Bragg angles at the two temperatures by bracketing lambda = 2 (a/4) sin(theta); the shift is their difference.
    sol = solve_ivp(lambda _t, y: (alpha * a0,), (0.0, rise), (a0,), rtol=1e-13, atol=1e-22, method="DOP853")
    a = float(sol.y[0, -1])

    def angle(lattice):
        return brentq(lambda t: 2.0 * lattice / 4.0 * math.sin(t) - lam, 0.0, math.pi / 2.0, xtol=1e-16, rtol=1e-15)

    return float(angle(a0) - angle(a))


def _solve_debye_heat_capacity(n, vol, v_l, v_t, hb, k_b, temp):
    # The Debye temperature from the Debye speed; the heat capacity from the full Debye integral 9 N kB (T/theta)^3 int_0^{theta/T} x^4 e^x/(e^x - 1)^2 dx, which equals the T-cubed law far below theta.
    v_d = (3.0 / (1.0 / v_l ** 3 + 2.0 / v_t ** 3)) ** (1.0 / 3.0)
    theta = hb * v_d * (6.0 * math.pi ** 2 * n) ** (1.0 / 3.0) / k_b
    upper = theta / temp

    def integrand(x):
        return x ** 4 * math.exp(-x) / (1.0 - math.exp(-x)) ** 2 if x > 0 else 0.0

    integral, _ = quad(integrand, 0.0, upper, epsabs=0.0, epsrel=1e-13, limit=400)
    return float(9.0 * n * vol * k_b * (temp / theta) ** 3 * integral)


def _solve_gouy(area, k_i, current, c_curie, mu0, g, temp):
    # The force density (chi/mu0) B dB/dz integrated along the column through a field that falls smoothly from B at the lower end to nothing at the upper end.
    chi = c_curie / temp
    b0 = k_i * current
    width = 0.004

    def field(z):
        return b0 * 0.5 * (1.0 - math.tanh((z - 0.06) / width))

    def gradient(z):
        return -b0 * 0.5 / width / math.cosh((z - 0.06) / width) ** 2

    integral, _ = quad(lambda z: field(z) * gradient(z), 0.0, 0.12, points=(0.06,), epsabs=0.0, epsrel=1e-13, limit=400)
    force = -chi * area / mu0 * integral
    edge = field(0.0) ** 2 - field(0.12) ** 2
    force *= b0 ** 2 / edge  # the profile ends within 1e-13 of B and of zero; rescale to the exact end values
    return float(force / g)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s601_extension_of_a_steel_wire_in_a_searle_apparatus() -> Structure:
    return Structure(
        "S601", "Extension of a hard-drawn steel wire in a Searle's apparatus under the slotted masses on its hanger", "solid state",
        "hooke_law_wire_extension_weight_of_slotted_masses_youngs_modulus_searle_hanger_loaded_further",
        (_in("L", "length", "m", "length of the wire from the support to the point where the extension is read", 2.40, (1.5, 3.0)),
         _in("A", "area", "mm^2", "cross-sectional area of the wire", 0.200, (0.1, 0.5)),
         _in("E", "pressure", "GPa", "Young's modulus of the steel of the wire", 200.0, (190.0, 210.0), provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("M", "mass", "kg", "mass of the slotted masses on the hanger when today's session begins", 4.00, (2.0, 6.0)),
         _co("F", "force", "N", "weight of the slotted masses on the hanger", "M*g"),
         _co("dL", "length", "mm", "extension of the wire", "F*L/(A*E)")),
        "dL",
        (Assumption("A-hooke", "The wire obeys Hooke's law with the stated Young's modulus for every load here, the strain being small and the temperature steady; the extension is F L/(A E) with F the weight of the slotted masses.", "modelling", ("A", "E", "L")),
         Assumption("A-hanger", "The extension is counted from the length the wire has with the empty hanger alone, whose weight keeps it straight; the wire hangs still when the vernier is read.", "boundary_condition", ("M", "g"))),
        _spec("A hard-drawn steel wire hangs from a rigid support in a Searle's apparatus. Its length from the support to the point where its extension is read is L = {L} m, and its cross-sectional area is A = {A} mm², a square millimetre being a millionth of a square metre. "
              "A hanger hangs from its lower end; the weight of the empty hanger keeps the wire straight, and the extension is counted from the length that the wire has with the empty hanger alone. Slotted masses rest on the hanger, and the wire hangs still. "
              "The wire obeys Hooke's law with Young's modulus E = {E} GPa for every load here, a gigapascal being a thousand million pascals, the strain being small and the temperature of the wire steady, so its extension is F L / (A E), where F is the weight of the slotted masses on the hanger; take g = {g} m/s². "
              "When today's session begins the slotted masses on the hanger total {M} kg, and the vernier that reads the extension has not yet been read.",
              "What extension of the wire does the vernier read, counting the load on the hanger as it stands while the vernier is read?",
              "extension of the wire", "mm",
              "A separate wire B in another apparatus stretches by {v} {u}, but it is unrelated to this wire.",
              "A reference wire B stretches by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the stretching.", "W", equivalent="cm",
              formats={"L": ".3g", "A": ".3g", "E": ".3g", "g": ".3g", "M": ".3g"}),
        ("M", 1.3), _solve_searle_extension, 5,
        "the stress as the weight over the area, the strain as the stress over Young's modulus and the extension as the strain times the length, instead of F L/(A E) in one step",
        solver_rel_tol=1e-9,
        instances=({"L": 2.40, "A": 0.200, "E": 200.0, "g": 9.81, "M": 4.00},
                   {"L": 2.00, "A": 0.300, "E": 200.0, "g": 9.81, "M": 5.00},
                   {"L": 1.80, "A": 0.150, "E": 205.0, "g": 9.81, "M": 3.00},
                   {"L": 2.60, "A": 0.250, "E": 200.0, "g": 9.81, "M": 4.50}))


def s602_pull_between_the_pole_faces_of_an_electromagnet() -> Structure:
    return Structure(
        "S602", "Pull between the pole faces of an iron-cored electromagnet whose air gap is widened with a handwheel", "solid state",
        "magnetic_circuit_iron_path_over_relative_permeability_plus_air_gap_maxwell_pull_between_pole_faces_gap_widened",
        (_in("A", "area", "cm^2", "area of each pole face", 25.0, (15.0, 40.0)),
         _in("N", "ratio", "1", "number of turns of the coil", 600.0, (300.0, 1000.0)),
         _in("I", "current", "A", "current in the coil while it is on", 2.0, (1.0, 3.0)),
         _in("mur", "ratio", "1", "relative permeability of the iron, taken as constant", 2000.0, (1000.0, 3000.0), provenance="assumed"),
         _in("l", "length", "cm", "length of the path of the field through the iron", 40.0, (30.0, 60.0)),
         _in("mu0", "permeability", "T*m/A", "permeability of free space, a stated constant", 1.257e-6, (1.25e-6, 1.26e-6), provenance="assumed"),
         _in("gw", "length", "mm", "width of the air gap when today's session begins", 4.0, (2.0, 6.0)),
         _co("B", "magnetic_field", "T", "field in the air gap", "mu0*N*I/(gw + l/mur)"),
         _co("F", "force", "N", "force with which the two pole faces pull on each other", "B**2*A/(2*mu0)")),
        "F",
        (Assumption("A-circuit", "The iron is unsaturated and linear with the stated relative permeability, the path through the iron is l whatever the gap, and the field crosses the gap straight with no fringing or leakage, so B = mu0 N I/(g + l/mu_r); the faces pull with B^2 A/(2 mu0).", "modelling", ("mur", "l", "mu0", "A")),
         Assumption("A-coil", "The coil carries the stated current while it is on; the load cell holds the movable pole piece at the width set by the handwheel.", "boundary_condition", ("N", "I", "gw"))),
        _spec("An electromagnet has an iron core whose two flat pole faces, each of area A = {A} cm², face each other across an air gap; one pole piece is moved by a handwheel to set the width of the gap, and a load cell holds it in place. A coil of N = {N} turns on the core carries the current I = {I} A while the coil current is on. "
              "The iron is unsaturated and linear, with the relative permeability μr = {mur}, and the path of the field through the iron is taken as l = {l} cm long whatever the width of the gap. The field crosses the gap straight, with no fringing and no leakage, so the field in the gap is B = μ₀ N I / (g + l / μr), where g is the width of the gap and μ₀ = {mu0} T m/A, "
              "and the two pole faces pull on each other with the force B² A / (two μ₀). A square centimetre is a ten-thousandth of a square metre. "
              "When today's session begins the gap is {gw} mm wide, and the coil current is not yet switched on.",
              "What force pulls the two pole faces together, counting the gap as it stands while the coil current is on?",
              "force that pulls the two pole faces together", "N",
              "A separate magnet B on another stand pulls with {v} {u}, but it is unrelated to this magnet.",
              "A reference magnet B pulls with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the magnet.", "W", equivalent="kN",
              formats={"A": ".3g", "N": ".3g", "I": ".2f", "mur": ".4g", "l": ".3g", "mu0": ".4g", "gw": ".2f"}),
        ("gw", 1.3), _solve_pole_pull, 7,
        "the field from the circuital law solved by bracketing and the force as the derivative of the co-energy of the coil with respect to the gap at constant current, taken by a complex step, instead of the closed Maxwell pull",
        solver_rel_tol=1e-9,
        instances=({"A": 25.0, "N": 600.0, "I": 2.0, "mur": 2000.0, "l": 40.0, "mu0": 1.257e-6, "gw": 4.0},
                   {"A": 20.0, "N": 800.0, "I": 1.5, "mur": 2000.0, "l": 35.0, "mu0": 1.257e-6, "gw": 3.0},
                   {"A": 30.0, "N": 500.0, "I": 2.5, "mur": 1500.0, "l": 45.0, "mu0": 1.257e-6, "gw": 5.0},
                   {"A": 25.0, "N": 700.0, "I": 1.8, "mur": 2500.0, "l": 40.0, "mu0": 1.257e-6, "gw": 3.5}))


def s603_mean_phonon_number_of_the_optical_mode_of_silicon() -> Structure:
    return Structure(
        "S603", "Mean number of phonons in the zone-centre optical mode of a silicon crystal on a temperature-controlled stage", "solid state",
        "bose_einstein_mean_occupation_of_one_phonon_mode_energy_from_raman_wavenumber_stage_setting_raised",
        (_in("nu", "wavenumber", "1/cm", "wavenumber of the optical phonon mode", 520.0, (500.0, 530.0), provenance="assumed"),
         _in("h", "action", "J*s", "Planck constant, a stated constant", 6.626e-34, (6.62e-34, 6.63e-34), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the stage controller when today's session begins", 300.0, (250.0, 400.0)),
         _co("x", "ratio", "1", "phonon energy of the mode over kB T", "h*c*nu/(kB*T)"),
         _co("nph", "ratio", "1", "mean number of phonons in the mode", "1/(exp(x) - 1)")),
        "nph",
        (Assumption("A-mode", "The optical mode is one harmonic mode of fixed wavenumber at every temperature here, with the phonon energy h c times the wavenumber; in thermal equilibrium its mean occupation is the Bose-Einstein value 1/(exp(h c nu/(kB T)) - 1).", "modelling", ("nu", "h", "c", "kB")),
         Assumption("A-stage", "The controller holds the crystal at its setting while the spectrum is recorded, and the laser is too weak to warm the crystal.", "boundary_condition", ("T",))),
        _spec("A silicon crystal sits on a stage whose controller holds it at its setting. Its zone-centre optical phonon mode, seen in its Raman spectrum, is taken as one harmonic mode of fixed wavenumber ν̃ = {nu} cm⁻¹ at every temperature here, a wavenumber of one per centimetre being a hundred per metre; "
              "the energy of one phonon of the mode is h c ν̃, with h = {h} J s and c = {c} m/s. In thermal equilibrium at the absolute temperature T the mean number of phonons in the mode is the reciprocal of (exp(h c ν̃ / (kB T)) minus one), with kB = {kB} J/K. "
              "The laser that excites the spectrum is too weak to warm the crystal. When today's session begins the controller is set to {T} K, and the spectrum is not yet being recorded.",
              "What is the mean number of phonons in this mode, counting the temperature of the stage as it stands while the spectrum is recorded?",
              "mean number of phonons in the optical mode", "1",
              "A separate crystal B on another stage has {v} phonons in its mode on average, but it is unrelated to this crystal.",
              "A reference crystal B has {v} phonons in its mode on average.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the crystal.", "W", equivalent=None,
              formats={"nu": ".3g", "h": ".4g", "c": ".4g", "kB": ".4g", "T": ".3g"}),
        ("T", 1.2), _solve_phonon_number, 5,
        "the mean occupation as the summed Boltzmann series exp(-x) + exp(-2x) + ..., instead of the closed Bose-Einstein form",
        solver_rel_tol=1e-9,
        instances=({"nu": 520.0, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23, "T": 300.0},
                   {"nu": 520.0, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23, "T": 350.0},
                   {"nu": 520.0, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23, "T": 280.0},
                   {"nu": 521.0, "h": 6.626e-34, "c": 2.998e8, "kB": 1.381e-23, "T": 320.0}))


def s604_deflection_of_a_clamped_steel_strip_at_its_hanger() -> Structure:
    return Structure(
        "S604", "Deflection of a clamped horizontal steel strip at a hanger that is slid farther out along it", "solid state",
        "cantilever_point_load_deflection_cube_of_distance_second_moment_of_rectangle_hanger_slid_outward",
        (_in("w", "length", "mm", "width of the strip", 25.0, (15.0, 40.0)),
         _in("t", "length", "mm", "thickness of the strip, vertical", 4.0, (3.0, 6.0)),
         _in("M", "mass", "kg", "mass of the hanger together with its load", 2.00, (1.0, 3.0)),
         _in("E", "pressure", "GPa", "Young's modulus of the steel of the strip", 200.0, (190.0, 210.0), provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("a", "length", "cm", "distance of the hanger from the clamp when today's session begins", 30.0, (20.0, 45.0)),
         _co("I2", "second_moment", "mm^4", "second moment of area of the cross-section about its horizontal axis", "w*t**3/12"),
         _co("F", "force", "N", "weight of the hanger and its load", "M*g"),
         _co("y", "length", "mm", "downward deflection of the strip at the hanger", "F*a**3/(3*E*I2)")),
        "y",
        (Assumption("A-beam", "The strip obeys Hooke's law with the stated Young's modulus, the deflections are small beside its length, and the thickness is vertical, so the deflection at a point load is F a^3/(3 E I) with I = w t^3/12.", "modelling", ("w", "t", "E")),
         Assumption("A-clamp", "The clamp is rigid and holds the strip horizontal at the root; the deflection is counted from the position the strip takes under its own weight alone; the hanger hangs from a light loop on the strip at its distance from the clamp.", "boundary_condition", ("M", "g", "a"))),
        _spec("A steel strip of rectangular cross-section, {w} mm wide and {t} mm thick, is clamped rigidly at one end so that it sticks out horizontally from the clamp, half a metre long, with its thickness vertical. A hanger hangs from a light loop round the strip that can slide along it; the hanger together with its load has the mass M = {M} kg. "
              "The deflection is counted from the position that the strip takes under its own weight alone, and it is read at the hanger. The strip obeys Hooke's law with Young's modulus E = {E} GPa, a gigapascal being a thousand million pascals, and its deflections are small beside its length, "
              "so the deflection at the hanger is F a³ / (three E I), where F is the weight of the hanger and its load, a the distance of the hanger from the clamp and I = w t³ / twelve the second moment of area of the cross-section of width w and thickness t; take g = {g} m/s². "
              "When today's session begins the hanger hangs {a} cm from the clamp with its load on it, and the deflection has not yet been read.",
              "What is the downward deflection of the strip at the hanger, counting the hanger where it stands while the deflection is read?",
              "downward deflection of the strip at the hanger", "mm",
              "A separate strip B on another clamp bends by {v} {u}, but it is unrelated to this strip.",
              "A reference strip B bends by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the bending.", "W", equivalent="cm",
              formats={"w": ".3g", "t": ".2f", "M": ".3g", "E": ".3g", "g": ".3g", "a": ".3g"}),
        ("a", 1.2), _solve_cantilever, 6,
        "the beam equation E I y'' = F (a - x) integrated numerically from the clamp to the hanger, instead of the closed F a^3/(3 E I)",
        solver_rel_tol=1e-9,
        instances=({"w": 25.0, "t": 4.0, "M": 2.00, "E": 200.0, "g": 9.81, "a": 30.0},
                   {"w": 20.0, "t": 4.0, "M": 1.50, "E": 200.0, "g": 9.81, "a": 25.0},
                   {"w": 30.0, "t": 5.0, "M": 2.50, "E": 205.0, "g": 9.81, "a": 32.0},
                   {"w": 25.0, "t": 4.5, "M": 2.20, "E": 200.0, "g": 9.81, "a": 28.0}))


def s605_force_of_a_heated_aluminium_rod_on_rigid_walls() -> Structure:
    return Structure(
        "S605", "Force that an aluminium rod held between rigid walls exerts on them when a jacket heats it above the temperature of the room", "solid state",
        "thermal_stress_young_modulus_times_expansion_coefficient_times_temperature_rise_times_circular_area_jacket_rise_raised",
        (_in("dd", "length", "mm", "diameter of the rod", 8.0, (6.0, 12.0)),
         _in("alpha", "expansion_coefficient", "1/K", "linear expansion coefficient of the aluminium, constant over the temperatures here", 2.3e-5, (2.2e-5, 2.4e-5), provenance="assumed"),
         _in("E", "pressure", "GPa", "Young's modulus of the aluminium", 70.0, (68.0, 72.0), provenance="assumed"),
         _in("dT", "temperature", "K", "rise above the temperature of the room to which the controller of the jacket is set when today's session begins", 20.0, (10.0, 50.0)),
         _co("A", "area", "mm^2", "cross-sectional area of the rod", "pi*dd**2/4"),
         _co("sig", "pressure", "MPa", "compressive stress in the rod", "E*alpha*dT"),
         _co("Fw", "force", "kN", "force that the rod exerts on each wall", "sig*A")),
        "Fw",
        (Assumption("A-walls", "The walls do not move and the frame does not change its size, its temperature being held at that of the room; at the temperature of the room the rod fits exactly with no force; the jacket heats the rod uniformly to the set rise above that temperature and does not heat the frame.", "boundary_condition", ("dT",)),
         Assumption("A-elastic", "The rod obeys Hooke's law with the stated Young's modulus, the expansion coefficient is constant, the strains are small, the rod stays straight without buckling and is free to expand sideways, so the stress is E alpha dT whatever its length.", "modelling", ("alpha", "E", "dd"))),
        _spec("A stout aluminium rod of circular cross-section, of diameter {dd} mm, stands end to end between two rigid walls of a massive frame. The walls do not move and the frame does not change its size, its temperature being held at that of the room. At the temperature of the room the rod fits between the walls exactly, pressing on them with no force, and that is its state when today's session begins. "
              "A heating jacket round the rod, run by a controller, heats the rod uniformly to a set rise above the temperature of the room and holds it there, without heating the frame. The rod has a linear expansion coefficient α = {alpha} per kelvin that is constant over the temperatures here, "
              "and Young's modulus E = {E} GPa, a gigapascal being a thousand million pascals. It obeys Hooke's law, its strains are small, it stays straight without buckling, and it is free to expand sideways. "
              "When today's session begins the controller of the jacket is set to a rise of {dT} K above the temperature of the room, and the jacket is not yet switched on.",
              "What force does the rod exert on each wall once the jacket holds it at the set rise, counting the setting as it stands while the jacket is on?",
              "force that the rod exerts on each wall", "kN",
              "A separate rod B in another frame presses with {v} {u}, but it is unrelated to this rod.",
              "A reference rod B presses with {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the rod.", "W", equivalent="N",
              formats={"dd": ".2f", "alpha": ".2g", "E": ".3g", "dT": ".3g"}),
        ("dT", 1.2), _solve_clamped_rod, 4,
        "the force from the compatibility of the free expansion alpha L dT and the elastic shortening F L/(E A) for a rod of an arbitrary length, solved by bracketing, instead of E alpha dT A",
        solver_rel_tol=1e-9,
        instances=({"dd": 8.0, "alpha": 2.3e-5, "E": 70.0, "dT": 20.0},
                   {"dd": 7.0, "alpha": 2.3e-5, "E": 70.0, "dT": 30.0},
                   {"dd": 9.0, "alpha": 2.3e-5, "E": 69.0, "dT": 15.0},
                   {"dd": 10.0, "alpha": 2.4e-5, "E": 70.0, "dT": 25.0}))


def s606_radius_of_a_powder_ring_of_silicon_on_a_flat_detector() -> Structure:
    return Structure(
        "S606", "Radius of the powder-diffraction ring of silicon from its planes with Miller indices two, two, zero on a flat detector moved back along the beam", "solid state",
        "cubic_plane_spacing_bragg_first_order_debye_scherrer_cone_ring_on_flat_detector_detector_moved_back",
        (_in("lam", "length", "nm", "wavelength of the X-rays", 0.07107, (0.07, 0.072), provenance="assumed"),
         _in("a", "length", "nm", "lattice constant of silicon", 0.5431, (0.543, 0.5432), provenance="assumed"),
         _in("D", "length", "mm", "distance of the detector from the powder when today's session begins", 100.0, (80.0, 150.0)),
         _co("d", "length", "nm", "spacing of the planes with Miller indices two, two, zero", "a/sqrt(8)"),
         _co("th", "angle", "deg", "Bragg angle of the first-order reflection from these planes", "asin(lam/(2*d))"),
         _co("r", "length", "mm", "radius of the ring on the detector", "D*tan(2*th)")),
        "r",
        (Assumption("A-bragg", "Silicon has a cubic lattice with the stated lattice constant; the planes with Miller indices two, two, zero are spaced a/sqrt(8) apart; the grains that meet Bragg's law in first order send the X-rays along a cone of half-angle two theta about the beam.", "modelling", ("lam", "a")),
         Assumption("A-detector", "The powder layer is thin and the beam narrow; the flat detector is square to the beam with the beam through its centre, large enough to hold the whole ring, at its distance from the powder; refraction is neglected.", "boundary_condition", ("D",))),
        _spec("A thin layer of silicon powder sits in a narrow X-ray beam of wavelength λ = {lam} nm. Silicon has a cubic lattice with the lattice constant a = {a} nm, and its lattice planes with Miller indices two, two and zero are spaced d = a divided by the square root of eight apart. "
              "The grains that meet Bragg's law in first order for these planes, λ = two d sin θ, send X-rays along a cone of half-angle two θ about the beam; refraction is neglected. The cone strikes a flat detector that stands square to the beam, with the beam passing through its centre, and draws a ring on it; the detector is large enough to hold the whole ring. "
              "When today's session begins the detector is {D} mm from the powder, and the X-ray shutter is not yet open.",
              "What is the radius of the ring from these planes on the detector, counting the detector where it stands while the shutter is open?",
              "radius of the ring on the detector", "mm",
              "A separate ring B on another detector has a radius of {v} {u}, but it is unrelated to this powder.",
              "A reference ring B has a radius of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", equivalent="cm",
              formats={"lam": ".4g", "a": ".4g", "D": ".3g"}),
        ("D", 1.3), _solve_powder_ring, 3,
        "the Bragg angle found by bracketing the Bragg condition and the radius from the cone of half-angle two theta, instead of the closed arcsine",
        solver_rel_tol=1e-9,
        instances=({"lam": 0.07107, "a": 0.5431, "D": 100.0},
                   {"lam": 0.07107, "a": 0.5431, "D": 120.0},
                   {"lam": 0.07093, "a": 0.5431, "D": 90.0},
                   {"lam": 0.07107, "a": 0.5431, "D": 140.0}))


def s607_brillouin_shift_of_a_fused_silica_cylinder() -> Structure:
    return Structure(
        "S607", "Frequency shift of the Brillouin line from the longitudinal phonons of a fused silica cylinder at the angle of a collecting arm", "solid state",
        "brillouin_scattering_phonon_wave_number_twice_light_wave_number_sine_half_angle_sound_speed_collecting_arm_turned",
        (_in("lam", "length", "nm", "vacuum wavelength of the laser", 532.0, (500.0, 650.0), provenance="assumed"),
         _in("n", "ratio", "1", "refractive index of the glass at the laser wavelength", 1.461, (1.45, 1.47), provenance="assumed"),
         _in("v", "speed", "m/s", "speed of longitudinal sound in the glass", 5960.0, (5900.0, 6000.0), provenance="assumed"),
         _in("th", "angle", "deg", "scattering angle at which the collecting arm stands when today's session begins", 90.0, (60.0, 120.0)),
         _co("k", "wavenumber", "rad/m", "wave number of the light inside the glass", "2*pi*n/lam"),
         _co("q", "wavenumber", "rad/m", "wave number of the phonon", "2*k*sin(th/2)"),
         _co("W", "angular_frequency", "rad/s", "angular frequency of the phonon", "v*q"),
         _co("fB", "frequency", "GHz", "frequency shift of the Brillouin line", "W/(2*pi)")),
        "fB",
        (Assumption("A-scatter", "The scattering wave vector is the difference of the scattered and incident light wave vectors, both of magnitude 2 pi n/lambda since the shift is tiny; the phonon is longitudinal with the stated speed in every direction; the shift equals the phonon frequency v q/(2 pi).", "modelling", ("lam", "n", "v")),
         Assumption("A-geometry", "The laser enters along a diameter and the collected light leaves along a radius, both square to the curved surface, so neither is bent and the angle of the arm is the scattering angle inside the glass; the glass is transparent at the laser wavelength.", "boundary_condition", ("th",))),
        _spec("A cylinder of fused silica glass stands upright in a Brillouin scattering set-up. A laser beam of vacuum wavelength λ = {lam} nm enters it along a diameter, and light scattered at the axis is collected along a radius by an arm that turns about the axis; both beams cross the curved surface at right angles and are not bent there, so the angle of the arm is the scattering angle θ inside the glass, between the direction of the laser beam and that of the collected light. "
              "The glass is isotropic, its refractive index at this wavelength is n = {n}, and longitudinal sound travels in it at v = {v} m/s in every direction. The glass absorbs light only at wavelengths shorter than its absorption edge, and the laser wavelength is longer than that edge, so the glass is transparent to the laser light. "
              "The light inside the glass has the wave number k = two π n / λ, and it is scattered by a longitudinal phonon whose wave vector is the difference of the wave vectors of the scattered and the incident light; the frequency shift is so small that both have the wave number k, so the phonon has the wave number q = two k sin(θ / two), and the shift of the Brillouin line equals the phonon frequency v q / (two π). "
              "When today's session begins the collecting arm stands at a scattering angle of {th} degrees, and the scan of the interferometer has not started.",
              "What is the frequency shift of the Brillouin line from the longitudinal phonons, counting the arm where it stands while the scan runs?",
              "frequency shift of the Brillouin line from the longitudinal phonons", "GHz",
              "A separate sample B on another table shows a shift of {v} {u}, but it is unrelated to this glass.",
              "A reference sample B shows a shift of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scattering.", "W", equivalent="MHz",
              formats={"lam": ".3g", "n": ".4g", "v": ".4g", "th": ".3g"}),
        ("th", 1.2), _solve_brillouin, 4,
        "the incident and scattered wave vectors written as vectors in the plane of the arm and the phonon wave vector as their difference, instead of two k sin(theta/2)",
        solver_rel_tol=1e-9,
        instances=({"lam": 532.0, "n": 1.461, "v": 5960.0, "th": 90.0},
                   {"lam": 532.0, "n": 1.461, "v": 5960.0, "th": 70.0},
                   {"lam": 633.0, "n": 1.457, "v": 5960.0, "th": 90.0},
                   {"lam": 532.0, "n": 1.461, "v": 5960.0, "th": 100.0}))


def s608_fall_of_a_bragg_angle_of_silicon_on_a_heating_stage() -> Structure:
    return Structure(
        "S608", "Fall of the Bragg angle of a silicon crystal on a heating stage, from the linear thermal expansion of its lattice", "solid state",
        "linear_expansion_of_lattice_constant_cube_face_planes_quarter_spacing_bragg_angle_difference_stage_setting_raised",
        (_in("a0", "length", "nm", "lattice constant of silicon at the temperature of the room", 0.5431, (0.543, 0.5432), provenance="assumed"),
         _in("alpha", "expansion_coefficient", "1/K", "linear expansion coefficient of silicon, constant over the temperatures here", 2.6e-6, (2.5e-6, 2.7e-6), provenance="assumed"),
         _in("lam", "length", "nm", "wavelength of the X-rays", 0.15406, (0.154, 0.1541), provenance="assumed"),
         _in("dT", "temperature", "K", "rise above the temperature of the room to which the stage controller is set when today's session begins", 180.0, (100.0, 300.0)),
         _co("aT", "length", "nm", "lattice constant at the temperature of the stage", "a0*(1 + alpha*dT)"),
         _co("d", "length", "nm", "spacing of the planes parallel to a cube face at the temperature of the stage", "aT/4"),
         _co("th", "angle", "deg", "Bragg angle of the first-order reflection at the temperature of the stage", "asin(lam/(2*d))"),
         _co("th0", "angle", "deg", "Bragg angle of the same reflection at the temperature of the room", "asin(lam/(2*(a0/4)))"),
         _co("dth", "angle", "mdeg", "fall of the Bragg angle from its value at the temperature of the room", "th0 - th")),
        "dth",
        (Assumption("A-lattice", "Silicon has a cubic lattice whose constant grows linearly, a = a0 (1 + alpha dT) with dT the rise above the temperature of the room, with a constant coefficient; the planes parallel to a cube face that reflect are a quarter of the lattice constant apart; Bragg's law in first order with a fixed wavelength, refraction neglected.", "modelling", ("a0", "alpha", "lam")),
         Assumption("A-stage", "The crystal rests free on the stage and expands freely; the controller holds it uniformly at the set rise above the temperature of the room while the scan runs.", "boundary_condition", ("dT",))),
        _spec("A silicon single crystal rests free on a heating stage in an X-ray diffractometer, so that it can expand freely, and the controller of the stage holds it uniformly at a set rise ΔT above the temperature of the room. Silicon has a cubic lattice; its lattice constant is a₀ = {a0} nm at the temperature of the room and grows linearly with the rise, a = a₀ (one + α ΔT), with the linear expansion coefficient α = {alpha} per kelvin, constant over the temperatures here. "
              "The diffractometer records the first-order Bragg reflection, λ = two d sin θ, of X-rays of wavelength λ = {lam} nm from the lattice planes parallel to a cube face whose spacing d is a quarter of the lattice constant; the wavelength does not change, and refraction in the crystal is neglected. "
              "When today's session begins the controller of the stage is set to a rise of {dT} K above the temperature of the room, and the scan of the diffractometer has not started.",
              "By how much is the Bragg angle of this reflection smaller than its value at the temperature of the room, counting the setting of the stage as it stands while the scan runs?",
              "fall of the Bragg angle of the reflection from its value at the temperature of the room", "mdeg",
              "A separate crystal B on another stage shows a fall of {v} {u}, but it is unrelated to this crystal.",
              "A reference crystal B shows a fall of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", equivalent="deg",
              formats={"a0": ".4g", "alpha": ".2g", "lam": ".5g", "dT": ".3g"}),
        ("dT", 1.2), _solve_bragg_shift, 4,
        "the lattice constant integrated numerically from da/dT = alpha a0 and both Bragg angles found by bracketing the Bragg condition, instead of the closed arcsines",
        solver_rel_tol=1e-7,
        instances=({"a0": 0.5431, "alpha": 2.6e-6, "lam": 0.15406, "dT": 180.0},
                   {"a0": 0.5431, "alpha": 2.6e-6, "lam": 0.15406, "dT": 230.0},
                   {"a0": 0.5431, "alpha": 2.6e-6, "lam": 0.15406, "dT": 130.0},
                   {"a0": 0.5431, "alpha": 2.7e-6, "lam": 0.15406, "dT": 280.0}))


def s609_debye_heat_capacity_of_a_silicon_crystal_from_its_sound_speeds() -> Structure:
    return Structure(
        "S609", "Heat capacity of a silicon crystal on the cold stage of a cryostat, from the Debye temperature that its sound speeds give", "solid state",
        "debye_mean_sound_speed_debye_temperature_from_atom_density_low_temperature_t_cubed_heat_capacity_cryostat_setting_raised",
        (_in("n", "number_density", "1/m^3", "number of atoms per cubic metre of silicon", 5.0e28, (4.9e28, 5.1e28), provenance="assumed"),
         _in("V", "volume", "cm^3", "volume of the crystal", 1.5, (0.5, 3.0)),
         _in("vL", "speed", "m/s", "longitudinal sound speed of the crystal", 8430.0, (8000.0, 9000.0), provenance="assumed"),
         _in("vT", "speed", "m/s", "transverse sound speed of the crystal", 5840.0, (5500.0, 6000.0), provenance="assumed"),
         _in("hb", "action", "J*s", "reduced Planck constant, a stated constant", 1.055e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("kB", "heat_capacity", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.37e-23, 1.39e-23), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the cryostat controller when today's session begins", 8.0, (5.0, 12.0)),
         _co("vD", "speed", "m/s", "Debye speed of the crystal", "(3/(1/vL**3 + 2/vT**3))**(1/3)"),
         _co("thD", "temperature", "K", "Debye temperature of the crystal", "hb*vD*(6*pi**2*n)**(1/3)/kB"),
         _co("Nat", "ratio", "1", "number of atoms in the crystal", "n*V"),
         _co("Cp", "heat_capacity", "mJ/K", "heat capacity of the crystal", "12*pi**4/5*Nat*kB*(T/thD)**3")),
        "Cp",
        (Assumption("A-debye", "The crystal follows the Debye model with the Debye speed from 3/vD^3 = 1/vL^3 + 2/vT^3 and the Debye temperature hbar vD (6 pi^2 n)^(1/3)/kB; every temperature here is far below the Debye temperature, so the heat capacity is the T-cubed law (12 pi^4/5) N kB (T/thetaD)^3.", "modelling", ("n", "vL", "vT", "hb", "kB")),
         Assumption("A-cryostat", "The silicon is pure with no free carriers at these temperatures, so only the lattice holds heat; the controller holds the crystal at its setting and the measuring heat pulses are too small to change its temperature appreciably.", "boundary_condition", ("V", "T"))),
        _spec("A crystal of pure silicon, with no free carriers at the temperatures here, sits on the cold stage of a cryostat whose controller holds it at its setting. In the Debye model the crystal has n = {n} atoms per cubic metre and the volume V = {V} cm³, a cubic centimetre being a millionth of a cubic metre; "
              "its longitudinal sound speed is v_L = {vL} m/s and its transverse sound speed v_T = {vT} m/s, both the same in every direction, and its Debye speed v_D follows from three / v_D³ = one / v_L³ + two / v_T³. Its Debye temperature is θ_D = ħ v_D q_D / kB, where q_D is the cube root of six π² n, with ħ = {hb} J s and kB = {kB} J/K. "
              "Every temperature here is far below θ_D, so the heat capacity of the crystal follows the Debye T³ law, C = (twelve π⁴ / five) N kB (T / θ_D)³, where N is the number of atoms in the crystal; only the lattice holds heat, and the small heat pulses of the measurement do not change the temperature appreciably. "
              "When today's session begins the controller is set to {T} K, and the measurement of the heat capacity has not started.",
              "What is the heat capacity of the crystal, counting the temperature of the stage as it stands while the heat capacity is measured?",
              "heat capacity of the crystal", "mJ/K",
              "A separate crystal B in another cryostat has {v} {u}, but it is unrelated to this crystal.",
              "A reference crystal B has {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the crystal.", "W", equivalent="J/K",
              formats={"n": ".2g", "V": ".2g", "vL": ".4g", "vT": ".4g", "hb": ".4g", "kB": ".4g", "T": ".2f"}),
        ("T", 1.2), _solve_debye_heat_capacity, 7,
        "the full Debye integral 9 N kB (T/theta)^3 times the integral of x^4 e^x/(e^x - 1)^2 up to theta/T, integrated numerically, instead of the closed T-cubed law",
        solver_rel_tol=1e-9,
        instances=({"n": 5.0e28, "V": 1.5, "vL": 8430.0, "vT": 5840.0, "hb": 1.055e-34, "kB": 1.381e-23, "T": 8.0},
                   {"n": 5.0e28, "V": 2.0, "vL": 8430.0, "vT": 5840.0, "hb": 1.055e-34, "kB": 1.381e-23, "T": 6.0},
                   {"n": 5.0e28, "V": 1.0, "vL": 8430.0, "vT": 5840.0, "hb": 1.055e-34, "kB": 1.381e-23, "T": 9.0},
                   {"n": 5.0e28, "V": 2.5, "vL": 8430.0, "vT": 5840.0, "hb": 1.055e-34, "kB": 1.381e-23, "T": 7.0}))


def s610_rise_of_the_reading_of_a_gouy_balance() -> Structure:
    return Structure(
        "S610", "Rise of the reading of a Gouy balance that holds a column of a paramagnetic salt obeying Curie's law in the field of an electromagnet", "solid state",
        "gouy_method_curie_law_volume_susceptibility_end_field_squared_force_over_g_balance_thermostat_setting_raised",
        (_in("A", "area", "cm^2", "inner cross-sectional area of the tube", 0.50, (0.3, 0.8)),
         _in("kI", "field_per_current", "mT/A", "field between the poles for each ampere in the coils", 200.0, (150.0, 250.0)),
         _in("I", "current", "A", "current in the coils of the magnet while it is on", 4.0, (3.0, 5.0)),
         _in("Cc", "temperature", "K", "Curie constant of the volume susceptibility of the salt as packed", 0.050, (0.03, 0.08), provenance="assumed"),
         _in("mu0", "permeability", "T*m/A", "permeability of free space, a stated constant", 1.257e-6, (1.25e-6, 1.26e-6), provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("T", "temperature", "K", "temperature setting of the thermostat controller when today's session begins", 290.0, (270.0, 330.0)),
         _co("chi", "ratio", "1", "volume susceptibility of the salt at the temperature of the thermostat", "Cc/T"),
         _co("B", "magnetic_field", "T", "field at the lower end of the column", "kI*I"),
         _co("Fz", "force", "N", "downward magnetic force on the column", "chi*A*B**2/(2*mu0)"),
         _co("dm", "mass", "mg", "rise of the reading of the balance", "Fz/g")),
        "dm",
        (Assumption("A-gouy", "The volume susceptibility follows Curie's law chi = C/T and is small; the lower end of the column is in the uniform field between the poles and the upper end where the field is negligible, so the downward force is chi A B^2/(2 mu0); the air and the glass contribute nothing.", "modelling", ("A", "Cc", "mu0")),
         Assumption("A-thermostat", "The field is proportional to the coil current; the thermostat holds the salt at its setting while the field is on, and the balance shows the force as a rise of its reading by the force over g.", "boundary_condition", ("kI", "I", "g", "T"))),
        _spec("In a Gouy balance a long, narrow glass tube packed with a powdered paramagnetic salt hangs from a balance inside a thermostatted chamber, not touching it, with the lower end of the column of salt in the uniform field between the flat poles of an electromagnet and its upper end high above, where the field is negligible. "
              "The tube has the inner cross-sectional area A = {A} cm², a square centimetre being a ten-thousandth of a square metre. The field between the poles is proportional to the current in the coils of the magnet, {kI} mT for each ampere, and the coil current is {I} A while it is on. "
              "The controller of the chamber holds the salt at its setting, and the field does not warm it. The volume susceptibility of the salt as packed follows Curie's law, χ = C / T, with C = {Cc} K, and it is small; the susceptibility of the air and the magnetism of the glass are negligible. "
              "The column is then pulled down with the force χ A B² / (two μ₀), where B is the field at its lower end and μ₀ = {mu0} T m/A, and the balance shows this force as a rise of its reading by the force divided by g = {g} m/s². "
              "When today's session begins the controller of the chamber is set to {T} K, and the coil current is not yet switched on.",
              "By how much does the reading of the balance rise when the field is on, counting the temperature of the salt as it stands while the field is on?",
              "rise of the reading of the balance when the field is on", "mg",
              "A separate balance B at another magnet rises by {v} {u}, but it is unrelated to this tube.",
              "A reference balance B rises by {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the balance.", "W", equivalent="g",
              formats={"A": ".2f", "kI": ".3g", "I": ".2f", "Cc": ".2g", "mu0": ".4g", "g": ".3g", "T": ".3g"}),
        ("T", 1.1), _solve_gouy, 7,
        "the force density (chi/mu0) B dB/dz integrated numerically along the column through a field that falls smoothly from the pole gap to nothing, instead of the closed end-field formula",
        solver_rel_tol=1e-8,
        instances=({"A": 0.50, "kI": 200.0, "I": 4.0, "Cc": 0.050, "mu0": 1.257e-6, "g": 9.81, "T": 290.0},
                   {"A": 0.40, "kI": 200.0, "I": 3.5, "Cc": 0.050, "mu0": 1.257e-6, "g": 9.81, "T": 300.0},
                   {"A": 0.60, "kI": 180.0, "I": 4.5, "Cc": 0.040, "mu0": 1.257e-6, "g": 9.81, "T": 285.0},
                   {"A": 0.50, "kI": 220.0, "I": 4.0, "Cc": 0.060, "mu0": 1.257e-6, "g": 9.81, "T": 295.0}))


ALL = (s601_extension_of_a_steel_wire_in_a_searle_apparatus, s602_pull_between_the_pole_faces_of_an_electromagnet, s603_mean_phonon_number_of_the_optical_mode_of_silicon,
       s604_deflection_of_a_clamped_steel_strip_at_its_hanger, s605_force_of_a_heated_aluminium_rod_on_rigid_walls, s606_radius_of_a_powder_ring_of_silicon_on_a_flat_detector,
       s607_brillouin_shift_of_a_fused_silica_cylinder, s608_fall_of_a_bragg_angle_of_silicon_on_a_heating_stage, s609_debye_heat_capacity_of_a_silicon_crystal_from_its_sound_speeds,
       s610_rise_of_the_reading_of_a_gouy_balance)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S601": "introductory", "S602": "introductory", "S603": "introductory", "S604": "intermediate", "S605": "intermediate",
    "S606": "intermediate", "S607": "upper-university", "S608": "upper-university", "S609": "upper-university", "S610": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S601": _plan(
        "S601",
        "The extension of a wire that obeys Hooke's law is F L/(A E), with F the weight of the slotted masses on the hanger. Find the weight, then the extension.",
        {"F": ("Weight of the slotted masses, F = M g", "The masses hang still on the hanger, so the wire carries their weight."),
         "dL": ("Extension, dL = F L / (A E)", "Hooke's law: the strain F/(A E) times the length.")},
        "A heavier load stretches the wire in proportion; a strain of about a thousandth is ordinary for steel wire."),
    "S602": _plan(
        "S602",
        "The magnetic circuit gives the field in the gap from the turns, the current, the gap and the iron path over the relative permeability; the pull between the faces is B^2 A/(2 mu0). Find the field, then the force.",
        {"B": ("Field in the gap, B = mu0 N I / (g + l/mu_r)", "Ampere's circuital law round the core and the gap, with B the same in both."),
         "F": ("Pull between the faces, F = B^2 A / (2 mu0)", "The magnetic pressure B^2/(2 mu0) on each pole face.")},
        "A wider gap lowers the field and the pull falls roughly as the inverse square of the gap."),
    "S603": _plan(
        "S603",
        "The mode is one harmonic oscillator of energy h c nu per phonon; its mean occupation in equilibrium is the Bose-Einstein value. Find the ratio of the phonon energy to kB T, then the occupation.",
        {"x": ("Ratio x = h c nu / (kB T)", "The phonon energy from the wavenumber over the thermal energy."),
         "nph": ("Mean occupation, n = 1/(exp(x) - 1)", "Bose-Einstein statistics of a single harmonic mode.")},
        "With x of about two and a half the mode is mostly empty; warming raises the occupation."),
    "S604": _plan(
        "S604",
        "A clamped strip with a point load deflects by F a^3/(3 E I) at the load. Find the second moment of area, the weight, then the deflection.",
        {"I2": ("Second moment of area, I = w t^3 / 12", "A rectangle of width w and vertical thickness t bending about its horizontal axis."),
         "F": ("Weight of the hanger and its load, F = M g", "The hanger hangs still from its loop."),
         "y": ("Deflection at the load, y = F a^3 / (3 E I)", "The standard result of the beam equation for a cantilever with a point load at a.")},
        "Sliding the hanger outward raises the deflection as the cube of its distance from the clamp."),
    "S605": _plan(
        "S605",
        "The rod cannot lengthen, so the elastic strain cancels the free thermal strain alpha dT; the stress is E alpha dT and the force is the stress times the area of the circular cross-section. Find the area, the stress, then the force.",
        {"A": ("Area of the circular cross-section, A = pi d^2 / 4", "The rod is a cylinder of the stated diameter."),
         "sig": ("Thermal stress, sigma = E alpha dT", "Hooke's law for the compressive strain that cancels the free expansion."),
         "Fw": ("Force on each wall, F = sigma A", "The uniform stress over the cross-section of the rod.")},
        "The length of the rod drops out: a longer rod would expand more but needs proportionally more shortening."),
    "S606": _plan(
        "S606",
        "The spacing of the planes follows from the cubic lattice constant; Bragg's law in first order gives theta; the reflected X-rays form a cone of half-angle two theta, which meets the flat detector in a ring of radius D tan(2 theta). Find d, theta, then the radius.",
        {"d": ("Plane spacing, d = a / sqrt(8)", "For a cubic lattice the planes (h k l) are a/sqrt(h^2 + k^2 + l^2) apart; here h^2 + k^2 + l^2 = 8."),
         "th": ("Bragg angle, sin(theta) = lambda / (2 d)", "Bragg's law in first order."),
         "r": ("Ring radius, r = D tan(2 theta)", "The reflected rays make the angle two theta with the beam and meet the detector at the distance D.")},
        "A detector farther back draws a larger ring in proportion to its distance."),
    "S607": _plan(
        "S607",
        "The phonon that scatters the light carries the difference of the light wave vectors, of magnitude 2 k sin(theta/2) with k = 2 pi n/lambda; its frequency is v q/(2 pi), which is the shift. Find k, q, the angular frequency, then the shift.",
        {"k": ("Light wave number in the glass, k = 2 pi n / lambda", "The vacuum wavelength shortened by the refractive index."),
         "q": ("Phonon wave number, q = 2 k sin(theta/2)", "The difference of two wave vectors of equal length k at the angle theta."),
         "W": ("Phonon angular frequency, Omega = v q", "Longitudinal sound with the stated speed."),
         "fB": ("Brillouin shift, f = Omega / (2 pi)", "The shift equals the phonon frequency.")},
        "At right angles the shift is the backscattering shift 2 n v/lambda times sin 45 degrees, about twenty-three gigahertz."),
    "S608": _plan(
        "S608",
        "The set rise sets the lattice constant through the linear expansion; the planes parallel to a cube face are a quarter of it apart; Bragg's law gives the angle on the heated stage and at the temperature of the room; the answer is their difference. Find a, d, theta, theta0, then the fall.",
        {"aT": ("Lattice constant, a = a0 (1 + alpha dT)", "Linear expansion with a constant coefficient over the rise above the temperature of the room."),
         "d": ("Plane spacing of the cube-face planes, d = a / 4", "The reflecting planes parallel to a cube face are a quarter of the lattice constant apart."),
         "th": ("Bragg angle on the heated stage, sin(theta) = lambda / (2 d)", "Bragg's law in first order."),
         "th0": ("Bragg angle at room temperature, sin(theta0) = lambda / (2 a0/4)", "The same reflection with the lattice constant at the temperature of the room."),
         "dth": ("Fall of the angle, theta0 - theta", "The difference of the two angles in millidegrees.")},
        "For small expansions the fall is about tan(theta) alpha dT in radians, a few hundredths of a degree here."),
    "S609": _plan(
        "S609",
        "The Debye speed averages the three acoustic branches; the Debye temperature follows from it and the atom density; far below it the heat capacity is the T-cubed law. Find v_D, theta_D, N, then C.",
        {"vD": ("Debye speed, 3/v_D^3 = 1/v_L^3 + 2/v_T^3", "One longitudinal and two transverse branches."),
         "thD": ("Debye temperature, theta_D = hbar v_D (6 pi^2 n)^(1/3) / kB", "The Debye cut-off wave number holds one mode per atom per branch."),
         "Nat": ("Number of atoms in the crystal, N = n V", "The atom density times the volume."),
         "Cp": ("Heat capacity, C = (12 pi^4/5) N kB (T/theta_D)^3", "The low-temperature limit of the Debye model.")},
        "The heat capacity grows as the cube of the temperature, so a few kelvin more raise it severalfold."),
    "S610": _plan(
        "S610",
        "Curie's law gives the susceptibility at the thermostat temperature; the field follows from the coil current; the Gouy force on a column with one end in the field and the other in none is chi A B^2/(2 mu0); the balance shows it as that force over g. Find chi, B, the force, then the rise of the reading.",
        {"chi": ("Volume susceptibility from Curie's law, chi = C / T", "A paramagnetic salt with a small linear susceptibility."),
         "B": ("Field at the lower end, B = k I", "The field is proportional to the coil current."),
         "Fz": ("Gouy force, F = chi A B^2 / (2 mu0)", "The force density (chi/mu0) B dB/dz integrated along the column from the full field to none."),
         "dm": ("Rise of the reading, F / g", "The balance shows a downward force as a rise of the apparent mass.")},
        "A warmer salt is less susceptible, in inverse proportion to the absolute temperature, so the rise falls."),
}
