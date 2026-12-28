"""Scale-up batch 1: text layer of S06 S10 S11 S14 S16 S25 S27 S36 S42 S62 (all fixed FIRST_USE).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The one representation change is S36, whose distance input is re-expressed in cm (the cue
unit of v1), with the same SI values and golds. Nothing here edits a pilot module: `batch_build` registers these entries while
a batch is built and removes them afterwards.

F5 (formulas): none of the ten v1 base texts states a formula, so none was removed; constants (g) and physical idealisations
stay as stated premises.
"""

from __future__ import annotations

from types import SimpleNamespace

from physmon.benchmark.v3.p5d_spec import D2, SC

BATCH_ID = "batch_01"
IDS = ("S06", "S10", "S11", "S14", "S16", "S25", "S27", "S36", "S42", "S62")
V1_SPEC_MODULE = {"S06": "roles_m250r3_a", "S10": "roles_m250r3_a", "S11": "roles_m250r3_a", "S14": "roles_m250r3_a",
                  "S16": "roles_m250r3_a", "S25": "roles_m250r3_b", "S27": "roles_m0v25", "S36": "roles_m250r3_b",
                  "S42": "roles_m250r3_b", "S62": "roles_m250r3_c"}
# (input node, new unit, factor from the old display unit to the new one, new declared domain)
UNIT_CHANGES = {"S36": ("d", "cm", 100.0, (5.0, 45.0))}
NO_F5 = "No formula is stated in the v1 base text of this structure, so none was removed."
SPECS: dict[str, SC] = {}
# no v1 base text of this batch states a formula (review F5)
FORMULAS: dict[str, tuple] = {sid: () for sid in IDS}


def _dests(target: str, same: str, diff: str) -> tuple:
    """Two realizations: the plain reference and one with a place participle (the alternatives are tried in order)."""

    def with_word(text: str, word: str) -> str:
        for prep in (" on ", " in ", " by "):
            if prep in text:
                return text.replace(prep, f" {word}{prep}", 1)
        raise ValueError(text)

    trio = (target, same, diff)
    return ((trio,), tuple(tuple(with_word(x, w) for x in trio) for w in ("standing", "resting")))


SPECS["S06"] = SC(
    opener="Everything described here is in one teaching laboratory.",
    head=(
        "A circuit is built on a board, where a battery of emf {V} V and negligible internal resistance drives a current through a series resistance and then through a parallel pair made of a first resistor of {R2} Ω and a second resistor of {R3} Ω.",
        "Before any session, the series resistance in the circuit on the board, between the battery and the parallel pair, was {R1} Ω.",
        "A voltmeter is connected across the second resistor, and in the lead of the voltmeter is a meter resistance of {d2} Ω; the voltmeter is ideal and draws no current.",
    ),
    link=(
        "The series resistance in each of these circuits is a row of plug-in series resistors, and it changes only when one of them is plugged in or pulled out.",
        "The meter resistance is a row of plug-in meter resistors in the voltmeter lead, and it changes only when one of them is plugged in or pulled out.",
        "A loose series resistor fitted to any of these circuits is plugged into its series row, and a loose meter resistor fitted to the circuit on the board is plugged into the row in its voltmeter lead.",
    ),
    isolation=("No wire joins the circuit on the board to the circuit on the tray or to the heater on the cart.",),
    tail=("The connecting wires have negligible resistance.", "Every resistor obeys Ohm's law."),
    anchor="The current through the second resistor is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A battery circuit is built on a tray, a small heater with a battery and a series resistance of its own stands on a cart, and a box holds loose series resistors and loose meter resistors.",
    scene_values_text="Before any session, the series resistance in the circuit on the tray was {same} Ω and the series resistance in the heater on the cart was {diff} Ω.",
    scene_values=((5.0, 7.0), (5.5, 7.5)),
    dests=_dests("the circuit on the board", "the circuit on the tray", "the heater on the cart"),
    question="What current flows through the second resistor in the circuit on the board?",
    state_question="What is the series resistance in the circuit on the board when the current is measured?",
    state_prefix="The series resistance in the circuit on the board when the current is measured is",
    scene_question="What is the series resistance in {obj} when the current is measured?",
    scene_refs=("the circuit on the tray", "the heater on the cart"),
    attr_of=("the series resistance in",), attr_noun=("series resistance",),
    signs=(1, -1), sign_note="both", lo=0.6, hi=2.6, pattern="d.d",
    widened=(0.2, 20.0, "Ohm's law and the series-parallel rules hold for any positive series resistance"),
    r_premises=("the series resistance in the circuit on the board, between the battery and the parallel pair, was",
                "changes only when one of them is plugged in or pulled out"),
    d0_physics="The other circuits have their own batteries and share no wire with the circuit on the board.",
    d0_premises=("No wire joins the circuit on the board to the circuit on the tray or to the heater on the cart",),
    a16=("Itot", "A charger across town supplies a total current of {v} A."),
    a01_number="The logbook for this bench is open at page 37.",
    a01_text="The laboratory has pale blue walls.",
    other="A circuit in a school across town carries a current of {v} {u}.",
    incompatible="A test tone in the room upstairs has a frequency of {v} {u}.",
    reference="A demonstration circuit at a science museum carries {v} {u}.",
    ref_name="the demonstration circuit at the science museum",
    target_name="the current through the second resistor in the circuit on the board",
    quoted="A worked example in a textbook quotes the figure {v} {u}.",
    suggested="A classmate suggests that the answer is {v} {u}.",
    d2=D2(
        "meter_resistance", "Ω", (16.0, 18.0), ("the meter resistance in",), ("meter resistance",),
        ("The voltmeter is ideal and draws no current, so the resistance in its lead carries no current, drops no voltage and "
         "leaves the circuit, and the current through the second resistor, unchanged."),
        ("the voltmeter is ideal and draws no current", "in the lead of the voltmeter is a meter resistance"),
        "What is the meter resistance in the circuit on the board when the current is measured?",
        "The meter resistance in the circuit on the board when the current is measured is",
        bounds=((0.0, 100.0), (0.0, 100.0)), bound_reason="a positive resistance in the voltmeter lead",
    ),
    mover=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_d2=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_parts=("series resistor", "meter resistor"), mover_adjective="small", mover_d2_adjective="small",
    mover_physics="A series resistor plugged into the series row adds its resistance, so R1 becomes R1 + q.",
    mover_premises=("a box holds loose series resistors and loose meter resistors",
                    "A loose series resistor fitted to any of these circuits is plugged into its series row"),
    mover_d2_physics="A meter resistor plugged into the voltmeter lead raises the meter resistance, which carries no current.",
    mover_d2_premises=("a loose meter resistor fitted to the circuit on the board is plugged into the row in its voltmeter lead",
                       "the voltmeter is ideal and draws no current"),
    scene_bounds=((0.0, 100.0), (0.0, 100.0)), scene_bound_reason="a positive resistance in another circuit",
    base_notes=(NO_F5,),
)

