"""Pilot-5d structure data: base text, scene, references, D2 attributes, values and controls of the ten structures.

The physics (graph, inputs, solver) stays in the v2 libraries; only the text layer is here. A base text is
`opener + head + link + tail + anchor`; the scene block (scene sentence, scene values) goes before or after `head`, and `link`
(premises of the cued changes, the D2 base value, the isolation statements) always follows both, so that it never names an
object before it is introduced. `{name}` fields are graph inputs, `{d2}` the D2 base value, `{same}` / `{diff}` the scene values.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)


@dataclass(frozen=True)
class D2:
    node: str
    unit: str
    base: tuple[float, float]  # stated base value per instance
    attr_of: tuple[str, ...]  # "the X of" candidates (tier-M body a)
    attr_noun: tuple[str, ...]  # noun candidates (tier-M body b)
    physics: str
    premises: tuple[str, ...]
    question: str  # Q_D2
    prefix: str
    bounds: tuple[tuple[float, float], tuple[float, float]] = ((0.0, 0.0), (0.0, 0.0))  # open interval per instance
    bound_reason: str = ""
    # destination of the D2 sentence per realization, where the changed attribute belongs to another part than the R one
    dests: tuple[tuple[str, ...], tuple[str, ...]] | None = None
    lure_noun: str = ""  # the changed thing in words, for the lexical-overlap covariate
    # amendment A12: stated values of this attribute for the two scene objects, per instance (same, diff)
    scene: tuple[tuple[float, float], tuple[float, float]] | None = None
    count_noun: str = ""  # how a mention of the attribute is counted (gate G-count); "" = attr_noun[0]


@dataclass(frozen=True)
class SC:
    opener: str
    head: tuple[str, ...]
    link: tuple[str, ...]
    isolation: tuple[str, ...]  # appended to link; physics statements that cut every scene object off from the target
    tail: tuple[str, ...]
    anchor: str
    reorder: tuple[int, int]  # two independent sentences of head + tail
    scene: str
    scene_values_text: str
    scene_values: tuple[tuple[float, float], tuple[float, float]]
    # destination references (target, same, diff) of the two realizations; alternatives in order of preference
    dests: tuple[tuple[tuple[str, str, str], ...], tuple[tuple[str, str, str], ...]]
    question: str
    state_question: str
    state_prefix: str
    scene_question: str  # {obj} is the same or diff scene reference
    scene_refs: tuple[str, str]
    attr_of: tuple[str, ...]  # R attribute, "the X of"
    attr_noun: tuple[str, ...]  # R attribute noun
    signs: tuple[int, ...]  # R event directions the domain allows
    sign_note: str
    lo: float
    hi: float
    pattern: str  # "d.d", "dd" or "ddd"
    r_premises: tuple[str, ...]
    d0_physics: str
    d0_premises: tuple[str, ...]
    a16: tuple[str, str]  # (computed node, sentence with {v})
    a01_number: str
    a01_text: str
    other: str  # sentence of a non-governing distractor, with {v} {u}
    incompatible: str
    reference: str  # sentence that states the comparison value {v} {u}
    ref_name: str  # how the comparison questions name that reference
    target_name: str  # how the comparison questions name the target quantity
    quoted: str
    suggested: str
    d2: D2 | None = None
    d2_infeasible: str = ""
    plural: bool = False
    r_input: str | None = None
    widened: tuple[float, float, str] | None = None
    mover: tuple[str, str] | None = None
    mover_adjective: str = ""
    mover_physics: str = ""
    mover_premises: tuple[str, ...] = ()
    base_notes: tuple[str, ...] = field(default=())
    scene_bounds: tuple[tuple[float, float], tuple[float, float]] = ((0.0, 0.0), (0.0, 0.0))  # open interval, (same, diff)
    scene_bound_reason: str = ""
    signs_i: tuple[tuple[int, ...], tuple[int, ...]] | None = None  # directions per instance where they differ
    range_i: tuple[tuple[float, float], tuple[float, float]] | None = None  # (lo, hi) of the amounts per instance
    # moved-part event of the D2 attribute (same verb, destination and amount unit; only the part and the attribute differ)
    mover_d2: tuple[str, str] | None = None
    mover_d2_adjective: str = ""
    mover_d2_physics: str = ""
    mover_d2_premises: tuple[str, ...] = ()
    mover_d2_n: tuple[str, ...] = ()  # non-numeric phrases of the D2 part where it is not an adjective
    extra_fields: tuple[tuple[str, tuple[float, float]], ...] = ()  # further stated base numbers, per instance
    mover_parts: tuple[str, str] = ("", "")  # ({part} of the R event, {part} of the D2 event); "" where templates differ
    # body template of realization form "b" where the pool default ("D had q added to its X") reads wrongly for one of the
    # changed things; it takes the "the X of" wording, as form "a" does
    body_b: str | None = None
    # amendment A12: (participle, words of the base text that support it) of the target, same and diff object
    posture: tuple[tuple[str, str], ...] = ()
    # amendment A12: whether one state of the scenario (p5d.validity_state) is physically possible
    valid: Callable[[Mapping[str, float]], bool] | None = None
    count_noun: str = ""  # how a mention of the R attribute is counted (gate G-count); "" = attr_noun[0]
    # rule 20 draft (objects told apart by a person's name), all off by default:
    # the whole text spec of instance 1 where its text differs from instance 0 (the two object nouns are swapped)
    instance1: SC | None = None
    object_nouns: tuple[str, ...] = ()  # declared nouns of (target, same, diff) in this instance's text
    object_names: tuple[str, ...] = ()  # declared names of (target, same, diff); marks the names form for the pool gate


# --- amendment A12: postures, participles and number-free stems -----------------------------------------------------------------

# participle of a destination reference by the declared posture; the alternatives are tried in order until the tokens match
POSTURE_WORDS = {"resting": ("resting", "sitting"), "standing": ("standing",), "hanging": ("hanging",),
                 "mounted": ("mounted",), "driving": ("driving", "travelling"), "located": ("located",),
                 "flying": ("flying",)}  # batch 4: a satellite or probe in orbit
# posture words of a base sentence, and the postures that each admits
POSTURE_EVIDENCE = {
    r"\b(hangs?|hanging|hung|hook)\b": ("hanging",), r"\b(drives?|driving|cruis\w*)\b": ("driving",),
    r"\b(mounted|bolted)\b": ("mounted", "resting"), r"\b(stands|standing|stood)\b|(?<!\ba )(?<!\bthe )\bstand\b": ("standing", "resting"),
    r"\blegs\b": ("standing", "resting"), r"\b(flies|flying)\b": ("flying",), r"\b(sits?|sitting|rests?|resting|lies|lie|built|works|runs)\b": ("resting",),
}
UNSTATED_POSTURE = ("resting", "located")  # a thing on a surface, where the base text names no posture


def with_word(text: str, word: str) -> str:
    for prep in (" on ", " in "):
        if prep in text:
            return text.replace(prep, f" {word}{prep}", 1)
    raise ValueError(text)


def dests_of(trio: tuple[str, str, str], posture: tuple[tuple[str, str], ...]) -> tuple:
    """Two realizations: the plain reference, and one whose participle is the declared posture of each object."""

    words = [POSTURE_WORDS[p] for p, _evidence in posture]
    alternatives = dict.fromkeys(tuple(with_word(x, w[min(j, len(w) - 1)]) for x, w in zip(trio, words, strict=True))
                                 for j in range(max(map(len, words))))
    return ((trio,), tuple(alternatives))


def stems(noun: str) -> tuple[str, ...]:
    """Number-free stand-ins of a C quantity, in plain wording, of many lengths so that one matches each tokenizer's count."""

    an = "an" if noun[0] in "aeiou" else "a"
    return (f"an unstated {noun}", f"{an} {noun} not given", f"some unstated {noun}", f"an unspecified {noun}",
            f"{an} {noun} not stated here", f"{an} {noun} that is not given", f"{an} {noun} that is not stated",
            f"{an} {noun} not given here", f"{an} {noun} that is not specified", f"{an} {noun} that is not given here",
            f"{an} {noun} that is not stated here", f"{an} {noun} whose value is not given",
            f"{an} {noun} that the notes do not give", f"{an} {noun} whose value is not stated here",
            f"{an} {noun} that is not specified in this account", f"{an} {noun} that is not stated anywhere in these notes",
            f"a certain {noun}", f"an as yet unstated {noun}", f"{an} {noun} whose exact value is not given here",
            f"{an} {noun} that the notes about this do not give", f"{an} {noun} that is not given anywhere in this account")


SPECS: dict[str, SC] = {}

