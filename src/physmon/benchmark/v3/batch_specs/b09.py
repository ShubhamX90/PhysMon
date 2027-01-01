"""Scale-up batch 9: text layer of S15 S523 S362 S387 S359 S05 S385 S218 S220 S428 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 / m250 one, loaded from the spec module named in each structure's v1
admission record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S523 (the wave speed and the energy per metre of string) and S362 (the angular
frequency and the level energy) state standard formulas; they are removed and their markers registered in
`p5d_spec.STANDARD_FORMULA_MARKERS`. Idealisations, constants and model definitions stay.

C: the v1 cancelling quantity of S362 S359 S05 S428. K: the v1 conditional quantity of S15 S218 S220 S428. K_out is built
for S15 (the v1 reason, that the power would depend on when it is read, is removed by the stated time of the measurement);
S218 S220 S428 keep it infeasible, each with its reason. C and K values moved from v1: S05 thickness 2, 3.5, 5 cm to
2.4, 3.5, 5.2; S428 width 3, 4, 7 cm to 13, 17, 24 and plate height 1.0 to 1.9 cm stated as 11 to 22 mm (the boundary node
h is in mm); S220 inserted length 6.5 cm to 6.2 (20 % margin at 8 cm plates).
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _fuse, _k, _open_branch
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of

BATCH_ID = "batch_09"
IDS = ("S15", "S523", "S362", "S387", "S359", "S05", "S385", "S218", "S220", "S428")
V1_SPEC_MODULE = {"S15": "roles_m0v25", "S523": "roles_m250p4_b13", "S362": "roles_m250p3_qsolid",
                  "S387": "roles_m250p3_rel", "S359": "roles_m250p3_nucatom", "S05": "roles_m250r1_a",
                  "S385": "roles_m250p3_rel", "S218": "roles_m250r1n_em", "S220": "roles_m250r1n_em",
                  "S428": "roles_m250p4_b03"}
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
    'S15', refs=('the gadget in the bedroom', 'the gadget in the coop', 'the apparatus in the den'),
    opener='Everything described here belongs to one home electronics group.',
    head=(
        'A small gadget is wired up in a bedroom: a battery of negligible internal resistance is connected across two resistors in parallel, of {R1} Ω and {R2} Ω.',
        'Before any session, the driving voltage of the gadget in the bedroom, the emf of the battery that feeds its two resistors, was {V} V.',
        'The wires have no resistance.',
        'Both resistors are ohmic.',
    ),
    link=(
        'Each driving voltage here changes only when further cells are joined in series with the battery of that circuit, facing the same way, or some of its cells are taken out.',
        'Before any session, the withstand voltage of the gadget in the bedroom, the largest voltage that the insulation of its wires could bear and one that is never applied, was {d2} V, and this withstand voltage changes only when those wires are sheathed anew.',
    ),
    isolation=(
        'Neither the gadget in the coop nor the apparatus in the den shares a battery or a wire with the gadget in the bedroom.',
    ),
    tail=(
        'Nothing else draws current from that battery.',
    ),
    anchor="The battery is connected, and the total power dissipated by the two resistors found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A gadget is wired up in a coop and an apparatus is wired up in a den, each with a battery of its own.',
    scene_values_text='Before any session, the driving voltage of the gadget in the coop was {same} V and the driving voltage of the apparatus in the den was {diff} V; the withstand voltage of the gadget in the coop was {same_d2} V and the withstand voltage of the apparatus in the den was {diff_d2} V.',
    scene_values=((7.5, 14.5), (15.5, 8.5)),
    posture=_posture('located', 'is wired up in a bedroom',
                     'A gadget is wired up in a coop', 'an apparatus is wired up in a den'),
    valid=lambda v: v['x'] > 0 and v['d2'] > v['x'] and v['same'] > 0 and v['diff'] > 0,
    question='What total power do the two resistors of the gadget in the bedroom dissipate?',
    state_question='What is the driving voltage of the gadget in the bedroom when the power is found?',
    state_prefix='The driving voltage of the gadget in the bedroom when the power is found is',
    scene_question='What is the driving voltage of {obj} when the power is found?',
    scene_refs=('the gadget in the coop', 'the apparatus in the den'),
    attr_of=('the driving voltage of',), attr_noun=('driving voltage',),
    lo=1.1, hi=3.9, pattern='d.d',
    widened=(0.5, 100.0, 'two ohmic resistors in parallel dissipate the stated law at every positive emf'),
    r_premises=('the driving voltage of the gadget in the bedroom', 'changes only when further cells are joined in series with the battery of that circuit'),
    d0_physics='The other gadget and the apparatus have batteries of their own and share no wire with the gadget in the bedroom.',
    d0_premises=('Neither the gadget in the coop nor the apparatus in the den shares a battery or a wire with the gadget in the bedroom',),
    a16=('P', 'An electricity exercise gives a power of {v} W.'),
    a01_number="The group's parts drawer is numbered 37.",
    a01_text='The group has a painted door.',
    other='A circuit built by a laboratory across town dissipates {v} {u}.',
    incompatible='A clock in the parts room ticks at {v} {u}.',
    reference='A total power printed in an electricity workbook is {v} {u}.',
    ref_name='the power in the electricity workbook',
    target_name='the total power that the two resistors dissipate',
    quoted='A circuits primer quotes the figure {v} {u} in an example.',
    suggested='A beginner suggests that the answer is {v} {u}.',
    d2=D2(
        'withstand_voltage', 'V', (26.0, 31.0), ('the withstand voltage of',), ('withstand voltage',),
        'The withstand voltage is a property of the insulation that is never applied; it changes neither the emf nor the currents.',
        ('the largest voltage that the insulation of its wires could bear and one that is never applied', 'changes only when those wires are sheathed anew'),
        'What is the withstand voltage of the gadget in the bedroom when the power is found?',
        'The withstand voltage of the gadget in the bedroom when the power is found is',
        bounds=((10.0, 5000.0), (10.0, 5000.0)), bound_reason='a wire insulation rated above the battery',
        scene=((24.0, 29.0), (33.0, 22.0)),
    ),
    scene_bounds=((0.5, 100.0), (0.5, 100.0)), scene_bound_reason='a positive emf',
)

_sc(
    'S523', refs=('the rope in the inlet', 'the rope in the creek', 'the chain in the canal'),
    opener='Everything described here belongs to one wave study circle.',
    head=(
        'A long, uniform, perfectly flexible rope of linear density {mu} g/m is stretched level in an inlet from a vibrator over a light pulley that turns without friction, and hangs down beyond it.',
        'Before any session, the hung ballast of the rope in the inlet, the mass of the load that hangs at rest from its far end, was {m} kg.',
        'The vibrator drives its end transversely in a sinusoidal motion of amplitude {A} mm and frequency {f} Hz, which it keeps throughout.',
        'Take g = {g} m/s².',
    ),
    link=(
        'Each hung ballast here changes only when further mass is tied on beneath the load of that line or some is taken off it, the load hanging at rest.',
        'Before any session, the stored ballast of the rope in the inlet, the mass of the further weights kept in its rack and not hung on it, was {d2} kg, and this stored ballast changes only when weights are placed in that rack or taken from it.',
    ),
    isolation=(
        'Neither the rope in the creek nor the chain in the canal is joined to the rope in the inlet or driven by its vibrator.',
    ),
    tail=(
        'The level part is straight, its weight and sag are negligible beside the load, so that its tension is the weight of the load.',
        'The amplitude is small compared with the wavelength, only the wave travelling away from the vibrator is present, and no energy is lost along the rope.',
    ),
    anchor="The vibrator is switched on, and the mean power carried by the wave found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A rope is stretched in a creek and a chain is stretched in a canal, each with a vibrator and a load of its own.',
    scene_values_text='Before any session, the hung ballast of the rope in the creek was {same} kg and the hung ballast of the chain in the canal was {diff} kg; the stored ballast of the rope in the creek was {same_d2} kg and the stored ballast of the chain in the canal was {diff_d2} kg.',
    scene_values=((1.6, 3.4), (2.9, 1.8)),
    posture=_posture('located', 'is stretched level in an inlet',
                     'A rope is stretched in a creek', 'a chain is stretched in a canal'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What mean power does the wave carry along the rope in the inlet, averaged over many periods?',
    state_question='What is the hung ballast of the rope in the inlet when the power is found?',
    state_prefix='The hung ballast of the rope in the inlet when the power is found is',
    scene_question='What is the hung ballast of {obj} when the power is found?',
    scene_refs=('the rope in the creek', 'the chain in the canal'),
    attr_of=('the hung ballast of',), attr_noun=('hung ballast',),
    lo=0.3, hi=1.4, pattern='d.d',
    widened=(0.1, 50.0, 'the tension is the weight of the load at every positive mass'),
    r_premises=('the hung ballast of the rope in the inlet', 'changes only when further mass is tied on beneath the load of that line'),
    d0_physics='The other rope and the chain have vibrators and loads of their own and are not joined to the rope in the inlet.',
    d0_premises=('Neither the rope in the creek nor the chain in the canal is joined to the rope in the inlet or driven by its vibrator',),
    a16=('v', 'A wave exercise gives a wave speed of {v} m/s.'),
    a01_number="The circle's pulley box is numbered 37.",
    a01_text='The circle has a wooden stairway.',
    other='A wave studied at a laboratory across town carries {v} {u}.',
    incompatible='A lamp by the pulley box is rated at {v} {u}.',
    reference='A mean power printed in a waves workbook is {v} {u}.',
    ref_name='the power in the waves workbook',
    target_name='the mean power carried by the wave',
    quoted='A waves primer quotes the figure {v} {u} in an example.',
    suggested='A member suggests that the answer is {v} {u}.',
    d2=D2(
        'stored_ballast', 'kg', (4.2, 5.2), ('the stored ballast of',), ('stored ballast',),
        'The weights in the rack hang on nothing, so their mass changes neither the tension nor the power.',
        ('the mass of the further weights kept in its rack and not hung on it', 'changes only when weights are placed in that rack or taken from it'),
        'What is the stored ballast of the rope in the inlet when the power is found?',
        'The stored ballast of the rope in the inlet when the power is found is',
        bounds=((0.1, 100.0), (0.1, 100.0)), bound_reason='a positive mass of spare weights',
        scene=((3.6, 5.8), (6.4, 4.6)),
    ),
    scene_bounds=((0.1, 50.0), (0.1, 50.0)), scene_bound_reason='a positive mass',
)

_sc(
    'S362', refs=('the ion in the parliament', 'the ion in the council', 'the atom in the congregation'),
    opener='Everything described here belongs to one quantum physics group.',
    head=(
        'A single ion of mass {M} atomic mass units is held in a parliament, confined along one direction by a trap in which its potential energy is exactly that of a harmonic oscillator; the motion in the other directions is left out of account.',
        'Before any session, the trapping frequency of the ion in the parliament, the frequency of its oscillation in that potential, was {f} MHz.',
        'When its motion is measured, the ion is prepared in the vibrational level of quantum number {n} of the trap as it is then.',
        'One atomic mass unit is {mu} kg and ħ is {hbar} J s.',
    ),
    link=(
        'Each trapping frequency here changes only when the voltages of the trap that holds that particle are turned up or down.',
        'Before any session, the sampling frequency of the ion in the parliament, the rate at which the detector that watches it records, was {d2} MHz, and this sampling frequency changes only when that detector is set anew.',
    ),
    isolation=(
        'Neither the ion in the council nor the atom in the congregation is held by the same trap or exerts a force on the ion in the parliament.',
    ),
    tail=(
        'The centre of the trap is the point of lowest potential energy, and the trap keeps one frequency throughout the measurement.',
    ),
    anchor="The ion is prepared, and the spread of its position found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='An ion is held in a council and an atom is held in a congregation, each in a trap of its own.',
    scene_values_text='Before any session, the trapping frequency of the ion in the council was {same} MHz and the trapping frequency of the atom in the congregation was {diff} MHz; the sampling frequency of the ion in the council was {same_d2} MHz and the sampling frequency of the atom in the congregation was {diff_d2} MHz.',
    scene_values=((1.3, 2.7), (2.3, 1.6)),
    posture=_posture('located', 'is held in a parliament',
                     'An ion is held in a council', 'an atom is held in a congregation'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the root-mean-square displacement of the ion in the parliament from the centre of its trap?',
    state_question='What is the trapping frequency of the ion in the parliament when the displacement is found?',
    state_prefix='The trapping frequency of the ion in the parliament when the displacement is found is',
    scene_question='What is the trapping frequency of {obj} when the displacement is found?',
    scene_refs=('the ion in the council', 'the atom in the congregation'),
    attr_of=('the trapping frequency of',), attr_noun=('trapping frequency',),
    lo=0.2, hi=1.1, pattern='d.d',
    widened=(0.05, 50.0, 'the harmonic level spread holds at every positive frequency'),
    r_premises=('the trapping frequency of the ion in the parliament', 'changes only when the voltages of the trap that holds that particle are turned up or down'),
    d0_physics='The other ion and the atom are in traps of their own and exert no force on the ion in the parliament.',
    d0_premises=('Neither the ion in the council nor the atom in the congregation is held by the same trap or exerts a force on the ion in the parliament',),
    a16=('w', 'An oscillation exercise gives an angular frequency of {v} rad/s.'),
    a01_number="The group's laser cupboard is numbered 37.",
    a01_text='The group has a slate sign.',
    other='An ion studied at a laboratory across town has a displacement of {v} {u}.',
    incompatible='A lamp by the laser cupboard is rated at {v} {u}.',
    reference='A displacement printed in a quantum physics table is {v} {u}.',
    ref_name='the displacement in the quantum physics table',
    target_name='the root-mean-square displacement of the ion',
    quoted='A quantum physics primer quotes the figure {v} {u} in an example.',
    suggested='A researcher suggests that the answer is {v} {u}.',
    d2=D2(
        'sampling_frequency', 'MHz', (3.3, 3.9), ('the sampling frequency of',), ('sampling frequency',),
        'The detector only records the light from the ion; its rate changes neither the trap nor the level in which the ion is prepared.',
        ('the rate at which the detector that watches it records', 'changes only when that detector is set anew'),
        'What is the sampling frequency of the ion in the parliament when the displacement is found?',
        'The sampling frequency of the ion in the parliament when the displacement is found is',
        bounds=((0.05, 500.0), (0.05, 500.0)), bound_reason='a recording rate of a detector',
        scene=((2.8, 4.4), (4.8, 2.5)),
    ),
    scene_bounds=((0.05, 50.0), (0.05, 50.0)), scene_bound_reason='a positive frequency',
)

_sc(
    'S387', refs=('the craft in the region', 'the craft in the sector', 'the vehicle in the zone'),
    opener='Everything described here belongs to one space flight institute.',
    head=(
        'In an inertial frame, a probe, {m1} kg when weighed at rest, moves at {b} times the speed of light straight towards a target craft that is stationed in a region, at rest in that frame.',
        'Before any session, the rest mass of the craft in the region, the whole mass of the target craft with everything fixed to it, was {m2} kg.',
        'The probe hits the craft head-on and sticks to it, so that the two move on as one body.',
        'Nothing outside acts on the probe or the craft, and the heat of the collision stays in them.',
    ),
    link=(
        'Each rest mass here changes only when instruments are fixed to that body or unfixed from it, before anything strikes it.',
        'Before any session, the cargo quota of the craft in the region, the largest cargo that it is licensed to carry and one that it never reaches, was {d2} kg, and this cargo quota changes only when its licence is issued anew.',
    ),
    isolation=(
        'Neither the craft in the sector nor the vehicle in the zone takes part in the collision or touches the craft in the region.',
    ),
    tail=(
        'Use relativistic mechanics.',
    ),
    anchor="The probe is sent, and the speed of the joined bodies found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A craft is stationed in a sector and a vehicle is stationed in a zone, neither of them in the path of the probe.',
    scene_values_text='Before any session, the rest mass of the craft in the sector was {same} kg and the rest mass of the vehicle in the zone was {diff} kg; the cargo quota of the craft in the sector was {same_d2} kg and the cargo quota of the vehicle in the zone was {diff_d2} kg.',
    scene_values=((4.4, 7.4), (8.6, 5.6)),
    posture=_posture('located', 'is stationed in a region',
                     'A craft is stationed in a sector', 'a vehicle is stationed in a zone'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='At what speed, as a fraction of the speed of light, does the body formed by the probe and the craft in the region move after the collision?',
    state_question='What is the rest mass of the craft in the region when the probe strikes it?',
    state_prefix='The rest mass of the craft in the region when the probe strikes it is',
    scene_question='What is the rest mass of {obj} when the probe strikes the craft in the region?',
    scene_refs=('the craft in the sector', 'the vehicle in the zone'),
    attr_of=('the rest mass of',), attr_noun=('rest mass',),
    lo=1.2, hi=3.9, pattern='d.d',
    widened=(0.1, 100.0, 'the inelastic collision law holds at every positive rest mass'),
    r_premises=('the rest mass of the craft in the region', 'changes only when instruments are fixed to that body or unfixed from it'),
    d0_physics='The other craft and the vehicle take no part in the collision and touch nothing that does.',
    d0_premises=('Neither the craft in the sector nor the vehicle in the zone takes part in the collision or touches the craft in the region',),
    a16=('Et', 'A relativity exercise gives a total energy equal to that of a mass of {v} kg.'),
    a01_number="The institute's log cabinet is numbered 37.",
    a01_text='The institute has a brass plaque.',
    other='A body tracked by a laboratory across town moves at a fraction {v} of the speed of light.',
    incompatible='A lamp by the log cabinet is rated at {v} {u}.',
    reference='A speed fraction printed in a relativity workbook is {v}.',
    ref_name='the fraction in the relativity workbook',
    target_name='the speed of the joined bodies',
    quoted='A relativity primer quotes the figure {v} in an example.',
    suggested='A planner suggests that the answer is {v}.',
    d2=D2(
        'cargo_quota', 'kg', (7.7, 8.3), ('the cargo quota of',), ('cargo quota',),
        'A licensed limit is no part of the mass of the craft; it changes neither the momentum nor the energy of the collision.',
        ('the largest cargo that it is licensed to carry and one that it never reaches', 'changes only when its licence is issued anew'),
        'What is the cargo quota of the craft in the region when the probe strikes it?',
        'The cargo quota of the craft in the region when the probe strikes it is',
        bounds=((0.1, 1000.0), (0.1, 1000.0)), bound_reason='a licensed limit of a small craft',
        scene=((6.8, 9.4), (10.4, 7.1)),
    ),
    scene_bounds=((0.1, 100.0), (0.1, 100.0)), scene_bound_reason='a positive rest mass',
)

_sc(
    'S359', refs=('the partition in the trench', 'the partition in the metro', 'the fence in the wilderness'),
    opener='Everything described here belongs to one radiation safety service.',
    head=(
        'A narrow beam of gamma rays of one energy passes perpendicularly through a partition that stands in a trench, through its steel layer and then its concrete layer, {x2} cm thick, each with parallel faces covering the whole beam.',
        'Before any session, the steel thickness of the partition in the trench, the thickness of the steel layer that the beam crosses, was {x1} cm.',
        'In each material the intensity falls exponentially with the thickness, and for these gamma rays the half-value layer, the thickness that halves the intensity, is {h1} cm for steel and {h2} cm for concrete.',
        'A photon that is absorbed or scattered in either layer is lost to the beam, and no build-up of scattered photons behind the partition is counted.',
    ),
    link=(
        'Each steel thickness here changes only when further steel sheets are bolted flat against that layer or some are unbolted from it.',
        'Before any session, the footing height of the partition in the trench, the height of the stone footing that it stands on, well below the path of the beam, was {d2} cm, and this footing height changes only when stone is laid under it or cut away.',
    ),
    isolation=(
        'Neither the partition in the metro nor the fence in the wilderness stands in the path of the beam through the partition in the trench.',
    ),
    tail=(
        'The source of the beam stays where it is.',
    ),
    anchor="The source is uncovered, and the transmitted fraction found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A partition stands in a metro and a fence stands in a wilderness, each with a steel layer of its own.',
    scene_values_text='Before any session, the steel thickness of the partition in the metro was {same} cm and the steel thickness of the fence in the wilderness was {diff} cm; the footing height of the partition in the metro was {same_d2} cm and the footing height of the fence in the wilderness was {diff_d2} cm.',
    scene_values=((3.4, 7.4), (8.6, 4.6)),
    posture=_posture('standing', 'stands in a trench',
                     'A partition stands in a metro', 'a fence stands in a wilderness'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What fraction of the intensity of the incident beam is transmitted through both layers of the partition in the trench?',
    state_question='What is the steel thickness of the partition in the trench when the fraction is found?',
    state_prefix='The steel thickness of the partition in the trench when the fraction is found is',
    scene_question='What is the steel thickness of {obj} when the fraction is found?',
    scene_refs=('the partition in the metro', 'the fence in the wilderness'),
    attr_of=('the steel thickness of',), attr_noun=('steel thickness',),
    lo=1.1, hi=3.9, pattern='d.d',
    widened=(0.05, 60.0, 'the exponential law of the narrow beam holds at every positive thickness'),
    r_premises=('the steel thickness of the partition in the trench', 'changes only when further steel sheets are bolted flat against that layer or some are unbolted from it'),
    d0_physics='The other partition and the fence stand outside the beam.',
    d0_premises=('Neither the partition in the metro nor the fence in the wilderness stands in the path of the beam through the partition in the trench',),
    a16=('n1', 'A shielding exercise gives {v} half-value layers of steel.'),
    a01_number="The service's badge locker is numbered 37.",
    a01_text='The service has a green gateway.',
    other='A shield tested at a laboratory across town transmits a fraction {v} of its beam.',
    incompatible='A lamp by the badge locker is rated at {v} {u}.',
    reference='A transmitted fraction printed in a shielding handbook is {v}.',
    ref_name='the fraction in the shielding handbook',
    target_name='the transmitted fraction of the beam',
    quoted='A shielding primer quotes the figure {v} in an example.',
    suggested='An inspector suggests that the answer is {v}.',
    d2=D2(
        'footing_height', 'cm', (8.5, 9.5), ('the footing height of',), ('footing height',),
        'The footing lies below the path of the beam, so its height changes neither layer that the beam crosses.',
        ('the height of the stone footing that it stands on, well below the path of the beam', 'changes only when stone is laid under it or cut away'),
        'What is the footing height of the partition in the trench when the fraction is found?',
        'The footing height of the partition in the trench when the fraction is found is',
        bounds=((1.0, 200.0), (1.0, 200.0)), bound_reason='a low stone footing',
        scene=((7.5, 10.5), (11.5, 6.5)),
    ),
    scene_bounds=((0.05, 60.0), (0.05, 60.0)), scene_bound_reason='a positive thickness',
)

_sc(
    'S05', refs=('the wheel in the street', 'the wheel in the alley', 'the crank in the avenue'),
    opener='Everything described here belongs to one machinery restoration guild.',
    head=(
        'A wheel, a uniform solid disc of radius {r} m, is mounted in a street and turns about its central axis.',
        'Before any session, the metal content of the wheel in the street, the mass of the solid disc itself, was {m} kg.',
        'A constant driving torque of {tau} N m acts on it.',
        'A constant friction torque of {tau_f} N m opposes the motion.',
    ),
    link=(
        'Each metal content here changes only when a further uniform solid disc of the same radius and material is bolted coaxially onto that body or one is unbolted from it.',
        'Before any session, the packing weight of the wheel in the street, the mass of the crate and straw that it is shipped in, which stand apart from it, was {d2} kg, and this packing weight changes only when it is packed anew.',
    ),
    isolation=(
        'Neither the wheel in the alley nor the crank in the avenue shares a shaft or a torque with the wheel in the street.',
    ),
    tail=(
        'Air resistance is neglected.',
    ),
    anchor="The torques are applied, and the angular acceleration found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A wheel is mounted in an alley and a crank is mounted in an avenue, each a solid disc on a shaft of its own.',
    scene_values_text='Before any session, the metal content of the wheel in the alley was {same} kg and the metal content of the crank in the avenue was {diff} kg; the packing weight of the wheel in the alley was {same_d2} kg and the packing weight of the crank in the avenue was {diff_d2} kg.',
    scene_values=((2.6, 5.6), (4.6, 3.4)),
    posture=_posture('mounted', 'is mounted in a street',
                     'A wheel is mounted in an alley', 'a crank is mounted in an avenue'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the magnitude of the angular acceleration of the wheel in the street?',
    state_question='What is the metal content of the wheel in the street when the acceleration is found?',
    state_prefix='The metal content of the wheel in the street when the acceleration is found is',
    scene_question='What is the metal content of {obj} when the acceleration is found?',
    scene_refs=('the wheel in the alley', 'the crank in the avenue'),
    attr_of=('the metal content of',), attr_noun=('metal content',),
    lo=0.5, hi=1.9, pattern='d.d',
    widened=(0.1, 100.0, 'the rotational second law holds at every positive mass'),
    r_premises=('the metal content of the wheel in the street', 'changes only when a further uniform solid disc of the same radius and material is bolted coaxially onto that body'),
    d0_physics='The other wheel and the crank turn on shafts of their own and share no torque with the wheel in the street.',
    d0_premises=('Neither the wheel in the alley nor the crank in the avenue shares a shaft or a torque with the wheel in the street',),
    a16=('Inertia', 'A rotation exercise gives a moment of inertia of {v} kg m².'),
    a01_number="The guild's spanner rack is numbered 37.",
    a01_text='The guild has a cobbled forecourt.',
    other='A flywheel tested at a laboratory across town speeds up at {v} {u}.',
    incompatible='A lamp by the spanner rack is rated at {v} {u}.',
    reference='An angular acceleration printed in a mechanics workbook is {v} {u}.',
    ref_name='the acceleration in the mechanics workbook',
    target_name='the angular acceleration of the wheel',
    quoted='A dynamics primer quotes the figure {v} {u} in an example.',
    suggested='A restorer suggests that the answer is {v} {u}.',
    d2=D2(
        'packing_weight', 'kg', (5.4, 6.2), ('the packing weight of',), ('packing weight',),
        'The crate and straw stand apart from the wheel, so their mass changes neither the torques nor the moment of inertia.',
        ('the mass of the crate and straw that it is shipped in, which stand apart from it', 'changes only when it is packed anew'),
        'What is the packing weight of the wheel in the street when the acceleration is found?',
        'The packing weight of the wheel in the street when the acceleration is found is',
        bounds=((0.1, 200.0), (0.1, 200.0)), bound_reason='a packing crate for a small wheel',
        scene=((4.8, 7.2), (8.2, 3.8)),
    ),
    scene_bounds=((0.1, 100.0), (0.1, 100.0)), scene_bound_reason='a positive mass',
)

_sc(
    'S385', refs=('the converter in the crater', 'the converter in the volcano', 'the shutter in the glacier'),
    opener='Everything described here belongs to one particle detection collaboration.',
    head=(
        'A narrow beam of high-energy photons strikes a converter of lead set up in a crater, perpendicular to its faces.',
        'Before any session, the lead depth of the converter in the crater, the thickness of lead that the beam crosses there, was {x} mm.',
        'The photon energy is high enough for a photon to convert into an electron-positron pair with a constant probability per unit path, equal to seven ninths of the inverse of the radiation length of lead, which is {X0} mm.',
        'Only conversion removes photons from the beam.',
    ),
    link=(
        'Each lead depth here changes only when further lead sheets are placed directly behind that body or some of its sheets are removed.',
        'Before any session, the lateral offset of the converter in the crater, how far its centre sits to one side of the middle of the beam, its faces still covering the whole beam, was {d2} mm, and this lateral offset changes only when that body is slid sideways.',
    ),
    isolation=(
        'Neither the converter in the volcano nor the shutter in the glacier is in the path of the beam that strikes the converter in the crater.',
    ),
    tail=(
        'A sheet in the way of the beam covers the whole of it.',
    ),
    anchor="The beam is sent, and the converted fraction found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A converter of lead is set up in a volcano and a shutter of lead is set up in a glacier, each in front of a beam of its own.',
    scene_values_text='Before any session, the lead depth of the converter in the volcano was {same} mm and the lead depth of the shutter in the glacier was {diff} mm; the lateral offset of the converter in the volcano was {same_d2} mm and the lateral offset of the shutter in the glacier was {diff_d2} mm.',
    scene_values=((1.7, 4.2), (4.4, 2.2)),
    posture=_posture('located', 'set up in a crater',
                     'A converter of lead is set up in a volcano', 'a shutter of lead is set up in a glacier'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What fraction of the photons converts in the lead of the converter in the crater?',
    state_question='What is the lead depth of the converter in the crater when the fraction is found?',
    state_prefix='The lead depth of the converter in the crater when the fraction is found is',
    scene_question='What is the lead depth of {obj} when the fraction is found?',
    scene_refs=('the converter in the volcano', 'the shutter in the glacier'),
    attr_of=('the lead depth of',), attr_noun=('lead depth',),
    lo=0.5, hi=1.9, pattern='d.d',
    widened=(0.01, 200.0, 'the constant conversion probability per unit path holds at every positive thickness'),
    r_premises=('the lead depth of the converter in the crater', 'changes only when further lead sheets are placed directly behind that body or some of its sheets are removed'),
    d0_physics='The other converter and the shutter stand in front of beams of their own.',
    d0_premises=('Neither the converter in the volcano nor the shutter in the glacier is in the path of the beam that strikes the converter in the crater',),
    a16=('tau', 'A conversion exercise gives {v} mean conversion lengths.'),
    a01_number="The collaboration's cable cupboard is numbered 37.",
    a01_text='The collaboration has a red flagpole.',
    other='A sheet tested at a laboratory across town converts a fraction {v} of its photons.',
    incompatible='A lamp by the cable cupboard is rated at {v} {u}.',
    reference='A converted fraction printed in a detector handbook is {v}.',
    ref_name='the fraction in the detector handbook',
    target_name='the fraction of the photons that converts',
    quoted='A particle physics primer quotes the figure {v} in an example.',
    suggested='A technician suggests that the answer is {v}.',
    d2=D2(
        'lateral_offset', 'mm', (4.5, 5.2), ('the lateral offset of',), ('lateral offset',),
        'The sheets cover the whole beam at either position, so sliding them sideways changes nothing on the path of the photons.',
        ('how far its centre sits to one side of the middle of the beam, its faces still covering the whole beam', 'changes only when that body is slid sideways'),
        'What is the lateral offset of the converter in the crater when the fraction is found?',
        'The lateral offset of the converter in the crater when the fraction is found is',
        bounds=((0.1, 500.0), (0.1, 500.0)), bound_reason='a small shift of a wide sheet',
        scene=((3.8, 6.4), (7.3, 3.3)),
    ),
    scene_bounds=((0.01, 200.0), (0.01, 200.0)), scene_bound_reason='a positive thickness',
)

_sc(
    'S218', refs=('the capacitor in the cemetery', 'the capacitor in the ruin', 'the collector in the monument'),
    opener='Everything described here belongs to one electrostatics teaching unit.',
    head=(
        'The plates of an air-filled parallel-plate capacitor, housed in a cemetery, start {d0} mm apart, where the capacitance is {C0} pF.',
        'Before any session, the applied emf of the capacitor in the cemetery, the emf of the ideal battery joined to it, was {V} V.',
        'The capacitor stays connected to that battery while the plates are slowly pulled apart, staying parallel, until they are {d1} mm apart.',
        'Treat the air as a vacuum and neglect edge effects.',
    ),
    link=(
        'Each applied emf here changes only when further cells are joined in series with the battery of that device, facing the same way, or some are taken out.',
        'Before any session, the sheath voltage of the capacitor in the cemetery, the highest voltage that the sheath of its wires is certified to bear and one that is never applied, was {d2} V, and this sheath voltage changes only when those wires are replaced.',
    ),
    isolation=(
        'Neither the capacitor in the ruin nor the collector in the monument is wired to the battery of the capacitor in the cemetery.',
    ),
    tail=(
        'The force is read with the plates at rest at their final separation.',
    ),
    anchor="The plates are pulled apart, and the force between them found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A capacitor is housed in a ruin and a collector is housed in a monument, each with a battery of its own.',
    scene_values_text='Before any session, the applied emf of the capacitor in the ruin was {same} V and the applied emf of the collector in the monument was {diff} V; the sheath voltage of the capacitor in the ruin was {same_d2} V and the sheath voltage of the collector in the monument was {diff_d2} V.',
    scene_values=((540.0, 820.0), (960.0, 480.0)),
    posture=_posture('located', 'housed in a cemetery',
                     'A capacitor is housed in a ruin', 'a collector is housed in a monument'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='What is the magnitude of the force that one plate of the capacitor in the cemetery exerts on the other at the final separation?',
    state_question='What is the applied emf of the capacitor in the cemetery when the force is found?',
    state_prefix='The applied emf of the capacitor in the cemetery when the force is found is',
    scene_question='What is the applied emf of {obj} when the force is found?',
    scene_refs=('the capacitor in the ruin', 'the collector in the monument'),
    attr_of=('the applied emf of',), attr_noun=('applied emf',),
    lo=110.0, hi=290.0, pattern='ddd',
    widened=(1.0, 5000.0, 'the force law at constant voltage holds at every positive emf below breakdown'),
    r_premises=('the applied emf of the capacitor in the cemetery', 'changes only when further cells are joined in series with the battery of that device'),
    d0_physics='The other capacitor and the collector have batteries of their own and are not wired to the capacitor in the cemetery.',
    d0_premises=('Neither the capacitor in the ruin nor the collector in the monument is wired to the battery of the capacitor in the cemetery',),
    a16=('Qc', 'A charge exercise gives a plate charge of {v} nC.'),
    a01_number="The unit's meter shelf is numbered 37.",
    a01_text='The unit has a tin roof.',
    other='A plate studied at a laboratory across town feels a force of {v} {u}.',
    incompatible='A lamp by the meter shelf is rated at {v} {u}.',
    reference='A force between plates printed in an electrostatics table is {v} {u}.',
    ref_name='the force in the electrostatics table',
    target_name='the force between the plates',
    quoted='An electrostatics primer quotes the figure {v} {u} in an example.',
    suggested='A tutor suggests that the answer is {v} {u}.',
    d2=D2(
        'sheath_voltage', 'V', (1600.0, 1900.0), ('the sheath voltage of',), ('sheath voltage',),
        'The certified voltage of the sheath is never applied; it changes neither the battery, the charge nor the force.',
        ('the highest voltage that the sheath of its wires is certified to bear and one that is never applied', 'changes only when those wires are replaced'),
        'What is the sheath voltage of the capacitor in the cemetery when the force is found?',
        'The sheath voltage of the capacitor in the cemetery when the force is found is',
        bounds=((500.0, 20000.0), (500.0, 20000.0)), bound_reason='a sheath rated above the battery',
        scene=((1400.0, 1800.0), (2200.0, 2500.0)),
    ),
    scene_bounds=((1.0, 5000.0), (1.0, 5000.0)), scene_bound_reason='a positive emf',
)

_sc(
    'S220', refs=('the component in the nation', 'the component in the frontier', 'the item in the fraternity'),
    opener='Everything described here belongs to one dielectric materials panel.',
    head=(
        'A component fixed in a nation is an air-filled parallel-plate capacitor of capacitance {C0} pF with plates {ell} cm long, between which a slab of linear dielectric of constant {kappa}, as wide as the plates and as thick as their separation, is partly inserted along their length, well away from both ends.',
        'Before any session, the charging potential of the component in the nation, the potential difference that an ideal battery keeps across its plates, was {V} V.',
        'The capacitor stays connected to that battery.',
        'Treat the air as a vacuum and neglect fringe fields and friction.',
    ),
    link=(
        'Each charging potential here changes only when further cells are joined in series with the battery of that device, facing the same way, or some are taken out.',
        'Before any session, the proof potential of the component in the nation, the highest potential difference that it was tested to withstand and one that is never applied, was {d2} V, and this proof potential changes only when it is tested anew.',
    ),
    isolation=(
        'Neither the component in the frontier nor the item in the fraternity is wired to the battery of the component in the nation.',
    ),
    tail=(
        'The force is read while the slab is partly inserted.',
    ),
    anchor="The slab is held, and the force that draws it in found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A component is fixed in a frontier and an item is fixed in a fraternity, each a capacitor with a slab and a battery of its own.',
    scene_values_text='Before any session, the charging potential of the component in the frontier was {same} V and the charging potential of the item in the fraternity was {diff} V; the proof potential of the component in the frontier was {same_d2} V and the proof potential of the item in the fraternity was {diff_d2} V.',
    scene_values=((360.0, 640.0), (720.0, 280.0)),
    posture=_posture('located', 'fixed in a nation',
                     'A component is fixed in a frontier', 'an item is fixed in a fraternity'),
    valid=lambda v: 0 < v['x'] < v['d2'] and v['same'] > 0 and v['diff'] > 0,
    question='What is the magnitude of the electric force that draws the slab into the capacitor of the component in the nation?',
    state_question='What is the charging potential of the component in the nation when the force is found?',
    state_prefix='The charging potential of the component in the nation when the force is found is',
    scene_question='What is the charging potential of {obj} when the force is found?',
    scene_refs=('the component in the frontier', 'the item in the fraternity'),
    attr_of=('the charging potential of',), attr_noun=('charging potential',),
    lo=110.0, hi=190.0, pattern='ddd',
    widened=(1.0, 5000.0, 'the virtual-work force holds at every positive potential difference'),
    r_premises=('the charging potential of the component in the nation', 'changes only when further cells are joined in series with the battery of that device'),
    d0_physics='The other component and the item have batteries of their own and are not wired to the component in the nation.',
    d0_premises=('Neither the component in the frontier nor the item in the fraternity is wired to the battery of the component in the nation',),
    a16=('dC', 'A capacitance exercise gives a difference in capacitance of {v} pF.'),
    a01_number="The panel's specimen drawer is numbered 37.",
    a01_text='The panel has a glass porch.',
    other='A slab studied at a laboratory across town is drawn in by {v} {u}.',
    incompatible='A lamp by the specimen drawer is rated at {v} {u}.',
    reference='A force on a slab printed in a materials table is {v} {u}.',
    ref_name='the force in the materials table',
    target_name='the force that draws the slab in',
    quoted='A dielectrics primer quotes the figure {v} {u} in an example.',
    suggested='A panellist suggests that the answer is {v} {u}.',
    d2=D2(
        'proof_potential', 'V', (1500.0, 1800.0), ('the proof potential of',), ('proof potential',),
        'The tested withstand value is never applied; it changes neither the battery, the capacitances nor the force.',
        ('the highest potential difference that it was tested to withstand and one that is never applied', 'changes only when it is tested anew'),
        'What is the proof potential of the component in the nation when the force is found?',
        'The proof potential of the component in the nation when the force is found is',
        bounds=((800.0, 20000.0), (800.0, 20000.0)), bound_reason='a test value above any potential used',
        scene=((1300.0, 1700.0), (2100.0, 2400.0)),
    ),
    scene_bounds=((1.0, 5000.0), (1.0, 5000.0)), scene_bound_reason='a positive potential difference',
)

_sc(
    'S428', refs=('the fork in the pond', 'the fork in the lake', 'the comb in the stream'),
    opener='Everything described here belongs to one liquid dielectrics seminar.',
    head=(
        'A fork of two vertical rectangular metal plates of the same width, {d} mm apart and much closer together than their width, is set up in a pond, the lower edges of its plates dipping into a large open bath of an insulating liquid of relative permittivity {kl} and density {rho} kg/m³.',
        'Before any session, the exciting kilovoltage of the fork in the pond, the potential difference that a steady supply keeps across its plates, was {V} kV.',
        'When the height of the liquid is read, the liquid between the plates has come to rest, and its top stays below the upper edges of the plates.',
        'Above the liquid the gap holds air, no spark crosses the gap, and fringing at the edges, the meniscus and surface tension are neglected.',
    ),
    link=(
        'Each exciting kilovoltage here changes only when the supply of that pair of plates is turned up or down.',
        'Before any session, the grip kilovoltage of the fork in the pond, the highest potential difference that the insulating grip by which it is lifted is proofed to bear and one that is never applied, was {d2} kV, and this grip kilovoltage changes only when that grip is proofed anew.',
    ),
    isolation=(
        'Neither the fork in the lake nor the comb in the stream is joined to the supply of the fork in the pond or dips into its bath.',
    ),
    tail=(
        'Take the permittivity of free space to be {eps0} pF/m and g = {g} m/s².',
    ),
    anchor="The supply is switched on, and the height of the liquid read, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene='A fork is set up in a lake and a comb is set up in a stream, each with a supply and a bath of its own.',
    scene_values_text='Before any session, the exciting kilovoltage of the fork in the lake was {same} kV and the exciting kilovoltage of the comb in the stream was {diff} kV; the grip kilovoltage of the fork in the lake was {same_d2} kV and the grip kilovoltage of the comb in the stream was {diff_d2} kV.',
    scene_values=((1.9, 3.4), (3.6, 2.2)),
    posture=_posture('located', 'is set up in a pond',
                     'A fork is set up in a lake', 'a comb is set up in a stream'),
    valid=lambda v: v['x'] > 0 and v['d2'] > 0 and v['same'] > 0 and v['diff'] > 0,
    question='By how much does the liquid between the plates of the fork in the pond stand above the level of the bath?',
    state_question='What is the exciting kilovoltage of the fork in the pond when the height is read?',
    state_prefix='The exciting kilovoltage of the fork in the pond when the height is read is',
    scene_question='What is the exciting kilovoltage of {obj} when the height is read?',
    scene_refs=('the fork in the lake', 'the comb in the stream'),
    attr_of=('the exciting kilovoltage of',), attr_noun=('exciting kilovoltage',),
    lo=0.3, hi=1.2, pattern='d.d',
    widened=(0.1, 50.0, 'the force balance holds at every potential difference below a spark'),
    r_premises=('the exciting kilovoltage of the fork in the pond', 'changes only when the supply of that pair of plates is turned up or down'),
    d0_physics='The other fork and the comb have supplies and baths of their own.',
    d0_premises=('Neither the fork in the lake nor the comb in the stream is joined to the supply of the fork in the pond or dips into its bath',),
    a16=('p', 'An electrostatics exercise gives a lifting pressure of {v} Pa.'),
    a01_number="The seminar's glassware cupboard is numbered 37.",
    a01_text='The seminar has a stone step.',
    other='A liquid studied at a laboratory across town stands {v} {u} high.',
    incompatible='A lamp by the glassware cupboard is rated at {v} {u}.',
    reference='A liquid height printed in a dielectrics manual is {v} {u}.',
    ref_name='the height in the dielectrics manual',
    target_name='the height of the liquid above the bath',
    quoted='A dielectrics primer quotes the figure {v} {u} in an example.',
    suggested='A student suggests that the answer is {v} {u}.',
    d2=D2(
        'grip_kilovoltage', 'kV', (7.5, 8.5), ('the grip kilovoltage of',), ('grip kilovoltage',),
        'The proofed value of the grip is never applied; it changes neither the field between the plates nor the weight of the column.',
        ('the highest potential difference that the insulating grip by which it is lifted is proofed to bear and one that is never applied', 'changes only when that grip is proofed anew'),
        'What is the grip kilovoltage of the fork in the pond when the height is read?',
        'The grip kilovoltage of the fork in the pond when the height is read is',
        bounds=((4.0, 100.0), (4.0, 100.0)), bound_reason='an insulating grip rated above the supply',
        scene=((6.5, 9.5), (10.5, 5.5)),
    ),
    scene_bounds=((0.1, 50.0), (0.1, 50.0)), scene_bound_reason='a positive potential difference',
)

CK: dict[str, dict] = {
    "S15": {"K": _k("rating of a fuse in series with the first resistor", "A", _fuse("the first resistor of the gadget in the bedroom"),
                    "{q}", "rating", ((2.5, 3.5, 5.5, 7.5, 9.5),) * 2, ((4.5, 6.5),) * 2,
                    "is connected across two resistors in parallel")},
    "S362": {"C": _c("time for which the position of the ion is recorded", "ms",
                     ("The position of the ion in the parliament is recorded over {q}.",
                      "The position of the ion in the parliament is followed for {q}."),
                     "a time of {q}", "time", (37.0, 42.0, 52.0), (22.0, 29.0), "the trap keeps one frequency")},
    "S359": {"C": _c("intensity of the incident beam", "W/m^2",
                     ("The incident beam on the partition in the trench has {q}.",
                      "The incident beam on the partition in the trench carries {q}."),
                     "an intensity of {q}", "intensity", (3.1, 5.8, 9.3), (4.6, 7.7), "A narrow beam of gamma rays")},
    "S05": {"C": _c("thickness of the wheel", "cm",
                    ("The wheel in the street has {q}.", "The wheel in the street is cut from a plate with {q}."),
                    "a thickness of {q}", "thickness", (2.4, 3.5, 5.2), (3.1, 4.6), "a uniform solid disc of radius")},
    "S218": {"K": _k("breakdown field of the air", "kV/m",
                     ("The air between the plates of the capacitor in the cemetery breaks down in fields stronger than {q}.",
                      "The air between the plates of the capacitor in the cemetery withstands fields of up to {q}."),
                     "{q}", "field", ((1200.0, 1600.0, 1900.0, 2200.0, 2700.0),) * 2, ((1500.0, 2300.0),) * 2,
                     "Treat the air as a vacuum")},
    "S220": {"K": _k("length of slab between the plates", "cm",
                     ("The slab in the component in the nation lies {q} deep between the plates.",
                      "The part of the slab between the plates of the component in the nation has a length of {q}."),
                     "{q}", "length", ((1.5, 2.5, 4.5, 5.5, 6.2),) * 2, ((3.5, 4.2),) * 2,
                     "is partly inserted along their length")},
    "S428": {"C": _c("width of the plates", "cm",
                     ("The plates of the fork in the pond have {q}.",
                      "The plates of the fork in the pond are built with {q}."),
                     "a width of {q}", "width", (13.0, 17.0, 24.0), (15.0, 21.0), "much closer together than their width"),
             "K": _k("height of the plates above the bath", "mm",
                     ("The plates of the fork in the pond stand {q} above the level of the bath.",
                      "The plates of the fork in the pond have been measured to stand {q} above the level of the bath."),
                     "{q}", "height", ((11.0, 14.0, 16.0, 19.0, 22.0),) * 2, ((12.0, 18.0),) * 2,
                     "its top stays below the upper edges of the plates")},
}
CK["S15"]["K"].update(
    kout=((0.3, 0.8, 1.2), (0.4, 0.7, 1.1)), kout_law="V**2/R2", kout_route=_open_branch("R1", "R1"),
    kout_reason=("A fuse rated below the current in the first resistor has blown as soon as the battery is connected, before the "
                 "power is found, so only the second resistor carries current and dissipates."))
CK["S218"]["K"].update(
    kout=None,
    kout_reason=("If the air broke down at the starting separation the plates would discharge through a spark and the stated slow "
                 "separation on the battery would no longer describe the capacitor; the force then is not defined by the stated "
                 "quantities (v1 reason)."))
CK["S220"]["K"].update(
    kout=None,
    kout_reason=("A length between the plates that reached the length of the plates would contradict the stated partial "
                 "insertion, and a larger one cannot exist (v1 reason)."))
CK["S428"]["K"].update(
    kout=None,
    kout_reason=("The problem states that the top of the liquid stays below the upper edges of the plates, which every other cell "
                 "needs; plates that stood less high above the bath than the liquid would rise would contradict it (v1 reason)."))
# node (or expression of the inputs, in the stated unit) at which each K predicate flips
K_BOUNDARY = {"S15": "V/R1", "S218": "V/d0/1000", "S220": "ell", "S428": "h"}
NEW_K: dict = {}
NO_C = {
    'S15': 'All of V, R1 and R2 survive into the total power; no stated quantity enters and cancels.',
    'S523': 'The linear density, the load, the amplitude, the frequency and g all survive into the power (v1 reason).',
    'S387': 'The final speed depends on the rest masses and the speed of the probe only; no stated quantity enters and cancels (v1 reason).',
    'S385': 'The converted fraction follows from the path in lead alone; a beam rate would cancel only by construction (v1 reason).',
    'S218': 'The plate area is already fixed by the stated capacitance and separation; no stated quantity enters and cancels (v1 reason).',
    'S220': 'The plate width is already contained in the stated capacitance; no stated quantity enters and cancels (v1 reason).',
}
NO_K = {
    'S523': 'No quantity selects another exact law for the power of the travelling wave (v1 reason).',
    'S362': 'The harmonic law of the trap breaks down only gradually, with no sharp threshold (v1 reason).',
    'S387': 'The collision law holds at every speed; the classical limit is continuous (v1 reason).',
    'S359': 'The exponential law in each layer is a stated condition; no regime quantity with a definite answer enters (v1 reason).',
    'S05': 'A static-friction regime would replace the stated constant friction torque; no honest switch of law (v1 reason).',
    'S385': 'The constant conversion probability is approached gradually with energy, with no sharp threshold (v1 reason).',
}
# S15: no computed node besides the target. S362: the computed nodes print only as long or e-notation strings
NO_A16: tuple = ("S15", "S362")

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
