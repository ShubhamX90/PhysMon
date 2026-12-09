"""M500 phase 4, batch b11: ten new DECOY-v2 structures S501 to S510 in fluids (the flow rate of oil along a pipe line at a held pressure difference, the Newton drag on a towed spherical buoy, the Stokes settling time
of a silt grain, the pressure drop along a fully rough water pipe, the head of a pump, the speed of the water in a wide open channel, the depth below a hydraulic jump after a sluice gate, the flow of oil through an annular
gap, the time for a steel ball to sink through two oils, and the mass flow of an oil film down an inclined plate), with gold solution plans.

Written for the M500 pool (plan of record v2.2, amendment A3). Same pattern as `lib_m250p4_b10.py`: a typed graph of input and computed nodes, an independently coded numeric solver (a quadrature of the velocity profile
over the cross-section; a quadrature of the pressure over the face of the sphere; a force balance on the grain by root finding and a quadrature of the time; the Colebrook-White equation solved by root finding at a Reynolds number
so large that its viscous term vanishes; the pressure that the pump adds at a reference density; Manning's equation solved for the depth by root finding; the momentum balance across the jump solved by root finding; the profile of
the oil in the annulus and on the plate integrated numerically), four numeric instantiations and a relevant edit that moves the answer. Every answer-deciding condition (steady, incompressible, fully developed flow; Newtonian
fluid with its viscosity or density; the regime and the law used in it; entrance effects, fittings and minor losses neglected; which end of the pipe is at the higher pressure; the sphere far from walls and at its terminal speed; the
efficiency-free definition of the head of a pump; the uniform wide channel and the Manning coefficient with its unit; the free flow under the gate and the horizontal bed of the jump; the film with a free surface, no slip and a
flat surface) and every constant with its value is stated in the base context; the role quantities of the v2.1 specs are in `roles_m250p4_b11.py`. No numeral appears in a context except as an input node (laws with
fractional powers and the numbers in a law are written in words).

Fluids is the topic: viscous flow, Poiseuille flow, Stokes drag, pipes and pumps and open channels. The batch avoids the programs of S94 (the pumping power of laminar pipe flow), S262 (the draining of a tank through a
narrow tube), S313 (two tubes in series), S314 (turbulent flow in a smooth pipe by Blasius), S261 and S315 (Stokes terminal speed and centrifuge settling), S319 (the quadratic drag of a hailstone), S238 (the Couette
viscometer) and S91 (the Venturi meter).

Units that `dimensions.py` does not list are registered below, once, before any node is built.

Level: S501, S502, S503 introductory; S504, S505, S508 intermediate (three relations); S506, S507, S509, S510 upper-university.
Relations (computed nodes): S501 2, S502 2, S503 2, S504 3, S505 3, S506 4, S507 5, S508 3, S509 5, S510 4.

Admission status: agent-authored and machine-certified only. No human physicist and no LLM panel has reviewed these problems or plans.
"""

from __future__ import annotations

import math
from fractions import Fraction

from scipy.integrate import quad
from scipy.optimize import brentq

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2.graph import Assumption, Structure
from physmon.benchmark.v2.library import _co, _in, _spec
from physmon.benchmark.v2.trace import Plan, Step


def _register_units() -> None:
    length, time, mass = dm.UNITS["m"].dim, dm.UNITS["s"].dim, dm.UNITS["kg"].dim
    extra = (("mL/s", length ** 3 / time, 1e-6),
             ("g/s", mass / time, 1e-3),
             ("mPa*s", mass / (length * time), 1e-3),
             ("mm^2/s", length ** 2 / time, 1e-6),
             ("m^2/s", length ** 2 / time, 1.0),
             ("s/m^(1/3)", time * length ** Fraction(-1, 3), 1.0),
             ("g/(s*m)", mass / (time * length), 1e-3),
             ("kg/(s*m)", mass / (time * length), 1.0))
    for name, dimension, factor in extra:
        if name not in dm.UNITS:
            dm.UNITS[name] = dm.Unit(name, dimension, factor)


_register_units()


def _g9() -> object:
    return _in("g", "acceleration", "m/s^2", "gravitational acceleration, a stated constant", 9.81, (9.7, 9.9), provenance="assumed")


A_G = Assumption("A-g", "g is a uniform constant of the stated value.", "modelling", ("g",))

# --- solvers (independent routes; SI inputs in node order) -----------------------------------------------------------------------


def _solve_line_flow(dp, d, length, mu):
    # The velocity profile of Hagen-Poiseuille flow, u(r) = dp (R^2 - r^2)/(4 mu L), integrated over the cross-section.
    radius = d / 2.0
    return float(quad(lambda r: 2.0 * math.pi * r * dp * (radius ** 2 - r ** 2) / (4.0 * mu * length), 0.0, radius, epsabs=0.0, epsrel=1e-13)[0])


def _solve_buoy_drag(r, v, rho, cd):
    # The dynamic pressure c_d rho v^2/2 acts over each ring of the frontal disc; the force is its integral over the disc.
    return float(quad(lambda s: cd * rho * v ** 2 / 2.0 * 2.0 * math.pi * s, 0.0, r, epsabs=0.0, epsrel=1e-13)[0])


def _terminal_speed(r, rho_ball, rho_fluid, mu, g):
    # Force balance on a sphere at its terminal speed: Stokes drag = weight minus buoyancy, solved for the speed by root finding.
    net = 4.0 / 3.0 * math.pi * r ** 3 * (rho_ball - rho_fluid) * g
    return brentq(lambda v: 6.0 * math.pi * mu * r * v - net, 0.0, 10.0, xtol=1e-16, rtol=1e-14)


def _solve_settling_time(r, rho_s, rho_w, mu, g, h):
    speed = _terminal_speed(r, rho_s, rho_w, mu, g)
    return float(quad(lambda z: 1.0 / speed, 0.0, h, epsabs=0.0, epsrel=1e-13)[0])


def _solve_rough_pipe_drop(q, d, ks, length, rho, cr):
    # The Colebrook-White equation, 1/sqrt(f) = -2 log10(ks/(cr D) + 2.51/(Re sqrt(f))), solved by root finding at a Reynolds number so large that its viscous term vanishes.
    reynolds = 1e18

    def residual(f):
        return 1.0 / math.sqrt(f) + 2.0 * math.log10(ks / (cr * d) + 2.51 / (reynolds * math.sqrt(f)))

    friction = brentq(residual, 1e-4, 1.0, xtol=1e-16, rtol=1e-14)
    speed = q / (math.pi * d ** 2 / 4.0)
    return float(friction * length / d * rho * speed ** 2 / 2.0)


def _solve_pump_head(q, d, f, length, z, g):
    # The pressure that the pump adds, found at a reference density of one thousand kilograms per cubic metre, then divided by that density and g.
    reference = 1000.0
    speed = q / (math.pi * d ** 2 / 4.0)
    pressure = reference * g * z + f * length / d * reference * speed ** 2 / 2.0 + reference * speed ** 2 / 2.0
    return float(pressure / (reference * g))


def _solve_channel_energy(qm, b, slope, n, g):
    # Manning's equation for the discharge per unit width, q = y^(5/3) sqrt(S)/n, solved for the depth y by root finding; the specific energy is the depth plus the head of the speed q/y.
    per_width = qm / b
    depth = brentq(lambda y: y ** (5.0 / 3.0) * math.sqrt(slope) / n - per_width, 1e-6, 100.0, xtol=1e-15, rtol=1e-14)
    return float(depth + (per_width / depth) ** 2 / (2.0 * g))


