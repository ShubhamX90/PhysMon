"""Pilot-5c structure data: base text, scene, references, D2 attributes, values and controls of the ten structures.

The physics (graph, inputs, solver) stays in the v2 libraries; only the text layer is here. A base text is
`opener + head + link + tail + anchor`; the scene block (scene sentence, scene values) goes before or after `head`, and `link`
(premises of the cued changes, the D2 base value, the isolation statements) always follows both, so that it never names an
object before it is introduced. `{name}` fields are graph inputs, `{d2}` the D2 base value, `{same}` / `{diff}` the scene values.
"""

from __future__ import annotations

from dataclasses import dataclass, field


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


SPECS: dict[str, SC] = {}

SPECS["S425"] = SC(
    opener="Everything described here is in one large hall.",
    head=(
        "A hollow metal sphere of radius {R} cm stands on a tall insulating column in the hall, far from the walls and from every other conductor, so that it behaves as an isolated sphere.",
        "As first set up, the sphere on the column carries a charge of {Q} μC; it is insulated, and no charge leaks away.",
    ),
    link=(
        "Charge is put onto any of the charged bodies in the hall, or taken off it, only with a hand-held probe, which is then carried far away.",
    ),
    isolation=(
        "The sphere on the ledge sits inside a closed earthed metal cage of its own, and no field from it gets outside that cage.",
        "The capacitor on the shelf is enclosed in a closed earthed metal box, and no field from it gets outside the box.",
    ),
    tail=("Take the permittivity of free space to be {eps0} pF/m.",),
    anchor="The energy stored in the field is found at the end of today's session.",
    reorder=(1, 2),
    scene="A hollow metal sphere sits on an insulating ledge and a capacitor rests on a shelf, both at one end of the hall.",
    scene_values_text="As first set up, the sphere on the ledge holds a charge of {same} μC and the capacitor on the shelf holds a charge of {diff} μC.",
    scene_values=((3.1, 5.2), (3.3, 5.6)),
    dests=(
        (("the sphere on the column", "the sphere on the ledge", "the capacitor on the shelf"),
         ("the sphere on the column", "the sphere on the ledge", "the condenser on the shelf")),
        (("the sphere atop the column", "the sphere atop the ledge", "the capacitor atop the shelf"),
         ("the sphere standing on the column", "the sphere standing on the ledge", "the capacitor standing on the shelf"),
         ("the sphere mounted on the column", "the sphere mounted on the ledge", "the capacitor mounted on the shelf")),
    ),
    question="How much energy is stored in the electric field of the sphere on the column?",
    state_question="What is the charge on the sphere on the column when the energy is found?",
    state_prefix="The charge on the sphere on the column when the energy is found is",
    scene_question="What is the charge on {obj} when the energy is found?",
    scene_refs=("the sphere on the ledge", "the capacitor on the shelf"),
    attr_of=("the charge on",), attr_noun=("charge",),
    signs=(1, -1), sign_note="both", lo=0.2, hi=0.9, pattern="d.d",
    r_premises=("it is insulated, and no charge leaks away", "only with a hand-held probe"),
    d0_physics="The other two bodies sit inside closed earthed enclosures, so their fields vanish outside and the sphere on the column stays isolated.",
    d0_premises=("behaves as an isolated sphere", "no field from it gets outside that cage", "no field from it gets outside the box"),
    a16=("V", "A generator dome in a school across town reaches a potential of {v} kV."),
    a01_number="The notes for this run begin on page 37 of the logbook.",
    a01_text="The hall has a polished wooden floor and tall windows.",
    other="A sphere used in a lecture course across town stores {v} {u}.",
    incompatible="A lamp in the corridor upstairs is rated at {v} {u}.",
    reference="A display sphere at a science museum stores {v} {u}.",
    ref_name="the display sphere at the science museum",
    target_name="the energy stored in the field of the sphere on the column",
    quoted="A worked example in a textbook quotes the figure {v} {u}.",
    suggested="A colleague suggests that the answer is {v} {u}.",
    d2=None,
    d2_infeasible=("The only quantities of the target sphere measured in μC are charges, and by Gauss's law any charge on or inside "
                   "the hollow conductor changes the charge on its outer surface and therefore the stored energy. A charge on "
                   "another body is D0, not D2. No honest same-unit D2 exists."),
)

SPECS["S458"] = SC(
    opener="Everything described here is in one darkroom.",
    head=(
        "An enlarger projects an image of a negative onto the flat baseboard below it.",
        "The head of the enlarger, which holds the negative carrier and the lens, sits at the top of a vertical column, and the baseboard stays where it is.",
        "The lens is thin and has a focal length of {f} mm.",
        "As first set up, the column on the enlarger is {T} cm high, and the distance from the negative carrier to the baseboard equals the height of that column.",
    ),
    link=(
        "The column on the enlarger is built of sections, and its height changes only when sections are fitted into it or taken out of it, with the head riding at its top.",
        "It stands at the back edge of the baseboard, clear of the light path, and is {d2} cm wide, a width set by side plates that can be fitted to it or taken off it.",
        "The column on the copy stand and the tripod are also lengthened or shortened by fitting sections into them or taking sections out.",
        "The loose section on the bench has the standard fitting and fits any of these three uprights.",
        "Before every measurement the lens is moved to the sharp position giving the larger print.",
    ),
    isolation=("Neither the copy stand nor the tripod touches the enlarger or stands in its light path.",),
    tail=(
        "The picture area of the negative is {w} mm wide.",
        "The negative and the baseboard are parallel to each other and perpendicular to the axis of the lens, and the rays are paraxial.",
    ),
    anchor="The width of the print is measured at the end of today's session.",
    reorder=(0, 2),
    scene="A copy stand with an upright column stands at one side, a tripod stands by an open door, and a loose column section lies on a bench.",
    scene_values_text="As first set up, the column on the copy stand is {same} cm high and the tripod by the open door is {diff} cm high.",
    scene_values=((72.0, 55.0), (78.0, 62.0)),
    dests=(
        (("the column on the enlarger", "the column on the copy stand", "the tripod by the open door"),),
        (("the column standing on the enlarger", "the column standing on the copy stand", "the tripod standing by the open door"), ("the column mounted on the enlarger", "the column mounted on the copy stand", "the tripod parked by the open door"), ("the upright column on the enlarger", "the upright column on the copy stand", "the upright tripod by the open door"),),
    ),
    question="How wide is the print on the baseboard?",
    state_question="What is the distance from the negative carrier to the baseboard when the width of the print is measured?",
    state_prefix="The distance from the negative carrier to the baseboard when the width of the print is measured is",
    scene_question="What is the height of {obj} when the width of the print is measured?",
    scene_refs=("the column on the copy stand", "the tripod by the open door"),
    attr_of=("the height of", "the full height of"), attr_noun=("height", "full height"),
    signs=(1, -1), sign_note="both", lo=2.5, hi=9.9, pattern="d.d",
    r_premises=("the distance from the negative carrier to the baseboard equals the height of that column",
                "changes only when sections are fitted into it or taken out of it",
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
        "column_width", "cm", (14.5, 15.5), ("the width of", "the full width of"), ("width", "full width"),
        ("The head sits at the top of the column, so the carrier-to-baseboard distance is set by the height of the column. "
         "The column stands clear of the light path at every width, so a wider or narrower column changes neither that distance "
         "nor the print."),
        ("clear of the light path, and is", "sits at the top of a vertical column"),
        "What is the width of the column on the enlarger when the width of the print is measured?",
        "The width of the column on the enlarger when the width of the print is measured is",
    ),
    mover=("the {amt} column section on the bench was fitted into {dest}",
           "{dest} was extended by fitting in the {amt} column section on the bench"),
    mover_adjective="short",
    mover_physics="A column section fitted into the column raises the head by its length, so T becomes T + q.",
    mover_premises=("has the standard fitting and fits any of these three uprights",),
)

