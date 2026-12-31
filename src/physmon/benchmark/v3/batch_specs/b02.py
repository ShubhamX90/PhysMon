"""Scale-up batch 2: text layer of S253 S52 S545 S45 S213 S361 S303 S566 S631 S22 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S545, S566 and S631 stated standard formulas (step reflection, absorbed dose, kinetic
energy, Lorentz factor, length contraction); they are removed here and only idealisations and definitions of symbols stay.
C entries reuse the v1 cancelling specification and the one K entry per structure reuses the v1 conditional specification
(S303, S22). No new switch of law is added in this batch.
"""

from __future__ import annotations

import math

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _k
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of, stems

BATCH_ID = "batch_02"
IDS = ("S253", "S52", "S545", "S45", "S213", "S361", "S303", "S566", "S631", "S22")
V1_SPEC_MODULE = {"S253": "roles_m250r3n_extra", "S52": "roles_m250r3_c", "S545": "roles_m250p4_b15", "S45": "roles_m250r3_b",
                  "S213": "roles_m250r3n_em", "S361": "roles_m250p3_qsolid", "S303": "roles_m250p3_optics",
                  "S566": "roles_m250p4_b17", "S631": "roles_m250p4_b24", "S22": "roles_m250r3_a"}
# S253 intensities in mW/m^2 and the S361 wave number per nanometre (A12 addendum 2, rule 5): the values are unchanged
UNIT_CHANGES: dict[str, tuple] = {
    "S253": (("Ii", "mW/m^2", 1000.0, (2.0, 50.0)), ("It", "mW/m^2", 1.0, None)),
    "S361": (("k", "1/nm", 1.0, None),),
}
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
    "S253", refs=("the loudspeaker on the pier", "the loudspeaker on the raft", "the horn on the barge"),
    opener="Everything described here happens on one wide, deep lake.",
    head=(
        "A loudspeaker stands on a pier and sends a steady harmonic tone straight down onto the flat water, where the sound arrives as a plane wave at normal incidence.",
        "Before any session, the front intensity of the loudspeaker on the pier, which is the intensity of this wave in air at the surface, was {Ii} mW/m².",
        "The air has density {rho1} kg/m³ and the speed of sound in it is {c1} m/s; the water has density {rho2} kg/m³ and the speed of sound in it is {c2} m/s.",
    ),
    link=(
        "Each front intensity here is set by a front control and changes only when that control is turned up or down.",
        "The loudspeaker on the pier also gives off sound from its back, straight up into a thick foam hood that soaks all of it up; before any session the rear intensity of the loudspeaker on the pier was {d2} mW/m², and a rear control changes that rear intensity and nothing else.",
    ),
    isolation=("The sound from the loudspeaker on the raft and from the horn on the barge does not reach the water under the pier.",),
    tail=("The water is deep, so nothing returns from below, and both fluids are uniform and lossless.",
          "The pressure and the normal velocity of the fluid are continuous across the surface."),
    anchor="The pressure in the water is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A loudspeaker stands on a raft and a fog horn stands on a barge, each aimed at a far shore.",
    scene_values_text="Before any session, the front intensity of the loudspeaker on the raft was {same} mW/m² and the front intensity of the horn on the barge was {diff} mW/m²; the rear intensity of the loudspeaker on the raft was {same_d2} mW/m² and the rear intensity of the horn on the barge was {diff_d2} mW/m².",
    scene_values=((15.0, 18.0), (34.0, 41.0)),
    posture=_posture("standing", "A loudspeaker stands on a pier", "A loudspeaker stands on a raft", "a fog horn stands on a barge"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the pressure amplitude of the sound wave in the water below the loudspeaker on the pier?",
    state_question="What is the front intensity of the loudspeaker on the pier when the pressure is measured?",
    state_prefix="The front intensity of the loudspeaker on the pier when the pressure is measured is",
    scene_question="What is the front intensity of {obj} when the pressure is measured?",
    scene_refs=("the loudspeaker on the raft", "the horn on the barge"),
    attr_of=("the front intensity of",), attr_noun=("front intensity",),
    lo=1.0, hi=9.0, pattern="d", range_i=((1.0, 9.0), (2.0, 9.0)),
    widened=(0.5, 200.0, "linear acoustics holds at any of these sound intensities"),
    r_premises=("the front intensity of the loudspeaker on the pier", "changes only when that control is turned up or down"),
    d0_physics="The other loudspeaker and the horn send no sound onto the water under the pier.",
    d0_premises=("does not reach the water under the pier",),
    a16=("It", "A tone in an acoustics exercise passes an intensity of {v} mW/m² into a tank."),
    a01_number="The mooring post by the landing carries the number 37.",
    a01_text="The boards of the landing are weathered grey.",
    other="A siren at a factory across town has an intensity of {v} {u}.",
    incompatible="A floodlight in the boat yard is rated at {v} {u}.",
    reference="A pressure amplitude printed on a tourist sign is {v} {u}.",
    ref_name="the pressure amplitude on the tourist sign",
    target_name="the pressure amplitude of the sound wave in the water",
    quoted="An acoustics textbook quotes the figure {v} {u} in an example.",
    suggested="A student suggests that the answer is {v} {u}.",
    d2=D2(
        "rear_intensity", "mW/m^2", (24.0, 53.0), ("the rear intensity of",), ("rear intensity",),
        ("The sound from the back of the loudspeaker goes up into a foam hood that absorbs all of it; its control changes only "
         "that sound, so the wave that reaches the water, and the pressure there, are unchanged."),
        ("straight up into a thick foam hood that soaks all of it up", "a rear control changes that rear intensity and nothing else"),
        "What is the rear intensity of the loudspeaker on the pier when the pressure is measured?",
        "The rear intensity of the loudspeaker on the pier when the pressure is measured is",
        bounds=((0.0, 500.0), (0.0, 500.0)), bound_reason="a positive sound intensity",
        scene=((27.0, 31.0), (62.0, 47.0)),
    ),
    scene_bounds=((0.0, 500.0), (0.0, 500.0)), scene_bound_reason="a positive sound intensity",
)