def _solve_jump_depth(p, rho, a, cc, g):
    # The depth upstream is the gauge pressure over rho g; the depth below the gate is cc a, the speed follows from Bernoulli's equation; the depth after the jump is the root of the balance of
    # hydrostatic force plus momentum flux per unit width.
    h = p / (rho * g)
    y1 = cc * a
    v1 = math.sqrt(2.0 * g * (h - y1))
    flux = v1 * y1

    def balance(y2):
        return y1 ** 2 / 2.0 + flux ** 2 / (g * y1) - y2 ** 2 / 2.0 - flux ** 2 / (g * y2)

    return float(brentq(balance, y1 * 1.000001, 100.0 * y1, xtol=1e-15, rtol=1e-14))


def _solve_annulus_flow(ro, ri, length, dp, mu):
    # The velocity profile of the annulus, u(r) = dp [Ro^2 - r^2 + (Ro^2 - Ri^2) ln(r/Ro)/ln(Ro/Ri)]/(4 mu L), integrated over the area between the rod and the tube.
    def speed(r):
        return dp * (ro ** 2 - r ** 2 + (ro ** 2 - ri ** 2) * math.log(r / ro) / math.log(ro / ri)) / (4.0 * mu * length)

    return float(quad(lambda r: 2.0 * math.pi * r * speed(r), ri, ro, epsabs=0.0, epsrel=1e-13)[0])


def _solve_two_oil_time(r, rho_ball, rho1, mu1, h1, rho2, mu2, h2, g):
    # In each oil the force balance at the terminal speed is solved by root finding and the time in the layer is the depth over that speed.
    first = _terminal_speed(r, rho_ball, rho1, mu1, g)
    second = _terminal_speed(r, rho_ball, rho2, mu2, g)
    return float(h1 / first + h2 / second)


def _solve_film_mass_flow(h, theta, rho, mu, g):
    # The profile of the film, u(y) = rho g sin(theta) (h y - y^2/2)/mu from the plate to the surface, integrated over the thickness; the mass flow per metre of width is rho times that integral.
    per_width = quad(lambda y: rho * g * math.sin(theta) * (h * y - y ** 2 / 2.0) / mu, 0.0, h, epsabs=0.0, epsrel=1e-13)[0]
    return float(rho * per_width)


# --- structures ---------------------------------------------------------------------------------------------------------------


def s501_line_flow_fixed_pressure() -> Structure:
    return Structure(
        "S501", "Flow rate of oil along a long narrow pipe line held at a fixed pressure difference", "fluids",
        "hagen_poiseuille_volume_flow_rate_of_oil_along_horizontal_line_at_held_pressure_difference_line_lengthened",
        (_in("dp", "pressure", "kPa", "pressure difference that the pump holds between the inlet end and the outlet end of the line", 60.0, (20.0, 120.0)),
         _in("D", "length", "mm", "inside diameter of the bore of the line", 8.0, (5.0, 12.0)),
         _in("L", "length", "m", "length of the line when today's session begins", 12.0, (6.0, 30.0)),
         _in("mu", "dynamic_viscosity", "Pa*s", "dynamic viscosity of the oil", 0.085, (0.04, 0.2)),
         _co("u", "speed", "m/s", "mean speed of the oil in the line", "D**2*dp/(32*mu*L)"),
         _co("Q", "volume_flow_rate", "mL/s", "volume flow rate of the oil along the line", "pi*D**2*u/4")),
        "Q",
        (Assumption("A-poiseuille", "The oil is a Newtonian liquid and the flow is steady, laminar and fully developed along the whole horizontal line, so that Poiseuille's law holds: the pressure difference is spent "
                                    "entirely on viscous friction, the entrance effects and the kinetic energy of the oil being negligible.", "modelling", ("dp", "D", "mu")),
         Assumption("A-line", "The line has a uniform bore, and a length joined onto the outlet end has the same bore with no step, while the pump holds the same pressure difference between the inlet end and the outlet end "
                              "of the whole line.", "boundary_condition", ("L", "dp"))),
        _spec("A pump drives a Newtonian oil, of dynamic viscosity {mu} Pa·s, through a long straight horizontal pipe line of circular bore with an inside diameter of {D} mm. The pump holds the pressure difference "
              "between the inlet end and the outlet end of the line at {dp} kPa, the pressure being the higher at the inlet end, and when today's session begins the line is {L} m long. The flow is steady, laminar "
              "and fully developed along the whole line, the Reynolds number staying far below the value at which pipe flow turns turbulent; the entrance effects and the kinetic energy of the oil are neglected, so that "
              "the pressure difference is spent entirely on viscous friction, as in Poiseuille's law.",
              "What volume flow rate of oil does the line carry, counting the whole line as it stands when the flow is measured?",
              "volume flow rate of oil", "mL/s",
              "A separate line B in another laboratory carries {v} {u} of a different oil, but it is unrelated to this line.",
              "A reference line B carries {v} {u} of oil.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pumping.", "W", equivalent="L/s"),
        ("L", 1.3), _solve_line_flow, 4,
        "the velocity profile of Poiseuille flow, u(r) = dp (R^2 - r^2)/(4 mu L), integrated over the cross-section of the bore, instead of the closed form pi D^4 dp/(128 mu L)",
        solver_rel_tol=1e-9,
        instances=({"dp": 60.0, "D": 8.0, "L": 12.0, "mu": 0.085}, {"dp": 45.0, "D": 6.0, "L": 8.0, "mu": 0.12},
                   {"dp": 80.0, "D": 10.0, "L": 20.0, "mu": 0.06}, {"dp": 35.0, "D": 7.0, "L": 15.0, "mu": 0.15}))


