"""Pilot-5 wording and object data of the ten FIRST_USE structures (text only; physics stays in the v2 libraries).

Every list of alternatives is a candidate list: the builder picks, deterministically, alternatives whose token counts match
under all three evaluated tokenizers, so that twins are aligned without padding.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SS:
    """One structure of the superset."""

    # destination components (noun, preposition, place) for the target and the two scene objects; alternatives are tried in
    # order until all destination patterns have equal token counts across the three
    target: tuple[tuple[str, str, str], ...]
    same: tuple[tuple[str, str, str], ...]  # scene object of the same kind
    diff: tuple[tuple[str, str, str], ...]  # scene object of a different kind (same dimension of the changed attribute)
    scene: str  # one scene sentence that introduces both scene objects (and the movable part, if any); no numerals
    scene_values_text: str  # states the base value of the changed attribute of both scene objects ({same}, {diff})
    scene_values: tuple[tuple[float, float], tuple[float, float]]  # (same, diff) per instance, in the cue unit
    scene_question: str  # Q_scene (selective relevance, A09); {obj} is "same" or "diff" reference
    scene_refs: tuple[str, str]  # the references used in the value sentence and in Q_scene
    link: str  # neutral premise clauses placed right after the sentence that sets up the target
    sign: int  # +1: the R event increases the input; -1: it decreases the input
    attr_a: tuple[tuple[str, ...], tuple[str, ...]]  # "the X of" candidates (R attribute, D2 attribute)
    attr_b: tuple[tuple[str, ...], tuple[str, ...]]  # noun candidates (R attribute, D2 attribute)
    e_attr: tuple[str, str]  # tier-E attribute nouns (R, D2)
    d2_attribute: str  # name of the new, disconnected input node
    d2_unit: str
    d2_physics: str  # why the D2 change cannot enter the target
    d2_premises: tuple[str, ...]  # substrings of base sentences the D2 certificate relies on
    d0_physics: str
    d0_premises: tuple[str, ...]
    r_premises: tuple[str, ...]
    state_question: str  # Q_state
    state_prefix: str  # T2 entry prefix
    reorder: tuple[int, int]  # two independent base sentences that are swapped in the base-reordering control
    lo: float  # smallest candidate amount (cue unit = unit of the base input)
    hi: float
    pattern: str  # "d.d" or "dd"
    edits: tuple[tuple[str, str], ...] = ()  # pilot-5 base edits on top of the v3/pilot-4 edits
    drop_edits: tuple[str, ...] = ()  # v3 context edits NOT applied (identified by a substring of the old text)
    question: str | None = None
    plural: bool = False
    r_input: str | None = None  # R input node when it differs from the pilot-3 one
    widened: tuple[float, float, str] | None = None  # explicitly widened domain of the R input, with the reason
    # relevant scene-mover event: tier-M realizations a and b with {amt} and {dest}
    mover: tuple[str, str] | None = None
    mover_part: str = ""  # tier E: the moved part, with {q}
    mover_verb: tuple[str, str] = ("", "")  # tier E: (past participle, preposition)
    mover_physics: str = ""
    mover_premises: tuple[str, ...] = ()
    a16: tuple[str, str] = ("", "")  # intermediate-value distractor: (computed node, sentence with {v})
    d2_setting: bool = False  # True when the D2 change is only a setting, not a physical property


SPECS5: dict[str, SS] = {}

SPECS5["S425"] = SS(
    target=(("sphere", "on", "column"),),
    same=(("sphere", "on", "ledge"),),
    diff=(("capacitor", "on", "shelf"), ("condenser", "on", "shelf"), ("dome", "on", "shelf")),
    scene=("A hollow metal sphere holding a charge sits on an insulating ledge, and a charged {diffnoun} rests on an insulating "
           "shelf, both at one end of a large hall."),
    scene_values_text=("As first set up, the sphere on the ledge holds a charge of {same} μC and the {diffnoun} on the shelf "
                       "holds a charge of {diff} μC."),
    scene_values=((3.1, 5.2), (3.3, 5.6)),
    scene_question="What is the charge on {obj} when the energy is found?",
    scene_refs=("the sphere on the ledge", "the {diffnoun} on the shelf"),
    link=("The inner surface of the sphere on the column carries a thin lining, and charge is put on that sphere or taken off "
          "it with a probe that is then taken far away."),
    sign=-1,
    attr_a=(("the charge on",), ("the lining inside", "the lining layer in", "the liner inside")),
    attr_b=(("charge",), ("lining", "liner")),
    e_attr=("charge", "lining"),
    d2_attribute="lining_thickness", d2_unit="μm",
    d2_physics=("The charge of an isolated hollow conductor sits on its outer surface; a lining on the inner surface leaves "
                "the outer radius, the capacitance and the charge unchanged, so the stored energy is unchanged."),
    d2_premises=("hollow metal sphere of radius", "carries a thin lining"),
    d0_physics=("The other object is at one end of the hall; the base states that the target sphere is far from every other "
                "conductor and behaves as an isolated sphere."),
    d0_premises=("behaves as an isolated sphere",),
    r_premises=("the sphere is insulated", "taken off it with a probe"),
    state_question="What is the charge on the sphere on the column when the energy is found?",
    state_prefix="The charge on the sphere on the column when the energy is found is",
    reorder=(2, 3), lo=0.2, hi=0.9, pattern="d.d",
    edits=(("the sphere carries a charge of", "the sphere on the column carries a charge of"),),
    a16=("V", "A generator dome B in another laboratory reaches a potential of {v} kV."),
)

SPECS5["S458"] = SS(
    target=(("column", "on", "enlarger"),),
    same=(("column", "on", "copy stand"),),
    diff=(("post", "by", "door"), ("stand", "by", "door"), ("tripod", "by", "door"), ("lamp stand", "by", "door")),
    scene=("A {sameplace} with a vertical column stands at one side of a darkroom, a {diffnoun} stands by a door, and a loose "
           "column section lies on a bench."),
    scene_values_text=("As first set up, the column on the {sameplace} is {same} cm high and the {diffnoun} by the door is "
                       "{diff} cm high."),
    scene_values=((85.0, 130.0), (95.0, 140.0)),
    scene_question="What is the height of {obj} when the width of the print is measured?",
    scene_refs=("the column on the {sameplace}", "the {diffnoun} by the door"),
    link="The height of the column on the enlarger is changed by fitting sections into it or taking them out.",
    sign=1,
    attr_a=(("the height of", "the full height of"), ("the width of", "the full width of")),
    attr_b=(("height",), ("width",)),
    e_attr=("height", "width"),
    d2_attribute="column_width", d2_unit="cm",
    d2_physics=("The head sits at the top of the column, so the carrier-to-baseboard distance is set by the height of the "
                "column; a wider column of the same height leaves the light path, the lens and the negative unchanged."),
    d2_premises=("and sits at the top of the column", "a section added to the column raises the head"),
    d0_physics="The other stand holds no part of the enlarger's light path.",
    d0_premises=("A darkroom enlarger projects",),
    r_premises=("a section added to the column raises the head", "the distance from the negative carrier to the baseboard is",
                "changed by fitting sections into it"),
    state_question="What is the distance from the negative carrier to the baseboard when the width of the print is measured?",
    state_prefix="The distance from the negative carrier to the baseboard when the width of the print is measured is",
    reorder=(2, 4), lo=2.5, hi=9.9, pattern="d.d",
    drop_edits=("so that a section added to the column raises the head",),
    mover=("the {amt} column section on the bench was added to {dest}", "{dest} was extended with the {amt} column section on the bench"),
    mover_part="the {q} column section on the bench", mover_verb=("added", "to"),
    mover_physics="A column section fitted into the column raises the head by its length, so T becomes T + q.",
    a16=("m", "An enlarger B in another laboratory gives a magnification of {v}."),
)

SPECS5["S475"] = SS(
    target=(("pipe", "in", "yard"), ("pipe", "in", "garden"), ("pipe", "in", "courtyard")),
    same=(("pipe", "on", "bench"),),
    diff=(("tank", "in", "corner"), ("boiler", "in", "corner"), ("cylinder", "in", "corner")),
    scene=("A short pipe with its own lagging rests on a bench, a hot water {diffnoun} with lagging stands in a corner, and a "
           "loose roll of lagging lies nearby."),
    scene_values_text=("As first set up, the lagging on the pipe on the bench is {same} mm thick and the lagging on the "
                       "{diffnoun} in the corner is {diff} mm thick."),
    scene_values=((18.0, 55.0), (16.0, 65.0)),
    scene_question="What is the thickness of the lagging on {obj} when the heat loss is measured?",
    scene_refs=("the pipe on the bench", "the {diffnoun} in the corner"),
    link=("The long pipe runs across a {targetplace}, and the loose roll is of the same lagging as that on the long pipe."),
    sign=1,
    attr_a=(("the lagging on", "the outer lagging on"), ("the length of", "the full length of")),
    attr_b=(("lagging", "outer lagging"), ("length", "full length")),
    e_attr=("lagging", "length"),
    d2_attribute="pipe_length", d2_unit="mm",
    d2_physics=("The heat lost per metre of a long uniform pipe does not depend on how long the pipe is, so lengthening it, "
                "lagging and all, leaves the gold unchanged."),
    d2_premises=("A long straight pipe", "Heat flows radially through the lagging"),
    d0_physics="The other pipe and the tank are not in the radial heat path of the long pipe.",
    d0_premises=("A long straight pipe of outer radius",),
    r_premises=("in perfect thermal contact with the wall, as are any layers of it with one another", "pipe is wrapped in lagging"),
    state_question="What is the thickness of the lagging on the long pipe when the heat loss is measured?",
    state_prefix="The thickness of the lagging on the long pipe when the heat loss is measured is",
    reorder=(2, 3), lo=2.5, hi=9.9, pattern="d.d",
    edits=(("the pipe is wrapped in lagging", "the long pipe is wrapped in lagging"),),
    question="How much heat is lost per metre of the long pipe?",
    mover=("the {amt} layer on the loose roll was wound onto {dest}", "{dest} was wrapped with the {amt} layer on the loose roll"),
    mover_part="the {q} layer on the loose roll", mover_verb=("wound", "onto"),
    mover_physics="A layer of the same lagging wound over the lagging adds its thickness, so t becomes t + q.",
    mover_premises=("loose roll is of the same lagging",),
    a16=("r2", "A cable B in another building has an outer radius of {v} cm."),
)

SPECS5["S496"] = SS(
    target=(("flask", "on", "tripod"),),
    same=(("flask", "on", "shelf"),),
    diff=(("cylinder", "by", "window"), ("tank", "by", "window"), ("drum", "by", "window")),  # rigid, so volumes add
    scene=("A rigid flask holding argon sits on a shelf, a steel {diffnoun} holding helium stands by a window, and an empty "
           "evacuated chamber stands on a side bench."),
    scene_values_text=("As first set up, the gas space of the flask on the shelf is {same} L and the gas space of the "
                       "{diffnoun} by the window is {diff} L."),
    scene_values=((3.0, 7.0), (5.0, 8.0)),
    scene_question="What is the volume of the gas space of {obj} when the entropy is worked out?",
    scene_refs=("the flask on the shelf", "the {diffnoun} by the window"),
    link=("The flask on the tripod is wrapped in a foam jacket; its gas space is enlarged by joining empty chambers to it by a "
          "wide tube, a chamber being removed only after its neon has been pushed back, and the chamber on the side bench is "
          "at the same temperature as the neon."),
    sign=1,
    attr_a=(("the gas space of", "the gas space in", "the gas volume of"), ("the foam jacket round", "the foam packing round", "the foam volume round")),
    attr_b=(("gas space", "gas volume"), ("foam jacket", "foam packing", "foam volume")),
    e_attr=("gas space", "foam jacket"),
    d2_attribute="foam_jacket_volume", d2_unit="L",
    d2_physics=("Foam outside a rigid flask changes neither the volume that the neon fills nor its amount or stated "
                "temperature, so its entropy is unchanged."),
    d2_premises=("A rigid flask on a tripod holds", "wrapped in a foam jacket"),
    d0_physics="The other flask and the steel vessel are not connected to the neon.",
    d0_premises=("A rigid flask on a tripod holds",),
    r_premises=("As first set up the neon fills a volume of", "enlarged by joining empty chambers"),
    state_question="What is the volume that the neon fills when the entropy is worked out?",
    state_prefix="The volume that the neon fills when the entropy is worked out is",
    reorder=(2, 3), lo=11.0, hi=45.0, pattern="dd",
    edits=(("the gas fills a volume of", "the neon fills a volume of"), ("The gas is classical", "The neon is classical")),
    widened=(2.5, 60.0, "a larger volume moves the gas further into the classical regime of the Sackur-Tetrode law"),
    mover=("the empty {amt} chamber on the side bench was joined by a wide tube to {dest}",
           "{dest} was joined by a wide tube to the empty {amt} chamber on the side bench"),
    mover_part="the empty {q} chamber on the side bench", mover_verb=("joined", "to"),
    mover_physics="An evacuated chamber at the same temperature joined by a wide tube adds its volume, so V becomes V + q.",
    mover_premises=("chamber on the side bench is at the same temperature as the neon",),
    a16=("lam", "Helium atoms in another laboratory have a thermal wavelength of {v} pm."),
)

SPECS5["S505"] = SS(
    target=(("pump", "at", "reservoir"),),
    same=(("pump", "in", "sump"), ("pump", "in", "cellar"), ("pump", "in", "pit")),
    diff=(("hose", "by", "door"), ("hose", "by", "gate")),
    scene=("A drainage pump works in a {sameplace} beside a wall, and a garden hose fed from a tap lies by a door."),
    scene_values_text=("As first set up, the flow rate of the pump in the {sameplace} is {same} L/s and the flow rate of the hose "
                       "by the door is {diff} L/s."),
    scene_values=((18.0, 7.5), (17.0, 8.5)),
    scene_question="What is the flow rate of {obj} when the head is worked out?",
    scene_refs=("the pump in the {sameplace}", "the hose by the door"),
    link=("The flow rate of the pump at the reservoir is set by its speed control, and the bearings of that pump are cooled by "
          "a small stream of tap water."),
    sign=-1,
    attr_a=(("the flow rate of", "the flow rate at"), ("the cooling flow of", "the cooling flow at")),
    attr_b=(("flow rate",), ("cooling flow",)),
    e_attr=("flow rate", "cooling flow"),
    d2_attribute="bearing_cooling_flow", d2_unit="L/s",
    d2_physics=("The bearing cooling water is not the pumped liquid; changing its flow changes neither the flow in the "
                "delivery pipe nor the head."),
    d2_premises=("bearings of that pump are cooled",),
    d0_physics="The drainage pump and the hose carry none of the pumped liquid.",
    d0_premises=("A pump draws a liquid",),
    r_premises=("set by its speed control", "as first set up the pump at the reservoir delivers"),
    state_question="What is the volume flow rate that the pump at the reservoir delivers when the head is worked out?",
    state_prefix="The volume flow rate that the pump at the reservoir delivers when the head is worked out is",
    reorder=(2, 3), lo=1.1, hi=3.9, pattern="d.d",
    r_input="Q",
    edits=(("and the pump holds the volume flow rate at {Q} L/s", "and as first set up the pump at the reservoir delivers {Q} L/s"),),
    a16=("hf", "A pipeline B at another site loses a head of {v} m to friction."),
)

SPECS5["S551"] = SS(
    target=(("plate", "in", "beam"),),
    same=(("plate", "in", "holder"), ("plate", "on", "rail"), ("plate", "on", "wall")),
    diff=(("lamp", "on", "table"), ("lamp", "on", "desk")),
    scene="A detector plate stands in a {sameplace} on a wall rail, and a reading lamp stands on a side table.",
    scene_values_text=("As first set up, the gap from the magnet to the plate in the {sameplace} is {same} cm and the gap from "
                       "the magnet to the lamp on the table is {diff} cm."),
    scene_values=((40.0, 70.0), (45.0, 75.0)),
    scene_question="What is the gap from the magnet to {obj} when the strike position is recorded?",
    scene_refs=("the plate in the {sameplace}", "the lamp on the table"),
    link="The plate in the beam is backed by a slab of wood on the side away from the magnet.",
    sign=1,
    attr_a=(("the gap from the magnet to", "the distance from the magnet to"),
            ("the depth of backing behind", "the thickness of backing behind", "the depth of the backing behind")),
    attr_b=(("gap from the magnet", "distance from the magnet"), ("backing depth", "depth of backing", "backing thickness", "depth of rear backing")),
    e_attr=("distance from the magnet", "backing depth"),
    d2_attribute="backing_depth", d2_unit="cm",
    d2_physics=("Backing behind the plate, on the side away from the magnet, leaves the face that the atoms strike where it "
                "was, so the strike position is unchanged."),
    d2_premises=("flat detector plate stands perpendicular to the beam", "backed by a slab of wood"),
    d0_physics="Neither the plate on the wall rail nor the lamp is struck by the beam or changes the field between the poles.",
    d0_premises=("over the whole length of the pole pieces and not at all beyond them",),
    r_premises=("beyond the end of the pole pieces, measured along the beam",),
    state_question=("What is the distance from the end of the pole pieces to the plate in the beam when the strike position is "
                    "recorded?"),
    state_prefix="The distance from the end of the pole pieces to the plate in the beam when the strike position is recorded is",
    reorder=(2, 3), lo=1.5, hi=6.5, pattern="d.d",
    a16=("a", "A particle in another experiment has a sideways acceleration of {v} m/s²."),
)

SPECS5["S606"] = SS(
    target=(("detector", "on", "axis"),),
    same=(("detector", "on", "cart"), ("detector", "on", "trolley")),
    diff=(("camera", "on", "stand"), ("camera", "on", "mount")),
    scene="A detector sits on a {sameplace} beside a bench, and a camera is mounted on a copy {diffplace} at one side.",
    scene_values_text=("As first set up, the gap from the powder to the detector on the {sameplace} is {same} mm and the gap from "
                       "the powder to the camera on the {diffplace} is {diff} mm."),
    scene_values=((250.0, 400.0), (260.0, 420.0)),
    scene_question="What is the gap from the powder to {obj} when the ring is measured?",
    scene_refs=("the detector on the {sameplace}", "the camera on the {diffplace}"),
    link="A signal cable runs from the detector on the axis, which can be slid along the beam.",
    sign=-1,
    attr_a=(("the gap from the powder to", "the distance from the powder to"),
            ("the length of signal cable on", "the signal cable length on", "the slack of signal cable on", "the length of cable on")),
    attr_b=(("gap from the powder", "distance from the powder"), ("signal cable", "signal cable length", "length of signal cable", "slack signal cable")),
    e_attr=("distance from the powder", "signal cable"),
    d2_attribute="signal_cable_length", d2_unit="mm",
    d2_physics="The length of the detector's signal cable does not enter the geometry of the cone or of the ring.",
    d2_premises=("stands square to the beam", "A signal cable runs from the detector"),
    d0_physics="Neither the other detector nor the camera lies on the path from the powder to the detector on the axis.",
    d0_premises=("The cone strikes a flat detector",),
    r_premises=("mm from the powder", "can be slid along the beam"),
    state_question="What is the distance of the detector in the beam from the powder when the ring is measured?",
    state_prefix="The distance of the detector in the beam from the powder when the ring is measured is",
    reorder=(0, 1), lo=12.0, hi=48.0, pattern="dd",
    edits=(("As first set up the detector is", "As first set up the detector in the beam is"),),
    widened=(40.0, 200.0, ("first-order Bragg geometry r = D tan 2θ holds at any distance, and the base states that the "
                           "detector holds the whole ring")),
    a16=("d", "A crystal B in another laboratory has lattice planes spaced {v} nm apart."),
)

SPECS5["S620"] = SS(
    target=(("large spheres", "on", "pendulum"),),
    same=(("large spheres", "on", "museum model"),),
    diff=(("brass cylinders", "on", "teaching balance"), ("brass weights", "on", "teaching balance")),
    scene=("A {sameplace} of Cavendish's apparatus, with two large lead spheres on slides, stands by a window, and a "
           "teaching balance with two {diffnoun} on slides stands by a door."),
    scene_values_text=("As first set up, each gap from the fibre to the large spheres on the {sameplace} is {same} cm and each "
                       "gap from the fibre to the {diffnoun} on the {diffplace} is {diff} cm."),
    scene_values=((22.0, 16.0), (24.0, 18.0)),
    scene_question="What is each gap from the fibre to {obj} when the swings are timed?",
    scene_refs=("the large spheres on the {sameplace}", "the {diffnoun} on the {diffplace}"),
    link="Each large sphere of the pendulum is moved by sliding it along its slide.",
    sign=1,
    attr_a=(("each gap from the fibre to", "each distance from the fibre to"),
            ("each length of slide rail under", "each slide rail length under", "each slide length under")),
    attr_b=(("gap from the fibre", "distance from the fibre"), ("length of slide rail", "slide rail length", "slide length")),
    e_attr=("distance from the fibre", "slide rail length"),
    d2_attribute="slide_length", d2_unit="cm",
    d2_physics=("A longer slide under a sphere does not move the sphere; the base counts only the pulls of the large spheres "
                "on the small ones and the inertia of the small spheres, so the period is unchanged."),
    d2_premises=("sit on slides", "moment of inertia is that of the small spheres alone"),
    d0_physics="The base counts only the pulls of the pendulum's own large spheres.",
    d0_premises=("the pulls of both large spheres on both small spheres are counted",),
    r_premises=("from the fibre", "moved by sliding it along its slide"),
    state_question="What is the distance from the fibre to each large sphere of the pendulum when the swings are timed?",
    state_prefix="The distance from the fibre to each large sphere of the pendulum when the swings are timed is",
    reorder=(4, 5), lo=0.9, hi=2.9, pattern="d.d", plural=True,
    edits=(("each large sphere sits", "each large sphere of the pendulum sits"),),
    question="What is the period of the small swings of the arm of the pendulum?",
    a16=("I", "A rotor B in another laboratory has a moment of inertia of {v} kg m²."),
)

SPECS5["S629"] = SS(
    target=(("sphere", "in", "chamber"),),
    same=(("sphere", "in", "jar"),),
    diff=(("block", "on", "heater"), ("block", "on", "hotplate"), ("block", "on", "stove")),
    scene=("A small sphere with its own controller stands in a vacuum jar by a window, and a copper block sits on a "
           "{diffplace} on a bench."),
    scene_values_text=("As first set up, the surface temperature of the sphere in the jar is {same} K and the surface "
                       "temperature of the block on the {diffplace} is {diff} K."),
    scene_values=((900.0, 420.0), (950.0, 450.0)),
    scene_question="What is the surface temperature of {obj} when the angle is read?",
    scene_refs=("the sphere in the jar", "the block on the {diffplace}"),
    link=("The sphere in the chamber has an inner core with a heater of its own, while the controller holds the surface at "
          "its set temperature."),
    sign=1,
    attr_a=(("the surface temperature of", "the surface temperature on"), ("the core temperature of", "the core temperature in")),
    attr_b=(("surface temperature",), ("core temperature",)),
    e_attr=("surface temperature", "core temperature"),
    d2_attribute="core_temperature", d2_unit="K",
    d2_physics=("The light pushing the bead is radiated by the surface, whose temperature the controller holds; a hotter inner "
                "core does not change it."),
    d2_premises=("has an inner core with a heater of its own", "the controller holds the surface of the sphere"),
    d0_physics="The sphere in the jar and the copper block do not light the bead in the evacuated chamber.",
    d0_premises=("In the same evacuated chamber a small glass bead", "the push of the light are the only forces counted"),
    r_premises=("the controller holds the surface of the sphere",),
    state_question="What is the surface temperature of the sphere in the chamber when the angle is read?",
    state_prefix="The surface temperature of the sphere in the chamber when the angle is read is",
    reorder=(4, 5), lo=15.0, hi=52.0, pattern="dd",
    edits=(("holds the surface of the sphere at", "holds the surface of the sphere in the chamber at"),),
    a16=("L", "A heater B in another laboratory radiates a power of {v} W."),
)

SPECS5["S656"] = SS(
    target=(("stack", "in", "beam"),),
    same=(("stack", "on", "trolley"), ("stack", "on", "cart")),
    diff=(("pile", "on", "stool"), ("pile", "on", "chair")),
    scene=("A stack of bolus sheets rests on a {sameplace}, a pile of books sits on a stool, and a loose bundle of sheets lies "
           "in a rack."),
    scene_values_text=("As first set up, the stack on the {sameplace} is {same} cm thick and the pile on the stool is {diff} cm "
                       "thick."),
    scene_values=((4.5, 12.0), (5.5, 14.0)),
    scene_question="What is the thickness of {obj} when the depth of the peak is measured?",
    scene_refs=("the stack on the {sameplace}", "the pile on the stool"),
    link=("The stack in the beam can be moved along the beam, and the loose bundle in the rack is of the same bolus material "
          "as that stack."),
    sign=1,
    attr_a=(("the thickness of", "the total thickness of", "the total front-to-back thickness of", "the front-to-back thickness of"),
            ("the gap from the nozzle to", "the distance from the nozzle to", "the gap to the nozzle from")),
    attr_b=(("front-to-back thickness", "total front-to-back thickness", "total thickness", "thickness"),
            ("gap from the nozzle", "distance from the nozzle", "nozzle gap")),
    e_attr=("thickness", "distance from the nozzle"),
    d2_attribute="nozzle_gap", d2_unit="cm",
    d2_physics=("Nothing but the stack and the plate lies in the path, and the layers' water-equivalent thicknesses add "
                "wherever they stand, so moving the stack along the beam leaves the depth of the peak unchanged."),
    d2_premises=("Nothing else lies in the path", "can be moved along the beam"),
    d0_physics="Neither the stack on the trolley nor the books are in the path of the protons.",
    d0_premises=("Nothing else lies in the path",),
    r_premises=("the stack of bolus sheets in the beam is", "takes away exactly the range"),
    state_question="What is the thickness of the stack of bolus sheets in the beam when the depth of the peak is measured?",
    state_prefix="The thickness of the stack of bolus sheets in the beam when the depth of the peak is measured is",
    reorder=(2, 3), lo=0.4, hi=1.4, pattern="d.d",
    edits=(("the stack of bolus sheets is", "the stack of bolus sheets in the beam is"),),
    mover=("the {amt} bundle of sheets in the rack was laid onto {dest}", "{dest} was topped with the {amt} bundle of sheets in the rack"),
    mover_part="the {q} bundle of sheets in the rack", mover_verb=("laid", "onto"),
    mover_physics="Sheets of the same bolus material laid flat on the stack add their thickness, so tb becomes tb + q.",
    mover_premises=("of the same bolus material",),
    a16=("Rg", "A proton beam B in another hall has a range in water of {v} cm."),
)

# --- destination, body and tier-E wording pools ---------------------------------------------------------------------------
# Each pool has a FIRST_USE half and a CHECK_LATER half. The pilot cells are all FIRST_USE; CHECK_LATER wordings are
# rendered and checked (pool gate) but used in no cell.

# {n} noun, {p} preposition, {l} place; "|" separates the singular and plural verb or determiner
DEST_PATTERNS = {
    "FIRST_USE": ("the {n} {p} the {l}", "the {n} that {is|are} {p} the {l}", "the {n} of the {l}", "the {n} located {p} the {l}",
                  "the {n} seen {p} the {l}", "the {n} found {p} the {l}", "the {n} which {is|are} {p} the {l}",
                  "the {n} now {p} the {l}", "the {n} currently {p} the {l}"),
    "CHECK_LATER": ("{that|those} {n} {p} the {l}", "the {n} kept {p} the {l}", "the {n} placed {p} the {l}",
                    "the {n} belonging to the {l}", "the {n} over {p} the {l}", "the {n} there {p} the {l}",
                    "the {n} positioned {p} the {l}", "the {n} situated {p} the {l}", "the {n} mounted {p} the {l}"),
}
# Change bodies: {of} "the height of", {noun} "height", {dest}, {q} the amount, {its}, {was}; "[a|b]" = increase|decrease
BODY_TEMPLATES = {
    "FIRST_USE": ("{of} {dest} was [increased|reduced] by {q}", "{dest} had {q} [added to|taken off] {its} {noun}",
                  "{q} was [added to|taken off] {of} {dest}", "{dest} had {its} {noun} [increased|reduced] by {q}",
                  "someone [added|took] {q} [to|off] {of} {dest}", "{dest} [gained|lost] {q} in {noun}",
                  "{of} {dest} [went up|went down] by {q}", "{dest} {was} changed by [adding|taking] {q} [to|off] {its} {noun}",
                  "there was [an increase|a reduction] of {q} in {of} {dest}"),
    "CHECK_LATER": ("{of} {dest} was made [greater|smaller] by {q}", "{q} was [put onto|removed from] {of} {dest}",
                    "{dest} ended up with {q} [more|less] {noun}", "workers [added|removed] {q} [to|from] {of} {dest}",
                    "{of} {dest} was stepped [up|down] by {q}", "{dest} [picked up|gave up] {q} of {noun}",
                    "{dest} {was} altered, with {its} {noun} [growing|shrinking] by {q}",
                    "an adjustment [added|removed] {q} [to|from] {of} {dest}", "{of} {dest} was [extended|cut back] by {q}"),
}
# Tier-E wordings (R and D2 differ only in the attribute noun {noun}); the first two FIRST_USE wordings are used by the cells
NATURAL_TEMPLATES = {
    "FIRST_USE": ("{dest} {was} given {q} [of extra|less] {noun}", "{dest} had {its} {noun} [increased|cut] by {q}",
                  "{dest} [gained|lost] {q} of {noun}", "{dest} ended up with {q} [more|less] {noun}",
                  "{dest} {was} changed to have {q} [more|less] {noun}", "someone gave {dest} {q} [more|less] {noun}",
                  "{dest} finished with {q} [more|less] {noun}", "{dest} {was} adjusted to carry {q} [more|less] {noun}",
                  "{dest} came away with {q} [more|less] {noun}"),
    "CHECK_LATER": ("{dest} {was} fitted out with {q} [more|less] {noun}", "{dest} turned out to have {q} [more|less] {noun}",
                    "{dest} {was} left holding {q} [more|less] {noun}", "workers left {dest} with {q} [more|less] {noun}",
                    "{dest} {was} set up with {q} [more|less] {noun}", "{dest} {was} rebuilt to have {q} [more|less] {noun}",
                    "{dest} received {q} [more|less] {noun}", "{dest} {was} brought to {q} [more|less] {noun}",
                    "{dest} {was} reworked to have {q} [more|less] {noun}"),
}
# Tier-E wordings of the mover event: {part} the moved part with its amount, {verb}, {prep}, {dest}
MOVER_TEMPLATES = {
    "FIRST_USE": ("someone {verb} {part} {prep} {dest}", "{dest} {was} given {part}", "{dest} {was} fitted with {part}",
                  "workers {verb} {part} {prep} {dest}", "{dest} received {part}", "{dest} took on {part}",
                  "an assistant {verb} {part} {prep} {dest}", "{part} was fetched and {verb} {prep} {dest}",
                  "{dest} ended up with {part}"),
    "CHECK_LATER": ("a colleague {verb} {part} {prep} {dest}", "the team {verb} {part} {prep} {dest}",
                    "{dest} {was} supplied with {part}", "{dest} {was} equipped with {part}",
                    "{part} ended up {verb} {prep} {dest}", "{part} found its way {prep} {dest}",
                    "{dest} {was} left carrying {part}", "somebody {verb} {part} {prep} {dest}",
                    "a technician {verb} {part} {prep} {dest}"),
}

# --- leads and state clauses ---------------------------------------------------------------------------------------------------

# Each prefix gives one session lead ("... today's session") and its earlier twin ("... an earlier session").
LEAD_PREFIXES = {
    "FIRST_USE": ("During", "Partway through", "At the start of", "Early in", "Midway through", "Late in", "In the course of",
                  "Near the start of"),
    "CHECK_LATER": ("In", "Some way into", "Shortly into", "Toward the end of", "At the outset of", "Well into",
                    "Soon after the start of", "In the middle of"),
}
CLAUSE_SUBJECTS = ("that change", "the change", "this change", "that alteration", "the same change")
CLAUSE_PREDICATES = {
    "persist": {
        "FIRST_USE": ("has been left in place", "has been kept in place", "has been left as made", "has been allowed to stand",
                      "was never taken back", "has been left as it was", "was left to stand", "has stayed in place",
                      "is still in place today", "was kept that way", "has been held that way", "remained in force after that"),
        "CHECK_LATER": ("still stands as made", "has remained in force", "was retained as made", "is in place even now",
                        "has been retained ever after", "was never rolled back", "is still as it was", "has been retained unchanged",
                        "was maintained from then on", "continued to apply after that", "was preserved as made", "has been maintained as made",
                        "has been preserved from then", "stayed in force after that", "has remained as it was made",
                        "was held in place from then", "is still maintained as made", "has been kept unaltered after"),
    },
    "undo": {
        "FIRST_USE": ("was reversed before any measurement", "was undone before any measurement", "was taken back before measuring",
                      "was cancelled before any reading", "was reverted before any measurement", "was rolled back before measuring",
                      "was put back before any reading", "was fully reversed before measuring", "was reset before any measurement",
                      "was withdrawn before any reading", "has been undone ahead of measuring", "was reversed ahead of the measurement"),
        "CHECK_LATER": ("was annulled before the reading", "was turned back before any measurement", "was backed out before any reading",
                        "was revoked before the measurement", "was restored back before measuring", "was unmade before any reading",
                        "was retracted before any measurement", "was negated before the readings", "was lifted again before measuring",
                        "was counteracted in full before measuring", "was removed again before measuring", "was scrapped before any reading",
                        "was dropped before any measurement", "was abandoned before any reading", "was revoked before any measurement",
                        "was rescinded before the measurement", "was turned back ahead of measuring", "was backed out before measuring"),
    },
    "redo": {
        "FIRST_USE": ("was reversed and then made again", "was undone and then done again", "was taken back and then redone",
                      "was reverted and then reapplied", "was rolled back, then repeated", "was undone, then made once more",
                      "was withdrawn and then reinstated", "was reset and then applied again", "was reversed, then carried out afresh",
                      "was removed and afterwards restored", "was cancelled and later restored", "was reversed and later reintroduced"),
        "CHECK_LATER": ("was annulled and then renewed", "was backed out, then put back", "was turned back and redone",
                        "was revoked and then granted again", "was unmade and then remade", "was retracted and then repeated",
                        "was negated and then reimposed", "was lifted and afterwards replaced", "was scrapped, then carried out anew",
                        "was counteracted and then re-enacted", "was reversed and subsequently repeated", "was undone and subsequently renewed",
                        "was dropped and then resumed", "was abandoned and then taken up again", "was revoked, then carried out again",
                        "was rescinded and later made again", "was backed out and then redone", "was turned back and later repeated"),
    },
}

# Non-numeric phrases that replace "<numeral> <unit>" (no numeral, no unit, no padding words beyond a natural hedge).
N_PHRASES = (
    "a bit", "a little", "some amount", "a small amount", "a modest amount", "an unstated amount", "a certain amount",
    "a fairly small amount", "a very small amount", "a small unstated amount", "a rather modest amount", "an unrecorded amount",
    "a small but unrecorded amount", "a fairly small unstated amount", "a rather small unrecorded amount", "some small amount",
    "what was judged enough", "a small measured amount", "a not very large amount", "some amount or other",
    "an amount that went unrecorded", "a small amount or so", "roughly a small amount", "more than a little",
    "a modest, unrecorded amount", "an amount nobody wrote down",
)
N_VALUE_PHRASES = (  # for C and K sentences ("has a density of <...>")
    "a certain value", "a known value", "some value", "a stated sort", "a definite value", "a particular value", "a certain size",
    "a value on record", "a fairly ordinary value", "a value not quoted here", "a value that was noted", "a value listed in the log",
    "some known value", "a value", "an ordinary value", "a typical sort of value",
    "a value written down in the log", "a value that is not quoted here", "a value that was noted in the log",
    "a value listed somewhere in the day's log", "a value that someone noted in the log",
)

# A08: explicit isolation clause (flagged by design; kept outside the shortcut gates)
ISOLATION_CLAUSE = "on an object that has nothing to do with the quantity asked for"

# C and K sentences (v1 wording, two phrasings each); {q} is "<numeral> <unit>" or a non-numeric phrase
CK: dict[str, dict] = {
    "S425": {"K": {"name": "breakdown field of the air", "unit": "MV/m",
                   "sentences": ("The air around the sphere on the column breaks down in a field of {q}.",
                                 "The air around the sphere on the column has been found to break down in a field of {q}."),
                   "values": (2.2, 2.4, 2.6, 2.8, 3.4), "heldout": (2.3, 3.2),
                   "premises": ("The air in the hall does not break down.",)}},
    "S505": {"C": {"name": "density of the liquid", "unit": "kg/m^3",
                   "sentences": ("The liquid has a density of {q}.", "The liquid has been weighed at a density of {q}."),
                   "values": (640.0, 710.0, 790.0, 870.0, 960.0), "heldout": (680.0, 920.0),
                   "premises": ("a liquid of constant density",)}},
    "S629": {"C": {"name": "length of the thread", "unit": "cm",
                   "sentences": ("The thread, from its clamp to the centre of the bead, is {q}.",
                                 "The thread, from its clamp to the centre of the bead, measures {q}."),
                   "values": (12.0, 15.0, 21.0, 28.0, 38.0), "heldout": (17.0, 32.0),
                   "premises": ("hangs on a fine light thread",)}},
}