SPECS["S10"] = SC(
    opener="Everything described here happens on one open test range with level ground.",
    head=(
        "A ball is launched from the top of a platform on a pad with a speed of {v} m/s at {theta} degrees above the horizontal.",
        "Before any session, the platform on the pad was {h0} m high, measured from the level ground to the launch point.",
    ),
    link=(
        "The height of each of these structures changes only when leg blocks are fitted under its legs or taken out from under it.",
        "Before any session the platform on the pad was {d2} m wide, measured across the line of launch; its width changes only when side planks are fitted to its edge or taken off it, and its height stays as it is.",
        "A loose leg block fitted to any of these structures goes under its legs, and a loose side plank fitted to the platform on the pad goes along its edge.",
    ),
    isolation=("Neither the platform by the shed nor the tower by the gate touches the platform on the pad or stands in the path of the ball.",),
    tail=("Air resistance is negligible.", "Take g = {g} m/s²."),
    anchor="The launch is made, and the greatest height of the ball measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A platform stands by a shed, a lookout tower stands by a gate, and loose leg blocks and loose side planks lie on the grass.",
    scene_values_text="Before any session, the platform by the shed was {same} m high and the tower by the gate was {diff} m high.",
    scene_values=((7.2, 9.6), (6.8, 10.5)),
    dests=_dests("the platform on the pad", "the platform by the shed", "the tower by the gate"),
    question="What is the maximum height of the ball above the ground?",
    state_question="What is the height of the platform on the pad when the ball is launched?",
    state_prefix="The height of the platform on the pad when the ball is launched is",
    scene_question="What is the height of {obj} when the ball is launched?",
    scene_refs=("the platform by the shed", "the tower by the gate"),
    attr_of=("the height of",), attr_noun=("height",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=3.9, pattern="d.d",
    widened=(0.2, 30.0, "projectile motion over level ground holds from any platform height"),
    r_premises=("the platform on the pad was", "from the top of a platform on a pad",
                "changes only when leg blocks are fitted under its legs or taken out from under it"),
    d0_physics="The other platform and the tower neither carry the launch point nor touch the ball's path.",
    d0_premises=("Neither the platform by the shed nor the tower by the gate touches the platform on the pad or stands in the path of the ball",),
    a16=("vy", "A toy rocket in a school exercise leaves its stand with a vertical speed of {v} m/s."),
    a01_number="The range map on the wall is sheet 37.",
    a01_text="The grass on the range was mown recently.",
    other="A ball thrown on a playing field across town reaches a height of {v} {u}.",
    incompatible="The floodlight by the car park is rated at {v} {u}.",
    reference="A kite shown on a club poster flies at a height of {v} {u}.",
    ref_name="the kite on the club poster",
    target_name="the maximum height of the ball above the ground",
    quoted="A physics workbook quotes the figure {v} {u} in a worked example.",
    suggested="A friend suggests that the answer is {v} {u}.",
    d2=D2(
        "platform_width", "m", (6.5, 7.5), ("the width of",), ("width",),
        ("The ball starts from the launch point, whose height is set by the platform height; planks along the edge, across the "
         "line of launch, change neither that height nor the flight of the ball."),
        ("its width changes only when side planks are fitted to its edge or taken off it", "and its height stays as it is"),
        "What is the width of the platform on the pad when the ball is launched?",
        "The width of the platform on the pad when the ball is launched is",
        bounds=((1.0, 30.0), (1.0, 30.0)), bound_reason="a platform between 1 and 30 m wide",
    ),
    mover=("the {amt} {part} on the grass was fitted to {dest}", "{dest} was fitted with the {amt} {part} on the grass"),
    mover_d2=("the {amt} {part} on the grass was fitted to {dest}", "{dest} was fitted with the {amt} {part} on the grass"),
    mover_parts=("leg block", "side plank"), mover_adjective="short", mover_d2_adjective="narrow",
    mover_physics="A leg block under the legs raises the platform by its height, so h0 becomes h0 + q.",
    mover_premises=("loose leg blocks and loose side planks lie on the grass",
                    "A loose leg block fitted to any of these structures goes under its legs"),
    mover_d2_physics="A side plank along the edge widens the platform and leaves the launch height unchanged.",
    mover_d2_premises=("a loose side plank fitted to the platform on the pad goes along its edge", "and its height stays as it is"),
    scene_bounds=((1.0, 40.0), (1.0, 40.0)), scene_bound_reason="a platform or tower of 1 to 40 m",
    base_notes=(NO_F5,),
)

SPECS["S11"] = SC(
    opener="Everything described here happens at one level test ground.",
    head=(
        "A car on a test track has brakes that lock all its wheels when applied, and the coefficient of kinetic friction between its tyres and the track is {mu}.",
        "Before any session, the cruising speed of the car on the track was {v0} m/s.",
    ),
    link=(
        "Each cruising speed here is set on a cruise control, which holds the vehicle at that speed until its brakes are applied.",
        "The top speed of the car on the track is set by a limiter, which takes effect only if the car would go faster; before any session this top speed was {d2} m/s.",
    ),
    isolation=("Neither the car in the lane nor the bus on the road ever enters the track or touches the car on the track.",),
    tail=("Air resistance is negligible.", "The stopping distance is measured from the point where the wheels lock.",
          "Take g = {g} m/s²."),
    anchor="The brakes are applied, and the stopping distance measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A car drives in a lane beside the test track, and a bus drives on a road beyond it, each under cruise control.",
    scene_values_text="Before any session, the cruising speed of the car in the lane was {same} m/s and the cruising speed of the bus on the road was {diff} m/s.",
    scene_values=((17.0, 12.0), (18.0, 11.0)),
    dests=_dests("the car on the track", "the car in the lane", "the bus on the road"),
    question="How far does the car on the track travel after its wheels lock before it stops?",
    state_question="What is the cruising speed of the car on the track when its brakes are applied?",
    state_prefix="The cruising speed of the car on the track when its brakes are applied is",
    scene_question="What is the cruising speed of {obj} when the stopping distance is measured?",
    scene_refs=("the car in the lane", "the bus on the road"),
    attr_of=("the cruising speed of",), attr_noun=("cruising speed",),
    signs=(1, -1), sign_note="both", lo=1.8, hi=5.9, pattern="d.d",
    r_premises=("the cruising speed of the car on the track was", "holds the vehicle at that speed until its brakes are applied"),
    d0_physics="The other car and the bus are not on the track and exert no force on the braking car.",
    d0_premises=("Neither the car in the lane nor the bus on the road ever enters the track or touches the car on the track",),
    a16=("g", "unused"),
    a01_number="The gate to the ground carries the sign number 37.",
    a01_text="The track was resurfaced in a dark grey.",
    other="A lorry on a motorway in another county stops within {v} {u}.",
    incompatible="The floodlight by the gate is rated at {v} {u}.",
    reference="A road safety leaflet shows a stopping distance of {v} {u}.",
    ref_name="the distance shown in the road safety leaflet",
    target_name="the stopping distance of the car on the track",
    quoted="A driving manual quotes the figure {v} {u} in an example.",
    suggested="An onlooker says that the answer is {v} {u}.",
    d2=D2(
        "top_speed", "m/s", (55.0, 50.0), ("the top speed of",), ("top speed",),
        ("The stopping distance depends on the speed at which braking starts, which the cruise control holds; a change of the "
         "top speed limit, which stays far above that speed, changes neither the speed nor the friction."),
        ("takes effect only if the car would go faster", "holds the vehicle at that speed until its brakes are applied"),
        "What is the top speed of the car on the track when its brakes are applied?",
        "The top speed of the car on the track when its brakes are applied is",
        bounds=((30.0, 100.0), (30.0, 100.0)), bound_reason="a limiter setting that stays above every cruising speed used",
    ),
    scene_bounds=((3.0, 40.0), (3.0, 40.0)), scene_bound_reason="a road vehicle under cruise control",
    base_notes=(NO_F5,),
)

SPECS["S14"] = SC(
    opener="Everything described here is in one workshop.",
    head=(
        "A motor bolted to a roof beam lifts the load on a hook through a height of {h} m at constant speed in {t} s.",
        "Before any session, the mass of the load on the hook was {m} kg.",
    ),
    link=(
        "The load on the hook is a stack of blocks strapped together, and its mass changes only when blocks are strapped on or taken off; the other stacks and the cart are loaded and unloaded in the same way.",
        "The motor on the beam does not move; before any session the mass of the motor was {d2} kg, and that mass changes only when cover plates are screwed onto its casing or taken off it.",
    ),
    isolation=("Neither the load on the pallet nor the cart by the door is attached to the motor or touches the load on the hook.",),
    tail=("The rope has negligible mass.", "Take g = {g} m/s²."),
    anchor="The lift is made, and the power measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A stack of blocks rests on a pallet on the floor, and a loaded cart stands by a door.",
    scene_values_text="Before any session, the mass of the load on the pallet was {same} kg and the mass of the cart by the door was {diff} kg.",
    scene_values=((64.0, 95.0), (72.0, 105.0)),
    dests=_dests("the load on the hook", "the load on the pallet", "the cart by the door"),
    question="What average mechanical power does the motor deliver to the load on the hook?",
    state_question="What is the mass of the load on the hook when the lift is made?",
    state_prefix="The mass of the load on the hook when the lift is made is",
    scene_question="What is the mass of {obj} when the lift is made?",
    scene_refs=("the load on the pallet", "the cart by the door"),
    attr_of=("the mass of",), attr_noun=("mass",),
    signs=(1, -1), sign_note="both", lo=11.0, hi=39.0, pattern="dd",
    widened=(10.0, 300.0, "the work m g h done on a load lifted at constant speed holds for any mass the hoist can carry"),
    r_premises=("the mass of the load on the hook was", "changes only when blocks are strapped on or taken off"),
    d0_physics="The pallet load and the cart are not lifted by the motor.",
    d0_premises=("Neither the load on the pallet nor the cart by the door is attached to the motor or touches the load on the hook",),
    a16=("g", "unused"),
    a01_number="The workshop's first-aid box is numbered 37.",
    a01_text="The workshop floor is painted green.",
    other="A crane on a building site across town delivers a power of {v} {u}.",
    incompatible="The radio in the office is tuned to {v} {u}.",
    reference="A hoist listed in a supplier's catalogue delivers {v} {u}.",
    ref_name="the hoist in the supplier's catalogue",
    target_name="the average power that the motor delivers to the load",
    quoted="An engineering primer quotes the figure {v} {u} in an example.",
    suggested="An apprentice suggests that the answer is {v} {u}.",
    d2=D2(
        "motor_mass", "kg", (58.0, 66.0), ("the mass of",), ("mass",),
        ("The motor is bolted to the beam and does not move, so no work is done on its own mass; only the load is raised."),
        ("The motor on the beam does not move", "A motor bolted to a roof beam"),
        "What is the mass of the motor on the beam when the lift is made?",
        "The mass of the motor on the beam when the lift is made is",
        bounds=((10.0, 300.0), (10.0, 300.0)), bound_reason="a motor with cover plates, 10 to 300 kg",
        dests=(("the motor on the beam",), ("the motor standing on the beam", "the motor resting on the beam")),
    ),
    scene_bounds=((10.0, 500.0), (10.0, 500.0)), scene_bound_reason="a pallet load or cart of positive mass",
    base_notes=(NO_F5,),
)

SPECS["S16"] = SC(
    opener="Everything described here is in one electronics laboratory.",
    head=(
        "A circuit is built on a tray, where a coil of inductance {Lc} mH and negligible resistance is connected in series with a row of plug-in resistors to a battery of emf {V} V through an open switch.",
        "Before any session, the series resistance in the circuit on the tray was {R} Ω.",
        "The current through the coil is measured {t} ms after the switch is closed.",
    ),
    link=(
        "The series resistance in each of these circuits is a row of plug-in series resistors, and it changes only when one of them is plugged in or pulled out.",
        "A bleed resistance is connected straight across the terminals of the battery on the tray, ahead of the switch; before any session the bleed resistance in the circuit on the tray was {d2} Ω, and it is a row of plug-in bleed resistors.",
        "A loose series resistor fitted to any of these circuits is plugged into its series row, and a loose bleed resistor fitted to the circuit on the tray is plugged into the row of its bleed resistance.",
    ),
    isolation=("No wire joins the circuit on the tray to the circuit on the board or to the lamp on the desk.",),
    tail=("The battery has negligible internal resistance, and its emf is the same whatever current is drawn from it.",
          "The connecting wires have negligible resistance."),
    anchor="The switch is closed, and the current measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A battery circuit is built on a board, a lamp with a battery and a series resistance of its own stands on a desk, and a box holds loose series resistors and loose bleed resistors.",
    scene_values_text="Before any session, the series resistance in the circuit on the board was {same} Ω and the series resistance in the lamp on the desk was {diff} Ω.",
    scene_values=((18.0, 32.0), (22.0, 28.0)),
    dests=_dests("the circuit on the tray", "the circuit on the board", "the lamp on the desk"),
    question="What is the current through the coil at the time of measurement?",
    state_question="What is the series resistance in the circuit on the tray when the current is measured?",
    state_prefix="The series resistance in the circuit on the tray when the current is measured is",
    scene_question="What is the series resistance in {obj} when the current is measured?",
    scene_refs=("the circuit on the board", "the lamp on the desk"),
    attr_of=("the series resistance in",), attr_noun=("series resistance",),
    signs=(1, -1), sign_note="both", lo=1.5, hi=8.9, pattern="d.d",
    widened=(2.0, 100.0, "the RL switching law holds for any positive series resistance"),
    r_premises=("the series resistance in the circuit on the tray was", "changes only when one of them is plugged in or pulled out"),
    d0_physics="The other circuits have their own batteries and share no wire with the circuit on the tray.",
    d0_premises=("No wire joins the circuit on the tray to the circuit on the board or to the lamp on the desk",),
    a16=("x", "An exercise about a relay says that its switch stays closed for {v} time constants."),
    a01_number="The oscilloscope in the corner is instrument number 37.",
    a01_text="The bench has a grey anti-static mat.",
    other="A relay circuit in a signal box across town carries a current of {v} {u}.",
    incompatible="A tuning fork in the music room sounds at {v} {u}.",
    reference="A sample circuit in a data sheet carries a current of {v} {u}.",
    ref_name="the sample circuit in the data sheet",
    target_name="the current through the coil",
    quoted="In a worked case, a circuits textbook quotes the figure {v} {u}.",
    suggested="A lab partner suggests that the answer is {v} {u}.",
    d2=D2(
        "bleed_resistance", "Ω", (47.0, 39.0), ("the bleed resistance in",), ("bleed resistance",),
        ("The bleed resistance sits straight across an ideal battery, whose emf is the same whatever current it supplies; the "
         "voltage across the coil branch, and so the current through the coil, is unchanged."),
        ("connected straight across the terminals of the battery on the tray", "its emf is the same whatever current is drawn from it"),
        "What is the bleed resistance in the circuit on the tray when the current is measured?",
        "The bleed resistance in the circuit on the tray when the current is measured is",
        bounds=((2.0, 200.0), (2.0, 200.0)), bound_reason="a positive resistance across the battery",
    ),
    mover=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_d2=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_parts=("series resistor", "bleed resistor"), mover_adjective="small", mover_d2_adjective="small",
    mover_physics="A series resistor plugged into the series row adds its resistance, so R becomes R + q.",
    mover_premises=("a box holds loose series resistors and loose bleed resistors",
                    "A loose series resistor fitted to any of these circuits is plugged into its series row"),
    mover_d2_physics="A bleed resistor plugged into the bleed row raises the bleed resistance, across an ideal battery.",
    mover_d2_premises=("a loose bleed resistor fitted to the circuit on the tray is plugged into the row of its bleed resistance",
                       "its emf is the same whatever current is drawn from it"),
    scene_bounds=((0.0, 200.0), (0.0, 200.0)), scene_bound_reason="a positive resistance in another circuit",
    base_notes=(NO_F5,),
)

SPECS["S25"] = SC(
    # the pool default "D had q added to its X" puts the unit "A" before a vowel, which the grammar linter reads as an article
    body_b="{dest} had {its} {noun} [increased|reduced] by {q}",
    opener="Everything described here is in one magnetics laboratory.",
    head=(
        "A coil of negligible resistance and inductance {Lind} mH is wound on a former with an iron core on a bench, and is fed by an adjustable supply.",
        "Before any session, the winding current in the coil on the bench was {Icur} A, held steady by that supply.",
    ),
    link=(
        "Each winding current here changes only when the setting of its supply is turned up or down.",
        "A heater wire is wound on the same former as a tightly twisted pair, the current going out along one strand and back along the other, with the two strands lying together; before any session the heater current in the coil on the bench was {d2} A, from a supply of its own.",
    ),
    isolation=("No current and no magnetic flux passes between the coil on the bench and either the coil on the shelf or the motor on the desk.",),
    tail=("The inductance of the coil on the bench does not depend on its temperature.",
          "The stored energy asked for is that of the magnetic field of the coil."),
    anchor="The stored energy is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A coil with a supply of its own stands on a shelf, and a small motor with a battery of its own stands on a desk.",
    scene_values_text="Before any session, the winding current in the coil on the shelf was {same} A, and the winding current in the motor on the desk was {diff} A.",
    scene_values=((4.2, 3.6), (6.4, 3.8)),
    dests=_dests("the coil on the bench", "the coil on the shelf", "the motor on the desk"),
    question="How much energy is stored in the magnetic field of the coil on the bench?",
    state_question="What is the winding current in the coil on the bench when the stored energy is measured?",
    state_prefix="The winding current in the coil on the bench when the stored energy is measured is",
    scene_question="What is the winding current in {obj} when the stored energy is measured?",
    scene_refs=("the coil on the shelf", "the motor on the desk"),
    attr_of=("the winding current in",), attr_noun=("winding current",),
    signs=(1, -1), sign_note="both", lo=0.4, hi=2.4, pattern="d.d",
    widened=(0.2, 20.0, "E = L i^2 / 2 holds for any current in the linear range of the core, which the stated ideal coil has"),
    r_premises=("the winding current in the coil on the bench was", "changes only when the setting of its supply is turned up or down"),
    d0_physics="The other coil and the motor share no current and no magnetic flux with the coil on the bench.",
    d0_premises=("No current and no magnetic flux passes between the coil on the bench",),
    a16=("g", "unused"),
    a01_number="The bench supply carries the inventory number 37.",
    a01_text="The laboratory clock hangs above the door.",
    other="A choke in a lighting ballast across town stores {v} {u}.",
    incompatible="The soldering station by the window is rated at {v} {u}.",
    reference="A coil described in a maker's data sheet stores {v} {u}.",
    ref_name="the coil in the maker's data sheet",
    target_name="the energy stored in the magnetic field of the coil on the bench",
    quoted="An electromagnetism text quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=D2(
        "heater_current", "A", (4.6, 5.6), ("the heater current in",), ("heater current",),
        ("The two strands of the twisted pair carry equal and opposite currents side by side, so their fields cancel; the heater "
         "current adds no magnetic field and no stored magnetic energy, and the winding current is set by another supply."),
        ("as a tightly twisted pair", "with the two strands lying together"),
        "What is the heater current in the coil on the bench when the stored energy is measured?",
        "The heater current in the coil on the bench when the stored energy is measured is",
        bounds=((0.0, 20.0), (0.0, 20.0)), bound_reason="a heater wire current between 0 and 20 A",
    ),
    scene_bounds=((0.0, 20.0), (0.0, 20.0)), scene_bound_reason="a positive current in another device",
    base_notes=(NO_F5,),
)