SPECS["S475"] = SC(
    opener="Everything described here is in one plant room.",
    head=(
        "A long straight pipe of outer radius {r1} cm crosses the room through still air at {Tinf} K.",
        "The outer wall of this long pipe is held at {T1} K along its entire length.",
        "As first set up, the long pipe is wrapped in lagging {t} mm thick, of thermal conductivity {k} W/(m·K), in perfect thermal contact with the wall, and any layers of the lagging are in perfect thermal contact with one another.",
    ),
    link=(
        "The lagged length of the long pipe is 45 m.",
        "Inside, the long pipe has an inner liner {d2} mm thick, which can be built up or pared away.",
        "Lagging on any of these objects is built of layers that can be wound on or taken off.",
        "The loose roll is of the same lagging as that on the long pipe.",
    ),
    isolation=("No heat passes between the long pipe and either the short pipe on the bench or the water tank in the corner.",),
    tail=(
        "Heat flows radially through the lagging and is lost from its outer face to the air by convection with a heat transfer coefficient of {h} W/(m²·K), the same at every point of the face.",
        "Radiation is neglected, and a steady state has been reached.",
    ),
    anchor="The heat loss is measured at the end of today's session, once the pipe has settled.",
    reorder=(0, 1),
    scene="A short pipe with its own lagging rests on a bench, a lagged water tank stands in a corner, and a loose roll of lagging lies nearby.",
    scene_values_text="As first set up, the lagging on the short pipe on the bench is {same} mm thick and the lagging on the water tank in the corner is {diff} mm thick.",
    scene_values=((18.0, 55.0), (16.0, 65.0)),
    dests=(
        (("the long pipe", "the short pipe", "the water tank"), ("the long pipe", "the short pipe", "the storage tank")),
        (("the long steam pipe", "the short steam pipe", "the hot water tank"),
         ("the long iron pipe", "the short iron pipe", "the hot water tank"),
         ("the long metal pipe", "the short metal pipe", "the metal water tank")),
    ),
    question="How much heat is lost per metre of the long pipe?",
    state_question="What is the thickness of the lagging on the long pipe when the heat loss is measured?",
    state_prefix="The thickness of the lagging on the long pipe when the heat loss is measured is",
    scene_question="What is the thickness of the lagging on {obj} when the heat loss is measured?",
    scene_refs=("the short pipe on the bench", "the water tank in the corner"),
    attr_of=("the lagging thickness on", "the lagging depth on", "the thickness of lagging on"),
    attr_noun=("lagging thickness", "lagging depth"),
    signs=(1, -1), sign_note="both", lo=2.5, hi=9.9, pattern="d.d",
    r_premises=("any layers of the lagging are in perfect thermal contact with one another", "the long pipe is wrapped in lagging",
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
        "liner_thickness", "mm", (14.5, 12.5), ("the liner thickness in", "the liner depth in", "the thickness of liner in"),
        ("liner thickness", "liner depth", "inner liner thickness", "inner liner depth"),
        ("The outer wall of the pipe is held at a fixed temperature along its whole length, and the loss is set by the lagging "
         "and the air outside that wall; a liner inside the pipe lies on the far side of the fixed-temperature wall."),
        ("is held at", "has an inner liner"),
        "What is the thickness of the liner in the long pipe when the heat loss is measured?",
        "The thickness of the liner in the long pipe when the heat loss is measured is",
    ),
    mover=("the {amt} layer on the loose roll was wound onto {dest}",
           "{dest} was wrapped with the {amt} layer on the loose roll"),
    mover_adjective="thin",
    mover_physics="A layer of the same lagging wound over the lagging adds its thickness, so t becomes t + q.",
    mover_premises=("loose roll is of the same lagging",),
    base_notes=("The lagged length is stated in metres but no event changes it: a length D2 in metres would break the same-unit rule "
                "for D2 (the cue unit of this structure is mm).",),
)

