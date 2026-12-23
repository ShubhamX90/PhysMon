"""M500 phase 4, batch b26: ten new DECOY-v2 structures S651 to S660 in modern physics (the greatest energy of a photoelectron at a biased anode, the de Broglie wavelength of neutrons from their time of flight, the percentage of a narrow photon beam that crosses aluminium plates, the energy of a Compton-scattered photon at a detector arm, the greatest kinetic energy of a positron made by the most energetic photons of a linear accelerator, the depth of the Bragg peak of a proton beam behind bolus, the sideways shift of the fastest photoelectrons in a magnetic field, the energy of the recoil electrons that go with the photons on a ring of a flat detector, the dose rate in water near a small gamma source, and the first-order spot of a helium beam behind a transmission grating), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b22.py` to `lib_m250p4_b25.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the work of the uniform field between the plates integrated along the path; the relativistic momentum of the neutron; the attenuation of the beam integrated step by step; the conservation of energy and momentum of the photon and the electron solved for the scattered photon by bracketing; the energy gain integrated along the powered length; the range found by integrating the energy loss of the protons; the circle of the electron followed by the equation of its path; the same conservation law for the ring of the detector; the attenuation coefficient found from the half-value layer by bracketing; the kinetic energy of the atom and the root of the grating equation), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (one photon frees at most one electron, no contact potential, the free electron at rest, single scattering, the narrow beam without build-up, the water-equivalent thickness, the sharp-edged magnetic field region, the non-relativistic motion where it is stated, the constants and their values, every unit conversion) is stated in the problem text, and every numeral of the text is an input. The constants are exact: h, c and e of the SI, 1 eV = e times 1 V, so that the unit electronvolt of the graph and the text agree.

Modern physics is the topic: the photoelectric effect, Compton scattering, de Broglie waves, pair production and medical physics. Every quantity that an R sentence changes belongs to an apparatus of a laboratory that can be changed and changed back on the same object (a bias supply, the flight tube of a neutron chopper, a stack of aluminium plates, a detector arm, the powered length of an accelerating structure, a stack of bolus sheets, the depth of a field region, the position of a flat detector, the position of a gamma source on a catheter, the position of a detector behind a grating). The batch avoids the programs of S71 (the speed of the fastest photoelectrons), S72 (the de Broglie wavelength of an accelerated electron), S75 (the kinetic energy of the electron of one Compton scattering), S241 (the current of a photocell), S244, S246, S250, S352, S353, S358, S359, S385, S562, S566 and S582.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S651, S652, S653 introductory (two relations); S654, S655, S656 intermediate (three relations); S657, S658, S659, S660 upper-university (four or more relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step

# exact SI constants and the values of the particle masses that the texts state
H_PLANCK = 6.62607015e-34
C_LIGHT = 299792458.0
E_CHARGE = 1.602176634e-19
M_ELECTRON = 9.1093837015e-31
M_NEUTRON = 1.67492749804e-27


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    mass = dm.UNITS["kg"].dim
    dose = energy / mass  # J/kg
    extra = (("%", dm.DIMLESS, 0.01),
             ("mrad", dm.DIMLESS, 1e-3),
             ("MeV/m", energy / length, 1.602176634e-13),
             ("Gy/h", dose / time, 1.0 / 3600.0),
             ("mGy/h", dose / time, 1e-3 / 3600.0),
             ("1/cm", length ** -1, 1e2))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _const(name, qtype, unit, desc, value, domain):
    return _in(name, qtype, unit, desc, value, domain, provenance="assumed")


def _h():
    return _const("h", "action", "J*s", "Planck constant, a stated constant", H_PLANCK, (6.6e-34, 6.7e-34))


def _c():
    return _const("c", "speed", "m/s", "speed of light in vacuum, a stated constant", C_LIGHT, (2.9e8, 3.1e8))


def _e():
    return _const("e", "charge", "C", "elementary charge, a stated constant", E_CHARGE, (1.6e-19, 1.61e-19))


def _me():
    return _const("m", "mass", "kg", "mass of the electron, a stated constant", M_ELECTRON, (9.0e-31, 9.2e-31))


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_anode_energy(lam, phi, vb, h, c, e):
    # The photon energy from the frequency; the greatest kinetic energy at the emission is h f - phi; the energy gained crossing the gap is the work of the
    # uniform field E = V/d, integrated along the path of the electron over a gap of an arbitrary width d, so that it does not depend on the gap.
    freq = c / lam
    kmax = h * freq - phi
    gap = 7.3e-3
    work, _ = quad(lambda x: e * vb / gap, 0.0, gap, epsabs=1e-30, epsrel=1e-13)
    return float(kmax + work)


def _solve_neutron_wavelength(ell, t, m, h):
    # The speed from the flight time; the momentum in the relativistic form gamma m v (which differs from m v by about 1e-12 at these speeds), and the wavelength h/p.
    v = ell / t
    gamma = 1.0 / math.sqrt(1.0 - (v / C_LIGHT) ** 2)
    return float(h / (gamma * m * v))


def _solve_plate_fraction(hvl, x):
    # The beam intensity as the solution of dI/ds = -mu I through the plates, with mu found from the half-value layer by bracketing exp(-mu hvl) = 1/2.
    mu = brentq(lambda k: math.exp(-k * hvl) - 0.5, 1e-3 / hvl, 1e3 / hvl, xtol=1e-16, rtol=1e-15)
    sol = solve_ivp(lambda s, i: -mu * i, (0.0, x), [1.0], rtol=1e-12, atol=1e-16, method="DOP853")
    return float(sol.y[0, -1])


def _solve_compton_energy(lam, th, h, c, m):
    # Conservation of energy and momentum: the electron momentum squared is p0^2 + p1^2 - 2 p0 p1 cos(th), and the photon p0 c + m c^2 gives p1 c + sqrt(...);
    # the scattered momentum p1 is found by bracketing, and the photon energy is p1 c.
    p0 = h / lam

    def residual(p1):
        pe2 = p0 * p0 + p1 * p1 - 2.0 * p0 * p1 * math.cos(th)
        return p0 * c + m * c * c - p1 * c - math.sqrt(pe2 * c * c + (m * c * c) ** 2)

    p1 = brentq(residual, 1e-3 * p0, p0, xtol=1e-40, rtol=1e-14)
    return float(p1 * c)


def _solve_positron_energy(ki, gain, ell, m, c):
    # The energy gain integrated along the powered length; the photon of the end point energy converts, the electron takes only its rest energy,
    # so the total energy of the positron is the photon energy minus m c^2, and its kinetic energy is that minus m c^2.
    gained, _ = quad(lambda s: gain, 0.0, ell, epsabs=1e-30, epsrel=1e-13)
    photon = ki + gained
    total_positron = photon - m * c * c
    return float(total_positron - m * c * c)


def _solve_bragg_depth(en, rref, eref, p, tb, rb, ts, rs):
    # The range of the protons by integrating the energy loss: with the stopping power S(E) = dE/dx = E^(1-p)/(a p) that belongs to R = a E^p, the range is
    # the integral of dE/S from zero to the energy; each layer in front of the water takes away its thickness times the relative stopping power of its material.
    a = rref / eref ** p
    rng, _ = quad(lambda x: a * p * x ** (p - 1.0), 0.0, en, epsabs=1e-30, epsrel=1e-13)
    return float(rng - (rb * tb + rs * ts))


def _solve_field_shift(lam, phi, bf, ell, h, c, e, m):
    # The electron in the field region follows a circle: x(s) = r sin(s), y(s) = r (1 - cos(s)); the arc parameter s at which x reaches ell is found by
    # bracketing, and the sideways shift is y there. The speed comes from the kinetic energy h c/lam - phi.
    k = h * c / lam - phi
    v = math.sqrt(2.0 * k / m)
    r = m * v / (e * bf)
    s = brentq(lambda a: r * math.sin(a) - ell, 0.0, math.pi / 2.0, xtol=1e-16, rtol=1e-15)
    return float(r * (1.0 - math.cos(s)))


def _solve_ring_electron_energy(lam, rr, ell, h, c, m):
    # The angle of the ring from the position on the flat detector, then the same conservation of energy and momentum as in S654; the kinetic energy of the
    # electron is the photon energy lost.
    th = math.atan2(rr, ell)
    p0 = h / lam

    def residual(p1):
        pe2 = p0 * p0 + p1 * p1 - 2.0 * p0 * p1 * math.cos(th)
        return p0 * c + m * c * c - p1 * c - math.sqrt(pe2 * c * c + (m * c * c) ** 2)

    p1 = brentq(residual, 1e-3 * p0, p0, xtol=1e-40, rtol=1e-14)
    return float(p0 * c - p1 * c)


def _solve_dose_rate(dref, r0, hvl, r):
    # The attenuation coefficient from the half-value layer by bracketing, the transmission of the primary photons along the path by quadrature of mu ds,
    # and the inverse-square factor.
    mu = brentq(lambda k: math.exp(-k * hvl) - 0.5, 1e-3 / hvl, 1e3 / hvl, xtol=1e-16, rtol=1e-15)
    optical, _ = quad(lambda s: mu, 0.0, r, epsabs=1e-30, epsrel=1e-13)
    return float(dref * (r0 / r) ** 2 * math.exp(-optical))


def _solve_grating_spot(m, v, d, ell, h):
    # The wavelength from the kinetic energy of the atom (h / sqrt(2 m K)), the angle as the root of the grating equation d sin(th) = lambda in first order
    # by bracketing, and the spot position L tan(th) on the detector.
    kinetic = 0.5 * m * v * v
    lam = h / math.sqrt(2.0 * m * kinetic)
    th = brentq(lambda a: d * math.sin(a) - lam, 0.0, 0.1, xtol=1e-18, rtol=1e-15)
    return float(ell * math.tan(th))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s651_greatest_energy_of_a_photoelectron_at_a_biased_anode() -> Structure:
    return Structure(
        "S651", "Greatest kinetic energy of a photoelectron when it reaches the anode of a vacuum photocell whose anode is biased", "modern physics",
        "photocell_photon_energy_minus_work_function_plus_bias_energy_anode_bias_raised",
        (_in("lam", "length", "nm", "wavelength of the monochromatic light that falls on the cathode", 420.0, (360.0, 480.0)),
         _in("phi", "energy", "eV", "work function of the cathode surface", 2.30, (2.0, 2.6)),
         _in("V", "voltage", "V", "potential of the anode surface above the cathode surface when today's session begins", 1.50, (0.8, 2.5)),
         _h(), _c(), _e(),
         _co("Eph", "energy", "eV", "energy of one photon of the light", "h*c/lam"),
         _co("Ka", "energy", "eV", "greatest kinetic energy of a photoelectron on reaching the anode", "Eph - phi + e*V")),
        "Ka",
        (Assumption("A-einstein", "Each absorbed photon frees at most one electron, and the freed electron with the greatest kinetic energy leaves the cathode surface with the photon energy h c/lambda minus the work function phi; the stated Planck constant, speed of light and elementary charge are used, with 1 eV equal to e times 1 V.", "modelling", ("lam", "phi", "h", "c", "e")),
         Assumption("A-bias", "The stated V is the potential difference between the surfaces of the anode and the cathode as the electrons feel it, the contact potential being included; the electrons cross the evacuated gap without collisions, the field only accelerates them, and no space charge builds up, so that an electron gains exactly e V.", "boundary_condition", ("V", "e"))),
        _spec("A vacuum photocell has a flat cathode and a flat anode, parallel to each other, in a light-tight housing with a window that lets one narrow beam of monochromatic light fall on the cathode. "
              "The light has the wavelength λ = {lam} nm, and a photon of it has the energy h c over λ, with h = {h} J s and c = {c} m/s. "
              "The surface of the cathode has the work function φ = {phi} eV, an electronvolt being the energy e times one volt, with e = {e} C. "
              "Each photon that is absorbed frees at most one electron, and the freed electron with the greatest kinetic energy leaves the cathode surface with the energy of the photon minus φ. "
              "The anode surface is held at a positive potential above the cathode surface by a bias supply, and this potential difference, as the electrons in the gap feel it with any contact potential included, is V = {V} V when today's session begins. "
              "The electrons cross the evacuated gap without collisions, the field of the gap only accelerates them, and no space charge builds up. The light is not yet switched on.",
              "What is the greatest kinetic energy of a photoelectron when it reaches the anode, counting the bias as it stands while the light is on?",
              "greatest kinetic energy of a photoelectron when it reaches the anode", "eV",
              "A separate photocell B in another apparatus gives electrons of {v} {u}, but it is unrelated to this cell.",
              "A reference photocell B gives electrons of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the photocell.", "W", equivalent="keV",
              formats={"lam": ".4g", "phi": ".3g", "V": ".3g", "h": ".9g", "c": ".10g", "e": ".10g"}),
        ("V", 1.6), _solve_anode_energy, 6,
        "the photon energy from the frequency c over the wavelength, and the energy gained across the gap as the work of the uniform field integrated along the path, instead of the closed h c over lambda and the closed product e V",
        solver_rel_tol=1e-9,
        instances=({"lam": 420.0, "phi": 2.30, "V": 1.50, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE},
                   {"lam": 380.0, "phi": 2.10, "V": 1.20, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE},
                   {"lam": 450.0, "phi": 2.40, "V": 2.00, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE},
                   {"lam": 400.0, "phi": 2.00, "V": 0.90, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE}))


def s652_de_broglie_wavelength_of_neutrons_from_their_time_of_flight() -> Structure:
    return Structure(
        "S652", "De Broglie wavelength of the neutrons that a detector counts at a fixed delay behind a chopper pulse in a flight tube", "modern physics",
        "neutron_time_of_flight_speed_length_over_delay_de_broglie_wavelength_flight_tube_lengthened",
        (_in("Lt", "length", "cm", "length of the flight tube from the chopper to the detector when today's session begins", 240.0, (150.0, 320.0)),
         _in("t", "time", "ms", "delay after the release of the pulse at which the detector counts the neutrons", 3.00, (2.0, 4.5)),
         _const("mn", "mass", "kg", "mass of the neutron, a stated constant", M_NEUTRON, (1.6e-27, 1.7e-27)),
         _h(),
         _co("v", "speed", "m/s", "speed of the neutrons that arrive at the detector at that delay", "Lt/t"),
         _co("lam", "length", "nm", "de Broglie wavelength of those neutrons", "h/(mn*v)")),
        "lam",
        (Assumption("A-flight", "The pulse is so short that its duration is neglected, so that the neutrons counted at the delay t all left the chopper together and have crossed the whole length of the tube in the time t at one constant speed, in vacuum and without collisions; the speed is far below the speed of light.", "boundary_condition", ("Lt", "t")),
         Assumption("A-broglie", "A neutron of momentum p = m v has the de Broglie wavelength h/p, with the stated Planck constant and neutron mass; the detector window of delay t is fixed.", "modelling", ("mn", "h"))),
        _spec("A chopper releases a short pulse of neutrons into a straight flight tube that is evacuated, and a detector at the far end of the tube counts the neutrons that arrive at the delay t = {t} ms after the release of the pulse, a millisecond being a thousandth of a second. "
              "The pulse is so short that its duration is neglected, so that the neutrons counted at that delay all left the chopper together and have crossed the whole tube in the time t at one constant speed; they move in vacuum without collisions, and their speed is far below the speed of light, so that the momentum of a neutron is its mass times its speed. "
              "The mass of a neutron is m = {mn} kg, the Planck constant is h = {h} J s, and the de Broglie wavelength of a particle is h over its momentum. "
              "A centimetre is a hundredth of a metre. When today's session begins, the flight tube from the chopper to the detector is {Lt} cm long, the delay of the counter stays fixed during the session, and the pulse has not yet been released.",
              "What is the de Broglie wavelength of the neutrons that the detector counts at that delay, counting the flight tube at the length it has while the pulse travels?",
              "de Broglie wavelength of the neutrons that the detector counts at that delay", "nm",
              "A separate beam B in another instrument has a wavelength of {v} {u}, but it is unrelated to these neutrons.",
              "A reference beam B has a wavelength of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the neutron beam.", "W", equivalent="pm",
              formats={"Lt": ".4g", "t": ".3g", "mn": ".12g", "h": ".9g"}),
        ("Lt", 1.3), _solve_neutron_wavelength, 4,
        "the momentum in the relativistic form gamma m v from the speed length over delay, which differs from m v by about one part in 1e12 at these speeds, instead of the closed h t over m L",
        solver_rel_tol=1e-9,
        instances=({"Lt": 240.0, "t": 3.00, "mn": M_NEUTRON, "h": H_PLANCK},
                   {"Lt": 200.0, "t": 2.60, "mn": M_NEUTRON, "h": H_PLANCK},
                   {"Lt": 280.0, "t": 3.60, "mn": M_NEUTRON, "h": H_PLANCK},
                   {"Lt": 180.0, "t": 2.20, "mn": M_NEUTRON, "h": H_PLANCK}))


def s653_fraction_of_a_narrow_photon_beam_behind_aluminium_plates() -> Structure:
    return Structure(
        "S653", "Fraction of the intensity of a narrow beam of photons of one energy that passes a stack of aluminium plates", "modern physics",
        "narrow_beam_half_value_layer_number_of_layers_two_to_minus_n_fraction_plates_stacked_thicker",
        (_in("hvl", "length", "cm", "half-value layer of aluminium for the photons of the beam", 0.92, (0.7, 1.2), provenance="assumed"),
         _in("x", "length", "cm", "total thickness of the aluminium plates in the beam when today's session begins", 1.84, (1.0, 3.0)),
         _co("n", "dimensionless", "1", "number of half-value layers that the plates make up", "x/hvl"),
         _co("f", "fraction", "1", "fraction of the intensity in front of the plates that reaches the detector behind them", "2**(-n)")),
        "f",
        (Assumption("A-hvl", "The half-value layer is the thickness of aluminium that halves the intensity of the beam; because the beam is narrow and its photons have one energy, every further such thickness halves it again, so that the intensity falls by the factor 2 to the power of minus the thickness over the half-value layer.", "modelling", ("hvl", "x")),
         Assumption("A-geometry", "The plates are flat, perpendicular to the beam and in contact with one another, they are of one aluminium, and nothing else stands in the beam; the photons that scatter in the plates do not reach the detector (no build-up).", "boundary_condition", ("x",))),
        _spec("A narrow, parallel beam of photons of one energy, from a collimated source behind a shutter, crosses a stack of flat aluminium plates on its way to a detector. "
              "The plates are all of one aluminium, they lie in contact with one another perpendicular to the beam, and nothing else stands in the beam between the source and the detector. "
              "For the photons of this beam the half-value layer of aluminium is {hvl} cm: a thickness of one half-value layer halves the intensity of the beam, and a further such thickness halves it again, for every thickness. "
              "The beam is narrow, so that photons that scatter in the plates do not reach the detector. "
              "A centimetre is a hundredth of a metre. When today's session begins, the plates in the beam have the total thickness {x} cm, and the shutter of the source is closed.",
              "What fraction of the intensity in front of the plates reaches the detector behind them, counting the plates as they stand while the shutter is open?",
              "fraction of the intensity in front of the plates that reaches the detector behind them", "1",
              "A separate beam B in another instrument has a fraction {v} of its intensity left behind its filter, but it is unrelated to these plates.",
              "A reference beam B has a fraction {v} of its intensity left behind its filter.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the beam.", "W", equivalent="1",
              formats={"hvl": ".3g", "x": ".3g"}),
        ("x", 1.4), _solve_plate_fraction, 2,
        "the intensity as the solution of dI/ds = -mu I through the plates, with mu found from the half-value layer by bracketing exp(-mu hvl) = 1/2, instead of the closed power of one half",
        solver_rel_tol=1e-8,
        instances=({"hvl": 0.92, "x": 1.84},
                   {"hvl": 0.80, "x": 2.00},
                   {"hvl": 1.10, "x": 1.65},
                   {"hvl": 0.75, "x": 1.20}))


def s654_energy_of_a_compton_scattered_photon_at_the_detector_arm() -> Structure:
    return Structure(
        "S654", "Energy of the photons that a detector arm records at its angle after Compton scattering from a thin carbon block", "modern physics",
        "compton_shift_scattered_wavelength_scattered_energy_detector_arm_swung_further",
        (_in("lam", "length", "pm", "wavelength of the photons of the incident beam", 5.00, (3.0, 8.0)),
         _in("th", "angle", "deg", "angle of the detector arm to the direction of the incident beam when today's session begins", 50.0, (30.0, 80.0)),
         _h(), _c(), _me(),
         _co("dl", "length", "pm", "Compton shift of the wavelength at that angle", "h/(m*c)*(1 - cos(th))"),
         _co("lp", "length", "pm", "wavelength of the scattered photons", "lam + dl"),
         _co("Ep", "energy", "keV", "energy of the scattered photons", "h*c/lp")),
        "Ep",
        (Assumption("A-compton", "Each photon is scattered once by one electron, which is free and at rest before the collision (its binding energy is far below the photon energy); conservation of energy and momentum then gives the wavelength shift (h/(m c)) (1 - cos(theta)) with the stated Planck constant, speed of light and electron mass.", "modelling", ("lam", "th", "h", "c", "m")),
         Assumption("A-detector", "The arm turns about the block in the plane that holds the beam, its angle is measured from the direction of the incident beam, and the detector records only photons that the electrons have scattered through that angle (the coherent scattering is rejected by its energy).", "boundary_condition", ("th",))),
        _spec("A narrow, parallel beam of photons of wavelength λ = {lam} pm falls on a thin block of carbon, and a detector on an arm that turns about the block records the photons that the electrons of the block have scattered. "
              "Each photon is scattered once by one electron, which is free and at rest before the collision, since its binding energy is far below the photon energy; conservation of energy and momentum then fixes the scattered photon, and the detector records only photons scattered by electrons (the coherent scattering is rejected by its energy). "
              "The photon energy is h c over its wavelength, with h = {h} J s, c = {c} m/s and the electron mass m = {m} kg; a picometre is a trillionth of a metre, and the angle of the arm is measured from the direction of the incident beam, in the plane that holds the beam. "
              "When today's session begins, the arm stands at θ = {th}° from the beam, and the beam is shut off by a shutter.",
              "What is the energy of the photons that the detector records, counting the arm at the angle it has while the beam is on?",
              "energy of the photons that the detector records", "keV",
              "A separate detector B at another bench records photons of {v} {u}, but it is unrelated to this block.",
              "A reference detector B records photons of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scattering.", "W", equivalent="MeV",
              formats={"lam": ".3g", "th": ".3g", "h": ".9g", "c": ".10g", "m": ".11g"}),
        ("th", 1.3), _solve_compton_energy, 5,
        "the scattered photon found from the conservation of energy and of momentum of the photon and the electron by bracketing the root for the scattered momentum, instead of the closed wavelength shift (h/(m c))(1 - cos(theta))",
        solver_rel_tol=1e-8,
        instances=({"lam": 5.00, "th": 50.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 4.00, "th": 40.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 6.00, "th": 60.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 4.50, "th": 35.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON}))


def s655_greatest_energy_of_a_positron_made_by_the_hardest_photons_of_a_linac() -> Structure:
    return Structure(
        "S655", "Greatest kinetic energy of the positron of a pair made by the most energetic photons from the target of a linear accelerator", "modern physics",
        "linac_energy_gain_per_metre_powered_length_end_point_photon_pair_production_positron_energy_powered_length_longer",
        (_in("Ki", "energy", "MeV", "kinetic energy of the electrons when they enter the accelerating structure", 0.35, (0.1, 0.6)),
         _in("G", "energy_per_length", "MeV/m", "energy that an electron gains for each metre of powered length of the structure", 6.40, (4.0, 9.0)),
         _in("Lp", "length", "m", "powered length of the accelerating structure when today's session begins", 0.55, (0.3, 0.9)),
         _me(), _c(),
         _co("E", "energy", "MeV", "kinetic energy of the electrons that leave the structure, which is the energy of the most energetic photons", "Ki + G*Lp"),
         _co("rest", "energy", "MeV", "rest energy of the electron", "m*c**2"),
         _co("Kp", "energy", "MeV", "greatest kinetic energy that the positron of the pair can have", "E - 2*rest")),
        "Kp",
        (Assumption("A-linac", "The electrons stay on the crest of the accelerating wave, so that every metre of powered length gives them the energy G, and the beam loading and the radiation losses are neglected; the energy gain is G times the powered length.", "modelling", ("Ki", "G", "Lp")),
         Assumption("A-photon", "In the thin tungsten target the most energetic photons take the whole kinetic energy of an electron, and such a photon becomes an electron and a positron in the field of a heavy nucleus whose recoil energy is neglected; the greatest kinetic energy of the positron is the photon energy minus twice the rest energy of the electron, the case in which the electron takes no kinetic energy.", "boundary_condition", ("m", "c"))),
        _spec("In a linear accelerator, electrons of kinetic energy K_in = {Ki} MeV enter an accelerating structure and cross the length of it that is powered, in which each electron gains the energy G = {G} MeV for each metre; the electrons stay on the crest of the accelerating wave, so that the gain is G times the powered length, and the beam loading and the radiation losses are neglected. "
              "The electrons then strike a thin tungsten target. The most energetic photons that they make in it take the whole kinetic energy of an electron, and such a photon becomes an electron and a positron in the field of a tungsten nucleus, whose recoil energy is neglected because the nucleus is heavy. "
              "Energy is conserved in the conversion, and the rest energy of the electron and of the positron is m c² each, with m = {m} kg and c = {c} m/s; an electronvolt is the energy of one elementary charge crossing one volt, and a megaelectronvolt is a million electronvolts. "
              "When today's session begins, the powered length of the structure is {Lp} m, and the beam is not yet switched on.",
              "What is the greatest kinetic energy that the energy balance allows the positron of such a pair, counting the powered length as it stands while the beam runs?",
              "greatest kinetic energy that the energy balance allows the positron", "MeV",
              "A separate accelerator B in another hall makes positrons of {v} {u}, but it is unrelated to this structure.",
              "A reference accelerator B makes positrons of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pair.", "W", equivalent="keV",
              formats={"Ki": ".3g", "G": ".3g", "Lp": ".3g", "m": ".11g", "c": ".10g"}),
        ("Lp", 1.3), _solve_positron_energy, 5,
        "the energy gain integrated along the powered length, and the energy balance of the pair written for the total energies, the electron taking only its rest energy, instead of the closed K0 + G L - 2 m c^2",
        solver_rel_tol=1e-8,
        instances=({"Ki": 0.35, "G": 6.40, "Lp": 0.55, "m": M_ELECTRON, "c": C_LIGHT},
                   {"Ki": 0.25, "G": 5.50, "Lp": 0.70, "m": M_ELECTRON, "c": C_LIGHT},
                   {"Ki": 0.45, "G": 7.20, "Lp": 0.45, "m": M_ELECTRON, "c": C_LIGHT},
                   {"Ki": 0.30, "G": 4.80, "Lp": 0.85, "m": M_ELECTRON, "c": C_LIGHT}))


def s656_depth_of_the_bragg_peak_of_a_proton_beam_behind_bolus() -> Structure:
    return Structure(
        "S656", "Depth of the Bragg peak of a proton beam in a water phantom behind a stack of bolus sheets and a range-shifter plate", "modern physics",
        "proton_range_power_law_relative_stopping_power_bolus_plus_shifter_depth_of_peak_bolus_thicker",
        (_in("En", "energy", "MeV", "kinetic energy of the protons when they leave the beam nozzle", 140.0, (110.0, 180.0)),
         _in("Rr", "length", "cm", "range in water of protons of the reference energy", 7.72, (7.0, 8.5), provenance="assumed"),
         _in("Er", "energy", "MeV", "reference energy of the range law", 100.0, (90.0, 110.0), provenance="assumed"),
         _in("p", "dimensionless", "1", "exponent of the range law", 1.77, (1.7, 1.85), provenance="assumed"),
         _in("tb", "length", "cm", "thickness of the stack of bolus sheets when today's session begins", 1.50, (0.5, 3.0)),
         _in("rb", "dimensionless", "1", "relative stopping power of the bolus material", 1.03, (1.0, 1.1), provenance="assumed"),
         _in("ts", "length", "cm", "thickness of the range-shifter plate", 3.00, (1.5, 4.5)),
         _in("rs", "dimensionless", "1", "relative stopping power of the material of the range-shifter plate", 1.16, (1.1, 1.2), provenance="assumed"),
         _co("Rg", "length", "cm", "range of the protons in water", "Rr*(En/Er)**p"),
         _co("tt", "length", "cm", "total water-equivalent thickness in front of the phantom", "rb*tb + rs*ts"),
         _co("d", "length", "cm", "depth of the Bragg peak below the surface of the water", "Rg - tt")),
        "d",
        (Assumption("A-range", "The range in water of protons of kinetic energy E is R_ref (E/E_ref)^p with the stated reference range, reference energy and exponent, for every energy of the problem; the protons have no spread of range, and the Bragg peak lies at the end of the range.", "modelling", ("En", "Rr", "Er", "p")),
         Assumption("A-equivalent", "A layer of thickness t of a material of relative stopping power s takes away exactly the range s t from the protons, whatever their energy, so that the bolus and the range shifter add up as thicknesses of water; the protons cross the sheets and the plate perpendicular to their flat faces, with nothing else in the path.", "boundary_condition", ("tb", "rb", "ts", "rs"))),
        _spec("A beam of protons leaves a nozzle with the kinetic energy E = {En} MeV and crosses a stack of bolus sheets and a range-shifter plate, both flat and perpendicular to the beam, before it enters the flat surface of a water phantom. "
              "Nothing else lies in the path, and the protons have no spread of range. "
              "The range in water of protons of kinetic energy E' is R_ref (E'/E_ref)^p, with R_ref = {Rr} cm for the reference energy E_ref = {Er} MeV and the exponent p = {p}, for every energy of the problem, and the Bragg peak lies at the end of the range. "
              "A layer of thickness t of a material of relative stopping power s takes away exactly the range s t from the protons, whatever their energy, so that the water-equivalent thicknesses of the layers add. "
              "The range-shifter plate is {ts} cm thick, and the relative stopping power of its material is {rs}; the relative stopping power of the bolus material is {rb}. A centimetre is a hundredth of a metre. When today's session begins, the stack of bolus sheets is {tb} cm thick, and the beam is not yet on.",
              "At what depth below the surface of the water does the Bragg peak lie, counting the stack of bolus sheets as it stands while the beam is on?",
              "depth of the Bragg peak below the surface of the water", "cm",
              "A separate phantom B in another room has a peak at a depth of {v} {u}, but it is unrelated to this beam.",
              "A reference phantom B has a peak at a depth of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the beam.", "W", equivalent="mm",
              formats={"En": ".3g", "Rr": ".3g", "Er": ".3g", "p": ".3g", "tb": ".3g", "rb": ".3g", "ts": ".3g", "rs": ".3g"}),
        ("tb", 1.5), _solve_bragg_depth, 8,
        "the range found by integrating the energy loss, with the stopping power E^(1-p)/(a p) that belongs to the range law R = a E^p, from zero energy up to the energy of the protons, instead of the closed power law",
        solver_rel_tol=1e-8,
        instances=({"En": 140.0, "Rr": 7.72, "Er": 100.0, "p": 1.77, "tb": 1.50, "rb": 1.03, "ts": 3.00, "rs": 1.16},
                   {"En": 150.0, "Rr": 7.72, "Er": 100.0, "p": 1.77, "tb": 1.00, "rb": 1.02, "ts": 2.50, "rs": 1.15},
                   {"En": 125.0, "Rr": 7.70, "Er": 100.0, "p": 1.76, "tb": 2.00, "rb": 1.05, "ts": 3.50, "rs": 1.18},
                   {"En": 160.0, "Rr": 7.72, "Er": 100.0, "p": 1.77, "tb": 1.20, "rb": 1.04, "ts": 4.00, "rs": 1.12}))


def s657_sideways_shift_of_the_fastest_photoelectrons_in_a_magnetic_field_region() -> Structure:
    return Structure(
        "S657", "Sideways shift of the fastest photoelectrons as they cross a sharp-edged region of uniform magnetic field in front of the cathode", "modern physics",
        "photoelectron_greatest_energy_speed_larmor_radius_circle_chord_shift_field_region_deeper",
        (_in("lam", "length", "nm", "wavelength of the monochromatic light that falls on the cathode", 330.0, (300.0, 380.0)),
         _in("phi", "energy", "eV", "work function of the cathode surface", 2.30, (2.0, 2.4)),
         _in("B", "magnetic_field", "mT", "flux density of the uniform magnetic field in its region", 0.0400, (0.025, 0.04)),
         _in("ell", "length", "cm", "depth of the region of magnetic field in front of the cathode when today's session begins", 4.00, (3.0, 6.0)),
         _h(), _c(), _e(), _me(),
         _co("Eph", "energy", "eV", "energy of one photon of the light", "h*c/lam"),
         _co("K", "energy", "eV", "greatest kinetic energy of a photoelectron at its emission", "Eph - phi"),
         _co("v", "speed", "m/s", "speed of the fastest photoelectrons", "sqrt(2*K/m)"),
         _co("r", "length", "cm", "radius of the circle that the fastest photoelectrons follow in the field", "m*v/(e*B)"),
         _co("y", "length", "cm", "sideways shift of the electron from the normal through its starting point when it leaves the field region", "r - sqrt(r**2 - ell**2)")),
        "y",
        (Assumption("A-einstein", "Each absorbed photon frees at most one electron, and the freed electron with the greatest kinetic energy leaves the cathode surface with the photon energy h c/lambda minus the work function phi, in the direction of the normal; its motion is non-relativistic, with the stated electron mass and elementary charge, and 1 eV is e times 1 V.", "modelling", ("lam", "phi", "h", "c", "e", "m")),
         Assumption("A-field", "The magnetic field is uniform inside the region, which has sharp edges, runs parallel to the cathode surface and is zero outside it, and there is no electric field in the region (the cathode and its surroundings are at one potential), so that the electron moves on a circle of radius m v/(e B) in the plane perpendicular to the field from the surface to the far edge of the region, whose depth is smaller than that radius.", "boundary_condition", ("B", "ell"))),
        _spec("A vacuum photocell has a flat cathode, and monochromatic light of wavelength λ = {lam} nm falls on it. The photon energy is h c over λ, with h = {h} J s and c = {c} m/s, and the surface of the cathode has the work function φ = {phi} eV, an electronvolt being the energy e times one volt, with e = {e} C. "
              "Each absorbed photon frees at most one electron, and the freed electron with the greatest kinetic energy leaves the surface along its normal with the photon energy minus φ; the electron has the mass m = {m} kg and moves far below the speed of light, so that its kinetic energy is m v² over two. "
              "In front of the cathode lies a region of uniform magnetic field with sharp edges, bounded by the surface of the cathode and by a flat magnetic screen parallel to it, outside which the field is zero; the flux density in the region is B = {B} mT, and its direction is parallel to the cathode surface. A millitesla is a thousandth of a tesla, and a centimetre is a hundredth of a metre. "
              "There is no electric field in the region, the cathode and its surroundings being at one potential, and the electrons move without collisions; the depth of the region is smaller than the radius of the circle that the fastest electrons follow in the field. "
              "When today's session begins, the depth of the region from the cathode to the screen is {ell} cm, and the light is not yet switched on.",
              "How far to the side of the normal through its starting point has the fastest photoelectron moved when it leaves the field region, counting the depth of the region as it stands while the light is on?",
              "sideways shift of the fastest photoelectron when it leaves the field region", "cm",
              "A separate photocell B in another apparatus shows a shift of {v} {u}, but it is unrelated to this cathode.",
              "A reference photocell B shows a shift of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the photocell.", "W", equivalent="mm",
              formats={"lam": ".4g", "phi": ".3g", "B": ".3g", "ell": ".3g", "h": ".9g", "c": ".10g", "e": ".10g", "m": ".11g"}),
        ("ell", 1.3), _solve_field_shift, 8,
        "the circle x = r sin(s), y = r (1 - cos(s)) followed to the arc parameter at which x reaches the depth, found by bracketing, instead of the closed r - sqrt(r^2 - L^2)",
        solver_rel_tol=1e-8,
        instances=({"lam": 330.0, "phi": 2.30, "B": 0.0400, "ell": 4.00, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE, "m": M_ELECTRON},
                   {"lam": 310.0, "phi": 2.10, "B": 0.0350, "ell": 3.50, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE, "m": M_ELECTRON},
                   {"lam": 350.0, "phi": 2.40, "B": 0.0300, "ell": 4.50, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE, "m": M_ELECTRON},
                   {"lam": 300.0, "phi": 2.00, "B": 0.0400, "ell": 3.00, "h": H_PLANCK, "c": C_LIGHT, "e": E_CHARGE, "m": M_ELECTRON}))


def s658_kinetic_energy_of_the_recoil_electrons_that_go_with_the_photons_on_a_detector_ring() -> Structure:
    return Structure(
        "S658", "Kinetic energy of the recoil electrons of Compton scattering that go with the photons that land on a ring of a flat detector", "modern physics",
        "compton_flat_detector_ring_angle_arctan_shift_scattered_wavelength_electron_energy_detector_moved_back",
        (_in("lam", "length", "pm", "wavelength of the photons of the incident beam", 6.00, (4.0, 10.0)),
         _in("rr", "length", "cm", "radius of the ring on the detector plane on which the scattered photons are counted", 52.0, (30.0, 80.0)),
         _in("Ld", "length", "cm", "distance of the flat detector plane from the thin target along the beam when today's session begins", 30.0, (20.0, 60.0)),
         _h(), _c(), _me(),
         _co("th", "angle", "deg", "angle through which the photons that land on the ring are scattered", "atan(rr/Ld)"),
         _co("dl", "length", "pm", "Compton shift of the wavelength at that angle", "h/(m*c)*(1 - cos(th))"),
         _co("lp", "length", "pm", "wavelength of the scattered photons", "lam + dl"),
         _co("K", "energy", "keV", "kinetic energy of the recoil electron of that scattering", "h*c*(1/lam - 1/lp)")),
        "K",
        (Assumption("A-compton", "Each photon is scattered once by one electron, which is free and at rest before the collision (its binding energy is far below the photon energy); conservation of energy and momentum gives the wavelength shift (h/(m c)) (1 - cos(theta)), and the electron takes the photon energy that is lost.", "modelling", ("lam", "h", "c", "m")),
         Assumption("A-geometry", "The target is thin and so small that the photons come from one point on the axis of the beam; the detector plane is flat and perpendicular to the axis, the photon that lands at the distance rr from the axis was scattered through the angle with tan(theta) = rr/Ld, and the ring is counted whatever the energy of the photon.", "boundary_condition", ("rr", "Ld"))),
        _spec("A narrow, parallel beam of photons of wavelength λ = {lam} pm crosses a thin target that is so small that every scattered photon comes from one point on the axis of the beam. "
              "Behind the target stands a flat detector plane, perpendicular to the axis, which counts the photons that land on a ring of radius {rr} cm about the axis, a centimetre being a hundredth of a metre. "
              "Each photon is scattered once by one electron, which is free and at rest before the collision, since its binding energy is far below the photon energy, and conservation of energy and momentum then fixes the scattering. "
              "The photon energy is h c over its wavelength, with h = {h} J s, c = {c} m/s and the electron mass m = {m} kg, a picometre being a trillionth of a metre; the electron takes the energy that the photon loses. "
              "When today's session begins, the detector plane is {Ld} cm from the target along the beam, and the beam has not yet been switched on.",
              "What is the kinetic energy of the recoil electrons that go with the photons that land on the ring, counting the detector plane at the distance it has while the beam is on?",
              "kinetic energy of the recoil electrons that go with the photons that land on the ring", "keV",
              "A separate detector B at another bench counts electrons of {v} {u}, but it is unrelated to this ring.",
              "A reference detector B counts electrons of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the scattering.", "W", equivalent="eV",
              formats={"lam": ".3g", "rr": ".3g", "Ld": ".3g", "h": ".9g", "c": ".10g", "m": ".11g"}),
        ("Ld", 1.3), _solve_ring_electron_energy, 6,
        "the angle from the position on the plane, and the scattered momentum found from the conservation of energy and of momentum by bracketing, the electron taking the photon energy lost, instead of the closed wavelength shift",
        solver_rel_tol=1e-8,
        instances=({"lam": 6.00, "rr": 52.0, "Ld": 30.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 5.00, "rr": 40.0, "Ld": 25.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 8.00, "rr": 60.0, "Ld": 35.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON},
                   {"lam": 7.00, "rr": 45.0, "Ld": 28.0, "h": H_PLANCK, "c": C_LIGHT, "m": M_ELECTRON}))


def s659_dose_rate_in_water_at_a_distance_from_a_small_gamma_source() -> Structure:
    return Structure(
        "S659", "Dose rate in water at a point that a small gamma source on a stepper illuminates, with attenuation and the inverse-square law", "modern physics",
        "brachytherapy_point_source_inverse_square_exponential_attenuation_half_value_layer_dose_rate_source_stepped_farther",
        (_in("Dr0", "dose_rate", "Gy/h", "dose rate that the inverse-square law alone would give at the reference distance", 9.60, (4.0, 15.0)),
         _in("r0", "length", "cm", "reference distance", 1.00, (0.9, 1.1), provenance="assumed"),
         _in("hvl", "length", "cm", "half-value layer of water for the photons of the source", 10.9, (9.0, 12.0), provenance="assumed"),
         _in("r", "length", "cm", "distance between the source and the point in the water when today's session begins", 3.00, (2.0, 5.0)),
         _co("mu", "attenuation_coefficient", "1/cm", "linear attenuation coefficient of water for the photons of the source", "log(2)/hvl"),
         _co("at", "fraction", "1", "fraction of the primary photons that cross the water between the source and the point", "exp(-mu*r)"),
         _co("gm", "fraction", "1", "inverse-square factor between the reference distance and the point", "(r0/r)**2"),
         _co("Dr", "dose_rate", "Gy/h", "dose rate at the point", "Dr0*at*gm")),
        "Dr",
        (Assumption("A-model", "The source is a point and the water is uniform and extends far beyond the point; the dose rate is the product of the dose rate Dr0 that the inverse-square law alone would give at the reference distance, the inverse-square factor (r0/r)^2 and the fraction exp(-mu r) of the primary photons that cross the water, the scattered photons (the build-up) being neglected.", "modelling", ("Dr0", "r0", "hvl", "r")),
         Assumption("A-hvl", "The half-value layer is the thickness of water that halves the primary beam, so that mu = ln 2 over the half-value layer, and the photon energy is the same everywhere in the water.", "boundary_condition", ("hvl",))),
        _spec("In a water phantom, a small gamma source is driven along a straight catheter by a stepper that is programmed with a dwell position, and a small detector at a fixed point of the water records the dose rate. "
              "Treat the source as a point and the water as uniform and extending far beyond the point. If the water did not attenuate the photons, the inverse-square law would give the dose rate D_ref = {Dr0} Gy/h at the reference distance r_ref = {r0} cm from the source, and at the distance r it would give D_ref times (r_ref/r) squared; a gray is a joule per kilogram, and a centimetre is a hundredth of a metre. "
              "The water attenuates the primary photons: the half-value layer of water for them is {hvl} cm, so that the fraction of them that cross a thickness x is one half to the power of x over the half-value layer, with the attenuation coefficient ln two over the half-value layer. The photons that scatter in the water, the build-up, are neglected. "
              "The catheter lies on the straight line that runs from the detector away from it. When today's session begins, the programmed dwell position is at the distance {r} cm from the detector along the catheter, and the source is still in its shielded safe. When the source leaves the safe, the stepper drives it straight to the dwell position and it rests there while the dose rate is read; the dose that it gives in transit is neglected.",
              "What is the dose rate at the point of the detector with the source at rest at the dwell position, counting the dwell position as it stands while the dose rate is read?",
              "dose rate at the point of the detector", "Gy/h",
              "A separate source B in another phantom gives a dose rate of {v} {u}, but it is unrelated to this source.",
              "A reference source B gives a dose rate of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the dose rate.", "W", equivalent="mGy/h",
              formats={"Dr0": ".3g", "r0": ".3g", "hvl": ".3g", "r": ".3g"}),
        ("r", 1.3), _solve_dose_rate, 4,
        "the attenuation coefficient found from the half-value layer by bracketing exp(-mu hvl) = 1/2, the optical depth by quadrature of mu along the path, and the inverse-square factor, instead of the closed ln 2 over the half-value layer",
        solver_rel_tol=1e-8,
        instances=({"Dr0": 9.60, "r0": 1.00, "hvl": 10.9, "r": 3.00},
                   {"Dr0": 7.50, "r0": 1.00, "hvl": 10.0, "r": 2.50},
                   {"Dr0": 12.0, "r0": 1.00, "hvl": 11.5, "r": 3.50},
                   {"Dr0": 6.00, "r0": 1.00, "hvl": 9.80, "r": 2.20}))


def s660_first_order_spot_of_a_helium_beam_behind_a_transmission_grating() -> Structure:
    return Structure(
        "S660", "Distance between the central spot and the first-order spot of a helium atom beam on a detector behind a transmission grating", "modern physics",
        "helium_beam_de_broglie_wavelength_grating_equation_first_order_angle_spot_position_detector_moved_back",
        (_in("mh", "mass", "kg", "mass of a helium atom", 6.6465e-27, (6.6e-27, 6.7e-27), provenance="assumed"),
         _in("vb", "speed", "m/s", "speed of the atoms of the beam", 1750.0, (1500.0, 2200.0)),
         _in("d", "length", "nm", "period of the grating", 100.0, (80.0, 200.0)),
         _in("Ld", "length", "cm", "distance from the grating to the detector when today's session begins", 120.0, (80.0, 200.0)),
         _h(),
         _co("p", "momentum", "kg*m/s", "momentum of a helium atom of the beam", "mh*vb"),
         _co("lam", "length", "pm", "de Broglie wavelength of the atoms", "h/p"),
         _co("th", "angle", "mrad", "angle of the first diffraction order", "asin(lam/d)"),
         _co("x", "length", "mm", "distance between the central spot and the first-order spot on the detector", "Ld*tan(th)")),
        "x",
        (Assumption("A-broglie", "An atom of momentum p = m v has the de Broglie wavelength h/p, with the stated Planck constant; the speed is far below the speed of light and the same for all atoms of the beam.", "modelling", ("mh", "vb", "h")),
         Assumption("A-grating", "The beam falls perpendicular to the plane of the grating, and the first order leaves at the angle theta with d sin(theta) = lambda; the detector plane is parallel to the grating, at the distance Ld, and the beam and the atoms move in vacuum.", "boundary_condition", ("d", "Ld"))),
        _spec("A beam of helium atoms, all with the speed v = {vb} m/s, falls perpendicular to the plane of a transmission grating of period d = {d} nm, in vacuum, and a flat detector parallel to the grating records the spots of the atoms behind it. "
              "A helium atom has the mass m = {mh} kg, and its speed is far below the speed of light, so that its momentum is m v; its de Broglie wavelength is h over its momentum, with h = {h} J s. "
              "The first order of the grating leaves at the angle θ for which d sin θ equals the wavelength, and the spot of that order is found where the straight path at the angle θ meets the detector. "
              "A nanometre is a billionth of a metre, a milliradian is a thousandth of a radian, and a centimetre is a hundredth of a metre. "
              "When today's session begins, the detector is {Ld} cm behind the grating, and the beam is blocked by a shutter.",
              "What is the distance on the detector between the central spot and the first-order spot, counting the detector at the distance it has while the beam is on?",
              "distance on the detector between the central spot and the first-order spot", "mm",
              "A separate detector B in another chamber shows spots {v} {u} apart, but it is unrelated to this grating.",
              "A reference detector B shows spots {v} {u} apart.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the diffraction.", "W", equivalent="μm",
              formats={"mh": ".5g", "vb": ".4g", "d": ".4g", "Ld": ".4g", "h": ".9g"}),
        ("Ld", 1.3), _solve_grating_spot, 5,
        "the wavelength from the kinetic energy of the atom as h over the square root of 2 m K, the angle as the root of the grating equation d sin(theta) = lambda found by bracketing, and the spot as L tan(theta), instead of the closed momentum and the closed arcsine",
        solver_rel_tol=1e-8,
        instances=({"mh": 6.6465e-27, "vb": 1750.0, "d": 100.0, "Ld": 120.0, "h": H_PLANCK},
                   {"mh": 6.6465e-27, "vb": 1600.0, "d": 120.0, "Ld": 100.0, "h": H_PLANCK},
                   {"mh": 6.6465e-27, "vb": 2000.0, "d": 80.0, "Ld": 150.0, "h": H_PLANCK},
                   {"mh": 6.6465e-27, "vb": 1800.0, "d": 150.0, "Ld": 90.0, "h": H_PLANCK}))


ALL = (s651_greatest_energy_of_a_photoelectron_at_a_biased_anode, s652_de_broglie_wavelength_of_neutrons_from_their_time_of_flight,
       s653_fraction_of_a_narrow_photon_beam_behind_aluminium_plates, s654_energy_of_a_compton_scattered_photon_at_the_detector_arm,
       s655_greatest_energy_of_a_positron_made_by_the_hardest_photons_of_a_linac, s656_depth_of_the_bragg_peak_of_a_proton_beam_behind_bolus,
       s657_sideways_shift_of_the_fastest_photoelectrons_in_a_magnetic_field_region,
       s658_kinetic_energy_of_the_recoil_electrons_that_go_with_the_photons_on_a_detector_ring,
       s659_dose_rate_in_water_at_a_distance_from_a_small_gamma_source, s660_first_order_spot_of_a_helium_beam_behind_a_transmission_grating)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S651": "introductory", "S652": "introductory", "S653": "introductory", "S654": "intermediate", "S655": "intermediate", "S656": "intermediate",
    "S657": "upper-university", "S658": "upper-university", "S659": "upper-university", "S660": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S651": _plan(
        "S651",
        "Einstein's photoelectric equation gives the greatest kinetic energy at the cathode, and the bias adds the energy that the electron gains crossing the gap. Find the photon energy, then the greatest kinetic energy at the anode.",
        {"Eph": ("Photon energy, h c/lambda", "Light of one wavelength comes in photons of the same energy, and with h and c in SI units and the wavelength in metres the energy comes out in joules."),
         "Ka": ("Photon energy minus the work function plus e V", "The freed electron with the greatest energy leaves with the photon energy minus the work function, and the field of the gap adds e V to the kinetic energy of an electron that crosses it.")},
        "About 2.2 eV at a bias of 1.5 V: the photon energy of 2.95 eV less 2.30 eV leaves 0.65 eV, and the bias adds 1.5 eV."),
    "S652": _plan(
        "S652",
        "The neutrons that arrive at the delay all left together, so their speed is the length of the tube over the delay; the de Broglie relation turns that speed into a wavelength. Find the speed, then the wavelength.",
        {"v": ("Speed, tube length over delay", "The counted neutrons left the chopper together and crossed the whole tube in the delay, at one constant speed."),
         "lam": ("De Broglie wavelength, h/(m v)", "A particle of momentum m v, at a speed far below that of light, has the wavelength h over its momentum.")},
        "About 0.5 nm at 800 m/s: the wavelength of slow neutrons is about the spacing of atoms in a crystal."),
    "S653": _plan(
        "S653",
        "Each half-value layer halves the intensity of the narrow beam, so the intensity is one half to the power of the number of half-value layers in the plates. Find the number of layers, then the fraction that passes.",
        {"n": ("Number of half-value layers, x/hvl", "The total thickness of the plates over the thickness that halves the beam."),
         "f": ("Fraction that passes, 2^(-n)", "Each layer halves the intensity, and the beam is narrow, so no scattered photons reach the detector.")},
        "Exactly one quarter for two half-value layers."),
    "S654": _plan(
        "S654",
        "A photon scattered by a free electron at rest loses wavelength shift of (h/(m c))(1 - cos theta); the scattered energy follows from the new wavelength. Find the shift, then the new wavelength, then its energy.",
        {"dl": ("Compton shift, (h/(m c))(1 - cos theta)", "Conservation of energy and momentum in the collision of a photon with a free electron at rest."),
         "lp": ("Scattered wavelength, lambda + shift", "The scattered photon has the incident wavelength plus the shift."),
         "Ep": ("Scattered photon energy, h c/lambda'", "The energy of a photon of the scattered wavelength.")},
        "About 215 keV for a 248 keV photon scattered through 50 degrees: the photon loses about a seventh of its energy."),
    "S655": _plan(
        "S655",
        "The electrons gain the energy G for each powered metre, the most energetic photons take the whole kinetic energy of an electron, and the pair takes the rest energy twice; the positron has the greatest energy when the electron takes none. Find the photon energy, the rest energy, then the positron energy.",
        {"E": ("Electron energy, K0 + G L", "The electrons gain the energy G for each metre of powered length, staying on the crest."),
         "rest": ("Rest energy of the electron, m c^2", "The rest energy of the electron and of the positron, in joules, converted to megaelectronvolts."),
         "Kp": ("Greatest kinetic energy of the positron, E - 2 m c^2", "The photon pays the rest energy of both particles, and the least kinetic energy of the electron is zero.")},
        "About 3.4 MeV for an end-point energy of 3.87 MeV: the pair costs 1.022 MeV."),
    "S656": _plan(
        "S656",
        "The range of the protons in water follows from the power law; the bolus sheets and the shifter plate use up their water-equivalent thicknesses of it, and the peak lies at the rest of the range. Find the range, the thickness in front, then the depth.",
        {"Rg": ("Range in water, R_ref (E/E_ref)^p", "The range law of the problem at the energy of the beam."),
         "tt": ("Water-equivalent thickness in front, s_b t_b + s_s t_s", "A layer takes away its thickness times the relative stopping power of its material from the range, and the thicknesses add."),
         "d": ("Depth of the peak, range minus the thickness in front", "The Bragg peak lies at the end of the range, which is measured from the surface of the water after the layers.")},
        "About 9 cm for a range of 14 cm and 5 cm of water-equivalent material in front."),
    "S657": _plan(
        "S657",
        "The fastest photoelectron leaves the cathode with the photon energy minus the work function; in the magnetic field it moves on a circle whose radius follows from its speed, and the shift to the side after the depth of the region follows from the geometry of the circle. Find the photon energy, the greatest kinetic energy, the speed, the radius, then the shift.",
        {"Eph": ("Photon energy, h c/lambda", "The energy of one photon of the light."),
         "K": ("Greatest kinetic energy, photon energy minus the work function", "Einstein's photoelectric equation for the freed electron with the greatest energy."),
         "v": ("Speed from the kinetic energy, sqrt(2 K/m)", "The kinetic energy of a non-relativistic electron is m v^2/2."),
         "r": ("Radius of the circle, m v/(e B)", "The magnetic force e v B is the centripetal force of an electron that moves perpendicular to the field."),
         "y": ("Sideways shift, r - sqrt(r^2 - L^2)", "The electron starts along the normal and follows the circle of radius r; where it has moved the depth L along the normal it has moved sideways by the sagitta r minus the root.")},
        "A few centimetres on a circle of about ten centimetres radius when the region is four centimetres deep."),
    "S658": _plan(
        "S658",
        "The ring on the flat detector fixes the scattering angle; the photon loses wavelength shift (h/(m c))(1 - cos theta), and the electron takes the energy that the photon loses. Find the angle, the shift, the scattered wavelength, then the electron energy.",
        {"th": ("Scattering angle, arctan(ring radius/distance)", "The photon from the point-like target that lands at the radius rr on the plane at the distance Ld left at that angle to the axis."),
         "dl": ("Compton shift, (h/(m c))(1 - cos theta)", "Conservation of energy and momentum in the collision of a photon with a free electron at rest."),
         "lp": ("Scattered wavelength, lambda + shift", "The scattered photon has the incident wavelength plus the shift."),
         "K": ("Electron energy, h c (1/lambda - 1/lambda')", "The electron takes the energy that the photon loses, the difference of the photon energies.")},
        "A few tens of keV for a 200 keV photon scattered through 60 degrees."),
    "S659": _plan(
        "S659",
        "The dose rate is the inverse-square dose rate times the fraction of the primary photons that the water lets through. Find the attenuation coefficient, the transmitted fraction, the inverse-square factor, then the dose rate.",
        {"mu": ("Attenuation coefficient, ln 2/(half-value layer)", "A half-value layer halves the primary beam, so that exp(-mu hvl) = 1/2."),
         "at": ("Transmitted fraction, exp(-mu r)", "The primary photons are attenuated exponentially along the path from the source to the point."),
         "gm": ("Inverse-square factor, (r0/r)^2", "A point source gives a dose rate that falls as the inverse square of the distance."),
         "Dr": ("Dose rate, Dr0 times the two factors", "The product of the inverse-square dose rate and the transmitted fraction, with the build-up neglected.")},
        "About 0.9 Gy/h at 3 cm: a ninth of the dose rate at 1 cm, less about eighteen per cent in the water."),
    "S660": _plan(
        "S660",
        "The atoms have the de Broglie wavelength h/(m v); the grating sends the first order to the angle with d sin theta = lambda, and the spot lies at L tan theta on the detector. Find the momentum, the wavelength, the angle, then the position.",
        {"p": ("Momentum of a helium atom, m v", "The atom moves far below the speed of light, so its momentum is its mass times its speed."),
         "lam": ("De Broglie wavelength, h/p", "A particle of momentum p has the wavelength h over p."),
         "th": ("First-order angle, arcsin(lambda/d)", "A grating of period d sends the first order to the angle with d sin theta = lambda."),
         "x": ("Spot position, L tan theta", "The straight path at the angle theta meets the detector plane at the distance L tan theta from the central spot.")},
        "A fraction of a millimetre to a millimetre: the wavelength is a few hundredths of a nanometre against a period of one hundred nanometres."),
}