def s502_buoy_drag() -> Structure:
    return Structure(
        "S502", "Drag force on a smooth spherical buoy towed through seawater at a high Reynolds number", "fluids",
        "newton_quadratic_drag_force_on_towed_smooth_sphere_constant_drag_coefficient_buoy_enlarged",
        (_in("r", "length", "cm", "radius of the buoy when today's session begins", 6.0, (4.0, 12.0)),
         _in("v", "speed", "m/s", "steady towing speed of the buoy relative to the water", 0.5, (0.3, 0.8)),
         _in("rho", "density", "kg/m^3", "density of the seawater", 1025.0, (1000.0, 1030.0)),
         _in("Cd", "ratio", "1", "drag coefficient of the smooth sphere in this range of Reynolds number, a stated constant", 0.47, (0.4, 0.5), provenance="assumed"),
         _co("A", "area", "m^2", "frontal area of the buoy", "pi*r**2"),
         _co("F", "force", "N", "drag force on the buoy", "Cd*rho*A*v**2/2")),
        "F",
        (Assumption("A-newton", "The buoy is a smooth sphere deep in the water, towed at a steady speed through still water far from every wall and from the surface, at a Reynolds number far above one and far below the value at which "
                                "the drag of a smooth sphere collapses, so that its drag is the quadratic law with the stated constant drag coefficient, whose frontal area is the area of a circle of the radius of the sphere.", "modelling",
                    ("rho", "Cd", "v")),
         Assumption("A-buoy", "A layer fitted all round the buoy keeps it a smooth sphere, so that its radius grows by the thickness of the layer, and the drag coefficient keeps its stated value.", "boundary_condition", ("r",))),
        _spec("A smooth spherical marker buoy is towed through still seawater of density {rho} kg/m³ at a steady speed of {v} m/s relative to the water, deep below the surface and far from every wall. When today's "
              "session begins the buoy is a sphere of radius {r} cm. The Reynolds number of the buoy is far above one and far below the value at which the drag of a smooth sphere collapses, so the drag force is Newton's "
              "quadratic law: one half times the drag coefficient times the density of the water times the frontal area, which is the area of a circle of the radius of the sphere, times the square of the speed. The drag "
              "coefficient is {Cd} at every size of the buoy and every speed used here.",
              "What drag force acts on the buoy, counting the whole buoy as it stands when it is towed?",
              "drag force on the buoy", "N",
              "A separate buoy B in another harbour feels a drag of {v} {u}, but it is unrelated to this buoy.",
              "A reference buoy B feels a drag of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the towing.", "W", equivalent="mN"),
        ("r", 1.3), _solve_buoy_drag, 4,
        "the dynamic pressure c_d rho v^2/2 integrated over the rings of the frontal disc, instead of the closed form with the area pi r^2",
        solver_rel_tol=1e-9,
        instances=({"r": 6.0, "v": 0.5, "rho": 1025.0, "Cd": 0.47}, {"r": 8.0, "v": 0.4, "rho": 1020.0, "Cd": 0.45},
                   {"r": 5.0, "v": 0.7, "rho": 1027.0, "Cd": 0.48}, {"r": 9.0, "v": 0.35, "rho": 1010.0, "Cd": 0.46}))