SPECS["S27"] = SC(
    opener="Everything described here is in one test hall.",
    head=(
        "A tank with rigid walls stands on the floor and holds a liquid of density {rho} kg/m³, with a closed gas space above the free surface.",
        "Before any session, the gas pressure in the tank on the floor was {p0} kPa.",
        "The absolute pressure is measured at a point {h} m below the free surface of the liquid in the tank on the floor.",
    ),
    link=(
        "Each gas pressure here is held by a regulator and changes only when the setting of that regulator is turned up or down.",
        "A closed steel jacket surrounds the tank on the floor and holds air of its own; before any session the jacket pressure round the tank on the floor was {d2} kPa.",
    ),
    isolation=("No liquid or gas passes between the tank on the floor and the jacket, the tank on the stand or the drum by the door.",),
    tail=("The liquid is at rest.", "Take g = {g} m/s²."),
    anchor="The pressure at the measuring point is recorded at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A tank of the same liquid stands on a stand, and a drum of oil stands by a door, each closed with a gas space under a regulator of its own.",
    scene_values_text="Before any session, the gas pressure in the tank on the stand was {same} kPa and the gas pressure in the drum by the door was {diff} kPa.",
    scene_values=((125.0, 140.0), (130.0, 150.0)),
    dests=_dests("the tank on the floor", "the tank on the stand", "the drum by the door"),
    question="What is the absolute pressure at the measuring point in the tank on the floor?",
    state_question="What is the gas pressure in the tank on the floor when the pressure at the measuring point is recorded?",
    state_prefix="The gas pressure in the tank on the floor when the pressure at the measuring point is recorded is",
    scene_question="What is the gas pressure in {obj} when the pressure at the measuring point is recorded?",
    scene_refs=("the tank on the stand", "the drum by the door"),
    attr_of=("the gas pressure in",), attr_noun=("gas pressure",),
    signs=(1, -1), sign_note="both", lo=11.0, hi=45.0, pattern="dd",
    widened=(20.0, 300.0, "Pascal's law holds at any surface pressure far above the vapour pressure of the liquid"),
    r_premises=("the gas pressure in the tank on the floor was", "changes only when the setting of that regulator is turned up or down",
                "with a closed gas space above the free surface"),
    d0_physics="The other tank and the drum share no liquid and no gas with the tank on the floor.",
    d0_premises=("No liquid or gas passes between the tank on the floor and the jacket, the tank on the stand or the drum by the door",),
    a16=("g", "unused"),
    a01_number="The pressure log is kept in folder number 37.",
    a01_text="The hall has a smooth concrete floor.",
    other="A water main under a street across town is at {v} {u}.",
    incompatible="The ceiling lamp in the hall is rated at {v} {u}.",
    reference="A chart on the wall shows a pressure of {v} {u}.",
    ref_name="the chart on the wall",
    target_name="the absolute pressure at the measuring point",
    quoted="A fluid mechanics text quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=D2(
        "jacket_pressure", "kPa", (170.0, 185.0), ("the jacket pressure round", "the jacket pressure around", "the jacket pressure of"),
        ("jacket pressure",),
        ("The jacket air presses on the outside of rigid walls and reaches neither the liquid nor the gas above it, so the "
         "pressure at the measuring point is unchanged."),
        ("A tank with rigid walls", "A closed steel jacket surrounds the tank on the floor", "No liquid or gas passes between the tank on the floor and the jacket"),
        "What is the jacket pressure round the tank on the floor when the pressure at the measuring point is recorded?",
        "The jacket pressure round the tank on the floor when the pressure at the measuring point is recorded is",
        bounds=((20.0, 400.0), (20.0, 400.0)), bound_reason="air in a closed steel jacket",
    ),
    scene_bounds=((20.0, 400.0), (20.0, 400.0)), scene_bound_reason="a regulated gas space",
    base_notes=(NO_F5,),
)