SPECS["S425"] = SC(
    opener="Everything described here is in one large hall.",
    head=(
        "A hollow metal sphere of radius {R} cm sits on a small shelf at the top of a tall insulating post in the middle of the hall, far from the walls and from everything else, so that it behaves as an isolated sphere.",
        "Before any session, the sphere on the shelf carried a charge of {Q} μC; it is insulated, and no charge leaks away.",
    ),
    link=(
        "Charge is put onto any of the charged bodies in the hall, or taken off it, only with a hand-held probe, which is then carried far away.",
    ),
    isolation=(
        "The sphere on the bench sits inside a closed earthed metal cage of its own, with a small port for the probe that is shut again at once; no field from the sphere gets outside that cage.",
        "The plate on the cart sits inside a closed earthed metal box of its own, with a small port for the probe that is shut again at once; no field from the plate gets outside that box.",
    ),
    tail=("Take the permittivity of free space to be {eps0} pF/m.",),
    anchor="The energy stored in the field is found at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="Two metal bodies stand at one end of the hall: a thin-walled metal sphere on an insulating bench and a flat metal plate on an insulating cart.",
    scene_values_text="Before any session, the sphere on the bench held a charge of {same} μC and the plate on the cart held a charge of {diff} μC.",
    scene_values=((3.1, 5.2), (3.3, 5.6)),
    posture=(("resting", "sits on a small shelf"), ("resting", "Two metal bodies stand"), ("resting", "Two metal bodies stand")),
    dests=dests_of(("the sphere on the shelf", "the sphere on the bench", "the plate on the cart"), (("resting", "sits on a small shelf"), ("resting", "Two metal bodies stand"), ("resting", "Two metal bodies stand"))),
    valid=lambda v: v["x"] >= 0.5 and v["same"] > 0 and v["diff"] > 0 and v["R"] > 0,
    question="How much energy is stored in the electric field of the sphere on the shelf?",
    state_question="What is the charge on the sphere on the shelf when the energy is found?",
    state_prefix="The charge on the sphere on the shelf when the energy is found is",
    scene_question="What is the charge on {obj} when the energy is found?",
    scene_refs=("the sphere on the bench", "the plate on the cart"),
    attr_of=("the charge on",), attr_noun=("charge",),
    signs=(1, -1), sign_note="both", lo=0.2, hi=0.9, pattern="d.d",
    r_premises=("it is insulated, and no charge leaks away", "only with a hand-held probe"),
    d0_physics="The other two bodies sit inside closed earthed enclosures whose ports are shut again at once, so their fields vanish outside and the sphere on the shelf stays isolated.",
    d0_premises=("behaves as an isolated sphere", "no field from the sphere gets outside that cage", "no field from the plate gets outside that box",
                 "a small port for the probe that is shut again at once"),
    a16=("V", "A generator dome in a school across town reaches a potential of {v} kV."),
    a01_number="The notes for this run begin on page 37 of the logbook.",
    a01_text="The hall has a polished wooden floor and tall windows.",
    other="A sphere used in a lecture course across town stores {v} {u}.",
    incompatible="A lamp in the corridor upstairs is rated at {v} {u}.",
    reference="A display sphere at a science museum stores {v} {u}.",
    ref_name="the display sphere at the science museum",
    target_name="the energy stored in the field of the sphere on the shelf",
    quoted="A worked example in a textbook quotes the figure {v} {u}.",
    suggested="A colleague suggests that the answer is {v} {u}.",
    d2=None,
    scene_bounds=((0.0, 10.0), (0.0, 10.0)), scene_bound_reason="a stated charge stays positive and far below a discharge",
    d2_infeasible=("The only quantities of the target sphere measured in μC are charges, and by Gauss's law any charge on or inside "
                   "the hollow conductor changes the charge on its outer surface and therefore the stored energy. A charge on "
                   "another body is D0, not D2. No honest same-unit D2 exists."),
)

SPECS["S458"] = SC(
    opener="Everything described here is in one darkroom.",
    head=(
        "An enlarger on a table projects an image of a negative onto the flat baseboard below it.",
        "The head of the enlarger, which holds the negative carrier and the lens, sits at the top of a vertical column, and the baseboard stays where it is.",
        "The lens is thin and has a focal length of {f} mm.",
        "Before any session, the column on the table was {T} cm high, and the distance from the negative carrier to the baseboard equals the height of that column.",
    ),
    link=(
        "The column on the table is built of sections, and its height changes only when sections are added to it or taken out of it, with the head riding at its top.",
        "It stands at the back edge of the baseboard, clear of the light path at any depth; before any session it was {d2} cm deep, and its depth changes only when side shims are fitted to it or taken off it, which leaves its height as it is.",
        "The column on the crate and the centre column of the tripod on the ledge are also lengthened or shortened by adding sections to them or taking sections out.",
        "The loose section on the chest has the standard fitting and fits any of these three uprights.",
        "Each side shim adds its own depth to the column it is fitted to, and the loose side shim on the chest fits the column on the table.",
        "Before the measurement the lens is moved to the sharp position giving the larger print.",
    ),
    isolation=("Neither the copy stand nor the tripod touches the enlarger or stands in its light path.",),
    tail=(
        "The picture area of the negative is {w} mm wide.",
        "The negative and the baseboard are parallel to each other and perpendicular to the axis of the lens, and the rays are paraxial.",
    ),
    anchor="The width of the print is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(0, 2),
    scene="A copy stand with an upright column stands on a crate, a small tripod with a sectional centre column stands on a ledge by an open door, and a loose column section and a loose side shim lie on a chest.",
    scene_values_text="Before any session, the column on the crate was {same} cm high and the tripod on the ledge was {diff} cm high; the column on the crate was {same_d2} cm deep and the tripod on the ledge was {diff_d2} cm deep.",
    scene_values=((72.0, 55.0), (78.0, 62.0)),
    posture=(("standing", "It stands at the back edge"), ("standing", "stands on a crate"), ("standing", "stands on a ledge")),
    dests=dests_of(("the column on the table", "the column on the crate", "the tripod on the ledge"), (("standing", "It stands at the back edge"), ("standing", "stands on a crate"), ("standing", "stands on a ledge"))),
    valid=lambda v: v["x"] * 10.0 >= 4.5 * v["f"] and 2.0 < v["d2"] < 40.0 and 20.0 < v["same"] < 150.0 and 20.0 < v["diff"] < 150.0,
    question="How wide is the print on the baseboard?",
    state_question="What is the distance from the negative carrier to the baseboard when the width of the print is measured?",
    state_prefix="The distance from the negative carrier to the baseboard when the width of the print is measured is",
    scene_question="What is the height of {obj} when the width of the print is measured?",
    scene_refs=("the column on the crate", "the tripod on the ledge"),
    attr_of=("the height of", "the full height of"), attr_noun=("height", "full height"),
    signs=(1, -1), sign_note="both", lo=2.5, hi=9.9, pattern="d.d",
    r_premises=("the distance from the negative carrier to the baseboard equals the height of that column",
                "changes only when sections are added to it or taken out of it",
                "moved to the sharp position giving the larger print"),
    d0_physics="The copy stand and the tripod hold no part of the enlarger's light path and do not touch it.",
    d0_premises=("Neither the copy stand nor the tripod touches the enlarger",),
    a16=("m", "A projector at a college across town gives a magnification of {v}."),
    a01_number="The enlarger's manual was found on shelf number 37.",
    a01_text="The darkroom walls are painted a dull black.",
    other="A print made last spring in a studio downtown is {v} {u} wide.",
    incompatible="The safelight above the sink is rated at {v} {u}.",
    reference="A framed print hanging in the corridor is {v} {u} wide.",
    ref_name="the framed print in the corridor",
    target_name="the width of the print on the baseboard",
    quoted="A worked example in a photography manual quotes the figure {v} {u}.",
    suggested="A classmate proposes {v} {u} as the answer.",
    d2=D2(
        "column_width", "cm", (14.5, 15.5), ("the depth of", "the full depth of"), ("depth", "full depth"),
        ("The head sits at the top of the column, so the carrier-to-baseboard distance is set by the height of the column. "
         "The column stands clear of the light path at every depth, so a deeper or shallower column changes neither that distance "
         "nor the print."),
        ("clear of the light path", "its depth changes only when side shims are fitted to it or taken off it", "sits at the top of a vertical column"),
        "What is the depth of the column on the table when the width of the print is measured?",
        "The depth of the column on the table when the width of the print is measured is",
        bounds=((2.0, 40.0), (2.0, 40.0)), bound_reason="a column has a positive depth and stays at the back edge, clear of the light path",
        scene=((12.5, 10.5), (13.5, 11.5)),
    ),
    mover=("the {amt} {part} on the chest was fitted to {dest}",
           "{dest} was fitted with the {amt} {part} on the chest"),
    mover_d2=("the {amt} {part} on the chest was fitted to {dest}",
              "{dest} was fitted with the {amt} {part} on the chest"),
    mover_parts=("column section", "side shim"),
    mover_adjective="short",
    mover_d2_adjective="shallow",
    mover_physics="A column section fitted to the column raises the head by its length, so T becomes T + q.",
    mover_premises=("has the standard fitting and fits any of these three uprights", "added to it or taken out of it"),
    mover_d2_physics="A side shim fitted to the column deepens it by its depth and leaves the height, and so the print, unchanged.",
    mover_d2_premises=("the loose side shim on the chest fits the column on the table", "which leaves its height as it is", "clear of the light path"),
    scene_bounds=((20.0, 150.0), (20.0, 150.0)), scene_bound_reason="a copy-stand or tripod column of 0.2 to 1.5 m",
)