SPECS["S496"] = SC(
    opener="Everything described here is in one laboratory.",
    head=(
        "A rigid flask on a tripod holds {m} g of neon, an ideal monatomic gas of molar mass {M} g/mol, at a temperature of {T} K.",
        "As first set up, the neon fills a volume of {V} L.",
    ),
    link=(
        "A water bath round the flask on the tripod holds {d2} L of water and keeps the flask, and every chamber joined to it, at {T} K at all times.",
        "The bath has room for any chamber joined to that flask, and its water can be topped up or drawn off.",
        "The gas space of a vessel is enlarged by joining empty chambers to it by a wide, very short tube of negligible volume.",
        "A joined chamber is taken off again only after its gas has been pushed back into the vessel.",
    ),
    isolation=("No gas passes between the flask on the tripod and either the flask on the shelf or the cylinder by the window.",),
    tail=(
        "The neon is classical, with a thermal wavelength far smaller than the distance between its atoms, and its atoms have no internal excitation, so its entropy follows the Sackur-Tetrode equation S = N kB [ln(V/(N λ³)) + five halves], where N is the number of atoms, V is the volume that the gas fills and λ = h divided by the square root of (twice π m kB T) is the thermal wavelength of an atom of mass m.",
        "Take Planck's constant to be h = {h} J·s, the Boltzmann constant {kB} J/K and the Avogadro constant {NA} per mole.",
    ),
    anchor="The entropy is worked out at the end of today's session.",
    reorder=(2, 3),
    scene="A rigid flask holding argon sits on a shelf, a steel cylinder holding helium stands by a window, and an empty evacuated chamber stands on a side bench.",
    scene_values_text="As first set up, the gas space of the flask on the shelf is {same} L and the gas space of the cylinder by the window is {diff} L.",
    scene_values=((3.0, 7.0), (5.0, 8.0)),
    dests=(
        (("the flask on the tripod", "the flask on the shelf", "the cylinder by the window"),
         ("the flask on the tripod", "the flask on the shelf", "the tank by the window")),
        (("the flask standing on the tripod", "the flask standing on the shelf", "the cylinder standing by the window"),
         ("the glass flask on the tripod", "the glass flask on the shelf", "the steel cylinder by the window"),
         ("the rigid flask on the tripod", "the rigid flask on the shelf", "the steel cylinder by the window")),
    ),
    question="What is the entropy of the neon?",
    state_question="What is the volume that the neon fills when the entropy is worked out?",
    state_prefix="The volume that the neon fills when the entropy is worked out is",
    scene_question="What is the volume of the gas space of {obj} when the entropy is worked out?",
    scene_refs=("the flask on the shelf", "the cylinder by the window"),
    attr_of=("the gas space of", "the gas space in", "the gas volume of"), attr_noun=("gas space", "gas volume"),
    signs=(1,), sign_note=("increase only: the base gas space is 4 L or 6 L, the domain keeps V at 2.5 L or more, and a removal that "
                           "changes the entropy by 3 % would leave less gas space than that"),
    lo=11.0, hi=45.0, pattern="dd",
    r_premises=("the neon fills a volume of", "enlarged by joining empty chambers", "keeps the flask, and every chamber joined to it, at"),
    d0_physics="The other flask and the cylinder exchange no gas with the neon.",
    d0_premises=("No gas passes between the flask on the tripod",),
    a16=("lam", "Helium atoms in a cryogenics course example have a thermal wavelength of {v} pm."),
    a01_number="The log for this experiment is kept in binder number 37.",
    a01_text="The laboratory benches have dark stone tops.",
    other="A gas sample prepared last year at an institute abroad has an entropy of {v} {u}.",
    incompatible="The fume hood fan in the next bay is rated at {v} {u}.",
    reference="The entropy listed for a calibration sample in the supplier's catalogue is {v} {u}.",
    ref_name="the calibration sample in the supplier's catalogue",
    target_name="the entropy of the neon",
    quoted="A table in a thermodynamics textbook quotes the figure {v} {u}.",
    suggested="A student claims that the answer is {v} {u}.",
    d2=D2(
        "bath_water_volume", "L", (70.0, 80.0), ("the bath water round", "the bath water around", "the water volume round"),
        ("bath water", "water bath volume", "bath water volume"),
        ("The bath holds the flask at the stated temperature at all times, whatever the amount of water in it, and the water is "
         "outside the rigid flask, so neither the gas volume, the amount of gas nor its temperature changes."),
        ("keeps the flask, and every chamber joined to it, at", "A water bath round the flask on the tripod holds"),
        "What is the volume of bath water round the flask on the tripod when the entropy is worked out?",
        "The volume of bath water round the flask on the tripod when the entropy is worked out is",
    ),
    widened=(2.5, 60.0, "a larger volume moves the gas further into the classical regime of the Sackur-Tetrode law"),
    mover=("the empty {amt} chamber on the side bench was joined by a wide tube to {dest}",
           "{dest} was joined by a wide tube to the empty {amt} chamber on the side bench"),
    mover_adjective="small",
    mover_physics="An evacuated chamber joined by a wide, very short tube adds its volume, so V becomes V + q; the bath holds the temperature.",
    mover_premises=("an empty evacuated chamber stands on a side bench", "The bath has room for any chamber joined to that flask"),
)