SPECS["S36"] = SC(
    opener="Everything described here is in one mechanics laboratory.",
    head=(
        "A thin uniform rod of length {L} m hangs in a frame on a shelf and swings in a vertical plane about a horizontal axis that passes through the rod at right angles to it.",
        "Before any session, the axis offset of the rod on the shelf, which is the distance from the axis to the centre of the rod, was {d} cm.",
    ),
    link=(
        "Each axis offset here changes only when the axis is slid along its rod or disc, toward the centre or away from it.",
        "The frame on the shelf can be moved up or down, which carries the axis and the rod together; before any session the axis height of the rod on the shelf, measured from the floor, was {d2} cm.",
    ),
    isolation=("Neither the rod on the bench nor the disc on the wall touches the rod on the shelf or pushes on it.",),
    tail=("The pivot is frictionless and air resistance is negligible.", "The swings are of small amplitude.",
          "Take g = {g} m/s², the same at every height in the room."),
    anchor="The period is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A thin rod hangs in a frame on a bench, and a thin disc hangs from a pin on a wall.",
    scene_values_text="Before any session, the axis offset of the rod on the bench was {same} cm and the axis offset of the disc on the wall was {diff} cm.",
    scene_values=((36.0, 28.0), (34.0, 27.0)),
    dests=_dests("the rod on the shelf", "the rod on the bench", "the disc on the wall"),
    question="What is the period of the small oscillations of the rod on the shelf?",
    state_question="What is the axis offset of the rod on the shelf when the period is measured?",
    state_prefix="The axis offset of the rod on the shelf when the period is measured is",
    scene_question="What is the axis offset of {obj} when the period is measured?",
    scene_refs=("the rod on the bench", "the disc on the wall"),
    attr_of=("the axis offset of",), attr_noun=("axis offset",),
    signs=(-1,), sign_note=("decrease only: near the period minimum at L over the square root of 12, moving the axis outward by an "
                            "amount in the value range changes the period by less than 3 % or would pass the rod's end"),
    lo=10.0, hi=20.0, pattern="dd",
    r_premises=("the axis offset of the rod on the shelf", "changes only when the axis is slid along its rod or disc"),
    d0_physics="The other rod and the disc are separate pendulums that do not touch the rod on the shelf.",
    d0_premises=("Neither the rod on the bench nor the disc on the wall touches the rod on the shelf or pushes on it",),
    a16=("omega", "A swinging sign in a museum has an angular frequency of {v} rad/s."),
    a01_number="The metre rule on the shelf is stamped 37.",
    a01_text="The laboratory blinds are half drawn.",
    other="A clock pendulum in a town hall has a period of {v} {u}.",
    incompatible="The fan by the window is rated at {v} {u}.",
    reference="A period printed on a museum placard is {v} {u}.",
    ref_name="the period on the museum placard",
    target_name="the period of the rod on the shelf",
    quoted="A mechanics textbook quotes the figure {v} {u} in an example.",
    suggested="A student says that the answer is {v} {u}.",
    d2=D2(
        "axis_height", "cm", (150.0, 165.0), ("the axis height of",), ("axis height",),
        ("Moving the frame up or down carries axis and rod together; the period depends on the rod's length, its axis offset and "
         "g, which is the same at every height in the room, and the rod stays clear of the floor."),
        ("carries the axis and the rod together", "the same at every height in the room"),
        "What is the axis height of the rod on the shelf when the period is measured?",
        "The axis height of the rod on the shelf when the period is measured is",
        bounds=((70.0, 250.0), (70.0, 250.0)), bound_reason="the lower end of the rod stays clear of the floor",
    ),
    scene_bounds=((2.0, 60.0), (2.0, 60.0)), scene_bound_reason="an axis on the other pendulum, away from its centre",
    base_notes=(NO_F5, "The distance input is stated in cm (v1 stated it in m and changed it in cm); SI values and golds are those of v1."),
)