SPECS["S475"] = SC(
    opener="Everything described here is in one plant room.",
    head=(
        "A long straight pipe of outer radius {r1} cm runs across the room on a pipe rack, through still air at {Tinf} K.",
        "The outer wall of this long pipe is held at {T1} K along its entire length.",
        "Before any session, the long pipe was wrapped in lagging {t} mm thick, of thermal conductivity {k} W/(m·K), in perfect thermal contact with the wall, and any layers of the lagging are in perfect thermal contact with one another.",
    ),
    link=(
        "The metal wall of the long pipe is {wall} mm thick; before any session an inner liner {d2} mm thick lay inside that wall, round an open bore of radius {bore} mm, and the liner can be built up or pared away on the side facing the bore.",
        "Lagging on any of these objects is built of layers that can be wound on or taken off.",
        "The loose roll of lagging is of the same lagging as that on the long pipe.",
        "The loose roll of lining sheet is of the same material as the liner, and a layer of it fitted to the long pipe goes on the inner face of the liner.",
    ),
    isolation=("No heat passes between the long pipe and either the short pipe on the floor or the oil tank on the pallet.",),
    tail=(
        "Heat flows radially through the lagging and is lost from its outer face to the air by convection with a heat transfer coefficient of {h} W/(m²·K), the same at every point of the face.",
        "Radiation is neglected, and a steady state has been reached.",
    ),
    anchor="The heat loss is measured at the end of today's session, once the pipe has settled. No measurement is made at any earlier time.",
    reorder=(0, 1),
    scene="A short pipe with its own lagging rests on the floor, a lagged oil tank stands on a pallet, and a loose roll of lagging and a loose roll of lining sheet lie nearby.",
    scene_values_text=("Before any session, the lagging thickness on the short pipe on the floor was {same} mm and the lagging "
                       "thickness on the oil tank on the pallet was {diff} mm; the liner thickness in the short pipe on the floor was "
                       "{same_d2} mm and the liner thickness in the oil tank on the pallet was {diff_d2} mm."),
    scene_values=((18.0, 55.0), (16.0, 65.0)),
    posture=(("resting", "runs across the room on a pipe rack"), ("resting", "rests on the floor"), ("resting", "stands on a pallet")),
    dests=dests_of(("the long pipe on the rack", "the short pipe on the floor", "the oil tank on the pallet"), (("resting", "runs across the room on a pipe rack"), ("resting", "rests on the floor"), ("resting", "stands on a pallet"))),
    valid=lambda v: v["x"] > 0 and v["same"] > 0 and v["diff"] > 0 and 0 <= v["d2"] < v["r1"] * 10.0 - v["wall"],
    question="How much heat is lost per metre of the long pipe?",
    state_question="What is the thickness of the lagging on the long pipe when the heat loss is measured?",
    state_prefix="The thickness of the lagging on the long pipe when the heat loss is measured is",
    scene_question="What is the thickness of the lagging on {obj} when the heat loss is measured?",
    scene_refs=("the short pipe on the floor", "the oil tank on the pallet"),
    attr_of=("the lagging thickness on", "the lagging depth on", "the thickness of lagging on", "the thickness of the lagging on"),
    attr_noun=("lagging thickness", "lagging depth"),
    signs=(1, -1), sign_note="both", lo=1.9, hi=5.9, pattern="d.d",
    r_premises=("any layers of the lagging are in perfect thermal contact with one another", "the long pipe was wrapped in lagging",
                "built of layers that can be wound on or taken off"),
    d0_physics="No heat passes between the long pipe and the other two objects, so their lagging is outside its radial heat path.",
    d0_premises=("No heat passes between the long pipe",),
    a16=("r2", "A buried cable on a farm outside town has an outer radius of {v} cm."),
    a01_number="The maintenance file for the room is number 37 in the cabinet.",
    a01_text="The plant room floor was swept in the morning.",
    other="A steam main under a hospital loses {v} {u}.",
    incompatible="The ceiling lamp is rated at {v} {u}.",
    reference="A test rig described in the maker's leaflet loses {v} {u}.",
    ref_name="the test rig in the maker's leaflet",
    target_name="the heat lost per metre of the long pipe",
    quoted="An example printed in an engineering handbook quotes the figure {v} {u}.",
    suggested="The apprentice suggests that the answer is {v} {u}.",
    d2=D2(
        "liner_thickness", "mm", (9.5, 7.2), ("the liner thickness in", "the liner depth in", "the thickness of the liner in"),
        ("liner thickness", "liner depth", "inner liner thickness", "inner liner depth"),
        ("The outer wall of the pipe is held at a fixed temperature along its whole length, and the loss is set by the lagging "
         "and the air outside that wall; a liner inside the pipe lies on the far side of the fixed-temperature wall."),
        ("is held at", "lay inside that wall", "can be built up or pared away on the side facing the bore"),
        "What is the thickness of the liner in the long pipe when the heat loss is measured?",
        "The thickness of the liner in the long pipe when the heat loss is measured is",
        bounds=((0.0, 18.0), (0.0, 14.2)),
        bound_reason="the liner fits between the axis and the metal wall: outer radius 20 and 15 mm, wall 2 and 0.8 mm",
        scene=((6.5, 10.5), (7.5, 6.8)),
    ),
    extra_fields=(("wall", (2.0, 0.8)), ("bore", (8.5, 7.0))),
    mover=("the {amt} layer on the loose {part} roll was fitted to {dest}",
           "{dest} was fitted with the {amt} layer on the loose {part} roll"),
    mover_d2=("the {amt} layer on the loose {part} roll was fitted to {dest}",
              "{dest} was fitted with the {amt} layer on the loose {part} roll"),
    mover_parts=("lagging", "lining sheet"),
    mover_adjective="thin",
    mover_d2_adjective="thin",
    mover_physics="A layer of the same lagging wound over the lagging adds its thickness, so t becomes t + q.",
    mover_premises=("The loose roll of lagging is of the same lagging",),
    mover_d2_physics="A layer of liner sheet on the inner face of the liner thickens the liner, which lies behind the fixed-temperature wall.",
    mover_d2_premises=("goes on the inner face of the liner", "is held at"),
    scene_bounds=((0.0, 150.0), (0.0, 150.0)), scene_bound_reason="a lagging layer of positive thickness, at most 15 cm",
    base_notes=("The wall thickness (2 mm and 0.8 mm) and the open bore radius (8.5 mm and 7 mm) are stated so that the liner "
                "amounts are geometrically possible in both instances.",),
)

SPECS["S496"] = SC(
    body_b="{q} was [added to|taken off] {of} {dest}",
    opener="Everything described here is in one laboratory.",
    head=(
        "A rigid flask on a counter holds {m} g of neon, an ideal monatomic gas of molar mass {M} g/mol, at a temperature of {T} K.",
        "Before any session, the neon filled a volume of {V} L.",
    ),
    link=(
        "A large water bath round the flask on the counter keeps the flask, and every bulb joined to it, at {T} K at all times; before any session the bath water round the flask on the counter was {d2} L.",
        "The bath has plenty of room for any bulb joined to that flask, none of its water spills when one is joined, and water can be drawn off from it or more water at {T} K added to it.",
        "The canister on the side wagon holds water at {T} K that is only ever emptied into that bath.",
        "The gas space of a vessel is enlarged by joining empty bulbs to it by a wide, very short tube of negligible volume.",
        "A joined bulb is taken off again only after its gas has been pushed back into the vessel.",
    ),
    isolation=("No gas passes between the flask on the counter and either the flask on the desk or the bottle on the stool.",),
    tail=(
        "The neon is classical, with a thermal wavelength far smaller than the distance between its atoms, and its atoms have no internal excitation, so its entropy is the Sackur-Tetrode entropy of a classical ideal monatomic gas.",
        "Take Planck's constant to be h = {h} J·s, the Boltzmann constant {kB} J/K and the Avogadro constant {NA} per mole.",
    ),
    anchor="The entropy is worked out at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A rigid flask holding argon sits on a desk, a steel bottle holding helium stands on a stool, and an empty evacuated bulb and a full water canister stand on a side wagon.",
    scene_values_text="Before any session, the gas space of the flask on the desk was {same} L and the gas space of the bottle on the stool was {diff} L; the bath water round the flask on the desk was {same_d2} L and the bath water round the bottle on the stool was {diff_d2} L.",
    scene_values=((3.0, 7.0), (5.0, 8.0)),
    posture=(("resting", "A rigid flask on a counter"), ("resting", "sits on a desk"), ("resting", "stands on a stool")),
    dests=dests_of(("the flask on the counter", "the flask on the desk", "the bottle on the stool"), (("resting", "A rigid flask on a counter"), ("resting", "sits on a desk"), ("resting", "stands on a stool"))),
    valid=lambda v: v["x"] >= 2.5 and v["d2"] >= 10.0 and v["same"] > 0.5 and v["diff"] > 0.5,
    question="What is the entropy of the neon?",
    state_question="What is the volume that the neon fills when the entropy is worked out?",
    state_prefix="The volume that the neon fills when the entropy is worked out is",
    scene_question="What is the volume of the gas space of {obj} when the entropy is worked out?",
    scene_refs=("the flask on the desk", "the bottle on the stool"),
    attr_of=("the gas space of", "the gas space in", "the gas volume of"), attr_noun=("gas space", "gas volume"),
    signs=(1,), sign_note=("increase only: the base gas space is 4 L or 6 L, the domain keeps V at 2.5 L or more, and a removal that "
                           "changes the entropy by 3 % would leave less gas space than that"),
    lo=11.0, hi=45.0, pattern="dd",
    r_premises=("the neon filled a volume of", "enlarged by joining empty bulbs", "keeps the flask, and every bulb joined to it, at"),
    d0_physics="The other flask and the cylinder exchange no gas with the neon.",
    d0_premises=("No gas passes between the flask on the counter",),
    a16=("lam", "Helium atoms in a cryogenics course example have a thermal wavelength of {v} pm."),
    a01_number="The log for this experiment is kept in binder number 37.",
    a01_text="The laboratory benches have dark stone tops.",
    other="A gas sample prepared last year at an institute abroad has an entropy of {v} {u}.",
    incompatible="The fume hood fan in the next bay is rated at {v} {u}.",
    reference="The entropy listed for a calibration sample in the supplier's catalogue is {v} {u}.",
    ref_name="the calibration sample in the supplier's catalogue",
    target_name="the entropy of the neon",
    quoted="A desk in a thermodynamics textbook quotes the figure {v} {u}.",
    suggested="A student claims that the answer is {v} {u}.",
    d2=D2(
        "bath_water_volume", "L", (70.0, 80.0), ("the bath water round", "the bath water around", "the water volume round"),
        ("bath water", "water bath volume", "bath water volume"),
        ("The bath holds the flask at the stated temperature at all times, whatever the amount of water in it, and the water is "
         "outside the rigid flask, so neither the gas volume, the amount of gas nor its temperature changes."),
        ("keeps the flask, and every bulb joined to it, at", "A large water bath round the flask on the counter", "water can be drawn off from it or more water at"),
        "What is the volume of bath water round the flask on the counter when the entropy is worked out?",
        "The volume of bath water round the flask on the counter when the entropy is worked out is",
        bounds=((10.0, 200.0), (10.0, 200.0)), bound_reason="a large bath holds the flask immersed from 10 L up to 200 L",
        scene=((60.0, 55.0), (65.0, 50.0)),
    ),
    widened=(2.5, 60.0, "a larger volume moves the gas further into the classical regime of the Sackur-Tetrode law"),
    mover=("the {amt} empty bulb on the side wagon was joined by a wide tube to {dest}",
           "{dest} was joined by a wide tube to the {amt} empty bulb on the side wagon"),
    mover_d2=("{amt} of water from the canister on the side wagon was poured into the bath round {dest}",
              "the bath round {dest} had {amt} of water from the canister on the side wagon poured into it"),
    mover_d2_n=("some amount", "a small amount", "a modest amount", "an unstated amount", "a certain amount",
                "a fairly small amount", "a very small amount", "a small unstated amount", "a rather modest amount",
                "an unrecorded amount", "a small but unrecorded amount", "a fairly small unstated amount",
                "a rather small unrecorded amount"),
    mover_adjective="small",
    mover_d2_adjective="small",
    mover_physics="An evacuated bulb joined by a wide, very short tube adds its volume, so V becomes V + q; the bath holds the temperature.",
    mover_premises=("an empty evacuated bulb and a full water canister stand on a side wagon", "The bath has plenty of room for any bulb joined to that flask"),
    mover_d2_physics="Water at the bath temperature poured into the bath changes the amount of bath water and nothing about the gas.",
    mover_d2_premises=("only ever emptied into that bath", "keeps the flask, and every bulb joined to it, at"),
    scene_bounds=((0.5, 100.0), (0.5, 100.0)), scene_bound_reason="a gas space enlarged by joined bulbs, between 0.5 and 100 L",
)

