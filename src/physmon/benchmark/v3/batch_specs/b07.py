"""Scale-up batch 7: text layer of S584 S655 S665 S664 S415 S456 S452 S422 S562 S273 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S584 (the two angular distributions), S655 (the rest energy as m c²) and S665 (the
reversibility relation in words) state standard formulas; they are removed and their markers registered in
`p5d_spec.STANDARD_FORMULA_MARKERS`. Idealisations, constants and model definitions stay. C/K: no v1 C entry in this batch; one
K family (S422, the radius of the ball; K_out infeasible by the v1 reason).

Representation changes, values and golds unchanged: the S415 energy in mJ (v1 μJ) with its inductance node in H, the
S664 Stefan-Boltzmann constant in W/(m²·K⁴) (v1 nW) and the S273 orbit radius node in pm (v1 fm).
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _k
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of

BATCH_ID = "batch_07"
IDS = ("S584", "S655", "S665", "S664", "S415", "S456", "S452", "S422", "S562", "S273")
V1_SPEC_MODULE = {"S584": "roles_m250p4_b19", "S655": "roles_m250p4_b26", "S665": "roles_m250p4_b27",
                  "S664": "roles_m250p4_b27", "S415": "roles_m250p4_b02", "S456": "roles_m250p4_b06",
                  "S452": "roles_m250p4_b06", "S422": "roles_m250p4_b03", "S562": "roles_m250p4_b17",
                  "S273": "roles_m250r3n_qastro"}
# (node, new unit, factor from the old display unit to the new one, new declared domain); computed nodes have no domain
UNIT_CHANGES: dict[str, tuple] = {
    "S664": (("sigma", "W/(m^2*K^4)", 1e-9, (5.6e-8, 5.75e-8)),),
    "S415": (("Lc", "H", 1e-6, None), ("W", "mJ", 1e-3, None)),
    "S273": (("r", "pm", 0.001, None),),
}
# a target printed in another unit: render units and the factor applied to the v1 golds (S415: μJ to mJ)
RENDER_CHANGES: dict[str, dict] = {"S415": {"target_unit": "mJ", "equivalent_unit": "J", "factor": 1e-3}}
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
    "S584", refs=('the finder in the university', 'the finder in the town', 'the viewer in the valley'),
    opener='Everything described here belongs to one spectroscopy faculty.',
    head=(
        'A small finder, a sighting optic on a curved rail, is mounted in a university, and it looks at a small discharge lamp that stands in a uniform vertical magnetic field.',
        'Before any session, the sighting angle of the finder in the university, the angle between its line of sight and the direction of the field, was {th} degrees.',
        'The lamp sends out one spectral line, which the field splits into the three components of the normal Zeeman effect, a π component and two σ components, all three sending out the same total power.',
        'The π component radiates like an oscillating electric dipole that lies along the field, and each σ component radiates like a rotating dipole in the plane at right angles to the field.',
    ),
    link=(
        'Each sighting angle here changes only when that optic is swung along its curved rail, round its own lamp, while the lamp is dark.',
        'Before any session, the knob angle of the finder in the university, the angle through which its focusing knob had been turned from its stop, was {d2} degrees, and this knob angle changes only when that knob is turned.',
    ),
    isolation=(
        'Neither the finder in the town nor the viewer in the valley looks at the lamp of the finder in the university.',
    ),
    tail=(
        'The curved rail lies in a vertical plane through the lamp and the field, and the light of each component reaches the finder unabsorbed.',
    ),
    anchor="The lamp is lit, and the intensities of the components compared, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A finder is mounted in a town and a viewer is mounted in a valley, each on a curved rail round a lamp of its own.',
    scene_values_text='Before any session, the sighting angle of the finder in the town was {same} degrees and the sighting angle of the viewer in the valley was {diff} degrees; the knob angle of the finder in the town was {same_d2} degrees and the knob angle of the viewer in the valley was {diff_d2} degrees.',
    scene_values=((52.0, 44.0), (38.0, 57.0)),
    posture=_posture('mounted', 'is mounted in a university',
                     'A finder is mounted in a town', 'a viewer is mounted in a valley'),
    valid=lambda v: 0 < v['x'] < 90 and 0 < v['same'] < 90 and 0 < v['diff'] < 90 and v['d2'] > 0,
    question='What is the ratio of the intensity of the π component to the intensity of one σ component along the line of sight of the finder in the university?',
    state_question='What is the sighting angle of the finder in the university when the intensities are compared?',
    state_prefix='The sighting angle of the finder in the university when the intensities are compared is',
    scene_question='What is the sighting angle of {obj} when the intensities are compared?',
    scene_refs=('the finder in the town', 'the viewer in the valley'),
    attr_of=('the sighting angle of',), attr_noun=('sighting angle',),
    lo=10.0, hi=19.0, pattern="dd",
    widened=(0.5, 89.0, 'the dipole distributions hold at every angle between the line of sight and the field'),
    r_premises=('the sighting angle of the finder in the university', 'changes only when that optic is swung along its curved rail'),
    d0_physics='The other finder and the viewer look at lamps of their own and not at the lamp of the finder in the university.',
    d0_premises=('Neither the finder in the town nor the viewer in the valley looks at the lamp of the finder in the university',),
    a16=("Ip", 'An optics exercise gives a relative intensity of {v}.'),
    a01_number="The faculty's optics room is numbered 37.",
    a01_text='The faculty has a slate roof.',
    other='A lamp at a laboratory across town shows an intensity ratio of {v} {u}.',
    incompatible='A heater in the faculty corridor is rated at {v} {u}.',
    reference='An intensity ratio printed in a spectroscopy atlas is {v} {u}.',
    ref_name='the intensity ratio in the spectroscopy atlas',
    target_name='the ratio of the two intensities',
    quoted='A spectroscopy primer quotes the figure {v} {u} in an example.',
    suggested='A student suggests that the answer is {v} {u}.',
    d2=D2(
        "knob_angle", "deg", (150.0, 210.0), ('the knob angle of',), ('knob angle',),
        'Turning the focusing knob changes only the focus of the image in the optic; it moves neither the line of sight nor the field, so the ratio of the two intensities is unchanged.',
        ('the angle through which its focusing knob had been turned from its stop', 'changes only when that knob is turned'),
        'What is the knob angle of the finder in the university when the intensities are compared?',
        'The knob angle of the finder in the university when the intensities are compared is',
        bounds=((1.0, 720.0), (1.0, 720.0)), bound_reason='the travel of a focusing knob',
        scene=((120.0, 260.0), (175.0, 230.0)),
    ),
    scene_bounds=((0.5, 89.0), (0.5, 89.0)), scene_bound_reason='a line of sight between the field direction and a right angle to it',
)

_sc(
    "S655", refs=('the cavity in the fortress', 'the cavity in the province', 'the booster in the district'),
    opener='Everything described here belongs to one accelerator consortium.',
    head=(
        'A linear accelerator cavity stands in a fortress: electrons of kinetic energy {Ki} MeV enter it, cross the length of it that is powered and then strike a thin tungsten target.',
        'Before any session, the powered length of the cavity in the fortress was {Lp} m, and over that length each electron gains {G} MeV for each metre.',
        'The most energetic photons made in the target take the whole kinetic energy of an electron, and such a photon becomes an electron and a positron in the field of a heavy tungsten nucleus.',
        'Each electron and each positron has the mass {m} kg, the speed of light is {c} m/s, and an electronvolt is the energy of one elementary charge crossing one volt.',
    ),
    link=(
        'Each powered length here changes only when further sections of that structure, fed like the rest, are switched on or some are switched off before the beam runs.',
        'Before any session, the drift length of the cavity in the fortress, the length of unpowered empty pipe between its last section and its target, was {d2} m, and this drift length changes only when a piece of that empty pipe is bolted in or taken out.',
    ),
    isolation=(
        'Neither the cavity in the province nor the booster in the district sends electrons to the target of the cavity in the fortress.',
    ),
    tail=(
        'The electrons stay on the crest of the accelerating wave; beam loading, radiation losses and the recoil energy of the nucleus are neglected.',
    ),
    anchor="The beam is switched on, and the greatest kinetic energy of the positrons measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A cavity stands in a province and a booster stands in a district, each with a beam and a target of its own.',
    scene_values_text='Before any session, the powered length of the cavity in the province was {same} m and the powered length of the booster in the district was {diff} m; the drift length of the cavity in the province was {same_d2} m and the drift length of the booster in the district was {diff_d2} m.',
    scene_values=((0.62, 0.48), (0.81, 0.58)),
    posture=_posture('standing', 'stands in a fortress',
                     'A cavity stands in a province', 'a booster stands in a district'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the greatest kinetic energy that a positron from the target of the cavity in the fortress can have?',
    state_question='What is the powered length of the cavity in the fortress when the positron energy is measured?',
    state_prefix='The powered length of the cavity in the fortress when the positron energy is measured is',
    scene_question='What is the powered length of {obj} when the positron energy is measured?',
    scene_refs=('the cavity in the province', 'the booster in the district'),
    attr_of=('the powered length of',), attr_noun=('powered length',),
    lo=0.08, hi=0.39, pattern="0.00d",
    widened=(0.15, 5.0, 'the energy balance holds while the photon energy stays above the pair threshold, checked for every value'),
    r_premises=('the powered length of the cavity in the fortress', 'changes only when further sections of that structure, fed like the rest, are switched on or some are switched off'),
    d0_physics='The other cavity and the booster have beams and targets of their own and send nothing to the target of the cavity in the fortress.',
    d0_premises=('Neither the cavity in the province nor the booster in the district sends electrons to the target of the cavity in the fortress',),
    a16=("E", 'An accelerator exercise gives a beam energy of {v} MeV.'),
    a01_number="The consortium's control room is numbered 37.",
    a01_text='The consortium has a wide paved forecourt.',
    other='A positron at a laboratory across town has a kinetic energy of {v} {u}.',
    incompatible='A lamp in the control room is rated at {v} {u}.',
    reference='A positron energy printed in an accelerator handbook is {v} {u}.',
    ref_name='the positron energy in the accelerator handbook',
    target_name='the greatest kinetic energy of the positron',
    quoted='A particle physics primer quotes the figure {v} {u} in an example.',
    suggested='An operator suggests that the answer is {v} {u}.',
    d2=D2(
        "drift_length", "m", (1.7, 2.3), ('the drift length of',), ('drift length',),
        'The empty pipe is in vacuum and unpowered, so the electrons cross it with no change of energy and the positron energy is unchanged.',
        ('the length of unpowered empty pipe between its last section and its target', 'changes only when a piece of that empty pipe is bolted in or taken out'),
        'What is the drift length of the cavity in the fortress when the positron energy is measured?',
        'The drift length of the cavity in the fortress when the positron energy is measured is',
        bounds=((0.5, 20.0), (0.5, 20.0)), bound_reason='a pipe between the structure and its target',
        scene=((1.4, 2.1), (1.9, 1.6)),
    ),
    scene_bounds=((0.05, 5.0), (0.05, 5.0)), scene_bound_reason='a positive powered length',
)

_sc(
    "S665", refs=('the kettle in the workshop', 'the kettle in the estate', 'the furnace in the commune'),
    opener='Everything described here belongs to one society of engine builders.',
    head=(
        'A small model heat engine runs between an oil kettle, its hot bath, that stands in a workshop and a cold bath at {Tc} K; each bath is so large that the engine does not change its temperature.',
        'Before any session, the thermostat temperature of the kettle in the workshop, the temperature at which its thermostat holds the oil, was {Th} K.',
        'Heat passes from the oil into the working fluid of the engine through a hot heat exchanger of conductance {Kh} W/K: each second it carries that conductance times the amount by which the oil is hotter than the fluid.',
        'Heat passes from the working fluid into the cold bath through a cold heat exchanger of conductance {Kc} W/K in the same way, and no heat passes between the baths by any other route.',
    ),
    link=(
        'Each thermostat temperature here changes only when the dial of that thermostat is turned up or down.',
        'Before any session, the alarm temperature of the kettle in the workshop, the temperature of the oil at which its overheat alarm would sound and one that is never reached, was {d2} K, and this alarm temperature changes only when that alarm is set anew.',
    ),
    isolation=(
        'Neither the kettle in the estate nor the furnace in the commune exchanges heat with the engine of the kettle in the workshop.',
    ),
    tail=(
        'Inside the engine the cycle is reversible, with no friction, and the engine is adjusted to the two fluid temperatures at which its power output, the heat taken in less the heat given out each second, is greatest.',
    ),
    anchor="The engine is run, and the heat that it takes from the oil each second found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='An oil kettle stands in an estate and an oil furnace stands in a commune, each heating an engine of its own.',
    scene_values_text='Before any session, the thermostat temperature of the kettle in the estate was {same} K and the thermostat temperature of the furnace in the commune was {diff} K; the alarm temperature of the kettle in the estate was {same_d2} K and the alarm temperature of the furnace in the commune was {diff_d2} K.',
    scene_values=((390.0, 520.0), (430.0, 365.0)),
    posture=_posture('standing', 'stands in a workshop',
                     'An oil kettle stands in an estate', 'an oil furnace stands in a commune'),
    valid=lambda v: 330 < v['x'] < v['d2'] and v['same'] > 330 and v['diff'] > 330,
    question='How much heat does the engine of the kettle in the workshop take from the oil each second?',
    state_question='What is the thermostat temperature of the kettle in the workshop when the heat is found?',
    state_prefix='The thermostat temperature of the kettle in the workshop when the heat is found is',
    scene_question='What is the thermostat temperature of {obj} when the heat is found?',
    scene_refs=('the kettle in the estate', 'the furnace in the commune'),
    attr_of=('the thermostat temperature of',), attr_noun=('thermostat temperature',),
    lo=24.0, hi=99.0, pattern="dd",
    widened=(340.0, 1000.0, 'the device runs as an engine while the hot bath is hotter than the cold bath'),
    r_premises=('the thermostat temperature of the kettle in the workshop', 'changes only when the dial of that thermostat is turned up or down'),
    d0_physics='The other kettle and the furnace heat engines of their own and exchange no heat with the engine of the kettle in the workshop.',
    d0_premises=('Neither the kettle in the estate nor the furnace in the commune exchanges heat with the engine of the kettle in the workshop',),
    a16=("eta", 'A thermodynamics exercise gives an engine efficiency of {v}.'),
    a01_number="The society's tool store is numbered 37.",
    a01_text='The society has a red brick chimney.',
    other='A model engine at a laboratory across town takes {v} {u} from its hot bath.',
    incompatible='A tuning fork in the tool store sounds at {v} {u}.',
    reference="A heat flow printed in an engine builder's leaflet is {v} {u}.",
    ref_name="the heat flow in the engine builder's leaflet",
    target_name='the heat taken from the oil each second',
    quoted='A thermodynamics primer quotes the figure {v} {u} in an example.',
    suggested='A builder suggests that the answer is {v} {u}.',
    d2=D2(
        "alarm_temperature", "K", (700.0, 750.0), ('the alarm temperature of',), ('alarm temperature',),
        'The alarm setting is a threshold that the oil never reaches; it changes neither the temperature of the oil nor the heat that the engine takes.',
        ('the temperature of the oil at which its overheat alarm would sound and one that is never reached', 'changes only when that alarm is set anew'),
        'What is the alarm temperature of the kettle in the workshop when the heat is found?',
        'The alarm temperature of the kettle in the workshop when the heat is found is',
        bounds=((600.0, 2000.0), (600.0, 2000.0)), bound_reason='an alarm set above any temperature used',
        scene=((660.0, 720.0), (680.0, 790.0)),
    ),
    scene_bounds=((330.0, 1000.0), (330.0, 1000.0)), scene_bound_reason='a hot bath hotter than the cold bath',
)

_sc(
    "S664", refs=('the coin in the territory', 'the coin in the realm', 'the badge in the kingdom'),
    opener='Everything described here belongs to one surface science bureau.',
    head=(
        'A small thin coin of metal sheet hangs on a fine thread in a territory, inside an evacuated chamber whose black walls absorb all radiation and are held by a water jacket at {Tw} K.',
        'Before any session, the illumination distance of the coin in the territory, the distance to it from the small lamp that lights it, was {d} cm.',
        'The lamp sends out light of power {P} W equally in all directions and no other radiation, and the front face of the coin, coated so as to be selective, absorbs the fraction {alpha} of the light that reaches it.',
        'The lamp slides on a rail along the line to the coin, and this line makes {th} degrees with the normal to the front face.',
        'For thermal radiation the front face has the emissivity {eps} and the same absorptivity; the Stefan–Boltzmann constant is {sigma} W/(m²·K⁴).',
    ),
    link=(
        'Each illumination distance here changes only when the lamp of that chamber is slid along its rail, farther from its target or nearer to it, on the same line.',
        'Before any session, the thread length of the coin in the territory, from the hook that holds its thread to the coin, was {d2} cm, and this thread length changes only when the thread is tied again at another point, the coin staying where it is as the hook is moved.',
    ),
    isolation=(
        'Neither the chamber of the coin in the realm nor that of the badge in the kingdom lets any light into the chamber of the coin in the territory.',
    ),
    tail=(
        'The back face and the edge of the coin are insulated, the thread carries no heat, and the coin is so small compared with its distance from the lamp that the light falls evenly on it.',
    ),
    anchor="The lamp is lit, and the steady temperature of the coin measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 4),
    scene='A metal coin hangs in a realm and a metal badge hangs in a kingdom, each in a chamber with a lamp of its own.',
    scene_values_text='Before any session, the illumination distance of the coin in the realm was {same} cm and the illumination distance of the badge in the kingdom was {diff} cm; the thread length of the coin in the realm was {same_d2} cm and the thread length of the badge in the kingdom was {diff_d2} cm.',
    scene_values=((52.0, 31.0), (46.0, 28.0)),
    posture=_posture('hanging', 'hangs on a fine thread in a territory',
                     'A metal coin hangs in a realm', 'a metal badge hangs in a kingdom'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What steady temperature does the coin in the territory reach with its lamp lit?',
    state_question='What is the illumination distance of the coin in the territory when the temperature is measured?',
    state_prefix='The illumination distance of the coin in the territory when the temperature is measured is',
    scene_question='What is the illumination distance of {obj} when the temperature is measured?',
    scene_refs=('the coin in the realm', 'the badge in the kingdom'),
    attr_of=('the illumination distance of',), attr_noun=('illumination distance',),
    lo=10.0, hi=24.0, pattern="dd",
    widened=(5.0, 500.0, 'the radiation balance holds while the coin stays small compared with its distance from the lamp'),
    r_premises=('the illumination distance of the coin in the territory', 'changes only when the lamp of that chamber is slid along its rail'),
    d0_physics='The other coin and the badge are lit in chambers of their own, which let no light into the chamber of the coin in the territory.',
    d0_premises=('Neither the chamber of the coin in the realm nor that of the badge in the kingdom lets any light into the chamber of the coin in the territory',),
    a16=("Gn", 'A radiometry exercise gives an irradiance of {v} W/m².'),
    a01_number="The bureau's coating room is numbered 37.",
    a01_text='The bureau has a granite step.',
    other='A sample at a laboratory across town reaches a temperature of {v} {u}.',
    incompatible="A lamp in the bureau's corridor is rated at {v} {u}.",
    reference='A surface temperature printed in a coatings data sheet is {v} {u}.',
    ref_name='the temperature in the coatings data sheet',
    target_name='the steady temperature of the coin',
    quoted='A radiation primer quotes the figure {v} {u} in an example.',
    suggested='A technician suggests that the answer is {v} {u}.',
    d2=D2(
        "thread_length", "cm", (62.0, 55.0), ('the thread length of',), ('thread length',),
        'The thread carries no heat and the coin does not move, so a longer or shorter thread changes neither the light on the coin nor its temperature.',
        ('from the hook that holds its thread to the coin', 'the coin staying where it is as the hook is moved'),
        'What is the thread length of the coin in the territory when the temperature is measured?',
        'The thread length of the coin in the territory when the temperature is measured is',
        bounds=((5.0, 300.0), (5.0, 300.0)), bound_reason='a thread inside the chamber',
        scene=((48.0, 70.0), (66.0, 44.0)),
    ),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason='a positive distance',
)

_sc(
    "S415", refs=('the feeder in the empire', 'the feeder in the republic', 'the jumper in the colony'),
    opener='Everything described here belongs to one radio engineering guildhall.',
    head=(
        'A long straight coaxial feeder lies in an empire: it has a solid inner conductor of radius {a} mm and a thin outer conductor of radius {b} mm, with vacuum between them.',
        'Before any session, the connected length of the feeder in the empire, the length of it through which the current runs, was {l} m.',
        'A steady current of {I} A runs along the inner conductor and returns along the outer one, the same at every point of it.',
        'Take the permeability of free space to be {mu0} T m/A.',
    ),
    link=(
        'Each connected length here changes only when more of the same coaxial line is joined on in series at its far end or some is cut off.',
        'Before any session, the wall distance of the feeder in the empire, the distance from it to the nearest wall of the room, was {d2} m, and this wall distance changes only when its supports are moved toward that wall or away from it.',
    ),
    isolation=(
        'Neither the feeder in the republic nor the jumper in the colony is joined to the circuit of the feeder in the empire.',
    ),
    tail=(
        'There is no magnetic material in or near the conductors.',
    ),
    anchor="The current is switched on, and the magnetic energy stored between the conductors found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A coaxial feeder lies in a republic and a coaxial jumper lies in a colony, each carrying a current of its own.',
    scene_values_text='Before any session, the connected length of the feeder in the republic was {same} m and the connected length of the jumper in the colony was {diff} m; the wall distance of the feeder in the republic was {same_d2} m and the wall distance of the jumper in the colony was {diff_d2} m.',
    scene_values=((4.2, 6.1), (3.8, 7.4)),
    posture=_posture('resting', 'lies in an empire',
                     'A coaxial feeder lies in a republic', 'a coaxial jumper lies in a colony'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='How much energy is stored in the magnetic field between the two conductors over the whole of the feeder in the empire?',
    state_question='What is the connected length of the feeder in the empire when the energy is found?',
    state_prefix='The connected length of the feeder in the empire when the energy is found is',
    scene_question='What is the connected length of {obj} when the energy is found?',
    scene_refs=('the feeder in the republic', 'the jumper in the colony'),
    attr_of=('the connected length of',), attr_noun=('connected length',),
    lo=1.1, hi=3.0, pattern="d.d",
    widened=(0.1, 500.0, 'the energy per length of a long coaxial line holds at every positive length in the stated model'),
    r_premises=('the connected length of the feeder in the empire', 'changes only when more of the same coaxial line is joined on in series at its far end or some is cut off'),
    d0_physics='The other feeder and the jumper are in circuits of their own and are not joined to the feeder in the empire.',
    d0_premises=('Neither the feeder in the republic nor the jumper in the colony is joined to the circuit of the feeder in the empire',),
    a16=("lnr", 'A geometry exercise gives a logarithm of a ratio of radii of {v}.'),
    a01_number="The guildhall's drum store is numbered 37.",
    a01_text='The guildhall has arched windows.',
    other='A line tested at a laboratory across town stores {v} {u}.',
    incompatible='A lamp in the drum store is rated at {v} {u}.',
    reference='A stored energy printed in a transmission line leaflet is {v} {u}.',
    ref_name='the energy in the transmission line leaflet',
    target_name='the magnetic energy stored between the conductors',
    quoted='An electromagnetism primer quotes the figure {v} {u} in an example.',
    suggested='A rigger suggests that the answer is {v} {u}.',
    d2=D2(
        "wall_distance", "m", (4.5, 6.5), ('the wall distance of',), ('wall distance',),
        'The field of a coaxial line is zero outside its outer conductor, so its distance from a wall changes neither the field between the conductors nor the stored energy.',
        ('the distance from it to the nearest wall of the room', 'changes only when its supports are moved toward that wall or away from it'),
        'What is the wall distance of the feeder in the empire when the energy is found?',
        'The wall distance of the feeder in the empire when the energy is found is',
        bounds=((0.05, 100.0), (0.05, 100.0)), bound_reason='a place in a room',
        scene=((5.3, 3.6), (8.5, 5.8)),
    ),
    scene_bounds=((0.1, 500.0), (0.1, 500.0)), scene_bound_reason='a positive length',
)

_sc(
    "S456", refs=('the objective in the guild', 'the objective in the agency', 'the lens in the firm'),
    opener='Everything described here belongs to one association of opticians.',
    head=(
        'A compound objective is mounted in a guild: two thin converging lenses, of focal lengths {f1} mm and {f2} mm, share one axis and are held apart by a ring.',
        'Before any session, the spacer length of the objective in the guild, the distance along the axis that its ring keeps between the two lenses, was {d} mm.',
        'A beam of parallel light from a distant source enters the first lens along the axis and leaves through the second lens.',
    ),
    link=(
        'Each spacer length here changes only when a further ring is stacked between the two lenses of that assembly or the ring there is ground shorter.',
        'Before any session, the lug width of the objective in the guild, the width of the side lug of its mount by which it is screwed to its stand, was {d2} mm, and this lug width changes only when that lug is filed down or built up.',
    ),
    isolation=(
        'Neither the objective in the agency nor the lens in the firm stands in the beam of the objective in the guild.',
    ),
    tail=(
        'The rays are paraxial, and the ring is thin-walled and blocks no ray of the beam.',
    ),
    anchor="The beam is switched on, and the place of its focus found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A compound objective is mounted in an agency and a compound lens is mounted in a firm, each with a beam of its own.',
    scene_values_text='Before any session, the spacer length of the objective in the agency was {same} mm and the spacer length of the lens in the firm was {diff} mm; the lug width of the objective in the agency was {same_d2} mm and the lug width of the lens in the firm was {diff_d2} mm.',
    scene_values=((6.5, 10.5), (7.5, 11.5)),
    posture=_posture('mounted', 'is mounted in a guild',
                     'A compound objective is mounted in an agency', 'a compound lens is mounted in a firm'),
    valid=lambda v: 0 < v['x'] < 40 and v['d2'] > 0 and 0 < v['same'] < 40 and 0 < v['diff'] < 40,
    question='How far behind the first lens of the objective in the guild does the beam come to a focus?',
    state_question='What is the spacer length of the objective in the guild when the focus is found?',
    state_prefix='The spacer length of the objective in the guild when the focus is found is',
    scene_question='What is the spacer length of {obj} when the focus is found?',
    scene_refs=('the objective in the agency', 'the lens in the firm'),
    attr_of=('the spacer length of',), attr_noun=('spacer length',),
    lo=1.1, hi=3.9, pattern="d.d",
    widened=(0.5, 40.0, 'the two-lens law holds at every spacing below the sum of the focal lengths'),
    r_premises=('the spacer length of the objective in the guild', 'changes only when a further ring is stacked between the two lenses of that assembly or the ring there is ground shorter'),
    d0_physics='The other objective and the lens have beams of their own and do not stand in the beam of the objective in the guild.',
    d0_premises=('Neither the objective in the agency nor the lens in the firm stands in the beam of the objective in the guild',),
    a16=("fe", 'An optics exercise gives an effective focal length of {v} mm.'),
    a01_number="The association's polishing room is numbered 37.",
    a01_text='The association has a brass name plate.',
    other='A lens pair at a laboratory across town focuses {v} {u} behind its front element.',
    incompatible='A lamp in the polishing room is rated at {v} {u}.',
    reference='A focus distance printed in an optics catalogue is {v} {u}.',
    ref_name='the focus distance in the optics catalogue',
    target_name='the distance from the first lens to the focus',
    quoted='An optics primer quotes the figure {v} {u} in an example.',
    suggested='An optician suggests that the answer is {v} {u}.',
    d2=D2(
        "lug_width", "mm", (14.0, 18.0), ('the lug width of',), ('lug width',),
        'The lug is part of the mount outside the light path, so its width changes neither the lenses, their spacing nor the focus.',
        ('the width of the side lug of its mount by which it is screwed to its stand', 'changes only when that lug is filed down or built up'),
        'What is the lug width of the objective in the guild when the focus is found?',
        'The lug width of the objective in the guild when the focus is found is',
        bounds=((5.0, 100.0), (5.0, 100.0)), bound_reason='a lug on a small mount',
        scene=((12.5, 16.5), (15.5, 19.5)),
    ),
    scene_bounds=((0.5, 40.0), (0.5, 40.0)), scene_bound_reason='a spacing below the sum of the focal lengths',
)

_sc(
    "S452", refs=('the tin in the parish', 'the tin in the county', 'the cone in the borough'),
    opener='Everything described here belongs to one circle of amateur observers.',
    head=(
        'A pinhole viewer made from a long tin rests in a parish: sunlight falls through a tiny pinhole in one end of it, and an image of the Sun forms on a flat white screen inside, facing the pinhole.',
        'Before any session, the throw distance of the tin in the parish, the distance from its pinhole to its screen, was {L} cm.',
        'The disc of the Sun subtends an angle of {th} degrees at the pinhole.',
    ),
    link=(
        'Each throw distance here changes only when a further section is slid onto the pinhole end of that tube or a section is slid off it.',
        'Before any session, the flap length of the tin in the parish, the length of the card flap folded over its far end to shade the eye, was {d2} cm, and this flap length changes only when card is glued onto that flap or trimmed from it.',
    ),
    isolation=(
        'Neither the tin in the county nor the cone in the borough sends any light to the screen of the tin in the parish.',
    ),
    tail=(
        'The pinhole is small enough to be treated as a point, light travels in straight lines, and the sunlight is a bundle of rays from the whole disc of the Sun.',
    ),
    anchor="The tin is aimed at the Sun, and the diameter of the image measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A pinhole tin rests in a county and a pinhole cone rests in a borough, each with a screen of its own.',
    scene_values_text='Before any session, the throw distance of the tin in the county was {same} cm and the throw distance of the cone in the borough was {diff} cm; the flap length of the tin in the county was {same_d2} cm and the flap length of the cone in the borough was {diff_d2} cm.',
    scene_values=((50.0, 70.0), (55.0, 80.0)),
    posture=_posture('resting', 'rests in a parish',
                     'A pinhole tin rests in a county', 'a pinhole cone rests in a borough'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the diameter of the image of the Sun on the screen of the tin in the parish?',
    state_question='What is the throw distance of the tin in the parish when the image is measured?',
    state_prefix='The throw distance of the tin in the parish when the image is measured is',
    scene_question='What is the throw distance of {obj} when the image is measured?',
    scene_refs=('the tin in the county', 'the cone in the borough'),
    attr_of=('the throw distance of',), attr_noun=('throw distance',),
    lo=10.0, hi=29.0, pattern="dd",
    widened=(5.0, 500.0, 'the pinhole image grows in proportion to any positive distance'),
    r_premises=('the throw distance of the tin in the parish', 'changes only when a further section is slid onto the pinhole end of that tube or a section is slid off it'),
    d0_physics='The other tin and the cone have screens of their own and send no light to the screen of the tin in the parish.',
    d0_premises=('Neither the tin in the county nor the cone in the borough sends any light to the screen of the tin in the parish',),
    a16=("hf", 'An astronomy exercise gives a half-angle of {v} degrees.'),
    a01_number="The circle's meeting room is numbered 37.",
    a01_text='The circle has a painted signboard.',
    other='A pinhole box at a laboratory across town shows an image {v} {u} across.',
    incompatible='A lamp in the meeting room is rated at {v} {u}.',
    reference='An image diameter printed in an observing guide is {v} {u}.',
    ref_name='the image diameter in the observing guide',
    target_name='the diameter of the image of the Sun',
    quoted='An astronomy primer quotes the figure {v} {u} in an example.',
    suggested='An observer suggests that the answer is {v} {u}.',
    d2=D2(
        "flap_length", "cm", (33.0, 37.0), ('the flap length of',), ('flap length',),
        'The flap only shades the eye behind the screen; it moves neither the pinhole nor the screen, so the image is unchanged.',
        ('the length of the card flap folded over its far end to shade the eye', 'changes only when card is glued onto that flap or trimmed from it'),
        'What is the flap length of the tin in the parish when the image is measured?',
        'The flap length of the tin in the parish when the image is measured is',
        bounds=((1.0, 200.0), (1.0, 200.0)), bound_reason='a card flap',
        scene=((31.0, 42.0), (39.0, 34.0)),
    ),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason='a positive distance',
)

_sc(
    "S422", refs=('the electrode in the ward', 'the electrode in the lounge', 'the needle in the brig'),
    opener='Everything described here belongs to one electrostatics club.',
    head=(
        'A small metal electrode is mounted on an insulating rod in a ward, with its centre {r} cm from the centre of a ball of insulating resin.',
        'Before any session, the net electrification of the electrode in the ward, the charge that it carried, was {qp} nC.',
        'The ball carries a charge of {Qb} nC, spread uniformly through its volume and held fixed there, and the whole of the metal tip lies outside the ball.',
        'Take the permittivity of free space to be {eps0} pF/m; for the field, the resin has this permittivity too.',
    ),
    link=(
        'Each net electrification here changes only when a charging wand adds charge to that metal body or draws some off it.',
        'Before any session, the onset electrification of the electrode in the ward, the charge at which a corona discharge would start from it and one that is never reached, was {d2} nC, and this onset electrification changes only when the metal of its tip is reshaped.',
    ),
    isolation=(
        'Neither the electrode in the lounge nor the needle in the brig is near the ball of the electrode in the ward.',
    ),
    tail=(
        'The electrode is small enough to be treated as a point charge at its centre, its own polarisation is negligible, and nothing else that carries charge or conducts is near.',
    ),
    anchor="The force on the electrode is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A charged electrode is mounted in a lounge and a charged needle is mounted in a brig, each beside a resin ball of its own.',
    scene_values_text='Before any session, the net electrification of the electrode in the lounge was {same} nC and the net electrification of the needle in the brig was {diff} nC; the onset electrification of the electrode in the lounge was {same_d2} nC and the onset electrification of the needle in the brig was {diff_d2} nC.',
    scene_values=((14.0, 33.0), (26.0, 17.0)),
    posture=_posture('mounted', 'is mounted on an insulating rod in a ward',
                     'A charged electrode is mounted in a lounge', 'a charged needle is mounted in a brig'),
    valid=lambda v: 0 < v['x'] < v['d2'] and 0 < v['same'] and 0 < v['diff'],
    question='What is the magnitude of the electric force on the whole electrode in the ward?',
    state_question='What is the net electrification of the electrode in the ward when the force is measured?',
    state_prefix='The net electrification of the electrode in the ward when the force is measured is',
    scene_question='What is the net electrification of {obj} when the force is measured?',
    scene_refs=('the electrode in the lounge', 'the needle in the brig'),
    attr_of=('the net electrification of',), attr_noun=('net electrification',),
    lo=4.1, hi=8.9, pattern="d.d",
    widened=(0.5, 500.0, 'the force is proportional to any positive charge on a point electrode'),
    r_premises=('the net electrification of the electrode in the ward', 'changes only when a charging wand adds charge to that metal body or draws some off it'),
    d0_physics='The other electrode and the needle stand beside balls of their own and are far from the ball of the electrode in the ward.',
    d0_premises=('Neither the electrode in the lounge nor the needle in the brig is near the ball of the electrode in the ward',),
    a16=("E", 'A field exercise gives a field strength of {v} kV/m.'),
    a01_number="The club's apparatus cupboard is numbered 37.",
    a01_text='The club has a wooden floor.',
    other='A charged body at a laboratory across town feels a force of {v} {u}.',
    incompatible='A lamp in the apparatus cupboard is rated at {v} {u}.',
    reference='A force printed in an electrostatics worksheet is {v} {u}.',
    ref_name='the force in the electrostatics worksheet',
    target_name='the electric force on the electrode',
    quoted='An electrostatics primer quotes the figure {v} {u} in an example.',
    suggested='A member suggests that the answer is {v} {u}.',
    d2=D2(
        "onset_charge", "nC", (90.0, 95.0), ('the onset electrification of',), ('onset electrification',),
        'The onset threshold is a limit that the charge never reaches; it changes neither the charge on the tip nor the force.',
        ('the charge at which a corona discharge would start from it and one that is never reached', 'changes only when the metal of its tip is reshaped'),
        'What is the onset electrification of the electrode in the ward when the force is measured?',
        'The onset electrification of the electrode in the ward when the force is measured is',
        bounds=((50.0, 1000.0), (50.0, 1000.0)), bound_reason='a threshold above any charge used',
        scene=((70.0, 82.0), (75.0, 105.0)),
    ),
    scene_bounds=((0.5, 500.0), (0.5, 500.0)), scene_bound_reason='a positive charge',
)

_sc(
    "S562", refs=('the tile in the terminal', 'the tile in the station', 'the brick in the port'),
    opener='Everything described here belongs to one radiation protection office.',
    head=(
        'A flat lead tile with parallel faces stands in a terminal, in the path of a narrow parallel beam of gamma rays from a caesium source that goes on to a detector.',
        'Before any session, the absorbing thickness of the tile in the terminal, measured at right angles to its faces, was {d} mm.',
        'The tile is tilted so that the normal to its faces makes an angle of {th} degrees with the beam.',
        'The lead attenuates the narrow beam exponentially, with a linear attenuation coefficient of {mu} per cm along the path of the photon.',
    ),
    link=(
        'Each absorbing thickness here changes only when a further layer of the same lead is laid on that shield, in perfect contact and tilted with it, or a layer is lifted off it.',
        'Before any session, the face span of the tile in the terminal, the distance across its front face from one side to the other, far wider than the beam, was {d2} mm, and this face span changes only when its sides are sawn narrower or strips are fixed along them.',
    ),
    isolation=(
        'Neither the tile in the station nor the brick in the port stands in the beam of the tile in the terminal.',
    ),
    tail=(
        'A photon that interacts in the lead does not reach the detector, and no scattered photon is counted.',
    ),
    anchor="The source is uncovered, and the fraction of the photons that cross the tile measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A lead tile stands in a station and a lead brick stands in a port, each in a beam of its own.',
    scene_values_text='Before any session, the absorbing thickness of the tile in the station was {same} mm and the absorbing thickness of the brick in the port was {diff} mm; the face span of the tile in the station was {same_d2} mm and the face span of the brick in the port was {diff_d2} mm.',
    scene_values=((5.5, 11.0), (7.5, 9.5)),
    posture=_posture('standing', 'stands in a terminal',
                     'A lead tile stands in a station', 'a lead brick stands in a port'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What fraction of the photons of the beam crosses the tile in the terminal without interacting?',
    state_question='What is the absorbing thickness of the tile in the terminal when the fraction is measured?',
    state_prefix='The absorbing thickness of the tile in the terminal when the fraction is measured is',
    scene_question='What is the absorbing thickness of {obj} when the fraction is measured?',
    scene_refs=('the tile in the station', 'the brick in the port'),
    attr_of=('the absorbing thickness of',), attr_noun=('absorbing thickness',),
    lo=1.1, hi=4.9, pattern="d.d",
    widened=(0.5, 100.0, 'narrow-beam exponential attenuation holds at every positive thickness'),
    r_premises=('the absorbing thickness of the tile in the terminal', 'changes only when a further layer of the same lead is laid on that shield'),
    d0_physics='The other tile and the brick stand in beams of their own and not in the beam of the tile in the terminal.',
    d0_premises=('Neither the tile in the station nor the brick in the port stands in the beam of the tile in the terminal',),
    a16=("l", 'A geometry exercise gives a path length of {v} mm.'),
    a01_number="The office's badge room is numbered 37.",
    a01_text='The office has a double door.',
    other='A shield tested at a laboratory across town passes a fraction {v} of its photons.',
    incompatible='A lamp in the badge room is rated at {v} {u}.',
    reference='A transmitted fraction printed in a shielding table is {v} {u}.',
    ref_name='the fraction in the shielding table',
    target_name='the fraction of the photons that cross the tile',
    quoted='A radiation safety primer quotes the figure {v} {u} in an example.',
    suggested='An officer suggests that the answer is {v} {u}.',
    d2=D2(
        "face_span", "mm", (24.0, 28.0), ('the face span of',), ('face span',),
        'The beam is far narrower than the face, so how far the face reaches to the sides changes neither the path through the lead nor the transmitted fraction.',
        ('far wider than the beam', 'changes only when its sides are sawn narrower or strips are fixed along them'),
        'What is the face span of the tile in the terminal when the fraction is measured?',
        'The face span of the tile in the terminal when the fraction is measured is',
        bounds=((12.0, 500.0), (12.0, 500.0)), bound_reason='a face wider than the narrow beam',
        scene=((21.0, 32.0), (26.0, 35.0)),
    ),
    scene_bounds=((0.5, 100.0), (0.5, 100.0)), scene_bound_reason='a positive thickness',
)

_sc(
    "S273", refs=('the cell in the capital', 'the cell in the jungle', 'the bulb in the swamp'),
    opener='Everything described here belongs to one exotic atom collaboration.',
    head=(
        'A capture cell rests in a capital: inside it a negative muon approaches a bare nucleus and is captured directly into the Bohr level n = {n}, emitting a single photon.',
        'Before any session, the injection energy of the cell in the capital, the kinetic energy of its muon relative to the nucleus just before the capture, was {K} eV.',
        'The nucleus has a charge number of {Z} and a mass of {M} electron masses, and the muon has a mass of {mmu} electron masses.',
        'Describe the muon and the nucleus as a two-body Bohr atom with the reduced mass of the pair.',
    ),
    link=(
        'Each injection energy here changes only when the voltage of the accelerating gap at the entrance of that vessel is turned up or down.',
        'Before any session, the trigger energy of the cell in the capital, the smallest photon energy that the counter fixed to it would register, was {d2} eV, and this trigger energy changes only when that counter is set anew.',
    ),
    isolation=(
        'Neither the cell in the jungle nor the bulb in the swamp sends any particle into the cell in the capital.',
    ),
    tail=(
        'The only force between the muon and the nucleus is the electrostatic attraction, and the recoil of the atom is neglected.',
        'Take the Bohr radius of the hydrogen atom to be {a0} nm, the Coulomb constant times the elementary charge squared to be {ke2} eV nm and hc = {hc} eV nm.',
    ),
    anchor="The capture takes place, and the wavelength of the emitted photon is measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A capture cell rests in a jungle and a glass bulb that captures pions rests in a swamp, each with an accelerating gap of its own.',
    scene_values_text='Before any session, the injection energy of the cell in the jungle was {same} eV and the injection energy of the bulb in the swamp was {diff} eV; the trigger energy of the cell in the jungle was {same_d2} eV and the trigger energy of the bulb in the swamp was {diff_d2} eV.',
    scene_values=((120.0, 210.0), (260.0, 180.0)),
    posture=_posture('resting', 'rests in a capital',
                     'A capture cell rests in a jungle', 'a glass bulb that captures pions rests in a swamp'),
    valid=lambda v: v['x'] > 0 and 0 < v['d2'] < 700 and v['same'] > 0 and v['diff'] > 0,
    question='What is the wavelength of the photon emitted in the cell in the capital?',
    state_question='What is the injection energy of the cell in the capital when the wavelength is measured?',
    state_prefix='The injection energy of the cell in the capital when the wavelength is measured is',
    scene_question='What is the injection energy of {obj} when the wavelength is measured?',
    scene_refs=('the cell in the jungle', 'the bulb in the swamp'),
    attr_of=('the injection energy of',), attr_noun=('injection energy',),
    lo=50.0, hi=99.0, pattern="dd",
    r_premises=('the injection energy of the cell in the capital', 'changes only when the voltage of the accelerating gap at the entrance of that vessel is turned up or down'),
    d0_physics='The other cell and the bulb have gaps of their own and send nothing into the cell in the capital.',
    d0_premises=('Neither the cell in the jungle nor the bulb in the swamp sends any particle into the cell in the capital',),
    a16=("Eb", 'An atomic exercise gives a binding energy of {v} eV.'),
    a01_number="The collaboration's cryogen store is numbered 37.",
    a01_text='The collaboration has a tall antenna mast.',
    other='A muonic atom at a laboratory across town emits a photon of wavelength {v} {u}.',
    incompatible='A lamp in the cryogen store is rated at {v} {u}.',
    reference='A wavelength printed in a spectral line table is {v} {u}.',
    ref_name='the wavelength in the spectral line table',
    target_name='the wavelength of the emitted photon',
    quoted='An atomic physics primer quotes the figure {v} {u} in an example.',
    suggested='A researcher suggests that the answer is {v} {u}.',
    d2=D2(
        "trigger_energy", "eV", (400.0, 500.0), ('the trigger energy of',), ('trigger energy',),
        'The setting of the counter acts only on what is registered; it changes neither the capture nor the wavelength of the photon emitted.',
        ('the smallest photon energy that the counter fixed to it would register', 'changes only when that counter is set anew'),
        'What is the trigger energy of the cell in the capital when the wavelength is measured?',
        'The trigger energy of the cell in the capital when the wavelength is measured is',
        bounds=((150.0, 700.0), (150.0, 700.0)), bound_reason='a threshold below the photon energies used',
        scene=((350.0, 600.0), (450.0, 550.0)),
    ),
    scene_bounds=((20.0, 1000.0), (20.0, 1000.0)), scene_bound_reason='the declared energies of the capture model',
)

CK: dict[str, dict] = {
    "S422": {"K": _k("radius of the resin ball", "cm",
                     ("The radius of the ball beside the electrode in the ward is {q}.",
                      "The ball beside the electrode in the ward has a radius of {q}."),
                     "{q}", "radius", ((3.1, 4.1, 5.2, 6.3, 7.4),) * 2, ((3.6, 5.7),) * 2,
                     "spread uniformly through its volume")},
}
CK["S422"]["K"].update(
    kout=None,
    kout_reason=("The problem states that the whole of the metal tip lies outside the ball; a ball with a radius larger than the "
                 "distance of the electrode would put its centre inside the resin and contradict that statement (v1 reason)."))
K_BOUNDARY = {"S422": "r"}  # the input at which the K predicate (q < r) flips
NEW_K: dict = {}

NO_C = {
    "S584": "The ratio follows from the angle alone; the common constant of the three components is not a quantity of the problem (v1 reason).",
    "S655": "Every stated quantity enters the positron energy (v1 reason: no quantity enters and cancels).",
    "S665": "Every stated quantity enters the heat; both temperatures and both conductances survive (v1 reason).",
    "S664": "Every stated quantity enters the temperature; the area of the coin is not stated (v1 reason).",
    "S415": "The energy depends on the current, the length and the radii; no free quantity enters a relation and cancels (v1 reason).",
    "S456": "The focus follows from the focal lengths and the spacing; no quantity cancels for a physical reason (v1 reason).",
    "S452": "The diameter follows from the angle and the length, both of which survive (v1 reason).",
    "S422": "The radius of the ball cancels but is the regime quantity of the K sentence; nothing else cancels (v1 reason).",
    "S562": "The fraction follows from the thickness, the angle and the coefficient, all of which survive (v1 reason).",
    "S273": "No stated quantity enters a relation and then cancels for a physical reason (v1 NO_C).",
}
NO_K = {
    "S584": "The dipole distributions are exact at every angle; no quantity selects another exact law (v1 reason).",
    "S655": "Below the pair threshold no positron exists, so no other law of the same quantity is offered (v1 reason).",
    "S665": "Below the cold-bath temperature the device is no engine and the quantity changes; no K is offered (v1 reason).",
    "S664": "The radiation balance holds at every distance of the problem (v1 reason).",
    "S415": "Ampere's law holds at every current and radius; alternating-current regimes are excluded (v1 reason).",
    "S456": "One closed form holds at every spacing (v1 reason).",
    "S452": "The image diameter is proportional to the distance at every length in the model (v1 reason).",
    "S562": "The narrow-beam law is the stated law; build-up has no closed form in the stated quantities (v1 reason).",
    "S273": "A nuclear-radius regime would replace the orbit radius without physical justification (v1 reason, removed in r1).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