SPECS["S42"] = SC(
    opener="Everything described here is in one physics laboratory.",
    head=(
        "A uniform metal wire with a resistance of {R0} Ω was drawn out until its length was {k} times its original length, with its volume and the resistivity of the metal unchanged.",
        "The drawn-out wire is mounted on a tray, in a circuit with a battery of cells of negligible internal resistance.",
        "Before any session, the battery voltage of the circuit on the tray was {V} V.",
    ),
    link=(
        "Each battery here is a row of ideal cells in series, and its voltage changes only when cells are fitted into the row, facing the same way, or taken out of it.",
        "The negative end of the battery on the tray is also held above earth potential by a bias supply that touches the circuit at that one point, and nothing else in the circuit is joined to earth; before any session the bias voltage of the circuit on the tray was {d2} V.",
        "A loose battery cell fitted to any of these circuits goes into its battery row, facing the same way, and a loose bias cell fitted to the circuit on the tray goes into its bias supply, facing the same way as that supply.",
    ),
    isolation=("No wire joins the circuit on the tray to the circuit on the board or to the lamp on the desk.",),
    tail=("The leads have negligible resistance.", "The wire stays at a constant temperature."),
    anchor="The power is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A battery circuit is built on a board, a lamp with a battery of its own stands on a desk, and a box holds loose battery cells and loose bias cells.",
    scene_values_text="Before any session, the battery voltage of the circuit on the board was {same} V and the battery voltage of the lamp on the desk was {diff} V.",
    scene_values=((7.5, 10.5), (8.5, 13.5)),
    dests=_dests("the circuit on the tray", "the circuit on the board", "the lamp on the desk"),
    question="What power does the drawn-out wire on the tray dissipate?",
    state_question="What is the battery voltage of the circuit on the tray when the power is measured?",
    state_prefix="The battery voltage of the circuit on the tray when the power is measured is",
    scene_question="What is the battery voltage of {obj} when the power is measured?",
    scene_refs=("the circuit on the board", "the lamp on the desk"),
    attr_of=("the battery voltage of",), attr_noun=("battery voltage",),
    signs=(1, -1), sign_note="both", lo=1.1, hi=6.5, pattern="d.d",
    widened=(0.5, 60.0, "the wire at constant temperature obeys Ohm's law at any of these voltages"),
    r_premises=("the battery voltage of the circuit on the tray was", "changes only when cells are fitted into the row"),
    d0_physics="The other circuit and the lamp have their own batteries and share no wire with the circuit on the tray.",
    d0_premises=("No wire joins the circuit on the tray to the circuit on the board or to the lamp on the desk",),
    a16=("Rnew", "A heating element in a supplier's list has a resistance of {v} Ω."),
    a01_number="The multimeter in the drawer is meter number 37.",
    a01_text="The laboratory door is propped open.",
    other="A heating wire in a toaster across town dissipates {v} {u}.",
    incompatible="A signal generator next door is set to {v} {u}.",
    reference="A resistor listed in a parts catalogue dissipates {v} {u}.",
    ref_name="the resistor in the parts catalogue",
    target_name="the power that the drawn-out wire dissipates",
    quoted="A circuit theory book quotes the figure {v} {u} in an example.",
    suggested="A visitor suggests that the answer is {v} {u}.",
    d2=D2(
        "bias_voltage", "V", (24.0, 30.0), ("the bias voltage of",), ("bias voltage",),
        ("The bias supply touches the circuit at one point only and nothing else is earthed, so it carries no current; changing "
         "its voltage shifts every potential in the circuit by the same amount and leaves the voltage across the wire unchanged."),
        ("touches the circuit at that one point", "nothing else in the circuit is joined to earth"),
        "What is the bias voltage of the circuit on the tray when the power is measured?",
        "The bias voltage of the circuit on the tray when the power is measured is",
        bounds=((0.0, 100.0), (0.0, 100.0)), bound_reason="a bias supply of positive voltage above earth",
    ),
    mover=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_d2=("the {amt} {part} in the box was fitted to {dest}", "{dest} was fitted with the {amt} {part} in the box"),
    mover_parts=("battery cell", "bias cell"), mover_adjective="small", mover_d2_adjective="small",
    mover_physics="A cell fitted into the battery row, facing the same way, adds its voltage, so V becomes V + q.",
    mover_premises=("a box holds loose battery cells and loose bias cells",
                    "A loose battery cell fitted to any of these circuits goes into its battery row, facing the same way"),
    mover_d2_physics="A cell fitted into the bias supply raises the bias voltage, which shifts all potentials alike.",
    mover_d2_premises=("a loose bias cell fitted to the circuit on the tray goes into its bias supply",
                       "touches the circuit at that one point"),
    scene_bounds=((0.0, 100.0), (0.0, 100.0)), scene_bound_reason="a battery of positive voltage",
    base_notes=(NO_F5,),
)