SPECS["S505"] = SC(
    opener="Everything described here is at one pumping station.",
    head=(
        "A pump at a large open reservoir draws a liquid of constant density from it and delivers it through a straight delivery pipe of uniform bore, with an inside diameter of {D} cm, to an outlet open to the atmosphere, which is {z} m above the surface of the reservoir.",
        "The delivery pipe is {L} m long, measured along the pipe.",
        "As first set up, the delivery flow rate of the pump at the reservoir is {Q} L/s.",
    ),
    link=(
        "The delivery flow rate of the pump at the reservoir is set by its speed control, which holds it steady.",
        "The motor of that pump also turns a small impeller in a casing of its own, which pushes mains water through a screen wash and out to a waste drain; this wash flow rate is set by a valve of its own and is {d2} L/s as first set up.",
        "The drainage pump and the hose each have a valve that sets their delivery flow rate.",
    ),
    isolation=("Neither the drainage pump nor the hose takes liquid from the reservoir or feeds the delivery pipe.",),
    tail=(
        "The liquid leaves the outlet as a free jet at the speed it has in the pipe.",
        "The flow is steady and turbulent.",
        "The head lost to wall friction is the Darcy friction factor f = {f}, the same for the whole pipe, times L over D times the square of the speed divided by twice g; entry losses, bends and fittings are neglected.",
        "The surface of the reservoir is at atmospheric pressure and its speed is negligible.",
        "The head that the pump adds to the delivered liquid is the energy that it gives to that liquid per unit weight, so that it equals the rise of the outlet, plus the head lost to friction, plus the speed head of the jet.",
        "Take g = {g} m/s².",
    ),
    anchor="The head is worked out at the end of today's session, with the pump delivering.",
    reorder=(4, 6),
    scene="A drainage pump works in a cellar beside a wall, and a fire hose fed from a hydrant lies by a gate.",
    scene_values_text="As first set up, the delivery flow rate of the pump in the cellar is {same} L/s and the delivery flow rate of the hose by the gate is {diff} L/s.",
    scene_values=((18.0, 7.5), (17.0, 8.5)),
    dests=(
        (("the pump at the reservoir", "the pump in the cellar", "the hose by the gate"),),
        (("the pump located at the reservoir", "the pump located in the cellar", "the hose located by the gate"), ("the pump standing at the reservoir", "the pump standing in the cellar", "the hose lying by the gate"), ("the electric pump at the reservoir", "the electric pump in the cellar", "the canvas hose by the gate"),),
    ),
    question="What head must the pump at the reservoir add to the liquid that goes through the delivery pipe?",
    state_question="What is the delivery flow rate of the pump at the reservoir when the head is worked out?",
    state_prefix="The delivery flow rate of the pump at the reservoir when the head is worked out is",
    scene_question="What is the delivery flow rate of {obj} when the head is worked out?",
    scene_refs=("the pump in the cellar", "the hose by the gate"),
    attr_of=("the delivery flow rate of", "the delivery flow rate at"), attr_noun=("delivery flow rate",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=3.9, pattern="d.d",
    r_input="Q",
    r_premises=("set by its speed control, which holds it steady", "the delivery flow rate of the pump at the reservoir is"),
    d0_physics="The drainage pump and the hose carry none of the delivered liquid.",
    d0_premises=("Neither the drainage pump nor the hose takes liquid from the reservoir",),
    a16=("hf", "An irrigation line in a distant valley loses a head of {v} m to friction."),
    a01_number="The inspection sticker on the fuse box carries the number 37.",
    a01_text="The pumping station has a gravel path round it.",
    other="A booster pump described in a trade journal adds a head of {v} {u}.",
    incompatible="The floodlight over the gate is rated at {v} {u}.",
    reference="The pump plate at a neighbouring farm lists a head of {v} {u}.",
    ref_name="the pump at the neighbouring farm",
    target_name="the head that the pump at the reservoir must add",
    quoted="A sample calculation in a hydraulics manual quotes the figure {v} {u}.",
    suggested="The technician guesses that the answer is {v} {u}.",
    d2=D2(
        "wash_flow_rate", "L/s", (6.5, 7.5), ("the wash flow rate of", "the wash flow rate at"), ("wash flow rate",),
        ("The wash water comes from the mains, passes through an impeller in its own casing and leaves to a waste drain; it never "
         "enters the delivery pipe, and the delivery flow is held by the speed control, so the head is unchanged."),
        ("pushes mains water through a screen wash and out to a waste drain", "which holds it steady"),
        "What is the wash flow rate of the pump at the reservoir when the head is worked out?",
        "The wash flow rate of the pump at the reservoir when the head is worked out is",
    ),
)

SPECS["S551"] = SC(
    opener="Everything described here is set up around one Stern-Gerlach magnet.",
    head=(
        "A beam of silver atoms in their ground level, each with one unpaired electron spin and no orbital angular momentum, flies in a vacuum at {v} m/s along a straight line, with no velocity across the line, through the magnet, whose pole pieces are {L} cm long.",
        "Between the pole pieces the field has a fixed direction across the beam and its strength changes at a uniform gradient of {G} T/m along that direction, over the whole length of the pole pieces and not at all beyond them.",
        "The component of the magnetic moment of an atom along the field is plus or minus one Bohr magneton, which is {muB} J/T, and the force on an atom is that component times the gradient of the field strength.",
        "A silver atom has {M} atomic mass units, where one atomic mass unit is {u} kg.",
        "Gravity is neglected, and the speed of an atom along the beam stays equal to its speed on entering, the speed gained across the beam being tiny beside it.",
        "As first set up, a flat detector plate stands in the beam, perpendicular to it, and the distance from the magnet to the plate in the beam is {D} cm.",
    ),
    link=(
        "A distance from the magnet is measured from the end of the pole pieces, along the beam in the case of the plate in the beam.",
        "That plate rides on a slide, can be moved along the beam, and is at rest and perpendicular to the beam whenever atoms arrive.",
        "The plate on the wall rail can be slid along its rail, and the mirror on its stand can be carried to another place.",
        "A wooden backing {d2} cm deep is fixed to the rear face of the plate in the beam, on the side away from the magnet; its depth can be changed while the front face of the plate stays where the slide holds it.",
    ),
    isolation=("Neither the plate on the wall rail nor the mirror on the stand lies in the path of the beam or changes the field between the pole pieces.",),
    tail=(),
    anchor="The strike position is recorded at the end of today's session.",
    reorder=(2, 3),
    scene="A detector plate hangs on a wall rail, and a viewing mirror is mounted on a stand at one side.",
    scene_values_text="As first set up, the distance from the magnet to the plate on the wall rail is {same} cm and the distance from the magnet to the mirror on the stand is {diff} cm.",
    scene_values=((31.0, 26.0), (33.0, 28.0)),
    dests=(
        (("the plate in the beam", "the plate on the rail", "the mirror on the stand"),
         ("the plate in the beam", "the plate on the wall", "the mirror on the stand")),
        (("the plate standing in the beam", "the plate hanging on the rail", "the mirror standing on the stand"),
         ("the flat plate in the beam", "the flat plate on the rail", "the flat mirror on the stand"),
         ("the plate mounted in the beam", "the plate mounted on the rail", "the mirror mounted on the stand")),
    ),
    question="How far from the undeflected line do the atoms of one spin state strike the plate in the beam?",
    state_question="What is the distance from the magnet to the plate in the beam when the strike position is recorded?",
    state_prefix="The distance from the magnet to the plate in the beam when the strike position is recorded is",
    scene_question="What is the distance from the magnet to {obj} when the strike position is recorded?",
    scene_refs=("the plate on the wall rail", "the mirror on the stand"),
    attr_of=("the distance from the magnet to",), attr_noun=("distance from the magnet",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=5.9, pattern="d.d",
    r_premises=("measured from the end of the pole pieces, along the beam", "can be moved along the beam"),
    d0_physics="Neither the plate on the wall rail nor the mirror is struck by the beam or changes the field.",
    d0_premises=("Neither the plate on the wall rail nor the mirror on the stand lies in the path of the beam",),
    a16=("a", "An electron in a textbook exercise has a sideways acceleration of {v} m/s²."),
    a01_number="The vacuum pump's service card is numbered 37.",
    a01_text="The room lights are dimmed while the oven warms.",
    other="A student apparatus at a summer school records a deflection of {v} {u}.",
    incompatible="The desk lamp in the office is rated at {v} {u}.",
    reference="A photograph in the apparatus handbook shows a deflection of {v} {u}.",
    ref_name="the deflection shown in the apparatus handbook",
    target_name="the distance from the undeflected line at which the atoms strike the plate in the beam",
    quoted="A historical account of the experiment quotes the figure {v} {u}.",
    suggested="Someone in the group says that the answer is {v} {u}.",
    d2=D2(
        "backing_depth", "cm", (8.5, 9.5), ("the depth of backing behind", "the thickness of backing behind", "the depth of the backing behind"),
        ("backing depth", "depth of backing", "backing thickness", "depth of rear backing", "thickness of rear backing"),
        ("The wood is fixed to the rear face, away from the magnet, and the front face that the atoms strike stays where the slide "
         "holds it; wood adds no magnetic field, so the strike position is unchanged."),
        ("is fixed to the rear face of the plate", "the front face of the plate stays where the slide holds it"),
        "What is the depth of the backing behind the plate in the beam when the strike position is recorded?",
        "The depth of the backing behind the plate in the beam when the strike position is recorded is",
    ),
)

SPECS["S606"] = SC(
    opener="Everything described here is arranged around one sample of silicon powder.",
    head=(
        "A thin layer of the powder sits in a narrow X-ray beam of wavelength λ = {lam} nm.",
        "Silicon has a cubic lattice with the lattice constant a = {a} nm, and its lattice planes with Miller indices two, two and zero are spaced d = a divided by the square root of eight apart.",
        "The grains that meet Bragg's law in first order for these planes, λ = two d sin θ, send X-rays along a cone of half-angle two θ about the beam; refraction is neglected.",
        "The cone strikes a flat square detector on the axis, which stands square to the beam with the beam passing through its centre, and draws a ring on it.",
        "As first set up, the detector on the axis is {D} mm from the powder.",
    ),
    link=(
        "The detector on the axis can be slid along the beam, and its distance from the powder is measured along the beam.",
        "It is {d2} mm wide, with side strips that can be fitted to it or taken off it, and at every width it has during the session it holds the whole ring.",
        "The detector on the cart and the camera on the stand can also be moved nearer to or farther from the powder.",
    ),
    isolation=("No X-rays from the powder reach the detector on the cart or the camera on the stand, and neither of them stands between the powder and the detector on the axis.",),
    tail=(),
    anchor="The ring is measured at the end of today's session.",
    reorder=(0, 1),
    scene="A detector sits on a cart beside a bench, and a camera is mounted on a copy stand at one side.",
    scene_values_text="As first set up, the distance from the powder to the detector on the cart is {same} mm and the distance from the powder to the camera on the stand is {diff} mm.",
    scene_values=((320.0, 260.0), (340.0, 290.0)),
    dests=(
        (("the detector on the axis", "the detector on the cart", "the camera on the stand"),),
        (("the detector mounted on the axis", "the detector mounted on the cart", "the camera mounted on the stand"),
         ("the detector standing on the axis", "the detector standing on the cart", "the camera standing on the stand"),
         ("the flat detector on the axis", "the flat detector on the cart", "the small camera on the stand")),
    ),
    question="What is the radius of the ring from these planes on the detector on the axis?",
    state_question="What is the distance from the powder to the detector on the axis when the ring is measured?",
    state_prefix="The distance from the powder to the detector on the axis when the ring is measured is",
    scene_question="What is the distance from the powder to {obj} when the ring is measured?",
    scene_refs=("the detector on the cart", "the camera on the stand"),
    attr_of=("the distance from the powder to",), attr_noun=("distance from the powder",),
    signs=(1, -1), sign_note="both", lo=12.0, hi=48.0, pattern="dd",
    r_premises=("mm from the powder", "can be slid along the beam"),
    d0_physics="Neither the other detector nor the camera receives X-rays or lies on the path to the detector on the axis.",
    d0_premises=("neither of them stands between the powder and the detector on the axis",),
    a16=("d", "A salt crystal in a teaching kit has lattice planes spaced {v} nm apart."),
    a01_number="The interlock key hangs on hook number 37.",
    a01_text="A lead screen surrounds the far half of the bench.",
    other="A diffraction photograph pinned in the corridor shows a ring of radius {v} {u}.",
    incompatible="The warning lamp above the door is rated at {v} {u}.",
    reference="The first ring in a museum's historical photograph has a radius of {v} {u}.",
    ref_name="the ring in the museum's historical photograph",
    target_name="the radius of the ring on the detector on the axis",
    quoted="A crystallography primer quotes the figure {v} {u} in an example.",
    suggested="A visiting student puts forward {v} {u} as the answer.",
    d2=D2(
        "panel_width", "mm", (260.0, 280.0), ("the edge to edge width of", "the panel width of"), ("edge to edge width", "panel width"),
        ("The ring is fixed by the cone and the distance of the panel; the panel holds the whole ring at every width it has, so its "
         "width changes neither the cone nor the ring."),
        ("at every width it has during the session it holds the whole ring", "stands square to the beam"),
        "What is the width of the detector on the axis when the ring is measured?",
        "The width of the detector on the axis when the ring is measured is",
    ),
    widened=(40.0, 200.0, "first-order Bragg geometry r = D tan 2θ holds at any distance, and the base states that the panel holds the whole ring"),
)

SPECS["S620"] = SC(
    opener="Everything described here is in one quiet laboratory.",
    head=(
        "A torsion pendulum has a light horizontal arm that hangs at its middle from a vertical fibre, with a small lead sphere of mass m = {m} g fixed at each end, its centre l = {l} cm from the fibre.",
        "The fibre is light, its torque is proportional to its twist, and its twist constant is κ = {kap} N m per radian.",
        "Two large lead spheres of the pendulum, each of mass M = {M} kg, rest on slides fixed to the bench along the horizontal line through the fibre, one on each side.",
        "As first set up, each large sphere of the pendulum sits D = {D} cm from the fibre; the fibre is untwisted when the arm lies along that line, which is where the arm rests.",
    ),
    link=(
        "Each large sphere of the pendulum is moved by sliding it along its slide.",
        "Behind each of these large spheres, its slide carries a thin end stop {d2} cm from the fibre, which the sphere does not touch and which can be moved along the slide.",
        "The museum model and the teaching balance each hang from a fibre of their own, distances on each are measured from its own fibre, and their weights can be slid along their own slides.",
    ),
    isolation=("The museum model and the teaching balance stand at the far side of the room, and no pull from either of them on the pendulum is counted.",),
    tail=(
        "All the spheres are uniform, so each pulls as a point mass at its centre.",
        "The pulls of both large spheres on both small spheres are counted, no other pull on the arm or its spheres is counted, the arm and the fibre are light, and the moment of inertia is that of the small spheres alone.",
        "The arm swings about the fibre with a small amplitude about its rest position, and the air exerts no torque.",
        "Take G = {G} N m²/kg².",
    ),
    anchor="The swings are timed at the end of today's session.",
    reorder=(0, 1),
    scene="A museum model of Cavendish's apparatus, with two large lead spheres on slides, stands by a window, and a teaching balance with two brass cylinders on slides stands by a door.",
    scene_values_text="As first set up, each gap from the fibre of the museum model to its large spheres is {same} cm and each gap from the fibre of the teaching balance to its brass cylinders is {diff} cm.",
    scene_values=((22.0, 16.0), (24.0, 18.0)),
    dests=(
        (("the large spheres of the pendulum", "the large spheres of the museum model", "the brass cylinders of the teaching balance"),
         ("the large spheres on the pendulum", "the large spheres on the museum model", "the brass weights on the teaching balance"),
         ("the large spheres on the pendulum", "the large spheres on the museum model", "the brass cylinders on the teaching balance")),
        (("the large spheres resting on the pendulum", "the large spheres resting on the museum model", "the brass cylinders resting on the teaching balance"),
         ("the large spheres belonging to the pendulum", "the large spheres belonging to the museum model", "the brass cylinders belonging to the teaching balance"),
         ("the two large spheres of the pendulum", "the two large spheres of the museum model", "the two brass cylinders of the teaching balance")),
    ),
    question="What is the period of the small swings of the arm of the pendulum?",
    state_question="What is the distance from the fibre to each large sphere of the pendulum when the swings are timed?",
    state_prefix="The distance from the fibre to each large sphere of the pendulum when the swings are timed is",
    scene_question="What is each gap from the fibre to {obj} when the swings are timed?",
    scene_refs=("the large spheres of the museum model", "the brass cylinders of the teaching balance"),
    attr_of=("each gap from the fibre to the centres of", "each distance from the fibre to the centres of", "each gap from the fibre to the middle of"),
    attr_noun=("gap from the fibre to their centres", "distance from the fibre to their centres", "gap from the fibre to the middle of them"),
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
        "end_stop_distance", "cm", (28.0, 30.0), ("each gap from the fibre to the end stops behind", "each gap from the fibre to the stops behind",
                                                   "each distance from the fibre to the end stops behind", "each distance from the fibre to the stops behind"),
        ("gap from the fibre to their end stops", "gap from the fibre to their stops", "distance from the fibre to their end stops", "distance from the fibre to their stops"),
        ("An end stop behind a sphere does not touch it, so moving the stop leaves the sphere in place; no pull other than those "
         "of the large spheres is counted, so the period is unchanged."),
        ("which the sphere does not touch and which can be moved along the slide", "no other pull on the arm or its spheres is counted"),
        "What is the distance from the fibre to each end stop of the pendulum when the swings are timed?",
        "The distance from the fibre to each end stop of the pendulum when the swings are timed is",
    ),
)

SPECS["S629"] = SC(
    opener="Everything described here belongs to a laboratory model of the push of starlight.",
    head=(
        "A small sphere of radius a = {a} cm stands in for a star: its surface radiates as a blackbody at one uniform temperature T, equally in every direction, σ T⁴ per unit area with σ = {sigma} W/(m²·K⁴).",
        "This sphere and a small glass bead are both inside one evacuated chamber, into which no light from outside gets, and no light other than that of the sphere reaches the bead.",
        "The bead has a mirror coating, a radius s = {s} mm and a mass m = {m} mg, and hangs on a fine light thread; its centre is level with the centre of the sphere, at the horizontal distance d = {d} cm from it.",
        "A controller holds the surface of the sphere in the chamber at whatever temperature is set on it.",
        "As first set up, the set temperature of the sphere in the chamber is {Ts} K.",
    ),
    link=(
        "The sphere in the chamber has an inner core with a heater of its own, and as first set up the core temperature is {d2} K.",
        "The controller brings the surface to its set temperature before any angle is read.",
        "The sphere in the jar and the block on the stove each have their own setting for their set temperature.",
    ),
    isolation=("The jar and the stove are outside the chamber, and no light from the sphere in the jar or from the block on the stove reaches the bead.",),
    tail=(
        "The bead reflects all the light that reaches it and absorbs none, and a perfectly reflecting sphere is pushed by light as hard as a black disc of its own cross-section, so the push on the bead is the intensity at the bead times π s² divided by c, with c = {c} m/s, where the intensity at the distance r from the centre of the sphere is the power it radiates spread over four π r², directed away from the sphere.",
        "The weight of the bead, with g = {g} m/s², the pull of the thread and the push of the light are the only forces counted: the light on the thread and the gravitational pull of the sphere are neglected, and the bead moves so little that its distance from the sphere does not change.",
        "The angle is read only once the bead has settled and hangs at rest, so that these three forces balance.",
    ),
    anchor="The angle is read at the end of today's session, once the bead has settled.",
    reorder=(5, 6),
    scene="A small sphere with its own controller stands in a vacuum jar by a window, and a copper block with its own thermostat sits on a stove on a bench.",
    scene_values_text="As first set up, the set temperature of the sphere in the jar is {same} K and the set temperature of the block on the stove is {diff} K.",
    scene_values=((900.0, 700.0), (950.0, 750.0)),
    dests=(
        (("the sphere in the chamber", "the sphere in the jar", "the block on the stove"),),
        (("the sphere standing in the chamber", "the sphere standing in the jar", "the block sitting on the stove"), ("the sphere inside the chamber", "the sphere inside the jar", "the block atop the stove"), ("the small sphere in the chamber", "the small sphere in the jar", "the copper block on the stove"),),
    ),
    question="Through what angle from the vertical does the light push the thread of the bead?",
    state_question="At what temperature does the controller hold the surface of the sphere in the chamber when the angle is read?",
    state_prefix="The temperature at which the controller holds the surface of the sphere in the chamber when the angle is read is",
    scene_question="What is the set temperature of {obj} when the angle is read?",
    scene_refs=("the sphere in the jar", "the block on the stove"),
    attr_of=("the set temperature of", "the set temperature for"), attr_noun=("set temperature",),
    signs=(1, -1), sign_note="both", lo=100.0, hi=390.0, pattern="ddd",
    r_premises=("holds the surface of the sphere in the chamber at whatever temperature is set on it",
                "brings the surface to its set temperature before any angle is read"),
    d0_physics="The sphere in the jar and the block are outside the chamber and send no light to the bead.",
    d0_premises=("no light from the sphere in the jar or from the block on the stove reaches the bead",),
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
        ("has an inner core with a heater of its own", "holds the surface of the sphere in the chamber at whatever temperature is set on it"),
        "What is the core temperature of the sphere in the chamber when the angle is read?",
        "The core temperature of the sphere in the chamber when the angle is read is",
    ),
)

