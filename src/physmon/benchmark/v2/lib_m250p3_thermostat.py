"""M250 phase 3, thermostat batch: ten new DECOY-v2 structures S341 to S350 (an Otto cycle, a Stirling engine, a cryogenic neck with boil-off,
an immersion heater on ice, effusion from a vessel, entropy generated in a conducting rod, a spin-half paramagnet, the adiabatic atmosphere,
an air-cycle refrigerator, a cooler box of ice), with gold solution plans.

Written for the M250 exploration pool (plan of record v2.2). Same pattern as `lib_m250p3_fluids.py`: a typed graph of input and computed
nodes, an independently coded numeric solver (an ODE in the volume or the height, quadrature along a path or over a distribution, a
bracketing root finder on the enthalpy, a direct Boltzmann sum, a finite-difference linear system), four numeric instantiations and a relevant
edit that moves the answer. Every stated physical constant is an input node with provenance "assumed". Every answer-deciding condition
(initial state, governing model, boundary condition) is stated in the base context; the role quantities of the v2.1 specs are in
`roles_m250p3_thermostat.py`. No numeral appears in a context except as an input node (laws with fractional powers are written in words
and the powers are numbers in the graph, for a diatomic gas whose vibration is not excited).

Level: S341, S344, S350 introductory; S342, S343, S345 to S349 upper-university. Relations (computed nodes): S341 3, S342 3, S343 3, S344 4,
S345 4, S346 3, S347 3, S348 3, S349 4, S350 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _kb() -> object:
    return _in("kB", "boltzmann_constant", "J/K", "Boltzmann constant, a stated constant", 1.381e-23, (1.3e-23, 1.4e-23), provenance="assumed")


def _rgas() -> object:
    return _in("R", "molar_gas_constant", "J/(mol*K)", "molar gas constant, a stated constant", 8.314, (8.30, 8.33), provenance="assumed")


def _g9() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------


def _solve_otto_peak(t1, r, qc, cv):
    # The adiabatic compression of a diatomic ideal gas as an ODE in the logarithm of the volume, dT/d(ln V) = -(2/5) T (the first law with
    # p dV = n R T dV / V and C_v = 5 R / 2), from the volume ratio r down to 1; then the constant-volume heating by the heat per kilogram.
    sol = solve_ivp(lambda x, y: [-0.4 * y[0]], (math.log(r), 0.0), [t1], rtol=1e-12, atol=1e-12)
    return float(sol.y[0][-1] + qc / cv)


def _solve_stirling_power(n, th, tc, v1, v2, f, r):
    # The net work of the gas in one cycle as the sum of the two isothermal path integrals of p dV (the constant-volume steps do no work),
    # expansion at the hot temperature from V1 to V2 and compression at the cold temperature from V2 back to V1, then the work times the rate.
    expansion, _ = quad(lambda v: n * r * th / v, v1, v2, epsabs=0.0, epsrel=1e-13)
    compression, _ = quad(lambda v: n * r * tc / v, v2, v1, epsabs=0.0, epsrel=1e-13)
    return float((expansion + compression) * f)


def _solve_neck_boiloff(t2, t1, ro, ri, length, k0, tref, lv, hours):
    # The conduction integral of k(T) dT between the cold and the warm ends for k = k0 T / Tref (Kirchhoff transform), by quadrature, times
    # the wall area over the length; the boiled mass is the heat in the time over the latent heat.
    area = math.pi * (ro * ro - ri * ri)
    integral, _ = quad(lambda t: k0 * t / tref, t1, t2, epsabs=0.0, epsrel=1e-13)
    return float(area / length * integral * hours / lv)


def _solve_ice_heater(m, ti, p, t, tm, ci, lf, cw):
    # The enthalpy of the contents relative to the initial state as a function of the temperature (warming the ice, melting it, warming the
    # water), and the root of H(T) = P t found with a bracketing root finder.
    def enthalpy(temp):
        if temp <= tm:
            return m * ci * (temp - ti)
        return m * ci * (tm - ti) + m * lf + m * cw * (temp - tm)

    return float(brentq(lambda temp: enthalpy(temp) - p * t, ti, 2000.0, xtol=1e-12, rtol=1e-15))


def _solve_effusion_half_time(vol, d, temp, mass, kb):
    # The mean speed by quadrature over the Maxwell speed distribution, the hole area from its diameter, then the pressure from the ODE
    # dp/dt = -p A v / (4 V) (the flux of molecules n v / 4 through the hole at constant temperature) integrated until an event at half the
    # starting pressure.
    a = (mass / (2.0 * math.pi * kb * temp)) ** 1.5 * 4.0 * math.pi
    vbar, _ = quad(lambda v: v * a * v * v * math.exp(-mass * v * v / (2.0 * kb * temp)), 0.0, 40.0 * math.sqrt(kb * temp / mass),
                   epsabs=0.0, epsrel=1e-13)
    area = math.pi * d * d / 4.0
    rate = area * vbar / (4.0 * vol)

    def half(t, y):
        return y[0] - 0.5

    half.terminal = True
    sol = solve_ivp(lambda t, y: [-rate * y[0]], (0.0, 60.0 / rate), [1.0], events=half, rtol=1e-12, atol=1e-16)
    return float(sol.t_events[0][0])


def _solve_rod_entropy(d, length, th, tc, k, t):
    # The entropy produced per unit time as the integral along the rod of the local production k A (dT/dx)^2 / T^2 for the linear
    # temperature profile of steady conduction, times the time.
    area = math.pi * d * d / 4.0
    grad = (th - tc) / length
    local, _ = quad(lambda x: k * area * grad * grad / (tc + grad * x) ** 2, 0.0, length, epsabs=0.0, epsrel=1e-13)
    return float(local * t)


def _solve_spin_excess(n, de, temp, kb):
    # The two populations from the Boltzmann weights of the two levels and the partition function (a direct sum), then the excess of the
    # lower over the upper level for the amount of ions.
    weights = np.exp(-np.array([0.0, de / (kb * temp)]))
    probabilities = weights / weights.sum()
    return float(n * (probabilities[0] - probabilities[1]))


def _solve_cabin_temperature(t0, h, mmol, g, r):
    # The pressure and the temperature of a parcel of dry air lifted adiabatically through the hydrostatic atmosphere, as an ODE system in the
    # height: dp/dz = -p M g / (R T) and dT/dz = (2/7) (T / p) dp/dz, for a reference pressure at the bottom that drops out.
    def rhs(z, y):
        dp = -y[0] * mmol * g / (r * y[1])
        return [dp, (2.0 / 7.0) * y[1] / y[0] * dp]

    sol = solve_ivp(rhs, (0.0, h), [1.0e5, t0], rtol=1e-12, atol=1e-12)
    return float(sol.y[1][-1])


def _solve_air_refrigerator(mdot, cp, rp, t1, t3):
    # The two adiabatic temperatures as ODEs in the logarithm of the pressure, dT/d(ln p) = (2/7) T, from the cold-room temperature up to
    # the pressure ratio and from the warm temperature back down; then the compressor power less the turbine power from the enthalpy flows.
    up = solve_ivp(lambda x, y: [(2.0 / 7.0) * y[0]], (0.0, math.log(rp)), [t1], rtol=1e-12, atol=1e-12)
    down = solve_ivp(lambda x, y: [(2.0 / 7.0) * y[0]], (math.log(rp), 0.0), [t3], rtol=1e-12, atol=1e-12)
    return float(mdot * cp * ((up.y[0][-1] - t1) - (t3 - down.y[0][-1])))


def _solve_cooler_ice(a, d, k, to, tm, lf, hours):
    # The steady conduction through the foam as a finite-difference linear system for the temperatures of 21 points across the wall (fixed
    # at both faces), the heat flow from the gradient at the cold face over the six faces, then the heat in the time over the latent heat.
    count = 21
    h = d / (count - 1)
    matrix = np.zeros((count, count))
    rhs = np.zeros(count)
    matrix[0, 0] = matrix[-1, -1] = 1.0
    rhs[0], rhs[-1] = to, tm
    for i in range(1, count - 1):
        matrix[i, i - 1], matrix[i, i], matrix[i, i + 1] = 1.0, -2.0, 1.0
    temps = np.linalg.solve(matrix, rhs)
    flux = k * (temps[-2] - temps[-1]) / h
    return float(flux * 6.0 * a * a * hours / lf)


# --- structures ---------------------------------------------------------------------------------------


def s341_otto_peak_temperature() -> Structure:
    return Structure(
        "S341", "Highest temperature of the air in an Otto engine cycle", "thermodynamics", "otto_cycle_peak_temperature_adiabatic_compression_plus_heat",
        (_in("T1", "temperature", "K", "temperature of the air at the start of the compression", 300.0, (280.0, 330.0)),
         _in("r", "ratio", "1", "compression ratio, the volume before the compression over the volume after it", 8.0, (6.0, 12.0)),
         _in("qc", "specific_energy", "kJ/kg", "heat released for each kilogram of air at constant volume", 1100.0, (800.0, 1500.0)),
         _in("cv", "specific_heat", "J/(kg*K)", "specific heat capacity of the air at constant volume, a stated constant", 718.0, (700.0, 740.0),
             provenance="assumed"),
         _co("T2", "temperature", "K", "temperature of the air at the end of the compression", "T1*r**(2/5)"),
         _co("dT", "temperature_change", "K", "rise of the temperature of the air in the combustion", "qc/cv"),
         _co("T3", "temperature", "K", "highest temperature of the air in the cycle, at the end of the combustion", "T2 + dT")),
        "T3",
        (Assumption("A-ideal", "The air is an ideal gas of diatomic molecules whose vibrational motion is not excited, so that the adiabatic exponent is 7/5 and the specific heat capacity at constant volume has the stated constant value; the mass of the fuel is negligible.",
                    "modelling", ("T1", "cv")),
         Assumption("A-cycle", "The compression is adiabatic and reversible, and the combustion is a heating at constant volume with no heat lost to the walls.",
                    "boundary_condition", ("r", "qc"))),
        _spec("The air in the cylinder of a petrol engine, at a temperature of {T1} K, goes through an ideal Otto cycle. The air is "
              "compressed adiabatically and reversibly with a compression ratio of {r}, the volume before the "
              "compression divided by the volume after it. The burning of the fuel then releases {qc} kJ of heat for each kilogram of air at "
              "constant volume. The air is an ideal gas of diatomic molecules whose vibrational motion is not excited, its specific heat capacity "
              "at constant volume is {cv} J/(kg·K), the mass of the fuel is negligible, and no heat is lost to the walls of the cylinder.",
              "What is the highest temperature of the air in the cycle?", "highest temperature of the air in the cycle", "K",
              "A separate furnace B in another workshop runs at {v} {u}, but it is unrelated to this cylinder.",
              "A reference engine B reaches a highest air temperature of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the cycle.", "W", equivalent=None),
        ("qc", 1.2), _solve_otto_peak, 4,
        "the adiabatic compression as an ODE in the logarithm of the volume and then the constant-volume heating, instead of the power law of the temperature ratio",
        solver_rel_tol=1e-9,
        instances=({"T1": 300.0, "r": 8.0, "qc": 1100.0, "cv": 718.0},
                   {"T1": 290.0, "r": 9.5, "qc": 1000.0, "cv": 718.0},
                   {"T1": 315.0, "r": 7.0, "qc": 1250.0, "cv": 720.0},
                   {"T1": 285.0, "r": 10.0, "qc": 900.0, "cv": 715.0}))


def s342_stirling_engine_power() -> Structure:
    return Structure(
        "S342", "Mean power of a Stirling engine with an ideal regenerator", "thermodynamics", "stirling_cycle_isothermal_net_work_times_frequency",
        (_in("n", "amount", "mol", "amount of gas in the engine", 0.02, (0.01, 0.05)),
         _in("Th", "temperature", "K", "temperature of the hot end of the engine", 900.0, (700.0, 1100.0)),
         _in("Tc", "temperature", "K", "temperature of the cold end of the engine", 320.0, (290.0, 400.0)),
         _in("V1", "volume", "cm^3", "smallest volume of the gas", 250.0, (100.0, 400.0)),
         _in("V2", "volume", "cm^3", "largest volume of the gas", 500.0, (450.0, 900.0)),
         _in("f", "frequency", "Hz", "number of cycles completed in each second", 20.0, (5.0, 40.0)),
         _rgas(),
         _co("Lr", "ratio", "1", "natural logarithm of the ratio of the largest to the smallest volume", "log(V2/V1)"),
         _co("W", "energy", "J", "net work delivered to the shaft in one cycle", "n*R*(Th - Tc)*Lr"),
         _co("P", "power", "W", "mean power delivered to the output shaft", "W*f")),
        "P",
        (Assumption("A-ideal", "The gas is ideal, every step is reversible, and the two isothermal steps keep the gas at the temperature of the end of the engine where they take place.",
                    "modelling", ("n", "Th", "Tc", "R")),
         Assumption("A-regenerator", "The regenerator is ideal: it takes all the heat of the cooling at constant volume and gives all of it back in the heating at constant volume, and the constant-volume steps do no work.",
                    "boundary_condition", ("V1", "V2", "f")),
         Assumption("A-shaft", "The outer face of the piston is open to the atmosphere, whose work in a complete cycle is zero, and friction and the inertia of the moving parts are negligible, so the work of the gas in a cycle is the work delivered to the shaft.",
                    "boundary_condition", ("n",))),
        _spec("A Stirling engine takes {n} mol of an ideal gas through a cycle of four reversible steps. The gas expands isothermally at the "
              "hot-end temperature of {Th} K from a volume of {V1} cm³ to a volume of {V2} cm³, then cools at constant volume to the "
              "cold-end temperature of {Tc} K, then is compressed isothermally at the cold-end temperature back to the smaller volume, and "
              "then is heated at constant volume back to the hot-end temperature. An ideal regenerator stores all the heat that the gas gives up in the cooling at constant volume and "
              "returns all of it to the gas in the heating at constant volume. The outer face of the piston is open to the atmosphere, "
              "and friction and the mass of the moving parts are negligible. The engine completes {f} cycles in each second. Take the "
              "molar gas constant to be R = {R} J/(mol·K).",
              "What mean power does the engine deliver to its output shaft?", "mean power delivered to the output shaft", "W",
              "A separate pump B in another workshop delivers {v} {u}, but it is unrelated to this engine.",
              "A reference engine B delivers a mean shaft power of {v} {u}.",
              "A separate meter B reads {v} {u}, but it plays no part in the cycle.", "m", equivalent="kW"),
        ("Th", 1.2), _solve_stirling_power, 7,
        "the net work as the sum of the two isothermal path integrals of p dV with the work of the constant-volume steps zero, instead of the closed form n R (Th - Tc) ln(V2/V1)",
        solver_rel_tol=1e-9,
        instances=({"n": 0.02, "Th": 900.0, "Tc": 320.0, "V1": 250.0, "V2": 500.0, "f": 20.0, "R": 8.314},
                   {"n": 0.03, "Th": 800.0, "Tc": 300.0, "V1": 200.0, "V2": 600.0, "f": 15.0, "R": 8.314},
                   {"n": 0.015, "Th": 1000.0, "Tc": 350.0, "V1": 300.0, "V2": 700.0, "f": 25.0, "R": 8.31},
                   {"n": 0.04, "Th": 750.0, "Tc": 310.0, "V1": 150.0, "V2": 450.0, "f": 10.0, "R": 8.314}))


def s343_neck_boiloff_mass() -> Structure:
    return Structure(
        "S343", "Mass of liquid nitrogen that boils away through the steel neck of a flask", "thermodynamics",
        "temperature_dependent_conductivity_neck_boiloff_latent_heat",
        (_in("T2", "temperature", "K", "temperature of the warm top of the neck", 293.0, (280.0, 310.0)),
         _in("T1", "temperature", "K", "boiling point of nitrogen, the temperature of the liquid and of the cold end of the neck, a stated constant", 77.0,
             (76.0, 78.0), provenance="assumed"),
         _in("ro", "length", "cm", "outer radius of the neck tube", 1.5, (1.0, 3.0)),
         _in("ri", "length", "cm", "inner radius of the neck tube", 1.4, (0.8, 2.9)),
         _in("L", "length", "cm", "length of the neck tube", 25.0, (15.0, 50.0)),
         _in("k0", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the steel at the reference temperature, a stated constant", 15.0,
             (12.0, 18.0), provenance="assumed"),
         _in("T0", "temperature", "K", "reference temperature of the conductivity of the steel, a stated constant", 300.0, (290.0, 310.0),
             provenance="assumed"),
         _in("Lv", "specific_latent_heat", "kJ/kg", "latent heat of vaporisation of nitrogen, a stated constant", 199.0, (190.0, 205.0),
             provenance="assumed"),
         _in("t", "time", "h", "time over which the liquid boils", 24.0, (6.0, 72.0)),
         _co("A", "area", "mm^2", "cross-sectional area of the steel of the neck tube", "pi*(ro**2 - ri**2)"),
         _co("Q", "power", "W", "rate at which heat flows down the neck to the liquid", "A*k0*(T2**2 - T1**2)/(2*T0*L)"),
         _co("m", "mass", "g", "mass of nitrogen that boils away in the time", "Q*t/Lv")),
        "m",
        (Assumption("A-conduction", "The heat flow down the tube is steady and along the tube only, and the conductivity of the steel is proportional to the absolute temperature, so that the temperature profile is not linear.",
                    "modelling", ("k0", "T0")),
         Assumption("A-boiloff", "All the heat that reaches the liquid through the steel boils it at its boiling point, no heat reaches the liquid in any other way, and the escaping vapour takes no heat from the tube.",
                    "boundary_condition", ("T1", "T2", "Lv", "t"))),
        _spec("A storage flask of liquid nitrogen has a neck made of a thin-walled stainless-steel tube. The tube runs from the warm top of "
              "the flask, at a temperature of {T2} K, down to the surface of the liquid, which is at its boiling point of {T1} K. The tube "
              "has an outer radius of {ro} cm, an inner radius of {ri} cm and a length of {L} cm. The top end of the whole tube, including any piece joined on to it, is kept at the temperature of the warm top, and its lower end is at the temperature of the liquid. The thermal conductivity of the steel is "
              "{k0} W/(m·K) at {T0} K and is proportional to the absolute temperature. The heat flow down the tube is steady and along "
              "the tube only. All the heat that reaches the liquid through the steel boils it, no heat reaches the liquid in any other way, "
              "and the escaping vapour takes no heat from the tube. The latent heat of vaporisation of nitrogen is {Lv} kJ/kg.",
              "What mass of nitrogen boils away in {t} h?", "mass of nitrogen that boils away", "g",
              "A separate tank B in another plant loses {v} {u} of nitrogen, but it is unrelated to this flask.",
              "A reference flask B loses {v} {u} of nitrogen.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the boiling.", "W", equivalent="kg"),
        ("L", 1.3), _solve_neck_boiloff, 9,
        "the conduction integral of k(T) dT between the two ends by quadrature with k proportional to T, times the area over the length and the time, over the latent heat",
        solver_rel_tol=1e-9,
        instances=({"T2": 293.0, "T1": 77.0, "ro": 1.5, "ri": 1.4, "L": 25.0, "k0": 15.0, "T0": 300.0, "Lv": 199.0, "t": 24.0},
                   {"T2": 288.0, "T1": 77.0, "ro": 2.0, "ri": 1.9, "L": 30.0, "k0": 14.0, "T0": 300.0, "Lv": 199.0, "t": 12.0},
                   {"T2": 300.0, "T1": 77.0, "ro": 1.2, "ri": 1.1, "L": 20.0, "k0": 16.0, "T0": 300.0, "Lv": 200.0, "t": 48.0},
                   {"T2": 295.0, "T1": 77.0, "ro": 2.5, "ri": 2.4, "L": 40.0, "k0": 15.0, "T0": 300.0, "Lv": 199.0, "t": 36.0}))


def s344_ice_heater_final_temperature() -> Structure:
    return Structure(
        "S344", "Temperature reached by a block of cold ice that is heated until it has melted and warmed", "thermodynamics",
        "immersion_heater_on_ice_warming_melting_warming_final_temperature",
        (_in("m", "mass", "kg", "mass of the ice", 0.3, (0.25, 0.35)),
         _in("Ti", "temperature", "K", "temperature of the ice before the heating", 258.0, (250.0, 265.0)),
         _in("P", "power", "W", "power of the heater, all of which goes into the contents", 300.0, (300.0, 500.0)),
         _in("t", "time", "min", "time for which the heater is on", 10.0, (10.0, 16.0)),
         _in("Tm", "temperature", "K", "melting point of ice, a stated constant", 273.0, (272.0, 274.0), provenance="assumed"),
         _in("ci", "specific_heat", "J/(kg*K)", "specific heat capacity of ice, a stated constant", 2100.0, (2000.0, 2200.0), provenance="assumed"),
         _in("Lf", "specific_latent_heat", "kJ/kg", "latent heat of fusion of ice, a stated constant", 334.0, (330.0, 336.0), provenance="assumed"),
         _in("cw", "specific_heat", "J/(kg*K)", "specific heat capacity of liquid water, a stated constant", 4186.0, (4100.0, 4250.0),
             provenance="assumed"),
         _co("Qi", "energy", "kJ", "heat that brings the ice to its melting point", "m*ci*(Tm - Ti)"),
         _co("Qm", "energy", "kJ", "heat that melts all the ice", "m*Lf"),
         _co("Qw", "energy", "kJ", "heat left for warming the meltwater", "P*t - Qi - Qm"),
         _co("Tf", "temperature", "K", "temperature of the water when the heater is switched off", "Tm + Qw/(m*cw)")),
        "Tf",
        (Assumption("A-heat", "All the heat of the heater goes into the ice and the water, the beaker and the heater have negligible heat capacity, no heat is lost to the surroundings, and the contents are stirred so that they are at one temperature.",
                    "boundary_condition", ("P", "t")),
         Assumption("A-phases", "The heat capacities and the latent heat are constants; all the ice melts, and the water neither boils nor evaporates.",
                    "modelling", ("ci", "cw", "Lf", "Tm"))),
        _spec("An insulated beaker holds a block of ice of mass {m} kg at a temperature of {Ti} K. An immersion heater of power {P} W "
              "is switched on for {t} min. All the heat of the heater goes into the contents, the beaker and the heater have negligible "
              "heat capacity, no heat is lost to the surroundings, and the contents are stirred so that they are at one temperature. The "
              "ice melts at {Tm} K, and its specific heat capacity is {ci} J/(kg·K) and its latent heat of fusion is {Lf} kJ/kg. The "
              "specific heat capacity of liquid water is {cw} J/(kg·K). All the ice melts, and the water neither boils nor evaporates.",
              "What is the temperature of the water when the heater is switched off?", "temperature of the water when the heater is switched off",
              "K",
              "A separate kettle B in another kitchen reaches {v} {u}, but it is unrelated to this beaker.",
              "A reference beaker B reaches {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the heating.", "W", equivalent=None),
        ("P", 1.2), _solve_ice_heater, 8,
        "the enthalpy of the contents as a piecewise function of the temperature through warming, melting and warming again, and the root of the equation of the enthalpy to the heat supplied found with a bracketing root finder",
        solver_rel_tol=1e-9,
        instances=({"m": 0.3, "Ti": 258.0, "P": 300.0, "t": 10.0, "Tm": 273.0, "ci": 2100.0, "Lf": 334.0, "cw": 4186.0},
                   {"m": 0.28, "Ti": 254.0, "P": 320.0, "t": 10.0, "Tm": 273.0, "ci": 2100.0, "Lf": 334.0, "cw": 4186.0},
                   {"m": 0.33, "Ti": 262.0, "P": 360.0, "t": 10.0, "Tm": 273.0, "ci": 2050.0, "Lf": 334.0, "cw": 4180.0},
                   {"m": 0.35, "Ti": 250.0, "P": 340.0, "t": 10.0, "Tm": 273.0, "ci": 2100.0, "Lf": 335.0, "cw": 4186.0}))


def s345_effusion_half_time() -> Structure:
    return Structure(
        "S345", "Time for the pressure in a vessel to halve through a small hole into a vacuum", "statistical_physics",
        "effusion_through_small_hole_half_pressure_time_maxwell_mean_speed",
        (_in("V", "volume", "L", "volume of the vessel", 2.0, (0.5, 5.0)),
         _in("d", "length", "mm", "diameter of the hole", 0.2, (0.1, 0.5)),
         _in("T", "temperature", "K", "temperature of the gas", 300.0, (250.0, 400.0)),
         _in("m", "mass", "u", "mass of a molecule of the gas", 28.0, (4.0, 44.0)),
         _kb(),
         _co("a", "area", "mm^2", "area of the hole", "pi*d**2/4"),
         _co("vb", "speed", "m/s", "mean speed of the molecules", "sqrt(8*kB*T/(pi*m))"),
         _co("tau", "time", "min", "time constant of the escape, four times the volume over the area times the mean speed", "4*V/(a*vb)"),
         _co("th", "time", "min", "time for the pressure to fall to half its starting value", "tau*log(2)")),
        "th",
        (Assumption("A-effusion", "The molecules escape by effusion: each molecule that reaches the hole leaves without colliding with another molecule on the way and none returns from the vacuum, so the rate of escape is the flux n v/4 of the molecules times the area of the hole.",
                    "modelling", ("d", "m")),
         Assumption("A-gas", "The gas is dilute and ideal, stays at the stated constant temperature and in thermal equilibrium with a Maxwell distribution of speeds as it leaks out, and the vessel is rigid.",
                    "boundary_condition", ("V", "T", "kB"))),
        _spec("A rigid vessel of volume {V} L holds a dilute ideal gas of molecules of mass {m} u at a temperature of {T} K. The temperature of "
              "the gas stays constant while it leaks out. A small circular hole of diameter {d} mm is then opened in the wall of the vessel into a "
              "vacuum. The gas leaks out by effusion: a molecule that reaches the hole leaves the vessel without colliding with another "
              "molecule on the way, and none returns from the vacuum. The gas stays in thermal equilibrium, and its molecules have a "
              "Maxwell distribution of speeds. Take the Boltzmann constant to be kB = {kB} J/K.",
              "How long does it take for the pressure of the gas in the vessel to fall to half of its starting value?",
              "time for the pressure to fall to half its starting value", "min",
              "A separate tank B in another plant empties in {v} {u}, but it is unrelated to this vessel.",
              "A reference vessel B halves its pressure in {v} {u}.",
              "A separate meter B reads {v} {u}, but it plays no part in the leak.", "W", equivalent="s", formats={"kB": ".4g"}),
        ("T", 1.2), _solve_effusion_half_time, 5,
        "the mean speed by quadrature over the Maxwell speed distribution and the pressure from the ODE of the effusive flux integrated until an event at half the starting pressure, instead of the closed form of the mean speed and the logarithm",
        solver_rel_tol=1e-8,
        instances=({"V": 2.0, "d": 0.2, "T": 300.0, "m": 28.0, "kB": 1.381e-23},
                   {"V": 1.0, "d": 0.15, "T": 320.0, "m": 32.0, "kB": 1.381e-23},
                   {"V": 3.5, "d": 0.3, "T": 280.0, "m": 4.0, "kB": 1.381e-23},
                   {"V": 0.8, "d": 0.12, "T": 350.0, "m": 44.0, "kB": 1.381e-23}))


def s346_rod_entropy_generated() -> Structure:
    return Structure(
        "S346", "Entropy generated by steady conduction along a copper rod between two reservoirs", "thermodynamics",
        "steady_rod_conduction_entropy_generation_between_reservoirs",
        (_in("d", "length", "mm", "diameter of the rod", 10.0, (5.0, 20.0)),
         _in("L", "length", "cm", "length of the rod", 60.0, (30.0, 120.0)),
         _in("Th", "temperature", "K", "temperature of the hot reservoir", 400.0, (350.0, 500.0)),
         _in("Tc", "temperature", "K", "temperature of the cold reservoir", 300.0, (280.0, 340.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the copper", 385.0, (370.0, 400.0)),
         _in("t", "time", "min", "time of the steady conduction", 10.0, (2.0, 60.0)),
         _co("A", "area", "mm^2", "cross-sectional area of the rod", "pi*d**2/4"),
         _co("Pc", "power", "W", "rate at which heat flows along the rod", "k*A*(Th - Tc)/L"),
         _co("dS", "entropy", "J/K", "entropy generated in the reservoirs and the rod in the time", "Pc*t*(1/Tc - 1/Th)")),
        "dS",
        (Assumption("A-steady", "The conduction is steady, so that the temperature at every point of the rod and the state of the rod do not change with time, and the heat flows along the rod only.",
                    "modelling", ("Th", "Tc")),
         Assumption("A-reservoirs", "Each reservoir is so large that its temperature does not change, and the conductivity of the copper does not depend on the temperature.",
                    "boundary_condition", ("k", "t"))),
        _spec("A straight copper rod of diameter {d} mm and length {L} cm joins a large heat reservoir at a temperature of {Th} K to a "
              "second large reservoir at a temperature of {Tc} K. The sides of the rod are insulated, so heat flows along the rod only. The "
              "thermal conductivity of the copper is {k} W/(m·K) and does not depend on the temperature. The heat flow is steady, so "
              "that the temperature at every point of the rod does not change with time, and the temperatures of the reservoirs do not "
              "change either. The conduction goes on for {t} min.",
              "How much entropy is generated in the reservoirs and the rod in this time?", "entropy generated in the reservoirs and the rod", "J/K",
              "A separate gas B in another laboratory gains {v} {u} of entropy, but it is unrelated to this rod.",
              "A reference rod B generates {v} {u} of entropy.",
              "A separate meter B reads {v} {u}, but it plays no part in the conduction.", "W", equivalent=None),
        ("L", 1.3), _solve_rod_entropy, 6,
        "the entropy production as the integral along the rod of the local rate k A (dT/dx)^2 / T^2 for the linear temperature profile, times the time, instead of the heat flow times the difference of the inverse temperatures",
        solver_rel_tol=1e-9,
        instances=({"d": 10.0, "L": 60.0, "Th": 400.0, "Tc": 300.0, "k": 385.0, "t": 10.0},
                   {"d": 8.0, "L": 40.0, "Th": 380.0, "Tc": 290.0, "k": 390.0, "t": 5.0},
                   {"d": 15.0, "L": 90.0, "Th": 450.0, "Tc": 310.0, "k": 380.0, "t": 20.0},
                   {"d": 12.0, "L": 50.0, "Th": 360.0, "Tc": 285.0, "k": 385.0, "t": 30.0}))


def s347_spin_half_paramagnet_excess() -> Structure:
    return Structure(
        "S347", "Excess of ions with their spin along the field in a spin-one-half paramagnet", "statistical_physics",
        "boltzmann_two_level_polarisation_tanh_paramagnet",
        (_in("n", "amount", "mol", "amount of ions in the crystal", 0.5, (0.1, 2.0)),
         _in("dE", "energy", "eV", "energy by which a spin against the field lies above a spin along it", 0.000116, (0.00005, 0.0005)),
         _in("T", "temperature", "K", "temperature of the crystal", 4.0, (2.0, 20.0)),
         _kb(),
         _co("x", "ratio", "1", "energy difference of the two levels in units of kB T", "dE/(kB*T)"),
         _co("pol", "ratio", "1", "polarisation, the fractional excess of the ions with their spin along the field", "tanh(x/2)"),
         _co("dn", "amount", "mol", "excess of the amount of ions with their spin along the field over those with it against the field", "n*pol")),
        "dn",
        (Assumption("A-levels", "Each ion has spin one half and only the two levels of its spin in the field are populated; the ions do not interact with one another and are distinguishable by their sites, so each is described by the two-level partition function.",
                    "modelling", ("dE", "n")),
         Assumption("A-equilibrium", "The crystal is in thermal equilibrium at the stated temperature, and the populations follow the Boltzmann distribution.",
                    "boundary_condition", ("T", "kB"))),
        _spec("A paramagnetic crystal in a uniform magnetic field contains {n} mol of ions, each with spin one half. The energy of an ion "
              "with its spin against the field is {dE} eV above the energy of an ion with its spin along the field, and no other level of "
              "an ion is populated. The ions do not interact with one another, and the crystal is in thermal equilibrium at a temperature "
              "of {T} K. Take the Boltzmann constant to be kB = {kB} J/K.",
              "By what amount do the ions with their spin along the field exceed the ions with their spin against the field?",
              "excess of the amount of ions with their spin along the field", "mol",
              "A separate sample B in another cryostat holds {v} {u} of ions, but it is unrelated to this crystal.",
              "A reference crystal B has an excess of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the polarisation.", "W", equivalent=None,
              formats={"kB": ".4g", "dE": ".3g"}),
        ("T", 0.8), _solve_spin_excess, 4,
        "the two populations from the Boltzmann weights divided by the two-level partition function, a direct sum, instead of the hyperbolic tangent of half the energy ratio",
        solver_rel_tol=1e-9,
        instances=({"n": 0.5, "dE": 0.000116, "T": 4.0, "kB": 1.381e-23},
                   {"n": 1.0, "dE": 0.00023, "T": 10.0, "kB": 1.381e-23},
                   {"n": 0.2, "dE": 0.00009, "T": 3.0, "kB": 1.381e-23},
                   {"n": 0.8, "dE": 0.00035, "T": 15.0, "kB": 1.381e-23}))


def s348_cable_car_air_temperature() -> Structure:
    return Structure(
        "S348", "Temperature of the air at a cable-car cabin high above the valley station", "thermodynamics",
        "dry_adiabatic_atmosphere_temperature_at_height_diatomic_gas",
        (_in("T0", "temperature", "K", "temperature of the air at the valley station", 288.0, (270.0, 320.0)),
         _in("h", "length", "m", "height of the cabin above the valley station", 1500.0, (500.0, 2000.0)),
         _in("M", "molar_mass", "g/mol", "molar mass of air, a stated constant", 28.97, (28.0, 30.0), provenance="assumed"),
         _g9(),
         _rgas(),
         _co("cp", "specific_heat", "J/(kg*K)", "specific heat capacity of the air at constant pressure", "7*R/(2*M)"),
         _co("dT", "temperature_change", "K", "fall of the temperature of the air from the valley station to the cabin", "g*h/cp"),
         _co("T", "temperature", "K", "temperature of the air at the cabin", "T0 - dT")),
        "T",
        (A_G,
         Assumption("A-adiabatic", "The air is an ideal gas of diatomic molecules whose vibrational motion is not excited, and the atmosphere is in hydrostatic equilibrium and so well mixed that its temperature follows that of a parcel of air that rises adiabatically and reversibly.",
                    "modelling", ("T0", "M", "R")),
         Assumption("A-dry", "The air is unsaturated all the way up to the cabin, so no water condenses and no heat is released; the vertical extent is small enough for g to be constant.",
                    "boundary_condition", ("h",))),
        _spec("A cable-car cabin carries a thermometer and hangs at a height of {h} m above the valley station. The air at the valley "
              "station is at a temperature of {T0} K. The air is an ideal gas of diatomic molecules whose vibrational motion is not excited. "
              "The atmosphere is in hydrostatic equilibrium and so well mixed that its temperature follows that of a parcel of air that "
              "rises adiabatically and reversibly. The air is unsaturated all the way up to the cabin, so no water condenses. Take g = {g} m/s², "
              "the molar mass of air to be {M} g/mol and the molar gas constant to be R = {R} J/(mol·K).",
              "What is the temperature of the air at the cabin?", "temperature of the air at the cabin", "K",
              "A separate balloon B in another valley drifts at {v} {u}, but it is unrelated to this cabin.",
              "A reference cabin B shows a temperature of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the cooling.", "W", equivalent=None),
        ("T0", 1.1), _solve_cabin_temperature, 5,
        "the pressure and the temperature of a lifted parcel of air as an ODE system in the height, with the hydrostatic equation and the adiabatic relation, instead of the dry lapse rate g over the specific heat capacity",
        solver_rel_tol=1e-8,
        instances=({"T0": 288.0, "h": 1500.0, "M": 28.97, "g": 9.81, "R": 8.314},
                   {"T0": 280.0, "h": 1000.0, "M": 28.97, "g": 9.81, "R": 8.314},
                   {"T0": 295.0, "h": 1900.0, "M": 29.0, "g": 9.8, "R": 8.314},
                   {"T0": 275.0, "h": 700.0, "M": 28.96, "g": 9.81, "R": 8.31}))


def s349_air_refrigerator_power() -> Structure:
    return Structure(
        "S349", "Shaft power needed by an air-cycle refrigerator with a turbine", "thermodynamics",
        "reversed_brayton_cycle_net_shaft_power_compressor_minus_turbine",
        (_in("mdot", "mass_flow", "kg/s", "mass of air circulated in each second", 0.4, (0.1, 1.0)),
         _in("cp", "specific_heat", "J/(kg*K)", "specific heat capacity of the air at constant pressure, a stated constant", 1005.0, (990.0, 1020.0),
             provenance="assumed"),
         _in("rp", "ratio", "1", "pressure ratio of the compressor, the outlet pressure over the inlet pressure", 4.0, (2.0, 8.0)),
         _in("T1", "temperature", "K", "temperature of the air entering the compressor, the air leaving the cold room", 270.0, (255.0, 285.0)),
         _in("T3", "temperature", "K", "temperature of the air leaving the heat exchanger, the temperature of the surroundings", 300.0, (290.0, 315.0)),
         _co("x", "ratio", "1", "ratio of the temperature after an adiabatic compression to the temperature before it", "rp**(2/7)"),
         _co("Wc", "power", "kW", "power that the compressor takes", "mdot*cp*T1*(x - 1)"),
         _co("Wt", "power", "kW", "power that the turbine gives back", "mdot*cp*T3*(1 - 1/x)"),
         _co("W", "power", "kW", "net shaft power that the motor must supply", "Wc - Wt")),
        "W",
        (Assumption("A-ideal", "The air is an ideal gas of diatomic molecules whose vibrational motion is not excited, with the stated constant specific heat capacity; the compression and the expansion are adiabatic and reversible, and the heat exchangers work at constant pressure.",
                    "modelling", ("cp", "rp")),
         Assumption("A-shaft", "The compressor and the turbine are on one shaft with no losses, the flow is steady, and the changes of kinetic and potential energy of the air are neglected.",
                    "boundary_condition", ("mdot", "T1", "T3"))),
        _spec("An air-cycle refrigerator circulates {mdot} kg of air in each second in a steady flow through four steps. The air leaves the "
              "cold room at a temperature of {T1} K and is compressed adiabatically and reversibly in a compressor with a pressure ratio "
              "of {rp}. It is then cooled at constant pressure in a heat exchanger to the temperature of the surroundings, {T3} K, "
              "expanded adiabatically and reversibly in a turbine back to the starting pressure, and finally warmed at constant pressure in "
              "the cold room back to its starting temperature. The turbine and the compressor are on one shaft with no losses, and a motor supplies the rest "
              "of the power that the compressor needs. The air is an ideal gas of diatomic molecules whose vibrational motion is not excited, "
              "with a specific heat capacity at constant pressure of {cp} J/(kg·K). The changes of kinetic and potential energy of the air are "
              "neglected.",
              "What net power must the motor supply to the shaft?", "net power that the motor must supply to the shaft", "kW",
              "A separate pump B in another plant takes {v} {u}, but it is unrelated to this refrigerator.",
              "A reference refrigerator B takes a shaft power of {v} {u}.",
              "A separate meter B reads {v} {u}, but it plays no part in the cycle.", "Hz", equivalent="W"),
        ("mdot", 1.3), _solve_air_refrigerator, 5,
        "the two adiabatic temperatures as ODEs in the logarithm of the pressure, and the compressor power less the turbine power from the enthalpy flows, instead of the power law of the temperature ratio",
        solver_rel_tol=1e-9,
        instances=({"mdot": 0.4, "cp": 1005.0, "rp": 4.0, "T1": 270.0, "T3": 300.0},
                   {"mdot": 0.25, "cp": 1005.0, "rp": 3.0, "T1": 265.0, "T3": 295.0},
                   {"mdot": 0.6, "cp": 1000.0, "rp": 5.0, "T1": 280.0, "T3": 305.0},
                   {"mdot": 0.15, "cp": 1010.0, "rp": 6.0, "T1": 260.0, "T3": 310.0}))


def s350_cooler_box_ice_melted() -> Structure:
    return Structure(
        "S350", "Mass of ice that melts in a foam cooler box in a warm room", "thermodynamics",
        "foam_wall_steady_conduction_latent_heat_melted_ice_mass",
        (_in("a", "length", "cm", "outer edge of the cubic cooler box", 40.0, (30.0, 60.0)),
         _in("d", "length", "cm", "thickness of the foam walls", 3.0, (2.0, 5.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the foam", 0.035, (0.025, 0.045)),
         _in("To", "temperature", "K", "temperature of the air outside the box", 303.0, (293.0, 313.0)),
         _in("Tm", "temperature", "K", "melting point of ice, a stated constant", 273.0, (272.0, 274.0), provenance="assumed"),
         _in("Lf", "specific_latent_heat", "kJ/kg", "latent heat of fusion of ice, a stated constant", 334.0, (330.0, 336.0), provenance="assumed"),
         _in("t", "time", "h", "time for which the box is left closed", 6.0, (2.0, 12.0)),
         _co("A", "area", "m^2", "total area of the six faces of the box", "6*a**2"),
         _co("Pw", "power", "W", "rate at which heat flows through the walls", "k*A*(To - Tm)/d"),
         _co("Q", "energy", "kJ", "heat that flows in during the time", "Pw*t"),
         _co("mi", "mass", "kg", "mass of ice that melts", "Q/Lf")),
        "mi",
        (Assumption("A-wall", "The heat flow through each wall is steady and perpendicular to it, the foam is uniform, and each face is a flat wall of the area of a face of the cube because the walls are thin compared with the edge.",
                    "modelling", ("a", "d", "k")),
         Assumption("A-ice", "The inside of the walls stays at the melting point of ice for as long as ice is present, no heat enters the box except through the walls, and all of it melts ice.",
                    "boundary_condition", ("Tm", "To", "Lf", "t"))),
        _spec("A picnic cooler is a cubic box of outer edge {a} cm whose six walls are a single layer of foam of thickness {d} cm "
              "and thermal conductivity {k} W/(m·K). The box holds ice, water and drinks at the melting point of ice, {Tm} K, so the "
              "inner face of every wall stays at that temperature for as long as ice remains. The air outside is at {To} K and the outer face of every wall is at this temperature. The walls are "
              "thin compared with the edge, so each face is a flat wall with the area of a face of the cube, and the heat flow through it is "
              "steady and perpendicular to it. No heat enters the box except through the walls, and ice is still present at the end. The "
              "latent heat of fusion of ice is {Lf} kJ/kg. The box is left closed for {t} h.",
              "What total mass of ice melts during the whole time for which the box is left closed?", "mass of ice that melts", "kg",
              "A separate freezer B in another shop melts {v} {u} of ice, but it is unrelated to this box.",
              "A reference box B melts {v} {u} of ice.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the melting.", "W", equivalent="g"),
        ("t", 1.3), _solve_cooler_ice, 7,
        "the steady conduction as a finite-difference linear system for the temperatures across the wall, the heat flow from the gradient at the cold face over the six faces, then the heat over the latent heat, instead of the closed form k A dT / d",
        solver_rel_tol=1e-9,
        instances=({"a": 40.0, "d": 3.0, "k": 0.035, "To": 303.0, "Tm": 273.0, "Lf": 334.0, "t": 6.0},
                   {"a": 35.0, "d": 2.5, "k": 0.04, "To": 298.0, "Tm": 273.0, "Lf": 334.0, "t": 5.0},
                   {"a": 50.0, "d": 4.0, "k": 0.03, "To": 308.0, "Tm": 273.0, "Lf": 335.0, "t": 8.0},
                   {"a": 45.0, "d": 3.5, "k": 0.033, "To": 300.0, "Tm": 273.0, "Lf": 334.0, "t": 4.0}))


ALL = (s341_otto_peak_temperature, s342_stirling_engine_power, s343_neck_boiloff_mass, s344_ice_heater_final_temperature,
       s345_effusion_half_time, s346_rod_entropy_generated, s347_spin_half_paramagnet_excess, s348_cable_car_air_temperature,
       s349_air_refrigerator_power, s350_cooler_box_ice_melted)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S341": "introductory", "S342": "upper-university", "S343": "upper-university", "S344": "introductory", "S345": "upper-university",
    "S346": "upper-university", "S347": "upper-university", "S348": "upper-university", "S349": "upper-university", "S350": "introductory",
}

# --- gold solution plans ---------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S341": _plan(
        "S341",
        "The highest temperature is reached at the end of the combustion. Find the temperature after the adiabatic compression, the rise of "
        "temperature in the heating at constant volume, and then add them.",
        {"T2": ("Adiabatic reversible compression of an ideal gas, T V^(gamma - 1) constant with gamma = 7/5, so T2 = T1 r^(2/5)", "No heat flows in the compression, and the air is a diatomic ideal gas without vibration, so the temperature rises with the volume ratio."),
         "dT": ("First law at constant volume, the heat per kilogram is c_v dT, so dT = q_c / c_v", "The combustion is a heating at constant volume, so no work is done and all the heat raises the internal energy of the air."),
         "T3": ("Sum of the temperature after the compression and the rise in the combustion, T3 = T2 + dT", "The combustion starts from the temperature at the end of the compression, and the cycle is at its hottest at the end of the combustion.")},
        "The highest temperature is above the temperature at the end of the compression by the heating rise, and it grows in proportion to the "
        "starting temperature in the compression term; a rise of a thousand kelvin or two for a petrol engine is the right order."),
    "S342": _plan(
        "S342",
        "The constant-volume steps exchange heat with the regenerator and do no work, so the net work comes from the two isothermal steps. "
        "Find the logarithm of the volume ratio, the net work in one cycle, and then multiply by the rate of cycles.",
        {"Lr": ("Logarithm of the volume ratio, ln(V2/V1)", "The work of an isothermal step of an ideal gas is n R T times this logarithm."),
         "W": ("Work of an isothermal step of an ideal gas, n R T ln(V2/V1), expansion at Th and compression at Tc, so W = n R (Th - Tc) ln(V2/V1)", "The gas does work at the hot temperature in the expansion and has work done on it at the cold temperature in the compression; the steps at constant volume do none."),
         "P": ("Power as work per cycle times cycles per second, P = W f", "The cycle repeats f times in each second, so the mean power is the net work of one cycle times f.")},
        "The work is positive because the hot end is hotter than the cold end, it vanishes when the two temperatures are equal, and it is "
        "proportional to the amount of gas and the logarithm of the volume ratio."),
    "S343": _plan(
        "S343",
        "The heat that reaches the liquid through the neck boils it. Find the area of the steel, the heat flow down the neck with a conductivity that "
        "grows with temperature, and then the mass boiled in the time.",
        {"A": ("Area of an annulus, A = pi (ro^2 - ri^2)", "The heat flows through the steel of the wall of the tube only, which is the ring between the two radii."),
         "Q": ("Fourier's law for a conductivity proportional to temperature, Q = (A/L) integral of k0 (T/T0) dT = A k0 (T2^2 - T1^2)/(2 T0 L)", "The heat flow is steady and along the tube, and the conductivity changes along it, so the conduction integral of k dT between the two ends gives the heat flow."),
         "m": ("Latent heat, the heat Q t boils a mass m = Q t / Lv", "All the heat that reaches the liquid goes into vaporisation at the boiling point, so the mass boiled is the heat in the time over the latent heat.")},
        "The heat flow is the same as for a constant conductivity equal to the value at the mean of the two end temperatures, which is a "
        "check of the quadratic form; for a thin steel neck a boil-off of a few grams in an hour is the right order."),
    "S344": _plan(
        "S344",
        "The heat of the heater first warms the ice to its melting point, then melts all of it, and the rest warms the water. Find the three "
        "heats, with the energy supplied, and then the final temperature.",
        {"Qi": ("Heat capacity relation, Q = m c_ice (Tm - Ti)", "The ice must be brought to its melting point before it starts to melt."),
         "Qm": ("Latent heat of fusion, Q = m Lf", "The melting takes place at constant temperature and uses this heat for all the ice."),
         "Qw": ("Energy conservation, the heat supplied P t less the heat that warmed the ice and the heat that melted it", "All the heat of the heater goes into the contents, so what is left after the first two steps warms the water."),
         "Tf": ("Heat capacity relation for the water, Tf = Tm + Qw / (m c_w)", "The meltwater starts at the melting point, and the remaining heat raises its temperature without boiling.")},
        "The temperature is above the melting point because the heat exceeds the sum of the first two heats; it grows linearly with the "
        "heating time, and it stays below the boiling point as the problem states."),
    "S345": _plan(
        "S345",
        "The molecules leave with the effusive flux, so the pressure falls exponentially. Find the area of the hole, the mean speed, the time "
        "constant of the decay, and then the time to half pressure.",
        {"a": ("Area of a circle, a = pi d^2 / 4", "The hole is circular and the rate of effusion is proportional to its area."),
         "vb": ("Mean speed of the Maxwell distribution, v = sqrt(8 kB T / (pi m))", "The flux through the hole depends on the mean speed of the molecules, which follows from the Maxwell distribution at the temperature of the gas."),
         "tau": ("Effusive flux n v / 4 times the area, dN/dt = -N a v / (4 V), a time constant tau = 4 V / (a v)", "The pressure at constant temperature is proportional to the number of molecules, so it decays exponentially with this time constant."),
         "th": ("Exponential decay, p = p0 exp(-t / tau) equals p0 / 2 at t = tau ln 2", "The time for the pressure to halve is the time constant times the natural logarithm of two.")},
        "The time does not depend on the starting pressure, it grows with the volume and falls with the area of the hole, and it grows as the "
        "square root of the mass of the molecule, so a heavier gas leaks more slowly."),
    "S346": _plan(
        "S346",
        "Heat Q flows from the hot to the cold reservoir at a steady rate, and the rod itself does not change state. Find the area, the rate of "
        "heat flow, and then the entropy generated in the time from the two reservoirs.",
        {"A": ("Area of a circle, A = pi d^2 / 4", "The rod is cylindrical and the heat flows through its cross-section."),
         "Pc": ("Fourier's law, P = k A (Th - Tc) / L", "The conduction is steady and along the rod, so the heat flow is the conductivity times the area times the temperature gradient."),
         "dS": ("Entropy balance of the two reservoirs, dS = P t (1/Tc - 1/Th)", "The cold reservoir gains the entropy Q / Tc and the hot one loses Q / Th, and the rod in the steady state has no entropy change, so the total is the entropy generated.")},
        "The entropy generated is positive because the hot reservoir is hotter than the cold one; it grows with the time and vanishes when the "
        "two temperatures are equal."),
    "S347": _plan(
        "S347",
        "The two levels have Boltzmann populations. Find the energy gap in units of kB T, the polarisation, and then the excess of the amount of "
        "ions in the lower level.",
        {"x": ("Ratio of the energy gap to the thermal energy, x = dE / (kB T)", "The populations of the two levels depend on the gap in units of the thermal energy."),
         "pol": ("Boltzmann populations of two levels, the polarisation (N_down - N_up)/N = (1 - e^(-x))/(1 + e^(-x)) = tanh(x/2)", "The ion is in the lower level with the weight 1 and in the upper level with the weight e^(-x), and the partition function is the sum of the two."),
         "dn": ("Excess of the amount, dn = n times the polarisation", "The polarisation is the excess as a fraction of the whole amount of ions, so the amount of the excess is the whole amount times it.")},
        "The excess tends to zero at high temperature, where the two levels are equally populated, and to the whole amount at low temperature; "
        "for a small x it is about n x / 2."),
    "S348": _plan(
        "S348",
        "The air in a well-mixed atmosphere cools as a parcel that rises adiabatically. Find the specific heat capacity at constant pressure, the "
        "fall of the temperature over the height, and then the temperature at the cabin.",
        {"cp": ("Specific heat capacity of a diatomic ideal gas at constant pressure, c_p = 7 R / (2 M)", "The vibration is not excited, so the heat capacity at constant pressure is seven halves of R per mole, divided by the molar mass for one kilogram."),
         "dT": ("Adiabatic lapse rate, dT/dz = -g / c_p, so the fall over the height h is g h / c_p", "The rising parcel expands adiabatically in the hydrostatic atmosphere, and the work it does comes from its enthalpy."),
         "T": ("Temperature at the cabin, T = T0 - dT", "The temperature at the cabin is the temperature at the valley station less the fall over the height.")},
        "The fall is about ten kelvin for each kilometre, the dry adiabatic lapse rate, and the temperature at the cabin is below the "
        "temperature at the valley station."),
    "S349": _plan(
        "S349",
        "The shaft power is the power of the compressor less the power the turbine gives back. Find the temperature ratio of an adiabatic step, "
        "the compressor power and the turbine power, and then their difference.",
        {"x": ("Adiabatic reversible change of an ideal gas, T p^(-2/7) constant, so x = rp^(2/7)", "Both the compression and the expansion are adiabatic and reversible with the same pressure ratio, so both change the temperature by the factor x."),
         "Wc": ("Steady-flow energy balance of an adiabatic compressor, W = mdot c_p (T2 - T1) with T2 = x T1", "The air takes power equal to the rise of its enthalpy flow in the compressor."),
         "Wt": ("Steady-flow energy balance of an adiabatic turbine, W = mdot c_p (T3 - T4) with T4 = T3 / x", "The air gives power equal to the fall of its enthalpy flow in the turbine, and it enters the turbine at the temperature of the surroundings."),
         "W": ("Power on the shaft, the compressor power less the turbine power", "The turbine and the compressor are on one shaft with no losses, so the motor supplies the difference.")},
        "The net power is positive because the compressor works on the colder air of the cold room and the turbine gives back less, and it is "
        "proportional to the mass of air circulated in each second."),
    "S350": _plan(
        "S350",
        "The heat that flows through the foam melts the ice at the melting point. Find the area of the walls, the rate of heat flow, the heat in "
        "the time, and then the mass of ice that this melts.",
        {"A": ("Area of the six faces of a cube, A = 6 a^2", "Every face of the box is a foam wall with the area of a face of the cube."),
         "Pw": ("Fourier's law for a flat wall, P = k A (To - Tm) / d", "The heat flow is steady and perpendicular to the walls, with the temperature difference between the outside air and the melting point across the thickness."),
         "Q": ("Heat as power times time, Q = P t", "The flow is steady, so the heat that enters in the time is the power times the time."),
         "mi": ("Latent heat of fusion, m = Q / Lf", "All the heat that enters melts ice at constant temperature, so the mass melted is the heat over the latent heat.")},
        "The mass of ice melted grows in proportion to the time and the temperature difference and falls with the thickness of the foam; "
        "a few kilograms in a day is the right order for a picnic cooler."),
}