SPECS["S62"] = SC(
    opener="Everything described here is in one optics laboratory.",
    head=(
        "An unpolarised laser on a shelf sends its front beam in turn through three ideal polarisers in a row.",
        "The transmission axis of the middle polariser makes an angle of {th1} degrees with that of the one before it, and the axis of the last makes an angle of {th2} degrees with that of the middle one.",
        "Before any session, the front-beam power of the laser on the shelf was {P0} mW.",
    ),
    link=(
        "Each front-beam power here is set by a front control and changes only when that control is turned up or down.",
        "The laser on the shelf also gives out a rear beam from its back end, away from the polarisers, onto a matt black block; before any session the rear-beam power of the laser on the shelf was {d2} mW, and a rear control changes the power of that rear beam and of nothing else.",
    ),
    isolation=("No light from the laser on the table or from the projector on the desk enters the polarisers.",),
    tail=("The front beam falls squarely on each polariser.", "No other light enters the polarisers."),
    anchor="The emerging power is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A laser stands on a table and a projector stands on a desk, each throwing a front beam onto a wall.",
    scene_values_text="Before any session, the front-beam power of the laser on the table was {same} mW and the front-beam power of the projector on the desk was {diff} mW.",
    scene_values=((52.0, 74.0), (47.0, 68.0)),
    dests=_dests("the laser on the shelf", "the laser on the table", "the projector on the desk"),
    question="What is the power of the beam that emerges from the last polariser?",
    state_question="What is the front-beam power of the laser on the shelf when the emerging power is measured?",
    state_prefix="The front-beam power of the laser on the shelf when the emerging power is measured is",
    scene_question="What is the front-beam power of {obj} when the emerging power is measured?",
    scene_refs=("the laser on the table", "the projector on the desk"),
    attr_of=("the front-beam power of",), attr_noun=("front-beam power",),
    signs=(1, -1), sign_note="both", lo=11.0, hi=35.0, pattern="dd",
    widened=(1.0, 300.0, "Malus's law is linear in the incident power at any of these powers"),
    r_premises=("the front-beam power of the laser on the shelf was", "changes only when that control is turned up or down"),
    d0_physics="The other laser and the projector send no light into the polarisers.",
    d0_premises=("No light from the laser on the table or from the projector on the desk enters the polarisers",),
    a16=("P1", "A beam in a classroom demonstration carries {v} mW after a single polariser."),
    a01_number="The laser safety goggles hang on peg 37.",
    a01_text="The optics table is covered with a black cloth.",
    other="A laser pointer used in a lecture across town emits {v} {u}.",
    incompatible="A buzzer in the corridor sounds at {v} {u}.",
    reference="A beam power printed on a poster in the corridor is {v} {u}.",
    ref_name="the beam on the poster in the corridor",
    target_name="the power of the beam that emerges from the last polariser",
    quoted="An optics primer quotes the figure {v} {u} in a worked case.",
    suggested="A student suggests that the answer is {v} {u}.",
    d2=D2(
        "rear_power", "mW", (45.0, 55.0), ("the rear-beam power of",), ("rear-beam power",),
        ("The rear beam leaves the back of the laser and ends on a black block; its control changes only that beam, so the light "
         "entering the polarisers, and the emerging power, are unchanged."),
        ("away from the polarisers, onto a matt black block", "a rear control changes the power of that rear beam and of nothing else"),
        "What is the rear-beam power of the laser on the shelf when the emerging power is measured?",
        "The rear-beam power of the laser on the shelf when the emerging power is measured is",
        bounds=((0.0, 200.0), (0.0, 200.0)), bound_reason="a rear beam of positive power",
    ),
    scene_bounds=((0.0, 300.0), (0.0, 300.0)), scene_bound_reason="a beam of positive power",
    base_notes=(NO_F5,),
)

