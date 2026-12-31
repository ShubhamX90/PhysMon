"""Scale-up batch 4: text layer of S645 S515 S252 S212 S201 S647 S581 S453 S460 S343 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S645 (moments of inertia and the period of a physical pendulum), S647 (the
transmissibility formula) and S581 (the Rydberg formula and h c over the wavelength) state standard formulas; they are removed
(markers registered in `p5d_spec.STANDARD_FORMULA_MARKERS`) and only idealisations and constants stay. C entries reuse the v1
cancelling specification and the K entry the v1 conditional specification (S201). No new switch of law is added.

Representation changes, values and golds unchanged: the S252 work is printed in GJ and its intermediate radius in Mm, the S201
mass in g (the unit of the v1 cue), and the S581 intermediate photon energy printed in eV.
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _k
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of, stems

BATCH_ID = "batch_04"
IDS = ("S645", "S515", "S252", "S212", "S201", "S647", "S581", "S453", "S460", "S343")
V1_SPEC_MODULE = {"S645": "roles_m250p4_b25", "S515": "roles_m250p4_b12", "S252": "roles_m250n_extra",
                  "S212": "roles_m250n_em", "S201": "roles_m250n_mech", "S647": "roles_m250p4_b25",
                  "S581": "roles_m250p4_b19", "S453": "roles_m250p4_b06", "S460": "roles_m250p4_b06",
                  "S343": "roles_m250p3_thermostat"}
# (node, new unit, factor from the old display unit to the new one, new declared domain); computed nodes have no domain
UNIT_CHANGES: dict[str, tuple] = {
    "S252": (("W", "GJ", 1.0, None), ("r1", "Mm", 1.0, None)),
    "S201": (("m", "g", 1000.0, (200.0, 1500.0)),),
    "S581": (("E", "eV", 1.0, None),),  # computed node: only the printed unit of the photon energy changes
}
# a target printed in another unit: render units and the factor applied to the v1 golds (S252: kJ to GJ)
RENDER_CHANGES: dict[str, dict] = {"S252": {"target_unit": "GJ", "equivalent_unit": "MJ", "factor": 1e-6}}
NO_F5 = "No standard formula is stated in this base text."
SPECS: dict[str, SC] = {}
FORMULAS: dict[str, tuple] = {sid: () for sid in IDS}


def _posture(word: str, target: str, same: str, diff: str) -> tuple:
    return ((word, target), (word, same), (word, diff))


def _sc(sid: str, **fields) -> None:
    """One entry; the destinations follow from the three references and the declared posture."""

    refs = fields.pop("refs")
    fields.setdefault("base_notes", (NO_F5,))
    SPECS[sid] = SC(dests=dests_of(refs, fields["posture"]), signs=(1, -1), sign_note="both", **fields)


_sc(
    "S645", refs=("the shaft in the lab", "the shaft in the dome", "the cane in the mall"),
    opener="Everything described here belongs to one hill town.",
    head=(
        "A thin uniform shaft of mass {Mr} kg and length {Lr} m hangs from a frictionless horizontal pivot at its upper end in a lab, and a compact bob of mass {mb} kg, small enough to be treated as a point, is clamped to the shaft.",
        "Before any session, the bob distance of the shaft in the lab, measured along the shaft from the pivot to the bob, was {b} cm.",
    ),
    link=(
        "Each bob distance here changes only when that bob is slid along and clamped again.",
        "Before any session, the hinge distance of the shaft in the lab, measured from the floor up to its pivot, was {d2} cm, and this hinge distance changes only when the bracket holding the pivot is moved up or down the wall.",
    ),
    isolation=("Neither the shaft in the dome nor the cane in the mall touches the shaft in the lab or its pivot.",),
    tail=("The shaft swings with small amplitude in one vertical plane, with no friction at the pivot and no drag of the air.",
          "Take g = {g} m/s²."),
    anchor="The shaft is set swinging, and its period measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A shaft with a clamped bob hangs in a dome, and a long cane with a clamped bob hangs in a mall.",
    scene_values_text="Before any session, the bob distance of the shaft in the dome was {same} cm and the bob distance of the cane in the mall was {diff} cm; the hinge distance of the shaft in the dome was {same_d2} cm and the hinge distance of the cane in the mall was {diff_d2} cm.",
    scene_values=((48.0, 57.0), (52.0, 61.0)),
    posture=_posture("hanging", "hangs from a frictionless horizontal pivot at its upper end in a lab",
                     "A shaft with a clamped bob hangs in a dome", "a long cane with a clamped bob hangs in a mall"),
    valid=lambda v: (0 < v["x"] < 100 * v["Lr"] < v["d2"] and 0 < v["same"] < 100 and 0 < v["diff"] < 100),
    question="What is the period of the small swings of the shaft in the lab with its bob?",
    state_question="What is the bob distance of the shaft in the lab when the period is measured?",
    state_prefix="The bob distance of the shaft in the lab when the period is measured is",
    scene_question="What is the bob distance of {obj} when the period is measured?",
    scene_refs=("the shaft in the dome", "the cane in the mall"),
    attr_of=("the bob distance of",), attr_noun=("bob distance",),
    lo=11.0, hi=33.0, pattern="dd",
    widened=(3.0, 79.0, "the compound-pendulum relations hold for the bob clamped anywhere on the shaft below the pivot"),
    r_premises=("the bob distance of the shaft in the lab", "changes only when that bob is slid along and clamped again"),
    d0_physics="The other shaft and the cane swing on pivots of their own and touch nothing of the shaft in the lab.",
    d0_premises=("Neither the shaft in the dome nor the cane in the mall touches the shaft in the lab",),
    a16=("d", "A balance exercise places a centre of mass {v} m below a knife edge."),
    a01_number="The lab's dome hatch is numbered 37.",
    a01_text="The lab has a stone stair to its roof.",
    other="A pendulum in a museum across town has a period of {v} {u}.",
    incompatible="A lamp beside the lab door is rated at {v} {u}.",
    reference="A period printed on a museum placard is {v} {u}.",
    ref_name="the period on the museum placard",
    target_name="the period of the shaft with its bob",
    quoted="A mechanics textbook quotes the figure {v} {u} in an example.",
    suggested="A visitor suggests that the answer is {v} {u}.",
    d2=D2(
        "pivot_height", "cm", (150.0, 165.0), ("the hinge distance of",), ("hinge distance",),
        ("The period depends on the shaft, the bob, its distance from the pivot and g, not on how high above the floor the pivot "
         "is fixed, as long as the shaft swings clear of the floor."),
        ("measured from the floor up to its pivot", "changes only when the bracket holding the pivot is moved up or down the wall"),
        "What is the hinge distance of the shaft in the lab when the period is measured?",
        "The hinge distance of the shaft in the lab when the period is measured is",
        bounds=((95.0, 400.0), (95.0, 400.0)), bound_reason="a pivot high enough for the shaft to swing clear of the floor",
        scene=((140.0, 170.0), (155.0, 180.0)),
    ),
    scene_bounds=((3.0, 100.0), (3.0, 100.0)), scene_bound_reason="a bob clamped on a shaft or cane of ordinary length",
)

_sc(
    "S515", refs=("the tun in the brewery", "the tun in the dairy", "the boiler in the stable"),
    opener="Everything described here happens on one country estate.",
    head=(
        "A flat circular window of radius {r} cm is set in a vertical side of a tall tun of liquid of uniform density that stands in a brewery, with the plane of the window vertical and the window entirely below the free surface.",
        "Before any session, the centre depth of the tun in the brewery, the depth of the centre of that window below the free surface of its liquid, was {yc} m.",
        "The tun has straight vertical sides and a uniform cross-section, and its liquid is incompressible and at rest.",
    ),
    link=(
        "Each centre depth here changes only when more of the same liquid is let into that vessel or some of it is drawn off, and the liquid then comes to rest with the window still wholly below the surface.",
        "Before any session, the leg height of the tun in the brewery, the height of the legs it stands on, was {d2} m, and this leg height changes only when those legs are swapped for longer or shorter ones, with the liquid inside left as it is.",
    ),
    isolation=("No liquid passes between the tun in the brewery and the tun in the dairy or the boiler in the stable.",),
    tail=("The air presses equally on the free surface and on the outer face of the window, so that only the pressure due to the liquid counts.",
          "The window is rigid."),
    anchor="The force on the window is found, and the point where it acts located, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A tun of liquid with a round window stands in a dairy, and a boiler with a round window stands in a stable.",
    scene_values_text="Before any session, the centre depth of the tun in the dairy was {same} m and the centre depth of the boiler in the stable was {diff} m; the leg height of the tun in the dairy was {same_d2} m and the leg height of the boiler in the stable was {diff_d2} m.",
    scene_values=((1.2, 1.6), (1.4, 1.8)),
    posture=_posture("standing", "liquid of uniform density that stands in a brewery", "A tun of liquid with a round window stands in a dairy",
                     "a boiler with a round window stands in a stable"),
    valid=lambda v: (v["x"] > v["r"] / 100 and v["same"] > v["r"] / 100 and v["diff"] > v["r"] / 100 and v["d2"] > 0),
    question="How far below the centre of the window of the tun in the brewery, measured down the plane of the window, does the single resultant force of the liquid on it act?",
    state_question="What is the centre depth of the tun in the brewery when the force is found?",
    state_prefix="The centre depth of the tun in the brewery when the force is found is",
    scene_question="What is the centre depth of {obj} when the force is found?",
    scene_refs=("the tun in the dairy", "the boiler in the stable"),
    attr_of=("the centre depth of",), attr_noun=("centre depth",),
    lo=0.08, hi=0.48, pattern="0.0d",
    widened=(0.61, 4.0, "the second-moment law holds while the window stays wholly below the free surface"),
    r_premises=("the centre depth of the tun in the brewery", "changes only when more of the same liquid is let into that vessel or some of it is drawn off"),
    d0_physics="The other tun and the boiler hold liquid of their own and exchange none with the tun in the brewery.",
    d0_premises=("No liquid passes between the tun in the brewery and the tun in the dairy or the boiler in the stable",),
    a16=("A", "A geometry exercise gives a disc of area {v} m²."),
    a01_number="The brewery's cellar steps are numbered up to 37.",
    a01_text="The brewery has a slate roof.",
    other="A lock gate on a canal across town has its force acting {v} {u} below the centre of its panel.",
    incompatible="A lamp over the brewery door is rated at {v} {u}.",
    reference="A distance printed on a plumbing chart is {v} {u}.",
    ref_name="the distance on the plumbing chart",
    target_name="the distance from the centre of the window to the point where the force acts",
    quoted="A fluid mechanics primer quotes the figure {v} {u} in an example.",
    suggested="A brewer suggests that the answer is {v} {u}.",
    d2=D2(
        "leg_height", "m", (0.8, 0.9), ("the leg height of",), ("leg height",),
        ("The height of the legs moves the whole tun but leaves the depth of the window below its own free surface unchanged, "
         "so the point where the force acts does not move."),
        ("the height of the legs it stands on", "with the liquid inside left as it is"),
        "What is the leg height of the tun in the brewery when the force is found?",
        "The leg height of the tun in the brewery when the force is found is",
        bounds=((0.1, 3.0), (0.1, 3.0)), bound_reason="legs that carry a tun",
        scene=((0.7, 0.95), (0.75, 1.1)),
    ),
    scene_bounds=((0.55, 5.0), (0.55, 5.0)), scene_bound_reason="a window wholly below the surface of its vessel",
)

_sc(
    "S252", refs=("the satellite in the fleet", "the satellite in the swarm", "the probe in the cluster"),
    opener="Everything described here concerns one space company.",
    head=(
        "A satellite flying in a fleet moves in a circular orbit at an altitude of {h1} km above the Earth, and its engines are to raise it to a higher circular orbit at an altitude of {h2} km.",
        "Before any session, the total mass of the satellite in the fleet, with everything bolted to it, was {m} kg.",
        "The Earth is a uniform sphere of radius {Re} km with gravitational acceleration {g0} m/s² at its surface, and the pull follows the inverse-square law.",
    ),
    link=(
        "Each total mass here changes only when instrument packs are bolted onto that craft or taken off it.",
        "Before any session, the mass allowance of the satellite in the fleet, the heaviest build that its papers permit and one it never reaches, was {d2} kg, and this mass allowance changes only when the engineers issue new papers for it.",
    ),
    isolation=("Neither the satellite in the swarm nor the probe in the cluster touches the satellite in the fleet.",),
    tail=("The atmosphere, the Moon and the Sun are ignored.", "The mass of the burnt propellant is neglected."),
    anchor="The engines are fired, and the work they do found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A satellite flies in a swarm and a probe flies in a cluster, each in a circular orbit of its own.",
    scene_values_text="Before any session, the total mass of the satellite in the swarm was {same} kg and the total mass of the probe in the cluster was {diff} kg; the mass allowance of the satellite in the swarm was {same_d2} kg and the mass allowance of the probe in the cluster was {diff_d2} kg.",
    scene_values=((780.0, 920.0), (660.0, 730.0)),
    posture=_posture("flying", "A satellite flying in a fleet", "A satellite flies in a swarm", "a probe flies in a cluster"),
    valid=lambda v: (0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"] and v["h1"] < v["h2"]),
    question="How much work do the engines of the satellite in the fleet do in raising it?",
    state_question="What is the total mass of the satellite in the fleet when the engines are fired?",
    state_prefix="The total mass of the satellite in the fleet when the engines are fired is",
    scene_question="What is the total mass of {obj} when the engines are fired?",
    scene_refs=("the satellite in the swarm", "the probe in the cluster"),
    attr_of=("the total mass of",), attr_noun=("total mass",),
    lo=44.0, hi=99.0, pattern="dd",
    r_premises=("the total mass of the satellite in the fleet", "changes only when instrument packs are bolted onto that craft or taken off it"),
    d0_physics="The other satellite and the probe have engines of their own and are not joined to the satellite in the fleet.",
    d0_premises=("Neither the satellite in the swarm nor the probe in the cluster touches the satellite in the fleet",),
    a16=("r1", "An orbit exercise uses a circle of radius {v} Mm."),
    a01_number="The company's mission room is numbered 37.",
    a01_text="The mission room has a large wall map.",
    other="A rocket test at a range across the country does {v} {u} of work.",
    incompatible="A heater in the mission room is rated at {v} {u}.",
    reference="A work figure printed in a space magazine is {v} {u}.",
    ref_name="the work figure in the space magazine",
    target_name="the work done by the engines",
    quoted="An astronautics primer quotes the figure {v} {u} in an example.",
    suggested="A controller suggests that the answer is {v} {u}.",
    d2=D2(
        "mass_allowance", "kg", (1400.0, 1100.0), ("the mass allowance of",), ("mass allowance",),
        ("The allowance is a limit written in the papers that the satellite never reaches; it adds nothing to the mass the "
         "engines raise, so the work is unchanged."),
        ("the heaviest build that its papers permit and one it never reaches", "changes only when the engineers issue new papers for it"),
        "What is the mass allowance of the satellite in the fleet when the engines are fired?",
        "The mass allowance of the satellite in the fleet when the engines are fired is",
        bounds=((950.0, 3000.0), (750.0, 3000.0)), bound_reason="an allowance above the mass of the satellite",
        scene=((1300.0, 1500.0), (1200.0, 1250.0)),
    ),
    scene_bounds=((300.0, 1500.0), (300.0, 1500.0)), scene_bound_reason="the mass of a small satellite",
)

_sc(
    "S212", refs=("the crane in the quarry", "the crane in the harbour", "the compressor in the dock"),
    opener="Everything described here belongs to one port company.",
    head=(
        "A crane is bolted down in a quarry, and its motor is modelled as a resistor in series with a coil of inductance {L} mH.",
        "Before any session, the winding resistance of the crane in the quarry, the resistance of that series resistor, was {R} Ω.",
        "The motor is connected to an ideal sinusoidal supply of frequency {f} Hz, and an ideal capacitor is connected across the supply terminals, in parallel with the motor.",
    ),
    link=(
        "Each winding resistance here changes only when a further resistor is connected in series with that motor or taken out of its circuit.",
        "Before any session, the dryer resistance of the crane in the quarry, the resistance of the damp-proofing dryer in its motor casing, which has leads and a supply of its own, was {d2} Ω, and this dryer resistance changes only when that dryer is swapped for another.",
    ),
    isolation=("Neither the crane in the harbour nor the compressor in the dock shares a wire with the crane in the quarry.",),
    tail=("The currents are in the steady state.", "The coil and the capacitor keep their values."),
    anchor="The supply current is checked, and the capacitor chosen, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A crane is bolted down in a harbour and a compressor is bolted down in a dock, each with a motor of its own.",
    scene_values_text="Before any session, the winding resistance of the crane in the harbour was {same} Ω and the winding resistance of the compressor in the dock was {diff} Ω; the dryer resistance of the crane in the harbour was {same_d2} Ω and the dryer resistance of the compressor in the dock was {diff_d2} Ω.",
    scene_values=((9.5, 12.5), (9.0, 11.0)),
    posture=_posture("mounted", "A crane is bolted down in a quarry", "A crane is bolted down in a harbour",
                     "a compressor is bolted down in a dock"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What capacitance makes the current drawn from the supply of the crane in the quarry in phase with the supply voltage?",
    state_question="What is the winding resistance of the crane in the quarry when the capacitor is chosen?",
    state_prefix="The winding resistance of the crane in the quarry when the capacitor is chosen is",
    scene_question="What is the winding resistance of {obj} when the capacitor is chosen?",
    scene_refs=("the crane in the harbour", "the compressor in the dock"),
    attr_of=("the winding resistance of",), attr_noun=("winding resistance",),
    lo=1.5, hi=6.9, pattern="d.d",
    widened=(1.0, 60.0, "the unity power factor condition holds for any positive resistance in the motor branch"),
    r_premises=("the winding resistance of the crane in the quarry", "changes only when a further resistor is connected in series with that motor or taken out of its circuit"),
    d0_physics="The other crane and the compressor have circuits of their own and share no wire with the crane in the quarry.",
    d0_premises=("Neither the crane in the harbour nor the compressor in the dock shares a wire with the crane in the quarry",),
    a16=("XL", "A coil exercise gives a reactance of {v} Ω."),
    a01_number="The quarry's tool shed is numbered 37.",
    a01_text="The quarry has a gravel road to its gate.",
    other="A power-factor capacitor in a mill across town has a capacitance of {v} {u}.",
    incompatible="A lamp on the quarry gate is rated at {v} {u}.",
    reference="A capacitance printed on a stock list is {v} {u}.",
    ref_name="the capacitance on the stock list",
    target_name="the capacitance needed by the crane in the quarry",
    quoted="An electrical handbook quotes the figure {v} {u} in an example.",
    suggested="An electrician suggests that the answer is {v} {u}.",
    d2=D2(
        "heater_resistance", "Ω", (45.0, 40.0), ("the dryer resistance of",), ("dryer resistance",),
        ("The dryer has leads and a supply of its own and is no branch of the motor circuit, so a change of its resistance "
         "leaves the capacitance unchanged."),
        ("which has leads and a supply of its own", "changes only when that dryer is swapped for another"),
        "What is the dryer resistance of the crane in the quarry when the capacitor is chosen?",
        "The dryer resistance of the crane in the quarry when the capacitor is chosen is",
        bounds=((10.0, 500.0), (10.0, 500.0)), bound_reason="a small anti-damp dryer",
        scene=((38.0, 52.0), (36.0, 47.0)),
    ),
    scene_bounds=((1.0, 60.0), (1.0, 60.0)), scene_bound_reason="a positive winding resistance",
)

_sc(
    "S201", refs=("the slider in the academy", "the slider in the institute", "the puck in the college"),
    opener="Everything described here happens in one university town.",
    head=(
        "A slider rests on a horizontal frictionless track in an academy, tied to a light spring of spring constant {k} N/m, and a damper exerts on it a force proportional to its speed, with damping coefficient {b} kg/s.",
        "Before any session, the moving mass of the slider in the academy was {m} g.",
        "A horizontal force that varies sinusoidally in time, with amplitude {F0} N and angular frequency {w} rad/s, is applied to the slider along the track.",
    ),
    link=(
        "Each moving mass here changes only when lumps of clay are stuck onto that moving body or scraped off it.",
        "Before any session, the strut mass of the slider in the academy, the mass of the strut bolted to the bench under its track, was {d2} g, and this strut mass changes only when metal strips are screwed onto that strut or off it.",
    ),
    isolation=("Neither the slider in the institute nor the puck in the college touches the slider in the academy or its spring.",),
    tail=("The slider has been driven for a long time, so that the transient motion has died out.",
          "The spring obeys Hooke's law for the extensions that occur.", "Air resistance is negligible."),
    anchor="The slider is watched, and the amplitude of its oscillation measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A slider rests on a track in an institute and a puck rests on a track in a college, each tied to a spring.",
    scene_values_text="Before any session, the moving mass of the slider in the institute was {same} g and the moving mass of the puck in the college was {diff} g; the strut mass of the slider in the institute was {same_d2} g and the strut mass of the puck in the college was {diff_d2} g.",
    scene_values=((620.0, 450.0), (540.0, 380.0)),
    posture=_posture("resting", "A slider rests on a horizontal frictionless track in an academy",
                     "A slider rests on a track in an institute", "a puck rests on a track in a college"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the amplitude of the steady oscillation of the slider in the academy?",
    state_question="What is the moving mass of the slider in the academy when the amplitude is measured?",
    state_prefix="The moving mass of the slider in the academy when the amplitude is measured is",
    scene_question="What is the moving mass of {obj} when the amplitude is measured?",
    scene_refs=("the slider in the institute", "the puck in the college"),
    attr_of=("the moving mass of",), attr_noun=("moving mass",),
    lo=101.0, hi=333.0, pattern="ddd",
    widened=(40.0, 2500.0, "the steady response of a damped driven oscillator holds for any positive mass"),
    r_premises=("the moving mass of the slider in the academy", "changes only when lumps of clay are stuck onto that moving body or scraped off it"),
    d0_physics="The other slider and the puck move on tracks of their own and do not touch the slider in the academy.",
    d0_premises=("Neither the slider in the institute nor the puck in the college touches the slider in the academy",),
    a16=("w0sq", "An oscillation exercise gives a squared frequency of {v} rad/s²."),
    a01_number="The academy's lecture hall seats row number 37 at the back.",
    a01_text="The academy has a tiled entrance.",
    other="A vibrating platform in a factory across town has an amplitude of {v} {u}.",
    incompatible="A lamp over the academy bench is rated at {v} {u}.",
    reference="An amplitude printed on a laboratory poster is {v} {u}.",
    ref_name="the amplitude on the laboratory poster",
    target_name="the amplitude of the steady oscillation",
    quoted="A vibrations textbook quotes the figure {v} {u} in an example.",
    suggested="A student suggests that the answer is {v} {u}.",
    d2=D2(
        "frame_mass", "g", (1800.0, 1600.0), ("the strut mass of",), ("strut mass",),
        ("The strut is bolted to the bench and does not move, so its mass enters no equation of motion and the amplitude is "
         "unchanged."),
        ("the strut bolted to the bench under its track", "changes only when metal strips are screwed onto that strut or off it"),
        "What is the strut mass of the slider in the academy when the amplitude is measured?",
        "The strut mass of the slider in the academy when the amplitude is measured is",
        bounds=((600.0, 6000.0), (600.0, 6000.0)), bound_reason="a strut that holds the track steady",
        scene=((1500.0, 2100.0), (1400.0, 2300.0)),
    ),
    scene_bounds=((40.0, 2500.0), (40.0, 2500.0)), scene_bound_reason="a positive moving mass",
)

_sc(
    "S647", refs=("the piston in the theatre", "the piston in the cafe", "the mixer in the arena"),
    opener="Everything described here belongs to one events company.",
    head=(
        "A piston stands in a theatre and moves its platform up and down sinusoidally with an amplitude of {Y} mm and a frequency of {fd} Hz.",
        "A tray is held to the platform by a light spring of stiffness {k} N/m and a light dashpot with damping constant {c} kg/s, and carries a load bolted to it; the tray, spring and dashpot are so light against the load that the moving mass is that of the load alone.",
        "Before any session, the load mass of the piston in the theatre was {ml} kg.",
    ),
    link=(
        "Each load mass here changes only when brass weights are bolted to that load or unbolted from it.",
        "Before any session, the housing mass of the piston in the theatre, the mass of the casing that holds its motor and sits on the floor, was {d2} kg, and this housing mass changes only when steel plates are screwed onto that casing or off it.",
    ),
    isolation=("Neither the piston in the cafe nor the mixer in the arena touches the piston in the theatre.",),
    tail=("The spring obeys Hooke's law and the dashpot force is proportional to the relative speed of its ends.",
          "The amplitude is taken in the steady state, once the start-up motion has died away, and the tray moves only vertically."),
    anchor="The piston is switched on, and the amplitude of the tray measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A piston stands in a cafe and a mixer stands in an arena, each moving a loaded tray on a spring.",
    scene_values_text="Before any session, the load mass of the piston in the cafe was {same} kg and the load mass of the mixer in the arena was {diff} kg; the housing mass of the piston in the cafe was {same_d2} kg and the housing mass of the mixer in the arena was {diff_d2} kg.",
    scene_values=((2.6, 3.1), (2.4, 2.9)),
    posture=_posture("standing", "A piston stands in a theatre", "A piston stands in a cafe", "a mixer stands in an arena"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the steady-state amplitude of the vertical oscillation of the tray of the piston in the theatre?",
    state_question="What is the load mass of the piston in the theatre when the amplitude is measured?",
    state_prefix="The load mass of the piston in the theatre when the amplitude is measured is",
    scene_question="What is the load mass of {obj} when the amplitude is measured?",
    scene_refs=("the piston in the cafe", "the mixer in the arena"),
    attr_of=("the load mass of",), attr_noun=("load mass",),
    lo=0.3, hi=1.4, pattern="d.d",
    widened=(0.3, 6.0, "the base-excitation response holds for any positive mass of the load"),
    r_premises=("the load mass of the piston in the theatre", "changes only when brass weights are bolted to that load or unbolted from it"),
    d0_physics="The other piston and the mixer move platforms of their own and do not touch the piston in the theatre.",
    d0_premises=("Neither the piston in the cafe nor the mixer in the arena touches the piston in the theatre",),
    a16=("w0", "A spring exercise gives a natural angular frequency of {v} rad/s."),
    a01_number="The theatre's prop cupboard is numbered 37.",
    a01_text="The theatre has red velvet curtains.",
    other="A road drill across town shakes with an amplitude of {v} {u}.",
    incompatible="A spotlight in the theatre is rated at {v} {u}.",
    reference="An amplitude printed on a maintenance sheet is {v} {u}.",
    ref_name="the amplitude on the maintenance sheet",
    target_name="the amplitude of the tray",
    quoted="A vibrations handbook quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=D2(
        "housing_mass", "kg", (8.5, 7.5), ("the housing mass of",), ("housing mass",),
        ("The casing sits on the floor and does not move with the tray, so its mass enters no equation of motion and the "
         "amplitude is unchanged."),
        ("the mass of the casing that holds its motor and sits on the floor", "changes only when steel plates are screwed onto that casing or off it"),
        "What is the housing mass of the piston in the theatre when the amplitude is measured?",
        "The housing mass of the piston in the theatre when the amplitude is measured is",
        bounds=((2.0, 40.0), (2.0, 40.0)), bound_reason="a casing that holds a motor",
        scene=((9.5, 7.0), (8.0, 10.0)),
    ),
    scene_bounds=((0.3, 8.0), (0.3, 8.0)), scene_bound_reason="a positive load",
)

_sc(
    "S581", refs=("the lantern in the inn", "the lantern in the hotel", "the beacon in the pub"),
    opener="Everything described here happens along one old high street.",
    head=(
        "A hydrogen discharge lantern is mounted in an inn and sends out light in the Balmer line made when its hydrogen atoms go from the level of number n = {n} to the level of number two.",
        "For that line the Rydberg constant is {RH} μm⁻¹, which includes the finite mass of the proton, the Planck constant is {h} J s and the speed of light is {c} m/s.",
        "A steady fraction {f} of the electrical power that the lantern takes is sent out as light of this line, whatever the power, and the lantern takes the whole of the setting of its supply while it is lit.",
        "Before any session, the supply power of the lantern in the inn, the setting of that supply, was {P} W.",
    ),
    link=(
        "Each supply power here changes only when the supply of that lamp unit is turned up or down.",
        "Before any session, the power ceiling of the lantern in the inn, the largest setting its supply can give and one that is never used, was {d2} W, and this power ceiling changes only when the supply is swapped for another model.",
    ),
    isolation=("No current passes between the lantern in the inn and the lantern in the hotel or the beacon in the pub.",),
    tail=("The supply is steady while it is on.", "The room is dark, and no other light enters the lantern."),
    anchor="The lantern is lit, and the number of photons it sends out found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A hydrogen discharge lantern is mounted in a hotel and a hydrogen beacon is mounted in a pub, each with a supply of its own.",
    scene_values_text="Before any session, the supply power of the lantern in the hotel was {same} W and the supply power of the beacon in the pub was {diff} W; the power ceiling of the lantern in the hotel was {same_d2} W and the power ceiling of the beacon in the pub was {diff_d2} W.",
    scene_values=((21.0, 16.0), (14.0, 23.0)),
    posture=_posture("mounted", "A hydrogen discharge lantern is mounted in an inn", "A hydrogen discharge lantern is mounted in a hotel",
                     "a hydrogen beacon is mounted in a pub"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="How many photons does the lantern in the inn send out in the line each second?",
    state_question="What is the supply power of the lantern in the inn when it is lit?",
    state_prefix="The supply power of the lantern in the inn when it is lit is",
    scene_question="What is the supply power of {obj} when the lantern in the inn is lit?",
    scene_refs=("the lantern in the hotel", "the beacon in the pub"),
    attr_of=("the supply power of",), attr_noun=("supply power",),
    lo=2.0, hi=9.9, pattern="d.d",
    widened=(1.0, 60.0, "the stated fraction of the power is sent out as light of the line whatever the power"),
    r_premises=("the supply power of the lantern in the inn", "changes only when the supply of that lamp unit is turned up or down"),
    d0_physics="The other lantern and the beacon run from supplies of their own and share no current with the lantern in the inn.",
    d0_premises=("No current passes between the lantern in the inn and the lantern in the hotel or the beacon in the pub",),
    a16=("E", "A light exercise gives a photon energy of {v} eV."),
    a01_number="The inn's guest rooms are numbered up to 37.",
    a01_text="The inn has a sign with a painted stag.",
    other="A sodium street light across town sends out {v} {u} of photons.",
    incompatible="A heater in the inn's hallway is rated at {v} {u}.",
    reference="A photon rate printed on a physics poster is {v} {u}.",
    ref_name="the photon rate on the physics poster",
    target_name="the number of photons sent out each second",
    quoted="An optics textbook quotes the figure {v} {u} in an example.",
    suggested="A lodger suggests that the answer is {v} {u}.",
    d2=D2(
        "power_ceiling", "W", (45.0, 40.0), ("the power ceiling of",), ("power ceiling",),
        ("The ceiling is a setting the supply could give but is never set to; it changes neither the power the lantern takes nor the "
         "number of photons."),
        ("the largest setting its supply can give and one that is never used", "changes only when the supply is swapped for another model"),
        "What is the power ceiling of the lantern in the inn when it is lit?",
        "The power ceiling of the lantern in the inn when it is lit is",
        bounds=((28.0, 200.0), (22.0, 200.0)), bound_reason="a ceiling above any setting used",
        scene=((38.0, 50.0), (44.0, 48.0)),
    ),
    scene_bounds=((1.0, 60.0), (1.0, 60.0)), scene_bound_reason="a positive supply power",
)

_sc(
    "S453", refs=("the telescope in the temple", "the telescope in the palace", "the scope in the castle"),
    opener="Everything described here belongs to one heritage trust.",
    head=(
        "A telescope stands in a temple, and its thin lens focuses the light of a distant subject on a flat sensor that is perpendicular to the axis of the lens.",
        "Between the lens and the sensor lies flat filter glass, in parallel-sided plates of refractive index {n} that are perpendicular to the axis, so that the converging beam passes straight through them.",
        "Before any session, the glass thickness of the telescope in the temple, the thickness of that filter glass measured along the axis, was {t} mm.",
    ),
    link=(
        "Each glass thickness here changes only when a plate of the same glass is added to that filter or taken out of it.",
        "Before any session, the sling thickness of the telescope in the temple, the thickness of its carrying sling, was {d2} mm, and this sling thickness changes only when the sling is swapped for another one.",
    ),
    isolation=("Neither the telescope in the palace nor the scope in the castle shares a lens or a plate of glass with the telescope in the temple.",),
    tail=("The air has a refractive index of one, and the rays make only small angles with the axis.",
          "The sensor is moved until the image on it is sharp."),
    anchor="The image is focused, and the extra distance of the sensor found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A telescope stands in a palace and a scope stands in a castle, each with filter glass in front of its sensor.",
    scene_values_text="Before any session, the glass thickness of the telescope in the palace was {same} mm and the glass thickness of the scope in the castle was {diff} mm; the sling thickness of the telescope in the palace was {same_d2} mm and the sling thickness of the scope in the castle was {diff_d2} mm.",
    scene_values=((5.0, 3.8), (7.0, 5.0)),
    posture=_posture("standing", "A telescope stands in a temple", "A telescope stands in a palace", "a scope stands in a castle"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="By how much farther from the lens is the sensor of the telescope in the temple than it would be with no filter glass in the beam?",
    state_question="What is the glass thickness of the telescope in the temple when the image is focused?",
    state_prefix="The glass thickness of the telescope in the temple when the image is focused is",
    scene_question="What is the glass thickness of {obj} when the image is focused?",
    scene_refs=("the telescope in the palace", "the scope in the castle"),
    attr_of=("the glass thickness of",), attr_noun=("glass thickness",),
    lo=1.2, hi=3.4, pattern="d.d",
    widened=(0.2, 20.0, "the paraxial shift of a parallel-sided plate holds for any thin thickness of glass"),
    r_premises=("the glass thickness of the telescope in the temple", "changes only when a plate of the same glass is added to that filter or taken out of it"),
    d0_physics="The other telescope and the scope have lenses and filters of their own and share nothing with the telescope in the temple.",
    d0_premises=("Neither the telescope in the palace nor the scope in the castle shares a lens or a plate of glass with the telescope in the temple",),
    a16=("ta", "An optics exercise finds an equivalent air path of {v} mm."),
    a01_number="The temple's side gate is numbered 37.",
    a01_text="The temple has a courtyard of pale stone.",
    other="A camera in a gallery across town moves its image back by {v} {u}.",
    incompatible="A lamp in the temple porch is rated at {v} {u}.",
    reference="An image shift printed on a lens data sheet is {v} {u}.",
    ref_name="the image shift on the lens data sheet",
    target_name="the extra distance of the sensor",
    quoted="An optics primer quotes the figure {v} {u} in an example.",
    suggested="A warden suggests that the answer is {v} {u}.",
    d2=D2(
        "strap_width", "mm", (38.0, 32.0), ("the sling thickness of",), ("sling thickness",),
        ("The carrying sling is outside the light path, so its thickness changes neither the glass in the beam nor the place of the "
         "sharp image."),
        ("the thickness of its carrying sling", "changes only when the sling is swapped for another one"),
        "What is the sling thickness of the telescope in the temple when the image is focused?",
        "The sling thickness of the telescope in the temple when the image is focused is",
        bounds=((10.0, 90.0), (10.0, 90.0)), bound_reason="a carrying sling",
        scene=((30.0, 45.0), (40.0, 50.0)),
    ),
    scene_bounds=((0.2, 20.0), (0.2, 20.0)), scene_bound_reason="a positive thickness of filter glass",
)

_sc(
    "S460", refs=("the microscope in the hospital", "the microscope in the pharmacy", "the reader in the nursery"),
    opener="Everything described here happens in one county.",
    head=(
        "A microscope stands in a hospital, and its objective focuses a beam of light to a spot on a dry specimen that lies a little below a flat cover glass of refractive index {n}.",
        "The beam is a cone about the axis of the objective, and the sine of its half-angle in the air above the glass, the numerical aperture, is {NA}.",
        "Before any session, the cover thickness of the microscope in the hospital, the thickness of the cover glass over its specimen, was {t} μm.",
    ),
    link=(
        "Each cover thickness here changes only when a cover glass of the same material is laid on that one or lifted off it.",
        "Before any session, the slide thickness of the microscope in the hospital, the thickness of the glass slide that carries its specimen from below, was {d2} μm, and this slide thickness changes only when the specimen is moved to another slide.",
    ),
    isolation=("Neither the microscope in the pharmacy nor the reader in the nursery touches the microscope in the hospital or its specimen.",),
    tail=("The cover glass is a parallel-sided plate perpendicular to the axis, and all the rays of the cone cross its whole thickness.",
          "The air on both sides of the cover glass has a refractive index of one, and without the glass all the rays would meet at one point on the axis."),
    anchor="The beam is focused, and the spread of the focal points found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A microscope stands in a pharmacy and a slide reader stands in a nursery, each focusing through a cover glass.",
    scene_values_text="Before any session, the cover thickness of the microscope in the pharmacy was {same} μm and the cover thickness of the reader in the nursery was {diff} μm; the slide thickness of the microscope in the pharmacy was {same_d2} μm and the slide thickness of the reader in the nursery was {diff_d2} μm.",
    scene_values=((190.0, 160.0), (210.0, 140.0)),
    posture=_posture("standing", "A microscope stands in a hospital", "A microscope stands in a pharmacy",
                     "a slide reader stands in a nursery"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="By how much does the point where the marginal rays of the cone of the microscope in the hospital meet the axis lie farther behind the glass than the point where the rays close to the axis meet it?",
    state_question="What is the cover thickness of the microscope in the hospital when the beam is focused?",
    state_prefix="The cover thickness of the microscope in the hospital when the beam is focused is",
    scene_question="What is the cover thickness of {obj} when the beam is focused?",
    scene_refs=("the microscope in the pharmacy", "the reader in the nursery"),
    attr_of=("the cover thickness of",), attr_noun=("cover thickness",),
    lo=41.0, hi=99.0, pattern="dd",
    widened=(20.0, 600.0, "the refraction through a parallel-sided plate holds for any thickness of cover glass"),
    r_premises=("the cover thickness of the microscope in the hospital", "changes only when a cover glass of the same material is laid on that one or lifted off it"),
    d0_physics="The other microscope and the reader focus through cover glasses of their own and touch nothing of the microscope in the hospital.",
    d0_premises=("Neither the microscope in the pharmacy nor the reader in the nursery touches the microscope in the hospital",),
    a16=("zm", "A refraction exercise moves a focus back by {v} μm."),
    a01_number="The hospital's laboratory door is numbered 37.",
    a01_text="The laboratory has white tiled walls.",
    other="A lens in a clinic across town has a marginal focus {v} {u} behind its paraxial focus.",
    incompatible="A lamp over the hospital bench is rated at {v} {u}.",
    reference="A focal spread printed on an objective data sheet is {v} {u}.",
    ref_name="the focal spread on the objective data sheet",
    target_name="the distance between the two focal points",
    quoted="A microscopy primer quotes the figure {v} {u} in an example.",
    suggested="A nurse suggests that the answer is {v} {u}.",
    d2=D2(
        "slide_thickness", "μm", (1000.0, 1100.0), ("the slide thickness of",), ("slide thickness",),
        ("The slide lies under the specimen, beyond the point where the rays meet, so no ray crosses it and its thickness "
         "changes nothing about the two focal points."),
        ("the glass slide that carries its specimen from below", "changes only when the specimen is moved to another slide"),
        "What is the slide thickness of the microscope in the hospital when the beam is focused?",
        "The slide thickness of the microscope in the hospital when the beam is focused is",
        bounds=((500.0, 2000.0), (500.0, 2000.0)), bound_reason="a glass microscope slide",
        scene=((900.0, 1200.0), (950.0, 1300.0)),
    ),
    scene_bounds=((20.0, 600.0), (20.0, 600.0)), scene_bound_reason="a positive thickness of cover glass",
)

_sc(
    "S343", refs=("the pot in the villa", "the pot in the mansion", "the urn in the cottage"),
    opener="Everything described here belongs to one private collector.",
    head=(
        "A storage pot of liquid nitrogen stands in a villa and has a neck made of a thin-walled stainless-steel tube that runs from the warm top of the pot, at {T2} K, down to the surface of the liquid, which is at its boiling point of {T1} K.",
        "Before any session, the neck length of the pot in the villa, the length of that tube, was {L} cm.",
        "The tube has an outer radius of {ro} cm and an inner radius of {ri} cm, and the thermal conductivity of its steel is {k0} W/(m·K) at {T0} K and is proportional to the absolute temperature.",
        "The latent heat of vaporisation of nitrogen is {Lv} kJ/kg, and the boiling is followed for {t} h.",
    ),
    link=(
        "Each neck length here changes only when a piece of the same tube is joined to the top of that neck or cut from it.",
        "Before any session, the skirt diameter of the pot in the villa, the width across the skirt it stands on, was {d2} cm, and this skirt diameter changes only when that skirt is swapped for a wider or a narrower one.",
    ),
    isolation=("Neither the pot in the mansion nor the urn in the cottage touches the pot in the villa or shares its liquid.",),
    tail=("The top end of the whole tube, including any piece joined to it, is kept at the temperature of the warm top.",
          "The heat flow down the tube is steady and along the tube only, all the heat that reaches the liquid through the steel boils it, no heat reaches it in any other way, and the escaping vapour takes no heat from the tube."),
    anchor="The boil-off is timed, and the mass of nitrogen lost found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A nitrogen pot stands in a mansion and a nitrogen urn stands in a cottage, each with a steel neck.",
    scene_values_text="Before any session, the neck length of the pot in the mansion was {same} cm and the neck length of the urn in the cottage was {diff} cm; the skirt diameter of the pot in the mansion was {same_d2} cm and the skirt diameter of the urn in the cottage was {diff_d2} cm.",
    scene_values=((27.0, 22.0), (33.0, 28.0)),
    posture=_posture("standing", "A storage pot of liquid nitrogen stands in a villa", "A nitrogen pot stands in a mansion",
                     "a nitrogen urn stands in a cottage"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What mass of nitrogen boils away from the pot in the villa in the stated time?",
    state_question="What is the neck length of the pot in the villa when the boil-off is timed?",
    state_prefix="The neck length of the pot in the villa when the boil-off is timed is",
    scene_question="What is the neck length of {obj} when the boil-off is timed?",
    scene_refs=("the pot in the mansion", "the urn in the cottage"),
    attr_of=("the neck length of",), attr_noun=("neck length",),
    lo=1.5, hi=9.9, pattern="d.d",
    r_premises=("the neck length of the pot in the villa", "changes only when a piece of the same tube is joined to the top of that neck or cut from it"),
    d0_physics="The other pot and the urn hold nitrogen of their own and do not touch the pot in the villa.",
    d0_premises=("Neither the pot in the mansion nor the urn in the cottage touches the pot in the villa",),
    a16=("Q", "A heating exercise gives a heat flow of {v} W."),
    a01_number="The collector's cabinet drawer is numbered 37.",
    a01_text="The villa has green shutters.",
    other="A dewar in a workshop across town loses {v} {u} of nitrogen.",
    incompatible="A lamp in the villa hallway is rated at {v} {u}.",
    reference="A boil-off mass printed in a supplier's leaflet is {v} {u}.",
    ref_name="the boil-off mass in the supplier's leaflet",
    target_name="the mass of nitrogen that boils away",
    quoted="A cryogenics handbook quotes the figure {v} {u} in an example.",
    suggested="A curator suggests that the answer is {v} {u}.",
    d2=D2(
        "base_diameter", "cm", (30.0, 34.0), ("the skirt diameter of",), ("skirt diameter",),
        ("The skirt the pot stands on is outside the neck and the liquid, so its width changes no temperature, length or area "
         "of the heat path and the boil-off is unchanged."),
        ("the width across the skirt it stands on", "changes only when that skirt is swapped for a wider or a narrower one"),
        "What is the skirt diameter of the pot in the villa when the boil-off is timed?",
        "The skirt diameter of the pot in the villa when the boil-off is timed is",
        bounds=((10.0, 90.0), (10.0, 90.0)), bound_reason="a skirt a storage pot can stand on",
        scene=((28.0, 36.0), (32.0, 40.0)),
    ),
    scene_bounds=((5.0, 80.0), (5.0, 80.0)), scene_bound_reason="a positive neck length",
)

# --- C and K --------------------------------------------------------------------------------------------------------------------

CK: dict[str, dict] = {
    "S515": {"C": _c("density of the liquid", "kg/m^3",
                     ("The liquid in the tun in the brewery has {q}.",
                      "The liquid in the tun in the brewery has been weighed and has {q}."),
                     "a density of {q}", "density", (1050.0, 1130.0, 1260.0), (1090.0, 1230.0),
                     "its liquid is incompressible and at rest")},
    "S212": {"C": _c("voltage of the supply", "V",
                     ("The supply of the crane in the quarry has {q}.",
                      "The supply of the crane in the quarry is held at {q}."),
                     "a voltage of {q}", "voltage", (125.0, 190.0, 260.0), (290.0, 360.0),
                     "an ideal sinusoidal supply of frequency")},
    "S201": {"C": _c("phase of the driving force at time zero", "deg",
                     ("The driving force on the slider in the academy starts with {q}.",
                      "At time zero the driving force on the slider in the academy has {q}."),
                     "a phase of {q}", "phase", (105.0, 120.0, 150.0), (135.0, 165.0),
                     "A horizontal force that varies sinusoidally in time"),
             "K": _k("extension up to which the spring obeys Hooke's law", "cm",
                     ("The spring of the slider in the academy obeys Hooke's law for extensions of up to {q}.",
                      "The spring of the slider in the academy follows Hooke's law up to an extension of {q}."),
                     "{q}", "extension", ((3.1, 3.6, 4.4, 5.8, 8.2), (2.6, 3.1, 4.1, 5.4, 7.7)),
                     ((4.8, 7.1), (3.5, 6.7)), "obeys Hooke's law for the extensions that occur")},
}
CK["S515"]["C"]["n_stems"] = (*stems("density"), *stems("liquid density"))  # longer ones for the four-digit values
# node at which the K predicate flips
K_BOUNDARY = {"S201": "A"}
NEW_K: dict = {}
CK["S201"]["K"].update(
    kout=None, kout_reason=("Beyond the Hooke limit the force law of the spring is not given, so the steady amplitude would have "
                            "no definite changed value."))

NO_C = {
    "S645": "Every mass, both lengths and g enter the period; no quantity enters the relations and then cancels.",
    "S252": "Every stated quantity survives in the work; nothing enters a relation and then cancels.",
    "S647": "Every stated quantity of the oscillator enters the amplitude; nothing enters and cancels.",
    "S581": "Every stated quantity enters the photon rate; nothing enters and cancels.",
    "S453": "The shift follows from the thickness and the index, which both survive; the focal length enters no relation.",
    "S460": "Thickness, index and aperture all survive; the focal length of the objective enters no relation.",
    "S343": ("The boiled-off mass is the conducted heat over the latent heat; no stated quantity enters a relation of the model "
             "and cancels."),
}
NO_K = {
    "S645": "No stated idealisation has a quantity that decides it with a closed-form out-of-regime answer (v1 has no K cell).",
    "S515": "A window that rose through the free surface would be a different problem with another geometry (v1 has no K cell).",
    "S252": "The regime of circular orbits has no sharp threshold quantity and no definite out-of-regime answer.",
    "S212": "No stated quantity marks a regime; a capacitor voltage rating would be an equipment rating.",
    "S647": "No stated idealisation has a quantity that decides it with a closed-form answer (v1 has no K cell).",
    "S581": "The emission fraction is stated to hold whatever the power; no quantity switches it (v1 has no K cell).",
    "S453": "The paraxial condition has no threshold quantity with a closed-form answer (v1 has no K cell).",
    "S460": "No stated quantity switches the refraction law (v1 has no K cell).",
    "S343": "The conductivity law fails continuously at low temperature, with no definite out-of-regime answer (v1 has no K cell).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    "S645": (("shaft", "in", "lab"), ("shaft", "in", "dome"), ("cane", "in", "mall")),
    "S515": (("tun", "in", "brewery"), ("tun", "in", "dairy"), ("boiler", "in", "stable")),
    "S252": (("satellite", "in", "fleet"), ("satellite", "in", "swarm"), ("probe", "in", "cluster")),
    "S212": (("crane", "in", "quarry"), ("crane", "in", "harbour"), ("compressor", "in", "dock")),
    "S201": (("slider", "in", "academy"), ("slider", "in", "institute"), ("puck", "in", "college")),
    "S647": (("piston", "in", "theatre"), ("piston", "in", "cafe"), ("mixer", "in", "arena")),
    "S581": (("lantern", "in", "inn"), ("lantern", "in", "hotel"), ("beacon", "in", "pub")),
    "S453": (("telescope", "in", "temple"), ("telescope", "in", "palace"), ("scope", "in", "castle")),
    "S460": (("microscope", "in", "hospital"), ("microscope", "in", "pharmacy"), ("reader", "in", "nursery")),
    "S343": (("pot", "in", "villa"), ("pot", "in", "mansion"), ("urn", "in", "cottage")),
}
MOVER_VERBS: dict = {}
