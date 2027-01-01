"""Scale-up batch 10: text layer of S43 S275 S363 S246 S324 S608 S459 S457 S605 S419 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module. One exception in the
loading: S324 comes through `v2/b10_s324_renamed.py`, which renames its input `d2` (a diameter) to `dk`, because the text
layer uses `d2` for the same-object attribute; values, solver and golds are those of `roles_m250p3_acwaves`.

F5 (formulas): the v1 base texts of S363 (the wave function of the box) and S608 (the expansion law and Bragg's law) state
standard formulas; they are removed and their markers registered in `p5d_spec.STANDARD_FORMULA_MARKERS`. Idealisations,
constants and model definitions (the index profile of S459) stay. S246 prints its coefficients "per metre" in words.

C: the v1 cancelling quantity of S363 S246 S324 S605. Values moved from v1 so that the values of one quantity have one
digit shape (number-free twins must match in tokens): S246 intensity 0.62, 3.5, 7.3 (held out 0.35, 2.6) W/m^2 to
1.8, 3.5, 7.3 (1.4, 2.6); S324 distance 0.35, 0.8, 1.45 (0.55, 1.5) m to 0.35, 0.75, 1.45 (0.55, 1.65); S605 length 9, 12,
14 (11, 13) cm to 12, 14, 18 (11, 16). K: none of the ten has a v1 conditional quantity,
so there is no K and no K_out (v1 reasons in `NO_K`).

Study-value windows are at least 3 times wide except S275 instance 0 (2.98x), S457 instance 1 (2.25x) and S459 instance 0
(2.44x); each reason is written at its entry (A12 addendum 16).
"""

from __future__ import annotations

import math

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of

BATCH_ID = "batch_10"
IDS = ("S43", "S275", "S363", "S246", "S324", "S608", "S459", "S457", "S605", "S419")
V1_SPEC_MODULE = {"S43": "roles_m250r3_b", "S275": "roles_m250r3n_qastro", "S363": "roles_m250p3_qsolid",
                  "S246": "roles_m250r3n_modern", "S324": "b10_s324_renamed", "S608": "roles_m250p4_b21",
                  "S459": "roles_m250p4_b06", "S457": "roles_m250p4_b06", "S605": "roles_m250p4_b21",
                  "S419": "roles_m250p4_b02"}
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


def _d2(node: str, unit: str, base: tuple, noun: str, physics: str, premises: tuple, target: str, when: str, bounds: tuple,
        reason: str, scene: tuple) -> D2:
    return D2(node, unit, base, (f"the {noun} of",), (noun,), physics, premises, f"What is the {noun} of {target} {when}?",
              f"The {noun} of {target} {when} is", bounds=(bounds, bounds), bound_reason=reason, scene=scene)