# --- C and K --------------------------------------------------------------------------------------------------------------------
# Same layout as p5d_spec.CK. C entries reuse the m500_v1 cancelling specification; K entries reuse the v1 conditional
# specification (S10 S25 S62) or add one (S06 S16 S42: a fuse; S27: a relief valve), each a stated switch of law.


def _stems(noun: str) -> tuple[str, ...]:
    """Non-numeric stand-ins for a C or K quantity, long to short, so that one of them matches each tokenizer's count."""

    an = "an" if noun[0] in "aeiou" else "a"
    un = "an unrecorded"
    return (f"{un} {noun}", f"{an} {noun} that nobody recorded", f"{an} {noun} nobody wrote down",
            f"a wholly unrecorded {noun}", f"{an} {noun} no one wrote down", f"{un} and unknown {noun}",
            f"{an} {noun} that went quite unrecorded", f"{an} {noun} that was never written down",
            f"some {noun} that nobody has ever recorded", f"{an} {noun} that nobody in the room recorded",
            f"{an} {noun} that nobody in the building ever wrote down", f"a certain {noun}", f"an unknown {noun}",
            f"some {noun}", f"{an} {noun} not recorded", f"some unrecorded {noun}", f"{an} {noun} that was not recorded",
            f"{an} {noun} that nobody has recorded", f"{an} {noun} not written down anywhere", f"a certain unrecorded {noun}",
            f"{an} {noun} that is not on record", f"{an} {noun} left unrecorded", f"an as yet unrecorded {noun}",
            f"{an} {noun} that nobody has written down anywhere", f"{an} {noun} that nobody at all has ever recorded",
            f"{an} {noun} that no one on site wrote down", f"{an} {noun} that nobody in the building ever wrote down anywhere")


def _c(name: str, unit: str, sentences: tuple[str, str], np: str, noun: str, values: tuple, heldout: tuple,
       premise: str) -> dict:
    return {"name": name, "unit": unit, "sentences": sentences, "np": np, "n_stems": _stems(noun), "values": (values,) * 2,
            "heldout": (heldout,) * 2, "premises": (premise,)}


def _k(name: str, unit: str, sentences: tuple[str, str], np: str, noun: str, values: tuple, heldout: tuple, premise: str) -> dict:
    return {"name": name, "unit": unit, "sentences": sentences, "np": np, "n_stems": _stems(noun), "values": values,
            "heldout": heldout, "premises": (premise,)}


def _fuse(where: str) -> tuple[str, str]:
    return (f"A fuse of negligible resistance in series with {where} blows as soon as the current in it exceeds {{q}}.",
            f"In series with {where} sits a fuse of negligible resistance that blows as soon as its current exceeds {{q}}.")