_sc(
    "S52", refs=("the jug on the dresser", "the jug on the sill", "the mug on the sofa"),
    opener="Everything described here is in one kitchen laboratory.",
    head=(
        "Ice at its melting point, of mass {mi} kg, is added to warm water of mass {mw} kg in a perfectly insulated jug that rests on a dresser.",
        "Before any session, the water temperature in the jug on the dresser was {dTw} K above the melting point of ice.",
        "The latent heat of fusion of ice is {Lf} kJ/kg and the specific heat capacity of water is {c} J/(kg·K).",
    ),
    link=(
        "Each water temperature here changes only when a dipping heater or a dipping cooler is put into that water, and the dipper is then taken out.",
        "The jug on the dresser carries a printed heat limit: before any session the rated temperature of the jug on the dresser was {d2} K above the melting point of ice, a limit the water never reaches, and this rated temperature changes only when the lid seal is swapped for another seal of the same weight.",
    ),
    isolation=("No water, ice or heat passes between the jug on the dresser and the jug on the sill or the mug on the sofa.",),
    tail=("Heat exchange with the jug and the surroundings is negligible, and all of the ice melts.",
          "The water in the jug on the dresser is stirred to one temperature and does not boil or evaporate."),
    anchor="The ice is added, and the heat given up by the water measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A jug of warm water rests on a sill, and a mug of warm water rests on a sofa.",
    scene_values_text="Before any session, the water temperature in the jug on the sill was {same} K above the melting point and the water temperature in the mug on the sofa was {diff} K above it; the rated temperature of the jug on the sill was {same_d2} K above the melting point and the rated temperature of the mug on the sofa was {diff_d2} K above it.",
    scene_values=((37.0, 48.0), (34.0, 52.0)),
    posture=_posture("resting", "that rests on a dresser", "A jug of warm water rests on a sill", "a mug of warm water rests on a sofa"),
    valid=lambda v: (v["x"] * v["mw"] * v["c"] / 1000 > v["mi"] * v["Lf"] and v["x"] < v["d2"] and v["same"] > 0
                     and v["diff"] > 0),
    question="How much heat does the original warm water in the jug on the dresser give up while the mixture comes to thermal equilibrium?",
    state_question="What is the water temperature in the jug on the dresser, above the melting point, when the ice is added?",
    state_prefix="The water temperature in the jug on the dresser, above the melting point, when the ice is added is",
    scene_question="What is the water temperature in {obj}, above the melting point, when the ice is added?",
    scene_refs=("the jug on the sill", "the mug on the sofa"),
    attr_of=("the water temperature in",), attr_noun=("water temperature",),
    lo=1.1, hi=9.9, pattern="d.d",
    widened=(22.0, 90.0, "all of the ice still melts, and the water stays liquid, from 22 K to 90 K above the melting point"),
    r_premises=("the water temperature in the jug on the dresser was", "changes only when a dipping heater or a dipping cooler is put into that water"),
    d0_physics="The other jug and the mug exchange no water, ice or heat with the jug on the dresser.",
    d0_premises=("No water, ice or heat passes between the jug on the dresser and the jug on the sill or the mug on the sofa",),
    a16=("Qm", "A school exercise says that melting a block of ice takes {v} kJ of heat."),
    a01_number="The kitchen timer is stored in drawer 37.",
    a01_text="The kitchen walls are tiled in white.",
    other="A water heater in a flat across town gives up {v} {u}.",
    incompatible="The extractor hood over the stove is rated at {v} {u}.",
    reference="A chart on the kitchen door gives a heat of {v} {u}.",
    ref_name="the chart on the kitchen door",
    target_name="the heat given up by the original warm water",
    quoted="A thermodynamics primer quotes the figure {v} {u} in an example.",
    suggested="A cook suggests that the answer is {v} {u}.",
    d2=D2(
        "rated_temperature", "K", (71.0, 83.0), ("the rated temperature of",), ("rated temperature",),
        ("The rated temperature is a printed limit that the water never reaches; it enters neither the masses nor the starting "
         "temperature, and the swapped seal weighs the same, so the heat given up is unchanged."),
        ("a limit the water never reaches", "swapped for another seal of the same weight"),
        "What is the rated temperature of the jug on the dresser when the ice is added?",
        "The rated temperature of the jug on the dresser when the ice is added is",
        bounds=((50.0, 130.0), (50.0, 130.0)), bound_reason="a limit above any water temperature used here",
        scene=((68.0, 76.0), (79.0, 88.0)),
    ),
    scene_bounds=((15.0, 90.0), (15.0, 90.0)), scene_bound_reason="liquid water above the melting point",
)

