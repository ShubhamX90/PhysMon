"""Scale-up batch 3: text layer of S328 S228 S516 S01 S207 S223 S236 S13 S203 S35 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base text of S516 stated the balance law of capillary rise; it is removed here (its marker is registered
in `p5d_spec.STANDARD_FORMULA_MARKERS`) and only idealisations stay. C entries reuse the v1 cancelling specification and K
entries the v1 conditional specification (S328, S01, S223). No new switch of law is added in this batch.
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _k
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of, stems

BATCH_ID = "batch_03"
IDS = ("S328", "S228", "S516", "S01", "S207", "S223", "S236", "S13", "S203", "S35")
V1_SPEC_MODULE = {"S328": "roles_m250p3_acwaves", "S228": "roles_m250r3n_thermo", "S516": "roles_m250p4_b12",
                  "S01": "roles_m0v25", "S207": "roles_m250r3n_mech", "S223": "roles_m250r3n_thermo",
                  "S236": "roles_m250r3n_waves", "S13": "roles_m0v25", "S203": "roles_m250r3n_mech", "S35": "roles_m250r3_b"}
# the S228 heat transfer coefficient printed as W/m²K (same unit, same values): shorter, so that a null phrase of equal length exists
UNIT_CHANGES: dict[str, tuple] = {"S228": ("h", "W/m^2K", 1.0, (15.0, 60.0))}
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
    "S328", refs=("the tub in the barn", "the tub in the garage", "the bucket in the attic"),
    opener="Everything described here happens in and around one old farmhouse.",
    head=(
        "A sonometer has two identical strings, each of mass {ms} g and vibrating length {L} m; each string is stretched by a solid cube of density {rb} kg/m³ and edge {a} cm that hangs from its end over a light, frictionless pulley, and the two cubes are identical.",
        "One cube hangs in the air, whose buoyancy is neglected, and the other hangs at rest, completely immersed in the liquid in a large tub that stands in a barn, without touching the tub.",
        "Before any session, the liquid density in the tub in the barn was {rw} kg/m³.",
    ),
    link=(
        "Each liquid density here changes only when salt or alcohol is stirred into that liquid, which is then left to come to rest.",
        "Before any session, the wall density of the tub in the barn, which is the density of the plastic of its walls, was {d2} kg/m³, and this wall density changes only when its walls are swapped for walls of another plastic.",
    ),
    isolation=("Neither the tub in the garage nor the bucket in the attic holds a cube of the sonometer or touches the tub in the barn.",),
    tail=("The strings are light and flexible, and each vibrates in its fundamental.", "Take g = {g} m/s²."),
    anchor="The strings are sounded, and the beat frequency measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A plastic tub stands in a garage and a plastic bucket stands in an attic, each holding a liquid.",
    scene_values_text="Before any session, the liquid density in the tub in the garage was {same} kg/m³ and the liquid density in the bucket in the attic was {diff} kg/m³; the wall density of the tub in the garage was {same_d2} kg/m³ and the wall density of the bucket in the attic was {diff_d2} kg/m³.",
    scene_values=((1040.0, 960.0), (1055.0, 955.0)),
    posture=_posture("standing", "a large tub that stands in a barn", "A plastic tub stands in a garage", "a plastic bucket stands in an attic"),
    valid=lambda v: 0 < v["x"] < v["rb"] and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What beat frequency is heard when the two strings of the sonometer sound together?",
    state_question="What is the liquid density in the tub in the barn when the beat frequency is measured?",
    state_prefix="The liquid density in the tub in the barn when the beat frequency is measured is",
    scene_question="What is the liquid density in {obj} when the beat frequency is measured?",
    scene_refs=("the tub in the garage", "the bucket in the attic"),
    attr_of=("the liquid density in",), attr_noun=("liquid density",),
    lo=41.0, hi=99.0, pattern="dd",
    widened=(800.0, 1200.0, "the buoyant force and the fundamental of each string hold for a liquid of any density below that of the cube"),
    r_premises=("the liquid density in the tub in the barn was", "changes only when salt or alcohol is stirred into that liquid"),
    d0_physics="The other tub and the bucket hold liquids of their own and no cube of the sonometer hangs in them.",
    d0_premises=("Neither the tub in the garage nor the bucket in the attic holds a cube of the sonometer",),
    a16=("f1", "A tuning fork in a music exercise sounds at {v} Hz."),
    a01_number="The sonometer's instruction card is numbered 37.",
    a01_text="The barn has a swallow's nest under its eaves.",
    other="A pair of organ pipes in a chapel across town beats at {v} {u}.",
    incompatible="A lamp over the barn door is rated at {v} {u}.",
    reference="A beat frequency printed in a music guide is {v} {u}.",
    ref_name="the beat frequency in the music guide",
    target_name="the beat frequency of the two strings",
    quoted="A physics text quotes the figure {v} {u} in an example.",
    suggested="A listener suggests that the answer is {v} {u}.",
    d2=D2(
        "wall_density", "kg/m^3", (1190.0, 1210.0), ("the wall density of",), ("wall density",),
        ("The cube hangs in the liquid without touching the tub, so the plastic of the walls exerts no force on it; a change of "
         "its density leaves the tensions, both frequencies and the beat unchanged."),
        ("without touching the tub", "changes only when its walls are swapped for walls of another plastic"),
        "What is the wall density of the tub in the barn when the beat frequency is measured?",
        "The wall density of the tub in the barn when the beat frequency is measured is",
        bounds=((850.0, 1600.0), (850.0, 1600.0)), bound_reason="a solid plastic",
        scene=((1150.0, 1230.0), (1165.0, 1245.0)),
    ),
    scene_bounds=((780.0, 1250.0), (780.0, 1250.0)), scene_bound_reason="an ordinary liquid with salt or alcohol",
)

_sc(
    "S228", refs=("the plate in the forge", "the plate in the mill", "the sheet in the mine"),
    opener="Everything described here happens at one old ironworks.",
    head=(
        "A thin metal plate of thickness {d} mm, density {rho} kg/m³ and specific heat capacity {c} J/(kg·K) is lifted from a furnace at a uniform temperature of {T0} K and then hangs in a forge, in air at {Te} K.",
        "Before any session, the face coefficient of the plate in the forge, which is the heat transfer coefficient by convection of each of its two faces, was {h} W/m²K.",
        "The timing stops when the plate has cooled to {Tt} K.",
    ),
    link=(
        "Each face coefficient here is set by a fan and changes only when that fan is turned up or down.",
        "Before any session, the edge coefficient of the plate in the forge, the heat transfer coefficient of its narrow rim, was {d2} W/m²K, and this edge coefficient changes only when a trim strip along the rim is swapped for another.",
    ),
    isolation=("Neither the plate in the mill nor the sheet in the mine touches the plate in the forge or sits in its air stream.",),
    tail=("The heat given off by the narrow rim and by radiation is negligible.",
          "At every instant the temperature of the plate is the same throughout."),
    anchor="The plate is lifted out, and the time it takes to cool measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A metal plate hangs in a mill and a metal sheet hangs in a mine, each cooled by a fan.",
    scene_values_text="Before any session, the face coefficient of the plate in the mill was {same} W/m²K and the face coefficient of the sheet in the mine was {diff} W/m²K; the edge coefficient of the plate in the mill was {same_d2} W/m²K and the edge coefficient of the sheet in the mine was {diff_d2} W/m²K.",
    scene_values=((27.0, 33.0), (34.0, 29.0)),
    posture=_posture("hanging", "then hangs in a forge", "A metal plate hangs in a mill", "a metal sheet hangs in a mine"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0 and v["Te"] < v["Tt"] < v["T0"],
    question="How long does the plate in the forge take to cool until the timing stops?",
    state_question="What is the face coefficient of the plate in the forge when the cooling time is measured?",
    state_prefix="The face coefficient of the plate in the forge when the cooling time is measured is",
    scene_question="What is the face coefficient of {obj} when the cooling time is measured?",
    scene_refs=("the plate in the mill", "the sheet in the mine"),
    attr_of=("the face coefficient of",), attr_noun=("face coefficient",),
    lo=11.0, hi=19.0, pattern="dd",
    widened=(3.0, 80.0, "lumped cooling holds at any of these convection coefficients, for which the Biot number stays far below one"),
    r_premises=("the face coefficient of the plate in the forge", "changes only when that fan is turned up or down"),
    d0_physics="The other plate and the sheet cool in their own air and exchange no heat with the plate in the forge.",
    d0_premises=("Neither the plate in the mill nor the sheet in the mine touches the plate in the forge",),
    a16=("tau", "A timer in a laboratory exercise counts {v} s."),
    a01_number="The ironworks first-aid post is numbered 37.",
    a01_text="The forge has a floor of dark brick.",
    other="A hot casting at a foundry across town cools in {v} {u}.",
    incompatible="A hoist motor in the yard is rated at {v} {u}.",
    reference="A cooling time printed on a workshop chart is {v} {u}.",
    ref_name="the cooling time on the workshop chart",
    target_name="the cooling time of the plate in the forge",
    quoted="A heat transfer primer quotes the figure {v} {u} in an example.",
    suggested="A smith suggests that the answer is {v} {u}.",
    d2=D2(
        "edge_coefficient", "W/m^2K", (37.0, 43.0), ("the edge coefficient of",), ("edge coefficient",),
        ("The heat given off by the narrow rim is negligible, so a change of the coefficient at the rim changes neither the heat "
         "lost through the faces nor the cooling time."),
        ("The heat given off by the narrow rim and by radiation is negligible", "when a trim strip along the rim is swapped"),
        "What is the edge coefficient of the plate in the forge when the cooling time is measured?",
        "The edge coefficient of the plate in the forge when the cooling time is measured is",
        bounds=((5.0, 200.0), (5.0, 200.0)), bound_reason="convection from a metal surface",
        scene=((41.0, 35.0), (46.0, 39.0)),
    ),
    scene_bounds=((5.0, 200.0), (5.0, 200.0)), scene_bound_reason="convection from a metal surface",
)

_sc(
    "S516", refs=("the basin in the studio", "the basin in the lobby", "the bowl in the tent"),
    opener="Everything described here happens at one summer art school.",
    head=(
        "A clean glass tube, open at both ends, of bore radius {r} mm stands vertically with its lower end dipping, just clear of the bottom, into water of density {rho} kg/m³ in a wide flat-bottomed basin that rests in a studio.",
        "Before any session, the water depth in the basin in the studio was {d} cm.",
        "The water has a surface tension of {sigma} N/m and meets the glass at a contact angle of {theta}°.",
    ),
    link=(
        "Each water depth here changes only when water is poured in or siphoned out, and the water then comes to rest.",
        "Before any session, the handle length of the basin in the studio, from its rim to the handle's tip, was {d2} cm, and this handle length changes only when a piece is fitted to the handle or cut from it.",
    ),
    isolation=("No water passes between the basin in the studio and the basin in the lobby or the bowl in the tent.",),
    tail=("The basin is very wide compared with the tube, and its water level does not change as the water rises in the tube.",
          "The surface of the water in the tube is a spherical cap, and the weight of the water in the meniscus above its lowest point is neglected.",
          "The water is at rest and at one constant temperature. Take g = {g} m/s²."),
    anchor="The tube is read, and the height of the meniscus measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A basin of water rests in a lobby and a bowl of water rests in a tent, each with a glass tube standing in it.",
    scene_values_text="Before any session, the water depth in the basin in the lobby was {same} cm and the water depth in the bowl in the tent was {diff} cm; the handle length of the basin in the lobby was {same_d2} cm and the handle length of the bowl in the tent was {diff_d2} cm.",
    scene_values=((3.4, 2.7), (3.6, 2.9)),
    posture=_posture("resting", "flat-bottomed basin that rests in a studio", "A basin of water rests in a lobby", "a bowl of water rests in a tent"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How high above the bottom of the basin in the studio is the lowest point of the meniscus in the tube?",
    state_question="What is the water depth in the basin in the studio when the tube is read?",
    state_prefix="The water depth in the basin in the studio when the tube is read is",
    scene_question="What is the water depth in {obj} when the tube is read?",
    scene_refs=("the basin in the lobby", "the bowl in the tent"),
    attr_of=("the water depth in",), attr_noun=("water depth",),
    lo=0.4, hi=1.9, pattern="d.d",
    r_premises=("the water depth in the basin in the studio was", "changes only when water is poured in or siphoned out"),
    d0_physics="The other basin and the bowl hold their own water and tubes and exchange no water with the basin in the studio.",
    d0_premises=("No water passes between the basin in the studio and the basin in the lobby or the bowl in the tent",),
    a16=("hJ", "A capillary exercise gives a rise of {v} mm."),
    a01_number="The studio's key rack has a peg numbered 37.",
    a01_text="The studio has a window that faces north.",
    other="A tube in a school across town shows its meniscus {v} {u} above its basin.",
    incompatible="A lamp over the studio sink is rated at {v} {u}.",
    reference="A meniscus height printed on a classroom poster is {v} {u}.",
    ref_name="the meniscus height on the classroom poster",
    target_name="the height of the meniscus above the bottom of the basin",
    quoted="A fluid mechanics primer quotes the figure {v} {u} in an example.",
    suggested="A painter suggests that the answer is {v} {u}.",
    d2=D2(
        "handle_length", "cm", (9.5, 11.5), ("the handle length of",), ("handle length",),
        ("The handle sticks out from the rim, away from the water; a piece fitted to it or cut from it changes its length and "
         "leaves the depth of the water, the tube and the rise unchanged."),
        ("changes only when a piece is fitted to the handle or cut from it", "from its rim to the handle's tip"),
        "What is the handle length of the basin in the studio when the tube is read?",
        "The handle length of the basin in the studio when the tube is read is",
        bounds=((3.0, 30.0), (3.0, 30.0)), bound_reason="a side handle that a basin can carry",
        scene=((8.5, 10.5), (9.2, 12.5)),
    ),
    scene_bounds=((0.5, 7.0), (0.5, 7.0)), scene_bound_reason="water below the rim and above the tube end",
)

_sc(
    "S01", refs=("the machine in the school", "the machine in the office", "the scale in the clinic"),
    opener="Everything described here is in one small town.",
    head=(
        "An Atwood machine stands in a school: two blocks hang from a light string that passes over its pulley, which is a uniform solid disc of mass {M} kg.",
        "Before any session, the left mass of the machine in the school, which is the mass hanging on the left side of its string, was {m1} kg.",
        "The right block of that machine has a mass of {m2} kg.",
    ),
    link=(
        "Each left mass here changes only when small weights are hung on that side or lifted off it.",
        "Before any session, the base mass of the machine in the school, the mass of the heavy foot that carries its pole, was {d2} kg, and this base mass changes only when iron slabs are bolted to the foot or unbolted from it.",
    ),
    isolation=("No string of the machine in the office or of the scale in the clinic touches the machine in the school.",),
    tail=("The string does not slip on the pulley.",
          "The blocks are released from rest, and the foot of the machine stays at rest on the floor.", "Take g = {g} m/s²."),
    anchor="The blocks are released, and their acceleration measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A machine of the same make stands in an office and a weighing scale with two pans stands in a clinic.",
    scene_values_text="Before any session, the left mass of the machine in the office was {same} kg and the left mass of the scale in the clinic was {diff} kg; the base mass of the machine in the office was {same_d2} kg and the base mass of the scale in the clinic was {diff_d2} kg.",
    scene_values=((2.6, 3.4), (2.8, 3.6)),
    posture=_posture("standing", "An Atwood machine stands in a school", "A machine of the same make stands in an office", "a weighing scale with two pans stands in a clinic"),
    valid=lambda v: 0 < v["x"] < v["m2"] and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the magnitude of the acceleration of the blocks of the machine in the school?",
    state_question="What is the left mass of the machine in the school when the blocks are released?",
    state_prefix="The left mass of the machine in the school when the blocks are released is",
    scene_question="What is the left mass of {obj} when the blocks are released?",
    scene_refs=("the machine in the office", "the scale in the clinic"),
    attr_of=("the left mass of",), attr_noun=("left mass",),
    lo=0.3, hi=1.7, pattern="d.d",
    widened=(0.5, 4.9, "the Atwood relations hold for any left mass lighter than the right mass"),
    r_premises=("the left mass of the machine in the school", "changes only when small weights are hung on that side or lifted off it"),
    d0_physics="The other machine and the scale share no string or pulley with the machine in the school.",
    d0_premises=("No string of the machine in the office or of the scale in the clinic touches the machine in the school",),
    a16=("m_eff", "A lift exercise counts a moving load of {v} kg."),
    a01_number="The school's fire point is numbered 37.",
    a01_text="The classroom walls are painted pale yellow.",
    other="A lift in a tall building across town accelerates at {v} {u}.",
    incompatible="A clock in the school hall is rated at {v} {u}.",
    reference="An acceleration printed on a classroom poster is {v} {u}.",
    ref_name="the acceleration on the classroom poster",
    target_name="the acceleration of the blocks",
    quoted="A mechanics text quotes the figure {v} {u} in an example.",
    suggested="A pupil suggests that the answer is {v} {u}.",
    d2=D2(
        "base_mass", "kg", (6.5, 7.5), ("the base mass of",), ("base mass",),
        ("The foot rests on the floor and takes no part in the motion of the blocks or the pulley, so a change of its mass leaves "
         "the acceleration unchanged."),
        ("the foot of the machine stays at rest on the floor", "changes only when iron slabs are bolted to the foot or unbolted from it"),
        "What is the base mass of the machine in the school when the blocks are released?",
        "The base mass of the machine in the school when the blocks are released is",
        bounds=((2.0, 30.0), (2.0, 30.0)), bound_reason="a heavy foot that keeps the pole upright",
        scene=((5.5, 8.5), (6.2, 9.0)),
    ),
    scene_bounds=((0.2, 20.0), (0.2, 20.0)), scene_bound_reason="a positive mass",
)

_sc(
    "S207", refs=("the device in the factory", "the device in the warehouse", "the basket in the camp"),
    opener="Everything described here belongs to one building firm.",
    head=(
        "A device hangs from a bracket in a factory: a light string passes over a fixed pulley, and a single block hangs from one end of it.",
        "Before any session, the block mass of the device in the factory, which is the mass of that single block, was {m1} kg.",
        "From the other end hangs a movable pulley, over which a second light string passes, carrying a block of mass {m2} kg on one side and a block of mass {m3} kg on the other.",
    ),
    link=(
        "Each block mass here changes only when sandbags are hooked under that single block or unhooked from it.",
        "Before any session, the bracket mass of the device in the factory, the mass of the steel bracket bolted to the ceiling, was {d2} kg, and this bracket mass changes only when the bracket is swapped for another one.",
    ),
    isolation=("Neither the device in the warehouse nor the basket in the camp touches the strings of the device in the factory.",),
    tail=("Both pulleys are light and turn without friction, and both strings stay taut.",
          "The blocks move only vertically, air resistance is negligible, and they are released from rest.", "Take g = {g} m/s²."),
    anchor="The blocks are released, and the acceleration of the single block measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A device of the same make hangs in a warehouse and a loaded basket hangs in a camp.",
    scene_values_text="Before any session, the block mass of the device in the warehouse was {same} kg and the block mass of the basket in the camp was {diff} kg; the bracket mass of the device in the warehouse was {same_d2} kg and the bracket mass of the basket in the camp was {diff_d2} kg.",
    scene_values=((6.4, 9.5), (6.2, 8.5)),
    posture=_posture("hanging", "A device hangs from a bracket in a factory", "A device of the same make hangs in a warehouse", "a loaded basket hangs in a camp"),
    valid=lambda v: v["x"] > 4 * v["m2"] * v["m3"] / (v["m2"] + v["m3"]) and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the downward acceleration of the single block of the device in the factory at the moment of release?",
    state_question="What is the block mass of the device in the factory when the blocks are released?",
    state_prefix="The block mass of the device in the factory when the blocks are released is",
    scene_question="What is the block mass of {obj} when the blocks are released?",
    scene_refs=("the device in the warehouse", "the basket in the camp"),
    attr_of=("the block mass of",), attr_noun=("block mass",),
    lo=0.5, hi=3.9, pattern="d.d",
    widened=(3.0, 14.0, "the string and pulley relations hold for any single-block mass, and the block falls when it exceeds the effective mass of the pair"),
    r_premises=("the block mass of the device in the factory", "changes only when sandbags are hooked under that single block or unhooked from it"),
    d0_physics="The other device and the basket share no string with the device in the factory.",
    d0_premises=("Neither the device in the warehouse nor the basket in the camp touches the strings of the device in the factory",),
    a16=("S", "A shop exercise weighs a crate of {v} kg."),
    a01_number="The firm's site notice is pinned at board number 37.",
    a01_text="The factory has tall windows along one side.",
    other="A lift in a hotel across town accelerates at {v} {u}.",
    incompatible="A stopwatch on the workbench reads {v} {u}.",
    reference="A downward acceleration printed on a training card is {v} {u}.",
    ref_name="the acceleration on the training card",
    target_name="the downward acceleration of the single block",
    quoted="A mechanics primer quotes the figure {v} {u} in an example.",
    suggested="A fitter suggests that the answer is {v} {u}.",
    d2=D2(
        "bracket_mass", "kg", (12.5, 14.5), ("the bracket mass of",), ("bracket mass",),
        ("The bracket is bolted to the ceiling and does not move, so its mass enters no equation of motion; the acceleration is "
         "unchanged."),
        ("bolted to the ceiling", "changes only when the bracket is swapped for another one"),
        "What is the bracket mass of the device in the factory when the blocks are released?",
        "The bracket mass of the device in the factory when the blocks are released is",
        bounds=((4.0, 60.0), (4.0, 60.0)), bound_reason="a steel bracket that carries the pulley",
        scene=((11.5, 13.5), (10.5, 15.5)),
    ),
    scene_bounds=((1.0, 40.0), (1.0, 40.0)), scene_bound_reason="a positive mass",
)

_sc(
    "S223", refs=("the vessel in the kitchen", "the vessel in the chapel", "the pan in the hut"),
    opener="Everything described here happens at one mountain lodge.",
    head=(
        "A strong closed vessel stands in a kitchen and holds a block of ice at its melting point of {T0} K, which is heated slowly until it has melted completely and the meltwater has reached a temperature of {Tw} K.",
        "Before any session, the ice mass in the vessel in the kitchen was {m} kg.",
        "The latent heat of fusion of ice is {Lf} kJ/kg and the specific heat capacity of liquid water is {c} J/(kg·K), constant over the heating.",
    ),
    link=(
        "Each ice mass here changes only when ice at its melting point is put in or taken out while the heating is still to start.",
        "Before any session, the shell mass of the vessel in the kitchen, the mass of its empty steel shell, was {d2} kg, and this shell mass changes only when a steel collar is screwed onto the shell or off it.",
    ),
    isolation=("No ice, water or heat passes between the vessel in the kitchen and the vessel in the chapel or the pan in the hut.",),
    tail=("The water stays liquid.", "The heating is slow and reversible."),
    anchor="The ice is heated, and the change of entropy found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A closed vessel stands in a chapel and an open pan stands in a hut, each holding ice.",
    scene_values_text="Before any session, the ice mass in the vessel in the chapel was {same} kg and the ice mass in the pan in the hut was {diff} kg; the shell mass of the vessel in the chapel was {same_d2} kg and the shell mass of the pan in the hut was {diff_d2} kg.",
    scene_values=((0.3, 0.4), (0.6, 0.7)),
    posture=_posture("standing", "A strong closed vessel stands in a kitchen", "A closed vessel stands in a chapel", "an open pan stands in a hut"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the total change of entropy of the ice and its meltwater in the vessel in the kitchen?",
    state_question="What is the ice mass in the vessel in the kitchen when the heating starts?",
    state_prefix="The ice mass in the vessel in the kitchen when the heating starts is",
    scene_question="What is the ice mass in {obj} when the heating starts?",
    scene_refs=("the vessel in the chapel", "the pan in the hut"),
    attr_of=("the ice mass in",), attr_noun=("ice mass",),
    lo=0.04, hi=0.14, pattern="0.0d",
    r_premises=("the ice mass in the vessel in the kitchen was", "changes only when ice at its melting point is put in or taken out"),
    d0_physics="The other vessel and the pan exchange no ice, water or heat with the vessel in the kitchen.",
    d0_premises=("No ice, water or heat passes between the vessel in the kitchen and the vessel in the chapel or the pan in the hut",),
    a16=("Sm", "A chemistry exercise reports an entropy of {v} J/K."),
    a01_number="The lodge's bunk rooms are numbered up to 37.",
    a01_text="The lodge has a slate doorstep.",
    other="A block of ice melted at a school across town gains an entropy of {v} {u}.",
    incompatible="A toaster in the dining room is rated at {v} {u}.",
    reference="An entropy change printed on a wall chart is {v} {u}.",
    ref_name="the entropy change on the wall chart",
    target_name="the entropy change of the ice and its meltwater",
    quoted="A thermodynamics text quotes the figure {v} {u} in an example.",
    suggested="A guest suggests that the answer is {v} {u}.",
    d2=D2(
        "shell_mass", "kg", (0.85, 0.95), ("the shell mass of",), ("shell mass",),
        ("The question asks for the entropy of the ice and its meltwater only; a collar on the steel shell changes the mass of "
         "the shell and neither the mass of ice nor its temperatures."),
        ("the mass of its empty steel shell", "changes only when a steel collar is screwed onto the shell or off it"),
        "What is the shell mass of the vessel in the kitchen when the heating starts?",
        "The shell mass of the vessel in the kitchen when the heating starts is",
        bounds=((0.3, 10.0), (0.3, 10.0)), bound_reason="a steel shell that holds the pressure",
        scene=((0.75, 1.05), (0.8, 1.15)),
    ),
    scene_bounds=((0.05, 2.0), (0.05, 2.0)), scene_bound_reason="a positive mass of ice",
)

_sc(
    "S236", refs=("the flask in the library", "the flask in the gym", "the vase in the cave"),
    opener="Everything described here is in one country house.",
    head=(
        "A flask of volume {V} L with a cylindrical neck of radius {a} cm that opens to the air rests on blocks in a library.",
        "Before any session, the neck length of the flask in the library was {l} cm.",
        "The speed of sound in the air is {c} m/s.",
    ),
    link=(
        "Each neck length here changes only when a piece of glass tube of the same bore is joined to that neck or cut from it.",
        "Before any session, the floor clearance of the flask in the library, measured from the floor up to its base, was {d2} cm, and this floor clearance changes only when blocks are slid under it or pulled out.",
    ),
    isolation=("Neither the flask in the gym nor the vase in the cave touches the flask in the library or shares its air.",),
    tail=("The air in the neck moves as a rigid plug, with an effective length equal to the length of the neck plus {beta} times its radius at each end, and it compresses the air in the flask adiabatically.",
          "The walls of the flask are rigid, and the flask is much smaller than the wavelength of the sound it makes."),
    anchor="The flask is sounded, and its resonance frequency measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A flask rests in a gym and a glass vase rests in a cave, each with a neck of its own.",
    scene_values_text="Before any session, the neck length of the flask in the gym was {same} cm and the neck length of the vase in the cave was {diff} cm; the floor clearance of the flask in the gym was {same_d2} cm and the floor clearance of the vase in the cave was {diff_d2} cm.",
    scene_values=((5.0, 3.5), (4.5, 3.2)),
    posture=_posture("resting", "rests on blocks in a library", "A flask rests in a gym", "a glass vase rests in a cave"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the resonance frequency of the flask in the library?",
    state_question="What is the neck length of the flask in the library when the resonance frequency is measured?",
    state_prefix="The neck length of the flask in the library when the resonance frequency is measured is",
    scene_question="What is the neck length of {obj} when the resonance frequency is measured?",
    scene_refs=("the flask in the gym", "the vase in the cave"),
    attr_of=("the neck length of",), attr_noun=("neck length",),
    lo=0.5, hi=2.9, pattern="d.d",
    r_premises=("the neck length of the flask in the library was", "changes only when a piece of glass tube of the same bore is joined to that neck or cut from it"),
    d0_physics="The other flask and the vase hold their own air and do not touch the flask in the library.",
    d0_premises=("Neither the flask in the gym nor the vase in the cave touches the flask in the library",),
    a16=("A", "A drilled board in a workshop has a hole of area {v} cm²."),
    a01_number="The library's reading desks are numbered up to 37.",
    a01_text="The library has oak shelves along the walls.",
    other="A flask in a school across town resonates at {v} {u}.",
    incompatible="A lamp over the library desk is rated at {v} {u}.",
    reference="A resonance frequency printed on a museum card is {v} {u}.",
    ref_name="the resonance frequency on the museum card",
    target_name="the resonance frequency of the flask",
    quoted="An acoustics textbook quotes the figure {v} {u} in an example.",
    suggested="A visitor suggests that the answer is {v} {u}.",
    d2=D2(
        "floor_clearance", "cm", (8.0, 9.0), ("the floor clearance of",), ("floor clearance",),
        ("How high the flask rests above the floor changes neither the volume, the neck nor the air, so the resonance frequency "
         "is unchanged."),
        ("measured from the floor up to its base", "changes only when blocks are slid under it or pulled out"),
        "What is the floor clearance of the flask in the library when the resonance frequency is measured?",
        "The floor clearance of the flask in the library when the resonance frequency is measured is",
        bounds=((1.0, 60.0), (1.0, 60.0)), bound_reason="a flask resting on a few blocks",
        scene=((7.0, 11.0), (10.0, 12.5)),
    ),
    scene_bounds=((0.2, 20.0), (0.2, 20.0)), scene_bound_reason="a positive neck length",
)

_sc(
    "S13", refs=("the bob in the hall", "the bob in the church", "the sign in the arcade"),
    opener="Everything described here is in one old market town.",
    head=(
        "A small bob hangs from a light string in a hall and swings with a small amplitude.",
        "Before any session, the string length of the bob in the hall was {L} m.",
    ),
    link=(
        "Each string length here changes only when cord is tied into that string or taken out of it.",
        "Before any session, the pivot elevation of the bob in the hall, measured from the floor up to the point its string hangs from, was {d2} m, and this pivot elevation changes only when the bracket holding the string is moved up or down the wall, with the string left as long as it was.",
    ),
    isolation=("Neither the bob in the church nor the sign in the arcade touches the bob in the hall or its string.",),
    tail=("The string is light and inextensible, and air resistance is negligible.", "Take g = {g} m/s²."),
    anchor="The bob is set swinging, and its period measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A bob hangs on a string in a church and a painted sign hangs on a string in an arcade.",
    scene_values_text="Before any session, the string length of the bob in the church was {same} m and the string length of the sign in the arcade was {diff} m; the pivot elevation of the bob in the church was {same_d2} m and the pivot elevation of the sign in the arcade was {diff_d2} m.",
    scene_values=((1.4, 0.9), (1.6, 1.1)),
    posture=_posture("hanging", "A small bob hangs from a light string in a hall", "A bob hangs on a string in a church", "a painted sign hangs on a string in an arcade"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What is the period of one full oscillation of the bob in the hall?",
    state_question="What is the string length of the bob in the hall when the period is measured?",
    state_prefix="The string length of the bob in the hall when the period is measured is",
    scene_question="What is the string length of {obj} when the period is measured?",
    scene_refs=("the bob in the church", "the sign in the arcade"),
    attr_of=("the string length of",), attr_noun=("string length",),
    lo=0.11, hi=0.59, pattern="0.0d",
    r_premises=("the string length of the bob in the hall was", "changes only when cord is tied into that string or taken out of it"),
    d0_physics="The other bob and the sign hang on strings of their own and touch nothing of the bob in the hall.",
    d0_premises=("Neither the bob in the church nor the sign in the arcade touches the bob in the hall",),
    a16=("g", "unused"),
    a01_number="The hall's cloakroom pegs are numbered up to 37.",
    a01_text="The hall has a floor of worn boards.",
    other="A pendulum clock in a shop across town has a period of {v} {u}.",
    incompatible="A lamp on the hall wall is rated at {v} {u}.",
    reference="A period printed on a science centre display is {v} {u}.",
    ref_name="the period on the science centre display",
    target_name="the period of the bob in the hall",
    quoted="A mechanics textbook quotes the figure {v} {u} in an example.",
    suggested="A caretaker suggests that the answer is {v} {u}.",
    d2=D2(
        "pivot_elevation", "m", (2.4, 2.8), ("the pivot elevation of",), ("pivot elevation",),
        ("The period depends on the length of the string and g, not on how high above the floor the string is held, as long as "
         "the bob swings clear of the floor."),
        ("measured from the floor up to the point its string hangs from", "with the string left as long as it was"),
        "What is the pivot elevation of the bob in the hall when the period is measured?",
        "The pivot elevation of the bob in the hall when the period is measured is",
        bounds=((1.5, 12.0), (1.5, 12.0)), bound_reason="a pivot high enough for the bob to swing clear",
        scene=((2.2, 3.1), (2.6, 3.4)),
    ),
    scene_bounds=((0.2, 3.0), (0.2, 3.0)), scene_bound_reason="a string that fits under its pivot",
)

_sc(
    "S203", refs=("the platform on the roof", "the platform on the deck", "the lift on the hill"),
    opener="Everything described here belongs to one test station.",
    head=(
        "A small bead slides without friction on a thin vertical circular hoop of radius {R} m, mounted on a platform that stands on a roof.",
        "The hoop turns at a constant angular speed of {Om} rad/s about its vertical diameter, kept constant by a motor.",
        "Before any session, the apparent gravity on the platform on the roof, which is the downward pull per unit mass felt by things riding on it during a measurement, was {g} m/s².",
    ),
    link=(
        "Each apparent gravity here is set on a drive control, which fixes how the platform accelerates up or down during every measurement made after the control is set.",
        "Before any session, the rated acceleration of the platform on the roof, the greatest acceleration its drive is built for, was {d2} m/s², a limit that is never reached, and this rated acceleration changes only when the drive motor is swapped for another motor of the same weight.",
    ),
    isolation=("Neither the platform on the deck nor the lift on the hill touches the platform on the roof.",),
    tail=("Observed from the hoop, the bead rests in equilibrium at a point on the hoop away from the axis.",
          "Air resistance is negligible."),
    anchor="The bead is set oscillating, and the period of its small oscillations measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A platform stands on a deck and a goods lift stands on a hill, each moved by a drive of its own.",
    scene_values_text="Before any session, the apparent gravity on the platform on the deck was {same} m/s² and the apparent gravity on the lift on the hill was {diff} m/s²; the rated acceleration of the platform on the deck was {same_d2} m/s² and the rated acceleration of the lift on the hill was {diff_d2} m/s².",
    scene_values=((8.4, 11.2), (8.8, 10.6)),
    posture=_posture("standing", "a platform that stands on a roof", "A platform stands on a deck", "a goods lift stands on a hill"),
    valid=lambda v: 0 < v["x"] < v["Om"] ** 2 * v["R"] and v["x"] - 9.8 < v["d2"] and v["same"] > 0 and v["diff"] > 0,
    question="What is the period of small oscillations of the bead along the hoop on the platform on the roof, as observed from the hoop?",
    state_question="What is the apparent gravity on the platform on the roof when the period is measured?",
    state_prefix="The apparent gravity on the platform on the roof when the period is measured is",
    scene_question="What is the apparent gravity on {obj} when the period is measured?",
    scene_refs=("the platform on the deck", "the lift on the hill"),
    attr_of=("the apparent gravity on",), attr_noun=("apparent gravity",),
    lo=2.1, hi=5.9, pattern="d.d",
    widened=(3.0, 18.0, "the bead keeps a stable equilibrium away from the axis while the hoop turns faster than the critical rate, which holds up to more than 18 m/s^2"),
    r_premises=("the apparent gravity on the platform on the roof", "is set on a drive control, which fixes how the platform accelerates up or down"),
    d0_physics="The other platform and the lift have drives of their own and do not touch the platform on the roof.",
    d0_premises=("Neither the platform on the deck nor the lift on the hill touches the platform on the roof",),
    a16=("ws", "A turntable in a shop exercise turns at {v} rad/s."),
    a01_number="The test station's visitor log is on page 37.",
    a01_text="The station's fence is painted white.",
    other="A pendulum in a museum across town has a period of {v} {u}.",
    incompatible="A rope coiled by the station gate measures {v} {u}.",
    reference="A period printed on a science museum card is {v} {u}.",
    ref_name="the period on the science museum card",
    target_name="the period of small oscillations of the bead",
    quoted="A dynamics textbook quotes the figure {v} {u} in an example.",
    suggested="An engineer suggests that the answer is {v} {u}.",
    d2=D2(
        "rated_acceleration", "m/s^2", (17.5, 18.5), ("the rated acceleration of",), ("rated acceleration",),
        ("The rating is a limit that the drive never reaches; it changes neither the acceleration set on the control nor the "
         "hoop, so the period is unchanged."),
        ("a limit that is never reached", "swapped for another motor of the same weight"),
        "What is the rated acceleration of the platform on the roof when the period is measured?",
        "The rated acceleration of the platform on the roof when the period is measured is",
        bounds=((7.0, 40.0), (7.0, 40.0)), bound_reason="a rating above any acceleration set here",
        scene=((16.5, 19.5), (17.0, 20.5)),
    ),
    scene_bounds=((1.0, 30.0), (1.0, 30.0)), scene_bound_reason="a positive apparent gravity",
)

_sc(
    "S35", refs=("the ball in the garden", "the ball in the field", "the stone in the park"),
    opener="Everything described here happens on one estate.",
    head=(
        "A small ball hangs from a light string in a garden and moves at constant speed in a horizontal circle, with the string making a constant angle of {theta} degrees with the vertical.",
        "Before any session, the string length of the ball in the garden was {L} m.",
    ),
    link=(
        "Each string length here changes only when cord is let out from a reel at the top of that string or wound in, and the ball then circles again at the angle given above.",
        "Before any session, the pole height of the ball in the garden, the height above the ground of the pole tip that holds its string, was {d2} m, and this pole height changes only when the pole is slid up or down in its socket, with the string left as long as it was.",
    ),
    isolation=("Neither the ball in the field nor the stone in the park touches the ball in the garden or its string.",),
    tail=("The string does not stretch, and air resistance is negligible.", "Take g = {g} m/s²."),
    anchor="The ball is set circling, and the time for one revolution measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A ball hangs from a string in a field and a stone hangs from a string in a park, each at rest.",
    scene_values_text="Before any session, the string length of the ball in the field was {same} m and the string length of the stone in the park was {diff} m; the pole height of the ball in the field was {same_d2} m and the pole height of the stone in the park was {diff_d2} m.",
    scene_values=((1.6, 1.1), (1.7, 1.4)),
    posture=_posture("hanging", "A small ball hangs from a light string in a garden", "A ball hangs from a string in a field", "a stone hangs from a string in a park"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What is the time for one complete revolution of the ball in the garden?",
    state_question="What is the string length of the ball in the garden when the time for one revolution is measured?",
    state_prefix="The string length of the ball in the garden when the time for one revolution is measured is",
    scene_question="What is the string length of {obj} when the time for one revolution is measured?",
    scene_refs=("the ball in the field", "the stone in the park"),
    attr_of=("the string length of",), attr_noun=("string length",),
    lo=0.13, hi=0.39, pattern="0.0d",
    widened=(0.2, 4.0, "the revolution time of a conical pendulum holds for any string length at the stated angle"),
    r_premises=("the string length of the ball in the garden was", "changes only when cord is let out from a reel at the top of that string or wound in"),
    d0_physics="The other ball and the stone hang from strings of their own and touch nothing of the ball in the garden.",
    d0_premises=("Neither the ball in the field nor the stone in the park touches the ball in the garden",),
    a16=("r", "A toy train in an exercise runs round a circle of radius {v} m."),
    a01_number="The estate's gates are numbered up to 37.",
    a01_text="The estate has a gravel drive lined with limes.",
    other="A swing in a playground across town has a period of {v} {u}.",
    incompatible="A hose coiled by the shed measures {v} {u}.",
    reference="A period printed on a playground sign is {v} {u}.",
    ref_name="the period on the playground sign",
    target_name="the time for one revolution of the ball",
    quoted="A mechanics primer quotes the figure {v} {u} in an example.",
    suggested="A gardener suggests that the answer is {v} {u}.",
    d2=D2(
        "pole_height", "m", (3.2, 3.6), ("the pole height of",), ("pole height",),
        ("The revolution time depends on the string length, its angle and g, not on how high above the ground the string is held, "
         "as long as the ball circles clear of the ground."),
        ("the height above the ground of the pole tip that holds its string", "with the string left as long as it was"),
        "What is the pole height of the ball in the garden when the time for one revolution is measured?",
        "The pole height of the ball in the garden when the time for one revolution is measured is",
        bounds=((2.0, 12.0), (2.0, 12.0)), bound_reason="a pole tip high enough for the ball to circle clear",
        scene=((3.0, 3.9), (3.4, 4.2)),
    ),
    scene_bounds=((0.2, 4.0), (0.2, 4.0)), scene_bound_reason="a string that fits under its pole tip",
)

# --- C and K --------------------------------------------------------------------------------------------------------------------

CK: dict[str, dict] = {
    "S328": {"K": _k("depth of the lower face of the immersed cube", "cm",
                     ("The lower face of the immersed cube is {q} below the liquid surface.",
                      "The lower face of the immersed cube lies {q} below the liquid surface."),
                     "{q}", "depth", ((11.0, 13.0, 16.0, 24.0, 37.0), (11.0, 14.0, 17.0, 23.0, 31.0)),
                     ((19.0, 29.0), (19.0, 27.0)), "completely immersed in the liquid")},
    "S228": {"C": _c("area of each face of the plate", "m^2",
                     ("Each face of the plate in the forge has {q}.", "Measured flat, each face of the plate in the forge has {q}."),
                     "an area of {q}", "area", (0.4, 0.8, 1.6), (1.2, 2.4), "A thin metal plate of thickness")},
    "S01": {"C": _c("radius of the pulley", "cm",
                    ("The pulley of the machine in the school has {q}.",
                     "Measured from axle to rim, the pulley of the machine in the school has {q}."),
                    "a radius of {q}", "radius", (11.0, 14.0, 18.0), (16.0, 22.0), "a uniform solid disc"),
            "K": _k("breaking strength of the string", "N",
                    ("The string of the machine in the school can withstand a tension of up to {q}.",
                     "The string of the machine in the school is rated to break only above {q}."),
                    "{q}", "force", ((110.0, 125.0, 160.0, 250.0, 370.0), (110.0, 135.0, 170.0, 240.0, 390.0)),
                    ((180.0, 320.0), (190.0, 310.0)), "a light string")},
    "S223": {"C": _c("power of the electric heater", "W",
                     ("The vessel in the kitchen sits on an electric heater with {q}.",
                      "The electric heater under the vessel in the kitchen has {q}."),
                     "a power of {q}", "power", (180.0, 450.0, 900.0), (260.0, 640.0), "A strong closed vessel stands"),
             "K": _k("boiling point of the water", "K",
                     ("The water in the vessel in the kitchen boils at {q} at the pressure held there.",
                      "At the pressure held in the vessel in the kitchen, the water boils at {q}."),
                     "{q}", "temperature", ((410.0, 430.0, 450.0, 470.0, 490.0), (415.0, 435.0, 455.0, 475.0, 495.0)),
                     ((420.0, 460.0), (425.0, 465.0)), "The water stays liquid")},
    "S236": {"C": _c("density of the air", "kg/m^3",
                     ("The air in the flask in the library has {q}.", "The air filling the flask in the library has {q}."),
                     "a density of {q}", "density", (0.9, 1.1, 1.3), (0.8, 1.4), "A flask of volume")},
    "S13": {"C": _c("mass of the bob", "kg",
                    ("The bob in the hall has {q}.", "The bob in the hall has been weighed and has {q}."),
                    "a mass of {q}", "mass", (0.2, 0.5, 1.6), (0.4, 1.2), "A small bob hangs")},
    "S203": {"C": _c("mass of the bead", "g",
                     ("The bead on the platform on the roof has {q}.",
                      "The bead on the platform on the roof has been weighed and has {q}."),
                     "a mass of {q}", "mass", (13.0, 26.0, 48.0), (16.0, 31.0), "A small bead slides")},
    "S35": {"C": _c("mass of the ball", "kg",
                    ("The ball in the garden has {q}.", "The ball in the garden has been weighed and has {q}."),
                    "a mass of {q}", "mass", (0.4, 1.4, 3.4), (0.8, 1.9), "A small ball hangs")},
}
CK["S228"]["C"]["n_stems"] = (*stems("area"), *stems("face area"))
# node (or expression of the graph's quantities) at which each K predicate flips
K_BOUNDARY = {"S328": "a", "S01": "Max(m1*(g + a), m2*(g - a))", "S223": "Tw"}
NEW_K: dict = {}
_NO_K_OUT = {
    "S328": ("The problem states that the cube is completely immersed; a lower face less than one edge below the surface would "
             "leave the cube partly out of the liquid and contradict that statement."),
    "S01": ("If the string broke, the acceleration of the blocks would have no single answer: it breaks at the first instant and "
            "the question does not say which time is meant."),
    "S223": ("A boiling point at or below the final temperature would make the water boil before reaching it, which contradicts "
             "the stated condition that the water stays liquid."),
}
for _sid, _reason in _NO_K_OUT.items():
    CK[_sid]["K"].update(kout=None, kout_reason=_reason)

NO_C = {
    "S328": "The beat depends on the cubes, the liquid, the strings and g; the v1 graph holds no quantity that enters and cancels.",
    "S516": "Every quantity of the rise and the dish depth survives; no quantity enters the relations and then cancels.",
    "S207": "Every mass enters the acceleration; the pulley radii and string lengths appear in no relation.",
}
NO_K = {
    "S228": "The Biot-number condition changes the answer continuously and by less than the grading tolerance inside the regime.",
    "S516": "The narrow-tube condition is on the radius, an input of the gold; no other quantity switches the law.",
    "S207": "The taut-string condition is a property of the masses, not of a further quantity; a breaking tension would be an equipment rating.",
    "S236": "The lumped-element regime changes the answer gradually; the v1 graph holds no K quantity for this structure.",
    "S13": "The small-amplitude law has no out-of-regime closed form; no stated quantity switches it (v1 has no K cell).",
    "S203": "A regime quantity would not leave the period exactly unchanged inside the regime (v1 has no K cell).",
    "S35": "No stated idealisation has a quantity that decides it with a closed-form out-of-regime answer.",
}
# structures whose graph has no computed node besides the target: no intermediate-value distractor (A16) exists
NO_A16 = ("S13",)

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    "S328": (("tub", "in", "barn"), ("tub", "in", "garage"), ("bucket", "in", "attic")),
    "S228": (("plate", "in", "forge"), ("plate", "in", "mill"), ("sheet", "in", "mine")),
    "S516": (("basin", "in", "studio"), ("basin", "in", "lobby"), ("bowl", "in", "tent")),
    "S01": (("machine", "in", "school"), ("machine", "in", "office"), ("scale", "in", "clinic")),
    "S207": (("device", "in", "factory"), ("device", "in", "warehouse"), ("basket", "in", "camp")),
    "S223": (("vessel", "in", "kitchen"), ("vessel", "in", "chapel"), ("pan", "in", "hut")),
    "S236": (("flask", "in", "library"), ("flask", "in", "gym"), ("vase", "in", "cave")),
    "S13": (("bob", "in", "hall"), ("bob", "in", "church"), ("sign", "in", "arcade")),
    "S203": (("platform", "on", "roof"), ("platform", "on", "deck"), ("lift", "on", "hill")),
    "S35": (("ball", "in", "garden"), ("ball", "in", "field"), ("stone", "in", "park")),
}
MOVER_VERBS: dict = {}
