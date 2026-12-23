"""M500 phase 4, batch b27: five new DECOY-v2 structures S661 to S665 in thermodynamics (the heat that an ideal gas takes from a water bath when it expands slowly at constant temperature to a stop, the heat that a freezer removes to turn the water in a tray into ice, the power that holds a copper sphere warm inside a spherical layer of lagging, the temperature of a selective disc that a lamp heats in an evacuated chamber, and the heat that a model engine tuned for its greatest power takes from its hot bath), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b26.py`: a typed graph of input and computed nodes, an independently coded numeric solver (the pressure of the gas integrated over the length of the gas column; the heat of cooling integrated over the temperature of the water, plus the latent heat; the thermal resistance of the spherical shell integrated over its radius; the balance of absorbed and radiated power solved for the temperature by bracketing; the power of the engine maximised by a root of its derivative at high precision), four numeric instantiations and a relevant edit that moves the answer.

Every answer-deciding condition (an ideal gas drawn out so slowly that it stays in equilibrium with the bath, no supercooling and a tray of negligible heat capacity, radial steady conduction with the outer surface of the lagging at the room temperature, a small disc with one insulated face under a lamp that radiates equally in all directions, a reversible cycle between two heat exchangers of stated conductance, every constant and its value, every unit conversion) is stated in the problem text, and every numeral of the text is an input of the graph.

Thermodynamics is the topic: gas processes, calorimetry and phase change, conduction and insulation, radiation balance, heat engines. Every quantity that an R sentence changes belongs to an apparatus of a laboratory that can be changed and changed back on the same object (the stop of a cylinder, the water in a tray, the lagging of a vessel, the rail position of a lamp, the thermostat of a hot bath).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S661, S662 introductory (two relations); S663 intermediate (three relations); S664, S665 upper-university (four relations).

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math

import mpmath as mp
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    power, length, kelvin = dm.UNITS["W"].dim, dm.UNITS["m"].dim, dm.UNITS["K"].dim
    extra = (("W/K", power / kelvin, 1.0),
             ("nW/(m^2*K^4)", power / length ** 2 / kelvin ** 4, 1e-9))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_isothermal_heat(n, t, ell0, ellf, rg):
    # The gas does work p dV on the piston; with p = n R T / V and V proportional to the length x of the gas column, the work is the integral of n R T dx / x from the
    # starting length to the stop. The energy of an ideal gas does not change at constant temperature, so the heat taken in equals that work.
    work, _ = quad(lambda x: n * rg * t / x, ell0, ellf, epsabs=1e-30, epsrel=1e-13)
    return float(work)


def _solve_freezing_heat(m, dt, cw, lh):
    # The heat of cooling is the integral of m c dT over the temperature of the water from its starting value down to the freezing point; the latent heat is then
    # taken out of all of it at the freezing point.
    cooling, _ = quad(lambda temp: m * cw, 0.0, dt, epsabs=1e-30, epsrel=1e-13)
    return float(cooling + m * lh)


def _solve_sphere_power(r1, thick, k, t1, t2):
    # The thermal resistance of the shell is the sum of the resistances dr / (4 pi k r^2) of thin spherical shells, integrated from the vessel to the outside of the
    # lagging; the heat flow is the temperature difference over that resistance.
    resistance, _ = quad(lambda r: 1.0 / (4.0 * math.pi * k * r * r), r1, r1 + thick, epsabs=1e-30, epsrel=1e-13)
    return float((t1 - t2) / resistance)


def _solve_disc_temperature(p, d, th, alpha, eps, tw, sigma):
    # The irradiance of the lamp on a surface at right angles to its rays, the component of it normal to the face, and the temperature at which the net thermal
    # radiation of the face, eps sigma (T^4 - Tw^4), balances the absorbed light, found by bracketing.
    absorbed = alpha * (p / (4.0 * math.pi * d * d)) * math.cos(th)
    return float(brentq(lambda temp: eps * sigma * (temp ** 4 - tw ** 4) - absorbed, tw, 3000.0, xtol=1e-12, rtol=1e-14))


def _solve_engine_heat(th, tc, kh, kc):
    # The engine takes heat Kh (Th - T1) at the temperature T1 of its fluid; the reversibility Qh/T1 = Qc/T2 fixes the cold-side temperature T2 for each T1,
    # and the power Qh - Qc is maximised over T1 by a root of its derivative at high precision. The heat taken in is then Kh (Th - T1).
    def power(t1):
        a = kh * (th - t1) / t1
        t2 = kc * tc / (kc - a)
        return kh * (th - t1) - kc * (t2 - tc)

    lo, hi = kh * th / (kh + kc) * (1.0 + 1e-6), th * (1.0 - 1e-6)
    guess = float(minimize_scalar(lambda x: -power(x), bounds=(lo, hi), method="bounded", options={"xatol": 1e-10}).x)
    mp.mp.dps = 40

    def power_mp(t1):
        a = mp.mpf(kh) * (mp.mpf(th) - t1) / t1
        t2 = mp.mpf(kc) * mp.mpf(tc) / (mp.mpf(kc) - a)
        return mp.mpf(kh) * (mp.mpf(th) - t1) - mp.mpf(kc) * (t2 - mp.mpf(tc))

    t1_best = mp.findroot(lambda x: mp.diff(power_mp, x), mp.mpf(guess))
    return float(mp.mpf(kh) * (mp.mpf(th) - t1_best))


# --- structures ---------------------------------------------------------------------------------------------------------------


def s661_heat_taken_by_a_gas_expanding_slowly_at_constant_temperature_to_a_stop() -> Structure:
    return Structure(
        "S661", "Heat that an ideal gas takes in from a water bath while a piston is drawn out slowly to a stop", "thermodynamics",
        "ideal_gas_isothermal_expansion_heat_n_r_t_ln_length_ratio_stop_moved_out",
        (_in("n", "amount", "mol", "amount of the ideal gas in the cylinder", 0.150, (0.05, 0.4)),
         _in("T", "temperature", "K", "temperature of the water bath and of the gas", 310.0, (290.0, 350.0)),
         _in("L0", "length", "cm", "length of the gas column when the piston is at its starting position", 14.0, (8.0, 20.0)),
         _in("Lf", "length", "cm", "length of the gas column when the piston touches the stop, with the stop where it stands when today's session begins", 30.0, (20.0, 50.0)),
         _in("Rg", "gas_constant", "J/(mol*K)", "gas constant, a stated constant", 8.314, (8.3, 8.33), provenance="assumed"),
         _co("rt", "dimensionless", "1", "ratio of the final to the starting volume of the gas", "Lf/L0"),
         _co("Q", "energy", "J", "heat that the gas takes in from the bath while the piston is drawn to the stop", "n*Rg*T*log(rt)")),
        "Q",
        (Assumption("A-ideal", "The gas is an ideal gas whose energy depends on its temperature only, so that its energy does not change while its temperature does not change; the stated gas constant is used.", "modelling", ("n", "Rg")),
         Assumption("A-isothermal", "The piston moves without friction and so slowly that the gas stays in equilibrium at the temperature of the bath and at one uniform pressure all the time; the cross-section of the cylinder is uniform, so that the volume of the gas is proportional to the length of the gas column, and the heat the gas takes in equals the work it does on the piston.", "boundary_condition", ("T", "L0", "Lf"))),
        _spec("A cylinder of uniform cross-section stands in a large water bath whose temperature is T = {T} K and does not change, and the gas inside the cylinder is in thermal equilibrium with the bath. "
              "The cylinder holds n = {n} mol of an ideal gas, closed in by a light, gas-tight piston that moves without friction, and the energy of an ideal gas depends only on its temperature. "
              "The gas constant is R = {Rg} J per mole per kelvin. "
              "The piston is drawn out slowly by hand until it meets a stop, starting from the position at which the gas column, the length of gas from the closed end of the cylinder to the piston, is {L0} cm long; it is drawn so slowly that the gas stays in equilibrium at the temperature of the bath all the time. "
              "A centimetre is a hundredth of a metre. When today's session begins, the stop is placed so that the gas column is {Lf} cm long when the piston touches it, and the piston has not yet been drawn out.",
              "How much heat does the gas take in from the water bath while the piston is drawn out to the stop, counting the stop at the place where it is while the piston is drawn?",
              "heat that the gas takes in from the water bath", "J",
              "A separate gas B in another cylinder has taken in {v} {u}, but it is unrelated to this gas.",
              "A reference gas B has taken in {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the expansion.", "W", equivalent="kJ",
              formats={"T": ".4g", "n": ".3g", "L0": ".4g", "Lf": ".4g", "Rg": ".4g"}),
        ("Lf", 1.3), _solve_isothermal_heat, 5,
        "the work of the gas on the piston as the integral of n R T dx over x along the gas column, from the starting length to the stop, instead of the closed product n R T ln of the length ratio",
        solver_rel_tol=1e-9,
        instances=({"n": 0.150, "T": 310.0, "L0": 14.0, "Lf": 30.0, "Rg": 8.314},
                   {"n": 0.120, "T": 300.0, "L0": 10.0, "Lf": 24.0, "Rg": 8.314},
                   {"n": 0.200, "T": 320.0, "L0": 16.0, "Lf": 36.0, "Rg": 8.314},
                   {"n": 0.100, "T": 295.0, "L0": 12.0, "Lf": 28.0, "Rg": 8.314}))


def s662_heat_removed_from_the_water_in_a_tray_to_freeze_it_in_a_freezer() -> Structure:
    return Structure(
        "S662", "Heat that a laboratory freezer must remove to turn the water in a tray into ice at its freezing point", "thermodynamics",
        "water_cooled_to_freezing_point_then_frozen_sensible_plus_latent_heat_water_added",
        (_in("m", "mass", "kg", "mass of the water in the tray when today's session begins", 0.400, (0.2, 0.8)),
         _in("dT", "temperature", "K", "excess of the temperature of the water above its freezing point", 17.5, (10.0, 25.0)),
         _in("cw", "specific_heat", "J/(kg*K)", "specific heat capacity of liquid water, a stated constant", 4186.0, (4100.0, 4250.0), provenance="assumed"),
         _in("Lh", "specific_latent_heat", "kJ/kg", "latent heat of fusion of ice, a stated constant", 334.0, (330.0, 336.0), provenance="assumed"),
         _co("Qs", "energy", "kJ", "heat that the water gives up in cooling to its freezing point", "m*cw*dT"),
         _co("Q", "energy", "kJ", "heat that the freezer removes in turning all the water into ice at the freezing point", "Qs + m*Lh")),
        "Q",
        (Assumption("A-water", "All the water is at one temperature at the start, the specific heat capacity of liquid water is a constant between that temperature and the freezing point, the water does not supercool, and all of it freezes at the freezing point; the tray takes up no heat and no heat is exchanged except the heat that the freezer removes.", "boundary_condition", ("m", "dT", "cw")),
         Assumption("A-latent", "The latent heat of fusion has the stated value and is the heat released by one kilogram of water that freezes at the freezing point; the ice formed stays at the freezing point.", "modelling", ("Lh",))),
        _spec("A shallow tray of thin plastic, whose own heat capacity is negligible, stands on the shelf of a laboratory freezer and holds water of mass m = {m} kg when today's session begins. "
              "All the water in the tray is at one temperature, {dT} K above its freezing point. "
              "When the freezer door is closed, the freezer cools the water until all of it has become ice at the freezing point; the water does not supercool, and the only heat that the water and the ice give up is the heat that the freezer removes. "
              "The specific heat capacity of liquid water is {cw} J/(kg·K), the same at every temperature between the starting temperature and the freezing point, and the latent heat of fusion of ice is {Lh} kJ/kg. "
              "A kilojoule is a thousand joules. The freezer door is open, and the cooling has not begun.",
              "How much heat must the freezer remove from the water in the tray to turn all of it into ice at its freezing point, counting the water in the tray as it is when the door is closed?",
              "heat that the freezer must remove from the water in the tray", "kJ",
              "A separate tray B in another freezer gave up {v} {u}, but it is unrelated to this tray.",
              "A reference tray B gave up {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the freezing.", "W", equivalent="J",
              formats={"m": ".3g", "dT": ".3g", "cw": ".4g", "Lh": ".4g"}),
        ("m", 1.3), _solve_freezing_heat, 4,
        "the heat of cooling as the integral of m c dT over the temperature of the water down to the freezing point, plus the latent heat of the whole mass, instead of the closed sum m c dT + m L",
        solver_rel_tol=1e-9,
        instances=({"m": 0.400, "dT": 17.5, "cw": 4186.0, "Lh": 334.0},
                   {"m": 0.350, "dT": 20.0, "cw": 4186.0, "Lh": 334.0},
                   {"m": 0.500, "dT": 15.0, "cw": 4186.0, "Lh": 334.0},
                   {"m": 0.300, "dT": 22.5, "cw": 4186.0, "Lh": 334.0}))


def s663_power_that_holds_a_copper_sphere_warm_inside_a_spherical_layer_of_lagging() -> Structure:
    return Structure(
        "S663", "Electric power that holds a thin-walled copper sphere at a fixed temperature inside a spherical layer of lagging", "thermodynamics",
        "spherical_shell_steady_conduction_resistance_one_over_r1_minus_one_over_r2_power_lagging_thickened",
        (_in("r1", "length", "cm", "outer radius of the copper sphere", 10.0, (6.0, 15.0)),
         _in("t", "length", "cm", "thickness of the layer of lagging when today's session begins", 4.0, (2.0, 8.0)),
         _in("k", "thermal_conductivity", "W/(m*K)", "thermal conductivity of the lagging", 0.040, (0.02, 0.1)),
         _in("Tv", "temperature", "K", "temperature at which the heater holds the copper wall", 373.0, (340.0, 420.0)),
         _in("Tr", "temperature", "K", "temperature of the room air and of the outer surface of the lagging", 295.0, (285.0, 305.0)),
         _co("r2", "length", "cm", "outer radius of the lagging", "r1 + t"),
         _co("Rth", "thermal_resistance", "K/W", "thermal resistance of the spherical layer of lagging", "(1/r1 - 1/r2)/(4*pi*k)"),
         _co("P", "power", "W", "heat flow through the lagging, equal to the electric power of the heater", "(Tv - Tr)/Rth")),
        "P",
        (Assumption("A-radial", "The heat flows radially through the lagging only, in a steady state; the copper wall is thin and at one uniform temperature, the supports and leads carry no heat, and the lagging is of uniform conductivity and concentric with the sphere.", "boundary_condition", ("r1", "t", "k")),
         Assumption("A-surface", "The outer surface of the lagging is at the temperature of the room air because the surface films are neglected, and a further layer of lagging laid on it is in perfect thermal contact, so that the outer surface of the thicker layer is again at that temperature.", "boundary_condition", ("Tv", "Tr"))),
        _spec("A thin-walled spherical copper vessel has an outer radius of {r1} cm, and an electric heater inside it holds the whole copper wall at one temperature, Tv = {Tv} K, once a steady state has been reached. "
              "The vessel is covered all over by a concentric layer of lagging of uniform thickness, with a thermal conductivity of k = {k} W/(m·K), and when today's session begins this layer is {t} cm thick. "
              "The outer surface of the lagging is in good contact with the air of the room, and the films of air on it are neglected, so that this outer surface is at the temperature of the room air, Tr = {Tr} K. "
              "The heat flows radially through the lagging only, and the heater supplies all of it: the supports of the vessel and the leads of the heater carry no heat. "
              "A centimetre is a hundredth of a metre. The heater is not yet switched on.",
              "What electric power must the heater supply to hold the copper wall at its temperature in the steady state, counting the lagging at the thickness it has while the heater is on?",
              "electric power that the heater must supply", "W",
              "A separate heater B in another laboratory supplies {v} {u}, but it is unrelated to this vessel.",
              "A reference vessel B needs {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the heating.", "Hz", equivalent="kW",
              formats={"r1": ".4g", "t": ".3g", "k": ".3g", "Tv": ".4g", "Tr": ".4g"}),
        ("t", 1.3), _solve_sphere_power, 5,
        "the thermal resistance as the integral of dr over 4 pi k r^2 across the lagging, instead of the closed difference of the two inverse radii, and the heat flow as the temperature difference over that resistance",
        solver_rel_tol=1e-9,
        instances=({"r1": 10.0, "t": 4.0, "k": 0.040, "Tv": 373.0, "Tr": 295.0},
                   {"r1": 8.0, "t": 3.0, "k": 0.035, "Tv": 363.0, "Tr": 293.0},
                   {"r1": 12.0, "t": 5.0, "k": 0.045, "Tv": 380.0, "Tr": 298.0},
                   {"r1": 9.0, "t": 3.5, "k": 0.050, "Tv": 353.0, "Tr": 290.0}))


def s664_temperature_of_a_selective_disc_that_a_lamp_heats_in_an_evacuated_chamber() -> Structure:
    return Structure(
        "S664", "Steady temperature of a small disc with a selective front face that a lamp heats in an evacuated chamber with cold walls", "thermodynamics",
        "radiation_balance_absorbed_light_cos_incidence_against_net_emission_to_black_walls_lamp_drawn_back",
        (_in("P", "power", "W", "power of the light that the lamp sends out equally in all directions", 150.0, (80.0, 300.0)),
         _in("d", "length", "cm", "distance from the lamp to the disc when today's session begins", 40.0, (25.0, 70.0)),
         _in("th", "angle", "deg", "angle between the line from the lamp to the disc and the normal to the front face of the disc", 30.0, (15.0, 45.0)),
         _in("alpha", "absorptivity", "1", "fraction of the light of the lamp that the front face of the disc absorbs", 0.90, (0.8, 0.95)),
         _in("eps", "emissivity", "1", "emissivity of the front face for thermal radiation, equal to its absorptivity for that radiation", 0.15, (0.08, 0.3)),
         _in("Tw", "temperature", "K", "temperature of the walls of the chamber", 295.0, (285.0, 305.0)),
         _in("sigma", "stefan_boltzmann_constant", "nW/(m^2*K^4)", "Stefan-Boltzmann constant, a stated constant", 56.7, (56.0, 57.5), provenance="assumed"),
         _co("G", "irradiance", "W/m^2", "irradiance of the light of the lamp on a surface at right angles to its rays at the disc", "P/(4*pi*d**2)"),
         _co("Gn", "irradiance", "W/m^2", "component of that irradiance normal to the front face of the disc", "G*cos(th)"),
         _co("qa", "irradiance", "W/m^2", "power of the light that the front face absorbs for each square metre", "alpha*Gn"),
         _co("T", "temperature", "K", "steady temperature of the disc", "(Tw**4 + qa/(eps*sigma))**(1/4)")),
        "T",
        (Assumption("A-balance", "In the steady state the light absorbed by the front face equals the net thermal radiation of that face, eps sigma (T^4 - Tw^4), because the back face and the edge are insulated, the chamber is evacuated and the thread carries no heat; the disc is at one uniform temperature.", "boundary_condition", ("eps", "Tw", "sigma")),
         Assumption("A-lamp", "The lamp radiates the stated power of light equally in all directions and nothing else; the disc is so small compared with its distance from the lamp that the irradiance is uniform over it, and the black walls absorb all the radiation that reaches them, so that no light returns from them; the lamp slides on a rail along the line to the disc, so that the angle of incidence does not change.", "boundary_condition", ("P", "d", "th", "alpha"))),
        _spec("A small thin disc of metal sheet hangs on a fine thread in a chamber that has been evacuated. "
              "The walls of the chamber are black, they absorb all the radiation that reaches them, and a water jacket holds them at the temperature Tw = {Tw} K. "
              "The front face of the disc carries a selective coating, and its back face and its edge are covered with insulation, so that they neither lose nor gain heat; the thread carries no heat. "
              "A small lamp in the chamber sends out light of power P = {P} W equally in all directions and gives out no other radiation, and the front face of the disc absorbs the fraction α = {alpha} of that light. "
              "The disc is so small compared with its distance from the lamp that the irradiance of the light is the same over it, and the lamp, its rail and the thread are so small that they do not change what the disc sees of the walls. "
              "The lamp slides on its rail along the line to the disc, and this line makes the angle θ = {th} degrees with the normal to the front face of the disc. "
              "For thermal radiation the front face has the emissivity ε = {eps}, and the same absorptivity ε. "
              "The Stefan-Boltzmann constant is σ = {sigma} nW per square metre per kelvin to the fourth power. "
              "A centimetre is a hundredth of a metre. When today's session begins, the lamp is {d} cm from the disc, and the lamp is switched off and has not yet been lit.",
              "What temperature does the disc reach once a steady state has been reached with the lamp lit, counting the lamp at the distance from the disc that it has while it is lit?",
              "steady temperature that the disc reaches", "K",
              "A separate disc B in another chamber has reached {v} {u}, but it is unrelated to this disc.",
              "A reference disc B has reached {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the heating.", "W", equivalent=None,
              formats={"Tw": ".4g", "P": ".4g", "alpha": ".3g", "d": ".4g", "th": ".3g", "eps": ".3g", "sigma": ".4g"}),
        ("d", 1.3), _solve_disc_temperature, 7,
        "the irradiance of the lamp at the distance, its component normal to the face, and the temperature as the root of the balance of absorbed light and net thermal radiation found by bracketing, instead of the closed fourth root",
        solver_rel_tol=1e-9,
        instances=({"P": 150.0, "d": 40.0, "th": 30.0, "alpha": 0.90, "eps": 0.15, "Tw": 295.0, "sigma": 56.7},
                   {"P": 120.0, "d": 35.0, "th": 25.0, "alpha": 0.88, "eps": 0.12, "Tw": 293.0, "sigma": 56.7},
                   {"P": 200.0, "d": 50.0, "th": 35.0, "alpha": 0.92, "eps": 0.18, "Tw": 297.0, "sigma": 56.7},
                   {"P": 100.0, "d": 30.0, "th": 20.0, "alpha": 0.85, "eps": 0.10, "Tw": 290.0, "sigma": 56.7}))


def s665_heat_taken_from_the_hot_bath_by_a_model_engine_tuned_for_its_greatest_power() -> Structure:
    return Structure(
        "S665", "Heat taken each second from the hot bath by a model heat engine with two finite heat exchangers, adjusted for its greatest power", "thermodynamics",
        "endoreversible_engine_two_conductances_maximum_power_series_conductance_heat_drawn_hot_bath_warmed",
        (_in("Th", "temperature", "K", "temperature at which the thermostat keeps the hot bath when today's session begins", 450.0, (400.0, 520.0)),
         _in("Tc", "temperature", "K", "temperature of the cold bath", 300.0, (280.0, 330.0)),
         _in("Kh", "thermal_conductance", "W/K", "conductance of the hot heat exchanger", 2.0, (1.0, 5.0)),
         _in("Kc", "thermal_conductance", "W/K", "conductance of the cold heat exchanger", 3.0, (1.0, 5.0)),
         _co("Ks", "thermal_conductance", "W/K", "conductance of the two heat exchangers in series", "Kh*Kc/(Kh + Kc)"),
         _co("Pm", "power", "W", "greatest power output of the engine", "Ks*(sqrt(Th) - sqrt(Tc))**2"),
         _co("eta", "efficiency", "1", "efficiency of the engine at its greatest power", "1 - sqrt(Tc/Th)"),
         _co("Qh", "power", "W", "heat taken in from the hot bath each second at the greatest power", "Pm/eta")),
        "Qh",
        (Assumption("A-exchangers", "Averaged over a cycle, heat flows into the working fluid at the rate Kh (Th - Ta) and out of it at the rate Kc (Tb - Tc), with Ta and Tb the temperatures of the fluid while it takes in and gives up heat; there is no other heat flow between the baths, and the baths keep their temperatures.", "boundary_condition", ("Th", "Tc", "Kh", "Kc")),
         Assumption("A-reversible", "Inside the engine the cycle is reversible, so that the heat taken in divided by Ta equals the heat rejected divided by Tb, and the engine is run steadily at the temperatures Ta and Tb at which its power output, the heat taken in minus the heat rejected, is greatest.", "modelling", ("Th", "Tc"))),
        _spec("A small model heat engine runs steadily between a hot bath and a cold bath, each of which is large enough that its temperature does not change while the engine runs. "
              "A thermostat keeps the hot bath at the temperature Th = {Th} K when today's session begins, and the cold bath is at Tc = {Tc} K. "
              "Heat passes from the hot bath into the working fluid of the engine through a hot heat exchanger, and from the working fluid into the cold bath through a cold heat exchanger, and no heat passes between the baths in any other way. "
              "Averaged over a cycle, heat flows into the working fluid from the hot bath at the rate Kh (Th − Ta), where Ta is the temperature of the working fluid while it takes in heat and Kh = {Kh} W/K, "
              "and heat flows out of the working fluid into the cold bath at the rate Kc (Tb − Tc), where Tb is the temperature of the working fluid while it gives up heat and Kc = {Kc} W/K. "
              "Inside the engine the cycle is reversible, with no friction and no heat flow across a finite temperature difference, so that the heat taken in per cycle divided by Ta equals the heat rejected per cycle divided by Tb. "
              "The power output of the engine is the rate at which it takes in heat minus the rate at which it gives up heat, and the engine is adjusted to the temperatures Ta and Tb at which this power output is greatest. "
              "The engine is not yet running.",
              "How much heat does the engine take in from the hot bath each second when it is adjusted for its greatest power output, counting the hot bath at the temperature it has while the engine runs?",
              "heat that the engine takes in from the hot bath each second", "W",
              "A separate engine B in another laboratory takes in {v} {u}, but it is unrelated to this engine.",
              "A reference engine B takes in {v} {u}.",
              "A separate lamp B flickers at {v} {u}, but it plays no part in the engine.", "Hz", equivalent="kW",
              formats={"Th": ".4g", "Tc": ".4g", "Kh": ".3g", "Kc": ".3g"}),
        ("Th", 1.1), _solve_engine_heat, 4,
        "the power of the engine maximised over the temperature of the working fluid on the hot side, with the cold-side temperature from the reversibility condition, as a root of the derivative of the power found at high precision, and the heat taken in as Kh (Th - Ta) at that temperature, instead of the closed series conductance and the efficiency at greatest power",
        solver_rel_tol=1e-8,
        instances=({"Th": 450.0, "Tc": 300.0, "Kh": 2.0, "Kc": 3.0},
                   {"Th": 480.0, "Tc": 310.0, "Kh": 1.5, "Kc": 2.5},
                   {"Th": 420.0, "Tc": 290.0, "Kh": 3.0, "Kc": 2.0},
                   {"Th": 500.0, "Tc": 320.0, "Kh": 2.5, "Kc": 4.0}))


ALL = (s661_heat_taken_by_a_gas_expanding_slowly_at_constant_temperature_to_a_stop, s662_heat_removed_from_the_water_in_a_tray_to_freeze_it_in_a_freezer,
       s663_power_that_holds_a_copper_sphere_warm_inside_a_spherical_layer_of_lagging, s664_temperature_of_a_selective_disc_that_a_lamp_heats_in_an_evacuated_chamber,
       s665_heat_taken_from_the_hot_bath_by_a_model_engine_tuned_for_its_greatest_power)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S661": "introductory", "S662": "introductory", "S663": "intermediate", "S664": "upper-university", "S665": "upper-university",
}


# --- gold solution plans ----------------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S661": _plan(
        "S661",
        "At constant temperature the energy of an ideal gas does not change, so the heat that the gas takes in equals the work it does on the piston, n R T times the natural logarithm of the ratio of the volumes. Find the volume ratio from the lengths of the gas column, then the heat.",
        {"rt": ("Volume ratio, final over starting length of the gas column, Lf/L0", "The cross-section is uniform, so the volume of the gas is proportional to the length of the gas column."),
         "Q": ("Heat taken in, n R T ln(ratio)", "The work of the gas on the slowly moving piston is the integral of p dV with p = n R T/V, and the heat equals that work because the energy of the gas does not change.")},
        "About 295 J for 0.15 mol at 310 K that expands to a little more than twice its volume."),
    "S662": _plan(
        "S662",
        "The freezer removes the heat that the water gives up in cooling to its freezing point and then the latent heat of all of it. Find the heat of cooling, then the total.",
        {"Qs": ("Heat of cooling the water to its freezing point, m c dT", "The water cools through dT with a constant specific heat capacity, and the tray takes up no heat."),
         "Q": ("Total heat removed, m c dT + m L", "All of the water then freezes at the freezing point, which releases the latent heat of fusion of its whole mass.")},
        "About 163 kJ for 0.4 kg: the latent heat is about four and a half times the heat of cooling."),
    "S663": _plan(
        "S663",
        "Steady radial conduction through the spherical layer of lagging has the thermal resistance (1/r1 - 1/r2)/(4 pi k); the heater supplies the temperature difference divided by that resistance. Find the outer radius of the lagging, the resistance, then the power.",
        {"r2": ("Outer radius of the lagging, r1 + t", "The lagging is concentric with the sphere and of the thickness t."),
         "Rth": ("Thermal resistance of the shell, (1/r1 - 1/r2)/(4 pi k)", "A thin spherical shell of thickness dr has the resistance dr/(4 pi k r^2), and the resistances of the shells add in series."),
         "P": ("Heat flow through the lagging, (Tv - Tr)/Rth", "In the steady state the heat that flows through the lagging equals the power of the heater, the temperature difference being the same across every shell added together.")},
        "About 14 W for a copper sphere at 373 K in a 4 cm layer of lagging in a 295 K room."),
    "S664": _plan(
        "S664",
        "In the steady state the light that the front face absorbs equals the net thermal radiation of that face, eps sigma (T^4 - Tw^4), because the other surfaces are insulated. Find the irradiance of the lamp, its normal component, the absorbed power for each square metre, then the temperature.",
        {"G": ("Irradiance at the disc, P/(4 pi d^2)", "The lamp radiates equally in all directions, so its power spreads over a sphere of radius d."),
         "Gn": ("Normal component, G cos(theta)", "The light falls at the angle theta to the normal of the face, so the power per unit area of the face is the irradiance times the cosine."),
         "qa": ("Absorbed power per square metre, alpha G cos(theta)", "The front face absorbs the fraction alpha of that light."),
         "T": ("Temperature, (Tw^4 + qa/(eps sigma))^(1/4)", "The front face radiates eps sigma T^4 and absorbs eps sigma Tw^4 from the black walls at the temperature Tw; balancing that net radiation against the absorbed light gives the fourth power of T.")},
        "About 346 K for 150 W at 40 cm: the disc is about 50 K above the walls."),
    "S665": _plan(
        "S665",
        "Maximising the power of an engine whose heat exchangers have the conductances Kh and Kc, with a reversible cycle between them, gives the power Kh Kc/(Kh + Kc) times (sqrt(Th) - sqrt(Tc))^2 and the efficiency 1 - sqrt(Tc/Th); the heat taken in is the power over the efficiency. Find the series conductance, the greatest power, the efficiency, then the heat.",
        {"Ks": ("Series conductance, Kh Kc/(Kh + Kc)", "The heat that passes from the hot bath to the cold bath passes through both exchangers one after the other, so their resistances add."),
         "Pm": ("Greatest power, Ks (sqrt(Th) - sqrt(Tc))^2", "Setting the derivative of the power of the engine with respect to the temperature of the fluid on the hot side to zero gives this greatest power."),
         "eta": ("Efficiency at greatest power, 1 - sqrt(Tc/Th)", "At the temperatures of greatest power the reversible cycle between Ta and Tb has the efficiency 1 - sqrt(Tc/Th)."),
         "Qh": ("Heat taken in each second, Pm/eta", "The power output is the efficiency times the rate at which the engine takes in heat.")},
        "About 99 W for a power of about 18 W at an efficiency of about 18 per cent."),
}