def s503_silt_settling_time() -> Structure:
    return Structure(
        "S503", "Time for a silt grain to settle through the water of a tank", "fluids",
        "stokes_terminal_speed_with_buoyancy_settling_time_through_depth_of_still_water_tank_deepened",
        (_in("r", "length", "μm", "radius of the grain", 20.0, (10.0, 40.0)),
         _in("rhos", "density", "kg/m^3", "density of the silt", 2650.0, (2500.0, 2800.0)),
         _in("rhow", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("mu", "dynamic_viscosity", "mPa*s", "dynamic viscosity of the water", 1.0, (0.8, 1.5)),
         _g9(),
         _in("h", "length", "cm", "depth of the water in the tank when today's session begins", 60.0, (30.0, 120.0)),
         _co("vt", "speed", "m/s", "terminal speed of the grain", "2*r**2*(rhos - rhow)*g/(9*mu)"),
         _co("t", "time", "s", "time for the grain to sink from the surface to the bottom", "h/vt")),
        "t",
        (A_G, Assumption("A-stokes", "The grain is a sphere sinking in still water far from the walls and from any other grain, at a Reynolds number far below one, so that the drag on it is Stokes' law; it reaches its terminal speed "
                                     "almost at once, and the buoyancy of the water is included in the force balance.", "modelling", ("r", "rhos", "rhow", "mu")),
         Assumption("A-tank", "The tank is deep and wide, the water is at rest and at one constant temperature, and water of the same temperature added to the tank deepens it without moving the grain.", "boundary_condition", ("h",))),
        _spec("Silt is to settle out of still water in a deep, wide tank. A single spherical grain of silt, of radius {r} μm and density {rhos} kg/m³, is released from rest just beneath the surface of the water, "
              "which has density {rhow} kg/m³ and dynamic viscosity {mu} mPa·s. When today's session begins the water in the tank is {h} cm deep. The water is at rest and at one constant temperature, and the grain "
              "sinks far from the walls of the tank and from every other grain. It reaches its terminal speed almost at once, and the drag force on it is Stokes' law, six π times the viscosity times the radius times the "
              "speed, which holds because the Reynolds number of the grain is far below one; the buoyancy of the water is included. Take g = {g} m/s².",
              "How long does the grain take to sink from the surface to the bottom of the tank, counting the whole depth of the water as it stands when the grain is released?",
              "time for the grain to sink from the surface to the bottom", "s",
              "A separate grain B in another tank takes {v} {u} to settle, but it is unrelated to this grain.",
              "A reference grain B takes {v} {u} to settle.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the settling.", "W", equivalent="min"),
        ("h", 1.3), _solve_settling_time, 6,
        "the force balance on the grain at its terminal speed solved for the speed by root finding, and the time as the quadrature of the depth over that speed, instead of the closed-form Stokes speed",
        solver_rel_tol=1e-9,
        instances=({"r": 20.0, "rhos": 2650.0, "rhow": 998.0, "mu": 1.0, "g": 9.81, "h": 60.0},
                   {"r": 15.0, "rhos": 2600.0, "rhow": 997.0, "mu": 0.9, "g": 9.8, "h": 45.0},
                   {"r": 22.0, "rhos": 2700.0, "rhow": 999.0, "mu": 1.1, "g": 9.81, "h": 80.0},
                   {"r": 12.0, "rhos": 2550.0, "rhow": 998.0, "mu": 1.0, "g": 9.81, "h": 100.0}))


def s504_rough_pipe_pressure_drop() -> Structure:
    return Structure(
        "S504", "Pressure drop along a rough water pipe in fully rough turbulent flow", "fluids",
        "darcy_weisbach_fully_rough_von_karman_friction_pressure_drop_horizontal_pipe_pipe_lengthened",
        (_in("Q", "volume_flow_rate", "L/s", "steady volume flow rate of the water", 12.0, (6.0, 25.0)),
         _in("D", "length", "cm", "inside diameter of the pipe", 8.0, (5.0, 15.0)),
         _in("ks", "length", "mm", "roughness height of the wall of the pipe", 1.6, (0.5, 3.0)),
         _in("L", "length", "m", "length of the pipe when today's session begins", 14.0, (6.0, 40.0)),
         _in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("cr", "ratio", "1", "constant of the fully rough friction law, a stated constant", 3.7, (3.6, 3.8), provenance="assumed"),
         _co("v", "speed", "m/s", "mean speed of the water in the pipe", "4*Q/(pi*D**2)"),
         _co("f", "ratio", "1", "Darcy friction factor of the pipe", "1/(2*log(cr*D/ks)/log(10))**2"),
         _co("dpp", "pressure", "kPa", "pressure drop along the pipe", "f*L/D*rho*v**2/2")),
        "dpp",
        (Assumption("A-rough", "The flow is steady, incompressible, fully developed and turbulent, with the Reynolds number so large and the wall so rough that the friction factor depends only on the relative roughness, through the "
                               "von Karman-Nikuradse law, one over the square root of f equal to twice the base-ten logarithm of cr D/ks; the pressure drop is f (L/D) rho v^2/2, the pipe is horizontal and of uniform bore, "
                               "and entrance effects and fittings are neglected.", "modelling", ("rho", "cr", "ks", "D")),
         Assumption("A-pipe", "A length joined onto the outlet end is the same horizontal pipe, of the same bore and wall, joined end to end with no step, carrying the same volume flow rate.", "boundary_condition", ("Q", "L"))),
        _spec("Water of density {rho} kg/m³ is driven at a steady volume flow rate of {Q} L/s through a long straight horizontal pipe of circular bore, with an inside diameter of {D} cm and a wall roughness "
              "height of {ks} mm. When today's session begins the pipe is {L} m long. The flow is steady, incompressible, fully developed and turbulent, with the Reynolds number so large and the wall so rough that the "
              "flow is fully rough: the Darcy friction factor f depends only on the relative roughness, through one over the square root of f equal to twice the base-ten logarithm of ({cr} times the diameter divided by "
              "the roughness height), and the pressure drop over a length L of the pipe is f times L over D times the density times the square of the speed, divided by two. The speed is the volume flow rate "
              "divided by the cross-section of the bore, and entrance effects and fittings are neglected.",
              "By how much does the pressure at the inlet end of the pipe exceed the pressure at the outlet end, counting the whole pipe as it stands when the water flows?",
              "pressure drop along the pipe", "kPa",
              "A separate pipe B in another laboratory shows a pressure drop of {v} {u}, but it is unrelated to this pipe.",
              "A reference pipe B shows a pressure drop of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pumping.", "W", equivalent="Pa"),
        ("L", 1.3), _solve_rough_pipe_drop, 6,
        "the Colebrook-White equation solved for the friction factor by root finding at a Reynolds number so large that its viscous term vanishes, instead of the explicit fully rough law",
        solver_rel_tol=1e-9,
        instances=({"Q": 12.0, "D": 8.0, "ks": 1.6, "L": 14.0, "rho": 998.0, "cr": 3.7}, {"Q": 9.0, "D": 6.0, "ks": 1.0, "L": 10.0, "rho": 997.0, "cr": 3.7},
                   {"Q": 20.0, "D": 10.0, "ks": 2.0, "L": 25.0, "rho": 999.0, "cr": 3.71}, {"Q": 15.0, "D": 9.0, "ks": 1.8, "L": 18.0, "rho": 998.0, "cr": 3.7}))


def s505_pump_head() -> Structure:
    return Structure(
        "S505", "Head that a pump must add to send a liquid up through a long pipe to an open outlet", "fluids",
        "pump_head_static_lift_plus_darcy_friction_head_plus_jet_speed_head_pipe_lengthened",
        (_in("Q", "volume_flow_rate", "L/s", "volume flow rate that the pump delivers", 12.0, (6.0, 25.0)),
         _in("D", "length", "cm", "inside diameter of the pipe", 8.0, (5.0, 15.0)),
         _in("f", "ratio", "1", "Darcy friction factor of the pipe, a stated constant", 0.025, (0.015, 0.04), provenance="assumed"),
         _in("L", "length", "m", "length of the pipe, measured along it, when today's session begins", 120.0, (40.0, 200.0)),
         _in("z", "length", "m", "height of the outlet above the surface of the reservoir", 8.0, (3.0, 15.0)),
         _g9(),
         _co("v", "speed", "m/s", "speed of the liquid in the pipe", "4*Q/(pi*D**2)"),
         _co("hf", "length", "m", "head lost to wall friction", "f*L/D*v**2/(2*g)"),
         _co("H", "length", "m", "head that the pump adds", "z + hf + v**2/(2*g)")),
        "H",
        (A_G, Assumption("A-head", "The flow is steady and the liquid incompressible; the head that the pump adds is the energy it gives to the liquid per unit weight, which by Bernoulli's equation between the surface of the "
                                   "reservoir, at atmospheric pressure and with a negligible speed, and the outlet, open to the atmosphere, equals the rise z plus the head lost to friction plus the speed head of the jet; entry "
                                   "losses, bends and fittings are neglected.", "modelling", ("z", "f", "Q", "D")),
         Assumption("A-length", "A length joined onto the pipe is the same level pipe, of the same bore and with the same friction factor, joined end to end with no step, so that the rise of the outlet stays the same and the "
                                "flow rate stays the same.", "boundary_condition", ("L",))),
        _spec("A pump draws a liquid of constant density from a large open reservoir and delivers it through a straight pipe of uniform bore, with an inside diameter of {D} cm, to an outlet open to the atmosphere, "
              "which is {z} m above the surface of the reservoir. The liquid leaves the outlet as a free jet at the speed it has in the pipe, and the pump holds the volume flow rate at {Q} L/s. When today's session begins "
              "the pipe is {L} m long, measured along the pipe. The flow is steady and turbulent. The head lost to wall friction is the Darcy friction factor f = {f}, the same for the whole pipe, times L over D times the "
              "square of the speed divided by twice g; entry losses, bends and fittings are neglected. The surface of the reservoir is at atmospheric pressure and its speed is negligible. The head that the pump adds is the "
              "energy that it gives to the liquid per unit weight, so that it equals the rise of the outlet, plus the head lost to friction, plus the speed head of the jet. Take g = {g} m/s².",
              "What head must the pump add to the liquid, counting the whole pipe as it stands when the liquid is pumped?",
              "head that the pump adds", "m",
              "A separate pump B in another building adds a head of {v} {u}, but it is unrelated to this pump.",
              "A reference pump B adds a head of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pumping.", "W", equivalent="cm"),
        ("L", 1.6), _solve_pump_head, 6,
        "the pressure that the pump adds, found at a reference density, divided by that density and g, instead of summing the heads directly",
        solver_rel_tol=1e-9,
        instances=({"Q": 12.0, "D": 8.0, "f": 0.025, "L": 120.0, "z": 8.0, "g": 9.81}, {"Q": 10.0, "D": 7.0, "f": 0.028, "L": 90.0, "z": 6.0, "g": 9.8},
                   {"Q": 16.0, "D": 10.0, "f": 0.022, "L": 150.0, "z": 10.0, "g": 9.81}, {"Q": 9.0, "D": 6.0, "f": 0.03, "L": 70.0, "z": 5.0, "g": 9.81}))


def s506_wide_channel_energy() -> Structure:
    return Structure(
        "S506", "Specific energy of the water in a wide open channel in uniform turbulent flow", "fluids",
        "manning_uniform_flow_wide_rectangular_channel_specific_energy_from_discharge_per_width_tributary_joined",
        (_in("Qm", "volume_flow_rate", "m^3/s", "discharge that the channel carries when today's session begins", 9.0, (4.0, 20.0)),
         _in("b", "length", "m", "width of the channel", 30.0, (20.0, 50.0)),
         _in("S", "ratio", "1", "slope of the bed, the drop per unit length along it", 0.0009, (0.0004, 0.002)),
         _in("n", "manning_coefficient", "s/m^(1/3)", "Manning roughness coefficient of the bed", 0.03, (0.02, 0.04)),
         _g9(),
         _co("qw", "discharge_per_width", "m^2/s", "discharge per unit width of the channel", "Qm/b"),
         _co("y", "length", "m", "uniform depth of the water", "(qw*n/sqrt(S))**(3/5)"),
         _co("u", "speed", "m/s", "mean speed of the water", "qw/y"),
         _co("E", "length", "m", "specific energy of the flow, measured from the bed", "y + u**2/(2*g)")),
        "E",
        (A_G, Assumption("A-manning", "The flow is steady, uniform and turbulent over a rough bed, so that Manning's law holds with lengths in metres and times in seconds: the discharge per unit width is the depth to the power "
                                      "five thirds times the square root of the slope divided by n.", "modelling", ("S", "n")),
         Assumption("A-wide", "The channel is rectangular and so wide that the hydraulic radius equals the depth; a further pump on a feed pipe that delivers into the channel upstream of the reach adds its discharge to the discharge of the channel, and the flow is "
                              "uniform again in the reach with the same width, slope and roughness.", "boundary_condition", ("Qm", "b"))),
        _spec("A long straight channel of rectangular cross-section carries water in steady, uniform, turbulent flow over a rough bed. The channel is {b} m wide, so wide compared with the depth of the water that "
              "its hydraulic radius may be taken as equal to the depth, and its bed has a constant slope of {S}, the drop per unit length along the bed. When today's session begins the channel carries a "
              "discharge of {Qm} m³/s. The flow obeys Manning's law with lengths in metres and times in seconds: the discharge per unit width equals the depth to the power five thirds times the square root of the "
              "slope, divided by the Manning coefficient, which is {n} in these units, seconds per cube root of a metre. The specific energy of the flow is the energy per unit weight of the water measured from the bed, which is the depth plus the "
              "square of the mean speed divided by twice g. Take g = {g} m/s².",
              "What is the specific energy of the flow in the channel, counting the whole discharge that the channel carries when the flow is measured?",
              "specific energy of the flow in the channel", "m",
              "A separate channel B in another valley has a specific energy of {v} {u}, but it is unrelated to this channel.",
              "A reference channel B has a specific energy of {v} {u}.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flow.", "W", equivalent="cm", formats={"S": ".4g", "n": ".4g"}),
        ("Qm", 1.3), _solve_channel_energy, 5,
        "Manning's equation for the discharge per unit width solved for the depth by root finding, and the specific energy from that depth and the speed q/y, instead of the closed-form depth",
        solver_rel_tol=1e-9,
        instances=({"Qm": 9.0, "b": 30.0, "S": 0.0009, "n": 0.03, "g": 9.81}, {"Qm": 10.0, "b": 28.0, "S": 0.0006, "n": 0.025, "g": 9.8},
                   {"Qm": 14.0, "b": 40.0, "S": 0.0012, "n": 0.035, "g": 9.81}, {"Qm": 8.5, "b": 22.0, "S": 0.0015, "n": 0.028, "g": 9.81}))


def s507_sluice_jump_depth() -> Structure:
    return Structure(
        "S507", "Depth of the water just below a hydraulic jump that follows a sluice gate", "fluids",
        "sluice_gate_vena_contracta_bernoulli_speed_then_hydraulic_jump_conjugate_depth_gate_raised",
        (_in("p", "pressure", "kPa", "gauge pressure of the water on the bed of the channel upstream of the gate, held constant", 23.5, (10.0, 40.0)),
         _in("rho", "density", "kg/m^3", "density of the water", 998.0, (990.0, 1000.0)),
         _in("a", "length", "cm", "gap at the foot of the gate when today's session begins", 14.0, (6.0, 25.0)),
         _in("Cc", "ratio", "1", "contraction coefficient of the jet under the gate, a stated constant", 0.61, (0.58, 0.64), provenance="assumed"),
         _g9(),
         _co("H", "length", "m", "depth of the water upstream of the gate", "p/(rho*g)"),
         _co("y1", "length", "m", "depth of the jet at its narrowest section", "Cc*a"),
         _co("V1", "speed", "m/s", "speed of the water at the narrowest section", "sqrt(2*g*(H - y1))"),
         _co("Fr", "ratio", "1", "Froude number of the jet at the narrowest section", "V1/sqrt(g*y1)"),
         _co("y2", "length", "m", "depth of the water just after the jump", "y1/2*(sqrt(1 + 8*Fr**2) - 1)")),
        "y2",
        (A_G, Assumption("A-gate", "The water upstream is at rest, so that its depth is the gauge pressure on the bed over rho g; the flow under the gate is steady and free, with no losses between the upstream surface and the narrowest "
                                   "section of the jet, so that Bernoulli's equation gives the speed there, uniform over the depth cc a.", "modelling", ("p", "rho", "a", "Cc")),
         Assumption("A-jump", "The jump forms in the horizontal rectangular channel immediately below the narrowest section, the bed friction over its length is negligible, and the depth after it follows from the balance of "
                              "hydrostatic force plus momentum flux per unit width across the jump; the gap is raised with the level upstream still held at the same value.", "boundary_condition", ("p", "a"))),
        _spec("Water of density {rho} kg/m³ is held by the supply at a steady level behind a vertical sluice gate across a wide horizontal channel of rectangular cross-section. The water upstream of the gate "
              "is at rest, and a gauge on the bed of the channel there reads a gauge pressure of {p} kPa, so that the depth of the water upstream is that pressure divided by the density times g. "
              "When today's session begins the gap at the foot of the gate is {a} cm. The jet that leaves the gap contracts to a depth equal to the contraction coefficient {Cc} times the gap, at its narrowest section just "
              "below the gate. The flow is steady, incompressible and free, and there are no losses between the surface upstream and the narrowest section, where the speed is uniform over the depth and follows from "
              "Bernoulli's equation. A hydraulic jump forms immediately below the narrowest section, in the horizontal channel, where the bed friction over the length of the jump is neglected, and the depth just after "
              "the jump follows from the balance of the hydrostatic force plus the momentum flux across it. Take g = {g} m/s².",
              "What is the depth of the water just after the jump, with the gap at the foot of the gate as it stands when the water flows?",
              "depth of the water just after the jump", "m",
              "A separate gate B on another river holds water to a depth of {v} {u} below its jump, but it is unrelated to this gate.",
              "A reference gate B has a depth of {v} {u} below its jump.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flow.", "W", equivalent="cm", formats={"Cc": ".4g"}),
        ("a", 1.3), _solve_jump_depth, 5,
        "the balance of hydrostatic force plus momentum flux per unit width across the jump solved for the depth after it by root finding, instead of the closed-form conjugate depth y1 (sqrt(1 + 8 Fr^2) - 1)/2",
        solver_rel_tol=1e-9,
        instances=({"p": 23.5, "rho": 998.0, "a": 14.0, "Cc": 0.61, "g": 9.81}, {"p": 29.0, "rho": 997.0, "a": 12.0, "Cc": 0.6, "g": 9.8},
                   {"p": 17.5, "rho": 999.0, "a": 18.0, "Cc": 0.62, "g": 9.81}, {"p": 27.5, "rho": 998.0, "a": 13.0, "Cc": 0.61, "g": 9.81}))


def s508_annulus_flow() -> Structure:
    return Structure(
        "S508", "Flow rate of oil through the annular gap between a fixed rod and the tube around it", "fluids",
        "laminar_flow_in_concentric_annulus_flow_rate_with_log_term_fixed_pressure_difference_annulus_lengthened",
        (_in("Ro", "length", "mm", "inside radius of the tube", 10.0, (9.0, 14.0)),
         _in("Ri", "length", "mm", "radius of the rod", 6.0, (3.0, 8.0)),
         _in("L", "length", "cm", "length of the annular passage when today's session begins", 60.0, (30.0, 120.0)),
         _in("dp", "pressure", "kPa", "pressure difference that the pump holds between the inlet end and the outlet end of the passage", 40.0, (10.0, 100.0)),
         _in("mu", "dynamic_viscosity", "Pa*s", "dynamic viscosity of the oil", 0.12, (0.05, 0.3)),
         _co("G", "ratio", "1", "geometric factor of the annulus, with the radius ratio Ri/Ro", "1 - (Ri/Ro)**4 - (1 - (Ri/Ro)**2)**2/log(Ro/Ri)"),
         _co("Q0", "volume_flow_rate", "mL/s", "flow rate that the full bore of the tube would carry under the same conditions", "pi*dp*Ro**4/(8*mu*L)"),
         _co("Q", "volume_flow_rate", "mL/s", "volume flow rate of the oil through the annular passage", "Q0*G")),
        "Q",
        (Assumption("A-annulus", "The oil is a Newtonian liquid and the flow is steady, laminar, fully developed and parallel to the axis, with no slip on the rod and on the tube, the rod being held at rest on the axis of the tube; "
                                 "entrance effects and the kinetic energy of the oil are neglected, so that the pressure difference is spent entirely on viscous friction.", "modelling", ("Ro", "Ri", "mu", "dp")),
         Assumption("A-passage", "A length joined onto the outlet end of the passage is the same tube and the same rod, joined end to end with no step in either radius, the pump holding the same pressure difference between the "
                                 "inlet end and the outlet end of the whole passage.", "boundary_condition", ("L", "dp"))),
        _spec("A pump forces a Newtonian oil, of dynamic viscosity {mu} Pa·s, through the annular passage between a straight rod of radius {Ri} mm and the straight tube around it, of inside radius {Ro} mm. The rod "
              "is held at rest on the axis of the tube, so that the passage is concentric, and the pump holds the pressure difference between the inlet end and the outlet end of the passage at {dp} kPa, the pressure "
              "being the higher at the inlet end. When today's session begins the passage is {L} cm long, level, and of uniform radii along its length. The flow is steady, laminar and fully developed along the whole "
              "passage, with no slip on the rod and on the tube, the Reynolds number staying far below the value at which the flow turns turbulent; the entrance effects and the kinetic energy of the oil are neglected, "
              "so that the pressure difference is spent entirely on viscous friction.",
              "What volume flow rate of oil passes through the passage, counting the whole passage as it stands when the flow is measured?",
              "volume flow rate of oil", "mL/s",
              "A separate passage B in another laboratory passes {v} {u} of a different oil, but it is unrelated to this passage.",
              "A reference passage B passes {v} {u} of oil.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the pumping.", "W", equivalent="L/s"),
        ("L", 1.3), _solve_annulus_flow, 5,
        "the velocity profile of the annulus, with its logarithmic term, integrated over the area between the rod and the tube, instead of the closed form with the geometric factor G",
        solver_rel_tol=1e-8,
        instances=({"Ro": 10.0, "Ri": 6.0, "L": 60.0, "dp": 40.0, "mu": 0.12}, {"Ro": 12.0, "Ri": 5.0, "L": 80.0, "dp": 50.0, "mu": 0.2},
                   {"Ro": 9.5, "Ri": 7.0, "L": 45.0, "dp": 25.0, "mu": 0.09}, {"Ro": 11.0, "Ri": 4.0, "L": 100.0, "dp": 60.0, "mu": 0.15}))


def s509_ball_through_two_oils() -> Structure:
    return Structure(
        "S509", "Time for a steel ball to sink through two layers of oil", "fluids",
        "stokes_terminal_speeds_in_two_immiscible_layers_total_sinking_time_upper_layer_deepened",
        (_in("r", "length", "mm", "radius of the ball", 0.6, (0.3, 1.0)),
         _in("rhob", "density", "kg/m^3", "density of the steel", 7800.0, (7600.0, 8000.0)),
         _in("rho1", "density", "kg/m^3", "density of the upper oil", 860.0, (800.0, 920.0)),
         _in("mu1", "dynamic_viscosity", "Pa*s", "dynamic viscosity of the upper oil", 0.4, (0.2, 0.8)),
         _in("h1", "length", "cm", "depth of the upper oil when today's session begins", 30.0, (15.0, 60.0)),
         _in("rho2", "density", "kg/m^3", "density of the lower oil", 1260.0, (1100.0, 1300.0)),
         _in("mu2", "dynamic_viscosity", "Pa*s", "dynamic viscosity of the lower oil", 1.4, (0.8, 2.0)),
         _in("h2", "length", "cm", "depth of the lower oil", 25.0, (15.0, 50.0)),
         _g9(),
         _co("v1", "speed", "m/s", "terminal speed of the ball in the upper oil", "2*r**2*(rhob - rho1)*g/(9*mu1)"),
         _co("v2", "speed", "m/s", "terminal speed of the ball in the lower oil", "2*r**2*(rhob - rho2)*g/(9*mu2)"),
         _co("t1", "time", "s", "time spent in the upper oil", "h1/v1"),
         _co("t2", "time", "s", "time spent in the lower oil", "h2/v2"),
         _co("T", "time", "s", "time to sink through both oils", "t1 + t2")),
        "T",
        (A_G, Assumption("A-stokes", "In each oil the ball is a sphere sinking in oil at rest far from the wall, at a Reynolds number far below one, so that the drag on it is Stokes' law; it reaches its terminal speed in each "
                                     "oil almost at once, the buoyancy of the oil is included and the time spent adjusting at the interface is neglected.", "modelling", ("r", "rhob", "rho1", "mu1", "rho2", "mu2")),
         Assumption("A-layers", "The oils do not mix and are at rest and at one constant temperature; a further depth of the same upper oil poured on top has the same density and viscosity, and the ball is released just beneath "
                                "the free surface of the upper oil.", "boundary_condition", ("h1", "h2"))),
        _spec("Two oils that do not mix lie in a deep, wide cylinder, the lighter oil on top of the denser one. A steel ball, a sphere of radius {r} mm and density {rhob} kg/m³, is released from rest just beneath "
              "the free surface of the upper oil and sinks through both layers, far from the wall. The upper oil has density {rho1} kg/m³ and dynamic viscosity {mu1} Pa·s, and when today's session begins it is {h1} cm "
              "deep; the lower oil has density {rho2} kg/m³, dynamic viscosity {mu2} Pa·s and depth {h2} cm. Both oils are at rest and at one constant temperature. In each oil the ball reaches its terminal speed almost at "
              "once, the drag on it is Stokes' law, six π times the viscosity times the radius times the speed, which holds because the Reynolds number of the ball is far below one, the buoyancy of the oil "
              "is included, and the time that the ball takes to adjust where it crosses the interface is neglected. Take g = {g} m/s².",
              "How long does the ball take to sink from the free surface of the upper oil to the bottom of the lower oil, counting the whole depth of the upper oil as it stands when the ball is released?",
              "time for the ball to sink through both oils", "s",
              "A separate ball B in another cylinder takes {v} {u} to sink, but it is unrelated to this ball.",
              "A reference ball B takes {v} {u} to sink.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the sinking.", "W", equivalent="min"),
        ("h1", 1.3), _solve_two_oil_time, 9,
        "the force balance at the terminal speed in each oil solved for the speed by root finding, and the time as the depth of each layer over its speed, instead of the closed-form Stokes speeds",
        solver_rel_tol=1e-9,
        instances=({"r": 0.6, "rhob": 7800.0, "rho1": 860.0, "mu1": 0.4, "h1": 30.0, "rho2": 1260.0, "mu2": 1.4, "h2": 25.0, "g": 9.81},
                   {"r": 0.5, "rhob": 7850.0, "rho1": 880.0, "mu1": 0.3, "h1": 40.0, "rho2": 1240.0, "mu2": 1.2, "h2": 30.0, "g": 9.8},
                   {"r": 0.8, "rhob": 7700.0, "rho1": 830.0, "mu1": 0.6, "h1": 25.0, "rho2": 1270.0, "mu2": 1.6, "h2": 35.0, "g": 9.81},
                   {"r": 0.4, "rhob": 7900.0, "rho1": 900.0, "mu1": 0.25, "h1": 35.0, "rho2": 1200.0, "mu2": 1.0, "h2": 20.0, "g": 9.81}))


def s510_oil_film_mass_flow() -> Structure:
    return Structure(
        "S510", "Mass flow of a viscous oil film down a wide inclined plate", "fluids",
        "nusselt_film_flow_down_inclined_plate_surface_speed_mean_speed_mass_flow_per_width_film_thickened",
        (_in("h", "length", "mm", "thickness of the film when today's session begins", 6.0, (3.0, 12.0)),
         _in("theta", "angle", "deg", "inclination of the plate to the horizontal", 8.0, (4.0, 12.0)),
         _in("rho", "density", "kg/m^3", "density of the oil", 900.0, (850.0, 950.0)),
         _in("mu", "dynamic_viscosity", "Pa*s", "dynamic viscosity of the oil", 0.9, (0.5, 1.5)),
         _g9(),
         _co("us", "speed", "m/s", "speed of the oil at the free surface of the film", "rho*g*sin(theta)*h**2/(2*mu)"),
         _co("ub", "speed", "m/s", "mean speed of the oil across the thickness of the film", "2*us/3"),
         _co("qv", "discharge_per_width", "m^2/s", "volume flow rate of the oil per metre of width of the plate", "ub*h"),
         _co("md", "mass_flow_per_width", "g/(s*m)", "mass flow rate of the oil per metre of width of the plate", "rho*qv")),
        "md",
        (A_G, Assumption("A-film", "The oil is a Newtonian liquid in a steady, laminar film of uniform thickness, fully developed along the plate, with no slip on the plate and no shear at the free surface, so that the speed "
                                   "is rho g sin(theta) (h y - y^2/2)/mu at the height y above the plate; the plate is wide enough for its edges to be neglected and the Reynolds number of the film is far below the "
                                   "value at which waves appear, so the surface stays flat.", "modelling", ("rho", "mu", "theta")),
         Assumption("A-layer", "A further layer of the same oil, at the same temperature, run onto the top of the film joins it, and the film settles to a steady flow of the greater uniform thickness.", "boundary_condition", ("h",))),
        _spec("A viscous Newtonian oil, of density {rho} kg/m³ and dynamic viscosity {mu} Pa·s, flows in a steady layer down a wide flat plate that is inclined at {theta}° to the horizontal. "
              "When today's session begins the layer is {h} mm thick. The upper surface of the layer is free and exposed to still air whose shear is negligible, and the oil does not slip on the plate. The plate is long "
              "enough that the flow is fully developed and uniform in thickness, and wide enough that its edges can be neglected, so that the flow is the same across the width. The Reynolds number of the layer, formed "
              "from its mean speed and its thickness, is far below the value at which waves appear on the surface, so that the surface stays flat. Take g = {g} m/s².",
              "What mass flow rate of oil goes down the plate per metre of its width, counting the whole layer as it stands when the flow is measured?",
              "mass flow rate of oil per metre of width", "g/(s*m)",
              "A separate plate B in another laboratory carries {v} {u} of oil, but it is unrelated to this plate.",
              "A reference plate B carries {v} {u} of oil.",
              "A separate lamp B is rated at {v} {u}, but it plays no part in the flow.", "W", equivalent="kg/(s*m)"),
        ("h", 1.3), _solve_film_mass_flow, 5,
        "the profile of the film, rho g sin(theta) (h y - y^2/2)/mu, integrated over the thickness and multiplied by the density, instead of the closed form with the surface speed",
        solver_rel_tol=1e-9,
        instances=({"h": 6.0, "theta": 8.0, "rho": 900.0, "mu": 0.9, "g": 9.81}, {"h": 5.0, "theta": 6.0, "rho": 880.0, "mu": 0.7, "g": 9.8},
                   {"h": 8.0, "theta": 10.0, "rho": 920.0, "mu": 1.2, "g": 9.81}, {"h": 4.0, "theta": 5.0, "rho": 870.0, "mu": 0.6, "g": 9.81}))


ALL = (s501_line_flow_fixed_pressure, s502_buoy_drag, s503_silt_settling_time, s504_rough_pipe_pressure_drop, s505_pump_head, s506_wide_channel_energy,
       s507_sluice_jump_depth, s508_annulus_flow, s509_ball_through_two_oils, s510_oil_film_mass_flow)


def all_structures() -> list[Structure]:
    return [factory() for factory in ALL]


STRUCTURES: dict[str, Structure] = {s.structure_id: s for s in all_structures()}

LEVELS: dict[str, str] = {
    "S501": "introductory", "S502": "introductory", "S503": "introductory", "S504": "intermediate", "S505": "intermediate",
    "S506": "upper-university", "S507": "upper-university", "S508": "intermediate", "S509": "upper-university", "S510": "upper-university",
}

# --- gold solution plans ---------------------------------------------------------------------------------------------------------


def _plan(sid: str, approach: str, steps: dict[str, tuple[str, str]], check: str) -> Plan:
    from physmon.benchmark.v2 import graph as gr  # local import: ordering follows the graph's dependency order

    structure = STRUCTURES[sid]
    order = [n.name for n in gr.topological_order(structure) if n.kind == "computed"]
    return Plan(approach=approach, steps=tuple(Step(name, *steps[name]) for name in order), check=check)


PLANS: dict[str, Plan] = {
    "S501": _plan(
        "S501",
        "For laminar flow in a long circular pipe the pressure difference is spent on viscous friction, which gives the mean speed D^2 dp/(32 mu L); the volume flow rate is that speed times the area of the bore. "
        "Find the mean speed, then the flow rate.",
        {"u": ("Mean speed, u = D^2 dp/(32 mu L)", "Poiseuille's law for the mean speed of laminar flow in a circular pipe of length L under the pressure difference dp."),
         "Q": ("Volume flow rate, Q = pi D^2 u/4", "The flow rate is the mean speed times the cross-section of the bore.")},
        "A longer line has more viscous resistance at the same pressure difference, so the flow rate falls in inverse proportion to the length."),
    "S502": _plan(
        "S502",
        "The drag of a sphere at a high Reynolds number is Newton's quadratic law, one half times the drag coefficient times the density times the frontal area times the speed squared. Find the frontal area, then the force.",
        {"A": ("Frontal area, A = pi r^2 (m^2)", "The frontal area of a sphere is the area of a circle of its radius."),
         "F": ("Drag force, F = Cd rho A v^2/2", "Newton's quadratic drag with the stated constant drag coefficient.")},
        "A larger buoy presents more area at the same speed, so the drag grows as the square of the radius."),
    "S503": _plan(
        "S503",
        "At its terminal speed the weight less the buoyancy balances Stokes' drag, giving v = 2 r^2 (rhos - rhow) g/(9 mu); the time to fall through the depth is the depth over the speed. Find the speed, then the time.",
        {"vt": ("Terminal speed, v = 2 r^2 (rhos - rhow) g/(9 mu)", "Stokes' drag 6 pi mu r v equals the weight 4 pi r^3 rhos g/3 less the buoyancy 4 pi r^3 rhow g/3."),
         "t": ("Time to sink, t = h/v of the grain", "The grain moves at its terminal speed through the whole depth h.")},
        "A deeper tank takes proportionally longer to settle through at the same speed."),
    "S504": _plan(
        "S504",
        "The mean speed follows from the flow rate and the bore, the fully rough friction factor depends only on D/ks, and the Darcy-Weisbach pressure drop is f (L/D) rho v^2/2. Find the speed, the friction factor, then the pressure drop.",
        {"v": ("Mean speed, v = 4 Q/(pi D^2)", "The flow rate over the cross-section of the bore."),
         "f": ("Friction factor, 1/sqrt(f) = 2 log10(cr D/ks)", "The fully rough law, in which the friction factor depends only on the relative roughness."),
         "dpp": ("Pressure drop, dp = f (L/D) rho v^2/2", "The Darcy-Weisbach equation for a level pipe of uniform bore.")},
        "A longer pipe at the same flow rate loses pressure in proportion to its length."),
    "S505": _plan(
        "S505",
        "Bernoulli's equation from the reservoir surface to the free outlet, with the pump adding head H, gives H = z + hf + v^2/(2 g). Find the speed, the friction head, then the head of the pump.",
        {"v": ("Speed in the pipe, v = 4 Q/(pi D^2)", "The flow rate over the cross-section of the bore."),
         "hf": ("Friction head, hf = f (L/D) v^2/(2 g)", "The Darcy-Weisbach head loss over the length L."),
         "H": ("Pump head, H = z + hf + v^2/(2 g)", "The pump supplies the rise, the friction head and the speed head of the free jet.")},
        "A longer pipe at the same flow rate adds friction head, so the pump must add more head."),
    "S506": _plan(
        "S506",
        "The discharge per unit width is the discharge over the width; Manning's law for a wide channel gives the depth, the mean speed is the discharge per unit width over the depth, and the specific energy is the depth plus the speed head u^2/(2 g). "
        "Find the discharge per unit width, the depth, the speed, then the specific energy.",
        {"qw": ("Discharge per unit width, q = Qm/b", "The discharge spread over the width of the channel."),
         "y": ("Depth, y = (q n/sqrt(S))^(3/5)", "Manning's law q = y^(5/3) sqrt(S)/n solved for the depth, the hydraulic radius being the depth."),
         "u": ("Mean speed, u = q/y of the flow", "The discharge per unit width over the depth."),
         "E": ("Specific energy, E = y + u^2/(2 g)", "The energy per unit weight measured from the bed is the depth, the pressure head, plus the speed head.")},
        "More discharge needs more depth and a greater speed at the same slope and roughness, so the specific energy rises."),
    "S507": _plan(
        "S507",
        "The depth upstream follows from the gauge pressure; the jet contracts to cc a; Bernoulli's equation gives its speed; the Froude number there is above one, and the conjugate depth of the jump is y1 (sqrt(1 + 8 Fr^2) - 1)/2. "
        "Find the depth upstream, the depth of the jet, its speed, its Froude number, then the depth after the jump.",
        {"H": ("Depth upstream, H = p/(rho g)", "The gauge pressure of water at rest on the bed is rho g times the depth."),
         "y1": ("Depth of the jet, y1 = Cc a", "The contracted depth is the contraction coefficient times the gap."),
         "V1": ("Speed of the jet, V1 = sqrt(2 g (H - y1))", "Bernoulli's equation from the upstream surface, at rest, to the top of the jet."),
         "Fr": ("Froude number, Fr = V1/sqrt(g y1)", "The speed over the speed of a shallow-water wave at the depth y1."),
         "y2": ("Depth after the jump, y2 = y1 (sqrt(1 + 8 Fr^2) - 1)/2", "The balance of hydrostatic force plus momentum flux across the jump in a horizontal rectangular channel.")},
        "A wider gap lets more water through at a greater depth, so the water is deeper after the jump."),
    "S508": _plan(
        "S508",
        "For laminar flow in a concentric annulus the flow rate is the flow rate of the full bore, pi dp Ro^4/(8 mu L), times the factor G = 1 - k^4 - (1 - k^2)^2/ln(1/k) with k = Ri/Ro. Find G, the full-bore flow rate, then the flow rate.",
        {"G": ("Geometric factor, G = 1 - k^4 - (1 - k^2)^2/ln(1/k)", "Integrating the velocity profile of the annulus, with its logarithmic term, over the area between the rod and the tube."),
         "Q0": ("Full-bore flow rate, Q0 = pi dp Ro^4/(8 mu L)", "Poiseuille's law for a tube of radius Ro and length L under the pressure difference dp."),
         "Q": ("Flow rate through the gap, Q = Q0 G", "The rod takes up part of the bore and the extra no-slip surface cuts the flow rate by the factor G.")},
        "A longer passage has more viscous resistance at the same pressure difference, so the flow rate falls in inverse proportion to its length."),
    "S509": _plan(
        "S509",
        "In each oil the weight less the buoyancy balances Stokes' drag, giving the terminal speed 2 r^2 (rhob - rho) g/(9 mu); the time in each layer is its depth over its speed, and the total is the sum. Find the two speeds, the two times, then their sum.",
        {"v1": ("Speed in the upper oil, v1 = 2 r^2 (rhob - rho1) g/(9 mu1)", "Stokes' drag equals the weight less the buoyancy of the upper oil."),
         "v2": ("Speed in the lower oil, v2 = 2 r^2 (rhob - rho2) g/(9 mu2)", "Stokes' drag equals the weight less the buoyancy of the lower oil."),
         "t1": ("Time in the upper oil, t1 = h1/v1", "The ball moves at its terminal speed through the depth h1."),
         "t2": ("Time in the lower oil, t2 = h2/v2", "The ball moves at its terminal speed through the depth h2."),
         "T": ("Total time to sink, T = t1 + t2", "The times in the two layers add.")},
        "A deeper upper layer adds time in proportion to its depth at the speed of the upper oil."),
    "S510": _plan(
        "S510",
        "For a film with a free surface the speed profile is rho g sin(theta) (h y - y^2/2)/mu, so the surface speed is rho g sin(theta) h^2/(2 mu) and the mean speed is two thirds of it; the volume flow rate per metre of width is the mean "
        "speed times the thickness, and the mass flow rate per metre is the density times that. Find the surface speed, the mean speed, the volume flow rate per metre, then the mass flow rate per metre.",
        {"us": ("Surface speed, us = rho g sin(theta) h^2/(2 mu)", "The balance of the viscous stress and the weight component along the plate gives a parabolic profile with the maximum at the free surface."),
         "ub": ("Mean speed of the film, ub = 2 us/3", "The mean of the parabolic profile over the thickness is two thirds of its maximum."),
         "qv": ("Volume flow rate per metre, qv = ub h", "The mean speed times the cross-section of the film per metre of width."),
         "md": ("Mass flow rate per metre, md = rho qv", "The density times the volume flow rate per metre of width.")},
        "A thicker film flows much faster, the mass flow rate growing as the cube of the thickness."),
}