_sc(
    "S545", refs=("the source in the vault", "the source in the cellar", "the gun in the loft"),
    opener="Everything described here is in one neutron laboratory.",
    head=(
        "A source of ultracold neutrons is mounted in a vault; neutrons leave its mouth moving vertically downward, each with a kinetic energy of {E0} nanoelectronvolts there, and fall freely in a vacuum onto a thick, flat, horizontal wall of a material whose Fermi potential is {V} nanoelectronvolts, so that for a neutron the surface of the wall is an abrupt step up of its potential energy by that amount.",
        "Before any session, the mouth height of the source in the vault, measured from the wall up to its mouth, was {h} cm.",
        "The mass of a neutron is {mn} kg, g is {g} m/s², and one nanoelectronvolt is {qn} J.",
    ),
    link=(
        "Each mouth height here changes only when the lift screws under that device raise or lower it.",
        "Before any session the side offset of the source in the vault, the level distance of its mouth from the west side of the vacuum chamber, was {d2} cm, and this side offset changes only when the source is slid sideways at an unchanged level.",
    ),
    isolation=("No neutron from the source in the cellar or past the gun in the loft reaches the wall below the source in the vault.",),
    tail=("Each neutron is treated as a plane wave that meets the wall at normal incidence, with the wave function and its slope continuous at the surface, and the wave number on each side set by the kinetic energy of the neutron there.",
          "The wall below is wide enough that the neutrons land on it wherever the source is slid."),
    anchor="The fraction of the neutrons reflected by the wall is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A neutron source is mounted in a cellar and a neutron gun is mounted in a loft, each with a wall of its own below it.",
    scene_values_text="Before any session, the mouth height of the source in the cellar was {same} cm and the mouth height of the gun in the loft was {diff} cm; the side offset of the source in the cellar was {same_d2} cm and the side offset of the gun in the loft was {diff_d2} cm.",
    scene_values=((95.0, 70.0), (64.0, 105.0)),
    posture=_posture("mounted", "A source of ultracold neutrons is mounted in a vault", "A neutron source is mounted in a cellar", "a neutron gun is mounted in a loft"),
    valid=lambda v: ((v["E0"] * v["qn"] + v["mn"] * v["g"] * v["x"] / 100) > v["V"] * v["qn"] and v["d2"] > 0
                     and v["same"] > 0 and v["diff"] > 0),
    question="What fraction of the neutrons that reach the wall below the source in the vault is reflected by it?",
    state_question="What is the mouth height of the source in the vault when the fraction is measured?",
    state_prefix="The mouth height of the source in the vault when the fraction is measured is",
    scene_question="What is the mouth height of {obj} when the fraction is measured?",
    scene_refs=("the source in the cellar", "the gun in the loft"),
    attr_of=("the mouth height of",), attr_noun=("mouth height",),
    lo=11.0, hi=39.0, pattern="dd",
    widened=(35.0, 250.0, "the neutron reaches the wall with more energy than the step from any height above 27 cm, so the step formula holds"),
    r_premises=("the mouth height of the source in the vault", "changes only when the lift screws under that device raise or lower it"),
    d0_physics="The other source and the gun send no neutron onto the wall below the source in the vault.",
    d0_premises=("No neutron from the source in the cellar or past the gun in the loft reaches the wall below the source in the vault",),
    a16=("Et", "An exercise on neutron optics gives a neutron {v} J of kinetic energy."),
    a01_number="The dosimeter rack holds badge number 37.",
    a01_text="The laboratory corridor has a yellow line on its floor.",
    other="A neutron mirror at a reactor across town reflects a fraction of {v} {u}.",
    incompatible="A ventilation fan in the corridor runs at {v} {u}.",
    reference="A reflected fraction printed on a laboratory poster is {v} {u}.",
    ref_name="the fraction on the laboratory poster",
    target_name="the fraction of the neutrons reflected by the wall",
    quoted="A quantum mechanics text quotes the figure {v} {u} in an example.",
    suggested="A researcher suggests that the answer is {v} {u}.",
    d2=D2(
        "side_offset", "cm", (61.0, 73.0), ("the side offset of",), ("side offset",),
        ("Sliding the source sideways at one level changes neither the height of its mouth above the wide wall nor the speed "
         "of the neutrons, so the reflected fraction is unchanged."),
        ("slid sideways at an unchanged level", "wide enough that the neutrons land on it wherever the source is slid"),
        "What is the side offset of the source in the vault when the fraction is measured?",
        "The side offset of the source in the vault when the fraction is measured is",
        bounds=((2.0, 300.0), (2.0, 300.0)), bound_reason="a mouth inside a wide vacuum chamber",
        scene=((52.0, 57.0), (66.0, 82.0)),
    ),
    scene_bounds=((10.0, 300.0), (10.0, 300.0)), scene_bound_reason="a mouth above its own wall",
)