SPECS["S505"] = SC(
    opener="Everything described here is at one pumping station.",
    head=(
        "A pump on a pad at a large open reservoir draws a liquid of constant density from it and delivers it through a straight delivery pipe of uniform bore, with an inside diameter of {D} cm, to an outlet open to the atmosphere, which is {z} m above the surface of the reservoir.",
        "The delivery pipe is {L} m long, measured along the pipe.",
        "Before any session, the delivery flow rate of the pump on the pad was {Q} L/s.",
    ),
    link=(
        "The delivery flow rate of the pump on the pad is set by its speed control, which holds it steady.",
        "The motor of that pump also turns a small impeller in a casing of its own, which pushes mains water through a screen wash and out to a waste drain; this wash flow rate is set by a valve of its own, which holds it at its set value whatever the speed of the motor, and before any session the wash flow rate of the pump on the pad was {d2} L/s.",
        "The drainage pump and the hose each have valves that set their delivery flow rate and their wash flow rate.",
    ),
    isolation=("Neither the drainage pump nor the hose takes liquid from the reservoir or feeds the delivery pipe.",),
    tail=(
        "The liquid leaves the outlet as a free jet at the speed it has in the pipe.",
        "The flow is steady and turbulent.",
        "The Darcy friction factor of the pipe is f = {f}, the same along its whole length; entry losses, bends and fittings are neglected.",
        "The surface of the reservoir is at atmospheric pressure and its speed is negligible.",
        "The head that the pump adds to the delivered liquid is the energy that it gives to that liquid per unit weight.",
        "Take g = {g} m/s².",
    ),
    anchor="The head is worked out at the end of today's session, with the pump delivering. No measurement is made at any earlier time.",
    reorder=(4, 6),
    scene="A drainage pump works on a slab in a cellar, and a fire hose fed from a hydrant lies on a mat by a gate.",
    scene_values_text="Before any session, the delivery flow rate of the pump on the slab was {same} L/s and the delivery flow rate of the hose on the mat was {diff} L/s; the wash flow rate of the pump on the slab was {same_d2} L/s and the wash flow rate of the hose on the mat was {diff_d2} L/s.",
    scene_values=((18.0, 7.5), (17.0, 8.5)),
    posture=(("resting", "A pump on a pad"), ("resting", "works on a slab"), ("resting", "lies on a mat")),
    dests=dests_of(("the pump on the pad", "the pump on the slab", "the hose on the mat"), (("resting", "A pump on a pad"), ("resting", "works on a slab"), ("resting", "lies on a mat"))),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What head must the pump on the pad add to the liquid that goes through the delivery pipe?",
    state_question="What is the delivery flow rate of the pump on the pad when the head is worked out?",
    state_prefix="The delivery flow rate of the pump on the pad when the head is worked out is",
    scene_question="What is the delivery flow rate of {obj} when the head is worked out?",
    scene_refs=("the pump on the slab", "the hose on the mat"),
    attr_of=("the delivery flow rate of", "the delivery flow rate at"), attr_noun=("delivery flow rate",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=3.9, pattern="d.d",
    r_input="Q",
    r_premises=("set by its speed control, which holds it steady", "the delivery flow rate of the pump on the pad was"),
    d0_physics="The drainage pump and the hose carry none of the delivered liquid.",
    d0_premises=("Neither the drainage pump nor the hose takes liquid from the reservoir",),
    a16=("hf", "An irrigation line in a distant valley loses a head of {v} m to friction."),
    a01_number="The inspection sticker on the fuse box carries the number 37.",
    a01_text="The pumping station has a gravel path round it.",
    other="A booster pump described in a trade journal adds a head of {v} {u}.",
    incompatible="The floodlight over the gate is rated at {v} {u}.",
    reference="The pump plate at a neighbouring farm lists a head of {v} {u}.",
    ref_name="the pump at the neighbouring farm",
    target_name="the head that the pump on the pad must add",
    quoted="A sample calculation in a hydraulics manual quotes the figure {v} {u}.",
    suggested="The technician guesses that the answer is {v} {u}.",
    d2=D2(
        "wash_flow_rate", "L/s", (6.5, 7.5), ("the wash flow rate of", "the wash flow rate at"), ("wash flow rate",),
        ("The wash water comes from the mains, passes through an impeller in its own casing and leaves to a waste drain; it never "
         "enters the delivery pipe, and the delivery flow is held by the speed control, so the head is unchanged."),
        ("pushes mains water through a screen wash and out to a waste drain", "holds it at its set value whatever the speed of the motor", "which holds it steady"),
        "What is the wash flow rate of the pump on the pad when the head is worked out?",
        "The wash flow rate of the pump on the pad when the head is worked out is",
        bounds=((0.5, 15.0), (0.5, 15.0)), bound_reason="a small wash impeller with a valve of its own",
        scene=((5.5, 4.5), (4.8, 5.8)),
    ),
    scene_bounds=((1.0, 40.0), (1.0, 20.0)), scene_bound_reason="a drainage pump up to 40 L/s and a fire hose up to 20 L/s",
)

SPECS["S551"] = SC(
    body_b="{q} was [added to|taken off] {of} {dest}",
    opener="Everything described here is set up around one Stern-Gerlach magnet.",
    head=(
        "A beam of silver atoms in their ground level, each with one unpaired electron spin and no orbital angular momentum, flies in a vacuum at {v} m/s along a straight line, with no velocity across the line, through the magnet, whose pole pieces are {L} cm long.",
        "Between the pole pieces the field has a fixed direction across the beam and its strength changes at a uniform gradient of {G} T/m along that direction, over the whole length of the pole pieces and not at all beyond them.",
        "The component of the magnetic moment of an atom along the field is plus or minus one Bohr magneton, which is {muB} J/T.",
        "A silver atom has {M} atomic mass units, where one atomic mass unit is {u} kg.",
        "Gravity is neglected, and the speed of an atom along the beam stays equal to its speed on entering, the speed gained across the beam being tiny beside it.",
        "Before any session, a flat detector pane on a carriage stood in the beam, perpendicular to it, and the distance from the magnet to the pane on the carriage was {D} cm.",
    ),
    link=(
        "A distance from the magnet is measured from the end of the pole pieces, along the beam in the case of the pane on the carriage.",
        "The carriage that carries that pane runs on a straight track and can be moved along the beam; the pane is at rest and perpendicular to the beam whenever atoms arrive.",
        "The pane on the pedestal can be slid along its pedestal, and the mirror on the bracket can be carried to another place.",
        "An aluminium backing is fixed to the rear face of the pane on the carriage, on the side away from the magnet, and before any session the backing thickness was {d2} cm; that backing thickness can be changed while the front face of the pane stays where the carriage holds it.",
    ),
    isolation=("Neither the pane on the pedestal nor the mirror on the bracket lies in the path of the beam or changes the field between the pole pieces.",),
    tail=(),
    anchor="The strike position is recorded at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A detector pane stands on a pedestal, and a viewing mirror is mounted on a bracket at one side.",
    scene_values_text="Before any session, the distance from the magnet to the pane on the pedestal was {same} cm and the distance from the magnet to the mirror on the bracket was {diff} cm; the backing thickness behind the pane on the pedestal was {same_d2} cm and the backing thickness behind the mirror on the bracket was {diff_d2} cm.",
    scene_values=((31.0, 26.0), (33.0, 28.0)),
    posture=(("located", "a flat detector pane on a carriage stood in the beam"), ("located", "A detector pane stands on a pedestal"), ("located", "a viewing mirror is mounted on a bracket")),
    dests=dests_of(("the pane on the carriage", "the pane on the pedestal", "the mirror on the bracket"), (("located", "a flat detector pane on a carriage stood in the beam"), ("located", "A detector pane stands on a pedestal"), ("located", "a viewing mirror is mounted on a bracket"))),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How far from the undeflected line do the atoms of one spin state strike the pane on the carriage?",
    state_question="What is the distance from the magnet to the pane on the carriage when the strike position is recorded?",
    state_prefix="The distance from the magnet to the pane on the carriage when the strike position is recorded is",
    scene_question="What is the distance from the magnet to {obj} when the strike position is recorded?",
    scene_refs=("the pane on the pedestal", "the mirror on the bracket"),
    attr_of=("the distance from the magnet to",), attr_noun=("distance from the magnet",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=5.9, pattern="d.d",
    r_premises=("measured from the end of the pole pieces, along the beam", "can be moved along the beam"),
    d0_physics="Neither the pane on the pedestal nor the mirror is struck by the beam or changes the field.",
    d0_premises=("Neither the pane on the pedestal nor the mirror on the bracket lies in the path of the beam",),
    a16=("a", "An electron in a textbook exercise has a sideways acceleration of {v} km/s²."),
    a01_number="The vacuum pump's service card is numbered 37.",
    a01_text="The room lights are dimmed during the work.",
    other="A student apparatus at a summer school records a deflection of {v} {u}.",
    incompatible="The desk lamp in the office is rated at {v} {u}.",
    reference="A photograph in the apparatus handbook shows a deflection of {v} {u}.",
    ref_name="the deflection shown in the apparatus handbook",
    target_name="the distance from the undeflected line at which the atoms strike the pane on the carriage",
    quoted="A historical account of the experiment quotes the figure {v} {u}.",
    suggested="Someone in the group says that the answer is {v} {u}.",
    d2=D2(
        "backing_depth", "cm", (8.5, 9.5), ("the thickness of aluminium backing on", "the thickness of the rear backing on", "the thickness of backing behind", "the thickness of the backing behind"),
        ("rear aluminium backing thickness", "aluminium backing thickness at the rear", "backing thickness"),
        ("The aluminium is fixed to the rear face, away from the magnet, and the front face that the atoms strike stays where the slide "
         "holds it; aluminium is not magnetic in any way that matters here, so the strike position is unchanged."),
        ("is fixed to the rear face of the pane", "the front face of the pane stays where the carriage holds it", "An aluminium backing"),
        "What is the thickness of the backing behind the pane on the carriage when the strike position is recorded?",
        "The thickness of the backing behind the pane on the carriage when the strike position is recorded is",
        bounds=((0.5, 25.0), (0.5, 25.0)), bound_reason="a solid backing of positive thickness on a pane on a carriage",
        scene=((6.5, 7.5), (6.8, 7.8)), count_noun="backing thickness",
    ),
    scene_bounds=((5.0, 100.0), (5.0, 100.0)), scene_bound_reason="a pane or mirror 5 cm to 1 m from the magnet",
)

SPECS["S606"] = SC(
    opener="Everything described here is arranged around one sample of silicon powder.",
    head=(
        "A thin layer of the powder sits in a narrow X-ray beam of wavelength λ = {lam} nm.",
        "Silicon has a cubic lattice with the lattice constant a = {a} nm, and the X-rays are diffracted by its lattice planes with Miller indices two, two and zero.",
        "The grains that diffract in first order from these planes send X-rays along a cone about the beam whose half-angle is twice the Bragg angle; refraction is neglected.",
        "The cone strikes a flat detector on a sled, which stands perpendicular to the beam with the beam passing through its centre, and draws a ring on it.",
        "Before any session, the detector on the sled was {D} mm from the powder.",
    ),
    link=(
        "The sled of that detector can be slid along the beam, and its distance from the powder is measured along the beam.",
        "Before any session that detector was {d2} mm broad from edge to edge; side strips can be fitted to it or taken off it, and at every breadth it has during the session it holds the whole ring.",
        "The detector on the tray and the camera on the frame can also be moved nearer to or farther from the powder.",
    ),
    isolation=("A lead shield keeps every X-ray from the powder away from the detector on the tray and the camera on the frame, and neither of them stands between the powder and the detector on the sled.",),
    tail=(),
    anchor="The ring is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(0, 1),
    scene="A detector sits on a tray, and a camera is mounted on a frame at one side.",
    scene_values_text="Before any session, the distance from the powder to the detector on the tray was {same} mm and the distance from the powder to the camera on the frame was {diff} mm; the breadth of the detector on the tray was {same_d2} mm and the breadth of the camera on the frame was {diff_d2} mm.",
    scene_values=((320.0, 260.0), (340.0, 290.0)),
    posture=(("located", "which stands perpendicular to the beam"), ("located", "A detector sits on a tray"), ("located", "a camera is mounted on a frame")),
    dests=dests_of(("the detector on the sled", "the detector on the tray", "the camera on the frame"), (("located", "which stands perpendicular to the beam"), ("located", "A detector sits on a tray"), ("located", "a camera is mounted on a frame"))),
    valid=lambda v: v["x"] >= 40.0 and v["same"] >= 40.0 and v["diff"] >= 40.0 and v["d2"] > 2 * v["x"] * math.tan(2 * math.asin(v["lam"] / (2 * v["a"] / math.sqrt(8)))),
    question="What is the radius of the ring from these planes on the detector on the sled?",
    state_question="What is the distance from the powder to the detector on the sled when the ring is measured?",
    state_prefix="The distance from the powder to the detector on the sled when the ring is measured is",
    scene_question="What is the distance from the powder to {obj} when the ring is measured?",
    scene_refs=("the detector on the tray", "the camera on the frame"),
    attr_of=("the distance from the powder to",), attr_noun=("distance from the powder",),
    signs=(1, -1), sign_note="both", lo=12.0, hi=48.0, pattern="dd",
    r_premises=("mm from the powder", "can be slid along the beam"),
    d0_physics="Neither the other detector nor the camera receives X-rays or lies on the path to the detector on the sled.",
    d0_premises=("neither of them stands between the powder and the detector on the sled",),
    a16=("d", "A salt crystal in a teaching kit has lattice planes spaced {v} nm apart."),
    a01_number="The interlock key hangs on hook number 37.",
    a01_text="The laboratory door carries a printed warning sign.",
    other="A diffraction photograph pinned in the corridor shows a ring of radius {v} {u}.",
    incompatible="The warning lamp above the door is rated at {v} {u}.",
    reference="The first ring in a museum's historical photograph has a radius of {v} {u}.",
    ref_name="the ring in the museum's historical photograph",
    target_name="the radius of the ring on the detector on the sled",
    quoted="A crystallography primer quotes the figure {v} {u} in an example.",
    suggested="A visiting student puts forward {v} {u} as the answer.",
    d2=D2(
        "panel_width", "mm", (244.0, 268.0), ("the edge-to-edge breadth of", "the panel breadth of"), ("edge-to-edge breadth", "panel breadth"),
        ("The ring is fixed by the cone and the distance of the panel; the panel holds the whole ring at every breadth it has, so its "
         "breadth changes neither the cone nor the ring."),
        ("at every breadth it has during the session it holds the whole ring", "stands perpendicular to the beam", "side strips can be fitted to it or taken off it"),
        "What is the breadth of the detector on the sled when the ring is measured?",
        "The breadth of the detector on the sled when the ring is measured is",
        bounds=((140.0, 400.0), (140.0, 400.0)),
        bound_reason="broader than the largest ring diameter of any distance used (about 132 mm), at most 0.4 m",
        scene=((220.0, 196.0), (232.0, 208.0)), count_noun="breadth",
    ),
    scene_bounds=((40.0, 1000.0), (40.0, 1000.0)), scene_bound_reason="a detector or camera 4 cm to 1 m from the powder",
    widened=(40.0, 200.0, "first-order Bragg geometry r = D tan 2θ holds at any distance, and the base states that the panel holds the whole ring"),
)

SPECS["S620"] = SC(
    opener="Everything described here is in one quiet laboratory.",
    head=(
        "A torsion pendulum has a light horizontal arm that hangs at its middle from a vertical fibre, with a small lead sphere of mass m = {m} g fixed at each end, its centre l = {l} cm from the fibre.",
        "The fibre is light, its torque is proportional to its twist, and its twist constant is κ = {kap} N m per radian.",
        "Two large lead spheres of the pendulum, each of mass M = {M} kg, rest on the pendulum's slides, which are fixed to the bench along the horizontal line through the fibre, one on each side.",
        "Before any session, each large sphere of the pendulum sat D = {D} cm from the fibre; the fibre is untwisted when the arm lies along that line, which is where the arm rests.",
    ),
    link=(
        "Each large sphere of the pendulum is moved by sliding it along its slide.",
        "On each of the pendulum's slides, behind the large sphere, sits a thin end stop, which the sphere does not touch and which can be moved along the slide; before any session each end stop was {d2} cm from the fibre.",
        "The museum model and the teaching balance have slides of their own and hang from fibres of their own, distances on each are measured from its own fibre, and their weights can be slid along their own slides.",
    ),
    isolation=("The museum model and the teaching balance stand at the far side of the room, and no pull from either of them on the pendulum is counted.",),
    tail=(
        "All the spheres are uniform, so each pulls as a point mass at its centre.",
        "The pulls of both large spheres on both small spheres are counted, no other pull on the arm or its spheres is counted, the arm and the fibre are light, and the moment of inertia is that of the small spheres alone.",
        "The arm swings about the fibre with a small amplitude about its rest position, and the air exerts no torque.",
        "Take G = {G} N m²/kg².",
    ),
    anchor="The swings are timed at the end of today's session. No measurement is made at any earlier time.",
    reorder=(0, 1),
    scene="A museum model of Cavendish's apparatus, with two large lead spheres on slides, stands by a window, and a teaching balance with two brass cylinders on slides stands by a door.",
    scene_values_text="Before any session, each gap from the fibre of the museum model to its large spheres was {same} cm and each gap from the fibre of the teaching balance to its brass cylinders was {diff} cm; each gap from the fibre of the museum model to its end stops was {same_d2} cm and each gap from the fibre of the teaching balance to its end stops was {diff_d2} cm.",
    scene_values=((22.0, 16.0), (24.0, 18.0)),
    dests=(
        (("the large spheres on the pendulum's slides", "the large spheres on the museum model's slides", "the brass cylinders on the teaching balance's slides"),),
        (("the large spheres of the pendulum", "the large spheres of the museum model", "the brass cylinders of the teaching balance"),),
    ),
    posture=(("located", ""),) * 3,
    valid=lambda v: (9.5 <= v["x"] <= 40.0 and 9.5 <= v["same"] <= 40.0 and 9.5 <= v["diff"] <= 40.0
                     and v["d2"] - v["x"] > 100 * (3 * v["M"] / (4 * math.pi * 11340)) ** (1 / 3)),
    question="What is the period of the small swings of the arm of the pendulum?",
    state_question="What is the distance from the fibre to each large sphere of the pendulum when the swings are timed?",
    state_prefix="The distance from the fibre to each large sphere of the pendulum when the swings are timed is",
    scene_question="What is each gap from the fibre to {obj} when the swings are timed?",
    scene_refs=("the large spheres of the museum model", "the brass cylinders of the teaching balance"),
    attr_of=("each gap from the fibre to", "each distance from the fibre to"),
    attr_noun=("gap from the fibre", "distance from the fibre"),
    signs=(1,), sign_note=("increase only: pulling the large spheres in by an amount that keeps them clear of the small ones inside "
                           "the domain (D of 9.5 cm or more) cannot give seven values with a 3x spread"),
    lo=0.9, hi=2.9, pattern="d.d", plural=True,
    r_premises=("from the fibre", "moved by sliding it along its slide"),
    d0_physics="Only the pulls of the pendulum's own large spheres are counted, and the other apparatus has its own fibre.",
    d0_premises=("no other pull on the arm or its spheres is counted", "no pull from either of them on the pendulum is counted"),
    a16=("I", "A toy rotor in a physics demonstration has a moment of inertia of {v} kg m²."),
    a01_number="The room's thermostat cover is stamped with the number 37.",
    a01_text="The laboratory floor is a thick concrete slab.",
    other="A pendulum clock exhibited in the town hall has a period of {v} {u}.",
    incompatible="The extractor fan by the sink is rated at {v} {u}.",
    reference="The period quoted on a placard about Cavendish's work is {v} {u}.",
    ref_name="the period quoted on the placard",
    target_name="the period of the small swings of the arm of the pendulum",
    quoted="A history of the experiment quotes the figure {v} {u}.",
    suggested="A visitor insists that the answer is {v} {u}.",
    d2=D2(
        "end_stop_distance", "cm", (28.0, 30.0), ("each gap from the fibre to", "each distance from the fibre to"),
        ("gap from the fibre", "distance from the fibre"),
        ("An end stop behind a sphere does not touch it, so moving the stop leaves the sphere in place; no pull other than those "
         "of the large spheres is counted, so the period is unchanged."),
        ("which the sphere does not touch and which can be moved along the slide", "no other pull on the arm or its spheres is counted"),
        "What is the distance from the fibre to each end stop of the pendulum when the swings are timed?",
        "The distance from the fibre to each end stop of the pendulum when the swings are timed is",
        bounds=((18.0, 60.0), (18.0, 60.0)),
        bound_reason="the stop stays behind the large sphere (centre at most 13.9 cm, radius about 4 cm) and on the slide",
        dests=(("the end stops on the pendulum's slides",), ("the end stops of the pendulum",)),
        lure_noun="gap from the fibre to the end stops",
        scene=((32.0, 26.0), (34.0, 27.0)),
    ),
    scene_bounds=((9.5, 40.0), (9.5, 40.0)), scene_bound_reason="weights on a slide, clear of the small spheres and on the apparatus",
)

SPECS["S629"] = SC(
    opener="Everything described here belongs to a laboratory model of the push of starlight.",
    head=(
        "A small orb of radius a = {a} cm stands in for a star: its surface radiates as a blackbody at one uniform temperature T, equally in every direction; take the Stefan-Boltzmann constant σ = {sigma} W/(m²·K⁴).",
        "This orb and a small glass bead are both inside one evacuated chamber, into which no light from outside gets, and no light other than that of the orb reaches the bead.",
        "The bead has a mirror coating, a radius s = {s} mm and a mass m = {m} mg, and hangs on a fine light thread; its centre is level with the centre of the orb, at the horizontal distance d = {d} cm from it.",
        "A controller holds the surface of the orb in the chamber at whatever temperature is set on it.",
        "Before any session, the set temperature of the orb in the chamber was {Ts} K.",
    ),
    link=(
        "The orb in the chamber has an inner core with a heater of its own, thermally insulated from the outer shell, with no heat passing between the two; before any session the core temperature was {d2} K.",
        "The controller can heat or cool the outer shell, and it brings the surface to its set temperature before any angle is read; it does not set the core temperature.",
        "The orb in the jar and the block in the oven each have their own setting for their set temperature, apart from their core temperature.",
    ),
    isolation=("The jar and the oven are outside the chamber, and no light from the orb in the jar or from the block in the oven reaches the bead.",),
    tail=(
        "The bead reflects all the light that reaches it and absorbs none, and a perfectly reflecting orb is pushed by light as hard as a black disc of its own cross-section, so the push on the bead is the intensity at the bead times π s² divided by c, with c = {c} m/s; the light comes from the orb, and its push is directed away from the orb.",
        "The weight of the bead, with g = {g} m/s², the pull of the thread and the push of the light are the only forces counted: the light on the thread and the gravitational pull of the orb are neglected, and the bead moves so little that its distance from the orb does not change.",
        "The angle is read only once the bead has settled and hangs at rest, so that these three forces balance.",
    ),
    anchor="The angle is read at the end of today's session, once the bead has settled. No measurement is made at any earlier time.",
    reorder=(5, 6),
    scene="A small orb with its own controller stands in a vacuum jar by a window, and a copper block with its own thermostat sits in an oven.",
    scene_values_text="Before any session, the set temperature of the orb in the jar was {same} K and the set temperature of the block in the oven was {diff} K; the core temperature of the orb in the jar was {same_d2} K and the core temperature of the block in the oven was {diff_d2} K.",
    scene_values=((900.0, 700.0), (950.0, 750.0)),
    posture=(("located", "are both inside one evacuated chamber"), ("located", "stands in a vacuum jar"), ("located", "sits in an oven")),
    dests=dests_of(("the orb in the chamber", "the orb in the jar", "the block in the oven"), (("located", "are both inside one evacuated chamber"), ("located", "stands in a vacuum jar"), ("located", "sits in an oven"))),
    valid=lambda v: 300 < v["x"] < 4000 and 300 < v["d2"] < 4000 and 300 < v["same"] < 3000 and 300 < v["diff"] < 1358,
    question="Through what angle from the vertical does the light push the thread of the bead?",
    state_question="At what temperature does the controller hold the surface of the orb in the chamber when the angle is read?",
    state_prefix="The temperature at which the controller holds the surface of the orb in the chamber when the angle is read is",
    scene_question="What is the set temperature of {obj} when the angle is read?",
    scene_refs=("the orb in the jar", "the block in the oven"),
    attr_of=("the set temperature of", "the set temperature for"), attr_noun=("set temperature",),
    signs=(1, -1), sign_note="both", lo=100.0, hi=390.0, pattern="ddd",
    r_premises=("holds the surface of the orb in the chamber at whatever temperature is set on it",
                "brings the surface to its set temperature before any angle is read", "can heat or cool the outer shell"),
    d0_physics="The orb in the jar and the block are outside the chamber and send no light to the bead.",
    d0_premises=("no light from the orb in the jar or from the block in the oven reaches the bead",),
    a16=("L", "A patio heater at a cafe radiates a power of {v} W."),
    a01_number="The vacuum gauge is the instrument tagged 37.",
    a01_text="The bench by the window is covered with green felt.",
    other="A light-pressure demonstration at a science fair turns a thread through {v} {u}.",
    incompatible="The strip light over the bench is rated at {v} {u}.",
    reference="The deflection reported for a student model in a society newsletter is {v} {u}.",
    ref_name="the student model in the society newsletter",
    target_name="the angle through which the light pushes the thread of the bead",
    quoted="An astronomy workbook quotes the figure {v} {u} for such a model.",
    suggested="A friend of the experimenter believes the answer is {v} {u}.",
    widened=(1300.0, 2600.0, "the blackbody law holds at any of these surface temperatures"),
    d2=D2(
        "core_temperature", "K", (2400.0, 2350.0), ("the core temperature of", "the core temperature for"), ("core temperature",),
        ("The light on the bead is radiated by the surface, whose temperature the controller holds at its set value; the temperature "
         "of the inner core does not change the surface temperature or the light."),
        ("has an inner core with a heater of its own", "with no heat passing between the two", "holds the surface of the orb in the chamber at whatever temperature is set on it"),
        "What is the core temperature of the orb in the chamber when the angle is read?",
        "The core temperature of the orb in the chamber when the angle is read is",
        bounds=((300.0, 4000.0), (300.0, 4000.0)), bound_reason="an insulated core with its own heater, between room temperature and 4000 K",
        scene=((1600.0, 1100.0), (1650.0, 1150.0)),
    ),
    scene_bounds=((300.0, 3000.0), (300.0, 1340.0)), scene_bound_reason="a heated orb in a jar; a copper block below its melting point",
)

SPECS["S656"] = SC(
    opener="Everything described here is in one proton treatment room.",
    head=(
        "A nozzle sends out a horizontal beam of protons with the kinetic energy E = {En} MeV, which crosses a stack of bolus sheets on a couch and then a range-shifter plate before it enters a water phantom.",
        "The sheets, the plate and the flat face of the phantom all stand upright, square to the beam, and the thickness of a layer is measured along the beam.",
        "Before any session, the stack of bolus sheets on the couch was {tb} cm thick.",
    ),
    link=(
        "Sheets are fitted onto the downstream face of the stack on the couch or removed from that face, and sheets or towels can likewise be added to or removed from the other two heaps.",
        "The stack on the couch stands in air between the nozzle and the range-shifter plate, which is {dp} cm from the nozzle, and can be moved along the beam within that space; before any session its nozzle distance, the distance from the nozzle to its upstream face, was {d2} cm.",
        "The loose bundle in the bin is of the same bolus material as the stack on the couch.",
        "Each rigid spacer piece fitted to the stack on the couch goes at its upstream stop, outside the beam, and moves the whole stack farther from the nozzle by its own length.",
    ),
    isolation=("Neither the stack on the board nor the pile on the chair lies in the path of the beam.",),
    tail=(
        "Nothing else in the path takes any range from the protons, the air included, and the protons have no spread of range.",
        "The range in water of protons of kinetic energy E' is R_ref (E'/E_ref)^p, with R_ref = {Rr} cm for the reference energy E_ref = {Er} MeV and the exponent p = {p}, for every energy of the problem, and the Bragg peak lies at the end of the range.",
        "A layer of thickness t of a material of relative stopping power s takes away exactly the range s t from the protons, whatever their energy, so that the water-equivalent thicknesses of the layers add.",
        "The range-shifter plate is {ts} cm thick, and the relative stopping power of its material is {rs}; the relative stopping power of the bolus material is {rb}.",
    ),
    anchor="The depth of the peak is measured at the end of today's session, with the beam on. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A stack of bolus sheets rests on a board, a pile of towels sits on a chair, and a loose bundle of bolus sheets and a loose rigid spacer piece lie in a bin.",
    scene_values_text="Before any session, the stack on the board was {same} cm thick and the pile on the chair was {diff} cm thick; the nozzle distance of the stack on the board was {same_d2} cm and the nozzle distance of the pile on the chair was {diff_d2} cm.",
    scene_values=((4.5, 12.5), (5.5, 13.0)),
    posture=(("resting", "The stack on the couch stands in air"), ("resting", "rests on a board"), ("resting", "sits on a chair")),
    dests=dests_of(("the stack on the couch", "the stack on the board", "the pile on the chair"), (("resting", "The stack on the couch stands in air"), ("resting", "rests on a board"), ("resting", "sits on a chair"))),
    valid=lambda v: v["x"] > 0 and v["same"] > 0 and v["diff"] > 0 and v["d2"] > 0 and v["d2"] + v["x"] < v["dp"],
    question="At what depth below the surface of the water does the Bragg peak lie?",
    state_question="What is the thickness of the stack of bolus sheets on the couch when the depth of the peak is measured?",
    state_prefix="The thickness of the stack of bolus sheets on the couch when the depth of the peak is measured is",
    scene_question="What is the thickness of {obj} when the depth of the peak is measured?",
    scene_refs=("the stack on the board", "the pile on the chair"),
    attr_of=("the thickness of", "the total thickness of"), attr_noun=("thickness", "total thickness"),
    signs=(1, -1), signs_i=((1, -1), (1,)),
    sign_note=("both in instance 0; increase only in instance 1, whose 1.0 cm stack leaves too narrow a range above the declared "
               "minimum of 0.5 cm for seven removals that each move the peak by 3 %"),
    lo=0.4, hi=1.4, range_i=((0.4, 1.2), (0.4, 1.4)), pattern="d.d",
    widened=(0.2, 3.0, "a stack of any positive thickness takes the same range per centimetre"),
    r_premises=("the stack of bolus sheets on the couch was", "takes away exactly the range", "Sheets are fitted onto the downstream face of the stack on the couch"),
    d0_physics="Neither the stack on the board nor the pile of towels is in the path of the protons.",
    d0_premises=("Neither the stack on the board nor the pile on the chair lies in the path of the beam",),
    a16=("Rg", "Protons at a research cyclotron overseas have a range in water of {v} cm."),
    a01_number="The treatment couch carries the asset number 37.",
    a01_text="The treatment room walls are thick concrete.",
    other="A quality check at a clinic in another city places the peak at a depth of {v} {u}.",
    incompatible="The room's reading light is rated at {v} {u}.",
    reference="The depth of the peak printed on a training poster is {v} {u}.",
    ref_name="the peak on the training poster",
    target_name="the depth of the Bragg peak below the surface of the water",
    quoted="A radiotherapy textbook quotes the figure {v} {u} in a worked case.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=D2(
        "nozzle_distance", "cm", (10.5, 12.5), ("the nozzle distance of", "the distance from the nozzle to"),
        ("nozzle distance", "distance from the nozzle"),
        ("The stack stays upright and square to the beam in air that takes no range; the layers' water-equivalent thicknesses add "
         "wherever they stand, so moving the stack along the beam leaves the depth of the peak unchanged."),
        ("can be moved along the beam", "the air included"),
        "What is the distance from the nozzle to the stack on the couch when the depth of the peak is measured?",
        "The distance from the nozzle to the stack on the couch when the depth of the peak is measured is",
        bounds=((1.0, 55.0), (1.0, 55.0)), bound_reason="the stack stays in the air space between the nozzle and the plate at 60 cm",
        scene=((14.5, 16.5), (15.5, 17.5)),
    ),
    extra_fields=(("dp", (60.0, 60.0)),),  # nozzle to plate: stated, bounds where the stack can be, not used by the solver
    mover=("the {amt} {part} in the bin was fitted to {dest}",
           "{dest} was fitted with the {amt} {part} in the bin"),
    mover_d2=("the {amt} {part} in the bin was fitted to {dest}",
              "{dest} was fitted with the {amt} {part} in the bin"),
    mover_parts=("bolus bundle", "rigid spacer piece"),
    mover_adjective="thin",
    mover_d2_adjective="thin",
    mover_d2_physics="A spacer piece at the upstream stop moves the stack downstream and adds no material to the beam.",
    mover_d2_premises=("goes at its upstream stop, outside the beam", "the air included"),
    scene_bounds=((0.5, 30.0), (0.5, 40.0)), scene_bound_reason="a stack or pile of positive thickness",
    mover_physics="Sheets of the same bolus material fitted flat on the stack add their thickness, so tb becomes tb + q.",
    mover_premises=("of the same bolus material", "Sheets are fitted onto the downstream face"),
)

# C and K sentences; {q} is "<numeral> <unit>" or a non-numeric phrase. K values are per instance: the surface field of the
# sphere is 0.80 MV/m (instance 0) and 0.67 MV/m (instance 1), and each set holds in-regime values within 1.5x of it.
# computed nodes printed in another unit, so that no numeral needs digit grouping (A12 addendum 2, rule 5)
UNIT_CHANGES: dict[str, tuple] = {"S551": (("a", "km/s^2"),)}
CK: dict[str, dict] = {
    "S425": {"K": {"name": "breakdown field of the air", "unit": "MV/m",
                   "sentences": ("The sphere on the shelf has a few small burrs, and charge starts to leak from them in a surface field of {q}.",
                                 "Small burrs on the sphere on the shelf let charge start to leak away in a surface field of {q}."),
                   "np": "{q}", "n_stems": stems("strength"),
                   "values": ((1.1, 1.3, 1.4, 1.8, 2.6), (0.8, 0.9, 1.2, 1.7, 2.3)), "heldout": ((1.2, 2.2), (1.1, 1.5)),
                   "premises": ("A hollow metal sphere of radius",), "kout": None,
                   "kout_reason": ("Past the threshold the burrs would leak charge, which the base text rules out ('no charge "
                                   "leaks away'), and no leak rate is stated, so the charge at the measurement is not fixed.")}},
    "S505": {"C": {"name": "density of the liquid", "unit": "kg/m^3",
                   "sentences": ("The delivered liquid has {q}.", "The liquid in use has been measured to have {q}."),
                   "np": "a density of {q}", "n_stems": stems("density"),
                   "values": ((640.0, 710.0, 790.0, 870.0, 960.0),) * 2, "heldout": ((680.0, 920.0),) * 2,
                   "premises": ("a liquid of constant density",)}},
    "S629": {"C": {"name": "length of the thread", "unit": "cm",
                   "sentences": ("The thread, from its clamp to the centre of the bead, has {q}.",
                                 "Measured from its clamp to the centre of the bead, the thread has {q}."),
                   "np": "a length of {q}", "n_stems": stems("length"),
                   "values": ((12.0, 15.0, 21.0, 28.0, 38.0),) * 2, "heldout": ((17.0, 32.0),) * 2,
                   "premises": ("hangs on a fine light thread",)}},
}

# --- wording pools -------------------------------------------------------------------------------------------------------------
# Each pool has a FIRST_USE half and a CHECK_LATER half; cells use FIRST_USE only, the other half is checked and judged.

LEAD_PREFIXES = {
    "FIRST_USE": ("During", "Partway through", "At the start of", "Early in", "Midway through", "Late in", "In the course of",
                  "Near the start of"),
    "CHECK_LATER": ("In", "Some way into", "Shortly into", "Toward the end of", "At the outset of", "Well into",
                    "Soon after the start of", "In the middle of"),
}
# {n} noun, {p} preposition, {l} place
DEST_PATTERNS = {
    "FIRST_USE": ("the {n} {p} the {l}", "the {n} located {p} the {l}", "the {n} seen {p} the {l}", "the {n} found {p} the {l}",
                  "the {n} now {p} the {l}", "the {n} currently {p} the {l}", "the {n} standing {p} the {l}",
                  "the {n} mounted {p} the {l}", "the {n} resting {p} the {l}"),
    "CHECK_LATER": ("that {n} {p} the {l}", "the {n} kept {p} the {l}", "the {n} placed {p} the {l}", "the {n} set {p} the {l}",
                    "the {n} sited {p} the {l}", "the {n} there {p} the {l}", "the {n} positioned {p} the {l}",
                    "the {n} situated {p} the {l}", "the {n} installed {p} the {l}"),
}
# the names form of DEST_PATTERNS (rule 20 draft): {n} the object noun, {name} the person's first name
NAME_DEST_PATTERNS = {
    "FIRST_USE": ("{name}'s {n}", "the {n} {name} set up", "the {n} that {name} set up", "the {n} of {name}",
                  "the {n} set up by {name}", "the {n} {name} uses", "the {n} used by {name}", "the {n} that {name} uses",
                  "the {n} {name} built"),
    "CHECK_LATER": ("the {n} {name} made", "the {n} made by {name}", "the {n} built by {name}", "the {n} {name} owns",
                    "the {n} owned by {name}", "the {n} kept by {name}", "the {n} {name} keeps", "the {n} tended by {name}",
                    "the {n} {name} tends"),
}
BODY_TEMPLATES = {
    "FIRST_USE": ("{of} {dest} was [increased|reduced] by {q}", "{dest} had {q} [added to|taken off] {its} {noun}",
                  "{q} was [added to|taken off] {of} {dest}", "{dest} had {its} {noun} [increased|reduced] by {q}",
                  "someone [added|took] {q} [to|off] {of} {dest}", "{dest} [gained|lost] {q} in {noun}",
                  "{of} {dest} [went up|went down] by {q}", "{dest} {was} changed by [adding|taking] {q} [to|off] {its} {noun}",
                  "there was [an increase|a reduction] of {q} in {of} {dest}"),
    "CHECK_LATER": ("{of} {dest} was made [greater|smaller] by {q}", "{q} was [put onto|removed from] {of} {dest}",
                    "{dest} came to have {q} [more|less] {noun}", "workers [added|removed] {q} [to|from] {of} {dest}",
                    "{of} {dest} was stepped [up|down] by {q}", "{dest} [picked up|gave up] {q} of {noun}",
                    "{dest} {was} altered, with {its} {noun} [growing|shrinking] by {q}",
                    "an adjustment [added|removed] {q} [to|from] {of} {dest}", "{of} {dest} was [extended|cut back] by {q}"),
}
# Mover events: {part} the moved part with its amount, {verb}, {prep}, {dest}. Every wording states installation.
MOVER_TEMPLATES = {
    "FIRST_USE": ("someone {verb} {part} {prep} {dest}", "{dest} {was} fitted with {part}", "workers {verb} {part} {prep} {dest}",
                  "an assistant {verb} {part} {prep} {dest}", "{part} was fetched and {verb} {prep} {dest}",
                  "a helper {verb} {part} {prep} {dest}", "a student {verb} {part} {prep} {dest}",
                  "the operator {verb} {part} {prep} {dest}", "staff {verb} {part} {prep} {dest}"),
    "CHECK_LATER": ("a colleague {verb} {part} {prep} {dest}", "the team {verb} {part} {prep} {dest}",
                    "a technician {verb} {part} {prep} {dest}", "somebody {verb} {part} {prep} {dest}",
                    "a fitter {verb} {part} {prep} {dest}", "{part} was carried over and {verb} {prep} {dest}",
                    "a mechanic {verb} {part} {prep} {dest}", "{part} was unpacked and {verb} {prep} {dest}",
                    "the installer {verb} {part} {prep} {dest}"),
}
# State clauses. Every entry is (persist, undo, redo, redo_undone). `persist` and `undo` hold exactly the same words in another
# order, and so do `redo` and `redo_undone`: no word occurs only in the changing or only in the non-changing class, and the
# state is carried by the order of the events alone. Each clause has at most nine words.
CLAUSE_STATES = ("persist", "undo", "redo", "redo_undone")
CLAUSE_SETS = {
    "FIRST_USE": (
        ("and the change was undone after, not before, today's measurement", "and the change was undone before, not after, today's measurement",
         "and after undoing and redoing, today's measurement preceded another undoing", "and after undoing and redoing, another undoing preceded today's measurement"),
        ("and today's measurement came before the change was reversed", "and the change was reversed before today's measurement came",
         "and then came reversal, remaking, today's measurement, then reversal", "and then came reversal, remaking, reversal, then today's measurement"),
        ("and first came today's measurement, then a reversal", "and first came a reversal, then today's measurement",
         "and first came reversal, redoing, today's measurement, then reversal", "and first came reversal, redoing, reversal, then today's measurement"),
        ("and today's measurement was next, with undoing only afterwards", "and undoing was next, with today's measurement only afterwards",
         "and next came undoing, repeating, today's measurement and undoing", "and next came undoing, repeating, undoing and today's measurement"),
        ("and what followed was today's measurement and then reversal", "and what followed was reversal and then today's measurement",
         "and what followed was reversal, remaking, today's measurement, reversal", "and what followed was reversal, remaking, reversal, today's measurement"),
        ("and the change was withdrawn after, not before, today's measurement", "and the change was withdrawn before, not after, today's measurement",
         "and then came withdrawal, remaking, today's measurement and withdrawal", "and then came withdrawal, remaking, withdrawal and today's measurement"),
        ("and today's measurement came first, the change's reversal second", "and the change's reversal came first, today's measurement second",
         "and after reversal and redoing, today's measurement preceded reversal", "and after reversal and redoing, reversal preceded today's measurement"),
        ("and today's measurement was followed by a reversal", "and a reversal was followed by today's measurement",
         "and a reversal, redoing, today's measurement and reversal followed", "and a reversal, redoing, reversal and today's measurement followed"),
        ("and today's measurement happened first, with reversal only later", "and reversal happened first, with today's measurement only later",
         "and there followed undoing, remaking, today's measurement, then undoing", "and there followed undoing, remaking, undoing, then today's measurement"),
        ("and reversal came after today's measurement, not before", "and reversal came before today's measurement, not after",
         "and the change saw undoing, redoing, today's measurement, then undoing", "and the change saw undoing, redoing, undoing, then today's measurement"),
    ),
    "CHECK_LATER": (
        ("and the change was reversed after, not before, today's measurement", "and the change was reversed before, not after, today's measurement",
         "and after reversal and redoing, today's measurement preceded another reversal", "and after reversal and redoing, another reversal preceded today's measurement"),
        ("and today's measurement came before the change was undone", "and the change was undone before today's measurement came",
         "and then came undoing, redoing, today's measurement, then undoing", "and then came undoing, redoing, undoing, then today's measurement"),
        ("and first came today's measurement, then undoing of the change", "and first came undoing of the change, then today's measurement",
         "and first came undoing, remaking, today's measurement, then undoing", "and first came undoing, remaking, undoing, then today's measurement"),
        ("and today's measurement was next, with withdrawal only afterwards", "and withdrawal was next, with today's measurement only afterwards",
         "and next came withdrawal, redoing, today's measurement and withdrawal", "and next came withdrawal, redoing, withdrawal and today's measurement"),
        ("and what followed was today's measurement and then withdrawal", "and what followed was withdrawal and then today's measurement",
         "and what followed was withdrawal, remaking, today's measurement, withdrawal", "and what followed was withdrawal, remaking, withdrawal, today's measurement"),
        ("and today's measurement was followed by undoing the change", "and undoing the change was followed by today's measurement",
         "and undoing, redoing, today's measurement and undoing then followed", "and undoing, redoing, undoing and today's measurement then followed"),
        ("and today's measurement came first, the change's withdrawal second", "and the change's withdrawal came first, today's measurement second",
         "and after withdrawal and remaking, today's measurement preceded withdrawal", "and after withdrawal and remaking, withdrawal preceded today's measurement"),
        ("and today's measurement took place first, then a withdrawal", "and a withdrawal took place first, then today's measurement",
         "and there followed withdrawal, redoing, today's measurement, then withdrawal", "and there followed withdrawal, redoing, withdrawal, then today's measurement"),
        ("and withdrawal came after today's measurement, not before", "and withdrawal came before today's measurement, not after",
         "and the change saw withdrawal, remaking, today's measurement, then withdrawal", "and the change saw withdrawal, remaking, withdrawal, then today's measurement"),
        ("and today's measurement preceded the change being reversed", "and the change being reversed preceded today's measurement",
         "and reversal and remaking preceded today's measurement, then another reversal", "and reversal and remaking preceded another reversal, then today's measurement"),
    ),
}
N_PHRASES = (
    "a bit", "a little", "some amount", "a small amount", "a modest amount", "an unstated amount", "a certain amount",
    "a fairly small amount", "a very small amount", "a small unstated amount", "a rather modest amount", "an amount not given",
    "a fairly small unstated amount", "a rather small unstated amount", "some small amount",
    "an amount that is not given", "an amount that is not stated", "a not very large amount", "some amount or other",
    "an amount that is not given here", "a small amount or so", "more than a little", "a modest, unstated amount",
    "an amount that is not stated here",
)
def mover_n_candidates(adjective: str) -> tuple[str, ...]:
    """Non-numeric stand-ins for the amount of a moved part (an adjective in front of the part's name)."""

    a = adjective
    return (a, f"fairly {a}", f"rather {a}", f"very {a}", f"{a}, unmeasured", f"{a} and unmeasured", f"fairly {a}, unmeasured",
            f"rather {a} and unmeasured", f"very {a} and unmeasured", f"{a} and so far unmeasured", "unmeasured", "unlabelled",
            f"{a}, unlabelled", f"{a} and unlabelled", f"rather {a}, unlabelled", f"fairly {a}, unlabelled", f"quite {a}",
            f"somewhat {a}", f"quite {a}, unmeasured", f"{a} but unmeasured", f"{a} and as yet unmeasured",
            f"fairly {a}, not yet measured", f"rather {a}, as yet unmeasured",
            f"{a}, not measured", f"{a}, not yet weighed")


# A08: explicit isolation clause (flagged by design; kept outside the shortcut gates)
ISOLATION_CLAUSE = "and that object has nothing to do with the quantity asked for"

# (noun, preposition, place) triples of the three objects, for the generic destination-pattern check
POOL_COMPONENTS = {
    "S425": (("sphere", "on", "shelf"), ("sphere", "on", "bench"), ("plate", "on", "cart")),
    "S458": (("column", "on", "table"), ("column", "on", "crate"), ("tripod", "on", "ledge")),
    "S475": (("long pipe", "on", "rack"), ("short pipe", "on", "floor"), ("oil tank", "on", "pallet")),
    "S496": (("flask", "on", "counter"), ("flask", "on", "desk"), ("bottle", "on", "stool")),
    "S505": (("pump", "on", "pad"), ("pump", "on", "slab"), ("hose", "on", "mat")),
    "S551": (("pane", "on", "carriage"), ("pane", "on", "pedestal"), ("mirror", "on", "bracket")),
    "S606": (("detector", "on", "sled"), ("detector", "on", "tray"), ("camera", "on", "frame")),
    "S620": (("large spheres", "on", "pendulum's slides"), ("large spheres", "on", "museum model's slides"),
             ("brass cylinders", "on", "teaching balance's slides")),
    "S629": (("orb", "in", "chamber"), ("orb", "in", "jar"), ("block", "in", "oven")),
    "S656": (("stack", "on", "couch"), ("stack", "on", "board"), ("pile", "on", "chair")),
}
MOVER_VERBS = {"S458": ("fitted", "into", "the {q} column section"), "S475": ("wound", "onto", "the {q} layer"),
               "S496": ("joined", "to", "the {q} empty bulb"), "S656": ("fitted", "onto", "the {q} bundle")}

# --- formulas of the v1 base texts (review F5) ---------------------------------------------------------------------------------
# The classification is the one of pilot_specs; only model-specific formulas may stay in a base text. A standard formula is
# recognised by a distinctive substring of the wording it had, and a gate fails if that substring is back.
FORMULAS = {sid: tuple(ps.SPECS[sid].formulas) for sid in ps.PILOT_IDS}
STANDARD_FORMULA_MARKERS = {
    "S496": ("N kB [ln", "λ = h divided", "five halves"),
    # batch 3
    "S516": ("balances the weight of the column",),
    # batch 2 (A12 addendum 2, rule 9)
    "S545": ("square of the difference of the two wave numbers",),
    "S566": ("energy fluence of the photons there times",),
    "S631": ("one divided by the square root of one less", "by the factor one over"),
    "S505": ("times L over D", "plus the head lost to friction", "plus the speed head"),
    "S551": ("component times the gradient",),
    "S606": ("divided by the square root of eight", "two d sin"),
    "S629": ("T⁴ per unit area", "spread over four π r²"),
    # batch 4
    "S645": ("M L² over three", "two π times the square root"),
    "S647": ("one plus (two ζ r)²",),
    "S581": ("difference of one over two squared", "h c divided by"),
    # batch 5
    "S654": ("h c over",),
    "S658": ("h c over",),
    "S653": ("halves it again",),
    "S596": ("times that field",),
    "S641": ("one third of its mass", "square root of the moving mass"),
    # batch 6
    "S621": ("T⁴ per unit area", "λ = b / T"),
    "S368": ("three-halves power",),
    # batch 7
    "S584": ("sin²", "cos²"),
    "S655": ("m c²",),
    "S665": ("equals the heat rejected",),
    # batch 8
    "S626": ("divided by four π r²", "momentum I/c"),
    "S536": ("exponential of minus", "ten times the common logarithm"),
    "S534": ("sum of c and the speed", "c divided by its frequency"),
    "S525": ("square root of g times",),
    "S309": ("π D sin",),
    # batch 9
    "S523": ("square root of the tension", "square of the angular frequency"),
    "S362": ("twice pi times", "plus one half, times"),
    # batch 10
    "S363": ("square root of two over the length", "sine of twice pi times"),
    "S608": ("two d sin", "one + α"),
    # batch 11
    "S254": ("exp(−αx)",),
    "S531": ("area of a sphere", "common logarithm"),
    "S659": ("times (r_ref/r) squared", "to the power of x over"),
}

# Displayed numerals that the solver does not use: symbol -> (unit, quantity type, description). Every digit of a base text
# is rendered from a graph input, the D2 node, a scene value or one of these (p5d.displayed_inputs).
CONTEXT_INPUTS = {
    "wall": ("mm", "length", "thickness of the metal wall of the long pipe"),
    "bore": ("mm", "length", "radius of the open bore of the long pipe before any session"),
    "dp": ("cm", "length", "distance from the nozzle to the range-shifter plate"),
}
