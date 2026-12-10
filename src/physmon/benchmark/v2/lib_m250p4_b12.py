"""M500 phase 4, batch b12: ten new DECOY-v2 structures S511 to S520 in fluids (the pressure that a layer of oil and a layer of water produce on the bottom of a tank, the freeboard of a loaded barge, the level of the water in a cylinder when a
block floats in it, the length of the mercury column of a tilted barometer, the centre of pressure of a circular window, the height of the meniscus of water in a narrow tube above the bottom of a dish, the reading of an inclined well-type manometer,
the depth at which a Cartesian diver is neutrally buoyant, the rise of the mercury in one limb of a U-tube after water is poured into the other, and the force needed to lift a wire ring out of water), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b11.py`: a typed graph of input and computed nodes, an independently coded numeric solver (a quadrature of the hydrostatic pressure through the two layers;
the draught found by root finding on the balance of weight and buoyancy; the level found from the force of the water on the bottom of the cylinder; the column length found by root finding on the balance of pressures; the second moment of the
pressure over the face of the window by quadrature; the meniscus height found by root finding on the balance of the capillary pressure and the weight of the column; the reading of the manometer found by root finding on the balance of the pressures
with the fall of the level in the cistern; the depth of the diver found by root finding on the balance of weight and buoyancy; the rise of the mercury found by solving the two balances; the pull of the film as a line integral round both edges of
the ring), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (the liquids incompressible and at rest, the layers not mixing, the air pressure acting on the free surface; the barge level, watertight and
floating clear of the bottom of a wide basin; the block floating clear of the bottom with no spill; the tube long enough for a vacuum above the mercury at every tilt and the capillary depression neglected; the window flat, vertical and entirely below the
surface and the air pressing on both faces; the narrow tube, the spherical meniscus, the contact angle and the dish so wide that its level does not change; the zero of the manometer and the pivot of its tube; the isothermal air of the diver and the
depth of the diver compared with its height; the two bores of the U-tube, the boundary of the liquids and the conserved mercury; the film hanging from both edges of a thin ring) and every constant with its value is stated in the base context; the role
quantities of the v2.1 specs are in `roles_m250p4_b12.py`. No numeral appears in a context except as an input node (laws with fractional powers and the numbers in a law are written in words).

Fluids is the topic: hydrostatics, buoyancy, surface tension, capillarity and manometers. The batch avoids the programs of S27 (the absolute pressure at a depth in one liquid), S92 (the string tension that holds a cube under a liquid), S91 (the Venturi meter with
a U-tube manometer), S95 (the hydraulic lift), S235 (the bobbing of a floating cylinder), S311 (the hinged gate), S316 (a cube between two liquid layers), S317 (the mass of a capillary column) and S206 (the rotating tank).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S511, S512, S514 introductory (two relations); S513, S516, S520 intermediate (three relations); S515, S517, S518, S519 upper-university (four or more relations).
Relations (computed nodes): S511 2, S512 2, S513 3, S514 2, S515 5, S516 3, S517 4, S518 4, S519 4, S520 3.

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
    length = dm.UNITS["m"].dim
    extra = (("m^4", length ** 4, 1.0),)
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g9() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_layer_pressure(hw, ho, rhow, rhoo, g):
    # The pressure on the bottom, found by integrating dp/dz = rho(z) g down from the upper surface of the oil through the two layers, the density being a step function of the depth.
    def density(z):
        return rhoo if z < ho else rhow

    return float(quad(lambda z: density(z) * g, 0.0, ho + hw, points=[ho], epsabs=0.0, epsrel=1e-13)[0])


def _solve_barge_freeboard(length, width, height, wh, mc, rho, g):
    # The draught is the root of the balance of the weight of the barge and its cargo and the buoyant force on the submerged box; the freeboard is the height of the hull less the draught.
    draught = brentq(lambda d: rho * g * length * width * d - (wh + mc * g), 0.0, 1.0e3, xtol=1e-16, rtol=1e-14)
    return float(height - draught)


def _solve_cylinder_level(area, h, rho, m):
    # The final depth is the root of the balance on the bottom of the cylinder: the force of the water on the bottom, rho g area y, equals the weight of the water, rho g area h, plus the weight of the block that floats on it.
    g = 9.81
    return float(brentq(lambda y: rho * g * area * y - (rho * g * area * h + m * g), h, 10.0 * h + 1.0, xtol=1e-16, rtol=1e-14))


def _solve_tilted_column(p, rho, g, alpha):
    # The length of the column along the tube is the root of the balance of the pressure of the air on the mercury in the dish and the pressure of the column, whose vertical height is the length times the cosine of the tilt.
    return float(brentq(lambda ell: rho * g * ell * math.cos(alpha) - p, 0.0, 100.0, xtol=1e-15, rtol=1e-14))


def _solve_window_offset(r, yc):
    # The centre of pressure is the pressure-weighted mean depth over the window, the pressure rho g y being integrated over strips of the disc; a reference density of one thousand kilograms per cubic metre cancels in the ratio.
    rho, g = 1000.0, 9.81

    def width(s):
        return 2.0 * math.sqrt(max(r * r - s * s, 0.0))

    force = quad(lambda s: rho * g * (yc + s) * width(s), -r, r, epsabs=0.0, epsrel=1e-13)[0]
    moment = quad(lambda s: rho * g * (yc + s) ** 2 * width(s), -r, r, epsabs=0.0, epsrel=1e-13)[0]
    return float(moment / force - yc)


def _solve_meniscus_height(d, r, sigma, theta, rho, g):
    # The height of the lowest point of the meniscus above the free surface is the root of the balance of the pressure difference across the spherical cap, 2 sigma cos(theta)/r, and the weight of the column per unit area.
    rise = brentq(lambda h: rho * g * h - 2.0 * sigma * math.cos(theta) / r, 0.0, 10.0, xtol=1e-16, rtol=1e-14)
    return float(d + rise)


def _solve_manometer_reading(dp, dc, dt, alpha, rho, g):
    # The reading is the root of the balance of the gauge pressure and the head of the oil: the rise of the oil in the tube, ell sin(alpha), plus the fall of the level in the cistern, ell times the ratio of the two areas.
    ratio = (dt / dc) ** 2
    return float(brentq(lambda ell: rho * g * (ell * math.sin(alpha) + ell * ratio) - dp, 0.0, 100.0, xtol=1e-15, rtol=1e-14))


def _solve_diver_depth(v0, vg, m, rho, p0, g):
    # The depth is the root of the balance of the weight of the diver and the buoyant force on the glass and the air, whose volume at the depth follows from Boyle's law at the pressure p0 + rho g h.
    def residual(h):
        return rho * g * (vg + p0 * v0 / (p0 + rho * g * h)) - m * g

    return float(brentq(residual, 0.0, 1.0e4, xtol=1e-14, rtol=1e-14))


def _solve_mercury_rise(dl, dr, d, rhow, rhoh, g):
    # The rise in the right limb is found from the two balances: the mercury lost from the left limb, which falls by xl, equals that gained in the right limb, which rises by xr, and the pressure of the water column
    # equals that of the mercury xl + xr high.
    ratio = (dr / dl) ** 2

    def residual(xr):
        xl = ratio * xr
        return rhoh * g * (xl + xr) - rhow * g * d

    return float(brentq(residual, 0.0, d, xtol=1e-16, rtol=1e-14))


def _solve_ring_force(radius, wr, ml, sigma, g):
    # The pull of the film is the line integral of sigma over the inner and the outer edge, each a circle of the radius of the ring, added to the weight of the ring and the cup.
    pull = 2.0 * quad(lambda phi: sigma * radius, 0.0, 2.0 * math.pi, epsabs=0.0, epsrel=1e-13)[0]
    return float(wr + ml * g + pull)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s511_layered_tank_bottom_pressure() -> Structure:
    return Structure(
        "S511", "Pressure on the bottom of a tank from a layer of oil on a layer of water", "fluids",
        "hydrostatic_gauge_pressure_on_tank_bottom_two_immiscible_layers_oil_on_water_oil_deepened",
        (_in("hw", "length", "cm", "depth of the water above the bottom of the tank", 60.0, (30.0, 100.0)),
         _in("ho", "length", "cm", "depth of the oil layer when today's session begins", 25.0, (10.0, 40.0)),
         _in("rhow", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("rhoo", "density", "kg/m^3", "density of the oil", 850.0, (700.0, 900.0)),
         _g9(),
         _co("po", "pressure", "kPa", "pressure that the oil layer produces at the boundary between the oil and the water", "rhoo*g*ho"),
         _co("p", "pressure", "kPa", "pressure that the two liquids produce on the bottom of the tank, above the air pressure", "po + rhow*g*hw")),
        "p",
        (A_G, Assumption("A-layers", "Both liquids are incompressible and at rest, the oil floating on the water without mixing, the boundary between them flat and horizontal; the pressure at a depth is the sum of the density times g times "
                                     "the thickness of each layer above it, and the air presses on the upper surface of the oil, so that the quantity asked for is the pressure above the air pressure.", "modelling", ("rhow", "rhoo", "hw", "ho")),
         Assumption("A-oil", "A further depth of the same oil at the same temperature, poured onto the layer, lies on top of it and the liquids come to rest again, the depth of the water staying what it is.", "boundary_condition", ("ho",))),
        _spec("A tall open tank has vertical straight walls and a flat horizontal bottom. It holds water of density {rhow} kg/m³ to a depth of {hw} cm above the bottom. When today's session begins a layer of oil of density "
              "{rhoo} kg/m³ floats on the water and is {ho} cm deep. The oil and the water do not mix, the boundary between them is flat and horizontal, both liquids are incompressible and at rest, and the depth of the water "
              "does not change. The air presses on the upper surface of the oil, and the pressure asked for is the pressure that the two liquids alone produce on the bottom of the tank, the amount by which it exceeds "
              "the air pressure. Take g = {g} m/s².",
              "What pressure do the two liquids produce on the bottom of the tank, above the air pressure, counting all the oil in the tank as it stands when the pressure is read?",
              "pressure of the liquids on the bottom of the tank", "kPa",
              "A separate tank B in another laboratory has a pressure of {v} {u} on its bottom, but it is unrelated to this tank.",
              "A reference tank B has a pressure of {v} {u} on its bottom.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pressure.", "W", equivalent="Pa"),
        ("ho", 1.3), _solve_layer_pressure, 5,
        "the hydrostatic gradient dp/dz = rho(z) g integrated down through the oil and then the water, the density being a step function of the depth, instead of the sum of the two products",
        solver_rel_tol=1e-9,
        instances=({"hw": 60.0, "ho": 25.0, "rhow": 998.0, "rhoo": 850.0, "g": 9.81}, {"hw": 80.0, "ho": 18.0, "rhow": 997.0, "rhoo": 790.0, "g": 9.8},
                   {"hw": 45.0, "ho": 30.0, "rhow": 999.0, "rhoo": 880.0, "g": 9.81}, {"hw": 70.0, "ho": 22.0, "rhow": 998.0, "rhoo": 820.0, "g": 9.81}))


def s512_barge_freeboard() -> Structure:
    return Structure(
        "S512", "Height of the deck of a loaded barge above the water of a harbour basin", "fluids",
        "archimedes_floating_box_draught_from_weight_freeboard_height_above_water_cargo_added",
        (_in("L", "length", "m", "length of the barge", 8.0, (5.0, 12.0)),
         _in("W", "length", "m", "width of the barge", 3.0, (2.0, 4.0)),
         _in("H", "length", "m", "height of the hull from keel to deck", 1.2, (0.9, 1.6)),
         _in("Wh", "force", "kN", "weight of the empty hull", 23.5, (14.0, 40.0)),
         _in("mc", "mass", "kg", "mass of the cargo aboard when today's session begins", 5200.0, (3000.0, 8000.0)),
         _in("rho", "density", "kg/m^3", "density of the fresh water of the basin", 998.0, (990.0, 1000.0)),
         _g9(),
         _co("dr", "length", "m", "draught of the barge, the depth of its keel below the water surface", "(Wh/g + mc)/(rho*L*W)"),
         _co("fb", "length", "m", "height of the deck above the water surface", "H - dr")),
        "fb",
        (A_G, Assumption("A-float", "The barge is a watertight rectangular box that floats at rest, upright and level, with its keel clear of the bottom of the basin, so that the weight of the barge and its cargo equals the buoyant force, the weight "
                               "of the water displaced by the part of the box below the surface; the basin is so wide that its water level does not change when the cargo changes.", "modelling", ("Wh", "mc", "rho", "L", "W")),
         Assumption("A-cargo", "A further mass of cargo lies on the deck, above the water, with its weight spread evenly so that the barge stays level and still floats clear of the bottom, and it adds its mass to the cargo.", "boundary_condition", ("mc",))),
        _spec("A flat-bottomed rectangular steel barge is {L} m long, {W} m wide and {H} m high from keel to deck, and its empty hull weighs {Wh} kN. The hull is a closed watertight box, and the barge floats at rest, upright and "
              "level, on fresh water of density {rho} kg/m³ in a wide harbour basin, with its keel clear of the bottom of the basin; the basin is so wide that its water level does not change when the cargo changes. "
              "When today's session begins the cargo aboard has a mass of {mc} kg. The cargo lies on the deck, above the water, with its weight spread evenly so that the barge stays level. Take g = {g} m/s².",
              "How high is the deck above the water surface of the basin, counting all the cargo aboard as it stands when the barge is read?",
              "height of the deck above the water surface", "m",
              "A separate barge B in another harbour has a deck {v} {u} above the water, but it is unrelated to this barge.",
              "A reference barge B has a deck {v} {u} above the water.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the loading.", "W", equivalent="cm", formats={"mc": ".5g"}),
        ("mc", 1.3), _solve_barge_freeboard, 7,
        "the draught found by root finding on the balance of the weight of the barge and its cargo and the buoyant force on the submerged box, instead of the closed-form draught, and the freeboard as the height of the hull less the draught",
        solver_rel_tol=1e-9,
        instances=({"L": 8.0, "W": 3.0, "H": 1.2, "Wh": 23.5, "mc": 5200.0, "rho": 998.0, "g": 9.81}, {"L": 10.0, "W": 3.5, "H": 1.4, "Wh": 34.3, "mc": 7000.0, "rho": 997.0, "g": 9.8},
                   {"L": 6.0, "W": 2.5, "H": 1.0, "Wh": 14.7, "mc": 3000.0, "rho": 999.0, "g": 9.81}, {"L": 9.0, "W": 3.0, "H": 1.3, "Wh": 29.4, "mc": 6500.0, "rho": 998.0, "g": 9.81}))


def s513_block_floating_cylinder_level() -> Structure:
    return Structure(
        "S513", "Depth of the water in a cylinder when a block floats on it", "fluids",
        "archimedes_floating_block_displaced_volume_equals_mass_over_density_level_rise_in_cylinder_water_deepened",
        (_in("A", "area", "cm^2", "inside cross-section of the cylinder", 200.0, (120.0, 300.0)),
         _in("h", "length", "cm", "depth of the water in the cylinder when today's session begins", 30.0, (20.0, 50.0)),
         _in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("m", "mass", "g", "mass of the block", 600.0, (400.0, 800.0)),
         _co("Vd", "volume", "cm^3", "volume of the water that the floating block displaces", "m/rho"),
         _co("Vt", "volume", "cm^3", "volume of the water and the displaced water together, up to the level of the surface", "A*h + Vd"),
         _co("Hf", "length", "cm", "depth of the water in the cylinder with the block floating", "Vt/A")),
        "Hf",
        (Assumption("A-block", "The block is rigid and watertight and floats freely at rest, clear of the bottom and of the walls, with part of it above the water; the weight of the water that it displaces equals its weight, so the volume of water displaced "
                               "is its mass over the density of the water, whatever the volume of the block.", "modelling", ("m", "rho")),
         Assumption("A-water", "A further depth of the same water at the same temperature, poured in before the block is lowered, adds its depth to the depth of the water, the cylinder being of uniform cross-section and no water spilling.", "boundary_condition", ("h", "A"))),
        _spec("A tall transparent cylinder stands upright on a bench, its inside cross-section a uniform {A} cm² from the bottom to the top. When today's session begins it holds water of density {rho} kg/m³ to a depth of {h} cm. "
              "A rigid, watertight block of mass {m} g is then lowered gently onto the surface of the water and floats freely at rest, clear of the bottom and of the walls of the cylinder, with part of it above the water. "
              "No water spills over the top, and the water is at rest and at one constant temperature.",
              "How deep is the water in the cylinder, measured from the bottom to the water surface, once the block floats at rest, counting all the water in the cylinder as it stands then?",
              "depth of the water in the cylinder with the block floating", "cm",
              "A separate cylinder B in another laboratory holds water {v} {u} deep, but it is unrelated to this cylinder.",
              "A reference cylinder B holds water {v} {u} deep.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the floating.", "W", equivalent="mm"),
        ("h", 1.3), _solve_cylinder_level, 4,
        "the level found by root finding on the balance on the bottom of the cylinder, the force of the water on the bottom equal to the weight of the water plus the weight of the block, instead of the displaced volume over the cross-section",
        solver_rel_tol=1e-9,
        instances=({"A": 200.0, "h": 30.0, "rho": 998.0, "m": 600.0}, {"A": 150.0, "h": 25.0, "rho": 997.0, "m": 450.0},
                   {"A": 240.0, "h": 35.0, "rho": 999.0, "m": 720.0}, {"A": 180.0, "h": 28.0, "rho": 998.0, "m": 540.0}))


def s514_tilted_barometer_column() -> Structure:
    return Structure(
        "S514", "Length of the mercury column in a mercury barometer tube that is tilted", "fluids",
        "torricelli_barometer_vertical_height_from_air_pressure_column_length_along_tilted_tube_tilt_increased",
        (_in("p", "pressure", "kPa", "pressure of the air on the mercury in the dish", 101.3, (98.0, 104.0)),
         _in("rho", "density", "kg/m^3", "density of the mercury", 13546.0, (13500.0, 13600.0)),
         _g9(),
         _in("alpha", "angle", "deg", "tilt of the tube from the vertical when today's session begins", 20.0, (10.0, 45.0)),
         _co("hv", "length", "cm", "vertical height of the mercury column above the surface of the mercury in the dish", "p/(rho*g)"),
         _co("ell", "length", "cm", "length of the mercury column measured along the tube", "hv/cos(alpha)")),
        "ell",
        (A_G, Assumption("A-torricelli", "The space above the mercury in the closed tube is a vacuum, the vapour pressure of mercury and the capillary depression being negligible, so the pressure of the air on the mercury in the dish is balanced "
                                         "by the weight of a column of mercury per unit area whose vertical height is p/(rho g), whatever the tilt and the bore; the tube is long enough that the vacuum space remains at every tilt used.", "modelling", ("p", "rho")),
         Assumption("A-tilt", "A further tilt turns the straight tube about its open end, which stays just below the surface of the mercury in the dish, whose level does not change, so the tilt from the vertical is increased by that angle "
                              "and no air enters the tube.", "boundary_condition", ("alpha",))),
        _spec("A glass tube of uniform bore, closed at its upper end, was filled with mercury and inverted with its open end just below the surface of the mercury in a wide dish, whose level therefore does not change. The mercury "
              "has density {rho} kg/m³ and a uniform temperature, and the air presses on the mercury in the dish with a pressure of {p} kPa. The space above the mercury in the tube is a vacuum, because the vapour pressure "
              "of mercury is negligible, and the capillary depression of the mercury in the tube is neglected. The tube is long enough that a vacuum space remains above the mercury at every tilt used here. When today's session begins the "
              "straight tube is held tilted at {alpha}° from the vertical, in a vertical plane, and it turns about its open end, which stays just below the surface of the mercury in the dish. Take g = {g} m/s².",
              "How long is the column of mercury in the tube, measured along the tube from the surface of the mercury in the dish up to the top of the column, with the tilt as it stands when the column is read?",
              "length of the mercury column along the tube", "cm",
              "A separate barometer B in another laboratory has a column {v} {u} long, but it is unrelated to this barometer.",
              "A reference barometer B has a column {v} {u} long.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="mm", formats={"rho": ".5g"}),
        ("alpha", 1.5), _solve_tilted_column, 4,
        "the length found by root finding on the balance of the pressure of the air and the pressure of the column, whose vertical height is the length times the cosine of the tilt, instead of the closed form p/(rho g cos(alpha))",
        solver_rel_tol=1e-9,
        instances=({"p": 101.3, "rho": 13546.0, "g": 9.81, "alpha": 20.0}, {"p": 99.8, "rho": 13540.0, "g": 9.81, "alpha": 15.0},
                   {"p": 102.6, "rho": 13550.0, "g": 9.8, "alpha": 25.0}, {"p": 100.4, "rho": 13545.0, "g": 9.81, "alpha": 18.0}))


def s515_window_centre_of_pressure() -> Structure:
    return Structure(
        "S515", "Distance of the centre of pressure below the centre of a circular window in the wall of a tank", "fluids",
        "hydrostatic_centre_of_pressure_vertical_circular_window_second_moment_parallel_axis_liquid_level_raised",
        (_in("r", "length", "cm", "radius of the window", 50.0, (30.0, 70.0)),
         _in("yc", "length", "m", "depth of the centre of the window below the free surface when today's session begins", 1.1, (0.9, 2.0)),
         _co("A", "area", "m^2", "area of the window", "pi*r**2"),
         _co("Ic", "second_moment_area", "m^4", "second moment of the area of the window about its horizontal diameter", "pi*r**4/4"),
         _co("Is", "second_moment_area", "m^4", "second moment of the area of the window about the line of the free surface", "Ic + A*yc**2"),
         _co("yp", "length", "m", "depth of the centre of pressure below the free surface", "Is/(A*yc)"),
         _co("off", "length", "cm", "distance of the centre of pressure below the centre of the window", "yp - yc")),
        "off",
        (Assumption("A-pressure", "The liquid has a uniform density and is incompressible and at rest, the air pressing equally on the free surface and on the outer face of the window, so that the force on a strip of the window at the depth y is "
                                  "rho g y times its area; the resultant of these forces acts at the depth Is/(A yc), the second moment of the area about the line of the free surface over the first moment, in which rho g cancels.", "modelling", ("r", "yc")),
         Assumption("A-level", "More of the same liquid, let into the tank at the same temperature, lifts the free surface above the fixed window, which stays entirely below it, by the stated height, and the liquid comes to rest, so the depth of the centre "
                               "of the window increases by that height.", "boundary_condition", ("yc",))),
        _spec("A flat circular window of radius {r} cm is set in a vertical side of a tall tank of liquid of uniform density, with the plane of the window vertical. The tank has straight vertical sides and a uniform cross-section. The liquid is incompressible and at rest, and the window is entirely below its "
              "free surface. When today's session begins the centre of the window is {yc} m below the free surface of the liquid. The air presses equally on the free surface of the liquid and on the outer face of the window, "
              "so that only the pressure due to the liquid counts, and the window is rigid.",
              "How far below the centre of the window, measured down the plane of the window, does the single resultant force of the liquid on the window act, counting the liquid in the tank as it stands when the window is observed?",
              "distance of the centre of pressure below the centre of the window", "cm",
              "A separate window B in another tank has a centre of pressure {v} {u} below its centre, but it is unrelated to this window.",
              "A reference window B has a centre of pressure {v} {u} below its centre.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pressure.", "W", equivalent="mm"),
        ("yc", 1.3), _solve_window_offset, 2,
        "the pressure rho g y integrated over strips of the circular face to give the force and its moment about the free surface, the ratio of the two being the depth of the centre of pressure, instead of the closed form with the second moment of the area",
        solver_rel_tol=1e-9,
        instances=({"r": 50.0, "yc": 1.1}, {"r": 40.0, "yc": 1.3}, {"r": 60.0, "yc": 1.5}, {"r": 45.0, "yc": 1.2}))


def s516_meniscus_height_above_dish_bottom() -> Structure:
    return Structure(
        "S516", "Height of the meniscus of water in a narrow glass tube above the bottom of a wide dish", "fluids",
        "capillary_rise_balance_of_laplace_pressure_and_column_weight_height_above_dish_bottom_dish_topped_up",
        (_in("d", "length", "cm", "depth of the water in the dish when today's session begins", 4.0, (2.0, 8.0)),
         _in("r", "length", "mm", "radius of the bore of the tube", 0.4, (0.25, 0.6)),
         _in("sigma", "surface_tension", "N/m", "surface tension of the water", 0.0728, (0.07, 0.075)),
         _in("theta", "angle", "deg", "contact angle between the water and the glass", 12.0, (5.0, 25.0)),
         _in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _g9(),
         _co("c", "ratio", "1", "cosine of the contact angle", "cos(theta)"),
         _co("hJ", "length", "mm", "height of the lowest point of the meniscus above the free surface of the water in the dish", "2*sigma*c/(rho*g*r)"),
         _co("Hm", "length", "cm", "height of the lowest point of the meniscus above the bottom of the dish", "d + hJ")),
        "Hm",
        (A_G, Assumption("A-capillary", "The water rises in the narrow tube until the pressure difference across its spherical-cap surface, 2 sigma cos(theta)/r, balances the weight per unit area of the column above the level of the dish, "
                                        "the weight of the water in the meniscus above its lowest point being neglected; the dish is so wide and the tube so narrow that the level of the dish does not change.", "modelling", ("sigma", "theta", "r", "rho")),
         Assumption("A-dish", "A further depth of the same water at the same temperature, poured into the dish, adds its depth to the depth of the water, the lower end of the tube staying clear of the bottom and below the surface.", "boundary_condition", ("d",))),
        _spec("A clean glass tube, open at both ends, of bore radius {r} mm stands vertically with its lower end dipping into water of density {rho} kg/m³ in a wide flat-bottomed dish, clear of the bottom of the dish. When today's session begins the water in the dish "
              "is {d} cm deep. The water has a surface tension of {sigma} N/m and meets the glass at a contact angle of {theta}°. The dish is so wide, and the tube so narrow, that the level of the water in the dish does not change "
              "as the water rises in the tube. The surface of the water in the tube is a spherical cap, and the water in the tube rises until the pressure difference across this curved surface balances the weight of the column "
              "above the level of the dish, the weight of the water in the meniscus above its lowest point being neglected. The water is at rest and at one constant temperature. Take g = {g} m/s².",
              "How high above the bottom of the dish is the lowest point of the meniscus in the tube, counting all the water in the dish as it stands when the tube is read?",
              "height of the lowest point of the meniscus above the bottom of the dish", "cm",
              "A separate tube B in another laboratory has a meniscus {v} {u} above its dish, but it is unrelated to this tube.",
              "A reference tube B has a meniscus {v} {u} above its dish.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the rise.", "W", equivalent="mm", formats={"sigma": ".4g", "r": ".3g"}),
        ("d", 1.3), _solve_meniscus_height, 6,
        "the height of the meniscus found by root finding on the balance of the capillary pressure and the weight of the column per unit area, instead of the closed form 2 sigma cos(theta)/(rho g r), then added to the depth of the dish",
        solver_rel_tol=1e-9,
        instances=({"d": 4.0, "r": 0.4, "sigma": 0.0728, "theta": 12.0, "rho": 998.0, "g": 9.81}, {"d": 5.0, "r": 0.3, "sigma": 0.0725, "theta": 8.0, "rho": 997.0, "g": 9.8},
                   {"d": 3.0, "r": 0.5, "sigma": 0.0731, "theta": 18.0, "rho": 999.0, "g": 9.81}, {"d": 6.0, "r": 0.35, "sigma": 0.0722, "theta": 15.0, "rho": 998.0, "g": 9.81}))


def s517_inclined_well_manometer_reading() -> Structure:
    return Structure(
        "S517", "Reading of an inclined well-type manometer for a small gauge pressure", "fluids",
        "inclined_well_manometer_reading_head_of_oil_with_fall_of_cistern_level_tube_lowered_towards_horizontal",
        (_in("dp", "pressure", "Pa", "gauge pressure of the gas supply connected to the cistern", 120.0, (60.0, 250.0)),
         _in("Dc", "length", "mm", "inside diameter of the cistern", 60.0, (45.0, 80.0)),
         _in("dt", "length", "mm", "inside diameter of the tube", 4.0, (3.0, 6.0)),
         _in("alpha", "angle", "deg", "inclination of the tube to the horizontal when today's session begins", 30.0, (25.0, 40.0)),
         _in("rho", "density", "kg/m^3", "density of the oil", 810.0, (780.0, 900.0)),
         _g9(),
         _co("k", "ratio", "1", "ratio of the area of the tube to the area of the cistern", "(dt/Dc)**2"),
         _co("s", "ratio", "1", "sine of the inclination of the tube", "sin(alpha)"),
         _co("f", "ratio", "1", "head of the oil per unit length of the reading, over the length", "s + k"),
         _co("ell", "length", "mm", "reading, the distance along the tube from the joint to the top of the oil", "dp/(rho*g*f)")),
        "ell",
        (A_G, Assumption("A-manometer", "The oil is incompressible and at rest, with flat surfaces, its surface tension and the weight of the gas being neglected; the oil that rises in the tube comes from the cistern, whose level falls by the reading times "
                                        "the ratio of the two areas, so the gauge pressure equals rho g times (the reading times the sine of the inclination plus the fall of the level in the cistern).", "modelling", ("dp", "rho", "Dc", "dt")),
         Assumption("A-tilt", "The tube turns about its joint with the cistern, which stays at the level of the oil in the cistern at zero gauge pressure, so the zero of the reading stays at the joint, the gauge pressure staying the same, "
                              "and the inclination to the horizontal is lowered by the angle through which the tube is swung down.", "boundary_condition", ("alpha",))),
        _spec("A well-type manometer has a wide cylindrical cistern, of inside diameter {Dc} mm, joined at its lower end to a narrow straight tube, of uniform inside diameter {dt} mm, that rises at an angle to the horizontal. "
              "The cistern and the tube hold oil of density {rho} kg/m³, and the top of the tube is open to the room. A gas supply is connected to the cistern above the oil. When the pressure of the supply equals the pressure of the room, "
              "the oil in the tube stands at its joint with the cistern, which is the zero of the reading. The tube turns about this joint, and when today's session begins it is inclined at {alpha}° to the horizontal. The pressure of "
              "the supply exceeds the pressure of the room by {dp} Pa, and the oil is at rest with flat surfaces, so that the oil rises along the tube from the joint and the level of the oil in the cistern falls as it does so. "
              "The tube is long enough to hold the oil that rises in it, and the surface tension of the oil and the weight of the gas are neglected. Take g = {g} m/s².",
              "What is the reading, the distance along the tube from the joint to the top of the oil in it, with the tube as it stands when the reading is taken?",
              "reading of the manometer along the tube", "mm",
              "A separate manometer B in another laboratory reads {v} {u} along its tube, but it is unrelated to this manometer.",
              "A reference manometer B reads {v} {u} along its tube.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the reading.", "W", equivalent="cm"),
        ("dp", 1.3), _solve_manometer_reading, 6,
        "the reading found by root finding on the balance of the gauge pressure and the head of the oil, the rise of the oil in the tube plus the fall of the level in the cistern, instead of the closed form dp/(rho g (sin(alpha) + k))",
        solver_rel_tol=1e-9,
        instances=({"dp": 120.0, "Dc": 60.0, "dt": 4.0, "alpha": 30.0, "rho": 810.0, "g": 9.81}, {"dp": 90.0, "Dc": 50.0, "dt": 3.5, "alpha": 28.0, "rho": 800.0, "g": 9.8},
                   {"dp": 150.0, "Dc": 70.0, "dt": 5.0, "alpha": 35.0, "rho": 830.0, "g": 9.81}, {"dp": 110.0, "Dc": 55.0, "dt": 4.5, "alpha": 32.0, "rho": 790.0, "g": 9.81}))


def s518_cartesian_diver_neutral_depth() -> Structure:
    return Structure(
        "S518", "Depth at which a Cartesian diver is neutrally buoyant in a deep tank", "fluids",
        "cartesian_diver_neutral_buoyancy_depth_from_boyle_air_volume_and_archimedes_balance_diver_loaded",
        (_in("V0", "volume", "cm^3", "volume of the trapped air at the surface", 22.0, (22.0, 32.0)),
         _in("Vg", "volume", "cm^3", "volume of the glass of the diver", 6.0, (4.0, 8.0)),
         _in("m", "mass", "g", "mass of the diver when today's session begins", 20.0, (15.0, 23.0)),
         _in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("p0", "pressure", "kPa", "air pressure at the surface of the water", 101.3, (98.0, 104.0)),
         _g9(),
         _co("Vn", "volume", "cm^3", "volume of the trapped air at which the diver is neutrally buoyant", "m/rho - Vg"),
         _co("kr", "ratio", "1", "ratio of the volume of the air at the surface to its volume at neutral buoyancy", "V0/Vn"),
         _co("pst", "pressure", "kPa", "pressure on the trapped air at neutral buoyancy", "p0*kr"),
         _co("hs", "length", "m", "depth of the diver at neutral buoyancy", "(pst - p0)/(rho*g)")),
        "hs",
        (A_G, Assumption("A-diver", "The diver is neutrally buoyant when the weight of the water displaced by its glass and trapped air equals its weight, the fittings being small and dense with a negligible volume and the mass of the trapped air being negligible; the water is incompressible and the trapped air is an "
                                    "ideal gas at the constant temperature of the water, with none escaping or dissolving, so its volume is V0 p0/(p0 + rho g h) at the depth h, the diver being small compared with its depth.", "modelling", ("rho", "p0", "V0", "Vg")),
         Assumption("A-mass", "A further mass of lead shot, of negligible volume, fixed to the diver adds its mass to the mass of the diver, which still floats at the surface with the same trapped air.", "boundary_condition", ("m",))),
        _spec("A Cartesian diver, a small inverted glass tube that is open at its lower end and holds some air, floats in a deep tank of water of density {rho} kg/m³. The glass of the tube has a volume of {Vg} cm³, and when today's "
              "session begins the diver, with its fittings, has a mass of {m} g; the fittings are small and dense, and their volume is negligible, as is the mass of the trapped air. At the surface of the water, where the air pressure is {p0} kPa, the trapped air has a volume of "
              "{V0} cm³ and the diver floats. The diver stays upright when it is lowered into the water, the water is incompressible, and the trapped air is an ideal gas at the constant temperature of the water, "
              "none of it escaping or dissolving. The diver is small compared with its depth, so the pressure on the trapped air is the air pressure plus the pressure of the water at the depth of the diver. Take g = {g} m/s².",
              "At what depth below the surface is the diver neutrally buoyant, so that it sinks if it is taken deeper, counting everything fixed to the diver as it stands when it is lowered?",
              "depth of the diver at neutral buoyancy", "m",
              "A separate diver B in another tank is neutrally buoyant at {v} {u} deep, but it is unrelated to this diver.",
              "A reference diver B is neutrally buoyant at {v} {u} deep.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sinking.", "W", equivalent="cm"),
        ("m", 1.1), _solve_diver_depth, 6,
        "the depth found by root finding on the balance of the weight of the diver and the buoyant force on the glass and the air, whose volume at the depth follows from Boyle's law at the pressure p0 + rho g h, instead of the closed form",
        solver_rel_tol=1e-9,
        instances=({"V0": 22.0, "Vg": 6.0, "m": 20.0, "rho": 998.0, "p0": 101.3, "g": 9.81}, {"V0": 24.0, "Vg": 5.0, "m": 19.0, "rho": 997.0, "p0": 100.2, "g": 9.8},
                   {"V0": 26.0, "Vg": 7.0, "m": 20.5, "rho": 999.0, "p0": 102.4, "g": 9.81}, {"V0": 24.0, "Vg": 6.5, "m": 20.5, "rho": 998.0, "p0": 101.0, "g": 9.81}))


def s519_u_tube_mercury_rise() -> Structure:
    return Structure(
        "S519", "Rise of the mercury in the right limb of a U-tube with unequal bores when water is poured into the left limb", "fluids",
        "u_tube_mercury_water_balance_pressure_at_boundary_conserved_mercury_unequal_bores_water_column_lengthened",
        (_in("DL", "length", "mm", "inside diameter of the left limb", 12.0, (8.0, 16.0)),
         _in("DR", "length", "mm", "inside diameter of the right limb", 8.0, (5.0, 12.0)),
         _in("d", "length", "cm", "length of the column of water in the left limb when today's session begins", 40.0, (20.0, 80.0)),
         _in("rhow", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("rhoh", "density", "kg/m^3", "density of the mercury", 13546.0, (13500.0, 13600.0)),
         _g9(),
         _co("pw", "pressure", "kPa", "pressure that the water column produces at the boundary between the water and the mercury", "rhow*g*d"),
         _co("dh", "length", "mm", "height of the mercury surface in the right limb above the boundary in the left limb", "pw/(rhoh*g)"),
         _co("kr", "ratio", "1", "ratio of the area of the right limb to the area of the left limb", "(DR/DL)**2"),
         _co("xr", "length", "mm", "rise of the mercury surface in the right limb", "dh/(1 + kr)")),
        "xr",
        (A_G, Assumption("A-utube", "The liquids are incompressible and at rest, the boundary between the water and the mercury is flat and horizontal, the air presses equally on the two open tops and capillary effects are neglected, so the pressure of the "
                                    "water column equals that of the mercury column whose height is the difference of the two mercury levels; the mercury lost from the left limb, which falls by the area ratio times the rise, equals that gained in the right limb.", "modelling", ("rhow", "rhoh", "DL", "DR")),
         Assumption("A-water", "A further length of the same water at the same temperature, poured into the left limb, lengthens the column of water measured from the boundary to its free surface by that amount, the boundary having come to rest again, and "
                               "no water gets into the right limb and no mercury is lost.", "boundary_condition", ("d",))),
        _spec("A U-tube stands upright with both limbs open at the top. Its left limb has a uniform inside diameter of {DL} mm and its right limb a uniform inside diameter of {DR} mm, and both limbs are long enough that nothing spills. "
              "It holds mercury of density {rhoh} kg/m³, and the mercury stood at the same level in both limbs when the U-tube was filled. Water of density {rhow} kg/m³ is then poured into the left limb only, and when today's session "
              "begins the column of water in the left limb, measured from the boundary between the water and the mercury up to the free surface of the water, is {d} cm long. The water and the mercury do not mix, the boundary "
              "between them is flat and horizontal, no water gets into the right limb, and no mercury is lost. Both liquids are incompressible and at rest, the air presses equally on the two open tops, and capillary effects at the "
              "surfaces are neglected. Take g = {g} m/s².",
              "By how much has the surface of the mercury in the right limb risen above the level at which it stood when the U-tube was filled, with the column of water as it stands when the level is read?",
              "rise of the mercury surface in the right limb", "mm",
              "A separate U-tube B in another laboratory has a rise of {v} {u} in its right limb, but it is unrelated to this U-tube.",
              "A reference U-tube B has a rise of {v} {u} in its right limb.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pressure.", "W", equivalent="cm", formats={"rhoh": ".5g"}),
        ("d", 1.3), _solve_mercury_rise, 6,
        "the rise found from the two balances, conserved mercury between the limbs and the equal pressures at the level of the boundary, solved by root finding, instead of the closed form with the sum of the areas",
        solver_rel_tol=1e-9,
        instances=({"DL": 12.0, "DR": 8.0, "d": 40.0, "rhow": 998.0, "rhoh": 13546.0, "g": 9.81}, {"DL": 10.0, "DR": 7.0, "d": 35.0, "rhow": 997.0, "rhoh": 13540.0, "g": 9.8},
                   {"DL": 14.0, "DR": 9.0, "d": 50.0, "rhow": 999.0, "rhoh": 13550.0, "g": 9.81}, {"DL": 11.0, "DR": 6.0, "d": 30.0, "rhow": 998.0, "rhoh": 13545.0, "g": 9.81}))


def s520_ring_lifted_from_water_force() -> Structure:
    return Structure(
        "S520", "Force on the balance when a wire ring is about to break away from a film of water", "fluids",
        "surface_tension_pull_on_ring_two_edges_plus_weight_force_just_before_film_breaks_cup_loaded",
        (_in("R", "length", "mm", "radius of the ring", 15.0, (10.0, 25.0)),
         _in("Wr", "force", "mN", "weight of the ring", 9.6, (5.0, 20.0)),
         _in("ml", "mass", "g", "mass of the cup and the shot in it when today's session begins", 2.0, (1.0, 4.0)),
         _in("sigma", "surface_tension", "N/m", "surface tension of the water", 0.0728, (0.07, 0.075)),
         _g9(),
         _co("W", "force", "mN", "weight of the ring and of the cup with its shot", "Wr + ml*g"),
         _co("Fs", "force", "mN", "pull of the film on the ring along both its edges", "4*pi*R*sigma"),
         _co("F", "force", "mN", "force that the balance shows just before the film breaks", "W + Fs")),
        "F",
        (A_G, Assumption("A-film", "Just before the film breaks it hangs vertically from the ring, so that along each of the two edges of the ring, each a circle of the radius of the ring, the film pulls straight down with the surface tension per "
                                   "unit length, 2 pi R sigma on each edge; the weight of the water in the film, the buoyancy of the ring, the weight of the threads and the thickness of the wire are neglected, and the ring is at rest.", "modelling", ("R", "sigma")),
         Assumption("A-cup", "A further mass of lead shot added to the cup, which hangs from the threads clear of the water, adds its mass to the mass of the cup and its shot, the ring and the film being unchanged.", "boundary_condition", ("ml",))),
        _spec("A thin horizontal ring of wire, of radius {R} mm that weighs {Wr} mN, hangs by three light threads from the hook of a spring balance. A small cup of lead shot hangs from the threads, above the ring and clear of the water, to keep the "
              "ring steady, and when today's session begins the cup and its shot have a mass of {ml} g. The ring is being lifted slowly out of clean water of surface tension {sigma} N/m, which wets the wire completely, so that a film of water hangs "
              "from the ring along both its inner and its outer edge, each of which has the length of a circle of the radius of the ring, the thickness of the wire being neglected. At the instant just before the film breaks, it hangs "
              "vertically from the ring, which is at rest, and the weight of the water in the film, the buoyancy of the ring and the weight of the threads are neglected. Take g = {g} m/s².",
              "What force does the balance show at that instant, counting the cup and all the shot in it as it stands then?",
              "force shown by the balance", "mN",
              "A separate balance B in another laboratory shows a force of {v} {u}, but it is unrelated to this balance.",
              "A reference balance B shows a force of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the lifting.", "W", equivalent="N", formats={"sigma": ".4g", "Wr": ".3g", "ml": ".3g"}),
        ("ml", 1.3), _solve_ring_force, 5,
        "the pull of the film found as the line integral of the surface tension round the two edges of the ring, added to the weight of the ring and the cup, instead of the closed form four pi R sigma",
        solver_rel_tol=1e-9,
        instances=({"R": 15.0, "Wr": 9.6, "ml": 2.0, "sigma": 0.0728, "g": 9.81}, {"R": 20.0, "Wr": 14.7, "ml": 2.5, "sigma": 0.0725, "g": 9.8},
                   {"R": 12.0, "Wr": 7.8, "ml": 1.6, "sigma": 0.0731, "g": 9.81}, {"R": 18.0, "Wr": 11.8, "ml": 3.0, "sigma": 0.0722, "g": 9.81}))


ALL = (s511_layered_tank_bottom_pressure, s512_barge_freeboard, s513_block_floating_cylinder_level, s514_tilted_barometer_column, s515_window_centre_of_pressure,
       s516_meniscus_height_above_dish_bottom, s517_inclined_well_manometer_reading, s518_cartesian_diver_neutral_depth, s519_u_tube_mercury_rise, s520_ring_lifted_from_water_force)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S511": "introductory", "S512": "introductory", "S513": "intermediate", "S514": "introductory", "S515": "upper-university",
    "S516": "intermediate", "S517": "upper-university", "S518": "upper-university", "S519": "upper-university", "S520": "intermediate",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S511": _plan(
        "S511",
        "In liquids at rest the pressure grows with depth by density times g times the thickness of each layer; the pressure on the bottom, above the air pressure, is the sum over the two layers. Find the pressure at the boundary, then the pressure on the bottom.",
        {"po": ("Pressure at the boundary, po = rho_o g h_o", "The oil layer above the boundary produces density times g times its depth."),
         "p": ("Pressure on the bottom, p = po + rho_w g h_w", "The pressure at the boundary is carried down and the water adds density times g times its depth.")},
        "More oil on top adds the pressure rho_o g times the further depth, so the pressure on the bottom rises in proportion."),
    "S512": _plan(
        "S512",
        "A floating body displaces its own weight of water; for a box with a flat bottom the displaced volume is length times width times the draught, so the draught is the total mass over the density times the area of the bottom, and the freeboard is the "
        "height of the hull less the draught. Find the draught, then the freeboard.",
        {"dr": ("Draught, d = (Wh/g + mc)/(rho L W)", "Archimedes' principle: the weight of the barge and its cargo equals the weight of the water displaced by the box below the surface; the hull has the mass Wh/g."),
         "fb": ("Freeboard, fb = H - d, the height of the hull less the draught", "The deck is at the height of the hull above the keel, so the part above the water is the height less the draught.")},
        "More cargo sinks the barge deeper in proportion to the added mass, so the deck stands lower above the water."),
    "S513": _plan(
        "S513",
        "A floating block displaces its own mass of water, whatever its volume, so the displaced volume is its mass over the density of the water; the water and the displaced water together fill the cylinder up to the new level. Find the displaced "
        "volume, the volume up to the surface, then the depth.",
        {"Vd": ("Displaced volume, Vd = m/rho", "Archimedes' principle: the weight of the displaced water equals the weight of the block that floats."),
         "Vt": ("Volume up to the surface, Vt = A h + Vd", "The water of the cylinder, of volume A h, and the displaced water together fill the cylinder up to the new surface."),
         "Hf": ("Depth with the block floating, Hf = Vt/A", "The volume up to the surface, spread over the uniform cross-section of the cylinder, gives the depth.")},
        "More water in the cylinder before the block floats deepens the water by exactly that amount, the block displacing the same volume."),
    "S514": _plan(
        "S514",
        "The pressure of the air on the mercury in the dish is balanced by the weight per unit area of a vertical column of mercury, whatever the tilt; the column tilted from the vertical is longer by the factor 1/cos(alpha). Find the vertical height, then the length along the tube.",
        {"hv": ("Vertical height, hv = p/(rho g)", "The pressure of the air equals the pressure of a column of mercury of height hv above the surface of the dish, the space above it being a vacuum."),
         "ell": ("Length along the tube, ell = hv/cos(alpha)", "A tube tilted by alpha from the vertical holds the same vertical height, so the length along it is the height over the cosine.")},
        "Tilting the tube further lengthens the column along the tube while its vertical height stays the same, so the length grows as one over the cosine."),
    "S515": _plan(
        "S515",
        "The pressure rho g y on the window grows with depth, so the resultant acts below the centre; its depth is the second moment of the area about the free surface over the first moment, and rho g cancels. Find the area, the second moment about the diameter, "
        "the second moment about the free surface, the depth of the centre of pressure, then its distance below the centre.",
        {"A": ("Area of the window, A = pi r^2", "The area of the circular window."),
         "Ic": ("Second moment about the horizontal diameter, Ic = pi r^4/4", "The second moment of a disc about a diameter."),
         "Is": ("Second moment about the free surface, Is = Ic + A yc^2", "The parallel-axis theorem moves the axis from the diameter to the line of the free surface."),
         "yp": ("Depth of the centre of pressure, yp = Is/(A yc)", "The resultant of the pressures rho g y acts at the pressure-weighted mean depth, the second moment over the first moment of the area."),
         "off": ("Distance below the centre, off = yp - yc", "The centre of pressure lies below the centre of the window by the difference of the two depths.")},
        "A deeper window has a more nearly uniform pressure over it, so the centre of pressure moves up towards the centre in proportion to one over the depth."),
    "S516": _plan(
        "S516",
        "The water rises until the pressure difference across the spherical meniscus, 2 sigma cos(theta)/r, balances the weight of the column per unit area, rho g h; the lowest point of the meniscus is then h above the level of the dish, and the dish is d deep. "
        "Find the cosine, the height above the dish level, then the height above the bottom.",
        {"c": ("Cosine of the contact angle, c = cos(theta)", "The meniscus is a spherical cap whose radius of curvature is r/cos(theta)."),
         "hJ": ("Height above the dish level, hJ = 2 sigma c/(rho g r)", "The capillary pressure difference across the cap balances the weight of the column per unit area."),
         "Hm": ("Height above the bottom, Hm = d + hJ", "The dish level is d above the bottom and the meniscus is hJ above it.")},
        "Topping up the dish lifts the level of the dish and the meniscus with it by the same amount, while the rise above the level of the dish stays the same."),
    "S517": _plan(
        "S517",
        "The gauge pressure balances the head of the oil, the rise of the oil in the tube, ell sin(alpha), plus the fall of the level in the cistern, ell times the ratio of the areas; so the reading is dp over rho g times (sin(alpha) + k). Find the area "
        "ratio, the sine, their sum, then the reading.",
        {"k": ("Area ratio, k = (dt/Dc)^2", "The areas of two circular bores are in the ratio of the squares of their diameters."),
         "s": ("Sine of the inclination, s = sin(alpha)", "The vertical rise of the oil in the tube per unit length along it."),
         "f": ("Head per unit reading, f = s + k", "The oil rises in the tube by s per unit reading and the cistern level falls by k per unit reading."),
         "ell": ("Reading, ell = dp/(rho g f)", "The gauge pressure equals rho g times the head, which is the reading times f.")},
        "Lowering the tube towards the horizontal reduces the vertical rise per unit reading, so the same pressure gives a longer reading."),
    "S518": _plan(
        "S518",
        "The diver is neutrally buoyant when the water displaced by its glass and its air weighs as much as the diver, which fixes the volume of the air; Boyle's law gives the pressure on the air for that volume, and the excess over the surface pressure is "
        "rho g times the depth. Find the volume of the air, the ratio to its surface volume, the pressure, then the depth.",
        {"Vn": ("Air volume for neutral buoyancy, Vn = m/rho - Vg", "Archimedes' principle: the displaced volume of water, glass plus air (the fittings have a negligible volume), is the mass over the density."),
         "kr": ("Compression ratio, kr = V0/Vn", "The air has to shrink from its volume at the surface to Vn."),
         "pst": ("Pressure on the air, pst = p0 kr", "Boyle's law for the trapped air at constant temperature: pressure times volume is constant."),
         "hs": ("Depth, hs = (pst - p0)/(rho g)", "The pressure on the air exceeds the air pressure by the hydrostatic pressure of the water above the diver.")},
        "A heavier diver needs less compression of its air to sink, so it becomes neutrally buoyant at a smaller depth."),
    "S519": _plan(
        "S519",
        "The pressure that the water column produces at the boundary equals the pressure of the mercury column whose height is the difference of the two mercury levels; the mercury lost from the left limb equals that gained in the right limb, which fixes how that "
        "difference is shared. Find the pressure of the water column, the difference of the levels, the area ratio, then the rise in the right limb.",
        {"pw": ("Pressure of the water column, pw = rho_w g d", "Hydrostatic pressure at the boundary, below a column of water of length d."),
         "dh": ("Difference of the mercury levels, dh = pw/(rho_h g)", "The same pressure acts in the mercury of the right limb at the level of the boundary, below a mercury column of height dh."),
         "kr": ("Area ratio, kr = (DR/DL)^2", "The areas of two circular bores are in the ratio of the squares of their diameters."),
         "xr": ("Rise in the right limb, xr = dh/(1 + kr)", "The left level falls by kr times the rise in the right limb, so the two moves together make dh.")},
        "A longer water column pushes the mercury further, so the rise in the right limb grows in proportion to the length of the column."),
    "S520": _plan(
        "S520",
        "Just before the film breaks it hangs vertically from the ring along its two edges, pulling down with the surface tension per unit length; the balance supports this pull and the weight of the ring and the cup. Find the weight, the pull of the film, then the force.",
        {"W": ("Weight of the ring and the cup, W = Wr + ml g", "The ring and the cup with its shot hang from the balance."),
         "Fs": ("Pull of the film, Fs = 4 pi R sigma", "Surface tension acts along two edges, each of length 2 pi R."),
         "F": ("Force shown by the balance, F = W + Fs", "The balance supports the weight and the downward pull of the film.")},
        "Adding shot to the cup adds its weight to the reading, while the pull of the film stays what it is."),
}