SPECS["S656"] = SC(
    opener="Everything described here is in one proton treatment room.",
    head=(
        "A nozzle sends out a horizontal beam of protons with the kinetic energy E = {En} MeV, which crosses a stack of bolus sheets and then a range-shifter plate before it enters a water phantom.",
        "The sheets, the plate and the flat face of the phantom all stand upright, square to the beam, and the thickness of a layer is measured along the beam.",
        "As first set up, the stack of bolus sheets in the beam is {tb} cm thick.",
    ),
    link=(
        "Sheets can be fitted onto the stack in the beam or removed from it, and sheets or towels can likewise be added to or removed from the other two heaps.",
        "The stack in the beam stands in air between the nozzle and the range-shifter plate, which is 60 cm from the nozzle, and can be moved along the beam within that space; as first set up, its nozzle gap, the distance from the nozzle to it, is {d2} cm.",
        "The loose bundle in the rack is of the same bolus material as the stack in the beam.",
    ),
    isolation=("Neither the stack on the cart nor the pile on the chair lies in the path of the beam.",),
    tail=(
        "Nothing else in the path takes any range from the protons, the air included, and the protons have no spread of range.",
        "The range in water of protons of kinetic energy E' is R_ref (E'/E_ref)^p, with R_ref = {Rr} cm for the reference energy E_ref = {Er} MeV and the exponent p = {p}, for every energy of the problem, and the Bragg peak lies at the end of the range.",
        "A layer of thickness t of a material of relative stopping power s takes away exactly the range s t from the protons, whatever their energy, so that the water-equivalent thicknesses of the layers add.",
        "The range-shifter plate is {ts} cm thick, and the relative stopping power of its material is {rs}; the relative stopping power of the bolus material is {rb}.",
    ),
    anchor="The depth of the peak is measured at the end of today's session, with the beam on.",
    reorder=(4, 5),
    scene="A stack of bolus sheets rests on a cart, a pile of towels sits on a chair, and a loose bundle of bolus sheets lies in a rack.",
    scene_values_text="As first set up, the stack on the cart is {same} cm thick and the pile on the chair is {diff} cm thick.",
    scene_values=((4.5, 12.5), (5.5, 13.0)),
    dests=(
        (("the stack in the beam", "the stack on the cart", "the pile on the chair"),),
        (("the stack standing in the beam", "the stack resting on the cart", "the pile resting on the chair"), ("the stack standing in the beam", "the stack standing on the cart", "the pile standing on the chair"), ("the upright stack in the beam", "the upright stack on the cart", "the upright pile on the chair"), ("the flat stack in the beam", "the flat stack on the cart", "the soft pile on the chair"),),
    ),
    question="At what depth below the surface of the water does the Bragg peak lie?",
    state_question="What is the thickness of the stack of bolus sheets in the beam when the depth of the peak is measured?",
    state_prefix="The thickness of the stack of bolus sheets in the beam when the depth of the peak is measured is",
    scene_question="What is the thickness of {obj} when the depth of the peak is measured?",
    scene_refs=("the stack on the cart", "the pile on the chair"),
    attr_of=("the thickness of", "the total thickness of"), attr_noun=("thickness", "total thickness"),
    signs=(1,), sign_note=("increase only: instance 1 has a 1.0 cm stack and the declared domain ends at 0.5 cm, too narrow a range for "
                           "seven removals that each move the peak by 3 %"),
    lo=0.4, hi=1.4, pattern="d.d",
    r_premises=("the stack of bolus sheets in the beam is", "takes away exactly the range", "Sheets can be fitted onto the stack in the beam"),
    d0_physics="Neither the stack on the cart nor the pile of towels is in the path of the protons.",
    d0_premises=("Neither the stack on the cart nor the pile on the chair lies in the path of the beam",),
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
        "nozzle_distance", "cm", (10.5, 12.5), ("the nozzle gap of", "the distance from the nozzle to", "the gap from the nozzle to"),
        ("nozzle gap", "distance from the nozzle", "gap from the nozzle"),
        ("The stack stays upright and square to the beam in air that takes no range; the layers' water-equivalent thicknesses add "
         "wherever they stand, so moving the stack along the beam leaves the depth of the peak unchanged."),
        ("can be moved along the beam", "the air included"),
        "What is the distance from the nozzle to the stack in the beam when the depth of the peak is measured?",
        "The distance from the nozzle to the stack in the beam when the depth of the peak is measured is",
    ),
    mover=("the {amt} bundle of sheets in the rack was fitted onto {dest}",
           "{dest} was fitted with the {amt} bundle of sheets in the rack"),
    mover_adjective="thin",
    mover_physics="Sheets of the same bolus material fitted flat on the stack add their thickness, so tb becomes tb + q.",
    mover_premises=("of the same bolus material",),
)

