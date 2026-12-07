"""M250 phase 3, relativity and particle kinematics batch: ten new DECOY-v2 structures S381 to S390 (the final speed of a photon rocket, the
spot of a relativistic proton beam after a dipole and a drift pipe, the flight time of protons after a degrader plate, the energy that a
launcher must draw to bring a probe to a given speed, the conversion of high-energy photons in a lead sheet, the Cherenkov photons of a muon in an
acrylic plate, the final speed after a perfectly inelastic relativistic collision, the Lorentz factor of electrons after radiative losses in a plate,
the multiple-scattering angle of protons in a plate, the proper time of a muon crossing a concrete slab), with gold solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_thermostat.py`: a typed graph of input and computed nodes,
an independently coded numeric solver (an ODE in the mass or the depth, a trajectory integral through the field, a quadrature over the wavelength or
the speed, an invariant route through another frame), four numeric instantiations and a relevant edit that moves the answer. Every stated physical
constant (the speed of light, the rest energies, the elementary charge, the radiation lengths, the fine-structure constant) is an input node with
provenance "assumed" and its value is written in the base text. Every answer-deciding condition (inertial frame, beam in vacuum, no losses other than
the stated one, the model of the loss) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p3_rel.py`. No numeral
appears in a context except as an input node (fractions are written in words).

Level: S381, S382, S386, S387, S388, S389, S390 upper-university; S383, S384, S385 introductory. Relations (computed nodes): S381 3, S382 4, S383 4,
S384 3, S385 3, S386 4, S387 4, S388 4, S389 4, S390 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import quad, solve_ivp

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

C_FMT = {"e": ".4g"}


def _c() -> object:
    return _in("c", "speed", "km/s", "speed of light in vacuum, a stated constant", 299800.0, (299000.0, 300500.0), provenance="assumed")


def _mp() -> object:
    return _in("mc2", "energy", "MeV", "rest energy of the proton, a stated constant", 938.3, (935.0, 941.0), provenance="assumed")


# --- solvers (independent routes; SI inputs in input-node order) -------------------------------------------------------------------------


def _solve_photon_rocket(md, mf):
    # The rest mass M of the rocket falls while the light leaves backwards, and the speed obeys d(beta) = -(1 - beta^2) dM / M (the rapidity gained
    # is the logarithm of the mass lost over the mass); integrated from the starting mass down to the mass of the empty rocket.
    sol = solve_ivp(lambda m, y: [-(1.0 - y[0] ** 2) / m], (md + mf, md), [0.0], rtol=1e-12, atol=1e-14)
    return float(sol.y[0][-1])


def _solve_dipole_spot(t, b, length, drift, mc2, e, c):
    # The path of the proton through the field as an ODE in the arc length, d(theta)/ds = e c B / (pc), dx/ds = cos(theta), dy/ds = sin(theta), until the
    # path leaves the field region at x = L; then the straight drift to the screen.
    pc = math.sqrt(t * (t + 2.0 * mc2))
    curvature = e * c * b / pc

    def rhs(s, y):
        return [math.cos(y[2]), math.sin(y[2]), curvature]

    def leave(s, y):
        return y[0] - length

    leave.terminal = True
    sol = solve_ivp(rhs, (0.0, 10.0 * length + 10.0 / curvature), [0.0, 0.0, 0.0], events=leave, rtol=1e-12, atol=1e-14)
    y_exit, theta_exit = sol.y_events[0][0][1], sol.y_events[0][0][2]
    return float(y_exit + drift * math.tan(theta_exit))


def _solve_degrader_flight(t0, de, ell, x, ld, mc2, c):
    # The kinetic energy by integrating the constant loss over the thickness of the plate, then the speed from the momentum, beta = pc / (T + mc^2),
    # instead of the Lorentz factor, and the flight time over the drift path.
    sol = solve_ivp(lambda s, y: [-de / ell / t0], (0.0, x), [1.0], rtol=1e-12, atol=1e-14)  # the energy in units of its starting value
    tk = float(sol.y[0][-1]) * t0
    beta = math.sqrt(tk * (tk + 2.0 * mc2)) / (tk + mc2)
    return float(ld / (beta * c))


def _solve_launch_energy(m, b, eta, c):
    # The kinetic energy as the work integral of v dp from rest, p = m c beta / sqrt(1 - beta^2), by quadrature over the speed, divided by the efficiency.
    work, _ = quad(lambda s: m * c * c * s * (1.0 - s * s) ** -1.5, 0.0, b, epsabs=0.0, epsrel=1e-13)
    return float(work / eta)


def _solve_pair_conversion(x, x0):
    # The number of photons left in the beam as the solution of dN/dx = -(7/9) N / X0 through the sheet; the converted fraction is one less that.
    sol = solve_ivp(lambda s, y: [-(7.0 / 9.0) * y[0] / x0], (0.0, x), [1.0], rtol=1e-12, atol=1e-14)
    return float(1.0 - sol.y[0][-1])


def _solve_cherenkov_photons(pc, mc2, n, t, l1, l2, alpha):
    # The Frank-Tamm number per unit length and wavelength, 2 pi alpha sin^2(theta) / lambda^2, integrated over the band by quadrature and times the
    # thickness, with the Cherenkov angle from the speed in the plate (cos theta = 1 / (n beta)) and the speed from the Lorentz factor.
    gamma = math.sqrt(1.0 + (pc / mc2) ** 2)
    beta = math.sqrt(1.0 - 1.0 / gamma**2)
    sin2 = 1.0 - 1.0 / (n * beta) ** 2
    per_length, _ = quad(lambda lam: 2.0 * math.pi * alpha * sin2 / lam**2, l1, l2, epsabs=0.0, epsrel=1e-13)
    return float(per_length * t)


def _solve_inelastic_speed(m1, b, m2):
    # The route through the rest frame of the probe: the craft comes at speed b with momentum gamma m2 b and energy gamma m2 there, the combined
    # body moves on at the speed u = p / E in that frame, and the velocity addition brings the speed back to the frame of the craft.
    gamma = 1.0 / math.sqrt(1.0 - b * b)
    u = gamma * m2 * b / (m1 + gamma * m2)
    return float((b - u) / (1.0 - b * u))


def _solve_radiative_gamma(e0, x, x0, mc2):
    # The energy of an electron as the solution of dE/dx = -E / X0 through the plate, then the Lorentz factor as that energy over the rest energy.
    sol = solve_ivp(lambda s, y: [-y[0] / x0], (0.0, x), [1.0], rtol=1e-12, atol=1e-14)  # the energy in units of its starting value
    return float(sol.y[0][-1] * e0 / mc2)


def _solve_highland(t, x, x0, es, kh, mc2):
    # The speed and the momentum from the Lorentz factor, gamma = 1 + T / mc^2, beta = sqrt(1 - 1 / gamma^2), pc = mc^2 sqrt(gamma^2 - 1) (instead of the
    # product pc from the kinetic energy), then the Highland angle of the rms of the projected scattering.
    gamma = 1.0 + t / mc2
    beta = math.sqrt(1.0 - 1.0 / gamma**2)
    pc = mc2 * math.sqrt(gamma**2 - 1.0)
    ratio = x / x0
    return float(es / (beta * pc) * math.sqrt(ratio) * (1.0 + kh * math.log(ratio)))


def _solve_muon_proper_time(t0, de, ell, x, mc2, c):
    # The proper time as the integral of dy / (c gamma beta) along the path by quadrature, with the kinetic energy falling by the constant loss,
    # instead of the closed form through the rapidity.
    def inverse_speed(y):
        tk = t0 - de * y / ell
        return mc2 / (c * math.sqrt(tk * (tk + 2.0 * mc2)))

    value, _ = quad(inverse_speed, 0.0, x, epsabs=0.0, epsrel=1e-13)
    return float(value)


# --- structures ---------------------------------------------------------------------------------------------------------------------------


def s381_photon_rocket_final_speed() -> Structure:
    return Structure(
        "S381", "Final speed of a photon rocket that turns all its fuel into light", "special relativity", "photon_rocket_final_speed_mass_ratio_rapidity",
        (_in("md", "mass", "kg", "rest mass of the structure and the engine of the rocket", 500.0, (300.0, 1200.0)),
         _in("mf", "mass", "kg", "rest mass of the fuel at the start", 1500.0, (800.0, 2500.0)),
         _co("Mi", "mass", "kg", "rest mass of the rocket with its fuel at the start", "md + mf"),
         _co("rho", "ratio", "1", "ratio of the starting rest mass to the rest mass at the end of the burn", "Mi/md"),
         _co("beta", "ratio", "1", "speed of the rocket at the end of the burn in units of the speed of light", "(rho**2 - 1)/(rho**2 + 1)")),
        "beta",
        (Assumption("A-photon", "All the fuel is converted to light that leaves exactly backwards in the instantaneous rest frame of the rocket, and nothing else leaves the rocket.",
                    "modelling", ("md", "mf")),
         Assumption("A-frame", "The rocket starts at rest in an inertial frame far from every other body, and no force other than the push of the light acts on it.",
                    "boundary_condition", ("md", "mf"))),
        _spec("A photon rocket sits at rest in an inertial frame, far from every other body. The structure and the engine of the rocket have a rest mass of "
              "{md} kg, and it carries fuel with a rest mass of {mf} kg. The engine turns all of the fuel into light that leaves straight backwards from the "
              "rocket, and nothing but this light ever leaves the rocket. No force other than the push of that light acts on the rocket, and the burn ends "
              "when the fuel is used up.",
              "What is the speed of the rocket at the end of the burn, measured in the starting frame, as a fraction of the speed of light?",
              "speed of the rocket at the end of the burn", "1",
              "A separate rocket B in another country ends its burn at a fraction {v} of the speed of light, but it is unrelated to this rocket.",
              "A reference rocket B ends its burn at a fraction {v} of the speed of light.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the burn.", "W", equivalent="1"),
        ("md", 1.3), _solve_photon_rocket, 2,
        "the equation d(beta) = -(1 - beta^2) dM / M integrated over the falling rest mass, instead of the closed form (rho^2 - 1)/(rho^2 + 1) of the mass ratio",
        solver_rel_tol=1e-9,
        instances=({"md": 500.0, "mf": 1500.0}, {"md": 400.0, "mf": 1600.0}, {"md": 600.0, "mf": 1200.0}, {"md": 800.0, "mf": 1700.0}))


def s382_dipole_beam_spot_displacement() -> Structure:
    return Structure(
        "S382", "Displacement of the spot of a relativistic proton beam after a dipole magnet and a drift pipe", "special relativity",
        "relativistic_proton_dipole_bend_plus_drift_screen_displacement",
        (_in("T", "energy", "MeV", "kinetic energy of the protons", 200.0, (100.0, 400.0)),
         _in("B", "magnetic_field", "T", "magnetic field of the dipole magnet", 1.2, (0.8, 1.5)),
         _in("L", "length", "m", "length of the field region along the initial direction of the beam", 0.5, (0.3, 0.6)),
         _in("D", "length", "m", "length of the straight drift pipe from the end of the field region to the screen", 3.0, (2.0, 5.0)),
         _in("mc2", "energy", "MeV", "rest energy of the proton, a stated constant", 938.3, (935.0, 941.0), provenance="assumed"),
         _in("e", "charge", "C", "elementary charge, a stated constant", 1.602e-19, (1.60e-19, 1.61e-19), provenance="assumed"),
         _c(),
         _co("pc", "energy", "MeV", "momentum of a proton times the speed of light", "sqrt(T*(T + 2*mc2))"),
         _co("r", "length", "m", "radius of the circular path of a proton in the field", "pc/(e*c*B)"),
         _co("th", "angle", "deg", "angle through which the beam is turned on leaving the field region", "asin(L/r)"),
         _co("y", "length", "m", "distance of the spot on the screen from the initial line of the beam", "r*(1 - cos(th)) + D*tan(th)")),
        "y",
        (Assumption("A-field", "The magnetic field is uniform and perpendicular to the beam inside the region of the stated length and zero outside it, the boundaries of the region are planes perpendicular to the initial direction of the beam, and radiation losses are neglected.",
                    "boundary_condition", ("B", "L")),
         Assumption("A-rel", "The motion is described by relativistic mechanics, with the momentum gamma m v, so that the radius of the path is p / (e B) with p c = sqrt(T (T + 2 mc^2)).",
                    "modelling", ("T", "mc2", "c", "e")),
         Assumption("A-weak", "The beam is weak enough for its own electric and magnetic fields to be neglected, the protons travel in vacuum, and the screen is perpendicular to the initial direction of the beam at the far end of the pipe.",
                    "boundary_condition", ("D",))),
        _spec("A beam of protons with a kinetic energy of {T} MeV travels in vacuum and enters a dipole magnet. The magnetic field of {B} T is uniform "
              "and perpendicular to the beam inside a region of length {L} m, measured along the initial direction of the beam, and it is zero outside "
              "that region; the boundaries of the region are planes perpendicular to the initial direction of the beam. After the magnet the protons drift "
              "along a straight vacuum pipe of length {D} m, measured along the initial direction of the beam, which starts at the end of the field region "
              "and ends at a screen perpendicular to the initial direction of the beam. The beam is weak enough for its own fields to be neglected, and radiation losses are neglected. Use relativistic "
              "mechanics, with momentum γ m v, and take the rest energy of the proton to be {mc2} MeV, e = {e} C and c = {c} km/s.",
              "How far from the initial line of the beam is the spot on the screen?", "distance of the spot on the screen from the initial line of the beam", "m",
              "A separate screen B in another laboratory shows a spot {v} {u} off its line, but it is unrelated to this screen.",
              "A reference beam B makes a spot {v} {u} off its line.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the bending.", "W", equivalent="cm", formats=C_FMT),
        ("D", 1.3), _solve_dipole_spot, 7,
        "the path of the proton through the field as an ODE in the arc length until it leaves the field region, then the straight drift, instead of the closed form r (1 - cos theta) + D tan theta",
        solver_rel_tol=1e-8,
        instances=({"T": 200.0, "B": 1.2, "L": 0.5, "D": 3.0, "mc2": 938.3, "e": 1.602e-19, "c": 299800.0},
                   {"T": 150.0, "B": 1.0, "L": 0.4, "D": 2.5, "mc2": 938.3, "e": 1.602e-19, "c": 299800.0},
                   {"T": 300.0, "B": 1.5, "L": 0.6, "D": 4.0, "mc2": 938.3, "e": 1.609e-19, "c": 300000.0},
                   {"T": 250.0, "B": 1.1, "L": 0.5, "D": 3.5, "mc2": 938.3, "e": 1.602e-19, "c": 299800.0}))


def s383_degrader_flight_time() -> Structure:
    return Structure(
        "S383", "Time of flight of protons over a drift path after a degrader plate", "special relativity",
        "relativistic_proton_constant_energy_loss_plate_then_flight_time",
        (_in("T0", "energy", "MeV", "kinetic energy of the protons before the plate", 80.0, (50.0, 200.0)),
         _in("dE", "energy", "MeV", "kinetic energy lost in each step of path length in the plate", 2.3, (1.5, 2.5)),
         _in("ell", "length", "mm", "length of path of a step in the plate", 5.0, (4.5, 6.0)),
         _in("x", "length", "mm", "thickness of the degrader plate", 40.0, (25.0, 70.0)),
         _in("Ld", "length", "m", "length of the drift path after the plate", 6.0, (3.0, 9.0)),
         _in("mc2", "energy", "MeV", "rest energy of the proton, a stated constant", 938.3, (935.0, 941.0), provenance="assumed"),
         _c(),
         _co("Tout", "energy", "MeV", "kinetic energy of the protons on leaving the plate", "T0 - dE*x/ell"),
         _co("gam", "ratio", "1", "Lorentz factor of the protons after the plate", "1 + Tout/mc2"),
         _co("bet", "ratio", "1", "speed of the protons after the plate in units of the speed of light", "sqrt(1 - 1/gam**2)"),
         _co("tof", "time", "ns", "time a proton takes to cross the drift path", "Ld/(bet*c)")),
        "tof",
        (Assumption("A-loss", "A proton loses kinetic energy at the constant rate of the stated amount in every stated length of path in the plate, and keeps its direction; the energy lost in the plate is the only loss.",
                    "modelling", ("dE", "ell", "x")),
         Assumption("A-drift", "After the plate the protons travel in vacuum along a straight path with no further energy loss, and relativistic mechanics applies.",
                    "boundary_condition", ("Ld", "mc2", "c"))),
        _spec("A beam of protons with a kinetic energy of {T0} MeV travels in vacuum and passes through a degrader plate of plastic, {x} mm thick, "
              "perpendicular to the beam. In the plastic each proton loses kinetic energy at a constant rate of {dE} MeV in every {ell} mm of its path, and it "
              "keeps its direction. After the plate the protons travel in vacuum along a straight drift path of length {Ld} m to a counter, with no further "
              "loss of energy. Use relativistic mechanics, and take the rest energy of the proton to be {mc2} MeV and c = {c} km/s.",
              "How long does a proton take to cross the drift path?", "time a proton takes to cross the drift path", "ns",
              "A separate counter B in another laboratory times its protons at {v} {u}, but it is unrelated to this counter.",
              "A reference beam B has a flight time of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flight.", "W", equivalent="μs"),
        ("x", 1.5), _solve_degrader_flight, 7,
        "the kinetic energy by integrating the constant loss over the thickness, then the speed from the momentum, beta = pc / (T + mc^2), instead of the Lorentz factor",
        solver_rel_tol=1e-9,
        instances=({"T0": 80.0, "dE": 2.3, "ell": 5.0, "x": 40.0, "Ld": 6.0, "mc2": 938.3, "c": 299800.0},
                   {"T0": 100.0, "dE": 2.0, "ell": 5.0, "x": 30.0, "Ld": 5.0, "mc2": 938.3, "c": 299800.0},
                   {"T0": 150.0, "dE": 2.5, "ell": 5.0, "x": 45.0, "Ld": 8.0, "mc2": 938.0, "c": 300000.0},
                   {"T0": 70.0, "dE": 1.6, "ell": 5.0, "x": 35.0, "Ld": 4.0, "mc2": 938.3, "c": 299800.0}))


def s384_launch_energy_for_probe() -> Structure:
    return Structure(
        "S384", "Energy that a launcher must draw to bring a space probe to a speed that is a large fraction of that of light", "special relativity",
        "relativistic_kinetic_energy_launch_efficiency_supply_energy",
        (_in("m", "mass", "kg", "rest mass of the hull and the engines of the probe", 1000.0, (500.0, 3000.0)),
         _in("b", "ratio", "1", "speed of the probe at the end of the launch in units of the speed of light", 0.6, (0.3, 0.9)),
         _in("eta", "ratio", "1", "fraction of the energy drawn from the supply that becomes kinetic energy of the probe", 0.4, (0.2, 0.6)),
         _c(),
         _co("gam", "ratio", "1", "Lorentz factor of the probe at the end of the launch", "1/sqrt(1 - b**2)"),
         _co("KE", "energy", "J", "kinetic energy of the probe at the end of the launch", "(gam - 1)*m*c**2"),
         _co("Es", "energy", "J", "energy that the launcher draws from its supply", "KE/eta")),
        "Es",
        (Assumption("A-launch", "The probe starts at rest in an inertial frame far from every other body, and the launcher gives it the stated speed relative to that frame; relativistic mechanics applies.",
                    "boundary_condition", ("m", "b")),
         Assumption("A-eff", "A fixed fraction of the energy drawn from the supply becomes kinetic energy of the probe, and the rest is lost as heat in the launcher; the rest mass of the probe is constant.",
                    "modelling", ("eta",)),
         Assumption("A-c", "The speed of light has the stated value.", "modelling", ("c",))),
        _spec("A launcher brings a space probe from rest, in an inertial frame far from every other body, to a speed of {b} times the speed of light "
              "in that frame. The hull and the engines of the probe have a rest mass of {m} kg, and the probe does not lose any of its mass. Only a fraction "
              "{eta} of the energy that the launcher draws from its supply ends up as kinetic energy of the probe, and the rest is lost as heat in the "
              "launcher. Use relativistic mechanics, and take c = {c} km/s.",
              "How much energy must the launcher draw from its supply?", "energy that the launcher must draw from its supply", "J",
              "A separate launcher B in another country draws {v} {u} from its supply, but it is unrelated to this launcher.",
              "A reference launcher B draws {v} {u} from its supply.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the launch.", "W", equivalent="kJ"),
        ("m", 1.3), _solve_launch_energy, 4,
        "the kinetic energy as the work integral of v dp from rest by quadrature over the speed, divided by the efficiency, instead of (gamma - 1) m c^2",
        solver_rel_tol=1e-9,
        instances=({"m": 1000.0, "b": 0.6, "eta": 0.4, "c": 299800.0},
                   {"m": 800.0, "b": 0.5, "eta": 0.35, "c": 299800.0},
                   {"m": 1500.0, "b": 0.7, "eta": 0.45, "c": 300000.0},
                   {"m": 600.0, "b": 0.8, "eta": 0.3, "c": 299800.0}))


def s385_photon_conversion_fraction() -> Structure:
    return Structure(
        "S385", "Fraction of high-energy photons that convert to pairs in a lead sheet", "particle physics",
        "high_energy_photon_pair_conversion_probability_seven_ninths_radiation_length",
        (_in("x", "length", "mm", "thickness of the lead sheet", 3.0, (1.0, 6.0)),
         _in("X0", "length", "mm", "radiation length of lead, a stated constant", 5.6, (5.4, 6.4), provenance="assumed"),
         _co("tau", "ratio", "1", "thickness of the sheet in units of the mean free path for conversion", "7*x/(9*X0)"),
         _co("Tr", "ratio", "1", "fraction of the photons that passes through the sheet without converting", "exp(-tau)"),
         _co("Pc", "ratio", "1", "fraction of the photons that converts in the sheet", "1 - Tr")),
        "Pc",
        (Assumption("A-asymptotic", "The photon energy is high enough for the probability of conversion per unit path to have its constant high-energy value, seven ninths of the inverse of the radiation length.",
                    "modelling", ("X0",)),
         Assumption("A-beam", "Only conversion removes photons from the beam, the sheet has parallel faces and covers the whole beam, and the beam is perpendicular to the sheet.",
                    "boundary_condition", ("x",))),
        _spec("A narrow beam of high-energy photons strikes a sheet of lead, {x} mm thick, perpendicular to its faces; every sheet in the way of the beam covers the whole beam. The "
              "photon energy is high enough for a photon to convert into an electron-positron pair with a constant probability per unit path, equal to seven "
              "ninths of the inverse of the radiation length of lead, which is {X0} mm. Only conversion removes photons from the beam.",
              "What fraction of the photons converts in the lead that the beam crosses?", "fraction of the photons that converts in the lead that the beam crosses", "1",
              "A separate sheet B in another laboratory converts a fraction {v} of its photons, but it is unrelated to this sheet.",
              "A reference sheet B converts a fraction {v} of its photons.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the conversion.", "W", equivalent="1"),
        ("x", 1.5), _solve_pair_conversion, 2,
        "the number of photons left in the beam as the solution of dN/dx = -(7/9) N / X0 through the sheet, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"x": 3.0, "X0": 5.6}, {"x": 2.5, "X0": 5.6}, {"x": 5.0, "X0": 6.0}, {"x": 1.5, "X0": 5.8}))


def s386_cherenkov_photons_in_plate() -> Structure:
    return Structure(
        "S386", "Number of Cherenkov photons emitted by a muon in an acrylic plate", "special relativity",
        "cherenkov_frank_tamm_photon_count_in_band_from_muon_momentum",
        (_in("pc", "energy", "MeV", "momentum of the muon times the speed of light", 500.0, (200.0, 1000.0)),
         _in("mc2", "energy", "MeV", "rest energy of the muon, a stated constant", 105.7, (105.0, 106.5), provenance="assumed"),
         _in("n", "ratio", "1", "refractive index of the acrylic for light of the band", 1.49, (1.45, 1.52)),
         _in("t", "length", "mm", "thickness of the acrylic plate", 10.0, (5.0, 20.0)),
         _in("l1", "length", "nm", "shortest wavelength of the band that is counted", 400.0, (350.0, 450.0)),
         _in("l2", "length", "nm", "longest wavelength of the band that is counted", 700.0, (600.0, 750.0)),
         _in("alpha", "ratio", "1", "fine-structure constant, a stated constant", 0.007297, (0.0072, 0.0074), provenance="assumed"),
         _co("bet", "ratio", "1", "speed of the muon in units of the speed of light", "pc/sqrt(pc**2 + mc2**2)"),
         _co("cth", "ratio", "1", "cosine of the Cherenkov angle", "1/(n*bet)"),
         _co("s2", "ratio", "1", "square of the sine of the Cherenkov angle", "1 - cth**2"),
         _co("Nph", "ratio", "1", "number of photons of the band that the muon emits in the plate", "2*pi*alpha*t*(1/l1 - 1/l2)*s2")),
        "Nph",
        (Assumption("A-cherenkov", "The muon moves faster than light in the acrylic and emits Cherenkov light at the angle whose cosine is one over the product of the index and the speed of the muon in units of c; the mean number of photons per unit length and per unit wavelength is two pi alpha sin^2(theta) / lambda^2 (Frank and Tamm).",
                    "modelling", ("n", "alpha")),
         Assumption("A-muon", "The muon crosses the plate perpendicular to its faces, is not slowed or deflected in it, and relativistic mechanics applies; the refractive index has the stated value throughout the band.",
                    "boundary_condition", ("pc", "t")),
         Assumption("A-muon-mass", "The rest energy of the muon has the stated value.", "modelling", ("mc2",))),
        _spec("A muon whose momentum times the speed of light is {pc} MeV crosses an acrylic plate of thickness {t} mm, perpendicular "
              "to its faces. Use relativistic mechanics, and take the rest energy of the muon to be {mc2} MeV. The refractive index of the acrylic is {n} for "
              "every wavelength from {l1} nm to {l2} nm, and the muon emits Cherenkov light in the plate at the angle whose cosine is one over the product "
              "of the index and the speed of the muon in units of the speed of light. The mean number of photons emitted per unit length and per unit "
              "wavelength is two pi times α times the square of the sine of that angle, divided by the square of the wavelength, where α = {alpha} is the "
              "fine-structure constant. The muon is not slowed or deflected in the plate, and only photons with wavelengths in that band are counted.",
              "How many photons does the muon emit in the acrylic it crosses?", "number of photons that the muon emits in the acrylic", "1",
              "A separate plate B in another laboratory receives {v} photons from its muon, but it is unrelated to this plate.",
              "A reference muon B emits {v} photons in its plate.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the emission.", "W", equivalent="1", formats={"alpha": ".4g"}),
        ("t", 1.5), _solve_cherenkov_photons, 7,
        "the Frank-Tamm number per unit length integrated over the wavelength band by quadrature, with the speed from the Lorentz factor, instead of the closed form with (1/l1 - 1/l2)",
        solver_rel_tol=1e-9,
        instances=({"pc": 500.0, "mc2": 105.7, "n": 1.49, "t": 10.0, "l1": 400.0, "l2": 700.0, "alpha": 0.007297},
                   {"pc": 300.0, "mc2": 105.7, "n": 1.49, "t": 8.0, "l1": 350.0, "l2": 650.0, "alpha": 0.007297},
                   {"pc": 800.0, "mc2": 105.7, "n": 1.50, "t": 12.0, "l1": 400.0, "l2": 600.0, "alpha": 0.0073},
                   {"pc": 250.0, "mc2": 105.7, "n": 1.48, "t": 15.0, "l1": 380.0, "l2": 720.0, "alpha": 0.007297}))


def s387_inelastic_collision_final_speed() -> Structure:
    return Structure(
        "S387", "Final speed of a probe and a target craft that stick together after a relativistic head-on collision", "special relativity",
        "perfectly_inelastic_relativistic_collision_final_speed_momentum_over_energy",
        (_in("m1", "mass", "kg", "rest mass of the probe", 2.0, (1.0, 4.0)),
         _in("b", "ratio", "1", "speed of the probe before the collision in units of the speed of light", 0.8, (0.5, 0.95)),
         _in("m2", "mass", "kg", "rest mass of the target craft", 6.0, (3.0, 10.0)),
         _co("g", "ratio", "1", "Lorentz factor of the probe before the collision", "1/sqrt(1 - b**2)"),
         _co("pt", "mass", "kg", "total momentum divided by c", "g*m1*b"),
         _co("Et", "mass", "kg", "total energy divided by c squared", "g*m1 + m2"),
         _co("bf", "ratio", "1", "speed of the combined body after the collision in units of the speed of light", "pt/Et")),
        "bf",
        (Assumption("A-collision", "The collision is head-on and perfectly inelastic: the probe sticks to the craft, nothing leaves the combined body, and the energy released as heat stays in it, so the rest mass of the combined body is larger than the sum of the two rest masses.",
                    "modelling", ("m1", "m2")),
         Assumption("A-frame", "The target craft is at rest in an inertial frame before the collision, no other body acts on the two, and the speed is measured in that frame; relativistic mechanics applies.",
                    "boundary_condition", ("b",))),
        _spec("In an inertial frame, a probe of rest mass {m1} kg moves at {b} times the speed of light straight towards a target craft of rest mass "
              "{m2} kg that is at rest in that frame. The probe hits the craft head-on and sticks to it, and the two move on together as one body. No other "
              "body acts on them, and nothing leaves the combined body, which keeps the heat of the collision. Use relativistic mechanics.",
              "At what speed does the combined body move after the collision, in the same frame, as a fraction of the speed of light?",
              "speed of the combined body after the collision", "1",
              "A separate body B in another laboratory moves at a fraction {v} of the speed of light, but it is unrelated to this body.",
              "A reference body B moves at a fraction {v} of the speed of light.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the collision.", "W", equivalent="1"),
        ("m2", 1.3), _solve_inelastic_speed, 3,
        "the rest frame of the probe: the combined speed there from momentum over energy, then the velocity addition back to the frame of the craft, instead of total momentum over total energy in one frame",
        solver_rel_tol=1e-9,
        instances=({"m1": 2.0, "b": 0.8, "m2": 6.0}, {"m1": 1.5, "b": 0.6, "m2": 5.0}, {"m1": 3.0, "b": 0.9, "m2": 10.0}, {"m1": 2.5, "b": 0.7, "m2": 4.0}))


def s388_radiative_loss_lorentz_factor() -> Structure:
    return Structure(
        "S388", "Lorentz factor of high-energy electrons that lose energy by radiation in a tungsten plate", "particle physics",
        "bremsstrahlung_exponential_energy_loss_radiation_length_lorentz_factor",
        (_in("E0", "energy", "MeV", "total energy of the electrons before the plate", 120.0, (60.0, 250.0)),
         _in("x", "length", "mm", "thickness of the plate", 2.0, (1.0, 4.0)),
         _in("X0", "length", "mm", "radiation length of tungsten, a stated constant", 3.5, (3.4, 4.2), provenance="assumed"),
         _in("mc2", "energy", "MeV", "rest energy of the electron, a stated constant", 0.511, (0.510, 0.512), provenance="assumed"),
         _co("tau", "ratio", "1", "thickness of the plate in units of the radiation length", "x/X0"),
         _co("f", "ratio", "1", "fraction of its energy that an electron keeps on average", "exp(-tau)"),
         _co("Eo", "energy", "MeV", "mean total energy of the electrons on leaving the plate", "E0*f"),
         _co("gam", "ratio", "1", "Lorentz factor of an electron that has the mean energy", "Eo/mc2")),
        "gam",
        (Assumption("A-radiative", "An electron loses energy only by radiating photons, at the rate of its energy divided by the radiation length, so that its mean energy falls exponentially with the path; the loss of energy by collisions is negligible because the electrons are so energetic.",
                    "modelling", ("X0", "E0")),
         Assumption("A-plate", "The electrons cross the plate perpendicular to its faces and keep their direction, so that the path in the plate is its thickness; the plate covers the whole beam.",
                    "boundary_condition", ("x",)),
         Assumption("A-electron-mass", "The rest energy of the electron has the stated value.", "modelling", ("mc2",))),
        _spec("A beam of electrons with a total energy of {E0} MeV, rest energy included, passes through a tungsten plate {x} mm thick, perpendicular to "
              "its faces; every sheet in the way of the beam covers the whole beam. In the tungsten an electron loses energy only by radiating photons: the rate at which its energy falls with the distance it travels is "
              "its energy divided by the radiation length of tungsten, which is {X0} mm. The electrons are so energetic that their loss of energy by "
              "collisions with atoms is negligible, and they keep their direction. The rest energy of the electron is {mc2} MeV.",
              "What is the Lorentz factor of an electron that has the mean energy of the electrons once they have crossed all the tungsten in the way of the beam?",
              "Lorentz factor of an electron that has the mean energy of the electrons once they have crossed all the tungsten in the way of the beam", "1",
              "A separate beam B in another laboratory has electrons with a Lorentz factor of {v}, but it is unrelated to this beam.",
              "A reference beam B has electrons with a Lorentz factor of {v}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the radiation.", "W", equivalent="1"),
        ("x", 1.5), _solve_radiative_gamma, 4,
        "the energy of an electron as the solution of dE/dx = -E / X0 through the plate, then the Lorentz factor as that energy over the rest energy, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"E0": 120.0, "x": 2.0, "X0": 3.5, "mc2": 0.511},
                   {"E0": 80.0, "x": 1.5, "X0": 3.5, "mc2": 0.511},
                   {"E0": 200.0, "x": 3.0, "X0": 3.8, "mc2": 0.51},
                   {"E0": 150.0, "x": 2.5, "X0": 3.6, "mc2": 0.511}))


def s389_proton_multiple_scattering_angle() -> Structure:
    return Structure(
        "S389", "Root-mean-square scattering angle of protons crossing an aluminium plate", "particle physics",
        "highland_multiple_coulomb_scattering_rms_projected_angle_relativistic_proton",
        (_in("T", "energy", "MeV", "kinetic energy of the protons", 200.0, (120.0, 300.0)),
         _in("x", "length", "mm", "thickness of the plate", 8.0, (4.0, 14.0)),
         _in("X0", "length", "mm", "radiation length of aluminium, a stated constant", 89.0, (88.0, 90.0), provenance="assumed"),
         _in("Es", "energy", "MeV", "energy constant of the Highland formula, a stated constant", 13.6, (13.0, 14.0), provenance="assumed"),
         _in("kh", "ratio", "1", "coefficient of the logarithmic term of the Highland formula, a stated constant", 0.038, (0.03, 0.045), provenance="assumed"),
         _in("mc2", "energy", "MeV", "rest energy of the proton, a stated constant", 938.3, (935.0, 941.0), provenance="assumed"),
         _co("pc", "energy", "MeV", "momentum of a proton times the speed of light", "sqrt(T*(T + 2*mc2))"),
         _co("bet", "ratio", "1", "speed of the protons in units of the speed of light", "pc/(T + mc2)"),
         _co("lx", "ratio", "1", "thickness of the plate in units of the radiation length", "x/X0"),
         _co("th", "angle", "deg", "rms of the scattering angle projected on a plane that contains the beam", "Es/(bet*pc)*sqrt(lx)*(1 + kh*log(lx))")),
        "th",
        (Assumption("A-highland", "The rms of the scattering angle projected on a plane that contains the beam direction is given by the Highland formula, theta0 = (Es / (beta p c)) z sqrt(x/X0) [1 + k ln(x/X0)] with z = 1 for a proton.",
                    "modelling", ("Es", "kh", "X0")),
         Assumption("A-thin", "The protons cross the plate perpendicular to its faces, the energy that they lose in the plate is neglected, and relativistic mechanics applies.",
                    "boundary_condition", ("T", "x", "mc2"))),
        _spec("A beam of singly charged protons with a kinetic energy of {T} MeV crosses a plate of aluminium {x} mm thick, perpendicular to its faces, "
              "and the energy that the protons lose in the plate is neglected. The rms of the angle by which a proton is scattered, projected on a plane "
              "that contains the beam direction, follows the Highland formula: the energy {Es} MeV divided by the product of the speed of the proton in "
              "units of c, its momentum and c, times the square root of the thickness over the radiation length, times one plus {kh} times the natural "
              "logarithm of the thickness over the radiation length. The radiation length of aluminium is {X0} mm. Use relativistic mechanics, and take "
              "the rest energy of the proton to be {mc2} MeV.",
              "What is the rms of the projected scattering angle of the protons?", "rms of the projected scattering angle of the protons", "deg",
              "A separate plate B in another laboratory scatters its protons by {v} {u}, but it is unrelated to this plate.",
              "A reference plate B scatters its protons by {v} {u} rms.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scattering.", "W", equivalent="rad"),
        ("x", 1.5), _solve_highland, 6,
        "the speed and the momentum from the Lorentz factor, beta = sqrt(1 - 1/gamma^2) and pc = mc^2 sqrt(gamma^2 - 1), instead of pc from the kinetic energy, then the Highland angle",
        solver_rel_tol=1e-9,
        instances=({"T": 200.0, "x": 8.0, "X0": 89.0, "Es": 13.6, "kh": 0.038, "mc2": 938.3},
                   {"T": 150.0, "x": 6.0, "X0": 89.0, "Es": 13.6, "kh": 0.038, "mc2": 938.3},
                   {"T": 250.0, "x": 10.0, "X0": 90.0, "Es": 13.6, "kh": 0.038, "mc2": 938.0},
                   {"T": 180.0, "x": 7.0, "X0": 89.0, "Es": 14.0, "kh": 0.04, "mc2": 938.3}))


def s390_muon_proper_time_in_slab() -> Structure:
    return Structure(
        "S390", "Time that passes on the clock of a muon as it crosses a concrete slab", "special relativity",
        "muon_proper_time_integral_through_constant_loss_slab_rapidity_difference",
        (_in("T0", "energy", "MeV", "kinetic energy of the muon when it enters the slab", 3000.0, (2000.0, 6000.0)),
         _in("dE", "energy", "MeV", "kinetic energy lost in each step of path length in the concrete", 44.0, (35.0, 55.0)),
         _in("ell", "length", "cm", "length of path of a step in the concrete", 10.0, (9.0, 11.0)),
         _in("x", "length", "m", "thickness of the slab", 1.5, (0.8, 2.5)),
         _in("mc2", "energy", "MeV", "rest energy of the muon, a stated constant", 105.7, (105.0, 106.5), provenance="assumed"),
         _c(),
         _co("Tf", "energy", "MeV", "kinetic energy of the muon on leaving the slab", "T0 - dE*x/ell"),
         _co("pci", "energy", "MeV", "momentum of the muon times c on entering the slab", "sqrt(T0*(T0 + 2*mc2))"),
         _co("pcf", "energy", "MeV", "momentum of the muon times c on leaving the slab", "sqrt(Tf*(Tf + 2*mc2))"),
         _co("tau", "time", "ns", "time that passes on the clock of the muon as it crosses the slab",
             "mc2*ell/(dE*c)*log((T0 + mc2 + pci)/(Tf + mc2 + pcf))")),
        "tau",
        (Assumption("A-loss", "The muon loses kinetic energy at the constant rate of the stated amount in every stated length of path in the concrete, keeps its direction and is still moving on leaving the slab; the decay of the muon is not part of the question, only the time on its own clock.",
                    "modelling", ("dE", "ell", "T0")),
         Assumption("A-slab", "The muon crosses the slab perpendicular to its faces, so that the path in the concrete is the thickness; relativistic mechanics applies, and the proper time is the time in the frame of the slab divided by the Lorentz factor, summed along the path.",
                    "boundary_condition", ("x", "mc2", "c"))),
        _spec("A muon with a kinetic energy of {T0} MeV crosses a concrete slab {x} m thick, perpendicular to its faces. In the concrete the muon loses "
              "kinetic energy at a constant rate of {dE} MeV in every {ell} cm of its path, it keeps its direction, and it is still moving when it leaves the slab. "
              "Use relativistic mechanics, and take the rest energy of the muon to be {mc2} MeV and c = {c} km/s. The decay of the muon plays no part in the "
              "question.",
              "How much time passes on the clock that the muon carries while it crosses the concrete?",
              "time that passes on the clock of the muon while it crosses the concrete", "ns",
              "A separate muon B in another laboratory has a clock that shows {v} {u}, but it is unrelated to this muon.",
              "A reference muon B has a clock that shows {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the crossing.", "W", equivalent="μs"),
        ("x", 1.3), _solve_muon_proper_time, 6,
        "the proper time as the integral of dy / (c gamma beta) along the path by quadrature with the kinetic energy falling at the constant rate, instead of the closed form through the difference of the rapidities",
        solver_rel_tol=1e-9,
        instances=({"T0": 3000.0, "dE": 44.0, "ell": 10.0, "x": 1.5, "mc2": 105.7, "c": 299800.0},
                   {"T0": 2000.0, "dE": 40.0, "ell": 10.0, "x": 1.0, "mc2": 105.7, "c": 299800.0},
                   {"T0": 4000.0, "dE": 46.0, "ell": 10.0, "x": 2.0, "mc2": 105.7, "c": 300000.0},
                   {"T0": 2500.0, "dE": 42.0, "ell": 10.0, "x": 1.2, "mc2": 105.7, "c": 299800.0}))


ALL = (s381_photon_rocket_final_speed, s382_dipole_beam_spot_displacement, s383_degrader_flight_time, s384_launch_energy_for_probe,
       s385_photon_conversion_fraction, s386_cherenkov_photons_in_plate, s387_inelastic_collision_final_speed, s388_radiative_loss_lorentz_factor,
       s389_proton_multiple_scattering_angle, s390_muon_proper_time_in_slab)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S381": "upper-university", "S382": "upper-university", "S383": "introductory", "S384": "introductory", "S385": "introductory",
    "S386": "upper-university", "S387": "upper-university", "S388": "upper-university", "S389": "upper-university", "S390": "upper-university",
}

# --- gold solution plans ------------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S381": _plan(
        "S381",
        "The light carries away momentum, and the rocket gains speed as its rest mass falls. Find the starting rest mass, the ratio of it to the rest mass "
        "at the end, and then the final speed from that ratio.",
        {"Mi": ("Rest mass of the rocket with its fuel, the sum of the rest masses of the structure and the fuel", "At the start the fuel is part of the rocket, so the starting rest mass is the sum of the two."),
         "rho": ("Ratio of the starting rest mass to the rest mass at the end of the burn, rho = Mi / md", "At the end only the structure and the engine are left, so the ratio of the two rest masses fixes the rapidity gained."),
         "beta": ("Rapidity of a photon rocket, tanh(eta) = beta with eta = ln(rho), so beta = (rho^2 - 1)/(rho^2 + 1)", "Light that leaves backwards in the instantaneous rest frame adds the rapidity d(eta) = -dM / M, so the total rapidity is the logarithm of the mass ratio, and it does not matter how fast the fuel burns.")},
        "The speed is below the speed of light for every mass ratio, it tends to zero as the ratio tends to one, and for a small ratio it agrees with the "
        "classical value of the speed (the ratio minus one over the ratio, about the logarithm of the ratio)."),
    "S382": _plan(
        "S382",
        "The field turns the beam through an angle on a circle whose radius follows from the relativistic momentum, and the drift then carries the beam "
        "further off its line. Find the momentum, the radius, the angle at the exit of the field, and then the spot on the screen.",
        {"pc": ("Relativistic energy-momentum relation, (pc)^2 = T^2 + 2 T mc^2", "The path in a magnetic field depends on the momentum, and for a relativistic proton the momentum follows from the kinetic energy and the rest energy."),
         "r": ("Circular motion in a magnetic field, p = e B r, so r = pc / (e c B)", "The magnetic force does no work and is perpendicular to the velocity, so the proton moves on a circle in the field region and keeps its speed."),
         "th": ("Geometry of a circular arc that ends where the field region ends, sin(theta) = L / r", "The field region has plane boundaries perpendicular to the initial direction, so the arc turns the beam by the angle whose sine is the length over the radius."),
         "y": ("Sum of the lateral shift in the field, r (1 - cos theta), and the straight drift, D tan(theta)", "In the field the beam is displaced by the sagitta of the arc, and after it the beam goes on in a straight line at the angle theta to the initial direction.")},
        "For a field that turns the beam through a small angle the spot is near (L/2 + D) L / r, and for no field (an infinite radius) the displacement is zero."),
    "S383": _plan(
        "S383",
        "The plate lowers the kinetic energy of the protons, and the drift time follows from their speed after it. Find the energy after the plate, the "
        "Lorentz factor, the speed, and then the time over the drift path.",
        {"Tout": ("Constant loss per step of path, the energy lost is dE times the number of steps x / ell", "The protons keep their direction, so the path in the plate is its thickness, and the loss in each step is the stated amount."),
         "gam": ("Relativistic kinetic energy, T = (gamma - 1) mc^2, so gamma = 1 + T / mc^2", "The speed of a relativistic proton follows from the Lorentz factor, which is fixed by the kinetic energy after the plate."),
         "bet": ("Definition of the Lorentz factor, beta = sqrt(1 - 1/gamma^2)", "The speed in units of c is determined by the Lorentz factor."),
         "tof": ("Uniform motion, t = L / v with v = beta c", "After the plate the protons move at constant speed along the drift path with no further loss.")},
        "The time is longer than for protons that did not cross the plate, since they are slower, and for a plate of no thickness it equals the "
        "drift length over the speed of the incoming protons."),
    "S384": _plan(
        "S384",
        "The launcher must supply the kinetic energy of the probe, and more than that because of the losses in it. Find the Lorentz factor, the "
        "kinetic energy of the probe, and then the energy drawn from the supply.",
        {"gam": ("Definition of the Lorentz factor, gamma = 1 / sqrt(1 - b^2)", "The probe moves at a large fraction of the speed of light, so the relativistic kinetic energy is needed."),
         "KE": ("Relativistic kinetic energy, KE = (gamma - 1) m c^2", "The probe starts at rest and ends with the stated speed, so the work done on it is its kinetic energy at the end."),
         "Es": ("Efficiency, the kinetic energy is the fraction eta of the energy drawn, so Es = KE / eta", "Only that fraction of the energy that the launcher draws becomes kinetic energy of the probe.")},
        "The energy is larger than the classical value half m v^2 over eta, and for a small speed the two agree; it grows without limit as the speed "
        "approaches the speed of light."),
    "S385": _plan(
        "S385",
        "Photons are removed from the beam with a constant probability per unit path, so the unconverted fraction falls exponentially. Find the thickness "
        "in units of the mean free path, the fraction that passes without converting, and then the converted fraction.",
        {"tau": ("Mean free path for conversion, lambda = 9 X0 / 7, so tau = x / lambda = 7 x / (9 X0)", "The probability of conversion per unit path is seven ninths of the inverse of the radiation length."),
         "Tr": ("Exponential attenuation of a beam by a constant probability per unit path, the surviving fraction is exp(-tau)", "A photon that has not converted at a depth has the same chance per unit path to convert in the next step, so the fraction that has not converted falls exponentially with the depth."),
         "Pc": ("The photons either pass or convert, so the converted fraction is one less the surviving fraction", "Only conversion removes photons from the beam, so every photon that does not pass has converted.")},
        "The fraction is between zero and one, it is small for a thin sheet (about tau), and it tends to one for a sheet many mean free paths thick."),
    "S386": _plan(
        "S386",
        "The speed of the muon fixes the Cherenkov angle, and the number of photons follows from the Frank-Tamm yield over the band and the thickness. "
        "Find the speed, the cosine and the square of the sine of the angle, and then the number of photons.",
        {"bet": ("Relativistic momentum, p c = gamma beta mc^2, so beta = pc / sqrt(pc^2 + mc2^2)", "The speed of the muon in units of c follows from its momentum and its rest energy."),
         "cth": ("Cherenkov condition, cos(theta) = 1 / (n beta)", "The muon moves faster than light does in the acrylic, since n beta is above one, so light is emitted at this angle to its path."),
         "s2": ("Trigonometric identity, sin^2(theta) = 1 - cos^2(theta)", "The Frank-Tamm yield depends on the square of the sine of the angle."),
         "Nph": ("Frank-Tamm yield, dN/(dx dlambda) = 2 pi alpha sin^2(theta) / lambda^2, integrated over the band to give 2 pi alpha (1/l1 - 1/l2) sin^2(theta) per unit length, times the thickness", "The yield is the same at every depth, since the muon is not slowed, so the number of photons is the yield per unit length times the thickness.")},
        "The number is proportional to the thickness, it vanishes at the threshold speed where n beta equals one, and for a fast muon it tends to the "
        "value with sin^2(theta) = 1 - 1/n^2."),
    "S387": _plan(
        "S387",
        "Momentum and energy are conserved, and the speed of the combined body is its momentum over its energy. Find the Lorentz factor of the probe, "
        "the total momentum, the total energy, and then the speed.",
        {"g": ("Definition of the Lorentz factor, gamma = 1 / sqrt(1 - b^2)", "The probe moves at a large fraction of the speed of light, so its momentum and energy are relativistic."),
         "pt": ("Conservation of momentum, the total momentum over c is gamma m1 b, since the target craft is at rest", "No external force acts, so the momentum of the probe is the momentum of the combined body."),
         "Et": ("Conservation of energy, the total energy over c^2 is gamma m1 + m2", "The heat stays in the combined body, so all the energy of the probe and the rest energy of the target craft belong to the combined body."),
         "bf": ("Speed of a body from its momentum and energy, beta = p c / E", "The combined body is one body, and its speed in units of c is its momentum times c over its total energy.")},
        "The final speed is below the speed of the probe, it is the speed of the centre of momentum, and for a target craft much heavier than the probe it "
        "tends to zero."),
    "S388": _plan(
        "S388",
        "The mean energy of the electrons falls exponentially with the path in the plate in units of the radiation length. Find that thickness, the "
        "fraction of the energy kept, the mean energy, and then the Lorentz factor.",
        {"tau": ("Thickness of the plate in units of the radiation length, tau = x / X0", "The rate of the loss of energy is the energy over the radiation length, so the plate is measured in that length."),
         "f": ("Solution of dE/dx = -E / X0, E = E0 exp(-x / X0)", "The loss in each step is a fixed fraction of the energy, so the energy falls exponentially with the path."),
         "Eo": ("Mean energy as the starting energy times the fraction kept, E = E0 f", "The fraction kept is the same for every electron on average, so the mean energy follows from the starting energy."),
         "gam": ("Total energy of a particle, E = gamma mc^2, so gamma = E / mc^2", "The total energy includes the rest energy, so the Lorentz factor is the total energy over the rest energy.")},
        "The Lorentz factor is below that of the incoming electrons by the factor of the energy kept, and for a plate of no thickness it equals E0 / mc^2."),
    "S389": _plan(
        "S389",
        "The scattering angle of the Highland formula depends on the speed and the momentum of the protons and on the thickness in radiation lengths. Find "
        "the momentum, the speed, the thickness in radiation lengths, and then the angle.",
        {"pc": ("Relativistic energy-momentum relation, (pc)^2 = T^2 + 2 T mc^2", "The formula needs the momentum, and for a relativistic proton it follows from the kinetic energy and the rest energy."),
         "bet": ("Speed of a particle from its momentum and total energy, beta = pc / (T + mc^2)", "The formula needs the speed in units of c, which is the momentum times c over the total energy."),
         "lx": ("Thickness of the plate in units of the radiation length, x / X0", "The scattering depends on the number of radiation lengths that the protons cross."),
         "th": ("Highland formula, theta0 = Es / (beta pc) sqrt(x / X0) [1 + k ln(x / X0)]", "This is the stated model for the rms of the angle projected on a plane that contains the beam, for a singly charged particle.")},
        "The angle falls as the energy rises, since beta pc grows, and it grows a little faster than the square root of the thickness for a thin plate, "
        "and about 1 degree is the right order for a plate of a tenth of a radiation length and a proton of a few hundred MeV."),
    "S390": _plan(
        "S390",
        "The clock of the muon runs slow by the Lorentz factor, which changes as the muon slows in the concrete, so its proper time is an integral along "
        "the path. Find the energy on leaving, the momenta at the entry and the exit, and then the proper time through the difference of the rapidities.",
        {"Tf": ("Constant loss per step of path, the energy lost is dE times the number of steps x / ell", "The muon keeps its direction, so the path in the slab is its thickness, and the loss in each step is the stated amount."),
         "pci": ("Relativistic energy-momentum relation, (pc)^2 = T^2 + 2 T mc^2, at the entry", "The proper time depends on the Lorentz factor times the speed, which is the momentum over the mass."),
         "pcf": ("The same relation at the exit of the slab", "The kinetic energy has fallen, so the momentum at the exit is smaller."),
         "tau": ("Proper time, d tau = dx / (c gamma beta), with gamma beta = pc / mc^2 and the energy falling at the constant rate dE / ell, so tau = (mc^2 ell / (dE c)) ln[(T0 + mc^2 + pci) / (Tf + mc^2 + pcf)]", "Each step of path takes the time dx / (beta c) in the frame of the slab, and the clock of the muon shows that time divided by gamma, so its proper time is dx / (gamma beta c); the integral is the change of the rapidity times mc^2 / (a c).")},
        "The proper time is shorter than the time in the frame of the slab, it is about the thickness over c divided by gamma beta for a muon whose "
        "energy hardly changes, and the answer is of the order of a tenth of a nanosecond for a slab of this thickness."),
}
