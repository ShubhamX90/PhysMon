"""M500 phase 4, batch b08: ten new DECOY-v2 structures S471 to S480 in thermodynamics (the final temperature of water in a lagged calorimeter after steam is passed in, the
temperature of the heated end of a rod joined to a water-cooled block, the electrical power that holds a thin plate at a steady temperature in an evacuated chamber, the
contraction of the ice and water of a Bunsen ice calorimeter, the heat lost per metre of a lagged pipe in air, the final temperature of a calorimeter into which ice is dropped,
the heat that a pin fin with an insulated tip carries into the air, the heat that a vertical plate loses to still air by natural convection, the time for a hot ball to cool by
radiation in an evacuated chamber, and the boil-off of liquid nitrogen in a vacuum-jacketed line), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b07.py`: a typed graph of input and computed nodes, an independently coded numeric
solver (a root finder on the heat balance of the calorimeter; a finite-difference solve of steady conduction along a rod; a double quadrature of the net radiated flux over the
two faces; the enthalpy bookkeeping of ice and water; a radial integral of the conduction law with a root finder for the convective boundary; a root finder on the enthalpy of the
mixture; a shooting integration of the fin equation; the two correlations of natural convection applied by branching on the Rayleigh number; the integration of the cooling law
of a ball with an event at the final temperature; the radiosity equations of two grey cylinders), four numeric instantiations and a relevant edit that moves the answer. Every
answer-deciding condition (steady state or not, one-dimensional conduction and lagged sides, the temperature of the surroundings, which losses are neglected, emissivities, the
constant heat capacities, conductivities and heat transfer coefficients, which phases occur and that nothing boils or freezes unless the problem says so, and every constant with its
value) is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b08.py`. No numeral appears in a context except as an input node.

Thermodynamics is the topic: conduction, convection laws, radiation, calorimetry and phase change. The batch avoids the programs of S9 (a hot block in water), S17 and S53 (walls of
two layers), S52 (warm water that melts ice), S54 (scaling of the power radiated by a sphere), S225 (the temperature fall inside the lagging of a steam pipe), S226 (a radiation
shield), S228 (cooling of a plate in air), S343 (liquid nitrogen that boils away through a steel neck), S344 (ice that is heated), S346 (conduction along a rod between two
reservoirs, with its entropy), S350 (ice that melts in a cooler box) and the engines, composite walls, humidity and heat exchangers of batch b28.

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S471, S472, S473 introductory; S474, S475, S476 intermediate (three relations); S477, S478, S479, S480 upper-university.
Relations (computed nodes): S471 2, S472 2, S473 2, S474 3, S475 3, S476 3, S477 4, S478 5, S479 4, S480 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import dblquad, quad, solve_ivp
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    power, length, kelvin, mass, time = (dm.UNITS["W"].dim, dm.UNITS["m"].dim, dm.UNITS["K"].dim, dm.UNITS["kg"].dim, dm.UNITS["s"].dim)
    extra = (("nW/(m^2*K^4)", power / length ** 2 / kelvin ** 4, 1e-9),
             ("mm^2/s", length ** 2 / time, 1e-6),
             ("m*K/W", length * kelvin / power, 1.0),
             ("W/m", power / length, 1.0),
             ("g/h", mass / time, 1e-3 / 3600.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_steam_final_temperature(mw, tw, cc, ms, tb, cw, lv):
    # The heat given up by the condensing steam (latent heat, then the cooling of the condensate from the steam temperature) is set equal to the heat taken by the water and
    # the vessel, and the final temperature is found with a bracketing root finder.
    def imbalance(t):
        return ms * (lv + cw * (tb - t)) - (mw * cw + cc) * (t - tw)

    return float(brentq(imbalance, tw, tb, xtol=1e-12, rtol=1e-14) - tw)


def _solve_rod_hot_end(tc, d, p, length, k):
    # Steady one-dimensional conduction, d/dx (k A dT/dx) = 0, on 400 cells with the block end held at tc and the heater end carrying the flux p, solved as a linear system.
    area = math.pi * d ** 2 / 4.0
    n = 400
    h = length / n
    matrix = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)
    matrix[0, 0] = 1.0
    rhs[0] = tc
    for i in range(1, n):
        matrix[i, i - 1], matrix[i, i], matrix[i, i + 1] = 1.0, -2.0, 1.0
    matrix[n, n], matrix[n, n - 1] = 1.0, -1.0
    rhs[n] = p * h / (k * area)
    return float(np.linalg.solve(matrix, rhs)[-1])


def _solve_plate_radiated_power(t, ts, eps, w, length, sigma):
    # The net flux eps sigma (T^4 - Ts^4) leaves each element of each of the two faces; it is added up over the two faces with a double quadrature.
    flux = eps * sigma * (t ** 4 - ts ** 4)
    face = dblquad(lambda y, x: flux, 0.0, w, 0.0, length, epsabs=1e-12, epsrel=1e-12)[0]
    return float(2.0 * face)


def _solve_bunsen_contraction(m, c, ts, tm, lf, rho_ice, rho_water):
    # The heat given up by the copper as it cools to the bath temperature is the integral of m c dT; it melts a mass Q / Lf of ice, and the volume before and after melting
    # of that mass is added up from the two densities.
    heat = quad(lambda temperature: m * c, tm, ts, epsabs=1e-12, epsrel=1e-13)[0]
    melted = heat / lf
    return float(melted / rho_ice - melted / rho_water)


def _solve_lagged_pipe_loss(t1, tinf, r1, thickness, k, h):
    # The conduction law dT/dr = -q / (2 pi k r) is integrated from the pipe to the outer face of the lagging for a trial heat flow per metre q, and q is the one for which the
    # convective loss h 2 pi r2 (T(r2) - Tinf) of the outer face equals it; found with a bracketing root finder.
    r2 = r1 + thickness

    def mismatch(q):
        drop = quad(lambda r: q / (2.0 * math.pi * k * r), r1, r2, epsabs=1e-14, epsrel=1e-13)[0]
        return h * 2.0 * math.pi * r2 * (t1 - drop - tinf) - q

    return float(brentq(mismatch, 0.0, 1.0e5, xtol=1e-14, rtol=1e-14))


def _solve_ice_water_final_temperature(mw, tw, cc, mi, ti, cw, ci, lf, tm):
    # The ice warms to its melting point, melts and warms as water to the final temperature; the heat that this takes is set equal to the heat the water and the vessel give
    # up in cooling to it, and the final temperature is found with a bracketing root finder.
    def imbalance(t):
        gained = mi * (ci * (tm - ti) + lf + cw * (t - tm))
        lost = (mw * cw + cc) * (tw - t)
        return lost - gained

    return float(tw - brentq(imbalance, tm, tw, xtol=1e-12, rtol=1e-14))


def _solve_pin_fin_heat(d, length, k, h, tb, tinf):
    # The fin equation theta'' = m^2 theta is integrated from the insulated tip, where theta' = 0, back to the root with a high-order integrator; the heat at the root is
    # k A theta'(0) with theta scaled to the root excess.
    area = math.pi * d ** 2 / 4.0
    perimeter = math.pi * d
    m2 = h * perimeter / (k * area)
    sol = solve_ivp(lambda x, y: [y[1], m2 * y[0]], (length, 0.0), [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853")
    theta_root, slope_root = float(sol.y[0][-1]), float(sol.y[1][-1])
    return float(-k * area * (tb - tinf) * slope_root / theta_root)


def _solve_plate_natural_convection(ts, tinf, height, width, k, nu, alpha, g, c_lam, c_turb, ra_crit_billions):
    # The Rayleigh number is formed from the film temperature, and the laminar or the turbulent correlation is chosen by branching on it.
    film = 0.5 * (ts + tinf)
    ra = g * (ts - tinf) * height ** 3 / (film * nu * alpha)
    if ra < ra_crit_billions * 1e9:
        nusselt = c_lam * ra ** 0.25
    else:
        nusselt = c_turb * ra ** (1.0 / 3.0)
    return float(nusselt * k / height * width * height * (ts - tinf))


def _solve_ball_cooling_time(r, rho, c, eps, t1, t2, ts, sigma):
    # The cooling law m c dT/dt = - eps sigma A (T^4 - Ts^4) is integrated with an event at the final temperature.
    mass = rho * 4.0 * math.pi * r ** 3 / 3.0
    area = 4.0 * math.pi * r ** 2

    def reached(_t, y):
        return y[0] - t2

    reached.terminal = True
    sol = solve_ivp(lambda _t, y: [-eps * sigma * area * (y[0] ** 4 - ts ** 4) / (mass * c)], (0.0, 1.0e7), [t1], events=reached, rtol=1e-12, atol=1e-9, method="DOP853")
    return float(sol.t_events[0][0])


def _solve_line_boil_off(r1, r2, e1, e2, t1, t2, length, lv, sigma):
    # The two grey, diffuse cylinders exchange radiation: the radiosities J1 and J2 satisfy J_i = e_i sigma T_i^4 + (1 - e_i) (sum of F_ij J_j) with the view factors F11 = 0,
    # F12 = 1, F21 = r1 / r2 and F22 = 1 - r1 / r2; the net heat to the inner surface is its area times the irradiation J2 F12 minus its own radiosity J1; solved as a 2 x 2 linear system.
    f21 = r1 / r2
    f22 = 1.0 - f21
    a = np.array([[1.0, -(1.0 - e1)], [-(1.0 - e2) * f21, 1.0 - (1.0 - e2) * f22]])
    b = np.array([e1 * sigma * t1 ** 4, e2 * sigma * t2 ** 4])
    j1, j2 = np.linalg.solve(a, b)
    area = 2.0 * math.pi * r1 * length
    heat_in = area * (j2 - j1)  # the irradiation of the inner surface is J2 F12 with F12 = 1; the net flux is irradiation minus radiosity
    return float(heat_in / lv)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s471_steam_into_calorimeter() -> Structure:
    return Structure(
        "S471", "Final temperature of the water in a lagged calorimeter after steam is passed into it", "thermodynamics",
        "dry_steam_condensing_in_lagged_calorimeter_final_temperature_water_poured_in",
        (_in("mw", "mass", "g", "mass of the water in the calorimeter when today's session begins", 250.0, (150.0, 500.0)),
         _in("Tw", "temperature", "K", "temperature of the water in the calorimeter before the steam is passed in", 288.0, (280.0, 295.0)),
         _in("Cc", "heat_capacity", "J/K", "heat capacity of the calorimeter vessel, stirrer and thermometer together", 85.0, (60.0, 150.0)),
         _in("ms", "mass", "g", "mass of steam that condenses in the water", 12.0, (8.0, 25.0)),
         _in("Tb", "temperature", "K", "temperature of the steam, a stated constant", 373.0, (371.0, 374.0), provenance="assumed"),
         _in("cw", "specific_heat", "J/(kg*K)", "specific heat capacity of liquid water, a stated constant", 4186.0, (4100.0, 4250.0), provenance="assumed"),
         _in("Lv", "specific_latent_heat", "kJ/kg", "latent heat of vaporisation of water at the steam temperature, a stated constant", 2256.0, (2250.0, 2260.0), provenance="assumed"),
         _co("Ct", "heat_capacity", "J/K", "heat capacity of the water and the vessel together", "mw*cw + Cc"),
         _co("dT", "temperature_change", "K", "rise of the temperature of the water", "ms*(Lv + cw*(Tb - Tw))/(Ct + ms*cw)")),
        "dT",
        (Assumption("A-lagged", "No heat is lost to the surroundings, the steam is dry and all of it condenses in the water, the condensate mixes completely with the water, "
                                "nothing boils or evaporates from the calorimeter, and the vessel, stirrer and thermometer start at the temperature of the water.", "boundary_condition", ("ms", "Tb")),
         Assumption("A-constants", "The specific heat capacity of the water and the heat capacity of the vessel are constants over the range of temperature, and the latent heat "
                                   "is that at the temperature of the steam.", "modelling", ("cw", "Cc", "Lv"))),
        _spec("A lagged calorimeter, a copper vessel with its stirrer and thermometer, which together have a heat capacity of {Cc} J/K, holds water, and when today's session begins "
              "there is {mw} g of water in it at {Tw} K, and the vessel, stirrer and thermometer are in equilibrium with that water, so that they are at the same temperature. Dry steam at {Tb} K is passed into the water through a delivery tube until {ms} g of steam has condensed in it, and the "
              "water is stirred throughout. All the heat that the steam gives up goes to the water and the vessel, no heat is lost to the surroundings, the condensate mixes "
              "completely with the water, and nothing boils or evaporates from the calorimeter. The specific heat capacity of liquid water is {cw} J/(kg·K) at every temperature in "
              "the range, and the latent heat of vaporisation of water at the temperature of the steam is {Lv} kJ/kg.",
              "By how many kelvin does the temperature of the water rise, counting every part of the water that is in the calorimeter when the steam is passed in?",
              "rise of the temperature of the water", "K",
              "A separate kettle B in another kitchen has reached {v} {u}, but it is unrelated to this calorimeter.",
              "A reference calorimeter B has reached {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the heating.", "W", equivalent=None),
        ("mw", 1.3), _solve_steam_final_temperature, 7,
        "the heat balance of the condensing steam and the cooling condensate against the heating of the water and the vessel, solved as a root of the imbalance with a bracketing "
        "root finder, and the starting temperature subtracted, instead of the closed form",
        solver_rel_tol=1e-9,
        instances=({"mw": 250.0, "Tw": 288.0, "Cc": 85.0, "ms": 12.0, "Tb": 373.0, "cw": 4186.0, "Lv": 2256.0},
                   {"mw": 300.0, "Tw": 285.0, "Cc": 100.0, "ms": 15.0, "Tb": 373.0, "cw": 4186.0, "Lv": 2256.0},
                   {"mw": 200.0, "Tw": 291.0, "Cc": 70.0, "ms": 10.0, "Tb": 373.0, "cw": 4180.0, "Lv": 2257.0},
                   {"mw": 400.0, "Tw": 283.0, "Cc": 120.0, "ms": 20.0, "Tb": 373.0, "cw": 4186.0, "Lv": 2256.0}))


def s472_rod_heated_end_temperature() -> Structure:
    return Structure(
        "S472", "Temperature of the heated end of an aluminium rod whose other end is clamped in a water-cooled block", "thermodynamics",
        "steady_conduction_along_lagged_rod_heater_end_temperature_rod_lengthened",
        (_in("Tc", "temperature", "K", "temperature at which the cooling water holds the block", 293.0, (285.0, 300.0)),
         _in("d", "length", "mm", "diameter of the rod", 16.0, (8.0, 25.0)),
         _in("P", "power", "W", "power of the heater, all of which enters the rod", 20.0, (6.0, 40.0)),
         _in("L", "length", "cm", "length of the rod from the heater to the block when today's session begins", 30.0, (15.0, 60.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the aluminium, a stated constant", 205.0, (160.0, 240.0), provenance="assumed"),
         _co("A", "area", "cm^2", "cross-section of the rod", "pi*d**2/4"),
         _co("Th", "temperature", "K", "temperature of the rod at the heater", "Tc + P*L/(k*A)")),
        "Th",
        (Assumption("A-onedim", "Heat flows along the rod only: its curved surface and the end face at the heater are lagged so that no heat leaves them, the rod is thin enough "
                                "that its temperature is uniform across any section, and a steady state has been reached.", "boundary_condition", ("d", "P")),
         Assumption("A-block", "The end of the rod in the block is at the temperature of the block, and the thermal conductivity of the aluminium is a constant over the range of "
                               "temperature.", "modelling", ("Tc", "k"))),
        _spec("A straight round rod of aluminium, {d} mm in diameter, has one end clamped in a block that cooling water holds at {Tc} K, so that the end of the rod in the block is at that temperature, and an electric heater is "
              "clamped round its other end. When today's session begins the rod is {L} cm long from the heater to the block. The heater delivers {P} W, all of which enters the rod. "
              "The curved surface of the rod and its end face at the heater are lagged so that no heat leaves them, the rod is thin enough that its temperature is uniform across "
              "any section, and a steady state has been reached. The thermal conductivity of the aluminium is {k} W/(m·K) at every temperature along the rod.",
              "What is the temperature of the rod where the heater is clamped, counting every section of rod between the heater and the block?",
              "temperature of the rod at the heater", "K",
              "A separate rod B in another laboratory has a hot end at {v} {u}, but it is unrelated to this rod.",
              "A reference rod B has a hot end at {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the conduction.", "W", equivalent=None),
        ("L", 1.3), _solve_rod_hot_end, 5,
        "steady conduction on a mesh of four hundred cells with the block end held at its temperature and the heater end carrying the flux, solved as a linear system instead of "
        "the closed form P L over k A",
        solver_rel_tol=1e-9,
        instances=({"Tc": 293.0, "d": 16.0, "P": 20.0, "L": 30.0, "k": 205.0}, {"Tc": 290.0, "d": 12.0, "P": 10.0, "L": 25.0, "k": 205.0},
                   {"Tc": 295.0, "d": 20.0, "P": 30.0, "L": 40.0, "k": 237.0}, {"Tc": 288.0, "d": 10.0, "P": 6.0, "L": 20.0, "k": 205.0}))


def s473_plate_radiated_power() -> Structure:
    return Structure(
        "S473", "Electrical power that holds a thin metal plate at a steady temperature in an evacuated chamber", "thermodynamics",
        "grey_plate_net_radiation_to_black_walls_two_faces_power_plate_widened",
        (_in("T", "temperature", "K", "temperature at which the heater holds every part of the plate", 450.0, (350.0, 600.0)),
         _in("Ts", "temperature", "K", "temperature of the walls of the chamber", 295.0, (280.0, 310.0)),
         _in("eps", "emissivity", "1", "emissivity of both faces of the plate", 0.60, (0.3, 0.9)),
         _in("w", "length", "cm", "width of the plate when today's session begins", 30.0, (20.0, 60.0)),
         _in("l", "length", "cm", "length of the plate", 40.0, (30.0, 80.0)),
         _in("sigma", "stefan_boltzmann_constant", "nW/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 56.7, (56.0, 57.5), provenance="assumed"),
         _co("A", "area", "m^2", "area of the two faces of the plate together", "2*w*l"),
         _co("P", "power", "W", "electrical power that the heater supplies", "eps*sigma*A*(T**4 - Ts**4)")),
        "P",
        (Assumption("A-radiation", "The plate loses heat only by radiation from its two faces, the area of its thin edges and of the threads is negligible, and the walls of the "
                                   "chamber absorb all the radiation that reaches them and are at a uniform temperature.", "boundary_condition", ("Ts", "eps")),
         Assumption("A-steady", "The heater holds every part of the plate at the same uniform temperature, a steady state has been reached, and the emissivity is the same at "
                                "all wavelengths and the same for every part of the plate, and the Stefan-Boltzmann constant has its stated value.", "modelling", ("T", "w", "l", "sigma"))),
        _spec("A thin flat plate of metal sheet, {w} cm wide when today's session begins and {l} cm long, is hung by fine threads in a chamber, which is then closed and evacuated; "
              "the walls of the chamber are held at {Ts} K and absorb all the radiation that reaches them. An electric heater built into the sheet holds every part of the plate at the same temperature "
              "of {T} K, and a steady state has been reached. Both faces of the plate radiate as grey surfaces of emissivity {eps}, the same at all wavelengths, so that each face also absorbs the same fraction of the "
              "radiation that falls on it, and the plate loses heat only by radiation; the area of the thin edges and of the threads is negligible. The Stefan-Boltzmann constant is {sigma} nW per square metre per kelvin to the "
              "fourth power.",
              "What electrical power must the heater supply to hold the plate at this temperature, counting every strip of sheet that makes up the plate?",
              "electrical power that the heater supplies", "W",
              "A separate heater B in another laboratory draws {v} {u}, but it is unrelated to this plate.",
              "A reference plate B needs {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the radiation.", "Hz", equivalent="kW"),
        ("w", 1.4), _solve_plate_radiated_power, 6,
        "the net flux eps sigma (T^4 - Ts^4) added up over the two faces with a double quadrature, instead of the product with the total area",
        solver_rel_tol=1e-8,
        instances=({"T": 450.0, "Ts": 295.0, "eps": 0.60, "w": 30.0, "l": 40.0, "sigma": 56.7}, {"T": 500.0, "Ts": 290.0, "eps": 0.50, "w": 25.0, "l": 60.0, "sigma": 56.7},
                   {"T": 400.0, "Ts": 300.0, "eps": 0.80, "w": 40.0, "l": 50.0, "sigma": 56.7}, {"T": 550.0, "Ts": 285.0, "eps": 0.40, "w": 20.0, "l": 35.0, "sigma": 56.7}))


def s474_bunsen_ice_calorimeter_contraction() -> Structure:
    return Structure(
        "S474", "Decrease of the volume of the ice and water in a Bunsen ice calorimeter when a hot copper sample cools in it", "thermodynamics",
        "bunsen_ice_calorimeter_copper_sample_melted_ice_volume_contraction_sample_enlarged",
        (_in("m", "mass", "g", "mass of the copper sample in the test tube when today's session begins", 60.0, (30.0, 150.0)),
         _in("c", "specific_heat", "J/(kg*K)", "specific heat capacity of copper, a stated constant", 385.0, (380.0, 392.0), provenance="assumed"),
         _in("Ts", "temperature", "K", "temperature of the copper sample when it is put into the test tube", 373.0, (350.0, 420.0)),
         _in("Tm", "temperature", "K", "temperature of the ice and water, the melting point of ice, a stated constant", 273.15, (273.0, 273.3), provenance="assumed"),
         _in("Lf", "specific_latent_heat", "kJ/kg", "latent heat of fusion of ice, a stated constant", 334.0, (330.0, 336.0), provenance="assumed"),
         _in("rhoi", "density", "kg/m^3", "density of ice at its melting point, a stated constant", 917.0, (910.0, 920.0), provenance="assumed"),
         _in("rhow", "density", "kg/m^3", "density of water at the melting point of ice, a stated constant", 1000.0, (998.0, 1001.0), provenance="assumed"),
         _co("Q", "energy", "kJ", "heat that the copper gives up in cooling to the temperature of the ice", "m*c*(Ts - Tm)"),
         _co("mi", "mass", "g", "mass of ice that melts", "Q/Lf"),
         _co("dV", "volume", "cm^3", "decrease of the volume of the ice and water together", "mi*(1/rhoi - 1/rhow)")),
        "dV",
        (Assumption("A-bath", "The ice and water in the mantle stay at the melting point of ice throughout, there is enough ice for some of it to be left unmelted at the end, and "
                              "no heat passes between the vessel and the room.", "boundary_condition", ("Tm", "Lf")),
         Assumption("A-copper", "The copper gives up its heat only to the ice, cooling to the temperature of the ice, and its specific heat capacity is a constant over the range "
                                "of temperature; the mass of the ice and water together does not change, and the densities have their stated values.", "modelling", ("m", "c", "Ts", "rhoi", "rhow"))),
        _spec("In a Bunsen ice calorimeter, a sealed glass vessel holds a mantle of ice and water around a test tube, and the ice and water stay at {Tm} K, the melting point of "
              "ice, throughout. When today's session begins there is a sample of {m} g of copper in the test tube, at {Ts} K, and it has not yet lost any heat. The copper "
              "loses its heat only to the ice, cooling to the temperature of the ice, and no heat passes between the vessel and the room. There is enough ice in the mantle for "
              "some of it to be left unmelted at the end. The specific heat capacity of copper is {c} J/(kg·K) at every temperature in the range, the latent heat of fusion of "
              "ice is {Lf} kJ/kg, and at the melting point the density of ice is {rhoi} kg/m³ and the density of water is {rhow} kg/m³. The mass of the ice and water together "
              "does not change.",
              "By how much does the volume of the ice and water together decrease, counting every piece of copper in the test tube?",
              "decrease of the volume of the ice and water", "cm^3",
              "A separate calorimeter B in another laboratory shows a contraction of {v} {u}, but it is unrelated to this one.",
              "A reference calorimeter B shows a contraction of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the melting.", "W", equivalent="mL", formats={"Tm": ".5g"}),
        ("m", 1.5), _solve_bunsen_contraction, 7,
        "the heat given up as the integral of m c dT from the temperature of the ice to the temperature of the sample with a quadrature, and the contraction as the difference of the "
        "volume of the melted mass at the two densities, instead of the closed form",
        solver_rel_tol=1e-9,
        instances=({"m": 60.0, "c": 385.0, "Ts": 373.0, "Tm": 273.15, "Lf": 334.0, "rhoi": 917.0, "rhow": 1000.0},
                   {"m": 80.0, "c": 385.0, "Ts": 363.0, "Tm": 273.15, "Lf": 334.0, "rhoi": 917.0, "rhow": 1000.0},
                   {"m": 45.0, "c": 390.0, "Ts": 398.0, "Tm": 273.15, "Lf": 335.0, "rhoi": 917.0, "rhow": 1000.0},
                   {"m": 100.0, "c": 385.0, "Ts": 383.0, "Tm": 273.15, "Lf": 334.0, "rhoi": 916.0, "rhow": 1000.0}))


def s475_lagged_pipe_loss_per_metre() -> Structure:
    return Structure(
        "S475", "Heat lost per metre of a hot pipe wrapped in lagging and standing in still air", "thermodynamics",
        "radial_conduction_through_lagging_in_series_with_outer_convection_loss_per_metre_lagging_thickened",
        (_in("T1", "temperature", "K", "temperature of the outer wall of the pipe", 420.0, (350.0, 500.0)),
         _in("Tinf", "temperature", "K", "temperature of the air far from the pipe", 293.0, (280.0, 305.0)),
         _in("r1", "length", "cm", "outer radius of the pipe", 2.0, (1.0, 4.0)),
         _in("t", "length", "mm", "thickness of the lagging on the pipe when today's session begins", 30.0, (10.0, 60.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the lagging", 0.045, (0.03, 0.08)),
         _in("h", "heat_transfer_coefficient", "W/(m^2*K)", "heat transfer coefficient between the outer face of the lagging and the air", 8.0, (5.0, 15.0)),
         _co("r2", "length", "cm", "outer radius of the lagging", "r1 + t"),
         _co("Rt", "thermal_resistance_length", "m*K/W", "thermal resistance of the lagging and of the air film, for one metre of pipe",
             "log(r2/r1)/(2*pi*k) + 1/(2*pi*r2*h)"),
         _co("q", "heat_per_length", "W/m", "heat lost per metre of pipe", "(T1 - Tinf)/Rt")),
        "q",
        (Assumption("A-radial", "The pipe is long, so that heat flows radially and the temperature depends on the radius only; the outer wall of the pipe is at one uniform "
                                "temperature, the lagging is in perfect thermal contact with it, and a steady state has been reached.", "boundary_condition", ("T1", "r1")),
         Assumption("A-air", "The heat is lost from the outer face of the lagging to the air by convection with a constant heat transfer coefficient, radiation is neglected, and "
                             "the thermal conductivity of the lagging is a constant.", "modelling", ("h", "k", "Tinf"))),
        _spec("A long straight pipe of outer radius {r1} cm stands in still air at {Tinf} K, with its outer wall held at {T1} K along its whole length. When today's session "
              "begins the pipe is wrapped in lagging {t} mm thick, of thermal conductivity {k} W/(m·K), in perfect thermal contact with the wall. Heat flows radially through "
              "the lagging and is lost from its outer face to the air by convection with a heat transfer coefficient of {h} W/(m²·K), the same at every point of the face; radiation "
              "is neglected, and a steady state has been reached.",
              "How much heat is lost per metre of pipe, counting every layer of lagging on it?",
              "heat lost per metre of pipe", "W/m",
              "A separate pipe B in another building loses {v} {u}, but it is unrelated to this pipe.",
              "A reference pipe B loses {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the heat loss.", "Hz", equivalent=None),
        ("t", 1.5), _solve_lagged_pipe_loss, 6,
        "the radial conduction law integrated from the pipe to the outer face of the lagging for a trial heat flow, with the convective boundary condition solved by a bracketing "
        "root finder, instead of the sum of the two thermal resistances",
        solver_rel_tol=1e-8,
        instances=({"T1": 420.0, "Tinf": 293.0, "r1": 2.0, "t": 30.0, "k": 0.045, "h": 8.0}, {"T1": 373.0, "Tinf": 290.0, "r1": 1.5, "t": 25.0, "k": 0.040, "h": 10.0},
                   {"T1": 470.0, "Tinf": 295.0, "r1": 3.0, "t": 40.0, "k": 0.060, "h": 7.0}, {"T1": 350.0, "Tinf": 288.0, "r1": 1.0, "t": 20.0, "k": 0.035, "h": 12.0}))


def s476_ice_dropped_into_calorimeter() -> Structure:
    return Structure(
        "S476", "Final temperature of the water in a lagged calorimeter into which cold ice is dropped", "thermodynamics",
        "cold_ice_melting_and_warming_in_lagged_calorimeter_final_temperature_ice_added",
        (_in("mw", "mass", "g", "mass of the water in the calorimeter", 300.0, (200.0, 500.0)),
         _in("Tw", "temperature", "K", "temperature of the water in the calorimeter before the ice is dropped in", 313.0, (303.0, 330.0)),
         _in("Cc", "heat_capacity", "J/K", "heat capacity of the calorimeter vessel and stirrer together", 150.0, (80.0, 250.0)),
         _in("mi", "mass", "g", "mass of the ice in the calorimeter when today's session begins", 60.0, (30.0, 120.0)),
         _in("Ti", "temperature", "K", "temperature of the ice", 263.0, (250.0, 270.0)),
         _in("cw", "specific_heat", "J/(kg*K)", "specific heat capacity of liquid water, a stated constant", 4186.0, (4100.0, 4250.0), provenance="assumed"),
         _in("ci", "specific_heat", "J/(kg*K)", "specific heat capacity of ice, a stated constant", 2100.0, (2000.0, 2200.0), provenance="assumed"),
         _in("Lf", "specific_latent_heat", "kJ/kg", "latent heat of fusion of ice, a stated constant", 334.0, (330.0, 336.0), provenance="assumed"),
         _in("Tm", "temperature", "K", "melting point of ice, a stated constant", 273.0, (272.0, 274.0), provenance="assumed"),
         _co("Qi", "energy", "kJ", "heat that brings the ice to its melting point and melts all of it", "mi*(ci*(Tm - Ti) + Lf)"),
         _co("Ct", "heat_capacity", "J/K", "heat capacity of the water and the vessel together", "mw*cw + Cc"),
         _co("dT", "temperature_change", "K", "fall of the temperature of the water", "(Qi + mi*cw*(Tw - Tm))/(Ct + mi*cw)")),
        "dT",
        (Assumption("A-lagged", "No heat is exchanged with the surroundings, the vessel and stirrer start at the temperature of the water, the contents are stirred so that they are at one temperature at the end, and no water boils or "
                                "evaporates.", "boundary_condition", ("Tw", "Cc")),
         Assumption("A-melts", "All the ice melts, so that the contents are liquid water at the end, and the specific heat capacities and the latent heat are constants over the "
                               "range of temperature.", "modelling", ("ci", "cw", "Lf", "Tm"))),
        _spec("A lagged calorimeter, a copper vessel and its stirrer, which together have a heat capacity of {Cc} J/K, holds {mw} g of water at {Tw} K, and the vessel and stirrer are in equilibrium with the water, so that they are at the same temperature. When today's session begins, ice of mass "
              "{mi} g at {Ti} K is dropped into the water. The contents are stirred, no heat is exchanged with the surroundings, and no water boils or evaporates. All the ice "
              "melts, so that the contents are liquid water at the end. The specific heat capacity of liquid water is {cw} J/(kg·K) and that of ice is {ci} J/(kg·K), the latent "
              "heat of fusion of ice is {Lf} kJ/kg, ice melts at {Tm} K, and all of these are constants over the range of temperature.",
              "By how many kelvin does the temperature of the water fall, counting every piece of ice that is dropped into the calorimeter?",
              "fall of the temperature of the water", "K",
              "A separate drink B in another kitchen has cooled to {v} {u}, but it is unrelated to this calorimeter.",
              "A reference calorimeter B has cooled to {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the cooling.", "W", equivalent=None),
        ("mi", 1.5), _solve_ice_water_final_temperature, 9,
        "the enthalpy bookkeeping of the ice, warmed to its melting point, melted and warmed as water, against the heat lost by the water and the vessel, solved as a root of the "
        "imbalance with a bracketing root finder, and the result taken from the starting temperature of the water, instead of the closed form",
        solver_rel_tol=1e-9,
        instances=({"mw": 300.0, "Tw": 313.0, "Cc": 150.0, "mi": 60.0, "Ti": 263.0, "cw": 4186.0, "ci": 2100.0, "Lf": 334.0, "Tm": 273.0},
                   {"mw": 400.0, "Tw": 318.0, "Cc": 120.0, "mi": 50.0, "Ti": 258.0, "cw": 4186.0, "ci": 2100.0, "Lf": 334.0, "Tm": 273.0},
                   {"mw": 250.0, "Tw": 308.0, "Cc": 100.0, "mi": 40.0, "Ti": 265.0, "cw": 4180.0, "ci": 2050.0, "Lf": 333.0, "Tm": 273.0},
                   {"mw": 450.0, "Tw": 323.0, "Cc": 200.0, "mi": 80.0, "Ti": 255.0, "cw": 4186.0, "ci": 2100.0, "Lf": 334.0, "Tm": 273.0}))


def s477_pin_fin_heat() -> Structure:
    return Structure(
        "S477", "Heat carried from a wall into the air by a round aluminium rod with an insulated tip", "thermodynamics",
        "pin_fin_insulated_tip_heat_flow_tanh_mL_fin_lengthened",
        (_in("D", "length", "mm", "diameter of the rod", 6.0, (4.0, 12.0)),
         _in("L", "length", "cm", "length of rod that projects from the wall when today's session begins", 10.0, (5.0, 25.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the aluminium, a stated constant", 205.0, (160.0, 240.0), provenance="assumed"),
         _in("h", "heat_transfer_coefficient", "W/(m^2*K)", "heat transfer coefficient between the curved surface of the rod and the air", 25.0, (10.0, 50.0)),
         _in("Tb", "temperature", "K", "temperature of the wall, which is that of the root of the rod", 373.0, (340.0, 420.0)),
         _in("Tinf", "temperature", "K", "temperature of the air", 293.0, (280.0, 305.0)),
         _co("Pm", "length", "mm", "perimeter of the rod", "pi*D"),
         _co("A", "area", "mm^2", "cross-section of the rod", "pi*D**2/4"),
         _co("mf", "inverse_length", "1/m", "fin parameter, the square root of h Pm over k A", "sqrt(h*Pm/(k*A))"),
         _co("Q", "power", "W", "heat that the rod carries from the wall into the air", "sqrt(h*Pm*k*A)*(Tb - Tinf)*tanh(mf*L)")),
        "Q",
        (Assumption("A-fin", "The rod is thin enough that its temperature is uniform across any section, so that the temperature depends only on the distance from the wall; "
                             "the heat transfer coefficient and the thermal conductivity are constants, radiation is neglected, and a steady state has been reached.",
                    "modelling", ("h", "k", "D")),
         Assumption("A-tip", "The end face of the rod is covered by an insulating cap through which no heat passes, the temperature of the root of the rod is that of the "
                             "wall, and every joined section is in perfect thermal contact, with no thermal resistance at the joint, so that the rod acts as one continuous fin.", "boundary_condition", ("L", "Tb"))),
        _spec("A round rod of aluminium, {D} mm in diameter, projects from a wall that is held at {Tb} K into air at {Tinf} K. When today's session begins the rod projects "
              "{L} cm from the wall, and its end face is covered by an insulating cap through which no heat passes. The heat transfer coefficient between the curved surface of "
              "the rod and the air is {h} W/(m²·K), the same at every point, and the thermal conductivity of the aluminium is {k} W/(m·K) at every temperature along the rod. The "
              "root of the rod is at the temperature of the wall, the rod is thin enough that its temperature is uniform across any section, radiation is neglected, and a "
              "steady state has been reached. Wherever a section is joined to the rod, the joint is in perfect thermal contact with no thermal resistance, so that the rod acts as one continuous fin.",
              "How much heat does the rod carry from the wall into the air, counting every length of rod that projects from the wall?",
              "heat that the rod carries from the wall into the air", "W",
              "A separate fin B in another laboratory carries {v} {u}, but it is unrelated to this rod.",
              "A reference rod B carries {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the heat flow.", "Hz", equivalent="kW"),
        ("L", 1.5), _solve_pin_fin_heat, 6,
        "the fin equation integrated from the insulated tip back to the root with a high-order integrator, and the heat at the root taken from the slope there, instead of the "
        "closed form with the hyperbolic tangent",
        solver_rel_tol=1e-9,
        instances=({"D": 6.0, "L": 10.0, "k": 205.0, "h": 25.0, "Tb": 373.0, "Tinf": 293.0}, {"D": 8.0, "L": 12.0, "k": 237.0, "h": 20.0, "Tb": 363.0, "Tinf": 293.0},
                   {"D": 5.0, "L": 8.0, "k": 205.0, "h": 30.0, "Tb": 383.0, "Tinf": 295.0}, {"D": 10.0, "L": 15.0, "k": 167.0, "h": 15.0, "Tb": 353.0, "Tinf": 288.0}))


def s478_vertical_plate_natural_convection() -> Structure:
    return Structure(
        "S478", "Heat lost to still air by natural convection from a heated vertical plate", "thermodynamics",
        "vertical_plate_natural_convection_laminar_or_turbulent_correlation_by_rayleigh_number_plate_raised",
        (_in("Ts", "temperature", "K", "temperature at which the heaters hold the surface of the plate", 360.0, (330.0, 400.0)),
         _in("Tinf", "temperature", "K", "temperature of the still air far from the plate", 300.0, (280.0, 310.0)),
         _in("H", "length", "cm", "height of the plate when today's session begins", 50.0, (30.0, 90.0)),
         _in("W", "length", "cm", "width of the plate", 30.0, (20.0, 120.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the air at the mean of the two temperatures, a stated constant", 0.0285, (0.026, 0.031),
             provenance="assumed"),
         _in("nu", "kinematic_viscosity", "mm^2/s", "kinematic viscosity of the air at the mean of the two temperatures, a stated constant", 18.9, (16.0, 21.0), provenance="assumed"),
         _in("alpha", "thermal_diffusivity", "mm^2/s", "thermal diffusivity of the air at the mean of the two temperatures, a stated constant", 27.0, (23.0, 30.0),
             provenance="assumed"),
         _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed"),
         _in("Cl", "coefficient", "1", "coefficient of the correlation for laminar flow, a stated constant", 0.59, (0.55, 0.65), provenance="assumed"),
         _in("Ct", "coefficient", "1", "coefficient of the correlation for turbulent flow, a stated constant", 0.10, (0.08, 0.12), provenance="assumed"),
         _in("Rac", "coefficient", "1", "Rayleigh number at which the flow changes from laminar to turbulent, in billions, a stated constant", 1.0, (0.8, 1.2), provenance="assumed"),
         _co("Tf", "temperature", "K", "mean of the temperature of the surface and that of the air", "(Ts + Tinf)/2"),
         _co("Ra", "rayleigh_number", "1", "Rayleigh number of the layer of air along the height of the plate", "g*(Ts - Tinf)*H**3/(Tf*nu*alpha)"),
         _co("Nu", "nusselt_number", "1", "Nusselt number of the plate, by the laminar or by the turbulent correlation",
             "(1 - sign(Ra - Rac*10**9))/2*Cl*Ra**(1/4) + (1 + sign(Ra - Rac*10**9))/2*Ct*Ra**(1/3)"),
         _co("hc", "heat_transfer_coefficient", "W/(m^2*K)", "mean heat transfer coefficient over the plate", "Nu*k/H"),
         _co("Q", "power", "W", "heat that the plate loses to the air", "hc*W*H*(Ts - Tinf)")),
        "Q",
        (Assumption("A-still", "The air far from the plate is at rest, the heaters hold the whole surface of the plate at one uniform temperature, only the front face loses heat "
                               "and the rear face is insulated, edge effects and radiation are neglected, and a steady state has been reached.", "boundary_condition", ("Ts", "Tinf", "W")),
         Assumption("A-air", "The air behaves as an ideal gas, so that its volume expansion coefficient is the reciprocal of the mean temperature; its properties are constants "
                             "at the stated values, and the correlations are used with the Rayleigh number formed from the height of the plate.", "modelling", ("k", "nu", "alpha", "g")),
         Assumption("A-correlations", "The laminar correlation is used while the Rayleigh number is below the stated value and the turbulent one when it is that value or more.",
                    "modelling", ("Cl", "Ct", "Rac"))),
        _spec("A flat vertical plate stands in still air at {Tinf} K, with heaters that hold every part of the plate at the same temperature of {Ts} K and a steady state "
              "reached. When today's session begins the plate is {H} cm high and {W} cm wide. Only the front face of the plate loses heat, to the air, by natural convection; the "
              "rear face is insulated, and edge effects and radiation are neglected. The air behaves as an ideal gas, so that its volume expansion coefficient is the reciprocal of "
              "the mean of the two temperatures, and at that mean temperature its thermal conductivity is {k} W/(m·K), its kinematic viscosity is {nu} mm²/s and its thermal "
              "diffusivity is {alpha} mm²/s; take g = {g} m/s². The Rayleigh number is g times the expansion coefficient of the air times the temperature difference times the cube of the height of the plate, divided by the product of the "
              "kinematic viscosity and the thermal diffusivity, and the Nusselt number is the mean heat transfer coefficient times the height of the plate divided by the thermal "
              "conductivity of the air. The Nusselt number follows {Cl} times the Rayleigh number to the power one quarter "
              "while the Rayleigh number is below {Rac} billion, and {Ct} times the Rayleigh number to the power one third when the Rayleigh number is not below that value.",
              "How much heat does the plate lose to the air, counting every section of plate in the height?",
              "heat that the plate loses to the air", "W",
              "A separate plate B in another laboratory loses {v} {u}, but it is unrelated to this plate.",
              "A reference plate B loses {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the heat loss.", "Hz", equivalent="kW"),
        ("H", 1.3), _solve_plate_natural_convection, 11,
        "the Rayleigh number from the mean temperature, then the laminar or the turbulent correlation chosen by branching on it, the heat transfer coefficient and the heat, "
        "instead of a single expression",
        solver_rel_tol=1e-9,
        instances=({"Ts": 360.0, "Tinf": 300.0, "H": 50.0, "W": 30.0, "k": 0.0285, "nu": 18.9, "alpha": 27.0, "g": 9.81, "Cl": 0.59, "Ct": 0.10, "Rac": 1.0},
                   {"Ts": 350.0, "Tinf": 295.0, "H": 40.0, "W": 60.0, "k": 0.0280, "nu": 18.3, "alpha": 26.1, "g": 9.81, "Cl": 0.59, "Ct": 0.10, "Rac": 1.0},
                   {"Ts": 370.0, "Tinf": 300.0, "H": 40.0, "W": 90.0, "k": 0.0290, "nu": 19.4, "alpha": 27.6, "g": 9.81, "Cl": 0.59, "Ct": 0.10, "Rac": 1.0},
                   {"Ts": 355.0, "Tinf": 293.0, "H": 45.0, "W": 70.0, "k": 0.0282, "nu": 18.5, "alpha": 26.5, "g": 9.81, "Cl": 0.59, "Ct": 0.10, "Rac": 1.0}))


def s479_ball_radiative_cooling_time() -> Structure:
    return Structure(
        "S479", "Time for a hot copper ball hanging in an evacuated chamber to cool by radiation between two temperatures", "thermodynamics",
        "sphere_radiative_cooling_time_atan_atanh_closed_form_vacuum_ball_plated",
        (_in("r", "length", "cm", "radius of the ball when today's session begins", 2.0, (1.0, 5.0)),
         _in("rho", "density", "kg/m^3", "density of copper, a stated constant", 8960.0, (8800.0, 9000.0), provenance="assumed"),
         _in("c", "specific_heat", "J/(kg*K)", "specific heat capacity of copper, a stated constant", 385.0, (380.0, 392.0), provenance="assumed"),
         _in("eps", "emissivity", "1", "emissivity of the surface of the ball", 0.35, (0.2, 0.6)),
         _in("T1", "temperature", "K", "temperature of the ball at the start of the cooling", 600.0, (500.0, 800.0)),
         _in("T2", "temperature", "K", "temperature of the ball at the end of the cooling", 450.0, (350.0, 500.0)),
         _in("Ts", "temperature", "K", "temperature of the walls of the chamber", 300.0, (280.0, 310.0)),
         _in("sigma", "stefan_boltzmann_constant", "nW/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 56.7, (56.0, 57.5), provenance="assumed"),
         _co("V", "volume", "cm^3", "volume of the ball", "4*pi*r**3/3"),
         _co("m", "mass", "kg", "mass of the ball", "rho*V"),
         _co("A", "area", "cm^2", "surface area of the ball", "4*pi*r**2"),
         _co("t", "time", "min", "time for the ball to cool from the first temperature to the second",
             "m*c/(eps*sigma*A)*((log((T1 - Ts)/(T1 + Ts)) - log((T2 - Ts)/(T2 + Ts)))/(4*Ts**3) - (atan(T1/Ts) - atan(T2/Ts))/(2*Ts**3))")),
        "t",
        (Assumption("A-uniform", "The ball is at one uniform temperature at every moment, because copper conducts heat so well, and its specific heat capacity is a constant over "
                                 "the range of temperature.", "modelling", ("c", "rho")),
         Assumption("A-vacuum", "The ball loses heat only by radiation: the chamber is evacuated, the thread that supports the ball conducts negligible heat, and the walls of the "
                                "chamber absorb all the radiation that reaches them and are at a constant temperature; the Stefan-Boltzmann constant has its stated value.", "boundary_condition", ("Ts", "eps", "sigma"))),
        _spec("A solid copper ball has a radius of {r} cm when today's session begins. It is heated to {T1} K and then hung on a thin thread in a chamber that has been evacuated and "
              "whose walls are held at {Ts} K and absorb all the radiation that reaches them, and it is left to cool there. Copper conducts heat so well that all the copper hung in the "
              "chamber is at one uniform temperature at every moment; its surface is grey, with emissivity {eps}; the density of copper is {rho} kg/m³ and its specific heat capacity is {c} J/(kg·K) "
              "at every temperature in the range. The ball loses heat only by radiation, and the thread conducts negligible heat. The Stefan-Boltzmann constant is {sigma} nW per "
              "square metre per kelvin to the fourth power. The cooling is timed from the moment the ball hangs in the chamber at the temperature to which it was heated to the "
              "moment it is at {T2} K.",
              "How long does the ball take to cool from the first temperature to the second, counting all the copper that is hung in the chamber?",
              "time for the ball to cool", "min",
              "A separate ball B in another laboratory takes {v} {u} to cool, but it is unrelated to this ball.",
              "A reference ball B takes {v} {u} to cool.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the cooling.", "W", equivalent="s"),
        ("r", 1.3), _solve_ball_cooling_time, 8,
        "the cooling law m c dT/dt = - eps sigma A (T^4 - Ts^4) integrated with a high-order integrator and an event at the final temperature, instead of the closed form "
        "with the logarithm and the arctangent",
        solver_rel_tol=1e-8,
        instances=({"r": 2.0, "rho": 8960.0, "c": 385.0, "eps": 0.35, "T1": 600.0, "T2": 450.0, "Ts": 300.0, "sigma": 56.7},
                   {"r": 1.5, "rho": 8960.0, "c": 385.0, "eps": 0.50, "T1": 700.0, "T2": 500.0, "Ts": 295.0, "sigma": 56.7},
                   {"r": 2.5, "rho": 8900.0, "c": 390.0, "eps": 0.30, "T1": 550.0, "T2": 400.0, "Ts": 300.0, "sigma": 56.7},
                   {"r": 3.0, "rho": 8960.0, "c": 385.0, "eps": 0.40, "T1": 650.0, "T2": 420.0, "Ts": 290.0, "sigma": 56.7}))


def s480_vacuum_line_boil_off() -> Structure:
    return Structure(
        "S480", "Rate at which liquid nitrogen boils away in a vacuum-jacketed line through radiation across the gap", "thermodynamics",
        "coaxial_grey_cylinders_radiation_heat_leak_boil_off_rate_line_lengthened",
        (_in("r1", "length", "cm", "outer radius of the inner tube", 1.0, (0.5, 2.0)),
         _in("r2", "length", "cm", "inner radius of the outer tube", 2.5, (1.5, 5.0)),
         _in("e1", "emissivity", "1", "emissivity of the outer surface of the inner tube", 0.10, (0.04, 0.3)),
         _in("e2", "emissivity", "1", "emissivity of the inner surface of the outer tube", 0.10, (0.04, 0.3)),
         _in("T1", "temperature", "K", "temperature of the liquid nitrogen and of the inner tube", 77.0, (76.0, 78.0)),
         _in("T2", "temperature", "K", "temperature of the outer tube", 293.0, (280.0, 305.0)),
         _in("L", "length", "m", "length of the line when today's session begins", 2.0, (1.0, 5.0)),
         _in("Lv", "specific_latent_heat", "kJ/kg", "latent heat of vaporisation of nitrogen at its boiling point, a stated constant", 199.0, (195.0, 201.0), provenance="assumed"),
         _in("sigma", "stefan_boltzmann_constant", "nW/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 56.7, (56.0, 57.5), provenance="assumed"),
         _co("A1", "area", "m^2", "area of the outer surface of the inner tube", "2*pi*r1*L"),
         _co("F", "emissivity_factor", "1", "geometric factor of the two grey surfaces", "1/e1 + (r1/r2)*(1/e2 - 1)"),
         _co("Q", "power", "W", "heat that reaches the inner tube across the gap by radiation", "sigma*A1*(T2**4 - T1**4)/F"),
         _co("md", "mass_flow_rate", "g/h", "mass of nitrogen that boils away per hour", "Q/Lv")),
        "md",
        (Assumption("A-gap", "The gap between the tubes is evacuated, so that no heat crosses it except by radiation, the supports and the ends conduct negligible heat, the line is so long compared with the gap that "
                            "radiation at its ends is negligible and the exchange is that of infinitely long coaxial cylinders, and a steady state has been reached.", "boundary_condition", ("r1", "r2")),
         Assumption("A-grey", "Both surfaces are grey and diffuse, the whole inner tube is at the boiling point of the nitrogen, which fills it at atmospheric pressure, and all "
                              "the heat that reaches it boils nitrogen at that temperature; the Stefan-Boltzmann constant has its stated value.", "modelling", ("e1", "e2", "T1", "Lv", "sigma"))),
        _spec("A vacuum-jacketed line for liquid nitrogen is made of two coaxial tubes. The inner tube, of outer radius {r1} cm, is full of liquid nitrogen boiling at atmospheric "
              "pressure, so that the whole of the inner tube is at {T1} K; the outer tube, of inner radius {r2} cm, is at {T2} K. The gap between them is evacuated, so that no heat "
              "crosses it except by radiation, and the supports and the ends conduct negligible heat. The line is so long compared with the gap between the tubes that radiation at its ends is negligible, and the "
              "radiation across the gap is that between infinitely long coaxial cylinders. The outer surface of the inner tube has emissivity {e1} and the inner "
              "surface of the outer tube has emissivity {e2}; both surfaces are grey and diffuse. When today's session begins the line is {L} m long, and a steady state has been "
              "reached. All the heat that reaches the inner tube boils nitrogen at its boiling point, and the latent heat of vaporisation of nitrogen there is {Lv} kJ/kg. The "
              "Stefan-Boltzmann constant is {sigma} nW per square metre per kelvin to the fourth power.",
              "What mass of nitrogen boils away per hour, counting every section of the line?",
              "mass of nitrogen that boils away per hour", "g/h",
              "A separate line B in another laboratory loses {v} {u} of nitrogen, but it is unrelated to this line.",
              "A reference line B loses {v} {u} of nitrogen.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the radiation.", "W", equivalent="kg/s"),
        ("L", 1.5), _solve_line_boil_off, 9,
        "the radiosity equations of the two grey, diffuse cylinders with their view factors, solved as a two by two linear system, and the net heat to the inner surface divided by "
        "the latent heat, instead of the closed form with the geometric factor",
        solver_rel_tol=1e-9,
        instances=({"r1": 1.0, "r2": 2.5, "e1": 0.10, "e2": 0.10, "T1": 77.0, "T2": 293.0, "L": 2.0, "Lv": 199.0, "sigma": 56.7},
                   {"r1": 1.5, "r2": 3.5, "e1": 0.08, "e2": 0.12, "T1": 77.0, "T2": 295.0, "L": 3.0, "Lv": 199.0, "sigma": 56.7},
                   {"r1": 0.8, "r2": 2.0, "e1": 0.12, "e2": 0.15, "T1": 77.0, "T2": 290.0, "L": 1.5, "Lv": 198.0, "sigma": 56.7},
                   {"r1": 2.0, "r2": 4.0, "e1": 0.06, "e2": 0.10, "T1": 77.0, "T2": 300.0, "L": 4.0, "Lv": 199.0, "sigma": 56.7}))


ALL = (s471_steam_into_calorimeter, s472_rod_heated_end_temperature, s473_plate_radiated_power, s474_bunsen_ice_calorimeter_contraction, s475_lagged_pipe_loss_per_metre,
       s476_ice_dropped_into_calorimeter, s477_pin_fin_heat, s478_vertical_plate_natural_convection, s479_ball_radiative_cooling_time, s480_vacuum_line_boil_off)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S471": "introductory", "S472": "introductory", "S473": "introductory", "S474": "intermediate", "S475": "intermediate",
    "S476": "intermediate", "S477": "upper-university", "S478": "upper-university", "S479": "upper-university", "S480": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S471": _plan(
        "S471",
        "The steam gives up its latent heat on condensing and then the heat of cooling the condensate from the steam temperature to the final temperature; the water and the vessel "
        "take up the same heat in warming. Find the heat capacity of the water and the vessel together, then solve the heat balance for the final temperature.",
        {"Ct": ("Heat capacity of the water and the vessel, Ct = mw cw + Cc", "The water has the heat capacity of its mass times its specific heat capacity, and the vessel adds its own."),
         "dT": ("Temperature rise, dT = ms (Lv + cw (Tb - Tw))/(Ct + ms cw)",
                "Heat given up, ms (Lv + cw (Tb - Tw - dT)), equals heat taken up, Ct dT; solving for dT gives the quotient.")},
        "More water to warm gives a smaller rise, and the final temperature, Tw plus the rise, stays below the temperature of the steam."),
    "S472": _plan(
        "S472",
        "In steady one-dimensional conduction the heater's power P flows along the whole rod, so the temperature falls linearly from the heater to the block; the excess over the block is "
        "P L over k A. Find the cross-section, then the temperature at the heater.",
        {"A": ("Cross-section, A = pi d^2/4", "The rod is round, so its cross-section is a circle of diameter d."),
         "Th": ("Temperature at the heater, Th = Tc + P L/(k A)", "Fourier's law gives the heat flow P = k A (Th - Tc)/L along the rod, which is solved for Th.")},
        "A longer rod carries the same heat through a greater thermal resistance, so the heater end is hotter in proportion to the length."),
    "S473": _plan(
        "S473",
        "The plate radiates from its two faces and receives radiation from the black walls; in steady state the heater supplies the net radiated power, eps sigma A (T^4 - Ts^4). Find the "
        "area of the two faces, then the power.",
        {"A": ("Area of the two faces, A = 2 w l", "Each face is a rectangle w by l, and the edges are negligible."),
         "P": ("Power, P = eps sigma A (T^4 - Ts^4)", "A grey surface emits eps sigma T^4 per unit area and absorbs eps sigma Ts^4 from the black walls, so the net loss is the difference times the area.")},
        "A wider plate has more area and needs more power in proportion."),
    "S474": _plan(
        "S474",
        "The copper gives up m c (Ts - Tm) in cooling to the temperature of the ice; that heat melts a mass of ice equal to the heat over the latent heat; and the melted mass shrinks in "
        "volume because water is denser than ice. Find the heat, the mass melted, then the decrease of volume.",
        {"Q": ("Heat given up, Q = m c (Ts - Tm)", "The copper cools from Ts to the temperature of the ice, Tm, with constant specific heat capacity."),
         "mi": ("Mass of ice melted, mi = Q/Lf", "All the heat goes into melting ice at its melting point, Lf per unit mass."),
         "dV": ("Decrease of volume, dV = mi (1/rhoi - 1/rhow)", "The melted mass occupied mi over the density of ice before melting and mi over the density of water after, and the difference is the decrease.")},
        "More copper gives up more heat, melts more ice and shrinks the contents more, in proportion, as long as some ice is left."),
    "S475": _plan(
        "S475",
        "The heat flows radially through the lagging and then from its outer face to the air, two thermal resistances in series for one metre of pipe; the heat lost per metre is the "
        "temperature difference over their sum. Find the outer radius of the lagging, the total resistance, then the heat lost.",
        {"r2": ("Outer radius of the lagging, r2 = r1 + t", "The lagging of thickness t covers the pipe of radius r1."),
         "Rt": ("Resistance per metre, Rt = ln(r2/r1)/(2 pi k) + 1/(2 pi r2 h)", "Radial conduction through a cylindrical shell has resistance ln(r2/r1)/(2 pi k) per metre, and the convection from the outer face has 1/(2 pi r2 h)."),
         "q": ("Heat lost per metre, q = (T1 - Tinf)/Rt", "The same heat per metre crosses both resistances, driven by the whole temperature difference.")},
        "More lagging adds conduction resistance but also a larger outer surface; for lagging beyond the critical radius k over h the heat lost falls."),
    "S476": _plan(
        "S476",
        "The ice takes heat to warm to its melting point, to melt and then to warm as water to the final temperature; the water and the vessel give up the same heat in cooling. Find the "
        "heat to warm and melt the ice, the heat capacity of the water and the vessel, then the final temperature.",
        {"Qi": ("Heat to warm and melt the ice, Qi = mi (ci (Tm - Ti) + Lf)", "The ice warms from Ti to Tm with specific heat ci and then melts with latent heat Lf."),
         "Ct": ("Heat capacity of the water and the vessel, Ct = mw cw + Cc", "The water has mw cw and the vessel adds its own heat capacity."),
         "dT": ("Fall of the temperature, dT = (Qi + mi cw (Tw - Tm))/(Ct + mi cw)", "Heat lost Ct dT equals Qi plus the heat mi cw (Tw - dT - Tm) that warms the meltwater; solving for dT gives the quotient.")},
        "More ice takes more heat, so the water falls further, and its final temperature must stay above the melting point for all the ice to have melted."),
    "S477": _plan(
        "S477",
        "A thin rod with a convecting surface and an insulated tip obeys the fin equation; the heat at the root is sqrt(h P k A) times the root excess times tanh(m L). Find the "
        "perimeter, the cross-section, the fin parameter m, then the heat.",
        {"Pm": ("Perimeter of the rod, Pm = pi D", "The rod is round, so the perimeter of its cross-section is pi times the diameter."),
         "A": ("Cross-section of the rod, A = pi D^2/4", "The rod is round, so its cross-section is a circle of diameter D."),
         "mf": ("Fin parameter, m = sqrt(h Pm/(k A))", "The balance of conduction along the rod and convection from its surface gives theta'' = m^2 theta."),
         "Q": ("Heat from the wall, Q = sqrt(h Pm k A) (Tb - Tinf) tanh(m L)", "With theta' = 0 at the insulated tip the solution is cosh(m (L - x))/cosh(m L), and the heat at the root is k A times minus its slope there.")},
        "A longer rod carries more heat, but with diminishing returns, because tanh(m L) tends to one."),
    "S478": _plan(
        "S478",
        "The Rayleigh number built from the height and the mean temperature decides which correlation gives the Nusselt number; the mean heat transfer coefficient is the Nusselt number "
        "times k over the height, and the heat is that coefficient times the area and the temperature difference. Find the mean temperature, the Rayleigh number, the Nusselt number, "
        "the coefficient, then the heat.",
        {"Tf": ("Mean temperature, Tf = (Ts + Tinf)/2", "The air's properties are those at the mean of the two temperatures, and its expansion coefficient is 1/Tf."),
         "Ra": ("Rayleigh number, Ra = g (Ts - Tinf) H^3/(Tf nu alpha)", "Ra = g beta (Ts - Tinf) H^3/(nu alpha) with beta = 1/Tf."),
         "Nu": ("Nusselt number, laminar below the critical Rayleigh number, turbulent above", "Nu = Cl Ra^(1/4) when Ra is below the critical value, and Ct Ra^(1/3) otherwise."),
         "hc": ("Mean heat transfer coefficient, hc = Nu k/H", "The Nusselt number is hc H over k."),
         "Q": ("Heat lost, Q = hc W H (Ts - Tinf)", "Newton's law of cooling over the area W H of the front face.")},
        "A taller plate has a larger Rayleigh number; the heat lost grows with the area but the coefficient falls with height in the laminar range."),
    "S479": _plan(
        "S479",
        "The ball's heat capacity m c changes by the net radiated power eps sigma A (T^4 - Ts^4); separating variables and integrating from the first temperature to the second gives the "
        "time in closed form with a logarithm and an arctangent. Find the volume, the mass, the area, then the time.",
        {"V": ("Volume of the ball, V = 4 pi r^3/3", "The ball is a sphere, and the volume of a sphere is four thirds pi times the cube of its radius."),
         "m": ("Mass of the ball, m = rho V", "The ball is solid and of one density, so its mass is the density times its volume."),
         "A": ("Surface area of the ball, A = 4 pi r^2", "The ball is a sphere, and its surface area is four pi times the square of the radius."),
         "t": ("Cooling time, t = m c/(eps sigma A) times the integral of dT/(T^4 - Ts^4)",
               "The integral of dT/(T^4 - a^4) is ln((T - a)/(T + a))/(4 a^3) - arctan(T/a)/(2 a^3); the time is its value at the first temperature minus that at the second, times m c over eps sigma A.")},
        "A larger ball has more mass per unit of area, so it cools more slowly, in proportion to its radius."),
    "S480": _plan(
        "S480",
        "For two long coaxial grey cylinders the net radiative heat from the outer one to the inner one is sigma A1 (T2^4 - T1^4) divided by 1/e1 + (r1/r2)(1/e2 - 1); that heat boils "
        "nitrogen at the latent heat. Find the area of the inner tube, the geometric factor, the heat, then the mass boiled per hour.",
        {"A1": ("Area of the inner tube, A1 = 2 pi r1 L", "The inner tube is a cylinder of radius r1 and length L."),
         "F": ("Geometric factor, F = 1/e1 + (r1/r2)(1/e2 - 1)", "The two surface resistances and the geometry of coaxial cylinders combine in this factor."),
         "Q": ("Heat from radiation, Q = sigma A1 (T2^4 - T1^4)/F", "The black-body exchange is sigma A1 (T2^4 - T1^4), reduced by the factor F for grey surfaces."),
         "md": ("Mass of nitrogen boiled per hour, md = Q/Lv", "All the heat boils nitrogen at the latent heat Lv; the result is converted to grams per hour.")},
        "A longer line has more surface and leaks heat in proportion to its length."),
}