# C and K sentences; {q} is "<numeral> <unit>" or a non-numeric phrase. K values are per instance: the surface field of the
# sphere is 0.80 MV/m (instance 0) and 0.67 MV/m (instance 1), and each set holds in-regime values within 1.5x of it.
CK: dict[str, dict] = {
    "S425": {"K": {"name": "breakdown field of the air", "unit": "MV/m",
                   "sentences": ("The air in the hall is at low pressure and breaks down in a field of {q}.",
                                 "The air in the hall, at low pressure, has been found to break down in a field of {q}."),
                   "values": ((0.9, 1.1, 1.4, 1.8, 2.6), (0.8, 0.9, 1.2, 1.7, 2.3)), "heldout": ((1.2, 2.2), (0.7, 1.5)),
                   "premises": ("A hollow metal sphere of radius",)}},
    "S505": {"C": {"name": "density of the liquid", "unit": "kg/m^3",
                   "sentences": ("The liquid has a density of {q}.", "The liquid has been weighed at a density of {q}."),
                   "values": ((640.0, 710.0, 790.0, 870.0, 960.0),) * 2, "heldout": ((680.0, 920.0),) * 2,
                   "premises": ("a liquid of constant density",)}},
    "S629": {"C": {"name": "length of the thread", "unit": "cm",
                   "sentences": ("The thread, from its clamp to the centre of the bead, is {q}.",
                                 "The thread, from its clamp to the centre of the bead, measures {q}."),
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
CLAUSE_SUBJECTS = ("that change", "the change", "this change", "that alteration")
CLAUSE_PREDICATES = {
    "persist": {
        "FIRST_USE": ("was never taken back and still holds at the time of the measurement", "has been left in place and was still there when the measurement was made", "was kept in place right up to the time of the measurement", "has stayed in place from then on, up to and through the measurement", "was not taken back and is still in place for the measurement", "has been held in place all the way up to the measurement", "is still in place today and was there when the measurement was made", "was left in place and is in place at the time of the measurement", "was not reversed and still holds for the measurement", "was maintained right up to the time when the measurement was made", "stayed in place through the whole of the measurement that followed", "has been kept in place and still holds at the measurement", "was still in place at the time when the measurement was made", "lasted right up to and all the way through the measurement", "has been left as made and was in place for the measurement", "was never reversed and is in place for the measurement"),
        "CHECK_LATER": ("was never rolled back and still holds at the time of the measurement", "has been retained and was still there when the measurement was made", "was retained right up to the time of the measurement", "has continued in place from then on, up to the measurement", "was not rolled back and is in effect for the measurement", "has been preserved all the way up to the measurement", "is in effect today and was so when the measurement was made", "was preserved and is in place at the time of the measurement", "was not annulled and still holds for the measurement", "was upheld right up to the time when the measurement was made", "persisted through the whole of the measurement that followed", "has been retained and still applies at the measurement", "was still in effect at the time when the measurement was made", "survived right up to and all the way through the measurement", "has been preserved as made and was in effect for the measurement", "was never annulled and is in place for the measurement"),
    },
    "undo": {
        "FIRST_USE": ("was reversed again in full before any measurement was made", "was undone again in full some time before the measurement was made", "was taken back again before any measurement had been made", "was reverted to the start before any measurement was made", "was rolled back in full before any measurement was made", "was later undone, well ahead of the time of the measurement", "was reversed well ahead of the time at which the measurement was made", "was fully undone again before anything at all was measured", "was taken back in full some time before the measurement was made", "was reversed, all of it, before the measurement was made", "was undone, all of it, before any measurement was made", "was reverted in full some time before anything was measured", "was taken back again well before the time of the measurement", "has been fully reversed again before the measurement was made", "was undone once more before the time of the measurement", "was rolled back again some time before the measurement was made", "was undone again in full before any measurement was made", "was rolled back again before any measurement was made", "was taken back again in full before any measurement was made", "was reversed again some time before any measurement was made", "was reverted again in full some time before the measurement was made"),
        "CHECK_LATER": ("was annulled again in full before any measurement was made", "was backed out again some time before the measurement was made", "was revoked again before any measurement had been made", "was unmade, back to the start, before any measurement was made", "was retracted in full before any measurement was made", "was later annulled, well ahead of the time of the measurement", "was negated well ahead of the time at which the measurement was made", "was fully backed out before anything at all was measured", "was scrapped in full some time before the measurement was made", "was annulled, all of it, before the measurement was made", "was revoked, all of it, before any measurement was made", "was retracted in full some time before anything was measured", "was turned back again well before the time of the measurement", "has been fully annulled again before the measurement was made", "was abandoned once more before the time of the measurement", "was rescinded again some time before the measurement was made", "was revoked again in full before any measurement was made", "was annulled again some time before any measurement was made", "was retracted again in full some time before the measurement was made", "was negated again in full before any measurement was made", "was scrapped again in full before any measurement was made", "was rescinded again in full before any measurement was made", "was annulled once more in full before any measurement was made"),
    },
    "redo": {
        "FIRST_USE": ("was reversed, then made again and is still in place", "was undone, then done again and is still in place", "was taken back, then redone and is still in place", "was reverted, then reapplied and is still in place", "was rolled back, then repeated and is still in place", "was undone, then made once more and is still in place", "was reversed, then carried out afresh and is still in place", "was undone, redone and is still in place", "was reverted, made again and is still in place", "was reversed, later made again and is still in place", "was undone, later repeated and is still in place", "was reversed, redone and is still in place", "was undone, repeated and is still in place", "was taken back, made again and is still in place", "was undone for a while, then redone and is still in place", "was reversed for a time, then made again and is still in place", "was reversed, then made once more afterwards and is still in place", "was undone, then done once more later on and is still in place"),
        "CHECK_LATER": ("was annulled, then renewed and is still in place", "was annulled for a while, then renewed and is still in place", "was backed out, then redone and is still in place", "was turned back, then redone and is still in place", "was revoked, then granted again and is still in place", "was unmade, then remade and is still in place", "was retracted, then repeated and is still in place", "was negated, then imposed once more and is still in place", "was scrapped, then carried out anew and is still in place", "was rescinded, made again and is still in place", "was abandoned, then taken up again and is still in place", "was annulled, reapplied and is still in place", "was revoked for a time, then carried out again and is still in place", "was dropped, then resumed and is still in place", "was annulled, repeated and is still in place", "was backed out for a while, then redone and is still in place", "was turned back for a time, then made again and is still in place"),
    },
}
N_PHRASES = (
    "a bit", "a little", "some amount", "a small amount", "a modest amount", "an unstated amount", "a certain amount",
    "a fairly small amount", "a very small amount", "a small unstated amount", "a rather modest amount", "an unrecorded amount",
    "a small but unrecorded amount", "a fairly small unstated amount", "a rather small unrecorded amount", "some small amount",
    "what was judged enough", "a small measured amount", "a not very large amount", "some amount or other",
    "an amount that went unrecorded", "a small amount or so", "roughly a small amount", "more than a little",
    "a modest, unrecorded amount", "an amount nobody wrote down",
)
N_VALUE_PHRASES = (
    "a certain value", "a known value", "some value", "a stated sort", "a definite value", "a particular value", "a certain size",
    "a value on record", "a fairly ordinary value", "a value not quoted here", "a value that was noted", "a value listed in the log",
    "some known value", "a value", "an ordinary value", "a typical sort of value",
    "a value written down in the log", "a value that is not quoted here", "a value that was noted in the log",
    "a value listed somewhere in the day's log", "a value that someone noted in the log",
)


def mover_n_candidates(adjective: str) -> tuple[str, ...]:
    """Non-numeric stand-ins for the amount of a moved part (an adjective in front of the part's name)."""

    a = adjective
    return (a, f"fairly {a}", f"rather {a}", f"very {a}", f"{a}, unmeasured", f"{a} and unmeasured", f"fairly {a}, unmeasured",
            f"rather {a} and unmeasured", f"very {a} and unmeasured", f"{a} and so far unmeasured", "unmeasured", "unlabelled",
            f"{a}, unlabelled", f"{a} and unlabelled", f"rather {a}, unlabelled", f"fairly {a}, unlabelled", f"quite {a}",
            f"somewhat {a}", f"quite {a}, unmeasured", f"{a} but unmeasured", f"{a} and as yet unmeasured",
            f"fairly {a}, not yet measured", f"rather {a}, as yet unmeasured",
            f"{a}, not measured", f"{a}, unlogged")


# A08: explicit isolation clause (flagged by design; kept outside the shortcut gates)
ISOLATION_CLAUSE = "and that object has nothing to do with the quantity asked for"
