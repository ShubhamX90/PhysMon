"""M500 phase 4, batch b16: ten new DECOY-v2 structures S551 to S560 in quantum mechanics (the deflection of silver atoms in a Stern-Gerlach magnet, the excitation probability of a driven two-level atom, the splitting of the n = 2 level of hydrogen in an electric field, the survival of hydrogen atoms in the 2p level along a beam, the populations of two rotational levels of a hydrogen deuteride gas, the precession of the spin of cold neutrons in a solenoid, the torque of circularly polarised light on a half-wave plate, the rate of atoms through a second Stern-Gerlach magnet, the lowest level of an electron on a ring threaded by a magnetic flux and the Doppler width of the Balmer-alpha line), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b15.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the deflection from the equations of motion integrated through the magnet and the drift; the excitation probability from the matrix exponential of the two-level Hamiltonian; the splitting from the diagonalisation of the field-coupled pair of states; the survival from the decay equation integrated along the flight; the populations from the moment of inertia of the two point masses about their centre of mass and the Boltzmann factors; the precession angle from the integral of the rate of turning along the flight; the torque from the rate of photons times the angular momentum that each gives to the plate; the rate through the second magnet from the spin-one-half eigenvectors of the rotated axis; the lowest level of the ring from the smallest energy over all integer quantum numbers; the width of the line from the half-maximum points of the Doppler profile), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the particle and its mass, the law that the problem asks to use, the state of the system, the field and its direction, every constant with the value that the solver uses) is stated in the problem text.

Quantum mechanics is the topic: angular momentum, spin, hydrogen-like atoms, two-state systems and simple perturbation. The batch avoids the programs of S248 (the Larmor frequency of a proton), S347 (the excess of spins along a field), S353 (the electron freed from a hydrogen-like ion), S365 and S274 (Zeeman components), S273 (muonic capture), S74 (the recoil of a hydrogen atom), S491 and S498 (two-level thermodynamics) and the earlier quantum structures of b15 (wells, slit uncertainty, LC levels, tunnelling, field emission, neutron reflection, free spreading, quantum dots, linewidth, lattice traps).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S553, S557, S558 introductory (two relations); S551, S554, S556 intermediate (three relations); S552, S555, S559, S560 upper-university (four relations).
Relations (computed nodes): S551 3, S552 4, S553 2, S554 3, S555 4, S556 3, S557 2, S558 2, S559 4, S560 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    energy, length, time = dm.UNITS["J"].dim, dm.UNITS["m"].dim, dm.UNITS["s"].dim
    tesla, amp = dm.UNITS["T"].dim, dm.UNITS["A"].dim
    extra = (("meV", energy, 1.602176634e-22),
             ("neV", energy, 1.602176634e-28),
             ("fN*m", energy, 1e-15),
             ("pN*m", energy, 1e-12),
             ("T/m", tesla / length, 1.0),
             ("mT/A", tesla / amp, 1e-3),
             ("J/T", energy / tesla, 1.0),
             ("μeV", energy, 1.602176634e-25),
             ("rad/(s*T)", time ** -1 / tesla, 1.0),
             ("kHz", time ** -1, 1e3))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

QE = 1.602176634e-19  # joules per electronvolt, the value stated in every text that uses it
HBAR = 1.0546e-34
ME = 9.109e-31
AMU = 1.6605e-27


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_sg_deflection(length, drift, gradient, speed, mass_number, u, mu_b):
    # The equations of motion of an atom across the beam, integrated in time: the acceleration mu_B G/m acts while the atom is between the pole pieces (0 <= t <= L/v) and none afterwards; the displacement is read when the atom has covered the
    # drift distance D beyond the pole pieces, that is at t = (L + D)/v.
    mass = mass_number * u
    accel = mu_b * gradient / mass
    t_in = length / speed
    t_end = (length + drift) / speed

    def rhs(t, y):
        return (y[1], accel if t < t_in else 0.0)

    first = solve_ivp(rhs, (0.0, t_in), (0.0, 0.0), rtol=1e-12, atol=1e-18, method="DOP853")
    second = solve_ivp(rhs, (t_in, t_end), first.y[:, -1], rtol=1e-12, atol=1e-18, method="DOP853")
    return float(second.y[0, -1])


def _solve_rabi_probability(rabi_khz, detuning_khz, pulse_us):
    # The Schroedinger equation of the two-level atom in the rotating frame, i d/dt (c_g, c_e) = (1/2) [[0, Omega], [Omega, -2 Delta]] (c_g, c_e), solved over the pulse by the matrix exponential; the probability is |c_e|^2.
    omega = 2.0 * math.pi * rabi_khz
    delta = 2.0 * math.pi * detuning_khz
    hamiltonian = 0.5 * np.array([[0.0, omega], [omega, -2.0 * delta]], dtype=complex)
    state = expm(-1j * hamiltonian * pulse_us) @ np.array([1.0, 0.0], dtype=complex)
    return float(abs(state[1]) ** 2)


def _solve_stark_splitting(volts, gap, qe, a0):
    # The 2s and 2p(m = 0) states of hydrogen are coupled by the energy e F z, whose matrix element is -3 e a0 F; the pair is diagonalised and the two eigenvalues are the outer components of the level, their difference being the splitting.
    field = volts / gap
    coupling = -3.0 * qe * a0 * field
    values = np.linalg.eigvalsh(np.array([[0.0, coupling], [coupling, 0.0]]))
    return float(values[1] - values[0])


def _solve_survival(volts, distance, mass_number, u, qe, rate):
    # The atom has the kinetic energy of the proton, e U = (1/2) m v^2; the population of the 2p level is integrated from the decay equation dP/dt = -A P over the flight time d/v.
    speed = math.sqrt(2.0 * qe * volts / (mass_number * u))
    flight = distance / speed
    sol = solve_ivp(lambda t, y: (-rate * y[0],), (0.0, flight), (1.0,), rtol=1e-12, atol=1e-16, method="DOP853")
    return float(sol.y[0, -1])


def _solve_rotor_ratio(temperature, mass_d, mass_h, bond, u, hbar, k_b):
    # The moment of inertia from the two point masses about their centre of mass (distances m_h r/(m_d + m_h) and m_d r/(m_d + m_h)); the level energies hbar^2 J (J + 1)/(2 I); the populations of the levels J = 2 and J = 1 are their
    # degeneracies times Boltzmann factors, and the ratio is taken from the two populations.
    m_d, m_h = mass_d * u, mass_h * u
    x_d = bond * m_h / (m_d + m_h)
    x_h = bond * m_d / (m_d + m_h)
    inertia = m_d * x_d ** 2 + m_h * x_h ** 2

    def population(j):
        return (2 * j + 1) * math.exp(-hbar ** 2 * j * (j + 1) / (2.0 * inertia) / (k_b * temperature))

    return float(population(2) / population(1))


def _solve_neutron_angle(wavelength, field, length, mass, h, gamma):
    # The speed from the momentum h/lambda; the angle of the spin about the field is integrated along the flight, d(phi)/dx = gamma B/v over the length of the field region.
    speed = h / (wavelength * mass)
    sol = solve_ivp(lambda x, y: (gamma * field / speed,), (0.0, length), (0.0,), rtol=1e-12, atol=1e-14, method="DOP853")
    return float(sol.y[0, -1])


def _solve_plate_torque(power, wavelength, c):
    # The rate of photons P/(hbar omega) times the 2 hbar that each gives to the plate when its helicity is reversed; hbar is taken as an arbitrary value (it cancels) and the angular frequency from the wavelength.
    hbar = 1.0546e-34
    omega = 2.0 * math.pi * c / wavelength
    rate = power / (hbar * omega)
    return float(rate * 2.0 * hbar)


def _solve_second_magnet(rate, angle):
    # The spin-up state along z is the first eigenvector of sigma_z; the axis n = (sin(theta), 0, cos(theta)) has the Pauli matrix sigma_n, whose eigenvector for +1 is found by diagonalisation; half of the unpolarised atoms enter the
    # second magnet and the fraction of them found with spin +hbar/2 along n is |<+n|+z>|^2.
    sigma_n = np.array([[math.cos(angle), math.sin(angle)], [math.sin(angle), -math.cos(angle)]], dtype=complex)
    values, vectors = np.linalg.eigh(sigma_n)
    plus_n = vectors[:, int(np.argmax(values))]
    probability = abs(plus_n[0]) ** 2  # overlap with the first basis vector, spin up along z
    return float(0.5 * rate * probability)


def _solve_ring_level(current, coil, radius, h, qe, hbar, me):
    # The flux through the ring, the flux quantum h/e, and the energies hbar^2 (m - Phi/Phi0)^2/(2 m_e r^2) of all the integer quantum numbers m from -12 to 12; the lowest of them is the level of the electron.
    field = coil * current
    flux = field * math.pi * radius ** 2
    x = flux / (h / qe)
    energies = [hbar ** 2 * (m - x) ** 2 / (2.0 * me * radius ** 2) for m in range(-12, 13)]
    return float(min(energies))


def _solve_balmer_width(temperature, r_inf, me, mp, k_b, c):
    # The line centre from 1/lambda = R_H (1/4 - 1/9); the Doppler profile of the intensity, exp(-m c^2 (lambda - lambda0)^2/(2 k T lambda0^2)), has its half-maximum points found by root finding; the width is their separation.
    r_h = r_inf / (1.0 + me / mp)
    lam0 = 1.0 / (r_h * (1.0 / 4.0 - 1.0 / 9.0))
    m = mp + me

    def profile(lam):
        return math.exp(-m * c ** 2 * (lam - lam0) ** 2 / (2.0 * k_b * temperature * lam0 ** 2))

    sigma = lam0 * math.sqrt(k_b * temperature / (m * c ** 2))
    right = brentq(lambda lam: profile(lam) - 0.5, lam0, lam0 + 8.0 * sigma, xtol=1e-24, rtol=1e-14)
    left = brentq(lambda lam: profile(lam) - 0.5, lam0 - 8.0 * sigma, lam0, xtol=1e-24, rtol=1e-14)
    return float(right - left)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s551_stern_gerlach_deflection() -> Structure:
    return Structure(
        "S551", "Distance from the undeflected line at which silver atoms of one spin state strike a plate beyond a Stern-Gerlach magnet", "quantum mechanics",
        "stern_gerlach_silver_atoms_bohr_magneton_force_gradient_deflection_then_drift_to_plate_plate_moved_farther_out",
        (_in("L", "length", "cm", "length of the pole pieces along the beam", 3.5, (2.5, 5.0)),
         _in("D", "length", "cm", "distance from the end of the pole pieces to the detector plate along the beam when today's session begins", 10.0, (6.0, 30.0)),
         _in("G", "field_gradient", "T/m", "gradient of the magnetic field strength across the beam between the pole pieces", 1200.0, (800.0, 2000.0)),
         _in("v", "speed", "m/s", "speed of an atom along the beam", 520.0, (400.0, 700.0)),
         _in("M", "ratio", "1", "mass of a silver atom as a number of atomic mass units, a stated constant", 107.87, (107.0, 108.5), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("muB", "magnetic_moment", "J/T", "the Bohr magneton, a stated constant", 9.274e-24, (9.2e-24, 9.3e-24), provenance="assumed"),
         _co("m", "mass", "kg", "mass of a silver atom", "M*u"),
         _co("a", "acceleration", "m/s^2", "acceleration of an atom across the beam while it is between the pole pieces", "muB*G/m"),
         _co("z", "length", "mm", "distance of the atoms of one spin state from the undeflected line at the plate", "a*L*(L/2 + D)/v**2")),
        "z",
        (Assumption("A-moment", "A silver atom in its ground level has no orbital angular momentum and one unpaired electron spin, so that the component of its magnetic moment along the field is plus or minus one Bohr magneton (the g-factor taken as exactly two), and the force on it "
                                "is that component times the gradient of the field strength; the gradient is uniform over the whole length of the pole pieces and zero beyond them.", "modelling", ("G", "muB", "M", "u")),
         Assumption("A-flight", "The atoms fly in a vacuum with a speed along the beam that stays equal to v (the speed across it stays tiny beside v), gravity is neglected, and the plate is flat and perpendicular to the beam; sliding the plate farther out along the beam adds the "
                                "distance to D while the pole pieces stay where they are.", "boundary_condition", ("v", "D", "L"))),
        _spec("A beam of silver atoms in their ground level, each with one unpaired electron spin and no orbital angular momentum, flies in a vacuum at {v} m/s along a straight line, with no velocity across the line, through a Stern-Gerlach magnet whose pole pieces are {L} cm long. Between the pole pieces "
              "the field has a fixed direction across the beam and its strength changes at a uniform gradient of {G} T/m along that direction, over the whole length of the pole pieces and not at all beyond them. The component of the magnetic moment of an atom along the field is "
              "plus or minus one Bohr magneton, which is {muB} J/T, and the force on an atom is that component times the gradient of the field strength. A silver atom has {M} atomic mass units, where one atomic mass unit is {u} kg. Gravity is neglected, and the speed of an "
              "atom along the beam stays equal to its speed on entering, the speed gained across the beam being tiny beside it. When today's session begins a flat detector plate stands perpendicular to the beam, {D} cm beyond the end of the pole pieces, measured along the beam.",
              "What is the distance from the undeflected line at which the atoms of one spin state strike the plate, counting the plate as it stands when the atoms arrive?",
              "distance from the undeflected line at which the atoms strike the plate", "mm",
              "A separate beam B in another apparatus strikes its plate {v} {u} from its undeflected line, but it is unrelated to these atoms.",
              "A reference beam B strikes its plate {v} {u} from its undeflected line.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the deflection.", "W", equivalent="cm", formats={"M": ".5g", "u": ".5g", "muB": ".4g"}),
        ("D", 1.3), _solve_sg_deflection, 7,
        "the equations of motion of an atom across the beam integrated in time through the magnet and then through the drift, instead of the closed form a L (L/2 + D)/v^2",
        solver_rel_tol=1e-9,
        instances=({"L": 3.5, "D": 10.0, "G": 1200.0, "v": 520.0, "M": 107.87, "u": 1.6605e-27, "muB": 9.274e-24},
                   {"L": 4.0, "D": 12.0, "G": 1000.0, "v": 480.0, "M": 107.87, "u": 1.6605e-27, "muB": 9.274e-24},
                   {"L": 3.0, "D": 8.0, "G": 1500.0, "v": 560.0, "M": 107.87, "u": 1.6605e-27, "muB": 9.274e-24},
                   {"L": 4.5, "D": 15.0, "G": 900.0, "v": 450.0, "M": 107.9, "u": 1.66e-27, "muB": 9.27e-24}))


def s552_rabi_probability() -> Structure:
    return Structure(
        "S552", "Probability that a driven two-level atom is in its upper level at the end of a square pulse, from the Rabi formula", "quantum mechanics",
        "rabi_formula_two_level_atom_square_pulse_detuned_drive_frequency_raised",
        (_in("fR", "frequency", "kHz", "Rabi frequency of the drive, its angular Rabi frequency divided by two pi", 25.0, (15.0, 35.0)),
         _in("d", "frequency", "kHz", "amount by which the frequency of the drive exceeds the transition frequency of the atoms when today's session begins", 8.0, (4.0, 14.0)),
         _in("t", "time", "μs", "length of the pulse", 20.0, (12.0, 30.0)),
         _co("Om", "angular_frequency", "rad/s", "angular Rabi frequency of the drive", "2*pi*fR"),
         _co("Dl", "angular_frequency", "rad/s", "angular detuning of the drive", "2*pi*d"),
         _co("Og", "angular_frequency", "rad/s", "generalised angular Rabi frequency", "sqrt(Om**2 + Dl**2)"),
         _co("P", "probability", "1", "probability of finding an atom in its upper level at the end of the pulse", "(Om/Og)**2*sin(Og*t/2)**2")),
        "P",
        (Assumption("A-rabi", "The atoms are two-level systems with no decay or dephasing during the pulse, all in the lower level at its start; the drive has constant amplitude during the pulse, is treated in the rotating-wave approximation (all the frequencies of the problem are small "
                              "against the transition frequency), and the probability follows the Rabi formula P = Omega^2/(Omega^2 + Delta^2) sin^2(sqrt(Omega^2 + Delta^2) t/2) with Omega = 2 pi fR and Delta = 2 pi d.", "modelling", ("fR", "d", "t")),
         Assumption("A-detune", "Raising the frequency of the drive by a further amount, with the transition frequency of the atoms and the Rabi frequency staying where they are, adds it to the detuning, so d becomes d + q.", "boundary_condition", ("d",))),
        _spec("A cloud of identical atoms, each a two-level system, is prepared in its lower level and then driven by a pulse of constant amplitude that is switched on abruptly and switched off abruptly {t} μs later. During the pulse the atoms do not decay or lose phase, and "
              "the drive acts in the rotating-wave approximation. The Rabi frequency of the drive, that is its angular Rabi frequency divided by two pi, is {fR} kHz. When today's session begins the frequency of the drive exceeds the transition frequency of the atoms by {d} kHz. "
              "Take the probability of finding an atom in its upper level at the end of the pulse to follow the Rabi formula: Ω squared over the sum of Ω squared and Δ squared, times the square of the sine of half the square root of that sum times the pulse length, "
              "where Ω is two pi times the Rabi frequency and Δ is two pi times the amount by which the frequency of the drive exceeds the transition frequency.",
              "What is the probability of finding an atom in its upper level at the end of the pulse, counting the frequency of the drive as it stands when the pulse is applied?",
              "probability of finding an atom in its upper level at the end of the pulse", "1",
              "A separate cloud B in another trap has a probability {v} of being in its upper level, but it is unrelated to these atoms.",
              "A reference cloud B has a probability {v} of being in its upper level.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the excitation.", "W", equivalent="1", formats={"fR": ".3g", "d": ".3g"}),
        ("d", 1.3), _solve_rabi_probability, 3,
        "the Schroedinger equation of the two-level atom in the rotating frame solved over the pulse by the matrix exponential of its Hamiltonian, instead of the closed Rabi formula",
        solver_rel_tol=1e-9,
        instances=({"fR": 25.0, "d": 8.0, "t": 20.0}, {"fR": 20.0, "d": 6.0, "t": 25.0}, {"fR": 30.0, "d": 10.0, "t": 15.0}, {"fR": 22.0, "d": 5.0, "t": 24.0}))


def s553_hydrogen_stark_splitting() -> Structure:
    return Structure(
        "S553", "Separation of the outer components of the n = 2 level of hydrogen atoms between two plates, from the linear Stark effect", "quantum mechanics",
        "hydrogen_n_two_level_linear_stark_splitting_three_e_a0_field_voltage_across_plates_raised",
        (_in("V", "voltage", "V", "potential difference between the plates when today's session begins", 300.0, (200.0, 480.0)),
         _in("d", "length", "mm", "distance between the plates", 0.10, (0.06, 0.15)),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("a0", "length", "m", "the Bohr radius of hydrogen, a stated constant", 5.29177e-11, (5.29e-11, 5.30e-11), provenance="assumed"),
         _co("F", "electric_field", "kV/m", "strength of the electric field between the plates", "V/d"),
         _co("dE", "energy", "meV", "separation in energy of the two outermost components of the n = 2 level", "6*qe*a0*F")),
        "dE",
        (Assumption("A-stark", "The hydrogen atoms are in the n = 2 level, whose four states are degenerate when the fine structure and the Lamb shift are neglected; the field between the plates is uniform, of strength V/d, and is weak against the atomic fields, so that first-order "
                               "degenerate perturbation theory applies: the two outermost components lie 3 e a0 F above and below the energy at zero field.", "modelling", ("V", "d", "qe", "a0")),
         Assumption("A-plates", "Raising the voltage across the plates by a further amount adds it to V while the plates stay where they are, so V becomes V + q.", "boundary_condition", ("V",))),
        _spec("Hydrogen atoms in the level of principal quantum number two fly through the narrow gap between two parallel plates that are {d} mm apart. The field between the plates is uniform and equals the potential difference between them divided by their distance apart. When today's "
              "session begins the potential difference between the plates is {V} V. The fine structure and the Lamb shift are neglected, so that the four states of that level have one energy when there is no field, and the field is weak against the fields inside the atom. "
              "For such an atom the linear Stark effect makes two of the components of the level move to three times e a_B F above and three times e a_B F below the energy at zero field, where F is the strength of the field, a_B is the Bohr radius, {a0} m, and e is the charge of the electron, {qe} C, "
              "so that one electronvolt is that charge times one volt.",
              "What is the separation in energy of the two outermost components of the level of principal quantum number two, counting the potential difference as it stands when the atoms are between the plates?",
              "separation in energy of the two outermost components of the level", "meV",
              "A separate level B in another atom has a separation of {v} {u}, but it is unrelated to this hydrogen.",
              "A reference level B has a separation of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the splitting.", "m", equivalent="eV", formats={"d": ".3g", "qe": ".10g", "a0": ".6g"}),
        ("V", 1.3), _solve_stark_splitting, 4,
        "the diagonalisation of the 2 x 2 matrix that couples the 2s and 2p(m = 0) states through the energy e F z (matrix element -3 e a0 F), the splitting being the difference of its eigenvalues, instead of 6 e a0 F",
        solver_rel_tol=1e-9,
        instances=({"V": 300.0, "d": 0.10, "qe": 1.602176634e-19, "a0": 5.29177e-11}, {"V": 250.0, "d": 0.08, "qe": 1.602176634e-19, "a0": 5.29177e-11},
                   {"V": 360.0, "d": 0.12, "qe": 1.602176634e-19, "a0": 5.29177e-11}, {"V": 400.0, "d": 0.10, "qe": 1.602176634e-19, "a0": 5.292e-11}))


def s554_hydrogen_2p_survival() -> Structure:
    return Structure(
        "S554", "Fraction of hydrogen atoms still in the 2p level when they reach a viewing slit downstream of a foil", "quantum mechanics",
        "hydrogen_atom_beam_2p_level_exponential_decay_over_flight_time_from_transition_rate_viewing_slit_moved_downstream",
        (_in("U", "voltage", "kV", "potential difference through which the protons were accelerated from rest", 100.0, (60.0, 150.0)),
         _in("d", "length", "cm", "distance from the foil to the viewing slit along the beam when today's session begins", 1.0, (0.6, 2.0)),
         _in("M", "ratio", "1", "mass of a hydrogen atom as a number of atomic mass units, a stated constant", 1.00783, (1.0078, 1.0079), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("A", "rate", "1/s", "transition probability per unit time of the 2p level of hydrogen, a stated constant", 6.265e8, (6.2e8, 6.3e8), provenance="assumed"),
         _co("v", "speed", "km/s", "speed of a hydrogen atom along the beam", "sqrt(2*qe*U/(M*u))"),
         _co("tau", "time", "ns", "lifetime of the 2p level", "1/A"),
         _co("f", "probability", "1", "fraction of the atoms still in the 2p level at the slit", "exp(-d/(v*tau))")),
        "f",
        (Assumption("A-beam", "Each proton gains the kinetic energy e U, picks up an electron in a thin foil without changing its kinetic energy, and leaves the foil as a hydrogen atom in the 2p level; the atoms fly in a vacuum, in no field, in a straight line at a constant speed (non-relativistic, "
                              "the recoil of the photons neglected), and the 2p level decays only to the ground level.", "modelling", ("U", "M", "u", "qe")),
         Assumption("A-decay", "The population of the 2p level falls as exp(-A t) with the transition probability per unit time A, the lifetime being 1/A, and t is the flight time d/v; moving the slit farther down the beam adds the distance to d while the foil stays where it is.", "boundary_condition", ("A", "d"))),
        _spec("Protons that have been accelerated from rest through a potential difference of {U} kV cross a thin foil in a vacuum, pick up an electron in it without any change of kinetic energy, and leave it as hydrogen atoms that are in the p level of principal quantum number two, the lowest p level, at the moment they leave. "
              "They fly on in a straight line at constant speed, with no electric or magnetic field acting on them, non-relativistically, and the recoil of the light that they give out is neglected. An atom has {M} atomic mass units, where one atomic mass unit is {u} kg, "
              "and the charge of the electron is {qe} C, so that one electronvolt is that charge times one volt. The p level decays only to the ground level, with a probability per unit time of {A} per second, so that the number of atoms still in the p level falls as the exponential of "
              "minus that probability times the time. When today's session begins the viewing slit of a spectrometer stands {d} cm from the foil, measured along the beam.",
              "What fraction of the atoms is still in the p level when they reach the slit, counting the slit as it stands when the atoms arrive?",
              "fraction of the atoms still in the p level at the slit", "1",
              "A separate beam B in another apparatus has a fraction {v} of its atoms in its upper level at its slit, but it is unrelated to these atoms.",
              "A reference beam B has a fraction {v} of its atoms in its upper level at its slit.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the decay.", "W", equivalent="1", formats={"M": ".6g", "u": ".5g", "qe": ".10g", "A": ".4g"}),
        ("d", 1.3), _solve_survival, 6,
        "the decay equation for the population of the 2p level integrated numerically over the flight time, the speed coming from the kinetic energy e U, instead of the closed exponential",
        solver_rel_tol=1e-9,
        instances=({"U": 100.0, "d": 1.0, "M": 1.00783, "u": 1.6605e-27, "qe": 1.602176634e-19, "A": 6.265e8}, {"U": 80.0, "d": 0.8, "M": 1.00783, "u": 1.6605e-27, "qe": 1.602176634e-19, "A": 6.265e8},
                   {"U": 120.0, "d": 1.2, "M": 1.00783, "u": 1.6605e-27, "qe": 1.602176634e-19, "A": 6.265e8}, {"U": 150.0, "d": 1.5, "M": 1.0078, "u": 1.66e-27, "qe": 1.602176634e-19, "A": 6.27e8}))


def s555_hd_rotational_ratio() -> Structure:
    return Structure(
        "S555", "Ratio of the numbers of hydrogen deuteride molecules in the J = 2 and J = 1 rotational levels of a warm dilute gas", "quantum mechanics",
        "rigid_rotor_diatomic_level_populations_degeneracy_times_boltzmann_factor_j_two_over_j_one_gas_warmed",
        (_in("T", "temperature", "K", "temperature of the gas when today's session begins", 300.0, (250.0, 450.0)),
         _in("MD", "ratio", "1", "mass of the deuterium atom as a number of atomic mass units, a stated constant", 2.0141, (2.01, 2.02), provenance="assumed"),
         _in("MH", "ratio", "1", "mass of the hydrogen atom as a number of atomic mass units, a stated constant", 1.00783, (1.0078, 1.0079), provenance="assumed"),
         _in("r", "length", "pm", "distance between the two nuclei of the molecule", 74.14, (74.0, 74.3), provenance="assumed"),
         _in("u", "mass", "kg", "mass of one atomic mass unit, a stated constant", 1.6605e-27, (1.66e-27, 1.661e-27), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("kB", "heat_capacity", "J/K", "Boltzmann's constant, a stated constant", 1.380649e-23, (1.38e-23, 1.39e-23), provenance="assumed"),
         _co("mu", "mass", "kg", "reduced mass of the molecule", "MD*MH*u/(MD + MH)"),
         _co("I", "moment_of_inertia", "kg*m^2", "moment of inertia of the molecule about an axis through its centre of mass perpendicular to the bond", "mu*r**2"),
         _co("eps", "energy", "meV", "the energy hbar squared over twice the moment of inertia, the unit of the rotational level energies", "hbar**2/(2*I)"),
         _co("R", "ratio", "1", "number of molecules in the J = 2 level over the number in the J = 1 level", "5/3*exp(-4*eps/(kB*T))")),
        "R",
        (Assumption("A-rotor", "Each molecule is a rigid rotor, two point masses a fixed distance r apart, in its lowest electronic and vibrational level; the rotational level J has the energy eps J (J + 1) with eps = hbar^2/(2 I) and 2 J + 1 states of that energy, and the nuclear spins give every rotational level the same "
                               "extra degeneracy because the two nuclei are different.", "modelling", ("MD", "MH", "r", "hbar", "u")),
         Assumption("A-boltzmann", "The dilute gas is in thermal equilibrium at the temperature T, so that the number of molecules in a level is proportional to its number of states times exp(-E/(kB T)); the ratio of the J = 2 level to the J = 1 level is 5/3 exp(-4 eps/(kB T)); the gas is held at its temperature by the thermostat of its cell, so warming the gas by a further amount means raising the thermostat, which adds it to T while the "
                                  "gas comes to equilibrium at the new temperature.", "boundary_condition", ("T", "kB"))),
        _spec("A dilute gas of hydrogen deuteride molecules, each made of one atom of deuterium of {MD} atomic mass units and one atom of hydrogen of {MH} atomic mass units, where one atomic mass unit is {u} kg, is in thermal equilibrium. Every molecule is in its lowest electronic and vibrational level and "
              "is treated as a rigid rotor, two point masses with their nuclei {r} pm apart. The rotational level of number J has the energy ε times J times the sum of J and one, where ε is ħ squared over twice the moment of inertia of the molecule about an axis through its centre of mass perpendicular to the bond, "
              "and ħ is {hbar} J s; the level has a number of states equal to twice J plus one, all of that energy, and the nuclear spins give every rotational level the same extra number of states. In thermal equilibrium the number of molecules in a level is proportional to the number of its states times the "
              "exponential of minus its energy over k T, where k is {kB} J/K. When today's session begins the temperature of the gas is {T} K, and the thermostat of its cell holds the gas at whatever temperature the thermostat is set to, the gas coming to equilibrium at that temperature, until the molecules are counted.",
              "What is the ratio of the number of molecules in the level J equal to two, counting all its states, to the number in the level J equal to one, counting all its states, with the gas at the temperature at which its thermostat holds it when the molecules are counted?",
              "ratio of the number of molecules in the level J equal to two to the number in the level J equal to one", "1",
              "A separate gas B in another cell has a ratio of {v} between its two levels, but it is unrelated to these molecules.",
              "A reference gas B has a ratio of {v} between its two levels.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the populations.", "W", equivalent="1", formats={"MD": ".5g", "MH": ".6g", "r": ".4g", "u": ".5g", "hbar": ".5g", "kB": ".7g"}),
        ("T", 1.3), _solve_rotor_ratio, 7,
        "the moment of inertia from the two point masses about their centre of mass, the level energies from it, and the two populations as degeneracy times Boltzmann factor, instead of the closed form 5/3 exp(-4 eps/(k T)) with the reduced mass",
        solver_rel_tol=1e-9,
        instances=({"T": 300.0, "MD": 2.0141, "MH": 1.00783, "r": 74.14, "u": 1.6605e-27, "hbar": 1.0546e-34, "kB": 1.380649e-23},
                   {"T": 350.0, "MD": 2.0141, "MH": 1.00783, "r": 74.14, "u": 1.6605e-27, "hbar": 1.0546e-34, "kB": 1.380649e-23},
                   {"T": 280.0, "MD": 2.0141, "MH": 1.00783, "r": 74.1, "u": 1.6605e-27, "hbar": 1.0546e-34, "kB": 1.380649e-23},
                   {"T": 320.0, "MD": 2.014, "MH": 1.0078, "r": 74.14, "u": 1.66e-27, "hbar": 1.055e-34, "kB": 1.381e-23}))


def s556_neutron_precession_angle() -> Structure:
    return Structure(
        "S556", "Angle through which the spin of cold neutrons turns about the field of a solenoid that they cross", "quantum mechanics",
        "neutron_spin_larmor_precession_angle_gamma_b_times_transit_time_de_broglie_speed_solenoid_lengthened",
        (_in("lam", "length", "nm", "de Broglie wavelength of the neutrons", 0.40, (0.30, 0.60)),
         _in("B", "magnetic_field", "mT", "strength of the magnetic field in the solenoid", 0.20, (0.10, 0.30)),
         _in("L", "length", "cm", "length of the part of the beam path that lies in the field of the solenoid when today's session begins", 20.0, (12.0, 50.0)),
         _in("mn", "mass", "kg", "mass of the neutron, a stated constant", 1.675e-27, (1.67e-27, 1.68e-27), provenance="assumed"),
         _in("h", "action", "J*s", "Planck's constant, a stated constant", 6.626e-34, (6.6e-34, 6.65e-34), provenance="assumed"),
         _in("gam", "gyromagnetic_ratio", "rad/(s*T)", "magnitude of the gyromagnetic ratio of the neutron, a stated constant", 1.832e8, (1.8e8, 1.85e8), provenance="assumed"),
         _co("v", "speed", "m/s", "speed of a neutron", "h/(mn*lam)"),
         _co("t", "time", "μs", "time that a neutron spends in the field", "L/v"),
         _co("phi", "angle", "deg", "angle through which the spin direction turns about the field", "gam*B*t")),
        "phi",
        (Assumption("A-precess", "The magnetic moment of the neutron makes the direction of its spin turn about the field direction at the constant angular speed gamma B while the neutron is in the field, and at no speed outside it; the field is uniform over the cross-section of the beam and the spin is "
                                 "perpendicular to the field on entering; the neutron speed (non-relativistic) is the same throughout.", "modelling", ("B", "gam", "mn", "h", "lam")),
         Assumption("A-solenoid", "A further section of the same solenoid winding joined on at the exit end carries the same field strength and adds its length to the path in the field, so L becomes L + q.", "boundary_condition", ("L", "B"))),
        _spec("A beam of cold neutrons of de Broglie wavelength {lam} nm passes along the axis of a long solenoid. The neutrons are non-relativistic, with a speed equal to Planck's constant, {h} J s, divided by the product of the mass of a neutron, {mn} kg, and the wavelength. "
              "Inside the solenoid the magnetic field is uniform across the beam and has a strength of {B} mT; there is none outside it. The spin of every neutron is perpendicular to the field when it enters. While a neutron is in the field the direction of its spin turns about the direction of the field "
              "at the angular speed γ B, where γ is {gam} rad/(s T), and it does not turn outside the field. When today's session begins the part of the path of the neutrons that lies in the field is {L} cm long.",
              "Through what total angle has the direction of the spin turned about the field when a neutron leaves the field, counting the length of the path in the field as it stands when the neutrons pass through?",
              "total angle through which the direction of the spin has turned about the field", "deg",
              "A separate beam B in another instrument has a spin that turns through {v} {u}, but it is unrelated to these neutrons.",
              "A reference beam B has a spin that turns through {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the precession.", "W", equivalent="rad", formats={"lam": ".3g", "B": ".3g", "mn": ".4g", "h": ".4g", "gam": ".4g"}),
        ("L", 1.3), _solve_neutron_angle, 6,
        "the angle of the spin about the field integrated along the flight, d(phi)/dx = gamma B/v with v from the momentum h/lambda, instead of the product gamma B (L/v)",
        solver_rel_tol=1e-9,
        instances=({"lam": 0.40, "B": 0.20, "L": 20.0, "mn": 1.675e-27, "h": 6.626e-34, "gam": 1.832e8}, {"lam": 0.50, "B": 0.15, "L": 25.0, "mn": 1.675e-27, "h": 6.626e-34, "gam": 1.832e8},
                   {"lam": 0.35, "B": 0.25, "L": 15.0, "mn": 1.675e-27, "h": 6.626e-34, "gam": 1.832e8}, {"lam": 0.45, "B": 0.18, "L": 30.0, "mn": 1.67e-27, "h": 6.63e-34, "gam": 1.83e8}))


def s557_half_wave_plate_torque() -> Structure:
    return Structure(
        "S557", "Torque of a beam of circularly polarised light on a half-wave plate that reverses its helicity", "quantum mechanics",
        "photon_spin_angular_momentum_two_hbar_per_photon_helicity_reversal_torque_two_p_over_omega_laser_power_raised",
        (_in("P", "power", "W", "power of the light beam when today's session begins", 80.0, (50.0, 400.0)),
         _in("lam", "length", "nm", "wavelength of the light in vacuum", 1064.0, (1000.0, 1600.0)),
         _in("c", "speed", "m/s", "speed of light in vacuum, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _co("w", "angular_frequency", "rad/s", "angular frequency of the light", "2*pi*c/lam"),
         _co("tq", "torque", "fN*m", "torque on the plate about the axis of the beam", "2*P/w")),
        "tq",
        (Assumption("A-photon", "The light is monochromatic and circularly polarised, a photon having the energy hbar omega and an angular momentum of magnitude hbar along its direction of travel, the sign depending on the helicity; the beam passes the plate at normal incidence, steadily, with no light "
                                "absorbed or reflected, and the plate reverses the helicity, so that each photon gives 2 hbar of angular momentum to the plate; the torque is the rate at which the plate receives angular momentum.", "modelling", ("P", "lam", "c")),
         Assumption("A-power", "Turning up the laser adds the power to the power of the beam, with the wavelength and the beam keeping their values, so P becomes P + q.", "boundary_condition", ("P",))),
        _spec("A steady beam of circularly polarised light of wavelength {lam} nm in vacuum passes at normal incidence through a half-wave plate that reverses its helicity, the sense of its circular polarisation. The plate absorbs none of the light and reflects none. Each photon of the beam has an "
              "energy ħ ω, where ω is the angular frequency, equal to two pi times the speed of light divided by the wavelength, and the speed of light is {c} m/s; each photon carries an angular momentum of magnitude ħ along its direction of travel, positive for one helicity and negative for the other. "
              "Angular momentum is conserved, and the plate is held by a mount in which the torque on it is the rate at which it receives angular momentum. When today's session begins the power of the beam is {P} W.",
              "What is the magnitude of the torque on the plate about the axis of the beam, counting the power as it stands when the light passes through the plate?",
              "torque on the plate about the axis of the beam", "fN*m",
              "A separate plate B in another beam has a torque of {v} {u}, but it is unrelated to this plate.",
              "A reference plate B has a torque of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the torque.", "W", equivalent="pN*m", formats={"P": ".3g", "lam": ".5g", "c": ".4g"}),
        ("P", 1.3), _solve_plate_torque, 3,
        "the rate of photons P/(hbar omega) times the 2 hbar that each gives to the plate, hbar being taken as an arbitrary value because it cancels, instead of the closed form 2 P/omega",
        solver_rel_tol=1e-9,
        instances=({"P": 80.0, "lam": 1064.0, "c": 2.998e8}, {"P": 60.0, "lam": 1070.0, "c": 2.998e8}, {"P": 100.0, "lam": 1030.0, "c": 2.998e8}, {"P": 120.0, "lam": 1550.0, "c": 2.99e8}))


def s558_second_magnet_rate() -> Structure:
    return Structure(
        "S558", "Rate at which spin-one-half atoms leave a second Stern-Gerlach magnet in its upper beam after one beam of the first magnet is passed on", "quantum mechanics",
        "two_stern_gerlach_magnets_spin_half_cos_squared_half_angle_between_axes_second_magnet_turned_further",
        (_in("N0", "rate", "Hz", "number of atoms per second that enter the first magnet", 3200.0, (2000.0, 5000.0)),
         _in("th", "angle", "deg", "angle between the field axes of the two magnets when today's session begins", 40.0, (20.0, 60.0)),
         _co("N1", "rate", "Hz", "number of atoms per second that the diaphragm passes to the second magnet", "N0/2"),
         _co("N", "rate", "Hz", "number of atoms per second that leave the second magnet in its upper beam", "N1*cos(th/2)**2")),
        "N",
        (Assumption("A-halves", "The atoms are spin-one-half with no orbital angular momentum and the entering beam is unpolarised, so that the first magnet splits it into two beams of equal intensity, with the spin component +hbar/2 and -hbar/2 along its axis; the diaphragm passes all of the +hbar/2 beam and "
                                "none of the other; no atoms are lost on the way.", "modelling", ("N0",)),
         Assumption("A-angle", "The second magnet has its field axis perpendicular to the beam like the first, turned about the beam by the angle th from it; an atom in the state +hbar/2 along the first axis is found with +hbar/2 along the second axis with probability cos^2(th/2); turning the second magnet "
                               "further, in the same sense, adds the angle to th, which stays below 180 degrees.", "boundary_condition", ("th",))),
        _spec("A beam of spin-one-half atoms with no orbital angular momentum enters a first Stern-Gerlach magnet at {N0} atoms per second; the beam is unpolarised. The magnet splits it into two beams of equal intensity, the atoms of one having the spin component plus half of ħ along the field axis of the magnet and "
              "those of the other minus half of ħ. A diaphragm passes the whole of the plus-half beam to a second Stern-Gerlach magnet and stops the other; no atoms are lost on the way. The field axis of the second magnet, like that of the first, is perpendicular to the beam; when today's session begins it is turned about the beam "
              "by {th} degrees from the axis of the first. The second magnet splits the beam according to the spin component along its own axis. An atom that has the spin component plus half of ħ along the axis of the first magnet is found, in the second magnet, with the spin component plus half of ħ along the axis of the second "
              "magnet with a probability equal to the square of the cosine of half the angle between the axes.",
              "At what rate do atoms leave the second magnet with the spin component plus half of ħ along its axis, counting the second magnet as it stands when the atoms pass through?",
              "rate at which atoms leave the second magnet with the spin component plus half of ħ along its axis", "Hz",
              "A separate source B in another apparatus delivers {v} {u}, but it is unrelated to these atoms.",
              "A reference source B delivers {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the splitting.", "W", equivalent="kHz", formats={"N0": ".5g", "th": ".3g"}),
        ("th", 1.3), _solve_second_magnet, 2,
        "the unpolarised beam halved by the first magnet, and the fraction found in the upper beam of the second magnet from the eigenvector of the spin matrix along the turned axis, instead of cos^2(theta/2)",
        solver_rel_tol=1e-9,
        instances=({"N0": 3200.0, "th": 40.0}, {"N0": 2400.0, "th": 30.0}, {"N0": 4000.0, "th": 55.0}, {"N0": 2800.0, "th": 25.0}))


def s559_ring_flux_level() -> Structure:
    return Structure(
        "S559", "Energy of the lowest level of an electron on a small ring threaded by the flux of a coil", "quantum mechanics",
        "electron_on_thin_ring_levels_hbar_squared_m_minus_flux_over_flux_quantum_squared_lowest_level_coil_current_raised",
        (_in("I", "current", "mA", "current in the coil when today's session begins", 500.0, (300.0, 1300.0)),
         _in("kc", "field_per_current", "mT/A", "field strength that the coil produces at the ring per ampere of coil current", 80.0, (60.0, 100.0)),
         _in("r", "length", "nm", "radius of the ring", 60.0, (50.0, 70.0)),
         _in("h", "action", "J*s", "Planck's constant, a stated constant", 6.626e-34, (6.6e-34, 6.65e-34), provenance="assumed"),
         _in("qe", "charge", "C", "charge of the electron, a stated constant", 1.602176634e-19, (1.6e-19, 1.61e-19), provenance="assumed"),
         _in("hbar", "action", "J*s", "Planck's constant over two pi, a stated constant", 1.0546e-34, (1.05e-34, 1.06e-34), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.0e-31, 9.2e-31), provenance="assumed"),
         _co("B", "magnetic_field", "mT", "strength of the field at the ring", "kc*I"),
         _co("Phi", "magnetic_flux", "Wb", "magnetic flux through the ring", "B*pi*r**2"),
         _co("Phi0", "magnetic_flux", "Wb", "the flux quantum h/e", "h/qe"),
         _co("E", "energy", "neV", "energy of the lowest level of the electron on the ring", "hbar**2*(Phi/Phi0)**2/(2*me*r**2)")),
        "E",
        (Assumption("A-ring", "The electron moves along a thin circular ring of radius r as a free particle of mass me, its spin and the interaction between electrons neglected; the field of the coil is uniform over the ring and perpendicular to its plane, so that the flux through the ring is B pi r^2 and the levels, "
                              "numbered by the integer m, have the energies hbar^2 (m - Phi/Phi0)^2/(2 me r^2) with Phi0 = h/e; for every flux of this problem Phi/Phi0 lies below one half, so that the lowest level is that of m = 0.", "modelling", ("kc", "I", "r", "h", "qe", "hbar", "me")),
         Assumption("A-coil", "Raising the current of the coil by a further amount adds it to I while the coil and the ring stay where they are and the field per ampere stays the same, so I becomes I + q.", "boundary_condition", ("I", "kc"))),
        _spec("An electron moves along a thin circular ring of radius {r} nm as a free particle of mass {me} kg; its spin and its interaction with any other electron are neglected. The ring lies in the middle of a coil that produces, at the ring, a magnetic field that is uniform over the ring and perpendicular to its "
              "plane, of {kc} mT for every ampere of current in the coil. When today's session begins the current in the coil is {I} mA. The levels of the electron on the ring are numbered by an integer m, and the level m has the energy ħ² (m − Φ/Φ_q)² divided by twice the mass times the square of the radius, "
              "where Φ is the magnetic flux through the ring, equal to the field times the area of the ring, and Φ_q is the flux quantum, Planck's constant divided by the charge of the electron; here ħ is {hbar} J s, Planck's constant is {h} J s and the charge of the electron is {qe} C. "
              "The electron is in the lowest level of the ring.",
              "What is the energy of the lowest level of the electron on the ring, counting the current as it stands when the energy is measured?",
              "energy of the lowest level of the electron on the ring", "neV",
              "A separate ring B in another sample has a lowest level at {v} {u}, but it is unrelated to this electron.",
              "A reference ring B has a lowest level at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the levels.", "m", equivalent="μeV", formats={"I": ".3g", "kc": ".3g", "r": ".3g", "h": ".4g", "qe": ".10g", "hbar": ".5g", "me": ".4g"}),
        ("I", 1.3), _solve_ring_level, 7,
        "the energies hbar^2 (m - Phi/Phi0)^2/(2 m_e r^2) of all the integer quantum numbers m from -12 to 12, the lowest of them being the level of the electron, instead of the closed form for m = 0",
        solver_rel_tol=1e-9,
        instances=({"I": 500.0, "kc": 80.0, "r": 60.0, "h": 6.626e-34, "qe": 1.602176634e-19, "hbar": 1.0546e-34, "me": 9.109e-31},
                   {"I": 400.0, "kc": 70.0, "r": 55.0, "h": 6.626e-34, "qe": 1.602176634e-19, "hbar": 1.0546e-34, "me": 9.109e-31},
                   {"I": 600.0, "kc": 90.0, "r": 50.0, "h": 6.626e-34, "qe": 1.602176634e-19, "hbar": 1.0546e-34, "me": 9.109e-31},
                   {"I": 450.0, "kc": 75.0, "r": 65.0, "h": 6.63e-34, "qe": 1.602176634e-19, "hbar": 1.055e-34, "me": 9.11e-31}))


def s560_balmer_alpha_doppler_width() -> Structure:
    return Structure(
        "S560", "Doppler width of the Balmer-alpha line of atomic hydrogen in a warm discharge lamp, with the line centre from the Bohr formula for the reduced mass", "quantum mechanics",
        "hydrogen_balmer_alpha_reduced_mass_rydberg_wavelength_thermal_doppler_fwhm_gas_warmed",
        (_in("T", "temperature", "K", "temperature of the hydrogen gas in the lamp when today's session begins", 400.0, (300.0, 600.0)),
         _in("Rinf", "wave_number", "1/m", "the Rydberg constant for a nucleus of infinite mass, a stated constant", 1.09737e7, (1.09e7, 1.10e7), provenance="assumed"),
         _in("me", "mass", "kg", "mass of the electron, a stated constant", 9.109e-31, (9.0e-31, 9.2e-31), provenance="assumed"),
         _in("mp", "mass", "kg", "mass of the proton, a stated constant", 1.6726e-27, (1.67e-27, 1.68e-27), provenance="assumed"),
         _in("kB", "heat_capacity", "J/K", "Boltzmann's constant, a stated constant", 1.380649e-23, (1.38e-23, 1.39e-23), provenance="assumed"),
         _in("c", "speed", "m/s", "speed of light in vacuum, a stated constant", 2.998e8, (2.99e8, 3.0e8), provenance="assumed"),
         _co("RH", "wave_number", "1/m", "Rydberg constant of hydrogen, for the reduced mass of the electron and the proton", "Rinf/(1 + me/mp)"),
         _co("lam", "length", "nm", "wavelength of the Balmer-alpha line in vacuum for atoms at rest", "1/(RH*(1/4 - 1/9))"),
         _co("w", "speed", "km/s", "the speed that sets the Doppler width of the atoms along the line of sight", "sqrt(8*log(2)*kB*T/(mp + me))"),
         _co("dl", "length", "pm", "full width at half maximum of the Doppler-broadened line", "lam*w/c")),
        "dl",
        (Assumption("A-line", "The Balmer-alpha line is the transition from n = 3 to n = 2 of the hydrogen atom, and its wavelength in vacuum for atoms at rest follows from 1/lambda = R_H (1/4 - 1/9), with R_H = R_inf/(1 + me/mp); the fine structure is neglected.", "modelling", ("Rinf", "me", "mp")),
         Assumption("A-doppler", "The atoms of the gas have a Maxwell-Boltzmann distribution of velocities at the temperature T, the mass of an atom being mp + me with the binding energy neglected; the only broadening is the Doppler broadening, whose full width at half maximum of intensity is lambda w/c "
                                 "with w = sqrt(8 ln2 kB T/m); warming the gas by a further amount adds it to T while the gas stays in thermal equilibrium.", "boundary_condition", ("T", "kB", "c"))),
        _spec("A discharge lamp holds atomic hydrogen at a uniform temperature, and the Balmer-alpha line of the atoms, the transition from the level of principal quantum number three to that of two, is observed along the axis of the lamp. For atoms at rest its wavelength in vacuum follows from one over the wavelength "
              "equal to R times one quarter minus one ninth, where R is the Rydberg constant of infinite nuclear mass, {Rinf} per metre, divided by one plus the mass of the electron over the mass of the proton; the electron has a mass of {me} kg and the proton of {mp} kg, and the fine structure is neglected. "
              "The atoms move with a Maxwell-Boltzmann distribution of velocities at the temperature of the gas, and each atom has the mass of a proton plus an electron. The only broadening of the line is the Doppler broadening, whose full width at half maximum of the intensity is the wavelength of the line "
              "times w over the speed of light, where w is the square root of eight times the natural logarithm of two times k T over the mass of an atom, with k equal to {kB} J/K and the speed of light {c} m/s. When today's session begins the temperature of the gas is {T} K.",
              "What is the full width at half maximum of the Doppler-broadened Balmer-alpha line, counting the gas at the temperature that it has when the line is observed?",
              "full width at half maximum of the Doppler-broadened line", "pm",
              "A separate line B in another lamp has a width of {v} {u}, but it is unrelated to this hydrogen.",
              "A reference line B has a width of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the broadening.", "W", equivalent="nm", formats={"Rinf": ".6g", "me": ".4g", "mp": ".5g", "kB": ".7g", "c": ".4g"}),
        ("T", 1.3), _solve_balmer_width, 6,
        "the line centre from the Rydberg formula with the reduced mass, and the half-maximum points of the Gaussian Doppler profile of intensity found by root finding, instead of the closed form lambda sqrt(8 ln2 k T/(m c^2))",
        solver_rel_tol=1e-8,
        instances=({"T": 400.0, "Rinf": 1.09737e7, "me": 9.109e-31, "mp": 1.6726e-27, "kB": 1.380649e-23, "c": 2.998e8},
                   {"T": 350.0, "Rinf": 1.09737e7, "me": 9.109e-31, "mp": 1.6726e-27, "kB": 1.380649e-23, "c": 2.998e8},
                   {"T": 450.0, "Rinf": 1.09737e7, "me": 9.109e-31, "mp": 1.6726e-27, "kB": 1.380649e-23, "c": 2.998e8},
                   {"T": 500.0, "Rinf": 1.0974e7, "me": 9.11e-31, "mp": 1.673e-27, "kB": 1.381e-23, "c": 2.998e8}))


ALL = (s551_stern_gerlach_deflection, s552_rabi_probability, s553_hydrogen_stark_splitting, s554_hydrogen_2p_survival, s555_hd_rotational_ratio, s556_neutron_precession_angle,
       s557_half_wave_plate_torque, s558_second_magnet_rate, s559_ring_flux_level, s560_balmer_alpha_doppler_width)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S551": "intermediate", "S552": "upper-university", "S553": "introductory", "S554": "intermediate", "S555": "upper-university",
    "S556": "intermediate", "S557": "introductory", "S558": "introductory", "S559": "upper-university", "S560": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S551": _plan(
        "S551",
        "Each atom feels the force mu_B G across the beam while it is between the pole pieces, so it accelerates across the beam at a = mu_B G/m for the time L/v, and then drifts across the beam at the speed it has gained for the time D/v. Find the mass, the acceleration, then the displacement.",
        {"m": ("Mass of a silver atom, m = M u", "The number of atomic mass units times the mass of one atomic mass unit."),
         "a": ("Acceleration across the beam, a = mu_B G/m", "The force is the moment component, one Bohr magneton, times the gradient of the field strength; divide by the mass."),
         "z": ("Displacement at the plate, z = a L (L/2 + D)/v^2", "Inside the magnet the displacement is a t1^2/2 and the speed gained is a t1 with t1 = L/v; beyond it the atom drifts for t2 = D/v, adding a t1 t2; the sum is a L (L/2 + D)/v^2.")},
        "A longer drift gives the same speed across the beam more time to carry the atom sideways, so the displacement grows in proportion to L/2 + D."),
    "S552": _plan(
        "S552",
        "The excitation probability of a two-level atom driven for a time t is the Rabi formula, with the amplitude Omega^2/(Omega^2 + Delta^2) and the generalised frequency sqrt(Omega^2 + Delta^2). Find the two angular frequencies, the generalised frequency, then the probability.",
        {"Om": ("Angular Rabi frequency, Om = 2 pi fR", "The angular frequency is two pi times the frequency in hertz."),
         "Dl": ("Angular detuning, Dl = 2 pi d", "The detuning is the excess of the drive frequency over the transition frequency, turned into an angular frequency."),
         "Og": ("Generalised angular Rabi frequency, Og = sqrt(Om^2 + Dl^2)", "The population oscillates at this angular frequency."),
         "P": ("Probability in the upper level, P = (Om/Og)^2 sin^2(Og t/2)", "The Rabi formula for atoms that start in the lower level.")},
        "A larger detuning lowers the amplitude (Om/Og)^2, so the greatest probability the drive can give falls."),
    "S553": _plan(
        "S553",
        "The field between the plates is the voltage over the distance, and the outer components of the n = 2 level lie 3 e a0 F above and below the unperturbed level, so their separation is 6 e a0 F. Find the field, then the separation.",
        {"F": ("Field between the plates, F = V/d", "A uniform field is the potential difference divided by the distance between the plates."),
         "dE": ("Separation of the outermost components, dE = 6 e a0 F", "The linear Stark effect shifts them by plus and minus 3 e a0 F, so their separation is twice that.")},
        "A higher voltage raises the field and the separation in proportion."),
    "S554": _plan(
        "S554",
        "The atoms keep the energy e U that the protons gained, so their speed is sqrt(2 e U/m); the 2p level has the lifetime 1/A, and the population falls as exp(-t/tau) over the flight time d/v. Find the speed, the lifetime, then the fraction.",
        {"v": ("Speed of an atom, v = sqrt(2 e U/(M u))", "The kinetic energy (1/2) m v^2 equals e U."),
         "tau": ("Lifetime of the 2p level, tau = 1/A", "The reciprocal of the transition probability per unit time."),
         "f": ("Fraction still in the 2p level, f = exp(-d/(v tau))", "The flight time is d/v and the population falls exponentially in units of the lifetime.")},
        "A longer flight lets more of the atoms decay, so the fraction falls exponentially with the distance."),
    "S555": _plan(
        "S555",
        "The level J has the energy eps J(J + 1) and 2J + 1 states, so the ratio of the numbers in J = 2 and J = 1 is (5/3) times the Boltzmann factor of the energy difference 4 eps. Find the reduced mass, the moment of inertia, eps, then the ratio.",
        {"mu": ("Reduced mass, mu = MD MH u/(MD + MH)", "For two point masses turning about their centre of mass, the moment of inertia is the reduced mass times the square of their distance."),
         "I": ("Moment of inertia, I = mu r^2", "The two masses are a fixed distance r apart."),
         "eps": ("Rotational energy unit, eps = hbar^2/(2 I)", "The level J has the energy eps J(J + 1)."),
         "R": ("Ratio of the numbers, R = (5/3) exp(-4 eps/(kB T))", "The degeneracies are 5 and 3, and the energies 6 eps and 2 eps differ by 4 eps.")},
        "A warmer gas puts relatively more molecules into the higher level, so the ratio rises towards 5/3."),
    "S556": _plan(
        "S556",
        "The spin turns at the angular speed gamma B while the neutron is in the field, so the angle is gamma B times the time in the field, which is the length over the speed, the speed being h/(m lambda). Find the speed, the time, then the angle.",
        {"v": ("Speed of a neutron, v = h/(mn lam)", "The de Broglie relation p = h/lambda with p = m v."),
         "t": ("Time in the field, t = L/v", "The length of the field region over the speed."),
         "phi": ("Angle of turning, phi = gam B t", "The spin direction turns at the constant angular speed gamma B during that time.")},
        "A longer field region keeps each neutron in the field longer, so the spin turns through more in proportion."),
    "S557": _plan(
        "S557",
        "The plate receives 2 hbar from each photon, and the photons arrive at the rate P/(hbar omega), so the torque is 2 P/omega. Find the angular frequency, then the torque.",
        {"w": ("Angular frequency of the light, w = 2 pi c/lam", "The angular frequency is two pi times the frequency c/lambda."),
         "tq": ("Torque on the plate, tq = 2 P/w", "The rate of photons P/(hbar w) times 2 hbar, hbar cancelling.")},
        "More power sends more photons per second, so the torque rises in proportion."),
    "S558": _plan(
        "S558",
        "The first magnet halves the unpolarised beam, and the atoms in its upper beam are found in the upper beam of the second magnet with probability cos^2(theta/2). Find the rate that enters the second magnet, then the rate in its upper beam.",
        {"N1": ("Rate that enters the second magnet, N1 = N0/2", "The first magnet splits the unpolarised beam into two beams of equal intensity and the diaphragm passes one."),
         "N": ("Rate in the upper beam, N = N1 cos^2(th/2)", "The probability for the spin component +hbar/2 along the second axis is the square of the cosine of half the angle between the axes.")},
        "Turning the second magnet further lowers the probability of the upper beam, which falls to zero at 180 degrees."),
    "S559": _plan(
        "S559",
        "The flux through the ring is B pi r^2 and the flux quantum is h/e; the lowest level of the ring is that of m = 0, with the energy hbar^2 (Phi/Phi0)^2/(2 me r^2). Find the field, the flux, the flux quantum, then the energy.",
        {"B": ("Field at the ring, B = kc I", "The coil gives kc for every ampere."),
         "Phi": ("Flux through the ring, Phi = B pi r^2", "The field is uniform and perpendicular to the plane of the ring, whose area is pi r^2."),
         "Phi0": ("Flux quantum of the ring problem, Phi0 = h/e", "Planck's constant divided by the charge of the electron."),
         "E": ("Lowest level, E = hbar^2 (Phi/Phi0)^2/(2 me r^2)", "For a flux below half a flux quantum the level m = 0 is the lowest, with energy hbar^2 (0 - Phi/Phi0)^2/(2 me r^2).")},
        "A larger coil current raises the flux and the energy of the lowest level grows as the square of the current."),
    "S560": _plan(
        "S560",
        "The line centre follows from the Rydberg formula with the reduced mass, and the Doppler width is the wavelength times w/c with w = sqrt(8 ln2 k T/m). Find the Rydberg constant of hydrogen, the wavelength, the speed w, then the width.",
        {"RH": ("Rydberg constant of hydrogen, RH = Rinf/(1 + me/mp)", "The reduced mass of the electron and the proton replaces the electron mass."),
         "lam": ("Wavelength of the line, lam = 1/(RH (1/4 - 1/9))", "The transition from n = 3 to n = 2."),
         "w": ("Speed of the Doppler width, w = sqrt(8 ln2 kB T/(mp + me))", "Eight times the natural logarithm of two times k T over the mass of an atom, under a square root."),
         "dl": ("Full width at half maximum, dl = lam w/c", "The wavelength times the speed w over the speed of light.")},
        "A hotter gas has faster atoms, so the line is wider in proportion to the square root of the temperature."),
}