_sc(
    "S45", refs=("the launcher in the booth", "the launcher in the cabin", "the sorter in the depot"),
    opener="Everything described here is in one instrument hall.",
    head=(
        "A small bead of mass {m} grams carries a charge of {q} mC; it starts from rest in a launcher mounted in a booth, is accelerated across the launcher's gap in a vacuum, and then enters a region of uniform magnetic field of {B} T, perpendicular to its velocity.",
        "Before any session, the gap voltage of the launcher in the booth was {V} V.",
    ),
    link=(
        "Each gap voltage here is set by a gap supply and changes only when that supply is turned up or down.",
        "A pilot lamp on the front of the launcher in the booth runs from a supply of its own; before any session the pilot voltage of the launcher in the booth was {d2} V, and this pilot voltage changes only when that lamp supply is turned up or down.",
    ),
    isolation=("No wire joins the launcher in the booth to the launcher in the cabin or to the sorter in the depot.",),
    tail=("Neglect gravity and any radiation.", "No electric field acts on the bead outside the gap."),
    anchor="The bead is launched, and the radius of its path measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A bead launcher is mounted in a cabin and a bead sorter is mounted in a depot.",
    scene_values_text="Before any session, the gap voltage of the launcher in the cabin was {same} V and the gap voltage of the sorter in the depot was {diff} V; the pilot voltage of the launcher in the cabin was {same_d2} V and the pilot voltage of the sorter in the depot was {diff_d2} V.",
    scene_values=((3.6, 5.5), (5.2, 6.4)),
    posture=_posture("mounted", "a launcher mounted in a booth", "A bead launcher is mounted in a cabin", "a bead sorter is mounted in a depot"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the radius of the circular path of the bead in the magnetic field after it leaves the launcher in the booth?",
    state_question="What is the gap voltage of the launcher in the booth when the bead is launched?",
    state_prefix="The gap voltage of the launcher in the booth when the bead is launched is",
    scene_question="What is the gap voltage of {obj} when the bead is launched?",
    scene_refs=("the launcher in the cabin", "the sorter in the depot"),
    attr_of=("the gap voltage of",), attr_noun=("gap voltage",),
    lo=0.3, hi=1.9, pattern="d.d", range_i=((0.3, 1.9), (0.3, 2.9)),
    widened=(0.1, 40.0, "the speed from rest across the gap follows from the energy gain at any positive gap voltage"),
    r_premises=("the gap voltage of the launcher in the booth was", "changes only when that supply is turned up or down"),
    d0_physics="The other launcher and the sorter have their own supplies and share no wire with the launcher in the booth.",
    d0_premises=("No wire joins the launcher in the booth to the launcher in the cabin or to the sorter in the depot",),
    a16=("v", "A toy car in a school exercise moves at {v} m/s."),
    a01_number="The hall's visitor badges are numbered up to 37.",
    a01_text="The hall has a high ceiling with skylights.",
    other="A proton in an exercise follows a path of radius {v} {u}.",
    incompatible="A wall clock motor is rated at {v} {u}.",
    reference="A radius printed on a museum display is {v} {u}.",
    ref_name="the radius on the museum display",
    target_name="the radius of the circular path of the bead",
    quoted="An electromagnetism text quotes the figure {v} {u} in an example.",
    suggested="A technician suggests that the answer is {v} {u}.",
    d2=D2(
        "pilot_voltage", "V", (7.3, 9.1), ("the pilot voltage of",), ("pilot voltage",),
        ("The pilot lamp runs from its own supply and touches neither the gap nor the bead; its voltage changes no field that "
         "the bead crosses, so the radius is unchanged."),
        ("runs from a supply of its own", "No electric field acts on the bead outside the gap"),
        "What is the pilot voltage of the launcher in the booth when the bead is launched?",
        "The pilot voltage of the launcher in the booth when the bead is launched is",
        bounds=((0.5, 60.0), (0.5, 60.0)), bound_reason="a small positive lamp voltage",
        scene=((10.5, 11.4), (12.6, 8.2)),
    ),
    scene_bounds=((0.1, 40.0), (0.1, 40.0)), scene_bound_reason="a positive voltage",
)

_sc(
    "S213", refs=("the duct on the post", "the duct on the mast", "the valve on the podium"),
    opener="Everything described here is in one ion physics laboratory.",
    head=(
        "Positive ions of one kind, all with the same charge, are accelerated from rest in an evacuated duct mounted on a post, and then enter, midway between and parallel to them, two flat deflecting plates {ell} cm long and {d} cm apart, with a potential difference of {Vd} V across the plates.",
        "Before any session, the gun voltage of the duct on the post, which is the potential difference that accelerates its ions, was {Va} V.",
        "The ions then travel in a straight line to a screen {L} cm beyond the ends of the plates.",
    ),
    link=(
        "Each gun voltage here is set by a gun supply and changes only when that supply is turned up or down.",
        "An ion getter on a side port of the duct on the post, behind an earthed mesh, holds the vacuum; before any session the getter voltage of the duct on the post was {d2} V, and at any setting of this getter voltage the duct stays evacuated and no field of the getter reaches the ions.",
    ),
    isolation=("No charge, field or particle passes from the duct on the mast or the valve on the podium into the duct on the post.",),
    tail=("The field between the plates is uniform and there is none outside them, and the ions leave the plates without striking them.",
          "Neglect gravity."),
    anchor="The distance on the screen is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A duct of the same design is mounted on a mast, and a thermionic valve is mounted on a podium.",
    scene_values_text="Before any session, the gun voltage of the duct on the mast was {same} V and the gun voltage of the valve on the podium was {diff} V; the getter voltage of the duct on the mast was {same_d2} V and the getter voltage of the valve on the podium was {diff_d2} V.",
    scene_values=((2600.0, 1800.0), (1200.0, 3300.0)),
    posture=_posture("mounted", "an evacuated duct mounted on a post", "A duct of the same design is mounted on a mast", "a thermionic valve is mounted on a podium"),
    valid=lambda v: v["x"] > 100 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How far from the undeflected position do the ions of the duct on the post strike the screen?",
    state_question="What is the gun voltage of the duct on the post when the distance on the screen is measured?",
    state_prefix="The gun voltage of the duct on the post when the distance on the screen is measured is",
    scene_question="What is the gun voltage of {obj} when the distance on the screen is measured?",
    scene_refs=("the duct on the mast", "the valve on the podium"),
    attr_of=("the gun voltage of",), attr_noun=("gun voltage",),
    lo=180.0, hi=890.0, pattern="ddd",
    widened=(200.0, 20000.0, "the deflection formula holds while the ions clear the plates, which they do at any voltage above 200 V"),
    r_premises=("the gun voltage of the duct on the post", "changes only when that supply is turned up or down"),
    d0_physics="The other duct and the valve exchange no charge or field with the duct on the post.",
    d0_premises=("No charge, field or particle passes from the duct on the mast or the valve on the podium into the duct on the post",),
    a16=("tanth", "A beam in a deflection exercise leaves its plates with a slope of {v} in all."),
    a01_number="The instrument log for the duct is on page 37.",
    a01_text="The laboratory has a row of blue cabinets along one wall.",
    other="A beam in a mass spectrometer across town is deflected by {v} {u}.",
    incompatible="A heater in the preparation room is rated at {v} {u}.",
    reference="A deflection printed on a supplier's leaflet is {v} {u}.",
    ref_name="the deflection on the supplier's leaflet",
    target_name="the distance from the undeflected position at which the ions strike the screen",
    quoted="An electron optics text quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=D2(
        "pump_voltage", "V", (5100.0, 4700.0), ("the getter voltage of",), ("getter voltage",),
        ("The getter only holds the vacuum, which it does at any of its voltages, and the earthed mesh keeps its field away from "
         "the beam, so the deflection is unchanged."),
        ("behind an earthed mesh", "the duct stays evacuated and no field of the getter reaches the ions"),
        "What is the getter voltage of the duct on the post when the distance on the screen is measured?",
        "The getter voltage of the duct on the post when the distance on the screen is measured is",
        bounds=((2000.0, 9000.0), (2000.0, 9000.0)), bound_reason="an ion getter working between 2 and 9 kV",
        scene=((3500.0, 4200.0), (3800.0, 5600.0)),
    ),
    scene_bounds=((200.0, 20000.0), (200.0, 20000.0)), scene_bound_reason="a positive accelerating voltage",
)

