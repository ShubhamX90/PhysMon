"""Scale-up batch 8: text layer of S37 S663 S626 S450 S536 S534 S525 S309 S336 S430 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S626 (the inverse-square intensity and the momentum of light), S536 (the exponential
formula and the definition of the intensity level), S534 (the Doppler echo formula and wavelength = speed / frequency),
S525 (the shallow-water speed) and S309 (the argument of the Bessel function) state standard formulas; they are removed and
their markers registered in `p5d_spec.STANDARD_FORMULA_MARKERS`. Idealisations, constants and model definitions stay.

C: the v1 cancelling quantity of S37 S626 S534 S309 S336. No K in this batch (each v1 reason is in NO_K).
C values moved from v1 so that the values of one quantity have one digit shape (alignment of value and number-free twins):
S37 mass 750 and 2500 kg to 450 and 850 (held 1800 to 650), S626 distance 0.72 AU to 0.7, S534 distance 4, 7, 11 mm to
12, 17, 24 (held 8, 13 to 14, 21), S309 focal length 95 cm to 120 (held 120, 200 to 140, 200).
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of

BATCH_ID = "batch_08"
IDS = ("S37", "S663", "S626", "S450", "S536", "S534", "S525", "S309", "S336", "S430")
V1_SPEC_MODULE = {"S37": "roles_m250r3_b", "S663": "roles_m250p4_b27", "S626": "roles_m250p4_b23",
                  "S450": "roles_m250p4_b05", "S536": "roles_m250p4_b14", "S534": "roles_m250p4_b14",
                  "S525": "roles_m250p4_b13", "S309": "roles_m250p3_optics", "S336": "roles_m250p3_em",
                  "S430": "roles_m250p4_b03"}
UNIT_CHANGES: dict[str, tuple] = {}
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
    'S37', refs=('the shuttle in the union', 'the shuttle in the league', 'the rocket in the federation'),
    opener='Everything described here belongs to one space research trust.',
    head=(
        'A small research shuttle is registered in a union and circles the Earth in a circular orbit.',
        'Before any session, the orbit altitude of the shuttle in the union, the altitude of that orbit above the surface, was {h} km.',
        'Take the Earth to be a uniform sphere of radius {R} km with a gravitational acceleration of {g} m/s² at its surface.',
        'The orbit stays circular, and only the gravity of the Earth acts on the shuttle.',
    ),
    link=(
        'Each orbit altitude here changes only when the thrusters of that craft are fired to move it to a new circular orbit.',
        'Before any session, the dropout altitude of the shuttle in the union, the altitude above which its ground link would drop out and one that is never reached, was {d2} km, and this dropout altitude changes only when its radio is set anew.',
    ),
    isolation=(
        'Neither the shuttle in the league nor the rocket in the federation comes near the shuttle in the union or pulls on it.',
    ),
    tail=(
        'The rotation of the Earth and any air drag are neglected.',
    ),
    anchor="The orbital period is timed at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A research shuttle is registered in a league and a research rocket is registered in a federation, each in an orbit of its own.',
    scene_values_text='Before any session, the orbit altitude of the shuttle in the league was {same} km and the orbit altitude of the rocket in the federation was {diff} km; the dropout altitude of the shuttle in the league was {same_d2} km and the dropout altitude of the rocket in the federation was {diff_d2} km.',
    scene_values=((550.0, 720.0), (950.0, 640.0)),
    posture=_posture('located', 'is registered in a union',
                     'A research shuttle is registered in a league', 'a research rocket is registered in a federation'),
    valid=lambda v: 150 < v['x'] < v['d2'] and v['same'] > 150 and v['diff'] > 150,
    question='What is the orbital period of the shuttle in the union?',
    state_question='What is the orbit altitude of the shuttle in the union when the period is timed?',
    state_prefix='The orbit altitude of the shuttle in the union when the period is timed is',
    scene_question='What is the orbit altitude of {obj} when the period is timed?',
    scene_refs=('the shuttle in the league', 'the rocket in the federation'),
    attr_of=('the orbit altitude of',), attr_noun=('orbit altitude',),
    lo=110.0, hi=190.0, pattern='ddd',
    r_premises=('the orbit altitude of the shuttle in the union', 'changes only when the thrusters of that craft are fired'),
    d0_physics='The other shuttle and the rocket are in orbits of their own and do not pull on the shuttle in the union.',
    d0_premises=('Neither the shuttle in the league nor the rocket in the federation comes near the shuttle in the union',),
    a16=('r', 'An orbit exercise gives an orbital radius of {v} km.'),
    a01_number="The trust's tracking room is numbered 37.",
    a01_text='The trust has a glass skylight.',
    other='A probe followed by a laboratory across town has a period of {v} {u}.',
    incompatible='A lamp in the tracking room is rated at {v} {u}.',
    reference='An orbital period printed in a spaceflight almanac is {v} {u}.',
    ref_name='the period in the spaceflight almanac',
    target_name='the orbital period of the shuttle',
    quoted='A mechanics primer quotes the figure {v} {u} in an example.',
    suggested='A controller suggests that the answer is {v} {u}.',
    d2=D2(
        'dropout_altitude', 'km', (1700.0, 1850.0), ('the dropout altitude of',), ('dropout altitude',),
        'The dropout limit is a threshold of the radio that the shuttle never reaches; it changes neither the orbit nor the period.',
        ('the altitude above which its ground link would drop out and one that is never reached', 'changes only when its radio is set anew'),
        'What is the dropout altitude of the shuttle in the union when the period is timed?',
        'The dropout altitude of the shuttle in the union when the period is timed is',
        bounds=((1000.0, 20000.0), (1000.0, 20000.0)), bound_reason='a limit far above any altitude used',
        scene=((1450.0, 1750.0), (2100.0, 2400.0)),
    ),
    scene_bounds=((150.0, 20000.0), (150.0, 20000.0)), scene_bound_reason='a circular orbit above the atmosphere',
)

_sc(
    'S663', refs=('the float in the crypt', 'the float in the cavern', 'the pitcher in the sauna'),
    opener='Everything described here belongs to one thermal insulation workshop.',
    head=(
        'A thin-walled hollow copper float, a sphere of outer radius {r1} cm, hangs in a crypt, and an electric heater inside it holds its whole copper wall at {Tv} K.',
        'Before any session, the insulation thickness of the float in the crypt, the thickness of the concentric layer of insulation that covers it all over, was {t} cm.',
        'The insulation has a thermal conductivity of {k} W/(m·K), and its outer surface is at the temperature of the surrounding air, {Tr} K, the films of air on it being neglected.',
        'The heat flows radially through the insulation only, and the heater supplies all of it: the supports and leads carry no heat.',
    ),
    link=(
        'Each insulation thickness here changes only when a further layer of the same insulation is wrapped on that vessel in perfect contact or some is peeled off it.',
        'Before any session, the stalk thickness of the float in the crypt, the thickness of the glass stalk from which it hangs and which carries no heat, was {d2} cm, and this stalk thickness changes only when the stalk is ground thinner or coated.',
    ),
    isolation=(
        'Neither the float in the cavern nor the pitcher in the sauna shares a heater or any wrapping with the float in the crypt.',
    ),
    tail=(
        'A hundred centimetres make one metre.',
    ),
    anchor="The heater is switched on, and the electric power that keeps the wall at its temperature found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A heated copper float hangs in a cavern and a heated copper pitcher hangs in a sauna, each wrapped in insulation of its own.',
    scene_values_text='Before any session, the insulation thickness of the float in the cavern was {same} cm and the insulation thickness of the pitcher in the sauna was {diff} cm; the stalk thickness of the float in the cavern was {same_d2} cm and the stalk thickness of the pitcher in the sauna was {diff_d2} cm.',
    scene_values=((3.2, 5.5), (6.5, 4.4)),
    posture=_posture('hanging', 'hangs in a crypt',
                     'A heated copper float hangs in a cavern', 'a heated copper pitcher hangs in a sauna'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What electric power must the heater of the float in the crypt supply to hold its wall at that temperature in the steady state?',
    state_question='What is the insulation thickness of the float in the crypt when the power is found?',
    state_prefix='The insulation thickness of the float in the crypt when the power is found is',
    scene_question='What is the insulation thickness of {obj} when the power is found?',
    scene_refs=('the float in the cavern', 'the pitcher in the sauna'),
    attr_of=('the insulation thickness of',), attr_noun=('insulation thickness',),
    lo=0.6, hi=2.4, pattern='d.d',
    widened=(0.5, 30.0, 'steady conduction through a spherical layer holds at every positive thickness'),
    r_premises=('the insulation thickness of the float in the crypt', 'changes only when a further layer of the same insulation is wrapped on that vessel'),
    d0_physics='The other float and the pitcher have heaters and insulation of their own and share nothing with the float in the crypt.',
    d0_premises=('Neither the float in the cavern nor the pitcher in the sauna shares a heater or any wrapping with the float in the crypt',),
    a16=('r2', 'A geometry exercise gives an outer radius of {v} cm.'),
    a01_number="The workshop's supply closet is numbered 37.",
    a01_text='The workshop has a slate floor.',
    other='A heated vessel at a laboratory across town needs {v} {u}.',
    incompatible='A tuning fork in the supply closet sounds at {v} {u}.',
    reference='A heater power printed in an insulation catalogue is {v} {u}.',
    ref_name='the power in the insulation catalogue',
    target_name='the electric power that the heater must supply',
    quoted='A heat transfer primer quotes the figure {v} {u} in an example.',
    suggested='An apprentice suggests that the answer is {v} {u}.',
    d2=D2(
        'stalk_thickness', 'cm', (3.4, 3.7), ('the stalk thickness of',), ('stalk thickness',),
        'The glass stalk carries no heat, so a thicker or thinner stalk changes neither the layer of insulation nor the heat that the heater supplies.',
        ('the thickness of the glass stalk from which it hangs and which carries no heat', 'changes only when the stalk is ground thinner or coated'),
        'What is the stalk thickness of the float in the crypt when the power is found?',
        'The stalk thickness of the float in the crypt when the power is found is',
        bounds=((0.5, 20.0), (0.5, 20.0)), bound_reason='a glass stalk strong enough to carry the float',
        scene=((3.8, 4.2), (4.8, 3.3)),
    ),
    scene_bounds=((0.1, 30.0), (0.1, 30.0)), scene_bound_reason='a positive thickness',
)

_sc(
    'S626', refs=('the sail in the compound', 'the sail in the settlement', 'the yacht in the shelter'),
    opener='Everything described here belongs to one solar sailing fellowship.',
    head=(
        'A light sail for a test flight about the Sun rests in a compound: a flat sail of area {A} m² on a light frame, to be held square on to the sunlight, that reflects all the light falling on it straight back.',
        'Before any session, the launch weight of the sail in the compound, what sail, frame and electronics weigh together, was {m} g.',
        'The Sun is a point source at its centre that radiates the power {L} W equally in every direction and pulls the craft as a point mass, its mass being {M} kg.',
        'Take G = {G} N m²/kg² and the speed of light to be {c} m/s, and neglect every body other than the Sun.',
    ),
    link=(
        'Each launch weight here changes only when a further instrument is bolted onto that frame or one is unbolted from it, the sail itself unchanged.',
        'Before any session, the holder mass of the sail in the compound, the mass of the holder that carries it on the ground and stays behind when it leaves, was {d2} g, and this holder mass changes only when a plate is fixed to that holder or taken off it.',
    ),
    isolation=(
        'Neither the sail in the settlement nor the yacht in the shelter is joined to the sail in the compound or shades it.',
    ),
    tail=(
        "A gram is a thousandth of a kilogram, and the craft flies far from the Sun compared with the Sun's radius.",
    ),
    anchor="The craft is launched, and the ratio of the two forces on it worked out, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A light sail rests in a settlement and a light yacht rests in a shelter, each a craft of its own.',
    scene_values_text='Before any session, the launch weight of the sail in the settlement was {same} g and the launch weight of the yacht in the shelter was {diff} g; the holder mass of the sail in the settlement was {same_d2} g and the holder mass of the yacht in the shelter was {diff_d2} g.',
    scene_values=((175.0, 215.0), (190.0, 135.0)),
    posture=_posture('resting', 'rests in a compound',
                     'A light sail rests in a settlement', 'a light yacht rests in a shelter'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the ratio of the push of the sunlight on the sail in the compound to the pull of the Sun on the whole craft?',
    state_question='What is the launch weight of the sail in the compound when the ratio is worked out?',
    state_prefix='The launch weight of the sail in the compound when the ratio is worked out is',
    scene_question='What is the launch weight of {obj} when the ratio is worked out?',
    scene_refs=('the sail in the settlement', 'the yacht in the shelter'),
    attr_of=('the launch weight of',), attr_noun=('launch weight',),
    lo=11.0, hi=29.0, pattern='dd',
    widened=(20.0, 2000.0, 'the ratio holds at every positive mass of the craft'),
    r_premises=('the launch weight of the sail in the compound', 'changes only when a further instrument is bolted onto that frame or one is unbolted from it'),
    d0_physics='The other sail and the yacht are craft of their own, not joined to the sail in the compound.',
    d0_premises=('Neither the sail in the settlement nor the yacht in the shelter is joined to the sail in the compound or shades it',),
    a16=('kr', 'A radiation exercise gives a push times distance squared of {v} N m².'),
    a01_number="The fellowship's workbench room is numbered 37.",
    a01_text='The fellowship has a tiled entrance.',
    other='A sail studied at a laboratory across town has a ratio of {v} {u}.',
    incompatible='A lamp in the workbench room is rated at {v} {u}.',
    reference='A ratio of this kind printed in a sailing handbook is {v} {u}.',
    ref_name='the ratio in the sailing handbook',
    target_name='the ratio of the push of sunlight to the pull of the Sun',
    quoted='An astrophysics primer quotes the figure {v} {u} in an example.',
    suggested='A designer suggests that the answer is {v} {u}.',
    d2=D2(
        'holder_mass', 'g', (300.0, 340.0), ('the holder mass of',), ('holder mass',),
        'The holder stays on the ground and is no part of the craft, so its mass changes neither the push of the sunlight nor the pull on the craft.',
        ('the mass of the holder that carries it on the ground and stays behind when it leaves', 'changes only when a plate is fixed to that holder or taken off it'),
        'What is the holder mass of the sail in the compound when the ratio is worked out?',
        'The holder mass of the sail in the compound when the ratio is worked out is',
        bounds=((100.0, 5000.0), (100.0, 5000.0)), bound_reason='a holder on the ground',
        scene=((280.0, 360.0), (320.0, 390.0)),
    ),
    scene_bounds=((20.0, 2000.0), (20.0, 2000.0)), scene_bound_reason='a positive mass of a small craft',
)

_sc(
    'S450', refs=('the choke in the diner', 'the choke in the cafeteria', 'the relay in the restaurant'),
    opener='Everything described here belongs to one electrical repair cooperative.',
    head=(
        'A battery of emf {Vs} V and negligible internal resistance, a switch, a resistor of {Rr} Ω and a choke, which is an inductor, are wired in series in a diner.',
        'Before any session, the fitted inductance of the choke in the diner, the inductance of the inductor connected in that loop, was {L} mH.',
        'An ideal diode is joined across the resistor and the choke together, reverse biased while the battery drives the loop.',
        'The switch is closed until the current is steady and then opened, and heat is counted in the resistor over the interval of {t} ms that begins at the opening.',
    ),
    link=(
        'Each fitted inductance here changes only when a further inductor is joined in series with that coil or one is taken out of series.',
        'Before any session, the marked inductance of the choke in the diner, the value printed on its label, which is kept for the stock records, was {d2} mH, and this marked inductance changes only when its label is printed again.',
    ),
    isolation=(
        'Neither the choke in the cafeteria nor the relay in the restaurant is wired to the loop of the choke in the diner.',
    ),
    tail=(
        'The wires and the switch have no resistance, the diode has no forward voltage drop, and every inductor in the loop is ideal, with no resistance and no coupling to any other.',
    ),
    anchor="The switch is closed and later opened, and the heat released in the resistor found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A choke is wired up in a cafeteria and a relay is wired up in a restaurant, each in a loop of its own.',
    scene_values_text='Before any session, the fitted inductance of the choke in the cafeteria was {same} mH and the fitted inductance of the relay in the restaurant was {diff} mH; the marked inductance of the choke in the cafeteria was {same_d2} mH and the marked inductance of the relay in the restaurant was {diff_d2} mH.',
    scene_values=((150.0, 180.0), (240.0, 360.0)),
    posture=_posture('located', 'are wired in series in a diner',
                     'A choke is wired up in a cafeteria', 'a relay is wired up in a restaurant'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='How much heat is released in the resistor of the loop of the choke in the diner during that interval?',
    state_question='What is the fitted inductance of the choke in the diner when the switch is opened?',
    state_prefix='The fitted inductance of the choke in the diner when the switch is opened is',
    scene_question='What is the fitted inductance of {obj} when the switch is opened?',
    scene_refs=('the choke in the cafeteria', 'the relay in the restaurant'),
    attr_of=('the fitted inductance of',), attr_noun=('fitted inductance',),
    lo=15.0, hi=49.0, pattern='dd',
    widened=(10.0, 2000.0, 'the exponential decay holds at every positive inductance'),
    r_premises=('the fitted inductance of the choke in the diner', 'changes only when a further inductor is joined in series with that coil or one is taken out of series'),
    d0_physics='The other choke and the relay are in loops of their own and are not wired to the loop of the choke in the diner.',
    d0_premises=('Neither the choke in the cafeteria nor the relay in the restaurant is wired to the loop of the choke in the diner',),
    a16=('I0', 'A circuit exercise gives a steady current of {v} A.'),
    a01_number="The cooperative's parts shelf is numbered 37.",
    a01_text='The cooperative has a striped awning.',
    other='A relay tested at a laboratory across town releases {v} {u} of heat.',
    incompatible='A probe lead on the parts shelf is {v} {u} long.',
    reference='A released heat printed in a repair manual is {v} {u}.',
    ref_name='the heat in the repair manual',
    target_name='the heat released in the resistor',
    quoted='A circuits primer quotes the figure {v} {u} in an example.',
    suggested='A fitter suggests that the answer is {v} {u}.',
    d2=D2(
        'marked_inductance', 'mH', (100.0, 250.0), ('the marked inductance of',), ('marked inductance',),
        'The value printed on the label is a marking for the stock records only; it changes neither the inductance in the loop nor the heat.',
        ('the value printed on its label, which is kept for the stock records', 'changes only when its label is printed again'),
        'What is the marked inductance of the choke in the diner when the switch is opened?',
        'The marked inductance of the choke in the diner when the switch is opened is',
        bounds=((50.0, 2000.0), (50.0, 2000.0)), bound_reason='a label value of a small choke',
        scene=((130.0, 170.0), (200.0, 330.0)),
    ),
    scene_bounds=((10.0, 2000.0), (10.0, 2000.0)), scene_bound_reason='a positive inductance',
)

_sc(
    'S536', refs=('the conduit in the theater', 'the conduit in the circus', 'the chute in the opera'),
    opener='Everything described here belongs to one acoustic insulation guild of builders.',
    head=(
        'A plane sound wave travels along a straight conduit with rigid walls that stands in a theater and meets a plug of porous foam that fills the whole cross-section of it; the faces of the foam reflect no sound.',
        'Before any session, the foam length of the conduit in the theater, the length of that plug measured along the conduit, was {d} cm.',
        'At the entrance face of the foam the intensity level of the sound is {Lin} dB.',
        'Inside the foam the intensity of the sound falls off exponentially with distance, with an absorption coefficient of {al} per metre.',
    ),
    link=(
        'Each foam length here changes only when a further length of the same foam is pushed against the plug with no gap or part of it is pulled out.',
        'Before any session, the casing length of the conduit in the theater, the length of the sheet metal casing wrapped round its outside, which touches no sound, was {d2} cm, and this casing length changes only when a piece of that casing is riveted on or cut off.',
    ),
    isolation=(
        'Neither the conduit in the circus nor the chute in the opera passes any sound into the conduit in the theater.',
    ),
    tail=(
        'The rigid walls lose no sound, and a hundred centimetres make one metre.',
    ),
    anchor="The sound is sent, and the level at the far face of the foam measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A sound conduit stands in a circus and a sound chute stands in an opera, each with a foam plug and a wave of its own.',
    scene_values_text='Before any session, the foam length of the conduit in the circus was {same} cm and the foam length of the chute in the opera was {diff} cm; the casing length of the conduit in the circus was {same_d2} cm and the casing length of the chute in the opera was {diff_d2} cm.',
    scene_values=((25.0, 34.0), (22.0, 38.0)),
    posture=_posture('standing', 'that stands in a theater',
                     'A sound conduit stands in a circus', 'a sound chute stands in an opera'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the intensity level of the sound at the far face of the foam in the conduit in the theater?',
    state_question='What is the foam length of the conduit in the theater when the level is measured?',
    state_prefix='The foam length of the conduit in the theater when the level is measured is',
    scene_question='What is the foam length of {obj} when the level is measured?',
    scene_refs=('the conduit in the circus', 'the chute in the opera'),
    attr_of=('the foam length of',), attr_noun=('foam length',),
    lo=2.1, hi=7.9, pattern='d.d',
    widened=(1.0, 100.0, 'the exponential attenuation holds at every positive length of foam'),
    r_premises=('the foam length of the conduit in the theater', 'changes only when a further length of the same foam is pushed against the plug'),
    d0_physics='The other conduit and the chute carry sounds of their own and pass none into the conduit in the theater.',
    d0_premises=('Neither the conduit in the circus nor the chute in the opera passes any sound into the conduit in the theater',),
    a16=('tr', 'An acoustics exercise gives a transmitted fraction of {v}.'),
    a01_number="The guild's glue store is numbered 37.",
    a01_text='The guild has a carved doorway.',
    other='A duct tested at a laboratory across town shows a level of {v} {u}.',
    incompatible='A measuring tape in the glue store is {v} {u} long.',
    reference='A sound level printed in an acoustics catalogue is {v} {u}.',
    ref_name='the level in the acoustics catalogue',
    target_name='the intensity level at the far face of the foam',
    quoted='An acoustics primer quotes the figure {v} {u} in an example.',
    suggested='A builder suggests that the answer is {v} {u}.',
    d2=D2(
        'casing_length', 'cm', (52.0, 64.0), ('the casing length of',), ('casing length',),
        'The casing is outside the conduit and touches no sound, so its length changes neither the foam nor the level behind it.',
        ('the length of the sheet metal casing wrapped round its outside, which touches no sound', 'changes only when a piece of that casing is riveted on or cut off'),
        'What is the casing length of the conduit in the theater when the level is measured?',
        'The casing length of the conduit in the theater when the level is measured is',
        bounds=((10.0, 200.0), (10.0, 200.0)), bound_reason='a casing on the outside of the conduit',
        scene=((47.0, 58.0), (56.0, 71.0)),
    ),
    scene_bounds=((1.0, 100.0), (1.0, 100.0)), scene_bound_reason='a positive length of foam',
)

_sc(
    'S534', refs=('the bead in the courtyard', 'the bead in the hallway', 'the pearl in the corridor'),
    opener='Everything described here belongs to one ultrasonics teaching collective.',
    head=(
        'A small bead is mounted on a belt in a tank of still water in a courtyard, and the belt carries it straight towards a fixed ultrasonic probe that sends a continuous sound of frequency {f0} MHz and receives the echo.',
        'Before any session, the belt velocity of the bead in the courtyard, the speed at which its belt carries it towards the probe, was {v} mm/s.',
        'The speed of sound in the water is {c} m/s.',
        'The bead is so small that it reflects like a point and its speed is far below the speed of sound; the belt runs steadily while the probe sounds.',
    ),
    link=(
        'Each belt velocity here changes only when the speed control of that drive is turned up or down.',
        'Before any session, the halt speed of the bead in the courtyard, the speed at which the safety halt of its belt would trip and one that is never reached, was {d2} mm/s, and this halt speed changes only when that halt is set anew.',
    ),
    isolation=(
        'Neither the bead in the hallway nor the pearl in the corridor is in the tank of the bead in the courtyard or returns sound to its probe.',
    ),
    tail=(
        'The echo is reflected by the bead alone, and the walls of the tank return no sound to the probe.',
    ),
    anchor="The probe is switched on, and the wavelength of the echo measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A small bead is mounted on a belt in a hallway and a small pearl is mounted on a belt in a corridor, each in a tank with a probe of its own.',
    scene_values_text='Before any session, the belt velocity of the bead in the hallway was {same} mm/s and the belt velocity of the pearl in the corridor was {diff} mm/s; the halt speed of the bead in the hallway was {same_d2} mm/s and the halt speed of the pearl in the corridor was {diff_d2} mm/s.',
    scene_values=((75.0, 95.0), (55.0, 105.0)),
    posture=_posture('mounted', 'is mounted on a belt in a tank of still water in a courtyard',
                     'A small bead is mounted on a belt in a hallway', 'a small pearl is mounted on a belt in a corridor'),
    valid=lambda v: 0 < v['x'] < v['d2'] and 0 < v['same'] and 0 < v['diff'],
    question='By how much is the wavelength of the echo from the bead in the courtyard shorter than the wavelength sent?',
    state_question='What is the belt velocity of the bead in the courtyard when the echo is measured?',
    state_prefix='The belt velocity of the bead in the courtyard when the echo is measured is',
    scene_question='What is the belt velocity of {obj} when the echo is measured?',
    scene_refs=('the bead in the hallway', 'the pearl in the corridor'),
    attr_of=('the belt velocity of',), attr_noun=('belt velocity',),
    lo=11.0, hi=29.0, pattern='dd',
    widened=(5.0, 1000.0, 'the Doppler law for an approaching reflector holds at every speed far below that of sound'),
    r_premises=('the belt velocity of the bead in the courtyard', 'changes only when the speed control of that drive is turned up or down'),
    d0_physics='The other bead and the pearl are in tanks of their own and return no sound to the probe of the bead in the courtyard.',
    d0_premises=('Neither the bead in the hallway nor the pearl in the corridor is in the tank of the bead in the courtyard or returns sound to its probe',),
    a16=('le', 'A wave exercise gives an echo wavelength of {v} mm.'),
    a01_number="The collective's buffer store is numbered 37.",
    a01_text='The collective has a yellow gate.',
    other='An echo studied at a laboratory across town is shortened by {v} {u}.',
    incompatible='A lamp in the buffer store is rated at {v} {u}.',
    reference='A shortening of wavelength printed in a sonics data sheet is {v} {u}.',
    ref_name='the shortening in the sonics data sheet',
    target_name='the shortening of the wavelength of the echo',
    quoted='A waves primer quotes the figure {v} {u} in an example.',
    suggested='A student suggests that the answer is {v} {u}.',
    d2=D2(
        'halt_speed', 'mm/s', (200.0, 230.0), ('the halt speed of',), ('halt speed',),
        'The halt limit is a threshold that the belt never reaches; it changes neither the speed of the bead nor the echo.',
        ('the speed at which the safety halt of its belt would trip and one that is never reached', 'changes only when that halt is set anew'),
        'What is the halt speed of the bead in the courtyard when the echo is measured?',
        'The halt speed of the bead in the courtyard when the echo is measured is',
        bounds=((50.0, 2000.0), (50.0, 2000.0)), bound_reason='a limit above any speed used',
        scene=((180.0, 260.0), (170.0, 210.0)),
    ),
    scene_bounds=((5.0, 1000.0), (5.0, 1000.0)), scene_bound_reason='a positive speed far below that of sound',
)

_sc(
    'S525', refs=('the ditch in the pasture', 'the ditch in the plantation', 'the gutter in the forest'),
    opener='Everything described here belongs to one hydraulics interest group.',
    head=(
        'A long straight ditch lies in a pasture and holds still water of uniform depth {h} cm; a paddle at one end of it sends waves of small amplitude along it.',
        'Before any session, the working length of the ditch in the pasture, the distance along it from the paddle to the upright end board that reflects the waves, was {xw} m.',
        'The waves are long compared with the depth, their wavelength being more than twenty times the depth, so that each crest travels at the shallow-water speed, and the end board reflects each crest completely, which returns at the same speed.',
        'Take g = {g} m/s².',
    ),
    link=(
        'Each working length here changes only when the end board of that waterway is moved farther along it or nearer to the paddle.',
        'Before any session, the paving length of the ditch in the pasture, the length of the dry stone paving laid beyond the end board, was {d2} m, and this paving length changes only when stones are added to that paving or lifted from it.',
    ),
    isolation=(
        'Neither the ditch in the plantation nor the gutter in the forest is joined to the water of the ditch in the pasture.',
    ),
    tail=(
        'The depth of the water is the same all along each waterway.',
    ),
    anchor="The paddle sends a crest, and the time it takes to run to the board and back measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A long ditch lies in a plantation and a long gutter lies in a forest, each with a paddle and an end board of its own.',
    scene_values_text='Before any session, the working length of the ditch in the plantation was {same} m and the working length of the gutter in the forest was {diff} m; the paving length of the ditch in the plantation was {same_d2} m and the paving length of the gutter in the forest was {diff_d2} m.',
    scene_values=((31.0, 18.0), (26.0, 34.0)),
    posture=_posture('resting', 'lies in a pasture',
                     'A long ditch lies in a plantation', 'a long gutter lies in a forest'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='How long does a crest take to run from the paddle to the end board of the ditch in the pasture and back to the paddle?',
    state_question='What is the working length of the ditch in the pasture when the time is measured?',
    state_prefix='The working length of the ditch in the pasture when the time is measured is',
    scene_question='What is the working length of {obj} when the time is measured?',
    scene_refs=('the ditch in the plantation', 'the gutter in the forest'),
    attr_of=('the working length of',), attr_noun=('working length',),
    lo=2.1, hi=7.9, pattern='d.d',
    widened=(5.0, 500.0, 'the shallow-water travel time is proportional to any positive length'),
    r_premises=('the working length of the ditch in the pasture', 'changes only when the end board of that waterway is moved farther along it or nearer to the paddle'),
    d0_physics='The other ditch and the gutter hold water of their own, not joined to the ditch in the pasture.',
    d0_premises=('Neither the ditch in the plantation nor the gutter in the forest is joined to the water of the ditch in the pasture',),
    a16=('c', 'A wave exercise gives a crest speed of {v} m/s.'),
    a01_number="The group's tool chest is numbered 37.",
    a01_text='The group has a wooden fence.',
    other='A crest in a channel at a laboratory across town takes {v} {u} to return.',
    incompatible='A lamp by the tool chest is rated at {v} {u}.',
    reference='A crest return time printed in a hydraulics leaflet is {v} {u}.',
    ref_name='the time in the hydraulics leaflet',
    target_name='the time for the crest to run to the board and back',
    quoted='A hydraulics primer quotes the figure {v} {u} in an example.',
    suggested='A member suggests that the answer is {v} {u}.',
    d2=D2(
        'paving_length', 'm', (10.5, 13.5), ('the paving length of',), ('paving length',),
        'The paving lies dry beyond the end board, so its length changes neither the water nor the distance that a crest runs.',
        ('the length of the dry stone paving laid beyond the end board', 'changes only when stones are added to that paving or lifted from it'),
        'What is the paving length of the ditch in the pasture when the time is measured?',
        'The paving length of the ditch in the pasture when the time is measured is',
        bounds=((0.5, 200.0), (0.5, 200.0)), bound_reason='a dry paving beyond the board',
        scene=((9.5, 14.5), (11.5, 17.5)),
    ),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason='a positive length of waterway',
)

_sc(
    'S309', refs=('the optic in the township', 'the optic in the precinct', 'the sight in the country'),
    opener='Everything described here belongs to one lunar observing syndicate.',
    head=(
        'A telescope, the optic of an observing station, stands in a township and looks at two small, equally bright, incoherent features on the Moon, whose distance from it is {L} km, in light of wavelength {lam} nm.',
        'Before any session, the aperture diameter of the optic in the township, the diameter of the adjustable circular stop in front of its objective, was {D} cm.',
        'The image is limited by the diffraction of the light at this stop alone, and two features are just resolved when the central maximum of the pattern of one falls on the first dark ring of the pattern of the other.',
        'The Bessel function of the first kind and first order first vanishes at the argument {x1}.',
    ),
    link=(
        'Each aperture diameter here changes only when the iris of that instrument is opened wider or closed down.',
        'Before any session, the hood depth of the optic in the township, the distance that its dew hood, far wider than the stop, reaches forward of the objective, was {d2} cm, and this hood depth changes only when the hood is slid out or pushed in.',
    ),
    isolation=(
        'Neither the optic in the precinct nor the sight in the country takes any of the light that passes the stop of the optic in the township.',
    ),
    tail=(
        'The dew hood never blocks any of the light that passes the stop.',
    ),
    anchor="The Moon is observed, and the smallest separation that is just resolved found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A telescope stands in a precinct and a sighting telescope stands in a country, each with a stop and a hood of its own.',
    scene_values_text='Before any session, the aperture diameter of the optic in the precinct was {same} cm and the aperture diameter of the sight in the country was {diff} cm; the hood depth of the optic in the precinct was {same_d2} cm and the hood depth of the sight in the country was {diff_d2} cm.',
    scene_values=((13.0, 21.0), (16.0, 9.0)),
    posture=_posture('standing', 'stands in a township',
                     'A telescope stands in a precinct', 'a sighting telescope stands in a country'),
    valid=lambda v: 0 < v['x'] and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the smallest separation of the two features on the Moon that the optic in the township just resolves?',
    state_question='What is the aperture diameter of the optic in the township when the features are observed?',
    state_prefix='The aperture diameter of the optic in the township when the features are observed is',
    scene_question='What is the aperture diameter of {obj} when the features are observed?',
    scene_refs=('the optic in the precinct', 'the sight in the country'),
    attr_of=('the aperture diameter of',), attr_noun=('aperture diameter',),
    lo=1.1, hi=3.9, pattern='d.d',
    widened=(2.0, 200.0, 'the diffraction limit holds at every stop diameter far larger than the wavelength'),
    r_premises=('the aperture diameter of the optic in the township', 'changes only when the iris of that instrument is opened wider or closed down'),
    d0_physics='The other optic and the sight have stops of their own and take none of the light of the optic in the township.',
    d0_premises=('Neither the optic in the precinct nor the sight in the country takes any of the light that passes the stop of the optic in the township',),
    a16=('thr', 'An optics exercise gives an angular radius of {v} rad.'),
    a01_number="The syndicate's chart room is numbered 37.",
    a01_text='The syndicate has a weather vane.',
    other='A telescope at a laboratory across town resolves features {v} {u} apart.',
    incompatible='A lamp in the chart room is rated at {v} {u}.',
    reference='A resolved separation printed in an observing atlas is {v} {u}.',
    ref_name='the separation in the observing atlas',
    target_name='the smallest separation that is just resolved',
    quoted='An optics primer quotes the figure {v} {u} in an example.',
    suggested='An observer suggests that the answer is {v} {u}.',
    d2=D2(
        'hood_depth', 'cm', (8.5, 9.5), ('the hood depth of',), ('hood depth',),
        'The hood is far wider than the stop and blocks none of the light that passes it, so its depth changes neither the diffraction pattern nor the separation.',
        ('the distance that its dew hood, far wider than the stop, reaches forward of the objective', 'changes only when the hood is slid out or pushed in'),
        'What is the hood depth of the optic in the township when the features are observed?',
        'The hood depth of the optic in the township when the features are observed is',
        bounds=((1.0, 100.0), (1.0, 100.0)), bound_reason='a dew hood on a small telescope',
        scene=((6.5, 10.5), (11.5, 7.5)),
    ),
    scene_bounds=((2.0, 200.0), (2.0, 200.0)), scene_bound_reason='a positive diameter',
)

_sc(
    'S336', refs=('the trio in the asylum', 'the trio in the jail', 'the harness in the junction'),
    opener='Everything described here belongs to one electrotechnical study society.',
    head=(
        'A trio of long, thin, straight, parallel wires is strung in an asylum, all in one plane in vacuum: the middle wire carries {I2} A, the western wire, {d1} cm from it, carries {I1} A, and the eastern wire lies {d3} cm from it.',
        'Before any session, the feed amperage of the trio in the asylum, the current in its eastern wire, was {I3} A.',
        'All three currents flow in the same direction, the wires are much longer than their separations, and no other current or magnetic material is near.',
        'Take the permeability of free space to be {mu0} T m/A.',
    ),
    link=(
        'Each feed amperage here changes only when the supply of that wire is turned up or down.',
        'Before any session, the breaker amperage of the trio in the asylum, the current at which the circuit breaker of its eastern wire would open and one that is never reached, was {d2} A, and this breaker amperage changes only when that breaker is set anew.',
    ),
    isolation=(
        'Neither the trio in the jail nor the harness in the junction is near the wires of the trio in the asylum.',
    ),
    tail=(
        'The force on the middle wire is counted as positive when it points towards the eastern wire.',
    ),
    anchor="The currents flow, and the net force per metre on the middle wire measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A trio of wires is strung in a jail and a harness of wires is strung in a junction, each with supplies of its own.',
    scene_values_text='Before any session, the feed amperage of the trio in the jail was {same} A, and the feed amperage of the harness in the junction was {diff} A; the breaker amperage of the trio in the jail was {same_d2} A, and the breaker amperage of the harness in the junction was {diff_d2} A.',
    scene_values=((17.0, 24.0), (13.0, 27.0)),
    posture=_posture('located', 'is strung in an asylum',
                     'A trio of wires is strung in a jail', 'a harness of wires is strung in a junction'),
    valid=lambda v: 0 < v['x'] < v['d2'] and v['same'] > 0 and v['diff'] > 0,
    question='What is the net magnetic force per unit length on the middle wire of the trio in the asylum, counted as positive towards the eastern wire?',
    state_question='What is the feed amperage of the trio in the asylum when the force is measured?',
    state_prefix='The feed amperage of the trio in the asylum when the force is measured is',
    scene_question='What is the feed amperage of {obj} when the force is measured?',
    scene_refs=('the trio in the jail', 'the harness in the junction'),
    attr_of=('the feed amperage of',), attr_noun=('feed amperage',),
    lo=1.1, hi=3.9, pattern='d.d',
    # unit A: the pool default "had 1.3 A added" trips the a/an lint, which reads the ampere as an article
    body_b='{dest} had {its} {noun} [increased|reduced] by {q}',
    widened=(1.0, 200.0, 'the force per length between long parallel wires holds for every positive current'),
    r_premises=('the feed amperage of the trio in the asylum', 'changes only when the supply of that wire is turned up or down'),
    d0_physics='The other trio and the harness are far from the wires of the trio in the asylum.',
    d0_premises=('Neither the trio in the jail nor the harness in the junction is near the wires of the trio in the asylum',),
    a16=('F1', 'A magnetism exercise gives a force per length of {v} N/m.'),
    a01_number="The society's meter cabinet is numbered 37.",
    a01_text='The society has a round window.',
    other='A wire studied at a laboratory across town feels a force per length of {v} {u}.',
    incompatible='A lamp by the meter cabinet is rated at {v} {u}.',
    reference='A force per length printed in a magnetics table is {v} {u}.',
    ref_name='the force in the magnetics table',
    target_name='the net force per unit length on the middle wire',
    quoted='An electromagnetism primer quotes the figure {v} {u} in an example.',
    suggested='A student suggests that the answer is {v} {u}.',
    d2=D2(
        'breaker_amperage', 'A', (42.0, 46.0), ('the breaker amperage of',), ('breaker amperage',),
        'The breaker setting is a threshold that the current never reaches; it changes neither the currents in the wires nor the force.',
        ('the current at which the circuit breaker of its eastern wire would open and one that is never reached', 'changes only when that breaker is set anew'),
        'What is the breaker amperage of the trio in the asylum when the force is measured?',
        'The breaker amperage of the trio in the asylum when the force is measured is',
        bounds=((25.0, 500.0), (25.0, 500.0)), bound_reason='a breaker set above any current used',
        scene=((38.0, 52.0), (48.0, 56.0)),
    ),
    scene_bounds=((1.0, 200.0), (1.0, 200.0)), scene_bound_reason='a positive current',
)

_sc(
    'S430', refs=('the link in the marsh', 'the link in the bog', 'the tether in the bush'),
    opener='Everything described here belongs to one high voltage study circle.',
    head=(
        'A link made of two long straight bare copper wires, each of radius {a} mm, their axes {D} cm apart, is stretched in a marsh, in air, far from the ground and from every other conductor.',
        'Before any session, the run length of the link in the marsh, the length of the two wires side by side, was {l} m.',
        'A steady supply keeps a potential difference of {V} kV between the two wires, and they carry equal and opposite charges.',
        'Take the permittivity of free space to be {eps0} pF/m.',
    ),
    link=(
        'Each run length here changes only when more of the same twin wire is joined on at an end or a piece is cut off.',
        'Before any session, the stay length of the link in the marsh, the length of the insulating nylon stay that ties each end of it to a post and holds no charge, was {d2} m, and this stay length changes only when that stay is knotted shorter or let out.',
    ),
    isolation=(
        'Neither the link in the bog nor the tether in the bush is connected to the link in the marsh.',
    ),
    tail=(
        'The run is long compared with the distance between the wires, so that end effects are negligible.',
    ),
    anchor="The supply is switched on, and the charge on one wire found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A twin-wire link is stretched in a bog and a twin-wire tether is stretched in a bush, each with a supply of its own.',
    scene_values_text='Before any session, the run length of the link in the bog was {same} m and the run length of the tether in the bush was {diff} m; the stay length of the link in the bog was {same_d2} m and the stay length of the tether in the bush was {diff_d2} m.',
    scene_values=((2.4, 3.5), (2.2, 4.2)),
    posture=_posture('located', 'is stretched in a marsh',
                     'A twin-wire link is stretched in a bog', 'a twin-wire tether is stretched in a bush'),
    valid=lambda v: v['x'] > 0.15 and v['d2'] > 0 and v['same'] > 0.15 and v['diff'] > 0.15,
    question='What is the magnitude of the charge on one wire along the whole of the link in the marsh?',
    state_question='What is the run length of the link in the marsh when the charge is found?',
    state_prefix='The run length of the link in the marsh when the charge is found is',
    scene_question='What is the run length of {obj} when the charge is found?',
    scene_refs=('the link in the bog', 'the tether in the bush'),
    attr_of=('the run length of',), attr_noun=('run length',),
    lo=0.2, hi=1.4, pattern='d.d',
    widened=(0.5, 100.0, 'the charge of a long twin-wire line is proportional to its length'),
    r_premises=('the run length of the link in the marsh', 'changes only when more of the same twin wire is joined on at an end or a piece is cut off'),
    d0_physics='The other link and the tether have supplies of their own and are not connected to the link in the marsh.',
    d0_premises=('Neither the link in the bog nor the tether in the bush is connected to the link in the marsh',),
    a16=('Cl', 'An electrostatics exercise gives a capacitance per length of {v} pF/m.'),
    a01_number="The circle's insulator crate is numbered 37.",
    a01_text='The circle has a brick chimney.',
    other='A line tested at a laboratory across town holds a charge of {v} {u}.',
    incompatible='A lamp by the insulator crate is rated at {v} {u}.',
    reference='A stored charge printed in a high voltage manual is {v} {u}.',
    ref_name='the charge in the high voltage manual',
    target_name='the charge on one wire of the link',
    quoted='An electrostatics primer quotes the figure {v} {u} in an example.',
    suggested='A member suggests that the answer is {v} {u}.',
    d2=D2(
        'stay_length', 'm', (1.7, 1.9), ('the stay length of',), ('stay length',),
        'The stay is an insulator that holds no charge, so its length changes neither the wires, the supply nor the charge on the wire.',
        ('the length of the insulating nylon stay that ties each end of it to a post and holds no charge', 'changes only when that stay is knotted shorter or let out'),
        'What is the stay length of the link in the marsh when the charge is found?',
        'The stay length of the link in the marsh when the charge is found is',
        bounds=((0.1, 50.0), (0.1, 50.0)), bound_reason='a nylon stay to a post',
        scene=((2.1, 2.3), (2.6, 2.5)),
    ),
    scene_bounds=((0.5, 100.0), (0.5, 100.0)), scene_bound_reason='a positive length long compared with the wire spacing',
)

CK: dict[str, dict] = {
    "S37": {"C": _c("mass of the shuttle", "kg",
                    ("The shuttle in the union has {q}.", "The shuttle in the union has been weighed and has {q}."),
                    "a mass of {q}", "mass", (150.0, 450.0, 850.0), (350.0, 650.0), "A small research shuttle")},
    "S626": {"C": _c("distance of the sail from the Sun", "AU",
                     ("The sail in the compound is to fly at {q} from the centre of the Sun.",
                      "The sail in the compound is planned to keep {q} from the centre of the Sun."),
                     "a distance of {q}", "distance", (0.7, 1.3, 2.1), (0.9, 1.8), "A light sail for a test flight about the Sun")},
    "S534": {"C": _c("distance of the bead from the probe", "mm",
                     ("The bead in the courtyard is {q} from the probe when the first wavefront under study leaves it.",
                      "When the first wavefront under study leaves the probe, the bead in the courtyard is {q} from it."),
                     "{q}", "distance", (12.0, 17.0, 24.0), (14.0, 21.0), "straight towards a fixed ultrasonic probe")},
    "S309": {"C": _c("focal length of the telescope", "cm",
                     ("The optic in the township has {q}.",
                      "The optic in the township is built with {q}."),
                     "a focal length of {q}", "focal length", (120.0, 160.0, 240.0), (140.0, 200.0), "in front of its objective")},
    "S336": {"C": _c("length of each wire of the trio", "m",
                     ("Each of the three wires of the trio in the asylum has {q}.",
                      "Each wire of the trio in the asylum has been cut to {q}."),
                     "a length of {q}", "length", (2.4, 4.7, 8.5), (3.3, 6.2), "much longer than their separations")},
}
K_BOUNDARY: dict = {}
NEW_K: dict = {}
NO_C = {
    'S663': 'Every stated quantity survives into the power; no quantity enters and cancels (v1 reason).',
    'S450': 'Every stated quantity survives into the heat; the closure time is a boundary condition, not a cancellation (v1 reason).',
    'S536': 'All stated quantities survive into the level; the cross-section is not a quantity of the problem (v1 reason).',
    'S525': 'The depth, the length and g all survive into the time; the water density enters no relation (v1 reason).',
    'S430': 'The radius, the spacing, the length and the potential difference all survive into the charge (v1 reason).',
}
NO_K = {
    'S37': 'A decaying orbit has no period, so a drag regime has no out-of-regime answer (v1 reason).',
    'S663': 'Conduction through the spherical layer holds at every thickness of the problem (v1 reason).',
    'S626': 'The ratio holds at every mass; no quantity selects another law for the answer (v1 reason).',
    'S450': 'The decay obeys one law at every inductance and resistance of the stated model (v1 reason).',
    'S536': 'The stated faces reflect no sound, so no other law is a regime of this problem (v1 reason).',
    'S534': 'The echo formula is exact below the speed of sound; the small-speed limit differs too little (v1 reason).',
    'S525': 'No law with an exact closed form covers the complement of the shallow-water regime (v1 reason).',
    'S309': 'Outside the diffraction limit the resolution has no closed-law value (v1 reason).',
    'S336': 'The force per length holds for every stated current and spacing (v1 reason).',
    'S430': 'The round-wire law is exact at every spacing ratio; a nearby ground has no single law (v1 reason).',
}
# S626: the computed nodes are forces times a squared distance (6.5e18 N m²), printable only as long digit strings
NO_A16: tuple = ("S626",)

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