_sc(
    "S43", refs=("the unit in the harbor", "the unit in the agora", "the element in the choir"),
    opener="Everything described here belongs to one electrostatics workshop team.",
    head=(
        "A parallel-plate unit is set up in a harbor: two flat conducting plates, {d} mm apart, which with nothing but air between them have a capacitance of {C0} pF.",
        "Before any session, the operating voltage of the unit in the harbor, the emf of the battery that stays connected across its plates, was {V} V.",
        "Before the slab goes in, the plates are fully charged.",
        "The slab that goes in has dielectric constant {kappa}, thickness {t} mm and the same area as the plates, and it slides in parallel to them without touching either.",
    ),
    link=(
        "Each operating voltage here changes only when further cells are joined in series with the battery of that device, facing the same way, or some of its cells are taken out.",
        "Before any session, the nominal potential of the unit in the harbor, the potential difference that its maker marked on its casing and one that is never applied, was {d2} V, and this nominal potential changes only when its casing is marked anew.",
    ),
    isolation=(
        "Neither the unit in the agora nor the element in the choir shares a battery, a plate or a wire with the unit in the harbor.",
    ),
    tail=(
        "Edge effects at the plates are neglected, and the leads have no resistance.",
    ),
    anchor="The slab is slid in, and the additional charge drawn from the battery found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="One unit is set up in an agora and an element is set up in a choir, each with a battery of its own.",
    scene_values_text="Before any session, the operating voltage of the unit in the agora was {same} V and the operating voltage of the element in the choir was {diff} V; the nominal potential of the unit in the agora was {same_d2} V and the nominal potential of the element in the choir was {diff_d2} V.",
    scene_values=((9.5, 15.5), (16.5, 10.5)),
    posture=_posture("located", "is set up in a harbor", "One unit is set up in an agora", "an element is set up in a choir"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="How much additional charge does the battery of the unit in the harbor supply when the slab is slid in?",
    state_question="What is the operating voltage of the unit in the harbor when the slab is slid in?",
    state_prefix="The operating voltage of the unit in the harbor when the slab is slid in is",
    scene_question="What is the operating voltage of {obj} when the slab is slid in?",
    scene_refs=("the unit in the agora", "the element in the choir"),
    attr_of=("the operating voltage of",), attr_noun=("operating voltage",),
    lo=1.6, hi=7.9, pattern="d.d",
    widened=(0.5, 1000.0, "a linear capacitor takes the stated charge at every positive emf"),
    r_premises=("the operating voltage of the unit in the harbor", "changes only when further cells are joined in series with the battery of that device"),
    d0_physics="The other unit and the element have batteries of their own and share no plate or wire with the unit in the harbor.",
    d0_premises=("Neither the unit in the agora nor the element in the choir shares a battery, a plate or a wire with the unit in the harbor",),
    a16=("C", "A capacitance exercise gives a capacitance of {v} pF."),
    a01_number="The team's slab cupboard is numbered 37.",
    a01_text="The team has a copper lantern.",
    other="A capacitor studied at a laboratory across town draws {v} {u}.",
    incompatible="A clock by the slab cupboard ticks at {v} {u}.",
    reference="A charge printed in an electrostatics workbook is {v} {u}.",
    ref_name="the charge in the electrostatics workbook",
    target_name="the additional charge that the battery supplies",
    quoted="A dielectrics primer quotes the figure {v} {u} in an example.",
    suggested="A team member suggests that the answer is {v} {u}.",
    d2=_d2("nominal_potential", "V", (35.0, 48.0), "nominal potential",
           "The value marked on the casing is never applied; it changes neither the battery, the capacitance nor the charge.",
           ("the potential difference that its maker marked on its casing and one that is never applied", "changes only when its casing is marked anew"),
           "the unit in the harbor", "when the slab is slid in", (10.0, 5000.0), "a marked value above any emf used",
           ((31.0, 44.0), (52.0, 39.0))),
    scene_bounds=((0.5, 1000.0), (0.5, 1000.0)), scene_bound_reason="a positive emf",
)

_sc(
    "S275", refs=("the layer in the nave", "the layer in the hive", "the membrane in the nest"),
    opener="Everything described here belongs to one nanoscience reading circle.",
    head=(
        "An electron is held in a thin layer in a nave, where it moves across the layer as in a one-dimensional infinite square well of width {L} nm with impenetrable walls.",
        "It is in the stationary state with quantum number n = {n}, counting the ground state as n equal to one.",
        "Before any session, the slice width of the layer in the nave, the width of the slice of the well within which a probe responds, was {w} nm.",
        "That slice begins {x1} nm from the left wall of the well.",
    ),
    link=(
        "Each slice width here changes only when the right-hand edge of the slice read by that probe is moved farther to the right or brought toward the left.",
        "Before any session, the cover depth of the layer in the nave, the depth of the protective material grown over it, outside the well, was {d2} nm, and this cover depth changes only when more material is grown over it or some is etched away.",
    ),
    isolation=(
        "Neither the layer in the hive nor the membrane in the nest shares an electron, a wall or a probe with the layer in the nave.",
    ),
    tail=(
        "The position of the electron is measured with that probe, which responds only within its slice.",
    ),
    anchor="The position of the electron is measured, and the probability that the probe finds it worked out, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A layer is held in a hive and a membrane is held in a nest, each with an electron and a probe of its own.",
    scene_values_text="Before any session, the slice width of the layer in the hive was {same} nm and the slice width of the membrane in the nest was {diff} nm; the cover depth of the layer in the hive was {same_d2} nm and the cover depth of the membrane in the nest was {diff_d2} nm.",
    scene_values=((0.75, 1.2), (1.3, 0.72)),
    posture=_posture("located", "is held in a thin layer in a nave", "A layer is held in a hive", "a membrane is held in a nest"),
    valid=lambda v: v["x"] > 0 and v["x1"] + v["x"] <= v["L"] and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the probability that the probe finds the electron of the layer in the nave?",
    state_question="What is the slice width of the layer in the nave when the position is measured?",
    state_prefix="The slice width of the layer in the nave when the position is measured is",
    scene_question="What is the slice width of {obj} when the position of the electron in the nave is measured?",
    scene_refs=("the layer in the hive", "the membrane in the nest"),
    attr_of=("the slice width of",), attr_noun=("slice width",),
    # instance 0 is 2.98x (0.231 to 0.689): below 0.23 nm the probability moves by less than 3% there (the slice starts near a
    # node of the density), and the upper end keeps the slice inside the well
    lo=0.11, hi=0.66, pattern="0.00d", range_i=((0.23, 0.69), (0.11, 0.66)),
    r_premises=("the slice width of the layer in the nave", "changes only when the right-hand edge of the slice read by that probe is moved"),
    d0_physics="The other layer and the membrane hold electrons of their own and have probes of their own.",
    d0_premises=("Neither the layer in the hive nor the membrane in the nest shares an electron, a wall or a probe with the layer in the nave",),
    a16=("u1", "A quantum exercise gives a phase of {v}."),
    a01_number="The circle's chip drawer is numbered 37.",
    a01_text="The circle has a painted shutter.",
    other="An electron studied at a laboratory across town is found by its probe with a probability of {v}.",
    incompatible="A lamp by the chip drawer is rated at {v} {u}.",
    reference="A probability printed in a quantum mechanics table is {v}.",
    ref_name="the probability in the quantum mechanics table",
    target_name="the probability that the probe finds the electron",
    quoted="A quantum mechanics primer quotes the figure {v} in an example.",
    suggested="A reader suggests that the answer is {v}.",
    d2=_d2("cover_depth", "nm", (1.4, 1.7), "cover depth",
           "The material over the layer is outside the well, whose width and walls are stated; it changes neither the state nor the slice.",
           ("the depth of the protective material grown over it, outside the well", "changes only when more material is grown over it or some is etched away"),
           "the layer in the nave", "when the position is measured", (0.05, 100.0), "a positive depth of cover",
           ((1.9, 2.4), (2.2, 1.1))),
    scene_bounds=((0.05, 5.0), (0.05, 5.0)), scene_bound_reason="a positive width of a slice inside a well",
)

_sc(
    "S363", refs=("the strand in the niche", "the strand in the forum", "the filament in the lane"),
    base_notes=("The wave function of the first excited state, a standard formula, is not stated; the state is named.",),
    opener="Everything described here belongs to one mesoscopic physics team.",
    head=(
        "A thin strand in a niche carries one electron, which is confined along the strand between two impenetrable end walls: the potential energy is zero between the end walls and infinite beyond them.",
        "Before any session, the confinement length of the strand in the niche, the distance between its two end walls, was {L} nm.",
        "When its position is measured, the electron is prepared in the first excited state of the region then in place.",
        "The end walls are perfectly sharp, and the motion across the strand plays no role.",
    ),
    link=(
        "Each confinement length here changes only when one of the two end walls of that strand is moved along it.",
        "Before any session, the total length of the strand in the niche, counting the tails beyond the end walls, which the electron never enters, was {d2} nm, and this total length changes only when a tail is trimmed or grown.",
    ),
    isolation=(
        "Neither the strand in the forum nor the filament in the lane shares an electron or an end wall with the strand in the niche.",
    ),
    tail=(
        "The end walls keep their places throughout the measurement.",
    ),
    anchor="The electron is prepared, and the spread of its position found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A strand is held in a forum and a filament is held in a lane, each with an electron and end walls of its own.",
    scene_values_text="Before any session, the confinement length of the strand in the forum was {same} nm and the confinement length of the filament in the lane was {diff} nm; the total length of the strand in the forum was {same_d2} nm and the total length of the filament in the lane was {diff_d2} nm.",
    scene_values=((0.75, 1.3), (1.5, 0.9)),
    posture=_posture("located", "A thin strand in a niche", "A strand is held in a forum", "a filament is held in a lane"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="What is the standard deviation of the position of the electron along the strand in the niche?",
    state_question="What is the confinement length of the strand in the niche when the position is measured?",
    state_prefix="The confinement length of the strand in the niche when the position is measured is",
    scene_question="What is the confinement length of {obj} when the position of the electron in the niche is measured?",
    scene_refs=("the strand in the forum", "the filament in the lane"),
    attr_of=("the confinement length of",), attr_noun=("confinement length",),
    lo=0.12, hi=0.66, pattern="0.00d",
    widened=(0.1, 20.0, "the box law holds for every positive distance between the end walls"),
    r_premises=("the confinement length of the strand in the niche", "changes only when one of the two end walls of that strand is moved along it"),
    d0_physics="The other strand and the filament carry electrons of their own between end walls of their own.",
    d0_premises=("Neither the strand in the forum nor the filament in the lane shares an electron or an end wall with the strand in the niche",),
    a16=("xm", "A mechanics exercise gives a mean position of {v} nm."),
    a01_number="The team's sample tray is numbered 37.",
    a01_text="The team has a wicker stool.",
    other="An electron studied at a laboratory across town has a spread of {v} {u}.",
    incompatible="A lamp by the sample tray is rated at {v} {u}.",
    reference="A position spread printed in a nanophysics table is {v} {u}.",
    ref_name="the spread in the nanophysics table",
    target_name="the standard deviation of the position of the electron",
    quoted="A nanophysics primer quotes the figure {v} {u} in an example.",
    suggested="A researcher suggests that the answer is {v} {u}.",
    d2=_d2("total_length", "nm", (3.4, 2.9), "total length",
           "The tails beyond the impenetrable end walls hold no electron; their length changes neither the wave function nor its spread.",
           ("counting the tails beyond the end walls, which the electron never enters", "changes only when a tail is trimmed or grown"),
           "the strand in the niche", "when the position is measured", (0.1, 100.0), "a positive length of a strand",
           ((2.5, 3.8), (4.2, 3.1))),
    scene_bounds=((0.1, 20.0), (0.1, 20.0)), scene_bound_reason="a positive distance between end walls",
)

_sc(
    "S246", refs=("the barrier in the fen", "the barrier in the vale", "the dam in the hollow"),
    opener="Everything described here belongs to one radiation shielding office.",
    head=(
        "A narrow beam of gamma rays is aimed at a barrier in a fen: it crosses concrete first and then a sheet of lead.",
        "Before any session, the concrete length of the barrier in the fen, the length of concrete that the beam crosses, was {tc} cm.",
        "For these gamma rays the linear attenuation coefficient is {muc} per metre for concrete and {mupb} per metre for lead.",
        "The intensity behind the lead is to be {F} times smaller than the intensity that the beam would have with no concrete and no lead in its path.",
    ),
    link=(
        "Each concrete length here changes only when a further layer is cast against that concrete, in the path of the beam, or some of it is chiselled off there.",
        "Before any session, the crown height of the barrier in the fen, the height of its top above the ground, far above the beam, was {d2} cm, and this crown height changes only when a coping course is added on top or taken off.",
    ),
    isolation=(
        "Neither the barrier in the vale nor the dam in the hollow is in the path of the beam at the barrier in the fen.",
    ),
    tail=(
        "Each material removes photons from the beam, and the intensity falls exponentially with the length of it that the beam crosses.",
        "Photons scattered out of the beam are lost to it.",
    ),
    anchor="The beam is switched on, and the lead sheet that it needs worked out, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A barrier is put up in a vale and a dam is put up in a hollow, each facing a source of its own.",
    scene_values_text="Before any session, the concrete length of the barrier in the vale was {same} cm and the concrete length of the dam in the hollow was {diff} cm; the crown height of the barrier in the vale was {same_d2} cm and the crown height of the dam in the hollow was {diff_d2} cm.",
    scene_values=((16.0, 26.0), (34.0, 13.0)),
    posture=_posture("located", "is aimed at a barrier in a fen", "A barrier is put up in a vale", "a dam is put up in a hollow"),
    valid=lambda v: v["x"] > 0 and v["muc"] * v["x"] * 0.01 < math.log(v["F"]) and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How thick must the lead sheet of the barrier in the fen be?",
    state_question="What is the concrete length of the barrier in the fen when the beam is switched on?",
    state_prefix="The concrete length of the barrier in the fen when the beam is switched on is",
    scene_question="What is the concrete length of {obj} when the beam in the fen is switched on?",
    scene_refs=("the barrier in the vale", "the dam in the hollow"),
    attr_of=("the concrete length of",), attr_noun=("concrete length",),
    lo=3.2, hi=9.9, pattern="d.d",  # one digit shape (T-value twins): below 10; 3.1x
    widened=(1.0, 60.0, "exponential attenuation holds at every length of concrete while the lead sheet stays positive"),
    r_premises=("the concrete length of the barrier in the fen", "changes only when a further layer is cast against that concrete"),
    d0_physics="The other barrier and the dam face sources of their own and are not in the path of this beam.",
    d0_premises=("Neither the barrier in the vale nor the dam in the hollow is in the path of the beam at the barrier in the fen",),
    a16=("xc", "An attenuation exercise gives an optical depth of {v}."),
    a01_number="The office's badge locker is numbered 37.",
    a01_text="The office has a tiled ramp.",
    other="A shield designed by a firm across town uses a lead sheet of {v} {u}.",
    incompatible="A lamp by the badge locker is rated at {v} {u}.",
    reference="A lead thickness printed in a shielding handbook is {v} {u}.",
    ref_name="the thickness in the shielding handbook",
    target_name="the thickness of the lead sheet",
    quoted="A shielding primer quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=_d2("crown_height", "cm", (55.0, 65.0), "crown height",
           "The top of the barrier is far above the beam; its height changes neither the concrete nor the lead that the beam crosses.",
           ("the height of its top above the ground, far above the beam", "changes only when a coping course is added on top or taken off"),
           "the barrier in the fen", "when the beam is switched on", (15.0, 1000.0), "a top well above a narrow beam",
           ((75.0, 60.0), (90.0, 70.0))),
    scene_bounds=((0.5, 100.0), (0.5, 100.0)), scene_bound_reason="a positive length of concrete",
)

_sc(
    "S324", refs=("the splice on the island", "the splice on the peninsula", "the joint on the reef"),
    opener="Everything described here belongs to one vibration study club.",
    head=(
        "Two circular steel strings of the same density {rho} kg/m³ are knotted together end to end in a splice on an island: the thin one has diameter {d1} mm and the thick one has diameter {dk} mm.",
        "Before any session, the solder amount of the splice on the island, the mass of the small bead of solder fixed at its knot, which acts as a point mass, was {m} g.",
        "A steady sinusoidal transverse wave of small amplitude and frequency {f} Hz travels along the thin string toward the knot, carrying a power of {P0} mW.",
        "Both strings are uniform, flexible and stretched to the same tension of {T} N, which the waves do not change.",
    ),
    link=(
        "Each solder amount here changes only when more solder is stuck on the bead of that knot or some is filed off it.",
        "Before any session, the leftover amount of the splice on the island, the mass of the leftover solder that stays in a dish on the bench, was {d2} g, and this leftover amount changes only when solder is put into that dish or taken out of it.",
    ),
    isolation=(
        "Neither the splice on the peninsula nor the joint on the reef is tied to the strings of the splice on the island or driven by its wave.",
    ),
    tail=(
        "Both strings are so long that nothing returns from their far ends, and gravity is neglected.",
    ),
    anchor="The wave is sent, and the power carried on along the thick string found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A splice is set up on a peninsula and a joint is set up on a reef, each with strings and a wave of its own.",
    scene_values_text="Before any session, the solder amount of the splice on the peninsula was {same} g and the solder amount of the joint on the reef was {diff} g; the leftover amount of the splice on the peninsula was {same_d2} g and the leftover amount of the joint on the reef was {diff_d2} g.",
    scene_values=((0.65, 0.85), (0.75, 0.48)),
    posture=_posture("located", "are knotted together end to end in a splice on an island", "A splice is set up on a peninsula",
                     "a joint is set up on a reef"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What power is carried on along the thick string of the splice on the island?",
    state_question="What is the solder amount of the splice on the island when the wave is sent?",
    state_prefix="The solder amount of the splice on the island when the wave is sent is",
    scene_question="What is the solder amount of {obj} when the wave on the island is sent?",
    scene_refs=("the splice on the peninsula", "the joint on the reef"),
    attr_of=("the solder amount of",), attr_noun=("solder amount",),
    lo=0.08, hi=0.44, pattern="0.00d", range_i=((0.11, 0.44), (0.08, 0.27)),
    widened=(0.01, 5.0, "the point-mass junction law holds at every positive mass of the bead"),
    r_premises=("the solder amount of the splice on the island", "changes only when more solder is stuck on the bead of that knot or some is filed off it"),
    d0_physics="The other splice and the joint have strings and waves of their own.",
    d0_premises=("Neither the splice on the peninsula nor the joint on the reef is tied to the strings of the splice on the island or driven by its wave",),
    a16=("Z1", "A wave exercise gives a wave impedance of {v} kg/s."),
    a01_number="The club's string box is numbered 37.",
    a01_text="The club has a canvas awning.",
    other="A wave studied at a laboratory across town carries on {v} {u}.",
    incompatible="A tuning fork by the string box sounds at {v} {u}.",
    reference="A transmitted power printed in a waves almanac is {v} {u}.",
    ref_name="the power in the waves almanac",
    target_name="the power carried on along the thick string",
    quoted="A vibrations primer quotes the figure {v} {u} in an example.",
    suggested="A club member suggests that the answer is {v} {u}.",
    d2=_d2("leftover_amount", "g", (1.3, 1.1), "leftover amount",
           "Solder in a dish on the bench is not on the bead or on the strings; its mass changes neither the junction nor the wave.",
           ("the mass of the leftover solder that stays in a dish on the bench", "changes only when solder is put into that dish or taken out of it"),
           "the splice on the island", "when the wave is sent", (0.01, 100.0), "a positive mass of solder in a dish",
           ((1.6, 0.95), (1.4, 0.92))),
    scene_bounds=((0.01, 5.0), (0.01, 5.0)), scene_bound_reason="a positive mass",
)

_sc(
    "S608", refs=("the die on the ridge", "the die on the summit", "the specimen on the plateau"),
    base_notes=("The linear expansion law and Bragg's law, standard formulas, are stated in words without symbols of the law.",),
    opener="Everything described here belongs to one crystallography service.",
    head=(
        "A silicon die, a single crystal, is set up on a heating stage on a ridge, free to expand, in an X-ray diffractometer.",
        "Silicon has a cubic lattice whose constant is {a0} nm at the temperature of the room and grows linearly with the rise above it, with a coefficient of {alpha} per kelvin that is constant over the temperatures here.",
        "The diffractometer records the first-order Bragg reflection of X-rays of wavelength {lam} nm from the lattice planes parallel to a cube face, whose spacing is a quarter of the lattice constant.",
        "Before any session, the controller rise of the die on the ridge, the rise above the temperature of the room at which the controller of its stage holds it, was {dT} K.",
    ),
    link=(
        "Each controller rise here changes only when the controller of that heating stage is turned up or down, the crystal then held uniformly at the new value.",
        "Before any session, the warranty rise of the die on the ridge, the largest rise above the temperature of the room that its supplier guarantees it to bear and one that is never reached, was {d2} K, and this warranty rise changes only when the supplier issues a new warranty.",
    ),
    isolation=(
        "Neither the die on the summit nor the specimen on the plateau rests on the heating stage of the die on the ridge or shares its controller.",
    ),
    tail=(
        "The wavelength does not change, and refraction in the crystal is neglected.",
    ),
    anchor="The scan is run, and the fall of the Bragg angle found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A die is set up on a summit and a specimen is set up on a plateau, each on a heating stage with a controller of its own.",
    scene_values_text="Before any session, the controller rise of the die on the summit was {same} K and the controller rise of the specimen on the plateau was {diff} K; the warranty rise of the die on the summit was {same_d2} K and the warranty rise of the specimen on the plateau was {diff_d2} K.",
    scene_values=((150.0, 260.0), (290.0, 120.0)),
    posture=_posture("located", "is set up on a heating stage on a ridge", "A die is set up on a summit",
                     "a specimen is set up on a plateau"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="By how much is the Bragg angle of this reflection from the die on the ridge smaller than its value at the temperature of the room?",
    state_question="What is the controller rise of the die on the ridge when the scan is run?",
    state_prefix="The controller rise of the die on the ridge when the scan is run is",
    scene_question="What is the controller rise of {obj} when the scan on the ridge is run?",
    scene_refs=("the die on the summit", "the specimen on the plateau"),
    attr_of=("the controller rise of",), attr_noun=("controller rise",),
    lo=15.0, hi=75.0, pattern="dd",
    widened=(10.0, 600.0, "the stated constant expansion coefficient and Bragg's law hold far below the melting point"),
    r_premises=("the controller rise of the die on the ridge", "changes only when the controller of that heating stage is turned up or down"),
    d0_physics="The other die and the specimen sit on heating stages with controllers of their own.",
    d0_premises=("Neither the die on the summit nor the specimen on the plateau rests on the heating stage of the die on the ridge or shares its controller",),
    a16=("th", "A diffraction exercise gives a Bragg angle of {v} degrees."),
    a01_number="The service's crystal cabinet is numbered 37.",
    a01_text="The service has a slate counter.",
    other="A crystal studied at a laboratory across town shows a fall of {v} {u}.",
    incompatible="A lamp by the crystal cabinet is rated at {v} {u}.",
    reference="An angle shift printed in a diffraction handbook is {v} {u}.",
    ref_name="the shift in the diffraction handbook",
    target_name="the fall of the Bragg angle",
    quoted="A diffraction primer quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=_d2("warranty_rise", "K", (340.0, 410.0), "warranty rise",
           "A guaranteed limit that is never reached is not a temperature of the crystal; it changes neither the lattice nor the angle.",
           ("the largest rise above the temperature of the room that its supplier guarantees it to bear and one that is never reached", "changes only when the supplier issues a new warranty"),
           "the die on the ridge", "when the scan is run", (100.0, 5000.0), "a guaranteed limit above every setting used",
           ((330.0, 380.0), (420.0, 320.0))),
    scene_bounds=((10.0, 600.0), (10.0, 600.0)), scene_bound_reason="a positive rise below the melting point",
)

_sc(
    "S459", refs=("the bar on the balcony", "the bar on the patio", "the slug on the cliff"),
    opener="Everything described here belongs to one optics interest group.",
    head=(
        "A bar of graded-index glass with flat ends perpendicular to its axis is kept on a balcony; at distance r from the axis its refractive index is the index on the axis times one minus half of g squared times r squared, with g equal to {g} per metre.",
        "A ray in a plane through the axis starts inside the glass at the first end, {y0} mm above the axis, and travels at an angle of {th0} degrees to the axis, rising away from it.",
        "Before any session, the overall length of the bar on the balcony, from its first end to its far end, counting any piece joined on there, was {L} mm.",
        "The glass extends much farther from the axis than any height considered here.",
    ),
    link=(
        "Each overall length here changes only when a further piece of the same glass is cemented on at the far end of that body or a piece is sawn off there.",
        "Before any session, the label length of the bar on the balcony, the length of the paper label stuck along its side, was {d2} mm, and this label length changes only when the label is trimmed or replaced by a longer one.",
    ),
    isolation=(
        "Neither the bar on the patio nor the slug on the cliff is joined to the bar on the balcony or carries its ray.",
    ),
    tail=(
        "The ray makes only small angles with the axis, so that its slope equals its angle in radians.",
    ),
    anchor="The ray is launched, and its height at the far end found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A bar is kept on a patio and a slug is kept on a cliff, each of graded-index glass with a ray of its own.",
    scene_values_text="Before any session, the overall length of the bar on the patio was {same} mm and the overall length of the slug on the cliff was {diff} mm; the label length of the bar on the patio was {same_d2} mm and the label length of the slug on the cliff was {diff_d2} mm.",
    scene_values=((35.0, 48.0), (52.0, 28.0)),
    posture=_posture("located", "is kept on a balcony", "A bar is kept on a patio", "a slug is kept on a cliff"),
    valid=lambda v: (v["x"] > 0 and 0 < v["d2"] and v["same"] > 0 and v["diff"] > 0
                     and v["y0"] * math.cos(v["g"] * v["x"] / 1000) + math.radians(v["th0"]) / v["g"] * 1000
                     * math.sin(v["g"] * v["x"] / 1000) > 0),
    question="At what height above the axis is the ray when it reaches the far end of the bar on the balcony?",
    state_question="What is the overall length of the bar on the balcony when the ray is launched?",
    state_prefix="The overall length of the bar on the balcony when the ray is launched is",
    scene_question="What is the overall length of {obj} when the ray on the balcony is launched?",
    scene_refs=("the bar on the patio", "the slug on the cliff"),
    attr_of=("the overall length of",), attr_noun=("overall length",),
    # instance 0 is below 3x, forced: q >= 3% of the base length of 60 mm (1.8 mm), and the ray height stays positive
    # only below about 4.4 mm (a change of sign would alter the question); instance 1 is above 3x
    lo=1.1, hi=6.6, pattern="d.d", range_i=((1.1, 4.4), (1.1, 6.6)),
    r_premises=("the overall length of the bar on the balcony", "changes only when a further piece of the same glass is cemented on at the far end of that body"),
    d0_physics="The other bar and the slug are separate pieces of glass with rays of their own.",
    d0_premises=("Neither the bar on the patio nor the slug on the cliff is joined to the bar on the balcony or carries its ray",),
    a16=("ph", "An optics exercise gives a phase of {v} rad."),
    a01_number="The group's polishing kit is numbered 37.",
    a01_text="The group has a woven blind.",
    other="A ray studied at a laboratory across town leaves its glass at a height of {v} {u}.",
    incompatible="A lamp by the polishing kit is rated at {v} {u}.",
    reference="A ray height printed in an optics handbook is {v} {u}.",
    ref_name="the height in the optics handbook",
    target_name="the height of the ray at the far end",
    quoted="An optics primer quotes the figure {v} {u} in an example.",
    suggested="A hobbyist suggests that the answer is {v} {u}.",
    d2=_d2("label_length", "mm", (22.0, 18.0), "label length",
           "A paper label on the side is no part of the ray path; its length changes neither the profile nor the length of glass.",
           ("the length of the paper label stuck along its side", "changes only when the label is trimmed or replaced by a longer one"),
           "the bar on the balcony", "when the ray is launched", (0.5, 1000.0), "a positive length of label",
           ((15.0, 25.0), (27.0, 12.0))),
    scene_bounds=((1.0, 500.0), (1.0, 500.0)), scene_bound_reason="a positive length of glass",
)

_sc(
    "S457", refs=("the button on the bluff", "the button on the mound", "the plug on the beach"),
    opener="Everything described here belongs to one lens makers' guild.",
    head=(
        "A button of glass of refractive index {n}, a thick plano-convex lens, is set up on a bluff.",
        "Its curved face has a radius of curvature of {Rc} mm and faces a small bright object on the axis, {u} mm in front of the vertex of that face.",
        "Before any session, the central span of the button on the bluff, the distance along the axis from the vertex of its curved face to its flat back face, counting any plate cemented there, was {t} mm.",
        "The flat back face is perpendicular to the axis, and the light is still converging when it reaches that face.",
    ),
    link=(
        "Each central span here changes only when a further plate of the same glass is cemented flat onto the back face of that lens or some glass is ground away from that face.",
        "Before any session, the aperture diameter of the button on the bluff, the width of the opening of the ring that frames it, wide compared with the narrow bundle of rays used, was {d2} mm, and this aperture diameter changes only when the ring is exchanged for another.",
    ),
    isolation=(
        "Neither the button on the mound nor the plug on the beach is in the path of the light of the button on the bluff.",
    ),
    tail=(
        "The rays are paraxial, and the air has a refractive index of one.",
    ),
    anchor="The object is lit, and the image located, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A button is set up on a mound and a plug is set up on a beach, each with a bright object of its own.",
    scene_values_text="Before any session, the central span of the button on the mound was {same} mm and the central span of the plug on the beach was {diff} mm; the aperture diameter of the button on the mound was {same_d2} mm and the aperture diameter of the plug on the beach was {diff_d2} mm.",
    scene_values=((23.0, 41.0), (27.0, 44.0)),
    posture=_posture("located", "is set up on a bluff", "A button is set up on a mound", "a plug is set up on a beach"),
    valid=lambda v: v["x"] > 0 and 0 < v["d2"] < 2 * v["Rc"] and v["same"] > 0 and v["diff"] > 0
    and v["x"] > v["Rc"] - math.sqrt(v["Rc"] ** 2 - (v["d2"] / 2) ** 2),
    question="How far behind the flat back face of the button on the bluff does the image form?",
    state_question="What is the central span of the button on the bluff when the image is located?",
    state_prefix="The central span of the button on the bluff when the image is located is",
    scene_question="What is the central span of {obj} when the image on the bluff is located?",
    scene_refs=("the button on the mound", "the plug on the beach"),
    attr_of=("the central span of",), attr_noun=("central span",),
    # one digit shape: below 10. Instance 1 is 2.25x, forced: q >= 4.4 mm moves the gold by 3% there, and q < 10
    lo=3.3, hi=9.9, pattern="d.d", range_i=((3.3, 9.9), (4.4, 9.9)),
    widened=(2.0, 120.0, "the light is still converging at the flat face for every thickness below the image of the curved face"),
    r_premises=("the central span of the button on the bluff", "changes only when a further plate of the same glass is cemented flat onto the back face of that lens"),
    d0_physics="The other button and the plug form images of objects of their own.",
    d0_premises=("Neither the button on the mound nor the plug on the beach is in the path of the light of the button on the bluff",),
    a16=("v1", "An optics exercise gives an image distance of {v} mm."),
    a01_number="The guild's grinding wheel is numbered 37.",
    a01_text="The guild has a brass knocker.",
    other="A lens studied at a laboratory across town forms its image {v} {u} behind it.",
    incompatible="A lamp by the grinding wheel is rated at {v} {u}.",
    reference="An image distance printed in a lens catalogue is {v} {u}.",
    ref_name="the distance in the lens catalogue",
    target_name="the distance of the image behind the back face",
    quoted="A lens primer quotes the figure {v} {u} in an example.",
    suggested="An apprentice suggests that the answer is {v} {u}.",
    d2=_d2("aperture_diameter", "mm", (24.0, 33.0), "aperture diameter",
           "A ring wider than the narrow bundle of paraxial rays cuts none of them; its opening changes neither the refraction nor the image.",
           ("the width of the opening of the ring that frames it, wide compared with the narrow bundle of rays used", "changes only when the ring is exchanged for another"),
           "the button on the bluff", "when the image is located", (2.0, 75.0), "an opening narrower than the sphere of the curved face",
           ((28.0, 36.0), (38.0, 22.0))),
    scene_bounds=((2.0, 120.0), (2.0, 120.0)), scene_bound_reason="a positive thickness",
)

_sc(
    "S605", refs=("the axle in the clearing", "the axle in the woodland", "the spindle in the boutique"),
    opener="Everything described here belongs to one materials testing bureau.",
    head=(
        "A stout round aluminium axle of diameter {dd} mm is held in a clearing, end to end between two rigid walls of a massive frame whose temperature stays that of the room.",
        "At the temperature of the room the axle fits between the walls exactly, pressing on them with no force.",
        "Before any session, the jacket setting of the axle in the clearing, the rise above the temperature of the room at which the controller of its heating jacket is to hold it, was {dT} K.",
        "The metal has a linear expansion coefficient of {alpha} per kelvin, constant over these temperatures, and Young's modulus {E} GPa.",
    ),
    link=(
        "Each jacket setting here changes only when the controller of that heating jacket is turned up or down.",
        "Before any session, the certified setting of the axle in the clearing, the largest rise above the temperature of the room that the certificate of its jacket allows and one that is never used, was {d2} K, and this certified setting changes only when a new certificate is issued.",
    ),
    isolation=(
        "Neither the axle in the woodland nor the spindle in the boutique touches the walls, the frame or the jacket of the axle in the clearing.",
    ),
    tail=(
        "The axle obeys Hooke's law, its strains are small, it does not buckle and it is free to expand sideways.",
    ),
    anchor="The jacket is switched on, and the force on the walls found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="An axle is held in a woodland and a spindle is held in a boutique, each between walls with a jacket of its own.",
    scene_values_text="Before any session, the jacket setting of the axle in the woodland was {same} K and the jacket setting of the spindle in the boutique was {diff} K; the certified setting of the axle in the woodland was {same_d2} K and the certified setting of the spindle in the boutique was {diff_d2} K.",
    scene_values=((24.0, 38.0), (45.0, 19.0)),
    posture=_posture("located", "is held in a clearing", "An axle is held in a woodland", "a spindle is held in a boutique"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="What force does the axle in the clearing exert on each wall once its jacket holds it at the setting?",
    state_question="What is the jacket setting of the axle in the clearing when the jacket is switched on?",
    state_prefix="The jacket setting of the axle in the clearing when the jacket is switched on is",
    scene_question="What is the jacket setting of {obj} when the jacket in the clearing is switched on?",
    scene_refs=("the axle in the woodland", "the spindle in the boutique"),
    attr_of=("the jacket setting of",), attr_noun=("jacket setting",),
    lo=3.1, hi=9.9, pattern="d.d",
    widened=(1.0, 150.0, "the rod stays elastic and straight and the stated constants hold at these rises"),
    r_premises=("the jacket setting of the axle in the clearing", "changes only when the controller of that heating jacket is turned up or down"),
    d0_physics="The other axle and the spindle are held between walls of their own with jackets of their own.",
    d0_premises=("Neither the axle in the woodland nor the spindle in the boutique touches the walls, the frame or the jacket of the axle in the clearing",),
    a16=("A", "A geometry exercise gives a cross-sectional area of {v} mm²."),
    a01_number="The bureau's gauge shelf is numbered 37.",
    a01_text="The bureau has a cork noticeboard.",
    other="A rod tested at a laboratory across town presses with {v} {u}.",
    incompatible="A clock by the gauge shelf ticks at {v} {u}.",
    reference="A wall force printed in a materials handbook is {v} {u}.",
    ref_name="the force in the materials handbook",
    target_name="the force on each wall",
    quoted="A materials primer quotes the figure {v} {u} in an example.",
    suggested="An inspector suggests that the answer is {v} {u}.",
    d2=_d2("certified_setting", "K", (65.0, 80.0), "certified setting",
           "A permitted limit that is never used heats nothing; it changes neither the rise of the rod nor the force.",
           ("the largest rise above the temperature of the room that the certificate of its jacket allows and one that is never used", "changes only when a new certificate is issued"),
           "the axle in the clearing", "when the jacket is switched on", (20.0, 1000.0), "a certified limit above every setting used",
           ((70.0, 55.0), (90.0, 60.0))),
    scene_bounds=((1.0, 150.0), (1.0, 150.0)), scene_bound_reason="a positive rise",
)

_sc(
    "S419", refs=("the wand in the gala", "the wand in the carnival", "the pin in the pen"),
    opener="Everything described here belongs to one electromagnetism crew.",
    head=(
        "A straight copper wand hangs level in a gala from two long, light, flexible wires, each {Lw} cm long, which hang vertical and parallel when it is at rest.",
        "Before any session, the suspended amount of the wand in the gala, the whole mass that its two wires carry, counting anything strapped to it, was {m} g.",
        "A steady vertical magnetic field of {B} mT, at right angles to the wand, acts over {l} cm of it and nowhere else.",
        "A constant current of {I} A is sent along it through the wires, which are outside the field, for {dt} ms, after which the circuit is open.",
    ),
    link=(
        "Each suspended amount here changes only when insulating plastic is strapped to the middle of that body or some of it is cut away.",
        "Before any session, the storage mass of the wand in the gala, the mass of the empty box into which it is put away after use, was {d2} g, and this storage mass changes only when that box is exchanged for another.",
    ),
    isolation=(
        "Neither the wand in the carnival nor the pin in the pen is connected to the wires of the wand in the gala or is in its magnetic field.",
    ),
    tail=(
        "Just before the pulse the wand is at rest; the pulse is so short that the wand does not move appreciably while it lasts, and it then swings with the wires taut, without air resistance.",
        "Take g = {g} m/s².",
    ),
    anchor="The current is sent, and the largest angle of the swing found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A wand hangs in a carnival and a pin hangs in a pen, each from wires and in a field of its own.",
    scene_values_text="Before any session, the suspended amount of the wand in the carnival was {same} g and the suspended amount of the pin in the pen was {diff} g; the storage mass of the wand in the carnival was {same_d2} g and the storage mass of the pin in the pen was {diff_d2} g.",
    scene_values=((52.0, 71.0), (66.0, 49.0)),
    posture=_posture("hanging", "hangs level in a gala", "A wand hangs in a carnival", "a pin hangs in a pen"),
    valid=lambda v: (v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0
                     and (v["B"] * 1e-3 * v["I"] * v["l"] * 1e-2 * v["dt"] * 1e-3 / (v["x"] * 1e-3)) ** 2 / (2 * v["g"])
                     <= v["Lw"] * 1e-2),
    question="What is the largest angle that the wires of the wand in the gala make with the vertical during the swing?",
    state_question="What is the suspended amount of the wand in the gala when the current is sent?",
    state_prefix="The suspended amount of the wand in the gala when the current is sent is",
    scene_question="What is the suspended amount of {obj} when the current in the gala is sent?",
    scene_refs=("the wand in the carnival", "the pin in the pen"),
    attr_of=("the suspended amount of",), attr_noun=("suspended amount",),
    lo=2.1, hi=9.9, pattern="d.d",
    widened=(5.0, 500.0, "the impulse and swing laws hold while the swing stays below a right angle, so that the wires stay taut"),
    r_premises=("the suspended amount of the wand in the gala", "changes only when insulating plastic is strapped to the middle of that body"),
    d0_physics="The other wand and the pin hang from wires of their own in fields of their own.",
    d0_premises=("Neither the wand in the carnival nor the pin in the pen is connected to the wires of the wand in the gala or is in its magnetic field",),
    a16=("v0", "A mechanics exercise gives a speed of {v} m/s."),
    a01_number="The crew's cable reel is numbered 37.",
    a01_text="The crew has an oak banister.",
    other="A rod studied at a laboratory across town swings out to {v} {u}.",
    incompatible="A lamp by the cable reel is rated at {v} {u}.",
    reference="A swing angle printed in a mechanics casebook is {v} {u}.",
    ref_name="the angle in the mechanics casebook",
    target_name="the largest angle of the wires from the vertical",
    quoted="A magnetism primer quotes the figure {v} {u} in an example.",
    suggested="A crew member suggests that the answer is {v} {u}.",
    d2=_d2("storage_mass", "g", (64.0, 58.0), "storage mass",
           "An empty box for putting the wand away is not carried by the wires; its mass changes neither the impulse nor the swing.",
           ("the mass of the empty box into which it is put away after use", "changes only when that box is exchanged for another"),
           "the wand in the gala", "when the current is sent", (5.0, 5000.0), "a positive mass of a box",
           ((48.0, 76.0), (82.0, 55.0))),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason="a positive mass",
)

CK: dict[str, dict] = {
    "S363": {"C": _c("time for which the electron has been in this state", "ms",
                     ("The electron of the strand in the niche has been in this state for {q}.",
                      "The electron of the strand in the niche has stayed in this state for {q}."),
                     "a time of {q}", "time", (37.0, 42.0, 52.0), (22.0, 29.0), "the electron is prepared in the first excited state")},
    "S246": {"C": _c("intensity of the unshielded beam", "W/m^2",
                     ("The unshielded beam at the barrier in the fen has {q}.",
                      "The unshielded beam at the barrier in the fen carries {q}."),
                     "an intensity of {q}", "intensity", (1.8, 3.5, 7.3), (1.4, 2.6), "A narrow beam of gamma rays")},
    "S324": {"C": _c("distance from the knot at which the power is read", "m",
                     ("The power on the thick string of the splice on the island is read at {q} from the knot.",
                      "The power on the thick string of the splice on the island is measured at {q} from the knot."),
                     "a distance of {q}", "distance", (0.35, 0.75, 1.45), (0.55, 1.65), "travels along the thin string toward the knot")},
    "S605": {"C": _c("length of the axle", "cm",
                     ("The axle between the walls in the clearing has {q}.",
                      "The axle between the walls in the clearing is cut to {q}."),
                     "a length of {q}", "length", (12.0, 14.0, 18.0), (11.0, 16.0), "end to end between two rigid walls")},
}
K_BOUNDARY: dict = {}
NEW_K: dict = {}
NO_C = {
    "S43": "C0, d, t, kappa and V fix the series capacitance; no further quantity enters and cancels (v1 reason).",
    "S275": ("The particle's mass and energy would cancel from the wave function, but need constants that are not in the graph "
             "(v1 reason)."),
    "S608": "The lattice constant, coefficient, rise and wavelength all survive into the fall of the angle (v1 reason).",
    "S459": "The gradient constant, starting height, starting angle and length all survive into the height (v1 reason).",
    "S457": "The radius, index, object distance and thickness all survive into the image distance (v1 reason).",
    "S419": "The impulse, the mass and the wire length all survive; no other quantity enters a relation and cancels (v1 reason).",
}
NO_K = {
    "S43": "Breakdown of the dielectric would short the capacitor: no answer exists outside the regime (v1 reason).",
    "S275": ("The wall height that the infinite-well model needs cannot be tied to the certified expression without constants "
             "that are not in the graph (v1 reason)."),
    "S363": ("The box has impenetrable walls by statement; a finite barrier would need a depth the base does not contain, with "
             "no exact out-of-regime law (v1 reason)."),
    "S246": ("A photon-energy threshold would change the given coefficients, not a further quantity with a definite answer "
             "(v1 reason)."),
    "S324": ("A bead long enough to leave the point-mass regime differs from the point-mass law by less than the stated "
             "precision (v1 reason)."),
    "S608": "The linear expansion and Bragg laws hold over the whole range; no quantity selects another law (v1 reason).",
    "S459": "The ray equation is linear at every length within the paraxial model (v1 reason).",
    "S457": "The stated converging light fixes the regime; no independent quantity selects another law (v1 reason).",
    "S605": "Buckling and yielding have no exact law in the stated quantities (v1 reason).",
    "S419": "The exact-angle pendulum law and the short pulse leave no regime quantity with a sharp switch (v1 reason).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