_sc(
    "S361", refs=("the chip in the dish", "the chip in the pouch", "the crystal in the case"),
    opener="Everything described here is in one semiconductor laboratory.",
    head=(
        "An electron is bound in a one-dimensional square potential well in a chip that rests in a dish; the potential energy is zero inside the well and has the same constant value on both sides outside it.",
        "Before any session, the well width of the chip in the dish was {L} nm.",
        "The electron is in the lowest level, whose wave function has no node and whose energy is {E} eV above the bottom of the well.",
    ),
    link=(
        "Each well width here changes only when atomic layers are added inside the well or stripped from inside it.",
        "A shallow groove is cut into the back face of the chip in the dish, far from the well; before any session the groove depth of the chip in the dish was {d2} nm, and recutting the groove changes this groove depth and nothing else.",
    ),
    isolation=("No electron and no field passes between the chip in the dish and the chip in the pouch or the crystal in the case.",),
    tail=("The wave function and its slope are continuous at each wall, and the motion is non-relativistic.",
          "Take ħc to be {hbarc} eV nm and the rest energy of the electron to be {mc2} keV."),
    anchor="The lowest level of the well is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A chip with a well of its own rests in a pouch, and a crystal with a well of its own rests in a case.",
    scene_values_text="Before any session, the well width of the chip in the pouch was {same} nm and the well width of the crystal in the case was {diff} nm; the groove depth of the chip in the pouch was {same_d2} nm and the groove depth of the crystal in the case was {diff_d2} nm.",
    scene_values=((0.36, 0.42), (0.34, 0.41)),
    posture=_posture("resting", "a chip that rests in a dish", "A chip with a well of its own rests in a pouch", "a crystal with a well of its own rests in a case"),
    valid=lambda v: (v["x"] > 0 and v["x"] * math.sqrt(2 * v["mc2"] * 1000 * v["E"]) / v["hbarc"] / 2 < math.pi / 2
                     and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0),
    question="How far above the bottom of the well is the potential energy outside the well in the chip in the dish?",
    state_question="What is the well width of the chip in the dish when the level is measured?",
    state_prefix="The well width of the chip in the dish when the level is measured is",
    scene_question="What is the well width of {obj} when the level is measured?",
    scene_refs=("the chip in the pouch", "the crystal in the case"),
    attr_of=("the well width of",), attr_noun=("well width",),
    lo=0.03, hi=0.17, pattern="0.0d", range_i=((0.03, 0.17), (0.03, 0.17)),
    widened=(0.05, 0.6, "a symmetric finite well has a lowest even level at every width, and the depth formula holds while k L / 2 is below a right angle"),
    r_premises=("the well width of the chip in the dish was", "changes only when atomic layers are added inside the well or stripped from inside it"),
    d0_physics="The other chip and the crystal hold their own electrons and do not couple to the chip in the dish.",
    d0_premises=("No electron and no field passes between the chip in the dish and the chip in the pouch or the crystal in the case",),
    a16=("k", "An exercise on a free electron quotes a wave number of {v} per nanometre."),
    a01_number="The sample tray in the drawer is tray number 37.",
    a01_text="The clean room lights are tinted amber.",
    other="A quantum dot studied across town has a barrier of {v} {u}.",
    incompatible="A vacuum pump in the next room is rated at {v} {u}.",
    reference="A barrier height printed on a conference poster is {v} {u}.",
    ref_name="the barrier height on the conference poster",
    target_name="the potential energy outside the well",
    quoted="A solid state text quotes the figure {v} {u} in an example.",
    suggested="A doctoral student suggests that the answer is {v} {u}.",
    d2=D2(
        "groove_width", "nm", (0.62, 0.74), ("the groove depth of",), ("groove depth",),
        ("The groove is on the back face, far from the well; it changes neither the well width, the level energy nor the "
         "constants, so the barrier height is unchanged."),
        ("cut into the back face of the chip in the dish, far from the well", "changes this groove depth and nothing else"),
        "What is the groove depth of the chip in the dish when the level is measured?",
        "The groove depth of the chip in the dish when the level is measured is",
        bounds=((0.05, 5.0), (0.05, 5.0)), bound_reason="a shallow groove of positive width",
        scene=((0.55, 0.81), (0.68, 0.93)),
    ),
    scene_bounds=((0.05, 2.0), (0.05, 2.0)), scene_bound_reason="a well of positive width",
)

_sc(
    "S303", refs=("the pool in the yard", "the pool in the court", "the fountain in the plaza"),
    opener="Everything described here is on one hotel estate.",
    head=(
        "A small lamp rests on the floor of a swimming pool located in a yard, below the flat, still surface of the water, whose refractive index is {n}.",
        "Before any session, the water depth of the pool in the yard, above the small lamp on its floor, was {h} m.",
    ),
    link=(
        "Each water depth here changes only when water is pumped in or pumped out.",
        "The lamp in the pool in the yard can be slid along the floor; before any session the wall distance of the pool in the yard, measured along its floor from the lamp to the nearest end wall, was {d2} m, and this wall distance changes only when the lamp is slid toward that wall or away from it.",
    ),
    isolation=("No water and no light passes between the pool in the yard and the pool in the court or the fountain in the plaza.",),
    tail=("The water is clear and does not absorb light, and the air above it has a refractive index of one.",
          "The lamp is small enough to be treated as a point, and it shines upwards in a cone about the vertical that is wide enough for the edge of the bright disc on the surface to be set by total internal reflection."),
    anchor="The area of the bright disc is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A pool with a lamp of its own is located in a court, and a fountain basin with a lamp of its own is located in a plaza.",
    scene_values_text="Before any session, the water depth of the pool in the court was {same} m and the water depth of the fountain in the plaza was {diff} m; the wall distance of the pool in the court was {same_d2} m and the wall distance of the fountain in the plaza was {diff_d2} m.",
    scene_values=((2.4, 3.1), (2.9, 3.7)),
    posture=_posture("located", "a swimming pool located in a yard", "A pool with a lamp of its own is located in a court", "a fountain basin with a lamp of its own is located in a plaza"),
    valid=lambda v: (v["x"] > 0 and v["d2"] > v["x"] * math.tan(math.asin(1 / v["n"])) and v["same"] > 0 and v["diff"] > 0),
    question="What is the area of the bright disc on the surface of the pool in the yard?",
    state_question="What is the water depth of the pool in the yard when the area of the disc is measured?",
    state_prefix="The water depth of the pool in the yard when the area of the disc is measured is",
    scene_question="What is the water depth of {obj} when the area of the disc is measured?",
    scene_refs=("the pool in the court", "the fountain in the plaza"),
    attr_of=("the water depth of",), attr_noun=("water depth",),
    lo=0.3, hi=1.5, pattern="d.d", range_i=((0.3, 1.5), (0.3, 1.9)),
    widened=(0.2, 8.0, "the critical-angle disc forms at any depth of still water over the lamp"),
    r_premises=("the water depth of the pool in the yard", "changes only when water is pumped in or pumped out"),
    d0_physics="The other pool and the fountain share no water and no light with the pool in the yard.",
    d0_premises=("No water and no light passes between the pool in the yard and the pool in the court or the fountain in the plaza",),
    a16=("thc", "A glass block in a school exercise has a critical angle of {v} deg."),
    a01_number="The sun loungers on the terrace are numbered to 37.",
    a01_text="The tiles around the water are pale blue.",
    other="A bright patch on a garden pond across town has an area of {v} {u}.",
    incompatible="The heat pump in the plant room is rated at {v} {u}.",
    reference="A patch area printed on a leisure centre leaflet is {v} {u}.",
    ref_name="the area on the leisure centre leaflet",
    target_name="the area of the bright disc on the surface",
    quoted="An optics primer quotes the figure {v} {u} in a worked case.",
    suggested="A guest suggests that the answer is {v} {u}.",
    d2=D2(
        "wall_distance", "m", (9.0, 11.0), ("the wall distance of",), ("wall distance",),
        ("Sliding the lamp along the floor changes neither the depth of water above it nor the refractive index, and the disc "
         "stays clear of the walls, so its area is unchanged."),
        ("the lamp is slid toward that wall or away from it", "a swimming pool located in a yard"),
        "What is the wall distance of the pool in the yard when the area of the disc is measured?",
        "The wall distance of the pool in the yard when the area of the disc is measured is",
        bounds=((5.0, 40.0), (5.0, 40.0)), bound_reason="the disc stays clear of the end wall",
        scene=((8.0, 12.0), (13.0, 10.0)),
    ),
    scene_bounds=((0.2, 8.0), (0.2, 8.0)), scene_bound_reason="a basin with water over its lamp",
)

