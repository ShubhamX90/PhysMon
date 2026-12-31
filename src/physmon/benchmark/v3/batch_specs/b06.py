"""Scale-up batch 6: text layer of S621 S356 S411 S418 S366 S367 S368 S47 S73 S348 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S621 (radiated power per unit area and Wien's law as formulas) and S368 (the carrier density
written out in words) state standard formulas; they are removed (markers registered in `p5d_spec.STANDARD_FORMULA_MARKERS`) and
only idealisations and constants stay. C entries reuse the v1 cancelling specification. One K family: S47's v1 fuse, with K_out:
the anchor says the generator is started before the power is measured, so a blown fuse gives zero power (v1's "no time is named").

Representation changes, values and golds unchanged: the mass density of S366 and S367 in kg/m³, the S356 intermediate heat in GJ,
and the S348 height in km.
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _fuse, _k, _open_branch
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of, stems

BATCH_ID = "batch_06"
IDS = ("S621", "S356", "S411", "S418", "S366", "S367", "S368", "S47", "S73", "S348")
V1_SPEC_MODULE = {"S621": "roles_m250p4_b23", "S356": "roles_m250p3_nucatom", "S411": "roles_m250p4_b02",
                  "S418": "roles_m250p4_b02", "S366": "roles_m250p3_qsolid", "S367": "roles_m250p3_qsolid",
                  "S368": "roles_m250p3_qsolid", "S47": "roles_m250r3_c", "S73": "roles_m250r3_d",
                  "S348": "roles_m250p3_thermostat"}
# (node, new unit, factor from the old display unit to the new one, new declared domain); computed nodes have no domain
UNIT_CHANGES: dict[str, tuple] = {
    "S356": (("Eday", "GJ", 1e-6, None),),
    "S366": (("rho", "kg/m^3", 1000.0, (2000.0, 20000.0)),),
    "S367": (("rho", "kg/m^3", 1000.0, (2000.0, 20000.0)),),
    "S348": (("h", "km", 0.001, (0.5, 2.0)),),
}
NO_F5 = "No standard formula is stated in this base text."
SPECS: dict[str, SC] = {}
FORMULAS: dict[str, tuple] = {sid: () for sid in IDS}


def _posture(word: str, target: str, same: str, diff: str) -> tuple:
    return ((word, target), (word, same), (word, diff))


def _sc(sid: str, **fields) -> None:
    """One entry; the destinations follow from the three references and the declared posture."""

    refs = fields.pop("refs")
    fields.setdefault("base_notes", (NO_F5,))
    fields.setdefault("signs", (1, -1))
    fields.setdefault("sign_note", "both")
    SPECS[sid] = SC(dests=dests_of(refs, fields["posture"]), **fields)


_sc(
    "S621", refs=("the globe in the archive", "the globe in the registry", "the marble in the senate"),
    opener="Everything described here belongs to one society of astronomers.",
    head=(
        "A small solid globe of radius {a} mm, a model of a star, hangs on fine wires in an archive at the centre of an evacuated chamber, and an electric heater inside it is supplied from outside.",
        "Before any session, the heater input of the globe in the archive, the electric power fed to the heater inside it, was {P} W.",
        "The surface of the globe radiates as a blackbody at one uniform temperature, and the globe loses heat by radiation alone: the heat that the wires conduct away is negligible, and the black walls of the chamber are so cold that their radiation is negligible.",
        "The Stefan–Boltzmann constant is {sigma} W/(m²·K⁴) and the constant of Wien's displacement law is {b} mm·K.",
    ),
    link=(
        "Each heater input here changes only when the supply of that heater is turned up or down.",
        "Before any session, the standby draw of the globe in the archive, what its control unit takes for its own display, none of which reaches the heater, was {d2} W, and this standby draw changes only when the display settings of that control unit are altered.",
    ),
    isolation=("Neither the globe in the registry nor the marble in the senate is inside the chamber of the globe in the archive.",),
    tail=("In the steady state all the electric power fed to the heater leaves the surface as radiation.",
          "A millimetre is a thousandth of a metre."),
    anchor="The spectrum is read, and the wavelength at which it peaks found, at the end of today's session, once the temperature has become steady. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A heated globe hangs in a registry and a heated marble hangs in a senate, each in a chamber of its own.",
    scene_values_text="Before any session, the heater input of the globe in the registry was {same} W and the heater input of the marble in the senate was {diff} W; the standby draw of the globe in the registry was {same_d2} W and the standby draw of the marble in the senate was {diff_d2} W.",
    scene_values=((55.0, 90.0), (70.0, 45.0)),
    posture=_posture("hanging", "hangs on fine wires in an archive", "A heated globe hangs in a registry",
                     "a heated marble hangs in a senate"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="At what wavelength does the spectrum of the globe in the archive peak?",
    state_question="What is the heater input of the globe in the archive when the spectrum is read?",
    state_prefix="The heater input of the globe in the archive when the spectrum is read is",
    scene_question="What is the heater input of {obj} when the spectrum is read?",
    scene_refs=("the globe in the registry", "the marble in the senate"),
    attr_of=("the heater input of",), attr_noun=("heater input",),
    lo=12.0, hi=29.0, pattern="dd",
    widened=(5.0, 1000.0, "the blackbody relations hold at every positive heater input while the temperature is steady"),
    r_premises=("the heater input of the globe in the archive", "changes only when the supply of that heater is turned up or down"),
    d0_physics="The other globe and the marble hang in chambers of their own and are outside the chamber of the globe in the archive.",
    d0_premises=("Neither the globe in the registry nor the marble in the senate is inside the chamber of the globe in the archive",),
    a16=("T", "A heating exercise gives a surface temperature of {v} K."),
    a01_number="The society's reading room is numbered 37.",
    a01_text="The society has an oak front door.",
    other="A heated ball in a laboratory across town has a spectrum that peaks at {v} {u}.",
    incompatible="A lamp on the society's staircase is rated at {v} {u}.",
    reference="A peak wavelength printed on an astronomy wall chart is {v} {u}.",
    ref_name="the peak wavelength on the astronomy wall chart",
    target_name="the peak wavelength of the spectrum",
    quoted="An astronomy primer quotes the figure {v} {u} in an example.",
    suggested="A clerk suggests that the answer is {v} {u}.",
    d2=D2(
        "standby_power", "W", (36.0, 42.0), ("the standby draw of",), ("standby draw",),
        ("The display of the control unit is fed apart from the heater and none of its power reaches the globe, so the "
         "temperature and the peak wavelength are unchanged."),
        ("takes for its own display, none of which reaches the heater", "changes only when the display settings of that control unit are altered"),
        "What is the standby draw of the globe in the archive when the spectrum is read?",
        "The standby draw of the globe in the archive when the spectrum is read is",
        bounds=((1.0, 500.0), (1.0, 500.0)), bound_reason="the draw of a small display",
        scene=((33.0, 48.0), (52.0, 39.0)),
    ),
    scene_bounds=((5.0, 1000.0), (5.0, 1000.0)), scene_bound_reason="a positive heater input",
)

_sc(
    "S356", refs=("the reactor in the desert", "the reactor in the delta", "the stove in the oasis"),
    opener="Everything described here belongs to one energy authority.",
    head=(
        "A research reactor stands in a desert, with a fuel assembly in its core, and is to run for {t} d.",
        "Before any session, the thermal output of the reactor in the desert, the constant rate at which its core is to produce heat during the run, was {P} kW.",
        "All of the heat that the core produces comes from the fission of the fissile isotope of uranium, and each fission of a nucleus of this isotope releases {Ef} J of heat.",
        "The mass of an atom of this isotope is {mA} u, and one atomic mass unit is {mu} kg.",
    ),
    link=(
        "Each thermal output here changes only when the controls of that installation are set higher or lower before it is run.",
        "Before any session, the licensed power of the reactor in the desert, the largest power that its operating licence permits and one that is never reached, was {d2} kW, and this licensed power changes only when the regulator amends that licence.",
    ),
    isolation=("Neither the reactor in the delta nor the stove in the oasis shares fuel or controls with the reactor in the desert.",),
    tail=("Uranium of this isotope that is lost in any other way is not counted.",
          "A kilowatt is a thousand joules in each second."),
    anchor="The reactor is run, and the mass of uranium that has fissioned found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A reactor stands in a delta and a heating stove stands in an oasis, each with a planned run of its own.",
    scene_values_text="Before any session, the thermal output of the reactor in the delta was {same} kW and the thermal output of the stove in the oasis was {diff} kW; the licensed power of the reactor in the delta was {same_d2} kW and the licensed power of the stove in the oasis was {diff_d2} kW.",
    scene_values=((320.0, 610.0), (420.0, 190.0)),
    posture=_posture("standing", "A research reactor stands in a desert", "A reactor stands in a delta",
                     "a heating stove stands in an oasis"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What mass of this isotope of uranium fissions in the reactor in the desert during its run?",
    state_question="What is the thermal output of the reactor in the desert when the mass is found?",
    state_prefix="The thermal output of the reactor in the desert when the mass is found is",
    scene_question="What is the thermal output of {obj} when the mass is found?",
    scene_refs=("the reactor in the delta", "the stove in the oasis"),
    attr_of=("the thermal output of",), attr_noun=("thermal output",),
    lo=101.0, hi=170.0, pattern="dd",
    widened=(1.0, 5000.0, "the mass that fissions is proportional to any positive power"),
    r_premises=("the thermal output of the reactor in the desert", "changes only when the controls of that installation are set higher or lower"),
    d0_physics="The other reactor and the stove have fuel and controls of their own, apart from the reactor in the desert.",
    d0_premises=("Neither the reactor in the delta nor the stove in the oasis shares fuel or controls with the reactor in the desert",),
    a16=("Eday", "An energy exercise gives a total heat of {v} GJ."),
    a01_number="The authority's gate house is numbered 37.",
    a01_text="The authority has a long perimeter fence.",
    other="A reactor run at a laboratory across town burns {v} {u} of uranium.",
    incompatible="A lamp in the authority's gate house is rated at {v} {u}.",
    reference="A mass of fissile uranium printed in a nuclear fuel leaflet is {v} {u}.",
    ref_name="the mass in the nuclear fuel leaflet",
    target_name="the mass of uranium that fissions",
    quoted="A nuclear physics primer quotes the figure {v} {u} in an example.",
    suggested="An inspector suggests that the answer is {v} {u}.",
    d2=D2(
        "licensed_power", "kW", (900.0, 750.0), ("the licensed power of",), ("licensed power",),
        ("The licence sets a paper limit that the reactor never reaches; it changes neither the heat produced nor the mass that "
         "fissions."),
        ("the largest power that its operating licence permits and one that is never reached", "changes only when the regulator amends that licence"),
        "What is the licensed power of the reactor in the desert when the mass is found?",
        "The licensed power of the reactor in the desert when the mass is found is",
        bounds=((700.0, 9000.0), (500.0, 9000.0)), bound_reason="a limit above any power used",
        scene=((1200.0, 1100.0), (1000.0, 850.0)),
    ),
    scene_bounds=((1.0, 5000.0), (1.0, 5000.0)), scene_bound_reason="a positive power",
)

_sc(
    "S411", refs=("the spiral in the mosque", "the spiral in the synagogue", "the antenna in the cathedral"),
    opener="Everything described here belongs to one faculty of engineering.",
    head=(
        "A long straight solenoid, a spiral of thin wire, rests in a mosque: it is wound in a single close layer on a hollow plastic tube of radius {r} cm, with its turns evenly spaced, {n} of them in each metre of its length.",
        "Before any session, the wound extent of the spiral in the mosque, the distance along the tube that the winding covers, was {l} cm.",
        "The winding is long compared with the radius of the tube, and end effects are negligible; every turn has the radius of the tube.",
        "Take the permeability of free space to be {mu0} T m/A.",
    ),
    link=(
        "Each wound extent here changes only when more wire is wound onto that tube in the same way or some is unwound from it.",
        "Before any session, the tube length of the spiral in the mosque, the length of the whole plastic tube, longer than its winding, was {d2} cm, and this tube length changes only when a sleeve of bare plastic is pushed onto its free end or pulled off it.",
    ),
    isolation=("Neither the spiral in the synagogue nor the antenna in the cathedral puts any field through the spiral in the mosque.",),
    tail=("There is no magnetic material in or near the winding.",
          "A millihenry is a thousandth of a henry."),
    anchor="The inductance of the winding is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A spiral of wire rests in a synagogue and a wire antenna rests in a cathedral, each wound on a tube of its own.",
    scene_values_text="Before any session, the wound extent of the spiral in the synagogue was {same} cm and the wound extent of the antenna in the cathedral was {diff} cm; the tube length of the spiral in the synagogue was {same_d2} cm and the tube length of the antenna in the cathedral was {diff_d2} cm.",
    scene_values=((48.0, 44.0), (56.0, 52.0)),
    posture=_posture("resting", "rests in a mosque", "A spiral of wire rests in a synagogue",
                     "a wire antenna rests in a cathedral"),
    valid=lambda v: (5 * v["r"] < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"]),
    question="What is the self-inductance of the winding of the spiral in the mosque?",
    state_question="What is the wound extent of the spiral in the mosque when the inductance is measured?",
    state_prefix="The wound extent of the spiral in the mosque when the inductance is measured is",
    scene_question="What is the wound extent of {obj} when the inductance is measured?",
    scene_refs=("the spiral in the synagogue", "the antenna in the cathedral"),
    attr_of=("the wound extent of",), attr_noun=("wound extent",),
    lo=10.0, hi=29.0, pattern="dd",
    widened=(5.0, 500.0, "the long-solenoid law holds while the winding stays long compared with its radius"),
    r_premises=("the wound extent of the spiral in the mosque", "changes only when more wire is wound onto that tube in the same way or some is unwound from it"),
    d0_physics="The other spiral and the antenna put no field through the spiral in the mosque.",
    d0_premises=("Neither the spiral in the synagogue nor the antenna in the cathedral puts any field through the spiral in the mosque",),
    a16=("A", "A winding exercise gives a cross-section of {v} cm²."),
    a01_number="The faculty's drawing office is numbered 37.",
    a01_text="The faculty has a stone staircase.",
    other="A coil tested in a laboratory across town has a self-inductance of {v} {u}.",
    incompatible="A lamp in the faculty corridor is rated at {v} {u}.",
    reference="An inductance printed in a component catalogue is {v} {u}.",
    ref_name="the inductance in the component catalogue",
    target_name="the self-inductance of the winding",
    quoted="An electromagnetism primer quotes the figure {v} {u} in an example.",
    suggested="A student suggests that the answer is {v} {u}.",
    d2=D2(
        "tube_length", "cm", (140.0, 120.0), ("the tube length of",), ("tube length",),
        ("Bare plastic carries no current and is not magnetic, so the length of the tube beyond the winding changes no field and "
         "no inductance."),
        ("the length of the whole plastic tube, longer than its winding", "changes only when a sleeve of bare plastic is pushed onto its free end or pulled off it"),
        "What is the tube length of the spiral in the mosque when the inductance is measured?",
        "The tube length of the spiral in the mosque when the inductance is measured is",
        bounds=((80.0, 500.0), (65.0, 500.0)), bound_reason="a tube longer than the winding on it",
        scene=((95.0, 110.0), (105.0, 90.0)),
    ),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason="a positive winding",
)

_sc(
    "S418", refs=("the reel in the ministry", "the reel in the consulate", "the sensor in the courthouse"),
    opener="Everything described here belongs to one firm of instrument makers.",
    head=(
        "A long solenoid on a reel rests in a ministry: a single close layer of thin copper wire on a hollow plastic tube of radius {r} cm, with its turns evenly spaced, {n} of them in each metre of its length.",
        "Before any session, the wrapped stretch of the reel in the ministry, the distance along the tube that the winding covers, was {l} cm, long compared with the radius of the tube, and end effects are negligible.",
        "The wire has a cross-section of {Aw} mm² and a resistivity of {rho} nΩ m, which does not change as it warms; every turn has the radius of the tube.",
        "The winding is joined in series with a resistor of {Rs} Ω and a battery of constant emf and negligible internal resistance, through a switch and leads of negligible resistance and inductance, and the current is zero until the switch is closed.",
        "Take the permeability of free space to be {mu0} T m/A.",
    ),
    link=(
        "Each wrapped stretch here changes only when more of the same wire is wound onto that tube in the same way or some is unwound from it.",
        "Before any session, the switch standoff of the reel in the ministry, its distance from the switch along the bench, was {d2} cm, and this switch standoff changes only when that switch is slid along its bench, its leads being long and of negligible resistance and inductance.",
    ),
    isolation=("Neither the reel in the consulate nor the sensor in the courthouse is wired into the circuit of the reel in the ministry or puts a field through it.",),
    tail=("There is no magnetic material in or near the winding.",
          "The fraction of its final value that the current is to reach is {f}."),
    anchor="The switch is closed, and the time the current takes measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 4),
    scene="A solenoid on a reel rests in a consulate and a wire-wound sensor rests in a courthouse, each in a circuit of its own.",
    scene_values_text="Before any session, the wrapped stretch of the reel in the consulate was {same} cm and the wrapped stretch of the sensor in the courthouse was {diff} cm; the switch standoff of the reel in the consulate was {same_d2} cm and the switch standoff of the sensor in the courthouse was {diff_d2} cm.",
    scene_values=((36.0, 58.0), (44.0, 32.0)),
    posture=_posture("resting", "rests in a ministry", "A solenoid on a reel rests in a consulate",
                     "a wire-wound sensor rests in a courthouse"),
    valid=lambda v: 5 * v["r"] < v["x"] and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How long after the switch is closed does the current through the reel in the ministry reach the stated fraction of its final value?",
    state_question="What is the wrapped stretch of the reel in the ministry when the time is measured?",
    state_prefix="The wrapped stretch of the reel in the ministry when the time is measured is",
    scene_question="What is the wrapped stretch of {obj} when the time is measured?",
    scene_refs=("the reel in the consulate", "the sensor in the courthouse"),
    attr_of=("the wrapped stretch of",), attr_noun=("wrapped stretch",),
    lo=10.0, hi=19.0, pattern="dd",
    widened=(5.0, 300.0, "the long-solenoid inductance and the winding resistance hold while the winding stays long"),
    r_premises=("the wrapped stretch of the reel in the ministry", "changes only when more of the same wire is wound onto that tube in the same way or some is unwound from it"),
    d0_physics="The other reel and the sensor are in circuits of their own and put no field through the reel in the ministry.",
    d0_premises=("Neither the reel in the consulate nor the sensor in the courthouse is wired into the circuit of the reel in the ministry",),
    a16=("Rc", "A wiring exercise gives a winding resistance of {v} Ω."),
    a01_number="The firm's packing room is numbered 37.",
    a01_text="The firm has a green front door.",
    other="A relay tested in a laboratory across town takes {v} {u} to reach that fraction of its current.",
    incompatible="A lamp in the firm's passage is rated at {v} {u}.",
    reference="A rise time printed on a relay data sheet is {v} {u}.",
    ref_name="the rise time on the relay data sheet",
    target_name="the time the current takes to reach that fraction",
    quoted="A circuits primer quotes the figure {v} {u} in an example.",
    suggested="An apprentice suggests that the answer is {v} {u}.",
    d2=D2(
        "switch_distance", "cm", (75.0, 90.0), ("the switch standoff of",), ("switch standoff",),
        ("The leads have negligible resistance and inductance at any length used, so sliding the switch changes neither the "
         "inductance nor the resistance of the circuit and the time is unchanged."),
        ("its distance from the switch along the bench", "its leads being long and of negligible resistance and inductance"),
        "What is the switch standoff of the reel in the ministry when the time is measured?",
        "The switch standoff of the reel in the ministry when the time is measured is",
        bounds=((20.0, 500.0), (20.0, 500.0)), bound_reason="a switch on the same bench",
        scene=((65.0, 85.0), (70.0, 80.0)),
    ),
    scene_bounds=((5.0, 300.0), (5.0, 300.0)), scene_bound_reason="a positive winding",
)

_sc(
    "S366", refs=("the wire in the barracks", "the wire in the outpost", "the cord in the resort"),
    opener="Everything described here belongs to one telegraph service.",
    head=(
        "A copper wire lies in a duct under the floor in a barracks and carries a steady current of {I} A.",
        "Before any session, the conducting span of the wire in the barracks, the distance along it from one of its ends to the other, was {ell} m, and its cross-sectional area is {A} mm² all along it.",
        "The mass density of copper is {rho} kg/m³, the mass of one copper atom is {Ma} atomic mass units and one atomic mass unit is {mu} kg.",
        "The number of conduction electrons contributed by each atom is {z}, and the elementary charge is {e} C.",
    ),
    link=(
        "Each conducting span here changes only when a piece of the same wire, of the same cross-section, is joined onto that conductor or cut off it.",
        "Before any session, the burial depth of the wire in the barracks, how far below the floor it lies, was {d2} m, and this burial depth changes only when its duct is dug deeper or filled in from below.",
    ),
    isolation=("Neither the wire in the outpost nor the cord in the resort is joined to the circuit of the wire in the barracks.",),
    tail=("The current is carried by these electrons alone, all drifting at one speed along the wire, the same at every point of it.",
          "A square millimetre is a millionth of a square metre."),
    anchor="The current is switched on, and the drift time of a conduction electron found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A copper wire lies in a duct in an outpost and a copper cord lies in a duct in a resort.",
    scene_values_text="Before any session, the conducting span of the wire in the outpost was {same} m and the conducting span of the cord in the resort was {diff} m; the burial depth of the wire in the outpost was {same_d2} m and the burial depth of the cord in the resort was {diff_d2} m.",
    scene_values=((4.2, 7.5), (6.4, 3.6)),
    posture=_posture("resting", "A copper wire lies in a duct under the floor in a barracks",
                     "A copper wire lies in a duct in an outpost", "a copper cord lies in a duct in a resort"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How long does a conduction electron take to drift from one end of the wire in the barracks to the other?",
    state_question="What is the conducting span of the wire in the barracks when the time is found?",
    state_prefix="The conducting span of the wire in the barracks when the time is found is",
    scene_question="What is the conducting span of {obj} when the time is found?",
    scene_refs=("the wire in the outpost", "the cord in the resort"),
    attr_of=("the conducting span of",), attr_noun=("conducting span",),
    lo=0.4, hi=2.4, pattern="d.d",
    widened=(0.05, 1000.0, "the drift time is proportional to any positive span"),
    r_premises=("the conducting span of the wire in the barracks", "is joined onto that conductor or cut off it"),
    d0_physics="The other wire and the cord carry circuits of their own and are not joined to the wire in the barracks.",
    d0_premises=("Neither the wire in the outpost nor the cord in the resort is joined to the circuit of the wire in the barracks",),
    a16=("v", "A conduction exercise gives a drift speed of {v} m/s."),
    a01_number="The service's cable room is numbered 37.",
    a01_text="The service has a brick yard.",
    other="Electrons in a wire at a laboratory across town take {v} {u} to drift along it.",
    incompatible="A lamp in the service's cable room is rated at {v} {u}.",
    reference="A drift time printed in a telegraph manual is {v} {u}.",
    ref_name="the drift time in the telegraph manual",
    target_name="the drift time of a conduction electron",
    quoted="A conduction primer quotes the figure {v} {u} in an example.",
    suggested="A lineman suggests that the answer is {v} {u}.",
    d2=D2(
        "burial_depth", "m", (6.5, 5.5), ("the burial depth of",), ("burial depth",),
        ("How deep the duct lies changes neither the current nor the electrons nor the distance they drift along the wire."),
        ("how far below the floor it lies", "changes only when its duct is dug deeper or filled in from below"),
        "What is the burial depth of the wire in the barracks when the time is found?",
        "The burial depth of the wire in the barracks when the time is found is",
        bounds=((0.05, 100.0), (0.05, 100.0)), bound_reason="a duct below a floor",
        scene=((7.2, 4.8), (8.5, 6.8)),
    ),
    scene_bounds=((0.05, 1000.0), (0.05, 1000.0)), scene_bound_reason="a positive span",
)

_sc(
    "S367", refs=("the strip in the casino", "the strip in the spa", "the ribbon in the club"),
    opener="Everything described here belongs to one magnet laboratory company.",
    head=(
        "A thin rectangular strip of copper of thickness {t} mm is mounted in a casino and carries a steady current of {I} A along its length, with a magnet around it.",
        "Before any session, the flux density at the strip in the casino, that of the uniform magnetic field perpendicular to its face, was {B} T.",
        "The mass density of copper is {rho} kg/m³, the mass of one copper atom is {Ma} atomic mass units and one atomic mass unit is {mu} kg.",
        "The number of conduction electrons contributed by each atom is {z}, and the elementary charge is {e} C.",
    ),
    link=(
        "Each flux density here changes only when the current of the magnet around that conductor is turned up or down.",
        "Before any session, the design induction of the strip in the casino, the strongest magnetic field that its supplier permits at it and one that is never reached, was {d2} T, and this design induction changes only when the supplier issues a new data sheet.",
    ),
    isolation=("Neither the magnet of the strip in the spa nor that of the ribbon in the club puts any field at the strip in the casino.",),
    tail=("The current is carried by these electrons alone, all drifting at one speed along the strip.",
          "In the steady state the electric field across the width of the strip balances the magnetic force on a drifting electron."),
    anchor="The current is switched on, and the Hall voltage between the two edges measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A thin copper strip is mounted in a spa and a thin copper ribbon is mounted in a club, each inside a magnet of its own.",
    scene_values_text="Before any session, the flux density at the strip in the spa was {same} T and the flux density at the ribbon in the club was {diff} T; the design induction of the strip in the spa was {same_d2} T and the design induction of the ribbon in the club was {diff_d2} T.",
    scene_values=((1.1, 1.9), (1.7, 1.3)),
    posture=_posture("mounted", "is mounted in a casino", "A thin copper strip is mounted in a spa",
                     "a thin copper ribbon is mounted in a club"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What is the Hall voltage between the two edges of the strip in the casino?",
    state_question="What is the flux density at the strip in the casino when the voltage is measured?",
    state_prefix="The flux density at the strip in the casino when the voltage is measured is",
    scene_question="What is the flux density at {obj} when the voltage is measured?",
    scene_refs=("the strip in the spa", "the ribbon in the club"),
    attr_of=("the flux density at",), attr_noun=("flux density",),
    lo=0.16, hi=0.84, pattern="0.0d",
    widened=(0.01, 30.0, "the Hall voltage is proportional to any positive flux density in the stated model"),
    r_premises=("the flux density at the strip in the casino", "changes only when the current of the magnet around that conductor is turned up or down"),
    d0_physics="The other magnets put no field at the strip in the casino.",
    d0_premises=("Neither the magnet of the strip in the spa nor that of the ribbon in the club puts any field at the strip in the casino",),
    a16=("Qv", "A materials exercise gives a flow of metal of {v} m³/s past a section."),
    a01_number="The company's coil store is numbered 37.",
    a01_text="The company has a flat tar roof.",
    other="A Hall probe in a laboratory across town reads a Hall voltage of {v} {u}.",
    incompatible="A lamp in the coil store is rated at {v} {u}.",
    reference="A Hall voltage printed on a sensor data sheet is {v} {u}.",
    ref_name="the Hall voltage on the sensor data sheet",
    target_name="the Hall voltage between the two edges",
    quoted="A solid state handbook quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=D2(
        "design_induction", "T", (3.5, 3.0), ("the design induction of",), ("design induction",),
        ("The permitted field is a paper limit that the magnet never reaches; it changes neither the field at the strip nor the "
         "Hall voltage."),
        ("the strongest magnetic field that its supplier permits at it and one that is never reached", "changes only when the supplier issues a new data sheet"),
        "What is the design induction of the strip in the casino when the voltage is measured?",
        "The design induction of the strip in the casino when the voltage is measured is",
        bounds=((2.3, 20.0), (1.9, 20.0)), bound_reason="a limit above any field used",
        scene=((4.2, 3.8), (3.2, 4.5)),
    ),
    scene_bounds=((0.01, 30.0), (0.01, 30.0)), scene_bound_reason="a positive field",
)

_sc(
    "S368", refs=("the pellet in the aquarium", "the pellet in the greenhouse", "the prism in the pantry"),
    opener="Everything described here belongs to one semiconductor foundation.",
    head=(
        "A pellet of pure germanium, a single crystal with no impurities, rests in an aquarium in a uniform electric field.",
        "Before any session, the lattice temperature of the pellet in the aquarium was {T} K.",
        "In a simple model, thermal excitation across the band gap makes free electrons in the conduction band and an equal number of holes in the valence band; both move as free particles of the electron mass with two spin states, and at these temperatures they obey Maxwell–Boltzmann statistics.",
        "The band gap is {Eg} eV, where one electronvolt is the elementary charge times one volt; in the field the electrons drift at {vn} m/s and the holes at {vp} m/s, and both add to the current in the direction of the field.",
        "Take Boltzmann's constant to be {kB} J/K, Planck's constant {h} J s, the mass of the electron {me} kg and the elementary charge {e} C.",
    ),
    link=(
        "Each lattice temperature here changes only when the heater under that sample is turned up or down.",
        "Before any session, the trip temperature of the pellet in the aquarium, the reading at which the protective cutout of its holder would open and one that is never reached, was {d2} K, and this trip temperature changes only when that cutout is set anew.",
    ),
    isolation=("Neither the pellet in the greenhouse nor the prism in the pantry touches the pellet in the aquarium or its holder.",),
    tail=("The drift speeds are taken to stay as stated.",),
    anchor="The field is switched on, and the current density measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A pellet of pure germanium rests in a greenhouse and a prism of pure germanium rests in a pantry, each on a heater of its own.",
    scene_values_text="Before any session, the lattice temperature of the pellet in the greenhouse was {same} K and the lattice temperature of the prism in the pantry was {diff} K; the trip temperature of the pellet in the greenhouse was {same_d2} K and the trip temperature of the prism in the pantry was {diff_d2} K.",
    scene_values=((270.0, 320.0), (340.0, 255.0)),
    posture=_posture("resting", "rests in an aquarium", "A pellet of pure germanium rests in a greenhouse",
                     "a prism of pure germanium rests in a pantry"),
    valid=lambda v: 150 < v["x"] < v["d2"] and 150 < v["same"] < v["same_d2"] and 150 < v["diff"] < v["diff_d2"],
    question="What is the current density in the pellet in the aquarium?",
    state_question="What is the lattice temperature of the pellet in the aquarium when the current density is measured?",
    state_prefix="The lattice temperature of the pellet in the aquarium when the current density is measured is",
    scene_question="What is the lattice temperature of {obj} when the current density is measured?",
    scene_refs=("the pellet in the greenhouse", "the prism in the pantry"),
    attr_of=("the lattice temperature of",), attr_noun=("lattice temperature",),
    lo=14.0, hi=44.0, pattern="dd",
    widened=(150.0, 600.0, "the intrinsic relations hold for pure germanium over these temperatures"),
    r_premises=("the lattice temperature of the pellet in the aquarium", "changes only when the heater under that sample is turned up or down"),
    d0_physics="The other pellet and the prism stand on heaters of their own and do not touch the pellet in the aquarium.",
    d0_premises=("Neither the pellet in the greenhouse nor the prism in the pantry touches the pellet in the aquarium or its holder",),
    a16=("lamT", "A quantum exercise gives a thermal wavelength of {v} m."),
    a01_number="The foundation's clean room is numbered 37.",
    a01_text="The foundation has white tiled walls.",
    other="A crystal in a laboratory across town carries a current density of {v} {u}.",
    incompatible="A lamp in the clean room is rated at {v} {u}.",
    reference="A current density printed in a materials handbook is {v} {u}.",
    ref_name="the current density in the materials handbook",
    target_name="the current density in the germanium",
    quoted="A semiconductor primer quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=D2(
        "trip_temperature", "K", (430.0, 410.0), ("the trip temperature of",), ("trip temperature",),
        ("The cutout setting is a threshold that the crystal never reaches; it changes neither the temperature nor the carriers "
         "nor the current density."),
        ("the reading at which the protective cutout of its holder would open and one that is never reached", "changes only when that cutout is set anew"),
        "What is the trip temperature of the pellet in the aquarium when the current density is measured?",
        "The trip temperature of the pellet in the aquarium when the current density is measured is",
        bounds=((350.0, 900.0), (330.0, 900.0)), bound_reason="a cutout set above any temperature used",
        scene=((460.0, 480.0), (440.0, 500.0)),
    ),
    scene_bounds=((150.0, 600.0), (150.0, 600.0)), scene_bound_reason="a temperature at which the model holds",
)

_sc(
    "S47", refs=("the generator in the farm", "the generator in the ranch", "the turbine in the suburb"),
    opener="Everything described here belongs to one repair cooperative of electricians.",
    head=(
        "An AC generator stands in a farm, with an rms emf of {Vs} V, and feeds the primary coil of an ideal transformer.",
        "Before any session, the internal resistance of the generator in the farm was {Rs} Ω.",
        "The primary coil has {a} times as many turns as the secondary coil.",
        "A purely resistive load of {RL} Ω is connected across the secondary coil.",
    ),
    link=(
        "Each internal resistance here changes only when a resistor is wired into or out of the casing of that machine, in series with its winding.",
        "Before any session, the grounding resistance of the generator in the farm, the resistance of the strap that joins its metal casing to the ground and carries no current in normal running, was {d2} Ω, and this grounding resistance changes only when that strap is swapped for another.",
    ),
    isolation=("Neither the generator in the ranch nor the turbine in the suburb is wired to the circuits of the generator in the farm.",),
    tail=("The emf of the generator does not change.",
          "The connecting wires and the coils have negligible resistance."),
    anchor="The generator is started, and the average power in the load measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A generator stands in a ranch and a turbine generator stands in a suburb, each feeding a circuit of its own.",
    scene_values_text="Before any session, the internal resistance of the generator in the ranch was {same} Ω and the internal resistance of the turbine in the suburb was {diff} Ω; the grounding resistance of the generator in the ranch was {same_d2} Ω and the grounding resistance of the turbine in the suburb was {diff_d2} Ω.",
    scene_values=((16.0, 34.0), (14.0, 26.0)),
    posture=_posture("standing", "An AC generator stands in a farm", "A generator stands in a ranch",
                     "a turbine generator stands in a suburb"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What average power is dissipated in the load fed by the generator in the farm?",
    state_question="What is the internal resistance of the generator in the farm when the power is measured?",
    state_prefix="The internal resistance of the generator in the farm when the power is measured is",
    scene_question="What is the internal resistance of {obj} when the power is measured?",
    scene_refs=("the generator in the ranch", "the turbine in the suburb"),
    attr_of=("the internal resistance of",), attr_noun=("internal resistance",),
    lo=3.4, hi=8.9, pattern="d.d",
    widened=(0.1, 500.0, "the linear transformer circuit holds for any positive source resistance"),
    r_premises=("the internal resistance of the generator in the farm", "changes only when a resistor is wired into or out of the casing of that machine"),
    d0_physics="The other generator and the turbine feed circuits of their own, which share no wire with the generator in the farm.",
    d0_premises=("Neither the generator in the ranch nor the turbine in the suburb is wired to the circuits of the generator in the farm",),
    a16=("I2", "A transformer exercise gives a secondary current of {v} A."),
    a01_number="The cooperative's parts shelf is numbered 37.",
    a01_text="The cooperative has a blue iron gate.",
    other="A load in a workshop across town dissipates an average power of {v} {u}.",
    incompatible="A tone source in the cooperative office runs at {v} {u}.",
    reference="An average power printed on an appliance label is {v} {u}.",
    ref_name="the average power on the appliance label",
    target_name="the average power in the load",
    quoted="A circuits handbook quotes the figure {v} {u} in an example.",
    suggested="A fitter suggests that the answer is {v} {u}.",
    d2=D2(
        "grounding_resistance", "Ω", (30.0, 40.0), ("the grounding resistance of",), ("grounding resistance",),
        ("The grounding strap carries no current in normal running, so its resistance is in no loop of the transformer circuit and "
         "the load power is unchanged."),
        ("carries no current in normal running", "changes only when that strap is swapped for another"),
        "What is the grounding resistance of the generator in the farm when the power is measured?",
        "The grounding resistance of the generator in the farm when the power is measured is",
        bounds=((1.0, 500.0), (1.0, 500.0)), bound_reason="an grounding strap",
        scene=((25.0, 45.0), (50.0, 35.0)),
    ),
    scene_bounds=((0.1, 500.0), (0.1, 500.0)), scene_bound_reason="a positive source resistance",
)

_sc(
    "S73", refs=("the trap in the campus", "the trap in the airport", "the dot in the sanctuary"),
    opener="Everything described here belongs to one nanoscience network.",
    head=(
        "A quantum trap is built in a campus: it holds an electron in a one-dimensional infinite square well whose walls are set by gate electrodes.",
        "Before any session, the wall separation of the trap in the campus, the width of its square well, was {L} nm.",
        "The electron makes a transition from the level with quantum number n = {ni} down to the level with quantum number n = {nf} and emits one photon.",
        "Take hc = {hc} eV nm and the electron rest energy mc² = {mc2} keV.",
    ),
    link=(
        "Each wall separation here changes only when the gate electrodes that set the walls of that device are moved apart or together.",
        "Before any session, the cap thickness of the trap in the campus, the thickness of the protective oxide layer that lies over its chip and touches no wall of the well, was {d2} nm, and this cap thickness changes only when more oxide is deposited on that chip or some is etched off.",
    ),
    isolation=("Neither the trap in the airport nor the dot in the sanctuary shares a wall or an electron with the trap in the campus.",),
    tail=("The potential inside the well is zero and its walls are impenetrable.",
          "The recoil of the walls is neglected."),
    anchor="The electron makes its transition, and the wavelength of the photon is measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A quantum trap is built in an airport and a quantum dot is built in a sanctuary, each on a chip of its own.",
    scene_values_text="Before any session, the wall separation of the trap in the airport was {same} nm and the wall separation of the dot in the sanctuary was {diff} nm; the cap thickness of the trap in the airport was {same_d2} nm and the cap thickness of the dot in the sanctuary was {diff_d2} nm.",
    scene_values=((0.9, 0.7), (0.6, 1.1)),
    posture=_posture("resting", "A quantum trap is built in a campus", "A quantum trap is built in an airport",
                     "a quantum dot is built in a sanctuary"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the wavelength of the photon emitted in the trap in the campus?",
    state_question="What is the wall separation of the trap in the campus when the wavelength is measured?",
    state_prefix="The wall separation of the trap in the campus when the wavelength is measured is",
    scene_question="What is the wall separation of {obj} when the wavelength is measured?",
    scene_refs=("the trap in the airport", "the dot in the sanctuary"),
    attr_of=("the wall separation of",), attr_noun=("wall separation",),
    lo=0.06, hi=0.34, pattern="0.0d",
    widened=(0.05, 20.0, "the infinite square well levels hold for any positive width"),
    r_premises=("the wall separation of the trap in the campus", "changes only when the gate electrodes that set the walls of that device are moved apart or together"),
    d0_physics="The other trap and the dot are on chips of their own and share no wall with the trap in the campus.",
    d0_premises=("Neither the trap in the airport nor the dot in the sanctuary shares a wall or an electron with the trap in the campus",),
    a16=("dE", "A spectroscopy exercise gives an energy gap of {v} eV."),
    a01_number="The network's sample locker is numbered 37.",
    a01_text="The network has a small round logo.",
    other="A device in a laboratory across town emits photons of wavelength {v} {u}.",
    incompatible="A lamp in the network office is rated at {v} {u}.",
    reference="A wavelength printed in a spectroscopy table is {v} {u}.",
    ref_name="the wavelength in the spectroscopy table",
    target_name="the wavelength of the emitted photon",
    quoted="A quantum physics primer quotes the figure {v} {u} in an example.",
    suggested="A visitor suggests that the answer is {v} {u}.",
    d2=D2(
        "cap_thickness", "nm", (1.5, 1.8), ("the cap thickness of",), ("cap thickness",),
        ("The oxide layer over the chip is no wall of the well, so its thickness changes neither the levels of the electron nor "
         "the photon."),
        ("lies over its chip and touches no wall of the well", "changes only when more oxide is deposited on that chip or some is etched off"),
        "What is the cap thickness of the trap in the campus when the wavelength is measured?",
        "The cap thickness of the trap in the campus when the wavelength is measured is",
        bounds=((0.05, 100.0), (0.05, 100.0)), bound_reason="a thin oxide layer",
        scene=((2.2, 1.2), (1.4, 2.6)),
    ),
    scene_bounds=((0.05, 20.0), (0.05, 20.0)), scene_bound_reason="a positive width",
)

_sc(
    "S348", refs=("the drone in the canyon", "the drone in the gorge", "the kite in the city"),
    opener="Everything described here belongs to one weather survey.",
    head=(
        "A drone carrying a thermometer is flying in a canyon, above a weather station on the ground.",
        "Before any session, the flight height of the drone in the canyon above that station was {h} km.",
        "The air at the station below the drone in the canyon is at a temperature of {T0} K, and the air is an ideal gas of diatomic molecules whose vibrational motion is not excited.",
        "The atmosphere is in hydrostatic equilibrium and so well mixed that its temperature follows that of a parcel of air that rises adiabatically and reversibly; the air is unsaturated all the way up, and no water condenses.",
        "Take g = {g} m/s², the molar mass of air to be {M} g/mol and the molar gas constant to be R = {R} J/(mol·K).",
    ),
    link=(
        "Each flight height here changes only when the pilot of that craft sends it higher or brings it lower.",
        "Before any session, the radio range of the drone in the canyon, the greatest distance over which its transmitter is heard, was {d2} km, and this radio range changes only when that transmitter is adjusted.",
    ),
    isolation=("Neither the drone in the gorge nor the kite in the city carries the thermometer of the drone in the canyon or stirs the air around it.",),
    tail=("The vertical extent is small enough for g to be constant.",),
    anchor="The thermometer is read at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 4),
    scene="A drone is flying in a gorge and a kite is flying in a city, each above a station of its own.",
    scene_values_text="Before any session, the flight height of the drone in the gorge was {same} km and the flight height of the kite in the city was {diff} km; the radio range of the drone in the gorge was {same_d2} km and the radio range of the kite in the city was {diff_d2} km.",
    scene_values=((0.8, 3.2), (3.4, 0.6)),
    posture=_posture("flying", "A drone carrying a thermometer is flying in a canyon", "A drone is flying in a gorge",
                     "a kite is flying in a city"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the temperature of the air at the drone in the canyon?",
    state_question="What is the flight height of the drone in the canyon when the thermometer is read?",
    state_prefix="The flight height of the drone in the canyon when the thermometer is read is",
    scene_question="What is the flight height of {obj} when the thermometer is read?",
    scene_refs=("the drone in the gorge", "the kite in the city"),
    attr_of=("the flight height of",), attr_noun=("flight height",),
    lo=1.1, hi=2.9, pattern="d.d",
    signs=(1,), sign_note=("increase only: a change of height large enough to move the temperature by three tolerances is about "
                           "0.9 km, which a descent from 1.0 km (instance 1) cannot give with seven spread values"),
    widened=(0.1, 8.0, "the dry adiabatic relations hold while the air stays unsaturated, as stated"),
    r_premises=("the flight height of the drone in the canyon", "changes only when the pilot of that craft sends it higher or brings it lower"),
    d0_physics="The other drone and the kite fly elsewhere and carry no thermometer of the drone in the canyon.",
    d0_premises=("Neither the drone in the gorge nor the kite in the city carries the thermometer of the drone in the canyon",),
    a16=("dT", "A lapse exercise gives a temperature drop of {v} K."),
    a01_number="The survey's kit cupboard is numbered 37.",
    a01_text="The survey has a yellow van.",
    other="A sensor at a mountain laboratory across town shows a temperature of {v} {u}.",
    incompatible="A lamp in the survey office is rated at {v} {u}.",
    reference="A temperature printed in a flying handbook is {v} {u}.",
    ref_name="the temperature in the flying handbook",
    target_name="the temperature of the air at the drone",
    quoted="A meteorology primer quotes the figure {v} {u} in an example.",
    suggested="A forecaster suggests that the answer is {v} {u}.",
    d2=D2(
        "radio_range", "km", (3.6, 4.5), ("the radio range of",), ("radio range",),
        ("How far the transmitter is heard changes neither the height of the drone nor the state of the air around it."),
        ("the greatest distance over which its transmitter is heard", "changes only when that transmitter is adjusted"),
        "What is the radio range of the drone in the canyon when the thermometer is read?",
        "The radio range of the drone in the canyon when the thermometer is read is",
        bounds=((0.5, 100.0), (0.5, 100.0)), bound_reason="a small transmitter",
        scene=((5.5, 6.5), (7.5, 3.8)),
    ),
    scene_bounds=((0.1, 8.0), (0.1, 8.0)), scene_bound_reason="a height in unsaturated air",
)

# --- C and K --------------------------------------------------------------------------------------------------------------------

_SECONDARY = "the secondary coil of the transformer fed by the generator in the farm"
CK: dict[str, dict] = {
    "S367": {"C": _c("width of the strip", "mm",
                     ("The strip in the casino has {q}.", "The copper strip in the casino has been cut to {q}."),
                     "a width of {q}", "width", (2.5, 4.5, 7.5), (3.5, 6.5), "A thin rectangular strip of copper")},
    "S368": {"C": _c("area of the cross-section of the pellet", "mm^2",
                     ("The pellet in the aquarium has, across the field, {q}.",
                      "Across the field the pellet in the aquarium has {q}."),
                     "a cross-sectional area of {q}", "area", (1.5, 4.5, 7.5), (2.5, 6.5), "A pellet of pure germanium")},
    # a count: dimensionless, printed bare (A12 addendum 2, rule 6)
    "S47": {"C": _c("number of turns of the secondary coil", "1",
                    (f"The number of turns on {_SECONDARY} is {{q}}.",
                     f"For {_SECONDARY}, the number of turns is {{q}}."),
                    "{q}", "number of turns", (150.0, 400.0, 900.0), (250.0, 700.0), "times as many turns")},
    # Not the v1 pressures (89, 92, 95; held 91, 94): in instance 1 the wrong-law foil T0 (p / 101325 Pa)^(2/7) sat within
    # 1 % of the gold at 89, 91 and 92 kPa (foils gate, batch 6 run 1). 65 to 79 kPa is a station up to about 3.5 km.
    "S348": {"C": _c("air pressure at the station below the drone", "kPa",
                     ("The station below the drone in the canyon records {q}.",
                      "At the station below the drone in the canyon the barometer records {q}."),
                     "an air pressure of {q}", "pressure", (65.0, 72.0, 79.0), (68.0, 75.0),
                     "The atmosphere is in hydrostatic equilibrium")},
}
CK["S368"]["C"]["n_stems"] = (*stems("area"), *stems("cross-sectional area"))
CK["S348"]["C"]["n_stems"] = (*stems("pressure"), *stems("air pressure"))
CK["S47"]["C"]["n_stems"] = ("unknown here", "not stated", "not given", "a number not given", "not stated for now", "not stated here", "not given here", "left unstated",
                             "not stated in this account", "not given in this account", "a number not given here",
                             "a number that is not given", "a number that is not stated", "a number that is not given here")
# the v1 fuse, with the threshold at the primary current of the base state (0.5 A and 4 A)
CK["S47"]["K"] = _k("rating of a fuse in series with the generator", "A", _fuse("the generator in the farm"), "{q}", "rating",
                    ((0.65, 0.75, 0.85, 1.15, 1.65), (5.5, 6.5, 7.5, 8.5, 9.5)), ((0.95, 1.35), (6.9, 8.9)),
                    "feeds the primary coil")
CK["S47"]["K"].update(
    kout=((0.15, 0.25, 0.35), (1.5, 2.5, 3.1)), kout_law="0", kout_route=_open_branch("Rs", "Rs"),
    kout_reason=("A fuse rated below the primary current blows when the generator is started, before the power is measured, so "
                 "the load receives no power."))
K_BOUNDARY = {"S47": "I1"}  # the node at which the K predicate (I1 < q) flips
NEW_K: dict = {}

NO_C = {
    "S621": "Every stated quantity enters the steady temperature and the peak; nothing enters and cancels (v1 has no C cell).",
    "S356": "Every stated quantity enters the mass; the v1 fuel-inventory C was dropped as an artificial identity.",
    "S411": "Every stated quantity enters the inductance (v1 has no C cell).",
    "S418": "Every stated quantity enters the time; the battery emf that would cancel is not a quantity of the base problem.",
    "S366": "Every stated quantity enters the drift time (v1 has no C cell).",
    "S73": "A uniform shift of the potential would cancel but contradicts the stated zero potential (v1 reason).",
}
NO_K = {
    "S621": "The blackbody relations hold at every heater power; no quantity switches the law (v1 has no K cell).",
    "S356": "No quantity with a threshold changes the law of the mass that fissions (v1 has no K cell).",
    "S411": "No stated quantity switches the long-solenoid law to another exact law (v1 has no K cell).",
    "S418": "No stated quantity switches the circuit to another exact law (v1 has no K cell).",
    "S366": "The drift relation switches to no other exact law at any value (v1 has no K cell).",
    "S367": "The crossover to two-carrier conduction needs carrier data the problem does not contain (v1 reason).",
    "S368": "The crossover to extrinsic conduction needs a dopant density the problem does not contain and is gradual (v1 reason).",
    "S73": "The walls are infinite by statement; a finite wall would change the question (v1 reason).",
    "S348": "The saturated lapse rate needs humidity and pressure that the problem does not state (v1 reason).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