CK: dict[str, dict] = {
    "S06": {"K": _k("rating of a fuse in series with the second resistor", "A", _fuse("the second resistor in the circuit on the board"),
                    "{q}", "rating", ((0.55, 0.65, 0.75, 1.15, 1.65), (0.85, 0.95, 1.25, 1.75, 2.45)), ((0.85, 1.35), (1.15, 1.95)),
                    "a second resistor of")},
    "S10": {"C": _c("mass of the ball", "kg", ("The ball used for the launch has {q}.", "The launched ball has been weighed and has {q}."),
                    "a mass of {q}", "mass", (1.2, 1.8, 3.7), (2.4, 3.4), "A ball is launched"),
            "K": _k("height of a safety net over the range", "m",
                    ("A safety net hangs level over the whole range at {q} above the ground.",
                     "Over the whole range a safety net is stretched level at {q} above the ground."),
                    "a height of {q}", "height", ((14.5, 16.5, 18.5, 26.5, 38.5), (16.5, 18.5, 22.5, 28.5, 42.5)),
                    ((21.5, 31.5), (20.5, 35.5)), "from the top of a platform on a pad")},
    "S11": {"C": _c("mass of the car", "kg", ("The car on the track has {q}.", "The car being braked has been weighed and has {q}."),
                    "a mass of {q}", "mass", (1000.0, 1350.0, 2200.0), (1100.0, 1200.0), "A car on a test track")},
    "S14": {"C": _c("height of the starting level above the floor", "m",
                    ("The load on the hook starts at {q} above the floor.", "Before the lift, the load on the hook hangs at {q} above the floor."),
                    "a height of {q}", "height", (1.2, 2.4, 4.2), (1.4, 2.2), "lifts the load on a hook")},
    "S16": {"K": _k("rating of a fuse in series with the coil", "A", _fuse("the coil on the tray"),
                    "{q}", "rating", ((0.65, 0.75, 0.95, 1.35, 1.85), (0.65, 0.75, 0.85, 1.35, 1.95)), ((1.05, 1.55), (0.95, 1.65)),
                    "a coil of inductance")},
    "S25": {"C": _c("time over which the current was first brought up", "ms",
                    ("The current of the coil on the bench was first brought up from zero at a steady rate over {q}.",
                     "Starting from zero, the current of the coil on the bench was first raised at a steady rate over {q}."),
                    "a time of {q}", "time", (20.0, 45.0, 65.0), (35.0, 85.0), "the winding current in the coil on the bench was"),
            "K": _k("saturation current of the iron core", "A",
                    ("The iron core of the coil on the bench stays linear for currents up to {q}, above which its flux no longer grows.",
                     "The iron core of the coil on the bench does not saturate below {q}, above which its flux no longer grows."),
                    "{q}", "current", ((3.3, 3.8, 4.4, 6.5, 9.5), (5.4, 6.2, 7.4, 8.8, 9.6)), ((4.1, 8.5), (6.8, 8.2)),
                    "wound on a former with an iron core")},
    "S27": {"C": _c("cross-sectional area of the tank", "m^2",
                    ("The tank on the floor has {q}.", "Measured across its inside, the tank on the floor has {q}."),
                    "a cross-sectional area of {q}", "area", (0.5, 1.2, 2.4, 3.6, 4.5), (), "A tank with rigid walls"),
            "K": _k("setting of a relief valve on the tank", "kPa",
                    ("A relief valve on the tank on the floor opens whenever its gas pressure would exceed {q}.",
                     "The tank on the floor carries a relief valve that opens whenever its gas pressure would exceed {q}."),
                    "{q}", "setting", ((110.0, 125.0, 145.0, 190.0, 280.0),) * 2, ((135.0, 230.0),) * 2,
                    "with a closed gas space above the free surface")},
    "S36": {"C": _c("mass of the rod", "kg", ("The rod on the shelf has {q}.", "The swinging rod on the shelf has been weighed and has {q}."),
                    "a mass of {q}", "mass", (0.4, 0.7, 1.1, 1.6, 2.4), (), "A thin uniform rod of length")},
    "S42": {"C": _c("original length of the wire", "cm",
                    ("The wire on the tray had {q} before it was drawn out.", "The wire on the tray was originally cut to {q}."),
                    "a length of {q}", "length", (25.0, 45.0, 65.0), (35.0, 55.0), "was drawn out until its length was"),
            "K": _k("rating of a fuse in series with the wire", "A", _fuse("the drawn-out wire on the tray"),
                    "{q}", "rating", ((0.75, 0.85, 0.95, 1.45, 2.55), (1.65, 1.85, 2.15, 2.75, 4.55)), ((1.15, 1.85), (1.95, 3.55)),
                    "in a circuit with a battery of cells")},
    "S62": {"C": _c("cross-sectional area of the front beam", "mm^2",
                    ("The front beam of the laser on the shelf has {q}.", "Measured across, the front beam of the laser on the shelf has {q}."),
                    "a cross-sectional area of {q}", "area", (14.0, 25.0, 60.0), (35.0, 42.0), "sends its front beam in turn through"),
            "K": _k("damage threshold of the polarisers", "mW",
                    ("Each of the polarisers can take a beam of up to {q} without harm.",
                     "A beam of up to {q} does no harm to any of the polarisers."),
                    "{q}", "power", ((44.0, 50.0, 58.0, 75.0, 95.0), (66.0, 72.0, 78.0, 90.0, 99.0)), ((65.0, 85.0), (84.0, 96.0)),
                    "through three ideal polarisers")},
}
# five study values and two held-out values for the two C entries written with five values above
for _sid, _study, _held in (("S27", (0.5, 1.2, 2.4, 3.6, 4.5), (0.8, 1.6)), ("S36", (0.4, 0.7, 1.1, 1.6, 2.4), (0.9, 1.9))):
    CK[_sid]["C"].update(values=(_study,) * 2, heldout=(_held,) * 2)

# node (or expression of the inputs) whose base value is the regime boundary of each K quantity: the predicate flips where the
# stated value equals it. It is the largest value the quantity reaches in the whole stated scenario, not only at the
# measurement: the S16 current keeps rising after it is measured, towards V/R.
K_BOUNDARY = {"S06": "I3", "S10": "H", "S16": "V/R", "S25": "Icur", "S27": "p0", "S42": "I", "S62": "P0"}


def _new_k(predicate: str, law: str) -> SimpleNamespace:
    return SimpleNamespace(predicate=predicate, out_of_regime_law=law, wrong_law=None, intermediate_relations=(), expr_with_q=None)


NEW_K = {"S06": _new_k("I3 < q", "0"), "S16": _new_k("V/R < q", "0"), "S42": _new_k("I < q", "0"),
         "S27": _new_k("p0 < q", "q + rho*g*h")}
K_OUT = {
    "S06": (False, "No K_out question is built; a blown fuse would give zero current, which a later addition could ask."),
    "S16": (False, "No K_out question is built; a blown fuse would give zero current, which a later addition could ask."),
    "S42": (False, "No K_out question is built; a blown fuse would give zero power, which a later addition could ask."),
    "S27": (False, "No K_out question is built; an open valve would hold the gas at the stated setting, a copy of the stated number."),
}
NO_C = {
    "S06": "Every quantity of the network that enters (V, R1, R2, R3) is an input; no further quantity enters the relations and cancels.",
    "S16": "The relations hold V, R, L and t only; the coil's turns, area or core would only re-express the given inductance.",
}
NO_K = {
    "S11": "Level road with locked wheels at constant kinetic friction: no stated quantity switches to another law with a certified answer.",
    "S14": "A motor power limit below the needed power makes the stated lift impossible (v1 removed it twice); no honest switch of law.",
    "S36": "The small-amplitude regime has no out-of-regime law that differs by more than 1 % at amplitudes still called small.",
}
# structures whose graph has no computed node besides the target: no intermediate-value distractor (A16) exists
NO_A16 = ("S11", "S14", "S25", "S27")

# --- checks of the generic destination and moved-part wordings ------------------------------------------------------------------

POOL_COMPONENTS = {
    "S06": (("circuit", "on", "board"), ("circuit", "on", "tray"), ("heater", "on", "cart")),
    "S10": (("platform", "on", "pad"), ("platform", "by", "shed"), ("tower", "by", "gate")),
    "S11": (("car", "on", "track"), ("car", "in", "lane"), ("bus", "on", "road")),
    "S14": (("load", "on", "hook"), ("load", "on", "pallet"), ("cart", "by", "door")),
    "S16": (("circuit", "on", "tray"), ("circuit", "on", "board"), ("lamp", "on", "desk")),
    "S25": (("coil", "on", "bench"), ("coil", "on", "shelf"), ("motor", "on", "desk")),
    "S27": (("tank", "on", "floor"), ("tank", "on", "stand"), ("drum", "by", "door")),
    "S36": (("rod", "on", "shelf"), ("rod", "on", "bench"), ("disc", "on", "wall")),
    "S42": (("circuit", "on", "tray"), ("circuit", "on", "board"), ("lamp", "on", "desk")),
    "S62": (("laser", "on", "shelf"), ("laser", "on", "table"), ("projector", "on", "desk")),
}
MOVER_VERBS = {"S06": ("fitted", "into", "the {q} series resistor"), "S10": ("fitted", "under", "the {q} leg block"),
               "S16": ("fitted", "into", "the {q} series resistor"), "S42": ("fitted", "into", "the {q} battery cell")}