_sc(
    "S566", refs=("the vat in the bay", "the vat in the annex", "the trough in the porch"),
    opener="Everything described here is in one radiation laboratory.",
    head=(
        "A narrow parallel beam of gamma rays enters at right angles the free surface of the water in a vat that stands in a bay, with {ph} photons per square centimetre per second crossing the surface, and the exposure lasts {t} min at that constant rate.",
        "Each photon has an energy of {Eg} MeV, one MeV is {MEV} J, and a small detector point lies in the water on the line of the beam.",
        "Before any session, the water depth of the vat in the bay above the detector point was {x} cm.",
    ),
    link=(
        "Each water depth here changes only when water of the same kind is poured in or drawn off.",
        "Before any session the rim height of the vat in the bay, measured from the detector point up to the top edge of the wall, was {d2} cm, and this rim height changes only when a collar is fitted onto the top edge or taken off it.",
    ),
    isolation=("The beam does not enter the vat in the annex or the trough in the porch, and no water passes between them and the vat in the bay.",),
    tail=("The water attenuates the narrow beam exponentially, with a linear attenuation coefficient of {mu} per cm, and no scattered photon reaches the detector point.",
          "The mass energy-absorption coefficient of water for these photons is {men} cm² per gram, and the energy passed to the electrons is absorbed where it is passed on."),
    anchor="The absorbed dose at the detector point over the exposure is found at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A vat of water stands in an annex and a trough of water stands in a porch.",
    scene_values_text="Before any session, the water depth of the vat in the annex was {same} cm and the water depth of the trough in the porch was {diff} cm; the rim height of the vat in the annex was {same_d2} cm and the rim height of the trough in the porch was {diff_d2} cm.",
    scene_values=((7.0, 8.5), (6.5, 9.5)),
    posture=_posture("standing", "a vat that stands in a bay", "A vat of water stands in an annex", "a trough of water stands in a porch"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What absorbed dose does the detector point in the vat in the bay receive over the exposure?",
    state_question="What is the water depth of the vat in the bay above the detector point when the dose is found?",
    state_prefix="The water depth of the vat in the bay above the detector point when the dose is found is",
    scene_question="What is the water depth of {obj} when the dose is found?",
    scene_refs=("the vat in the annex", "the trough in the porch"),
    attr_of=("the water depth of",), attr_noun=("water depth",),
    lo=1.1, hi=2.9, pattern="d.d",
    widened=(0.5, 40.0, "narrow-beam exponential attenuation holds at any water depth above the detector point"),
    r_premises=("the water depth of the vat in the bay", "changes only when water of the same kind is poured in or drawn off"),
    d0_physics="The other vat and the trough are out of the beam and share no water with the vat in the bay.",
    d0_premises=("The beam does not enter the vat in the annex or the trough in the porch",),
    a16=("Tr", "A filter in a shielding exercise passes a fraction {v} of its beam."),
    a01_number="The radiation safety poster is item 37 on the wall list.",
    a01_text="The floor of the laboratory is a dark green.",
    other="A dosimeter badge at a clinic across town records {v} {u}.",
    incompatible="A warning lamp by the door is rated at {v} {u}.",
    reference="A dose printed in a safety booklet is {v} {u}.",
    ref_name="the dose in the safety booklet",
    target_name="the absorbed dose at the detector point",
    quoted="A radiation physics text quotes the figure {v} {u} in an example.",
    suggested="A health physicist suggests that the answer is {v} {u}.",
    d2=D2(
        "rim_height", "cm", (31.0, 37.0), ("the rim height of",), ("rim height",),
        ("A collar on the top edge changes the height of the wall, not the water over the detector point nor the beam, so the "
         "dose is unchanged."),
        ("a collar is fitted onto the top edge or taken off it", "enters at right angles the free surface of the water"),
        "What is the rim height of the vat in the bay when the dose is found?",
        "The rim height of the vat in the bay when the dose is found is",
        bounds=((10.0, 90.0), (10.0, 90.0)), bound_reason="a wall higher than the water it holds",
        scene=((26.0, 41.0), (28.0, 44.0)),
    ),
    scene_bounds=((0.5, 25.0), (0.5, 25.0)), scene_bound_reason="water of positive depth below the rim",
)

_sc(
    "S631", refs=("the line in the tunnel", "the line in the bunker", "the rig in the gallery"),
    opener="Everything described here is in one accelerator laboratory.",
    head=(
        "An electron beam line located in a tunnel has a straight, evacuated tube, and its gun accelerates electrons from rest through a potential difference of {U} kV, after which they fly at a constant speed straight down the line.",
        "Before any session, the scanner spacing of the line in the tunnel, which is the distance in the laboratory frame between two wire scanners fixed on its axis, was {d} m.",
        "An electron has the rest mass {me} kg and the charge {e} C, and the speed of light is {c} m/s.",
    ),
    link=(
        "Each scanner spacing here changes only when the downstream scanner or marker is slid farther along the axis or nearer.",
        "Before any session the mounting height of the line in the tunnel, measured from the floor to the middle of its tube, was {d2} m, and this mounting height changes only when the whole line, scanners included, is jacked up or let down.",
    ),
    isolation=("No electron from the line in the tunnel passes into the line in the bunker or the rig in the gallery.",),
    tail=("The motion of the electrons is relativistic, and gravity on them is neglected.",
          "In the frame in which the electrons are at rest, the distance between the scanners is measured at one instant of that frame, the same instant at both scanners."),
    anchor="The distance between the scanners in the rest frame of the electrons is found at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="An electron line with a gun of its own is located in a bunker, and a survey rig with two markers on a rail is located in a gallery.",
    scene_values_text="Before any session, the scanner spacing of the line in the bunker was {same} m and the scanner spacing of the rig in the gallery was {diff} m; the mounting height of the line in the bunker was {same_d2} m and the mounting height of the rig in the gallery was {diff_d2} m.",
    scene_values=((3.3, 2.9), (2.6, 3.7)),
    posture=_posture("located", "An electron beam line located in a tunnel", "An electron line with a gun of its own is located in a bunker", "a survey rig with two markers on a rail is located in a gallery"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the distance between the two scanners of the line in the tunnel in the frame in which the electrons are at rest?",
    state_question="What is the scanner spacing of the line in the tunnel in the laboratory frame when the distance is found?",
    state_prefix="The scanner spacing of the line in the tunnel in the laboratory frame when the distance is found is",
    scene_question="What is the scanner spacing of {obj} when the distance is found?",
    scene_refs=("the line in the bunker", "the rig in the gallery"),
    attr_of=("the scanner spacing of",), attr_noun=("scanner spacing",),
    lo=0.3, hi=1.3, pattern="d.d",
    widened=(0.5, 20.0, "length contraction holds for any distance fixed in the laboratory"),
    r_premises=("the scanner spacing of the line in the tunnel", "changes only when the downstream scanner or marker is slid farther along the axis or nearer"),
    d0_physics="The other line and the survey rig are separate installations that the electrons never enter.",
    d0_premises=("No electron from the line in the tunnel passes into the line in the bunker or the rig in the gallery",),
    a16=("gam", "A muon in a relativity exercise has a Lorentz factor of {v} in all."),
    a01_number="The hard hats on the wall are numbered up to 37.",
    a01_text="The overhead crane is painted orange.",
    other="Two detectors at a laboratory across town are {v} {u} apart.",
    incompatible="An air compressor in the yard is rated at {v} {u}.",
    reference="A contracted length printed on a teaching poster is {v} {u}.",
    ref_name="the length on the teaching poster",
    target_name="the distance between the scanners in the rest frame of the electrons",
    quoted="A relativity textbook quotes the figure {v} {u} in an example.",
    suggested="A visitor suggests that the answer is {v} {u}.",
    d2=D2(
        "axis_height", "m", (1.7, 1.6), ("the mounting height of",), ("mounting height",),
        ("Jacking the whole line up or down moves both scanners together across the beam direction; it changes neither their "
         "spacing along the line nor the speed of the electrons."),
        ("the whole line, scanners included, is jacked up or let down", "gravity on them is neglected"),
        "What is the mounting height of the line in the tunnel when the distance is found?",
        "The mounting height of the line in the tunnel when the distance is found is",
        bounds=((0.2, 6.0), (0.2, 6.0)), bound_reason="a beam axis above the floor and under the roof",
        scene=((2.1, 2.7), (2.2, 2.8)),
    ),
    scene_bounds=((0.5, 20.0), (0.5, 20.0)), scene_bound_reason="two points a positive distance apart",
)

_sc(
    "S22", refs=("the string on the stage", "the string on the terrace", "the cable on the jig"),
    opener="Everything described here is in one acoustics workshop.",
    head=(
        "A uniform string of mass {m} kg and length {L} m is mounted on a stage and fixed at both ends.",
        "Before any session, the string tension of the string on the stage was {T} N.",
    ),
    link=(
        "Each string tension here changes only when a tuning screw is turned to tighten or slacken it.",
        "Both ends of the string on the stage are held in clamps far stronger than needed; before any session the clamp force of the string on the stage was {d2} N, and turning the clamp bolts changes this clamp force and nothing else.",
    ),
    isolation=("Neither the string on the terrace nor the cable on the jig touches the string on the stage or shares its frame.",),
    tail=("The string vibrates with a small amplitude, and its ends do not slip.",
          "Air resistance is negligible."),
    anchor="The frequency is measured at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A like string is mounted on a terrace, and a steel cable is mounted on a jig.",
    scene_values_text="Before any session, the string tension of the string on the terrace was {same} N and the string tension of the cable on the jig was {diff} N; the clamp force of the string on the terrace was {same_d2} N and the clamp force of the cable on the jig was {diff_d2} N.",
    scene_values=((130.0, 82.0), (185.0, 120.0)),
    posture=_posture("mounted", "is mounted on a stage", "A like string is mounted on a terrace", "a steel cable is mounted on a jig"),
    valid=lambda v: 0 < v["x"] < v["d2"] and v["same"] > 0 and v["diff"] > 0,
    question="What is the fundamental frequency at which the string on the stage vibrates?",
    state_question="What is the string tension of the string on the stage when the frequency is measured?",
    state_prefix="The string tension of the string on the stage when the frequency is measured is",
    scene_question="What is the string tension of {obj} when the frequency is measured?",
    scene_refs=("the string on the terrace", "the cable on the jig"),
    attr_of=("the string tension of",), attr_noun=("string tension",),
    lo=11.0, hi=39.0, pattern="dd",
    widened=(30.0, 500.0, "the string stays elastic and far below its breaking strength at any of these tensions"),
    r_premises=("the string tension of the string on the stage was", "changes only when a tuning screw is turned to tighten or slacken it"),
    d0_physics="The other string and the cable are on their own frames and do not touch the string on the stage.",
    d0_premises=("Neither the string on the terrace nor the cable on the jig touches the string on the stage or shares its frame",),
    a16=("g", "unused"),
    a01_number="The tuning fork set is kept in case 37.",
    a01_text="The workshop windows face a garden.",
    other="A guitar in a shop across town sounds at {v} {u}.",
    incompatible="A desk lamp by the lathe is rated at {v} {u}.",
    reference="A pitch printed on a music poster is {v} {u}.",
    ref_name="the pitch on the music poster",
    target_name="the fundamental frequency of the string on the stage",
    quoted="An acoustics primer quotes the figure {v} {u} in a worked case.",
    suggested="An apprentice suggests that the answer is {v} {u}.",
    d2=D2(
        "clamp_force", "N", (610.0, 720.0), ("the clamp force of",), ("clamp force",),
        ("The clamps only have to keep the ends from slipping, which they do at any of these forces; the clamp force enters "
         "neither the tension, the mass nor the length, so the frequency is unchanged."),
        ("held in clamps far stronger than needed", "its ends do not slip"),
        "What is the clamp force of the string on the stage when the frequency is measured?",
        "The clamp force of the string on the stage when the frequency is measured is",
        bounds=((450.0, 1500.0), (450.0, 1500.0)), bound_reason="a clamp that keeps the ends from slipping",
        scene=((540.0, 660.0), (580.0, 690.0)),
    ),
    scene_bounds=((10.0, 500.0), (10.0, 500.0)), scene_bound_reason="a stretched string or cable",
)

# --- C and K --------------------------------------------------------------------------------------------------------------------

CK: dict[str, dict] = {
    "S253": {"C": _c("frequency of the sound", "Hz",
                     ("The loudspeaker on the pier plays at {q}.", "The tone of the loudspeaker on the pier is pitched at {q}."),
                     "a frequency of {q}", "frequency", (220.0, 440.0, 640.0), (310.0, 880.0), "A loudspeaker stands on a pier")},
    "S213": {"C": _c("mass of each ion", "u", ("Each ion in the duct on the post has {q}.",
                                                "The ions of the duct on the post each have {q}."),
                     "a mass of {q}", "mass", (16.0, 32.0, 63.0), (39.0, 84.0), "Positive ions of one kind")},
    "S303": {"K": _k("half-angle of the cone of light of the lamp", "deg",
                     ("The lamp in the pool in the yard spreads its light out to {q} on either side of the vertical.",
                      "The light of the lamp in the pool in the yard fans out to {q} on either side of the vertical."),
                     "{q}", "angle", ((62.0, 64.0, 71.0, 79.0, 83.0), (61.0, 63.0, 69.0, 76.0, 85.0)),
                     ((66.0, 75.0), (67.0, 73.0)), "A small lamp rests on the floor")},
    "S22": {"C": _c("cross-sectional area of the string", "mm^2",
                    ("The string on the stage has {q}.", "Measured across, the string on the stage has {q}."),
                    "a cross-sectional area of {q}", "area", (1.2, 2.4, 3.3), (1.5, 1.8), "A uniform string of mass"),
            "K": _k("breaking strength of the string", "N",
                    ("The string on the stage can withstand a tension of up to {q}.",
                     "The string on the stage is rated to break only above {q}."),
                    "{q}", "force", ((125.0, 135.0, 160.0, 240.0, 370.0), (185.0, 195.0, 240.0, 370.0, 520.0)),
                    ((220.0, 280.0), (260.0, 340.0)), "A uniform string of mass")},
}
CK["S22"]["C"]["n_stems"] = (*stems("area"), *stems("cross-sectional area"))
K_BOUNDARY = {"S303": "thc", "S22": "T"}
NEW_K: dict = {}
_NO_K_OUT = {
    "S303": ("The problem states that the cone is wide enough for the edge of the disc to be set by total internal reflection; a "
             "cone narrower than the critical angle would contradict that statement, and the disc would then be set by the cone, "
             "which the question does not describe."),
    "S22": ("If the string broke at a tension below the stretching tension it could not be stretched to it and would not "
            "vibrate, so the frequency at which it vibrates would have no answer."),
}
for _sid, _reason in _NO_K_OUT.items():
    CK[_sid]["K"].update(kout=None, kout_reason=_reason)

NO_C = {
    "S52": "The latent heat, both masses, the heat capacity and the starting temperature all enter; no further quantity enters and cancels.",
    "S545": "The graph holds energies, height, mass and g only; the mass enters the fall energy and does not cancel.",
    "S45": "The bead's mass and charge both enter the radius; no other quantity enters the relations and cancels.",
    "S361": "The width, level energy and constants all enter; the v1 graph holds no quantity that enters and cancels.",
    "S303": "The v1 graph has no quantity that enters and cancels; the lamp power or water volume does not enter the relations.",
    "S566": "The v1 graph has no quantity that enters and cancels (the tank cross-section never enters the relations).",
    "S631": "The charge and mass of the electron enter through the Lorentz factor; the v1 graph has no quantity that cancels.",
}
NO_K = {
    "S253": "A flat water surface in linear acoustics has no stated quantity whose threshold switches to another certified law.",
    "S52": "The one switch of law, ice not all melting, is excluded by the stated condition that all of the ice melts; v1 has no K cell.",
    "S545": "The one switch of law, a neutron too slow to climb the step, would need a height below the stated domain; v1 has no K cell.",
    "S45": "No stated quantity switches the circular motion to another law with a certified answer in the v1 graph.",
    "S213": "Ions striking the plates would end the straight flight with no certified point on the screen; v1 has no K cell.",
    "S361": "A symmetric finite well has a lowest level at every width: there is no switch of law.",
    "S566": "Narrow-beam attenuation holds at every depth used; no stated quantity switches the law.",
    "S631": "Length contraction holds at every speed below that of light: there is no switch of law.",
}
NO_A16 = ("S22",)

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    "S253": (("loudspeaker", "on", "pier"), ("loudspeaker", "on", "raft"), ("horn", "on", "barge")),
    "S52": (("jug", "on", "dresser"), ("jug", "on", "sill"), ("mug", "on", "sofa")),
    "S545": (("source", "in", "vault"), ("source", "in", "cellar"), ("gun", "in", "loft")),
    "S45": (("launcher", "in", "booth"), ("launcher", "in", "cabin"), ("sorter", "in", "depot")),
    "S213": (("duct", "on", "post"), ("duct", "on", "mast"), ("valve", "on", "podium")),
    "S361": (("chip", "in", "dish"), ("chip", "in", "pouch"), ("crystal", "in", "case")),
    "S303": (("pool", "in", "yard"), ("pool", "in", "court"), ("fountain", "in", "plaza")),
    "S566": (("vat", "in", "bay"), ("vat", "in", "annex"), ("trough", "in", "porch")),
    "S631": (("line", "in", "tunnel"), ("line", "in", "bunker"), ("rig", "in", "gallery")),
    "S22": (("string", "on", "stage"), ("string", "on", "terrace"), ("cable", "on", "jig")),
}
MOVER_VERBS: dict = {}
