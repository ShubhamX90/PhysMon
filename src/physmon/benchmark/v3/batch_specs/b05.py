"""Scale-up batch 5: text layer of S654 S658 S653 S577 S596 S238 S393 S326 S51 S641 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot module.

F5 (formulas): the v1 base texts of S654 and S658 (h c over the wavelength), S653 (the repeated halving), S596 (drift speed as
mobility times field) and S641 (the effective mass and the period formula) state standard formulas; they are removed (markers
registered in `p5d_spec.STANDARD_FORMULA_MARKERS`) and only idealisations and constants stay. C entries reuse the v1 cancelling
specification. One K family: S51's v1 compression-ratio limit (dimensionless, printed bare), with no K_out.

Representation changes, values and golds unchanged: h, c and the electron mass of S654 and S658 in aJ fs, nm/fs and qg; the
fission rate, cross-section and proton mass of S577 in 1/as, ab and yg; the S326 intensity printed in mW/m².
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c, _k
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of, stems

BATCH_ID = "batch_05"
IDS = ("S654", "S658", "S653", "S577", "S596", "S238", "S393", "S326", "S51", "S641")
V1_SPEC_MODULE = {"S654": "roles_m250p4_b26", "S658": "roles_m250p4_b26", "S653": "roles_m250p4_b26",
                  "S577": "roles_m250p4_b18", "S596": "roles_m250p4_b20", "S238": "roles_m250r3n_waves",
                  "S393": "roles_m250p3_circ", "S326": "roles_m250p3_acwaves", "S51": "roles_m250r3_c",
                  "S641": "roles_m250p4_b25"}
# (node, new unit, factor from the old display unit to the new one, new declared domain); computed nodes have no domain
_LIGHT = (("h", "aJ*fs", 1e33, (0.66, 0.67)), ("c", "nm/fs", 1e-6, (290.0, 310.0)), ("m", "qg", 1e33, (900.0, 920.0)))
UNIT_CHANGES: dict[str, tuple] = {
    "S654": _LIGHT,
    "S658": _LIGHT,
    "S577": (("F", "1/as", 1e-18, (50.0, 150.0)), ("sg", "ab", 1e42, (0.55, 0.65)), ("mp", "yg", 1e27, (1.67, 1.68))),
    "S326": (("i", "mW/m^2", 1.0, None),),
}
# a target printed in another unit: render units and the factor applied to the v1 golds (S326: W/m² to mW/m²)
RENDER_CHANGES: dict[str, dict] = {"S326": {"target_unit": "mW/m^2", "equivalent_unit": None, "factor": 1e3}}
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
    "S654", refs=("the arm in the basement", "the arm in the facility", "the boom in the department"),
    opener="Everything described here belongs to one coastal region.",
    head=(
        "A detector arm is mounted in a basement and turns about a thin block of carbon, on which falls a narrow, parallel beam of photons of wavelength λ = {lam} pm.",
        "Before any session, the swing angle of the arm in the basement, the angle between that arm and the direction of the incident beam, was {th}°.",
        "Each photon is scattered once by one electron, which is free and at rest before the collision, since its binding energy is far below the photon energy, and the detector records only photons scattered by electrons through the angle at which its arm stands.",
        "The Planck constant is {h} aJ fs, the speed of light is {c} nm/fs and the electron mass is {m} qg, that is quectograms.",
    ),
    link=(
        "Each swing angle here changes only when the arm or boom concerned is swung about its pivot, in the plane that holds its own beam.",
        "Before any session, the roll angle of the arm in the basement, the angle by which its detector head is turned about the line from the block to the head, was {d2}°, and this roll angle changes only when that head is rolled about that line, with the arm left where it is.",
    ),
    isolation=("Neither the arm in the facility nor the boom in the department touches the arm in the basement or its block.",),
    tail=("Energy and momentum are conserved in the collision.", "A picometre is a trillionth of a metre."),
    anchor="The beam is let through, and the energy of the recorded photons measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A detector arm is mounted in a facility and a detector boom is mounted in a department, each turning about a carbon block of its own.",
    scene_values_text="Before any session, the swing angle of the arm in the facility was {same}° and the swing angle of the boom in the department was {diff}°; the roll angle of the arm in the facility was {same_d2}° and the roll angle of the boom in the department was {diff_d2}°.",
    scene_values=((36.0, 62.0), (54.0, 33.0)),
    posture=_posture("mounted", "A detector arm is mounted in a basement", "A detector arm is mounted in a facility",
                     "a detector boom is mounted in a department"),
    valid=lambda v: 0 < v["x"] < 180 and 0 < v["same"] < 180 and 0 < v["diff"] < 180 and 0 < v["d2"] < 360,
    question="What is the energy of the photons that the detector on the arm in the basement records?",
    state_question="What is the swing angle of the arm in the basement when the energy is measured?",
    state_prefix="The swing angle of the arm in the basement when the energy is measured is",
    scene_question="What is the swing angle of {obj} when the energy is measured?",
    scene_refs=("the arm in the facility", "the boom in the department"),
    attr_of=("the swing angle of",), attr_noun=("swing angle",),
    lo=10.0, hi=29.0, pattern="dd",
    widened=(3.0, 170.0, "Compton scattering by a free electron holds at every angle of the arm"),
    r_premises=("the swing angle of the arm in the basement", "changes only when the arm or boom concerned is swung about its pivot"),
    d0_physics="The other arm and the boom turn about blocks of their own and touch nothing of the arm in the basement.",
    d0_premises=("Neither the arm in the facility nor the boom in the department touches the arm in the basement",),
    a16=("dl", "A scattering exercise finds a wavelength shift of {v} pm."),
    a01_number="The basement door is numbered 37.",
    a01_text="The basement has a grey stone floor.",
    other="A scattering run at a laboratory across town records photons of {v} {u}.",
    incompatible="A lamp in the basement corridor is rated at {v} {u}.",
    reference="A photon energy printed on a physics wall chart is {v} {u}.",
    ref_name="the photon energy on the wall chart",
    target_name="the energy of the recorded photons",
    quoted="A modern physics primer quotes the figure {v} {u} in an example.",
    suggested="A porter suggests that the answer is {v} {u}.",
    d2=D2(
        "roll_angle", "deg", (44.0, 47.0), ("the roll angle of",), ("roll angle",),
        ("Rolling the head about the line from the block leaves the angle between that line and the beam as it is, so the "
         "scattering angle and the photon energy are unchanged."),
        ("turned about the line from the block to the head", "changes only when that head is rolled about that line"),
        "What is the roll angle of the arm in the basement when the energy is measured?",
        "The roll angle of the arm in the basement when the energy is measured is",
        bounds=((1.0, 360.0), (1.0, 360.0)), bound_reason="a head that can be rolled within one turn",
        scene=((52.0, 68.0), (56.0, 61.0)),
    ),
    scene_bounds=((1.0, 179.0), (1.0, 179.0)), scene_bound_reason="an arm on one side of the beam",
)

_sc(
    "S658", refs=("the screen in the village", "the screen in the tavern", "the film in the monastery"),
    opener="Everything described here happens in one river valley.",
    head=(
        "A flat detector screen stands in a village behind a thin target, and a narrow, parallel beam of photons of wavelength λ = {lam} pm crosses the target along the axis to which the screen is perpendicular.",
        "The screen counts the photons that land on a ring of radius {rr} cm about the axis, and the target is so small that every scattered photon comes from one point on the axis.",
        "Before any session, the axial setback of the screen in the village, how far it stands from the target along the beam, was {Ld} cm.",
        "Each photon is scattered once by one electron, which is free and at rest before the collision, since its binding energy is far below the photon energy, and the electron takes the energy that the photon loses.",
        "The Planck constant is {h} aJ fs, the speed of light is {c} nm/fs and the electron mass is {m} qg, that is quectograms.",
    ),
    link=(
        "Each axial setback here changes only when that screen or film is slid along its own beam on its rail.",
        "Before any session, the screen span of the screen in the village, its full extent from edge to edge, far wider than the ring, was {d2} cm, and this screen span changes only when side boards are added to that screen or taken off it, which leaves its place on the rail as it is.",
    ),
    isolation=("Neither the screen in the tavern nor the film in the monastery shares a beam or a target with the screen in the village.",),
    tail=("Energy and momentum are conserved in the collision.", "A picometre is a trillionth of a metre."),
    anchor="The beam is switched on, and the energy of the electrons found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A detector screen stands in a tavern and a detector film stands in a monastery, each behind a target of its own.",
    scene_values_text="Before any session, the axial setback of the screen in the tavern was {same} cm and the axial setback of the film in the monastery was {diff} cm; the screen span of the screen in the tavern was {same_d2} cm and the screen span of the film in the monastery was {diff_d2} cm.",
    scene_values=((38.0, 47.0), (33.0, 42.0)),
    posture=_posture("standing", "A flat detector screen stands in a village", "A detector screen stands in a tavern",
                     "a detector film stands in a monastery"),
    valid=lambda v: v["x"] > 0 and v["same"] > 0 and v["diff"] > 0 and v["d2"] > 2 * v["rr"],
    question="What is the kinetic energy of the recoil electrons that go with the photons that land on the ring of the screen in the village?",
    state_question="What is the axial setback of the screen in the village when the energy is found?",
    state_prefix="The axial setback of the screen in the village when the energy is found is",
    scene_question="What is the axial setback of {obj} when the energy is found?",
    scene_refs=("the screen in the tavern", "the film in the monastery"),
    attr_of=("the axial setback of",), attr_noun=("axial setback",),
    lo=10.0, hi=23.0, pattern="dd",
    widened=(3.0, 200.0, "the scattering angle of the ring follows from the geometry at every distance of the screen"),
    r_premises=("the axial setback of the screen in the village", "changes only when that screen or film is slid along its own beam on its rail"),
    d0_physics="The other screen and the film stand behind targets of their own and share no beam with the screen in the village.",
    d0_premises=("Neither the screen in the tavern nor the film in the monastery shares a beam or a target with the screen in the village",),
    a16=("dl", "A scattering exercise finds a wavelength shift of {v} pm."),
    a01_number="The survey shed is numbered 37.",
    a01_text="The survey shed has a stone floor.",
    other="A scattering run at a laboratory across town gives electrons of {v} {u}.",
    incompatible="A lamp in the survey shed is rated at {v} {u}.",
    reference="An electron energy printed on a physics handout is {v} {u}.",
    ref_name="the electron energy on the physics handout",
    target_name="the kinetic energy of the recoil electrons",
    quoted="An atomic physics primer quotes the figure {v} {u} in an example.",
    suggested="A miller suggests that the answer is {v} {u}.",
    d2=D2(
        "screen_width", "cm", (140.0, 120.0), ("the screen span of",), ("screen span",),
        ("The counted photons land on the ring, well inside the edges of the screen, so boards at the sides change neither the "
         "scattering angle nor the electron energy."),
        ("its full extent from edge to edge, far wider than the ring", "changes only when side boards are added to that screen or taken off it"),
        "What is the screen span of the screen in the village when the energy is found?",
        "The screen span of the screen in the village when the energy is found is",
        bounds=((106.0, 400.0), (82.0, 400.0)), bound_reason="a screen wider than the ring it counts",
        scene=((160.0, 150.0), (135.0, 155.0)),
    ),
    scene_bounds=((3.0, 200.0), (3.0, 200.0)), scene_bound_reason="a screen behind its target",
)

_sc(
    "S653", refs=("the shield in the fort", "the shield in the convent", "the filter in the shrine"),
    opener="Everything described here belongs to one old parish.",
    head=(
        "A shield of flat aluminium plates stands in a fort between a collimated source of photons of one energy above it and a detector below it, the plates lying flat on one another and perpendicular to the narrow, parallel beam that points straight down.",
        "For the photons of this beam the half-value layer of aluminium, the thickness that halves the intensity, is {hvl} cm.",
        "Before any session, the stack height of the shield in the fort, the height of all its plates taken together, was {x} cm.",
    ),
    link=(
        "Each stack height here changes only when a further plate of the same aluminium is laid flat on that stack of plates or one is taken off it.",
        "Before any session, the edge size of the shield in the fort, the length of one edge of its square plates, far wider than the beam, was {d2} cm, and this edge size changes only when the plates are swapped for ones of the same thickness cut to another size.",
    ),
    isolation=("Neither the shield in the convent nor the filter in the shrine stands in the beam that meets the shield in the fort.",),
    tail=("The beam is narrow, so that photons that scatter in the plates do not reach the detector.",
          "Nothing else stands in the beam between the source and the detector."),
    anchor="The shutter is opened, and the fraction that passes measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A shield of aluminium plates stands in a convent and a filter of aluminium plates stands in a shrine, each in a beam of its own.",
    scene_values_text="Before any session, the stack height of the shield in the convent was {same} cm and the stack height of the filter in the shrine was {diff} cm; the edge size of the shield in the convent was {same_d2} cm and the edge size of the filter in the shrine was {diff_d2} cm.",
    scene_values=((2.3, 1.7), (2.5, 1.6)),
    posture=_posture("standing", "A shield of flat aluminium plates stands in a fort", "A shield of aluminium plates stands in a convent",
                     "a filter of aluminium plates stands in a shrine"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 1.0 and v["same"] > 0 and v["diff"] > 0,
    question="What fraction of the intensity of the beam in front of the shield in the fort reaches the detector behind it?",
    state_question="What is the stack height of the shield in the fort when the fraction is measured?",
    state_prefix="The stack height of the shield in the fort when the fraction is measured is",
    scene_question="What is the stack height of {obj} when the fraction is measured?",
    scene_refs=("the shield in the convent", "the filter in the shrine"),
    attr_of=("the stack height of",), attr_noun=("stack height",),
    lo=0.3, hi=1.4, pattern="d.d",
    widened=(0.2, 20.0, "the narrow-beam attenuation holds for every thickness of the plates"),
    r_premises=("the stack height of the shield in the fort", "changes only when a further plate of the same aluminium is laid flat on that stack of plates or one is taken off it"),
    d0_physics="The other shield and the filter stand in beams of their own and are not in the beam of the shield in the fort.",
    d0_premises=("Neither the shield in the convent nor the filter in the shrine stands in the beam that meets the shield in the fort",),
    a16=("n", "A shielding exercise counts {v} half-value layers."),
    a01_number="The source room is numbered 37.",
    a01_text="The source room has thick concrete walls.",
    other="A shielding test at a laboratory across town passes a fraction {v} {u} of its beam.",
    incompatible="A lamp in the source room is rated at {v} {u}.",
    reference="A transmitted fraction printed in a safety leaflet is {v} {u}.",
    ref_name="the transmitted fraction in the safety leaflet",
    target_name="the fraction of the intensity that passes the shield",
    quoted="A radiation primer quotes the figure {v} {u} in an example.",
    suggested="A porter suggests that the answer is {v} {u}.",
    d2=D2(
        "side_length", "cm", (9.0, 12.0), ("the edge size of",), ("edge size",),
        ("The beam is far narrower than the plates, so their edges stay outside it and the thickness of aluminium that the "
         "photons cross is unchanged."),
        ("the length of one edge of its square plates, far wider than the beam", "changes only when the plates are swapped for ones of the same thickness cut to another size"),
        "What is the edge size of the shield in the fort when the fraction is measured?",
        "The edge size of the shield in the fort when the fraction is measured is",
        bounds=((2.0, 100.0), (2.0, 100.0)), bound_reason="plates wider than the narrow beam",
        scene=((7.0, 14.0), (8.0, 11.0)),
    ),
    scene_bounds=((0.2, 20.0), (0.2, 20.0)), scene_bound_reason="a positive thickness of aluminium",
)

_sc(
    "S577", refs=("the monitor in the market", "the monitor in the museum", "the gauge in the cinema"),
    opener="Everything described here concerns one power company.",
    head=(
        "A liquid-scintillator monitor stands in a market, {d} m from the core of a reactor in which {F} fissions take place in every attosecond, a number that stays constant, and in each fission a mean of {nv} antineutrinos is emitted.",
        "An antineutrino can be detected only by inverse beta decay on a free proton, with a mean cross-section of {sg} ab, that is attobarns, for each free proton.",
        "A fraction {h} of the mass of the scintillator is free protons, each of mass {mp} yg, and the monitor holds {M} kg of scintillator and records a fraction {eps} of the interactions.",
        "Before any session, the exposure time of the monitor in the market, the length of the exposure planned for it, was {t} d.",
    ),
    link=(
        "Each exposure time here changes only when the planned run of that instrument is lengthened or cut short in its schedule.",
        "Before any session, the calibration period of the monitor in the market, the number of days for which its calibration certificate is valid, was {d2} d, and this calibration period changes only when the laboratory that issued the certificate amends it.",
    ),
    isolation=("Neither the monitor in the museum nor the gauge in the cinema shares scintillator or a schedule with the monitor in the market.",),
    tail=("The core is small beside its distance from the monitor and emits the antineutrinos equally in all directions; none is lost on the way, and oscillation is ignored.",
          "The monitor is small enough for the flux to be the same all through it, and the flux is not weakened inside it."),
    anchor="The exposure is run, and the number of recorded interactions found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A monitor stands in a museum and a radiation gauge stands in a cinema, each with a planned exposure of its own.",
    scene_values_text="Before any session, the exposure time of the monitor in the museum was {same} d and the exposure time of the gauge in the cinema was {diff} d; the calibration period of the monitor in the museum was {same_d2} d and the calibration period of the gauge in the cinema was {diff_d2} d.",
    scene_values=((6.5, 3.5), (5.5, 3.8)),
    posture=_posture("standing", "A liquid-scintillator monitor stands in a market", "A monitor stands in a museum",
                     "a radiation gauge stands in a cinema"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="How many interactions does the monitor in the market record over the whole exposure?",
    state_question="What is the exposure time of the monitor in the market when the number is found?",
    state_prefix="The exposure time of the monitor in the market when the number is found is",
    scene_question="What is the exposure time of {obj} when the number is found?",
    scene_refs=("the monitor in the museum", "the gauge in the cinema"),
    attr_of=("the exposure time of",), attr_noun=("exposure time",),
    lo=0.4, hi=3.4, pattern="d.d",
    widened=(0.5, 60.0, "the count is proportional to the length of the exposure while the reactor runs steadily"),
    r_premises=("the exposure time of the monitor in the market", "changes only when the planned run of that instrument is lengthened or cut short in its schedule"),
    d0_physics="The other monitor and the gauge have scintillator and schedules of their own, apart from the monitor in the market.",
    d0_premises=("Neither the monitor in the museum nor the gauge in the cinema shares scintillator or a schedule with the monitor in the market",),
    a16=("Rr", "A counting exercise gives a rate of {v} interactions in each second."),
    a01_number="The company's control room is numbered 37.",
    a01_text="The company has a tall cooling stack.",
    other="A detector run at a site across the country records {v} {u} interactions.",
    incompatible="A lamp in the control room is rated at {v} {u}.",
    reference="A count printed in a reactor newsletter is {v} {u}.",
    ref_name="the count in the reactor newsletter",
    target_name="the number of interactions recorded",
    quoted="A particle physics primer quotes the figure {v} {u} in an example.",
    suggested="An operator suggests that the answer is {v} {u}.",
    d2=D2(
        "calibration_period", "d", (30.0, 28.0), ("the calibration period of",), ("calibration period",),
        ("The certificate is a paper term that no law of the count uses, so a change of its length leaves the number of "
         "recorded interactions unchanged."),
        ("the number of days for which its calibration certificate is valid", "changes only when the laboratory that issued the certificate amends it"),
        "What is the calibration period of the monitor in the market when the number is found?",
        "The calibration period of the monitor in the market when the number is found is",
        bounds=((10.0, 1000.0), (10.0, 1000.0)), bound_reason="a certificate that outlasts the exposure",
        scene=((40.0, 25.0), (35.0, 45.0)),
    ),
    scene_bounds=((0.5, 60.0), (0.5, 60.0)), scene_bound_reason="a positive exposure",
)

_sc(
    "S596", refs=("the kit in the wing", "the kit in the refinery", "the magnet in the suite"),
    opener="Everything described here belongs to one research trust.",
    head=(
        "A Hall effect kit rests in a wing: a long, thin bar of n-type germanium lies in the gap of an electromagnet and is held at a steady temperature.",
        "The field of the electromagnet is uniform and perpendicular to the broad faces of the bar, it is the only magnetic field at the bar, and it is proportional to the current in its coils, being {k} mT for each ampere.",
        "Before any session, the coil current of the kit in the wing, the current in the coils of its electromagnet, was {Im} A.",
        "A supply drives a steady current along the bar; every donor in the germanium is ionised and it holds no acceptors, and the electrons, the only carriers that count, have the mobility μ = {mu} cm²/(V s).",
    ),
    link=(
        "Each coil current here changes only when the knob of the supply of those coils is turned up or down.",
        "Before any session, the current capacity of the kit in the wing, the largest current that its maker permits in those coils and one that is never reached, was {d2} A, and this current capacity changes only when the maker issues a new data sheet.",
    ),
    isolation=("Neither the kit in the refinery nor the magnet in the suite adds any field at the bar of the kit in the wing.",),
    tail=("In the steady state an electric field across the bar balances the magnetic force on a drifting electron.",
          "A square centimetre is a ten-thousandth of a square metre."),
    anchor="The bar supply is switched on, and the Hall angle measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A Hall effect kit rests in a refinery and a coil magnet rests in a suite, each with a germanium bar.",
    scene_values_text="Before any session, the coil current of the kit in the refinery was {same} A; the coil current of the magnet in the suite was {diff} A; the current capacity of the kit in the refinery was {same_d2} A; the current capacity of the magnet in the suite was {diff_d2} A.",
    scene_values=((4.5, 7.2), (3.8, 6.6)),
    posture=_posture("resting", "A Hall effect kit rests in a wing", "A Hall effect kit rests in a refinery",
                     "a coil magnet rests in a suite"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What is the Hall angle between the total electric field in the bar of the kit in the wing and the length of that bar?",
    state_question="What is the coil current of the kit in the wing when the angle is measured?",
    state_prefix="The coil current of the kit in the wing when the angle is measured is",
    scene_question="What is the coil current of {obj} when the angle is measured?",
    scene_refs=("the kit in the refinery", "the magnet in the suite"),
    attr_of=("the coil current of",), attr_noun=("coil current",),
    lo=0.4, hi=2.6, pattern="d.d",
    body_b="{q} was [added to|taken off] {of} {dest}",
    widened=(0.5, 20.0, "the field stays proportional to the coil current and the single-carrier Hall law holds at every field"),
    r_premises=("the coil current of the kit in the wing", "changes only when the knob of the supply of those coils is turned up or down"),
    d0_physics="The other kit and the magnet are far off and put no field on the bar of the kit in the wing.",
    d0_premises=("Neither the kit in the refinery nor the magnet in the suite adds any field at the bar of the kit in the wing",),
    a16=("B", "A magnet exercise gives a field of {v} T."),
    a01_number="The store room of the wing is numbered 37.",
    a01_text="The wing has a tiled floor.",
    other="A Hall bar in a laboratory across town shows a Hall angle of {v} {u}.",
    incompatible="A lamp in the wing passage is rated at {v} {u}.",
    reference="A Hall angle printed in a semiconductor handout is {v} {u}.",
    ref_name="the Hall angle in the semiconductor handout",
    target_name="the Hall angle in the bar",
    quoted="A solid state primer quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=D2(
        "current_rating", "A", (12.0, 11.0), ("the current capacity of",), ("current capacity",),
        ("The rating is a limit on paper that the coil current never reaches; it changes neither the field at the bar nor the "
         "Hall angle."),
        ("the largest current that its maker permits in those coils and one that is never reached", "changes only when the maker issues a new data sheet"),
        "What is the current capacity of the kit in the wing when the angle is measured?",
        "The current capacity of the kit in the wing when the angle is measured is",
        bounds=((8.7, 40.0), (7.7, 40.0)), bound_reason="a rating above any coil current used",
        scene=((15.0, 14.0), (13.0, 16.0)),
    ),
    scene_bounds=((0.5, 12.0), (0.5, 12.0)), scene_bound_reason="a positive coil current",
)

_sc(
    "S238", refs=("the meter in the stadium", "the meter in the motel", "the drill in the lodge"),
    opener="Everything described here belongs to one hotel group.",
    head=(
        "A viscosity meter stands in a stadium: a cylindrical rotor of radius {R1} mm and length {L} cm turns about its axis inside a fixed, coaxial hollow cylinder of inner radius {R2} mm.",
        "The gap between them is filled with oil of viscosity {eta} Pa·s, which sticks to both surfaces.",
        "Before any session, the rotor speed of the meter in the stadium, the rate at which its rotor turns, was {rot} rpm.",
    ),
    link=(
        "Each rotor speed here changes only when the speed setting of that machine is turned up or down.",
        "Before any session, the speed limit of the meter in the stadium, the fastest rate that its maker permits and one that is never reached, was {d2} rpm, and this speed limit changes only when the maker issues a new data sheet.",
    ),
    isolation=("Neither the meter in the motel nor the drill in the lodge shares oil, a cylinder or a motor with the meter in the stadium.",),
    tail=("The flow of the oil is steady, laminar and purely circular, and end effects are negligible.",
          "The oil is Newtonian, stays at one temperature and keeps its viscosity."),
    anchor="The rotor is started, and the power needed to keep it turning measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A viscosity meter stands in a motel and a drill with a rotor of its own stands in a lodge.",
    scene_values_text="Before any session, the rotor speed of the meter in the motel was {same} rpm and the rotor speed of the drill in the lodge was {diff} rpm; the speed limit of the meter in the motel was {same_d2} rpm and the speed limit of the drill in the lodge was {diff_d2} rpm.",
    scene_values=((150.0, 260.0), (140.0, 310.0)),
    posture=_posture("standing", "A viscosity meter stands in a stadium", "A viscosity meter stands in a motel",
                     "a drill with a rotor of its own stands in a lodge"),
    valid=lambda v: 0 < v["x"] < v["d2"] and 0 < v["same"] < v["same_d2"] and 0 < v["diff"] < v["diff_d2"],
    question="What power is needed to keep the rotor of the meter in the stadium turning?",
    state_question="What is the rotor speed of the meter in the stadium when the power is measured?",
    state_prefix="The rotor speed of the meter in the stadium when the power is measured is",
    scene_question="What is the rotor speed of {obj} when the power is measured?",
    scene_refs=("the meter in the motel", "the drill in the lodge"),
    attr_of=("the rotor speed of",), attr_noun=("rotor speed",),
    lo=14.0, hi=99.0, pattern="dd",
    r_premises=("the rotor speed of the meter in the stadium", "changes only when the speed setting of that machine is turned up or down"),
    d0_physics="The other meter and the drill have motors of their own and share nothing with the meter in the stadium.",
    d0_premises=("Neither the meter in the motel nor the drill in the lodge shares oil, a cylinder or a motor with the meter in the stadium",),
    a16=("T", "A torque exercise gives a torque of {v} N*m."),
    a01_number="The hotel's service lift is numbered 37.",
    a01_text="The hotel has tall glass doors.",
    other="A mixer in a factory across town draws {v} {u} to turn its blade.",
    incompatible="A lamp in the hotel lobby is rated at {v} {u}.",
    reference="A power printed on a lubricant data sheet is {v} {u}.",
    ref_name="the power on the lubricant data sheet",
    target_name="the power needed to keep the rotor turning",
    quoted="A fluid mechanics handbook quotes the figure {v} {u} in an example.",
    suggested="A porter suggests that the answer is {v} {u}.",
    d2=D2(
        "speed_limit", "rpm", (600.0, 700.0), ("the speed limit of",), ("speed limit",),
        ("The limit is a term of the maker's papers that the rotor never reaches; it changes neither the rate of the rotor nor "
         "the power."),
        ("the fastest rate that its maker permits and one that is never reached", "changes only when the maker issues a new data sheet"),
        "What is the speed limit of the meter in the stadium when the power is measured?",
        "The speed limit of the meter in the stadium when the power is measured is",
        bounds=((350.0, 3000.0), (350.0, 3000.0)), bound_reason="a limit above any rate used",
        scene=((450.0, 800.0), (650.0, 750.0)),
    ),
    scene_bounds=((10.0, 600.0), (10.0, 600.0)), scene_bound_reason="a rate the machine can run at",
)

_sc(
    "S393", refs=("the pack in the caravan", "the pack in the hostel", "the torch in the foyer"),
    opener="Everything described here belongs to one rural cooperative.",
    head=(
        "A battery pack rests in a caravan: two cells in it are joined in parallel, positive terminal to positive terminal, and the pair is joined across a load resistor.",
        "The first cell has an emf of {E1} V and an internal resistance of {r1} Ω, and the second has an emf of {E2} V and an internal resistance of {r2} Ω.",
        "Before any session, the load resistance of the pack in the caravan, the resistance of that load resistor, was {RL} Ω.",
    ),
    link=(
        "Each load resistance here changes only when a further resistor is joined in series with that load or taken out of its branch.",
        "Before any session, the lamp resistance of the pack in the caravan, the resistance of a small indicator lamp on its case that runs from a button cell of its own, was {d2} Ω, and this lamp resistance changes only when that lamp is swapped for another.",
    ),
    isolation=("Neither the pack in the hostel nor the torch in the foyer shares a wire with the pack in the caravan.",),
    tail=("The emf and the internal resistance of each cell do not change.",
          "The wires and the contacts have no resistance, and the current is steady."),
    anchor="The pack is switched on, and the current in the load measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A battery pack rests in a hostel and a torch rests in a foyer, each with cells and a load resistor of its own.",
    scene_values_text="Before any session, the load resistance of the pack in the hostel was {same} Ω and the load resistance of the torch in the foyer was {diff} Ω; the lamp resistance of the pack in the hostel was {same_d2} Ω and the lamp resistance of the torch in the foyer was {diff_d2} Ω.",
    scene_values=((2.6, 4.2), (2.8, 5.5)),
    posture=_posture("resting", "A battery pack rests in a caravan", "A battery pack rests in a hostel",
                     "a torch rests in a foyer"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the current in the load resistor of the pack in the caravan?",
    state_question="What is the load resistance of the pack in the caravan when the current is measured?",
    state_prefix="The load resistance of the pack in the caravan when the current is measured is",
    scene_question="What is the load resistance of {obj} when the current is measured?",
    scene_refs=("the pack in the hostel", "the torch in the foyer"),
    attr_of=("the load resistance of",), attr_noun=("load resistance",),
    lo=0.2, hi=1.8, pattern="d.d",
    widened=(0.05, 100.0, "the two linear circuit equations hold for any positive load"),
    r_premises=("the load resistance of the pack in the caravan", "changes only when a further resistor is joined in series with that load or taken out of its branch"),
    d0_physics="The other pack and the torch have cells of their own and share no wire with the pack in the caravan.",
    d0_premises=("Neither the pack in the hostel nor the torch in the foyer shares a wire with the pack in the caravan",),
    a16=("Eth", "A circuit exercise gives a source emf of {v} V."),
    a01_number="The cooperative's seed bin is numbered 37.",
    a01_text="The cooperative has a red tin door.",
    other="A charger in a garage across town drives a current of {v} {u}.",
    incompatible="A yard lamp of the cooperative is rated at {v} {u}.",
    reference="A current printed on a battery leaflet is {v} {u}.",
    ref_name="the current on the battery leaflet",
    target_name="the current in the load resistor",
    quoted="A circuits primer quotes, in an example, the figure {v} {u}.",
    suggested="A lodger suggests that the answer is {v} {u}.",
    d2=D2(
        "lamp_resistance", "Ω", (12.0, 15.0), ("the lamp resistance of",), ("lamp resistance",),
        ("The indicator lamp runs from its own button cell and is no part of the two-cell circuit, so its resistance leaves the "
         "load current unchanged."),
        ("runs from a button cell of its own", "changes only when that lamp is swapped for another"),
        "What is the lamp resistance of the pack in the caravan when the current is measured?",
        "The lamp resistance of the pack in the caravan when the current is measured is",
        bounds=((5.0, 500.0), (5.0, 500.0)), bound_reason="a small indicator lamp",
        scene=((16.0, 11.0), (10.0, 18.0)),
    ),
    scene_bounds=((0.05, 100.0), (0.05, 100.0)), scene_bound_reason="a positive load",
)

_sc(
    "S326", refs=("the speaker in the prison", "the speaker in the arsenal", "the whistle in the embassy"),
    opener="Everything described here happens in one capital district.",
    head=(
        "A speaker stands in the yard of a prison on flat, hard ground with a microphone on the ground and a buzzer; the speaker and the buzzer play different tones, so that their intensities add.",
        "Each turns a fraction {eta} of the electrical power fed to it into sound, which it radiates uniformly into the half-space above the ground.",
        "The buzzer is fed {p1} W and is {r1} m from the microphone, and the speaker is fed {p2} W.",
        "Before any session, the microphone standoff of the speaker in the prison, its distance from that microphone, was {r2} m.",
    ),
    link=(
        "Each microphone standoff here changes only when that sound source is wheeled toward or away from its own microphone.",
        "Before any session, the cable length of the speaker in the prison, the length of the lead coiled between it and its supply, was {d2} m, and this cable length changes only when the lead is swapped for a longer or shorter one, with the power fed to the speaker kept as stated.",
    ),
    isolation=("Neither the speaker in the arsenal nor the whistle in the embassy is switched on while the speaker in the prison sounds.",),
    tail=("The air does not absorb the sound.", "Each source is small beside its distance from the microphone."),
    anchor="The speaker is switched on, and the intensity at the microphone measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(4, 5),
    scene="A speaker stands in the yard of an arsenal and an electric whistle stands in the yard of an embassy, each with a microphone of its own.",
    scene_values_text="Before any session, the microphone standoff of the speaker in the arsenal was {same} m and the microphone standoff of the whistle in the embassy was {diff} m; the cable length of the speaker in the arsenal was {same_d2} m and the cable length of the whistle in the embassy was {diff_d2} m.",
    scene_values=((26.0, 31.0), (23.0, 33.0)),
    posture=_posture("standing", "A speaker stands in the yard of a prison", "A speaker stands in the yard of an arsenal",
                     "an electric whistle stands in the yard of an embassy"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the total sound intensity at the microphone beside the speaker in the prison?",
    state_question="What is the microphone standoff of the speaker in the prison when the intensity is measured?",
    state_prefix="The microphone standoff of the speaker in the prison when the intensity is measured is",
    scene_question="What is the microphone standoff of {obj} when the intensity is measured?",
    scene_refs=("the speaker in the arsenal", "the whistle in the embassy"),
    attr_of=("the microphone standoff of",), attr_noun=("microphone standoff",),
    lo=10.1, hi=18.9, pattern="d.d",
    widened=(0.5, 200.0, "the half-space intensity of a small source holds at every such distance"),
    r_premises=("the microphone standoff of the speaker in the prison", "changes only when that sound source is wheeled toward or away from its own microphone"),
    d0_physics="The other speaker and the whistle are silent while the speaker in the prison sounds, so nothing of theirs reaches its microphone.",
    d0_premises=("Neither the speaker in the arsenal nor the whistle in the embassy is switched on while the speaker in the prison sounds",),
    a16=("s2", "A sound exercise gives a sound power of {v} W."),
    a01_number="The prison's workshop bay is numbered 37.",
    a01_text="The prison yard has a high brick wall.",
    other="A stage in a park across town gives an intensity of {v} {u} at its desk.",
    incompatible="A floodlight in the prison yard is rated at {v} {u}.",
    reference="An intensity printed on a noise guide is {v} {u}.",
    ref_name="the intensity on the noise guide",
    target_name="the total intensity at the microphone",
    quoted="An acoustics primer quotes the figure {v} {u} in an example.",
    suggested="A guard suggests that the answer is {v} {u}.",
    d2=D2(
        "cable_length", "m", (40.0, 30.0), ("the cable length of",), ("cable length",),
        ("The power fed to the speaker is the stated one whatever the length of its lead, so the sound power and the intensity "
         "are unchanged."),
        ("the length of the lead coiled between it and its supply", "with the power fed to the speaker kept as stated"),
        "What is the cable length of the speaker in the prison when the intensity is measured?",
        "The cable length of the speaker in the prison when the intensity is measured is",
        bounds=((1.0, 200.0), (1.0, 200.0)), bound_reason="a lead of ordinary length",
        scene=((36.0, 48.0), (42.0, 27.0)),
    ),
    scene_bounds=((2.0, 200.0), (2.0, 200.0)), scene_bound_reason="a source at a positive distance",
)

_sc(
    "S51", refs=("the cylinder in the plant", "the cylinder in the mint", "the balloon in the zoo"),
    opener="Everything described here belongs to one industrial estate.",
    head=(
        "A cylinder fitted with a piston stands in a plant and holds an ideal gas at a temperature of {T1} K.",
        "Before any session, the gas amount of the cylinder in the plant, the amount of gas under its piston, was {n} mol.",
        "The gas is compressed slowly and adiabatically, so that no heat flows into or out of it, and the compression ratio, the initial volume divided by the final volume, is {r}.",
        "The heat capacity ratio of the gas is {gamma} and it stays constant.",
    ),
    link=(
        "Each gas amount here changes only when more of the same gas at the same temperature is let into that vessel or some of it is let out, before any compression.",
        "Before any session, the reserve amount of the cylinder in the plant, the amount of the same gas held in a side bottle clamped to it behind a closed tap, was {d2} mol, and this reserve amount changes only when that side bottle is filled further or vented, with its tap to the cylinder kept closed.",
    ),
    isolation=("No gas passes between the cylinder in the plant and the cylinder in the mint or the balloon in the zoo.",),
    tail=("Take the molar gas constant to be R = {R} J/(mol·K).",
          "The amount of gas in a vessel is fixed once its compression has begun."),
    anchor="The gas is compressed, and the work done on it found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A cylinder fitted with a piston stands in a mint and a gas balloon stands in a zoo.",
    scene_values_text="Before any session, the gas amount of the cylinder in the mint was {same} mol and the gas amount of the balloon in the zoo was {diff} mol; the reserve amount of the cylinder in the mint was {same_d2} mol and the reserve amount of the balloon in the zoo was {diff_d2} mol.",
    scene_values=((0.65, 0.95), (1.1, 0.7)),
    posture=_posture("standing", "A cylinder fitted with a piston stands in a plant", "A cylinder fitted with a piston stands in a mint",
                     "a gas balloon stands in a zoo"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How much work is done on the gas in the cylinder in the plant during the compression?",
    state_question="What is the gas amount of the cylinder in the plant when the work is found?",
    state_prefix="The gas amount of the cylinder in the plant when the work is found is",
    scene_question="What is the gas amount of {obj} when the work is found?",
    scene_refs=("the cylinder in the mint", "the balloon in the zoo"),
    attr_of=("the gas amount of",), attr_noun=("gas amount",),
    lo=0.06, hi=0.44, pattern="0.0d",
    widened=(0.01, 20.0, "the adiabatic work of an ideal gas is proportional to any positive amount"),
    r_premises=("the gas amount of the cylinder in the plant", "changes only when more of the same gas at the same temperature is let into that vessel or some of it is let out"),
    d0_physics="The other cylinder and the balloon hold gas of their own and exchange none with the cylinder in the plant.",
    d0_premises=("No gas passes between the cylinder in the plant and the cylinder in the mint or the balloon in the zoo",),
    a16=("T2", "A heating exercise ends at a temperature of {v} K."),
    a01_number="The plant's mould rack is numbered 37.",
    a01_text="The plant has a soot-dark roof.",
    other="A pump in a workshop across town does {v} {u} of work per stroke.",
    incompatible="A lamp over the plant door is rated at {v} {u}.",
    reference="A work figure printed on an engine chart is {v} {u}.",
    ref_name="the work figure on the engine chart",
    target_name="the work done on the gas",
    quoted="A thermodynamics primer quotes the figure {v} {u} in an example.",
    suggested="A fitter suggests that the answer is {v} {u}.",
    d2=D2(
        "reserve_amount", "mol", (2.5, 3.0), ("the reserve amount of",), ("reserve amount",),
        ("The side bottle stays shut off from the cylinder, so its gas is never compressed and the work done on the gas under the "
         "piston is unchanged."),
        ("held in a side bottle clamped to it behind a closed tap", "with its tap to the cylinder kept closed"),
        "What is the reserve amount of the cylinder in the plant when the work is found?",
        "The reserve amount of the cylinder in the plant when the work is found is",
        bounds=((0.5, 50.0), (0.5, 50.0)), bound_reason="a small side bottle of gas",
        scene=((2.2, 1.8), (2.7, 3.3)),
    ),
    scene_bounds=((0.01, 20.0), (0.01, 20.0)), scene_bound_reason="a positive amount of gas",
)

_sc(
    "S641", refs=("the seat in the salon", "the seat in the bakery", "the cage in the bank"),
    opener="Everything described here happens in one market town.",
    head=(
        "A seat, a light platform, hangs from the lower end of a coil spring in a salon, and iron weights lie flat on it.",
        "The spring obeys Hooke's law with the stiffness k = {k} N/m and never goes slack, and its mass is {ms} kg.",
        "Before any session, the carried payload of the seat in the salon, the total mass of the weights on it, was {ml} kg.",
    ),
    link=(
        "Each carried payload here changes only when a further iron weight is laid on that carrier or one is lifted off it.",
        "Before any session, the support mass of the seat in the salon, the mass of the rigid beam to which the upper end of its spring is fixed, was {d2} kg, and this support mass changes only when steel plates are bolted to that beam or off it, with the beam held rigid throughout.",
    ),
    isolation=("Neither the seat in the bakery nor the cage in the bank touches the seat in the salon or its spring.",),
    tail=("The spring is stretched uniformly along its length while the seat moves, so that the turn at a chosen fraction of the length moves with the same fraction of the speed of the seat.",
          "The seat is light beside the weights, and it moves only up and down, with a small amplitude, in still air and with no friction."),
    anchor="The seat is set in motion, and the period of its oscillation measured, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(3, 4),
    scene="A seat hangs from a spring in a bakery and a small cage hangs from a spring in a bank, each carrying iron weights.",
    scene_values_text="Before any session, the carried payload of the seat in the bakery was {same} kg and the carried payload of the cage in the bank was {diff} kg; the support mass of the seat in the bakery was {same_d2} kg and the support mass of the cage in the bank was {diff_d2} kg.",
    scene_values=((0.52, 0.31), (0.44, 0.27)),
    posture=_posture("hanging", "hangs from the lower end of a coil spring in a salon", "A seat hangs from a spring in a bakery",
                     "a small cage hangs from a spring in a bank"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the period of the vertical oscillation of the seat in the salon with its weights?",
    state_question="What is the carried payload of the seat in the salon when the period is measured?",
    state_prefix="The carried payload of the seat in the salon when the period is measured is",
    scene_question="What is the carried payload of {obj} when the period is measured?",
    scene_refs=("the seat in the bakery", "the cage in the bank"),
    attr_of=("the carried payload of",), attr_noun=("carried payload",),
    lo=0.05, hi=0.24, pattern="0.0d",
    widened=(0.02, 5.0, "the spring never goes slack and the oscillation law holds for any load"),
    r_premises=("the carried payload of the seat in the salon", "changes only when a further iron weight is laid on that carrier or one is lifted off it"),
    d0_physics="The other seat and the cage hang from springs of their own and do not touch the seat in the salon.",
    d0_premises=("Neither the seat in the bakery nor the cage in the bank touches the seat in the salon or its spring",),
    a16=("meff", "An oscillation exercise uses a moving mass of {v} kg."),
    a01_number="The salon's mirror bay is numbered 37.",
    a01_text="The salon has a chequered floor.",
    other="A scale in a shop across town oscillates with a period of {v} {u}.",
    incompatible="A lamp in the salon window is rated at {v} {u}.",
    reference="A period printed on a spring maker's card is {v} {u}.",
    ref_name="the period on the spring maker's card",
    target_name="the period of the oscillation",
    quoted="A mechanics primer quotes the figure {v} {u} in an example.",
    suggested="A barber suggests that the answer is {v} {u}.",
    d2=D2(
        "support_mass", "kg", (1.5, 1.8), ("the support mass of",), ("support mass",),
        ("The beam is rigid and does not move, so its mass enters no equation of motion and the period is unchanged."),
        ("the rigid beam to which the upper end of its spring is fixed", "with the beam held rigid throughout"),
        "What is the support mass of the seat in the salon when the period is measured?",
        "The support mass of the seat in the salon when the period is measured is",
        bounds=((0.5, 50.0), (0.5, 50.0)), bound_reason="a beam that stays rigid",
        scene=((1.2, 1.6), (1.4, 1.1)),
    ),
    scene_bounds=((0.02, 5.0), (0.02, 5.0)), scene_bound_reason="a positive load",
)

# --- C and K --------------------------------------------------------------------------------------------------------------------

CK: dict[str, dict] = {
    "S596": {"C": _c("donor density of the germanium", "1/μm^3",
                     ("The germanium of the bar in the kit in the wing has {q}.",
                      "The germanium bar of the kit in the wing has been doped to {q}."),
                     "a donor density of {q}", "density", (2000.0, 3000.0, 8000.0), (4000.0, 6000.0),
                     "every donor in the germanium is ionised")},
    "S238": {"C": _c("density of the oil", "kg/m^3",
                     ("The oil in the meter in the stadium has {q}.",
                      "The oil in the meter in the stadium has been weighed and has {q}."),
                     "a density of {q}", "density", (780.0, 860.0, 930.0), (820.0, 900.0),
                     "The gap between them is filled with oil of viscosity")},
    "S326": {"C": _c("area of the diaphragm of the microphone", "cm^2",
                     ("The diaphragm of the microphone beside the speaker in the prison has {q}.",
                      "The microphone beside the speaker in the prison has a diaphragm with {q}."),
                     "an area of {q}", "area", (1.8, 2.8, 4.4), (2.3, 3.6),
                     "a microphone on the ground")},
    "S51": {"C": _c("initial volume of the gas", "L",
                    ("The gas in the cylinder in the plant starts with {q}.",
                     "Before its compression the gas in the cylinder in the plant has {q}."),
                    "a volume of {q}", "volume", (10.0, 17.0, 24.0), (12.0, 19.0),
                    "The gas is compressed slowly and adiabatically")},
}
# the v1 compression-ratio limit is dimensionless and printed bare (A12 addendum 8); five study values per instance, all past
# the stated ratio by at least the margin, and two held-out values
CK["S51"]["K"] = _k("compression limit of the piston", "1",
                    ("The piston of the cylinder in the plant has a mechanical stop that allows a compression ratio of at most {q}.",
                     "The piston of the cylinder in the plant can be pushed in only until the compression ratio reaches {q}."),
                    "{q}", "ratio", ((12.0, 15.0, 20.0, 25.0, 40.0), (11.0, 14.0, 18.0, 23.0, 30.0)),
                    ((13.0, 18.0), (16.0, 28.0)), "The gas is compressed slowly and adiabatically")
CK["S51"]["K"].update(
    kout=None, kout_reason=("With a limit below the stated compression ratio the gas could not be compressed to that ratio, so the "
                            "question would describe a compression that the piston cannot make (v1 gives the same reason)."))
# 13 and 15 templated tokens with "a donor density of 2000 1/μm³" (llama; qwen)
_LONG = ("a donor density that the notes about this kit do not give anywhere",
         "a donor density whose value is not stated anywhere in the notes on this kit")
CK["S596"]["C"]["n_stems"] = (*stems("density"), *stems("donor density"), *_LONG)  # long ones for the four-digit values
K_BOUNDARY = {"S51": "r"}  # the node at which the K predicate (r < q) flips
NEW_K: dict = {}

NO_C = {
    "S654": "Every stated quantity survives in the photon energy; nothing enters a relation and then cancels.",
    "S658": "Every stated quantity survives in the electron energy; nothing enters a relation and then cancels.",
    "S653": ("The source intensity would cancel out of the fraction, but it is no quantity of the base problem and v1 has no C "
             "cell."),
    "S577": "Every stated quantity enters the count; the proton mass enters only through the number of protons.",
    "S393": "The current follows from the emfs and resistances alone; nothing enters and cancels (v1 has no C cell).",
    "S641": "Every stated quantity enters the period; gravity only shifts the equilibrium and is not an input.",
}
NO_K = {
    "S654": "Compton scattering by a free electron holds at every angle; no quantity switches the law (v1 has no K cell).",
    "S658": "No quantity selects another exact law at any distance of the screen (v1 has no K cell).",
    "S653": "The narrow-beam law holds at every thickness (v1 has no K cell).",
    "S577": "A core that is not small beside the distance has no closed-form law (v1 has no K cell).",
    "S596": "Saturation of the magnet has no exact form in the stated quantities (v1 has no K cell).",
    "S238": "The power after the onset of vortices has no simple law, so there is no definite outside-regime answer (v1 removed K).",
    "S393": "The physics does not switch law at any value of the stated quantities (v1 has no K cell).",
    "S326": "No quantity with a threshold changes the law (v1 has no K cell).",
    "S641": "The spring never goes slack at any load, so no quantity selects another law (v1 has no K cell).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    "S654": (("arm", "in", "basement"), ("arm", "in", "facility"), ("boom", "in", "department")),
    "S658": (("screen", "in", "village"), ("screen", "in", "tavern"), ("film", "in", "monastery")),
    "S653": (("shield", "in", "fort"), ("shield", "in", "convent"), ("filter", "in", "shrine")),
    "S577": (("monitor", "in", "market"), ("monitor", "in", "museum"), ("gauge", "in", "cinema")),
    "S596": (("kit", "in", "wing"), ("kit", "in", "refinery"), ("magnet", "in", "suite")),
    "S238": (("meter", "in", "stadium"), ("meter", "in", "motel"), ("drill", "in", "lodge")),
    "S393": (("pack", "in", "caravan"), ("pack", "in", "hostel"), ("torch", "in", "foyer")),
    "S326": (("speaker", "in", "prison"), ("speaker", "in", "arsenal"), ("whistle", "in", "embassy")),
    "S51": (("cylinder", "in", "plant"), ("cylinder", "in", "mint"), ("balloon", "in", "zoo")),
    "S641": (("seat", "in", "salon"), ("seat", "in", "bakery"), ("cage", "in", "bank")),
}
MOVER_VERBS: dict = {}
