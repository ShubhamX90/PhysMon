"""Scale-up batch 11: text layer of S463 S659 S254 S531 S383 S394 S221 S384 S413 S568 (FIRST_USE and CHECK_LATER mixed).

The physics (graph, inputs, golds) is the m500_v1 one, loaded from the spec module named in each structure's v1 admission
record; only the text layer is new. The layout is that of `b01`. Nothing here edits a pilot or v1 module.

F5 (formulas): the v1 base texts of S254 (the absorption factor), S531 (the intensity over a sphere and the decibel
definition) and S659 (the inverse-square product and the half-value power law) write standard formulas; they are not
restated and their markers are registered in `p5d_spec.STANDARD_FORMULA_MARKERS`. The laws named in words, definitions
(half-value layer, reference intensity), constants and idealisations stay.

C: the v1 cancelling quantity of S394 S221 S413. One value moved from v1 so that the values of the quantity have one digit
shape: S394 resistance 68, 330, 680 ohm to 120, 330, 680. K: none of the ten has a v1 conditional quantity, so there is no
K and no K_out (v1 reasons in `NO_K`).

Study-value windows are at least 3 times wide except S531 (both instances) and S383 instance 1; each reason is written at
its entry (A12 addendum 16).
"""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import display_units as _display_units  # noqa: F401  (registers units)
from physmon.benchmark.v3.batch_specs.b01 import _c
from physmon.benchmark.v3.p5d_spec import D2, SC, dests_of

BATCH_ID = "batch_11"
IDS = ("S463", "S659", "S254", "S531", "S383", "S394", "S221", "S384", "S413", "S568")
V1_SPEC_MODULE = {"S463": "roles_m250p4_b07", "S659": "roles_m250p4_b26", "S254": "roles_m250r3n_extra",
                  "S531": "roles_m250p4_b14", "S383": "roles_m250p3_rel", "S394": "roles_m250p3_circ",
                  "S221": "roles_m250r3n_thermo", "S384": "roles_m250p3_rel", "S413": "roles_m250p4_b02",
                  "S568": "roles_m250p4_b17"}
UNIT_CHANGES: dict[str, tuple] = {}
NO_F5 = "No standard formula is stated in this base text."
SPECS: dict[str, SC] = {}
FORMULAS: dict[str, tuple] = {sid: () for sid in IDS}


def _posture(target: str, same: str, diff: str) -> tuple:
    return (("located", target), ("located", same), ("located", diff))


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
    "S463", refs=("the cuvette in the mart", "the phial in the dell", "the burette in the aisle"),
    opener="Everything described here belongs to one polarimetry team.",
    head=(
        "A cuvette of sugar solution with plane end windows is set up in a mart, in a beam of linearly polarised light of power {P0} mW, and the beam goes on through an ideal analyser.",
        "The solution turns the plane of polarisation steadily, in the same sense all along the beam, through {r} degrees per centimetre of solution.",
        "Before any session, the sample path of the cuvette in the mart, the length of solution that its beam crosses, was {L} cm.",
        "The transmission axis of the analyser is parallel to the plane of polarisation of the light that enters the solution.",
    ),
    link=(
        "Each sample path here changes only when a further section of the same solution is joined into that vessel in line with its beam, or a section of it is taken out.",
        "Before any session, the glass width of the cuvette in the mart, the distance across it from the outer face of one side wall to the outer face of the other, was {d2} cm, and this glass width changes only when a coat of glass is fused onto its side walls or ground off them, clear of its windows.",
    ),
    isolation=(
        "Neither the phial in the dell nor the burette in the aisle lies in the beam that crosses the cuvette in the mart.",
    ),
    tail=(
        "The windows, the solution and the analyser lose no light except what the analyser blocks, and reflection at the windows is ignored.",
    ),
    anchor="The beam is switched on, and the power that passes the analyser found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 4),
    scene="A phial is set up in a dell and a burette is set up in an aisle, each with a beam and an analyser of its own.",
    scene_values_text="Before any session, the sample path of the phial in the dell was {same} cm and the sample path of the burette in the aisle was {diff} cm; the glass width of the phial in the dell was {same_d2} cm and the glass width of the burette in the aisle was {diff_d2} cm.",
    scene_values=((10.5, 14.5), (9.5, 13.5)),
    posture=_posture("is set up in a mart", "A phial is set up in a dell", "a burette is set up in an aisle"),
    valid=lambda v: v["x"] > 0 and v["r"] * v["x"] < 90.0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What power passes the analyser behind the cuvette in the mart?",
    state_question="What is the sample path of the cuvette in the mart when the beam is switched on?",
    state_prefix="The sample path of the cuvette in the mart when the beam is switched on is",
    scene_question="What is the sample path of {obj} when the beam in the mart is switched on?",
    scene_refs=("the phial in the dell", "the burette in the aisle"),
    attr_of=("the sample path of",), attr_noun=("sample path",),
    lo=2.1, hi=7.4, pattern="d.d",  # 3.5x; above about 2 cm the power moves by at least 3%, below 8 cm a removal stays positive
    widened=(0.4, 40.0, "the rotation is proportional to the path at every positive length while the angle stays below 90 degrees"),
    r_premises=("the sample path of the cuvette in the mart", "changes only when a further section of the same solution is joined into that vessel"),
    d0_physics="The phial and the burette have beams and analysers of their own.",
    d0_premises=("Neither the phial in the dell nor the burette in the aisle lies in the beam that crosses the cuvette in the mart",),
    a16=("ang", "An optics exercise gives a rotation of {v} deg."),
    a01_number="The team's filter drawer is numbered 37.",
    a01_text="The team has a brass umbrella stand.",
    other="A polarimeter studied at a laboratory across town passes {v} {u}.",
    incompatible="A lamp by the filter drawer flickers at {v} {u}.",
    reference="A power printed in an optics workbook is {v} {u}.",
    ref_name="the power in the optics workbook",
    target_name="the power that passes the analyser",
    quoted="A polarisation primer quotes the figure {v} {u} in an example.",
    suggested="A team member suggests that the answer is {v} {u}.",
    d2=_d2("glass_width", "cm", (17.2, 16.4), "glass width",
           "The width of the glass across the cuvette changes neither the path through the solution nor the analyser.",
           ("the distance across it from the outer face of one side wall to the outer face of the other", "changes only when a coat of glass is fused onto its side walls or ground off them"),
           "the cuvette in the mart", "when the beam is switched on", (8.0, 100.0), "a width of a vessel that holds the beam",
           ((15.6, 12.4), (18.2, 11.6))),
    scene_bounds=((0.4, 40.0), (0.4, 40.0)), scene_bound_reason="a positive path with a rotation below 90 degrees",
)

_sc(
    "S659", refs=("the seed in the wood", "the grain in the tarn", "the kernel in the mere"),
    base_notes=("The product of the inverse-square factor and the half-value power, a standard formula, is not written; the two laws are named in words.",),
    opener="Everything described here belongs to one dosimetry team.",
    head=(
        "A small gamma seed, which acts as a point source, is set up in a wood inside a large water tank, on a straight catheter that runs from a fixed detector away from it.",
        "Without attenuation the dose rate would be {Dr0} Gy/h at a reference distance of {r0} cm from the seed, and it would fall off with the inverse square of the distance.",
        "The half-value layer of water for these photons, the thickness that stops half of them, is {hvl} cm, and photons scattered in the water are neglected.",
        "Before any session, the dwell offset of the seed in the wood, its distance from the detector when it rests to be read, was {r} cm.",
    ),
    link=(
        "Each dwell offset here changes only when the stepper of that source is reprogrammed to rest it farther from its detector or nearer to it.",
        "Before any session, the guide length of the seed in the wood, the length of the short rigid tube that holds the catheter at the stepper end, was {d2} cm, and this guide length changes only when that rigid tube is exchanged for a longer or a shorter one.",
    ),
    isolation=(
        "Neither the grain in the tarn nor the kernel in the mere sends any of its photons to the detector of the seed in the wood.",
    ),
    tail=(
        "The water is uniform and extends far beyond the detector, and the dose given while the seed travels is neglected.",
    ),
    anchor="The seed is driven out, and the dose rate at the detector read, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A grain is set up in a tarn and a kernel is set up in a mere, each on a catheter with a stepper and a detector of its own.",
    scene_values_text="Before any session, the dwell offset of the grain in the tarn was {same} cm and the dwell offset of the kernel in the mere was {diff} cm; the guide length of the grain in the tarn was {same_d2} cm and the guide length of the kernel in the mere was {diff_d2} cm.",
    scene_values=((2.2, 4.4), (4.1, 2.1)),
    posture=_posture("is set up in a wood", "A grain is set up in a tarn", "a kernel is set up in a mere"),
    valid=lambda v: v["x"] >= 0.4 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the dose rate at the detector with the seed in the wood at rest?",
    state_question="What is the dwell offset of the seed in the wood when the dose rate is read?",
    state_prefix="The dwell offset of the seed in the wood when the dose rate is read is",
    scene_question="What is the dwell offset of {obj} when the dose rate in the wood is read?",
    scene_refs=("the grain in the tarn", "the kernel in the mere"),
    attr_of=("the dwell offset of",), attr_noun=("dwell offset",),
    lo=0.3, hi=1.8, pattern="d.d",  # 6x; 2.5 cm (instance 1) less 1.8 cm keeps the seed 7 mm from the detector
    widened=(0.4, 30.0, "the point-source law with exponential attenuation holds at every distance from a few millimetres up"),
    r_premises=("the dwell offset of the seed in the wood", "changes only when the stepper of that source is reprogrammed"),
    d0_physics="The grain and the kernel have catheters, steppers and detectors of their own.",
    d0_premises=("Neither the grain in the tarn nor the kernel in the mere sends any of its photons to the detector of the seed in the wood",),
    a16=("at", "A shielding exercise gives a transmitted fraction of {v}."),
    a01_number="The team's badge shelf is numbered 37.",
    a01_text="The team has a woven doormat.",
    other="A source studied at a clinic across town gives a dose rate of {v} {u}.",
    incompatible="A lamp by the badge shelf is rated at {v} {u}.",
    reference="A dose rate printed in a dosimetry handbook is {v} {u}.",
    ref_name="the dose rate in the dosimetry handbook",
    target_name="the dose rate at the detector",
    quoted="A brachytherapy primer quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=_d2("guide_length", "cm", (7.5, 9.0), "guide length",
           "A rigid tube at the stepper end moves neither the dwell position nor the detector.",
           ("the length of the short rigid tube that holds the catheter at the stepper end", "changes only when that rigid tube is exchanged for a longer or a shorter one"),
           "the seed in the wood", "when the dose rate is read", (2.0, 50.0), "a short rigid tube longer than any change",
           ((8.5, 6.5), (9.5, 7.0))),
    scene_bounds=((0.4, 30.0), (0.4, 30.0)), scene_bound_reason="a distance from a few millimetres up",
)

_sc(
    "S254", refs=("the siren on the shore", "the hooter on the coast", "the klaxon on the peak"),
    base_notes=("The exponential absorption factor is not written as a formula; the coefficient is stated.",),
    opener="Everything described here belongs to one acoustics club.",
    head=(
        "A siren on a tall mast is set up on a shore and radiates {P} W of sound uniformly in all directions, high above the ground, so that nothing reflects the sound.",
        "The air is still and absorbs the sound: besides spreading, the intensity of the outgoing wave falls off exponentially with the length of its path, with a coefficient of {alpha} per metre.",
        "Before any session, the observer standoff of the siren on the shore, the distance from it at which its observer stands, was {r} m.",
    ),
    link=(
        "Each observer standoff here changes only when the observer of that device walks farther from its mast or back toward it.",
        "Before any session, the enclosure perimeter of the siren on the shore, the distance round the open wire enclosure at the foot of its mast, was {d2} m, and this enclosure perimeter changes only when that wire enclosure is rebuilt wider or narrower.",
    ),
    isolation=(
        "Neither the hooter on the coast nor the klaxon on the peak sounds while the siren on the shore is heard.",
    ),
    tail=(
        "The wire enclosure neither blocks nor reflects the sound.",
    ),
    anchor="The siren is sounded, and the intensity at its observer found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A hooter is set up on a coast and a klaxon is set up on a peak, each on a mast with an observer of its own.",
    scene_values_text="Before any session, the observer standoff of the hooter on the coast was {same} m and the observer standoff of the klaxon on the peak was {diff} m; the enclosure perimeter of the hooter on the coast was {same_d2} m and the enclosure perimeter of the klaxon on the peak was {diff_d2} m.",
    scene_values=((52.0, 80.0), (74.0, 49.0)),
    posture=_posture("is set up on a shore", "A hooter is set up on a coast", "a klaxon is set up on a peak"),
    valid=lambda v: v["x"] >= 5.0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What sound intensity does the observer of the siren on the shore receive?",
    state_question="What is the observer standoff of the siren on the shore when the siren is sounded?",
    state_prefix="The observer standoff of the siren on the shore when the siren is sounded is",
    scene_question="What is the observer standoff of {obj} when the siren on the shore is sounded?",
    scene_refs=("the hooter on the coast", "the klaxon on the peak"),
    attr_of=("the observer standoff of",), attr_noun=("observer standoff",),
    lo=11.0, hi=38.0, pattern="dd",  # 3.5x; 45 m (instance 1) less 38 m keeps the observer 7 m from the mast
    widened=(5.0, 500.0, "the spreading and absorption laws of a point source hold at every distance of several metres and more"),
    r_premises=("the observer standoff of the siren on the shore", "changes only when the observer of that device walks farther from its mast or back toward it"),
    d0_physics="The hooter and the klaxon have observers of their own and are silent while this siren is heard.",
    d0_premises=("Neither the hooter on the coast nor the klaxon on the peak sounds while the siren on the shore is heard",),
    a16=("I0", "An acoustics exercise gives an unabsorbed intensity of {v} W/m²."),
    a01_number="The club's megaphone locker is numbered 37.",
    a01_text="The club has a slate noticeboard.",
    other="A siren studied at a laboratory across town delivers {v} {u}.",
    incompatible="A clock by the megaphone locker ticks at {v} {u}.",
    reference="An intensity printed in an acoustics table is {v} {u}.",
    ref_name="the intensity in the acoustics table",
    target_name="the sound intensity at the observer",
    quoted="A sound primer quotes the figure {v} {u} in an example.",
    suggested="A club member suggests that the answer is {v} {u}.",
    d2=_d2("enclosure_perimeter", "m", (150.0, 180.0), "enclosure perimeter",
           "An open wire enclosure at the foot of the mast neither blocks nor reflects the sound and moves neither mast nor observer.",
           ("the distance round the open wire enclosure at the foot of its mast", "changes only when that wire enclosure is rebuilt wider or narrower"),
           "the siren on the shore", "when the siren is sounded", (10.0, 2000.0), "a positive distance round an enclosure",
           ((160.0, 200.0), (170.0, 140.0))),
    scene_bounds=((5.0, 500.0), (5.0, 500.0)), scene_bound_reason="a distance of several metres or more",
)

_sc(
    "S531", refs=("the tweeter in the venue", "the woofer in the acre", "the buzzer in the green"),
    base_notes=("The intensity over the area of a sphere and the logarithmic definition of the level, standard formulas, are not written; the reference intensity is stated.",),
    opener="Everything described here belongs to one hearing science team.",
    head=(
        "A small loudspeaker, a tweeter, hangs in a venue far from every wall, floor and ceiling, and radiates a steady acoustic power of {P} W equally in all directions.",
        "The air absorbs none of the sound, and no reflected sound reaches its microphone, which is level with it.",
        "Before any session, the listening range of the tweeter in the venue, the distance from it to its microphone, was {r} m.",
        "Intensity levels are in decibels with the reference intensity {I0} W/m².",
    ),
    link=(
        "Each listening range here changes only when the microphone of that device is moved straight out from it or straight back toward it.",
        "Before any session, the wiring run of the tweeter in the venue, the length of cable from its amplifier to it, was {d2} m, and this wiring run changes only when slack cable is spliced into that cable at the amplifier end or cut out of it there.",
    ),
    isolation=(
        "Neither the woofer in the acre nor the buzzer in the green sounds while the tweeter in the venue is on.",
    ),
    tail=(
        "The acoustic power does not depend on the cable.",
    ),
    anchor="The tweeter is switched on, and the level at its microphone read, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 3),
    scene="A woofer hangs in an acre and a buzzer hangs in a green, each with a microphone of its own.",
    scene_values_text="Before any session, the listening range of the woofer in the acre was {same} m and the listening range of the buzzer in the green was {diff} m; the wiring run of the woofer in the acre was {same_d2} m and the wiring run of the buzzer in the green was {diff_d2} m.",
    scene_values=((3.2, 4.4), (2.6, 3.6)),
    posture=_posture("hangs in a venue", "A woofer hangs in an acre", "a buzzer hangs in a green"),
    valid=lambda v: v["x"] >= 0.2 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What intensity level does the microphone of the tweeter in the venue read?",
    state_question="What is the listening range of the tweeter in the venue when the level is read?",
    state_prefix="The listening range of the tweeter in the venue when the level is read is",
    scene_question="What is the listening range of {obj} when the level in the venue is read?",
    scene_refs=("the woofer in the acre", "the buzzer in the green"),
    attr_of=("the listening range of",), attr_noun=("listening range",),
    # 2.4x and 2.5x: a level near 87 dB moves by 3% only when the range changes by about a third, and a removal must leave the
    # microphone at a distance from a loudspeaker of 1.8 or 2.5 m (both directions kept)
    lo=0.63, hi=2.2, pattern="0.00d", range_i=((0.9, 2.2), (0.63, 1.57)),
    widened=(0.2, 50.0, "the free-field point-source law holds at every distance that is large against the small loudspeaker"),
    r_premises=("the listening range of the tweeter in the venue", "changes only when the microphone of that device is moved straight out from it or straight back toward it"),
    d0_physics="The woofer and the buzzer have microphones of their own and are silent while this tweeter is on.",
    d0_premises=("Neither the woofer in the acre nor the buzzer in the green sounds while the tweeter in the venue is on",),
    a16=("I", "An acoustics exercise gives an intensity of {v} W/m²."),
    a01_number="The team's stopwatch box is numbered 37.",
    a01_text="The team has a felt pennant.",
    other="A loudspeaker studied at a laboratory across town is read at {v} {u}.",
    incompatible="A ruler by the stopwatch box is {v} {u} long.",
    reference="A level printed in a hearing handbook is {v} {u}.",
    ref_name="the level in the hearing handbook",
    target_name="the intensity level at the microphone",
    quoted="A decibel primer quotes the figure {v} {u} in an example.",
    suggested="A student suggests that the answer is {v} {u}.",
    d2=_d2("wiring_run", "m", (14.0, 11.0), "wiring run",
           "The stated acoustic power does not depend on the cable, and slack cable at the amplifier end moves neither loudspeaker nor microphone.",
           ("the length of cable from its amplifier to it", "changes only when slack cable is spliced into that cable at the amplifier end or cut out of it there"),
           "the tweeter in the venue", "when the level is read", (3.0, 500.0), "a positive length of cable",
           ((17.0, 12.0), (9.5, 16.0))),
    scene_bounds=((0.2, 50.0), (0.2, 50.0)), scene_bound_reason="a distance large against the loudspeaker",
)

_sc(
    "S383", refs=("the absorber on the step", "the attenuator on the mesa", "the stopper on the site"),
    opener="Everything described here belongs to one accelerator physics team.",
    head=(
        "A beam of protons of kinetic energy {T0} MeV travels in vacuum and passes through a plastic absorber that stands on a step, perpendicular to the beam.",
        "Before any session, the plastic traverse of the absorber on the step, the length of plastic that each proton crosses in it, was {x} mm.",
        "In this plastic each proton loses kinetic energy at a constant rate of {dE} MeV in every {ell} mm of its path, and keeps its direction.",
        "After the absorber the protons travel in vacuum along a straight drift path of length {Ld} m to a counter, with no further loss of energy.",
    ),
    link=(
        "Each plastic traverse here changes only when a further sheet of the same plastic is set directly behind that body or a sheet of it is removed.",
        "Before any session, the bolt span of the absorber on the step, the distance between the outermost bolts of its holding frame, was {d2} mm, and this bolt span changes only when the bolts of that frame are moved farther apart or closer together.",
    ),
    isolation=(
        "Neither the attenuator on the mesa nor the stopper on the site stands in the beam that crosses the absorber on the step.",
    ),
    tail=(
        "The holding frame stays clear of the beam.",
        "Use relativistic mechanics, and take the rest energy of the proton to be {mc2} MeV and c = {c} km/s.",
    ),
    anchor="The beam is sent, and the time that a proton takes over the drift path found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="An attenuator stands on a mesa and a stopper stands on a site, each in a beam of its own.",
    scene_values_text="Before any session, the plastic traverse of the attenuator on the mesa was {same} mm and the plastic traverse of the stopper on the site was {diff} mm; the bolt span of the attenuator on the mesa was {same_d2} mm and the bolt span of the stopper on the site was {diff_d2} mm.",
    scene_values=((46.0, 58.0), (36.0, 52.0)),
    posture=_posture("stands on a step", "An attenuator stands on a mesa", "a stopper stands on a site"),
    valid=lambda v: v["x"] > 0 and v["T0"] - v["dE"] * v["x"] / v["ell"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How long does a proton take to cross the drift path behind the absorber on the step?",
    state_question="What is the plastic traverse of the absorber on the step when the beam is sent?",
    state_prefix="The plastic traverse of the absorber on the step when the beam is sent is",
    scene_question="What is the plastic traverse of {obj} when the beam on the step is sent?",
    scene_refs=("the attenuator on the mesa", "the stopper on the site"),
    attr_of=("the plastic traverse of",), attr_noun=("plastic traverse",),
    # instance 1 is 1.75x (16 to 28 mm): at 100 MeV the flight time moves by 3% only from about 16 mm up, and a removal must
    # stay below the 30 mm stated (both directions kept)
    lo=9.0, hi=35.0, pattern="dd", range_i=((10.0, 34.0), (14.0, 28.0)),
    widened=(0.5, 150.0, "the constant loss rate and the relativistic speed hold while the protons leave the plastic"),
    r_premises=("the plastic traverse of the absorber on the step", "changes only when a further sheet of the same plastic is set directly behind that body or a sheet of it is removed"),
    d0_physics="The attenuator and the stopper stand in beams of their own.",
    d0_premises=("Neither the attenuator on the mesa nor the stopper on the site stands in the beam that crosses the absorber on the step",),
    a16=("Tout", "A kinematics exercise gives a kinetic energy of {v} MeV."),
    a01_number="The team's cable tray is numbered 37.",
    a01_text="The team has a linen apron.",
    other="A counter studied at a laboratory across town times its protons at {v} {u}.",
    incompatible="A lamp by the cable tray is rated at {v} {u}.",
    reference="A flight time printed in an accelerator handbook is {v} {u}.",
    ref_name="the time in the accelerator handbook",
    target_name="the time that a proton takes over the drift path",
    quoted="A beam primer quotes the figure {v} {u} in an example.",
    suggested="A researcher suggests that the answer is {v} {u}.",
    d2=_d2("bolt_span", "mm", (150.0, 170.0), "bolt span",
           "The holding frame and its bolts stay clear of the beam; their spacing changes neither the plastic crossed nor the drift path.",
           ("the distance between the outermost bolts of its holding frame", "changes only when the bolts of that frame are moved farther apart or closer together"),
           "the absorber on the step", "when the beam is sent", (80.0, 1000.0), "bolts farther apart than the beam is wide",
           ((160.0, 190.0), (180.0, 140.0))),
    scene_bounds=((0.5, 150.0), (0.5, 150.0)), scene_bound_reason="a positive length of plastic",
)

_sc(
    "S394", refs=("the strobe in the shop", "the flashgun in the corner", "the igniter in the weir"),
    opener="Everything described here belongs to one circuits workshop.",
    head=(
        "A strobe circuit is set up in a shop: a first capacitor of capacitance {C1} μF is charged by a battery until the current stops, and is then disconnected from the battery.",
        "Before any session, the primary potential of the strobe in the shop, the emf of the battery that charges its first capacitor, was {V0} V.",
        "The first capacitor is next joined through a resistor to a second capacitor, of capacitance {C2} μF, that has no charge, and the charge flows until the current stops.",
    ),
    link=(
        "Each primary potential here changes only when further cells are joined in series with the battery of that device, facing the same way, or some of its cells are taken out.",
        "Before any session, the insulation voltage of the strobe in the shop, the largest voltage that the sleeving of its wires is made to bear and one that is never reached, was {d2} V, and this insulation voltage changes only when its wires are sleeved anew.",
    ),
    isolation=(
        "Neither the flashgun in the corner nor the igniter in the weir shares a battery, a capacitor or a wire with the strobe in the shop.",
    ),
    tail=(
        "The wires have no resistance, the capacitors have no leakage, and all the energy that the capacitors lose is released as heat in the resistor.",
    ),
    anchor="The joining is made, and the energy left stored in the two capacitors found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A flashgun is set up in a corner and an igniter is set up in a weir, each with a battery and capacitors of its own.",
    scene_values_text="Before any session, the primary potential of the flashgun in the corner was {same} V and the primary potential of the igniter in the weir was {diff} V; the insulation voltage of the flashgun in the corner was {same_d2} V and the insulation voltage of the igniter in the weir was {diff_d2} V.",
    scene_values=((14.0, 18.0), (16.0, 11.0)),
    posture=_posture("is set up in a shop", "A flashgun is set up in a corner", "an igniter is set up in a weir"),
    valid=lambda v: v["x"] > 0 and v["d2"] > v["x"] and v["same"] > 0 and v["diff"] > 0,
    question="How much energy is stored in the two capacitors of the strobe in the shop once the current has stopped?",
    state_question="What is the primary potential of the strobe in the shop when its first capacitor is charged?",
    state_prefix="The primary potential of the strobe in the shop when its first capacitor is charged is",
    scene_question="What is the primary potential of {obj} when the first capacitor in the shop is charged?",
    scene_refs=("the flashgun in the corner", "the igniter in the weir"),
    attr_of=("the primary potential of",), attr_noun=("primary potential",),
    lo=1.1, hi=7.4, pattern="d.d",
    widened=(0.5, 500.0, "linear capacitors share charge by the same law at every positive emf"),
    r_premises=("the primary potential of the strobe in the shop", "changes only when further cells are joined in series with the battery of that device"),
    d0_physics="The flashgun and the igniter have batteries and capacitors of their own.",
    d0_premises=("Neither the flashgun in the corner nor the igniter in the weir shares a battery, a capacitor or a wire with the strobe in the shop",),
    a16=("Q1", "A capacitance exercise gives a charge of {v} μC."),
    a01_number="The workshop's fuse drawer is numbered 37.",
    a01_text="The workshop has a painted stepladder.",
    other="A circuit studied at a laboratory across town stores {v} {u}.",
    incompatible="A lamp by the fuse drawer is rated at {v} {u}.",
    reference="An energy printed in an electronics workbook is {v} {u}.",
    ref_name="the energy in the electronics workbook",
    target_name="the energy stored in the two capacitors",
    quoted="A circuits primer quotes the figure {v} {u} in an example.",
    suggested="A member of the workshop suggests that the answer is {v} {u}.",
    d2=_d2("insulation_voltage", "V", (30.0, 36.0), "insulation voltage",
           "A rating of the sleeving is never applied; it changes neither the battery, the capacitors nor the energy.",
           ("the largest voltage that the sleeving of its wires is made to bear and one that is never reached", "changes only when its wires are sleeved anew"),
           "the strobe in the shop", "when its first capacitor is charged", (10.0, 5000.0), "a rating above any emf used",
           ((28.0, 34.0), (33.0, 26.0))),
    scene_bounds=((0.5, 500.0), (0.5, 500.0)), scene_bound_reason="a positive emf",
)

_sc(
    "S221", refs=("the retort on the ramp", "the canister on the stair", "the bellows on the verge"),
    opener="Everything described here belongs to one thermodynamics circle.",
    head=(
        "A retort closed by a movable piston is set up on a ramp and holds nitrogen, a diatomic ideal gas, at a temperature of {T1} K.",
        "Before any session, the nitrogen fill of the retort on the ramp, the amount of gas in the space closed by its piston, was {n} mol.",
        "The gas is heated slowly at constant pressure until its temperature is {T2} K.",
    ),
    link=(
        "Each nitrogen fill here changes only when more nitrogen at the same temperature is let into that vessel before heating, or some is let out.",
        "Before any session, the neon amount of the retort on the ramp, the amount of neon sealed in a hollow inside its piston, was {d2} mol, and this neon amount changes only when that hollow is opened and neon is pumped in or drawn off.",
    ),
    isolation=(
        "Neither the canister on the stair nor the bellows on the verge is joined by any pipe to the retort on the ramp.",
    ),
    tail=(
        "Over this range the translational and rotational motions of the molecules are fully excited and their vibrational motion is not excited.",
        "The hollow in the piston is thermally insulated, and the retort does not leak.",
        "Take the molar gas constant to be R = {R} J/(mol·K).",
    ),
    anchor="The gas is heated, and the heat that it takes in found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A canister is set up on a stair and a bellows is set up on a verge, each with nitrogen and a heater of its own.",
    scene_values_text="Before any session, the nitrogen fill of the canister on the stair was {same} mol and the nitrogen fill of the bellows on the verge was {diff} mol; the neon amount of the canister on the stair was {same_d2} mol and the neon amount of the bellows on the verge was {diff_d2} mol.",
    scene_values=((1.8, 2.6), (2.2, 1.7)),
    posture=_posture("is set up on a ramp", "A canister is set up on a stair", "a bellows is set up on a verge"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How much heat is supplied to the nitrogen of the retort on the ramp?",
    state_question="What is the nitrogen fill of the retort on the ramp when the gas is heated?",
    state_prefix="The nitrogen fill of the retort on the ramp when the gas is heated is",
    scene_question="What is the nitrogen fill of {obj} when the gas on the ramp is heated?",
    scene_refs=("the canister on the stair", "the bellows on the verge"),
    attr_of=("the nitrogen fill of",), attr_noun=("nitrogen fill",),
    lo=0.2, hi=1.3, pattern="d.d",
    widened=(0.05, 50.0, "the ideal-gas heat law holds for every positive amount of gas"),
    r_premises=("the nitrogen fill of the retort on the ramp", "changes only when more nitrogen at the same temperature is let into that vessel before heating"),
    d0_physics="The canister and the bellows hold gas of their own and are joined to the retort by no pipe.",
    d0_premises=("Neither the canister on the stair nor the bellows on the verge is joined by any pipe to the retort on the ramp",),
    a16=("dT", "A thermometry exercise gives a temperature rise of {v} K."),
    a01_number="The circle's valve cupboard is numbered 37.",
    a01_text="The circle has a pewter inkwell.",
    other="A gas studied at a laboratory across town takes in {v} {u}.",
    incompatible="A lamp by the valve cupboard is rated at {v} {u}.",
    reference="A heat printed in a thermodynamics workbook is {v} {u}.",
    ref_name="the heat in the thermodynamics workbook",
    target_name="the heat supplied to the nitrogen",
    quoted="A gas primer quotes the figure {v} {u} in an example.",
    suggested="A member of the circle suggests that the answer is {v} {u}.",
    d2=_d2("neon_amount", "mol", (3.4, 2.8), "neon amount",
           "Neon sealed in the insulated hollow of the piston is not the heated gas; it changes neither the heat nor the nitrogen.",
           ("the amount of neon sealed in a hollow inside its piston", "changes only when that hollow is opened and neon is pumped in or drawn off"),
           "the retort on the ramp", "when the gas is heated", (0.05, 100.0), "a positive amount of neon",
           ((3.1, 4.2), (3.7, 2.4))),
    scene_bounds=((0.05, 50.0), (0.05, 50.0)), scene_bound_reason="a positive amount of gas",
)

_sc(
    "S384", refs=("the lander in the fair", "the orbiter in the plain", "the voyager in the ford"),
    opener="Everything described here belongs to one spaceflight study group.",
    head=(
        "A launcher stands ready in a fair to bring a space probe, a lander, from rest, in an inertial frame far from every other body, to a speed of {b} times the speed of light.",
        "Before any session, the voyaging mass of the lander in the fair, the whole rest mass that is accelerated with it, was {m} kg.",
        "Only a fraction {eta} of the energy that the launcher draws from its supply ends up as kinetic energy of the probe, and the rest is lost as heat in the launcher.",
    ),
    link=(
        "Each voyaging mass here changes only when instruments are bolted to that craft before it leaves or some are unbolted from it.",
        "Before any session, the cradle weight of the lander in the fair, the mass of the empty cradle that stays behind on the ground, was {d2} kg, and this cradle weight changes only when that cradle is rebuilt heavier or lighter.",
    ),
    isolation=(
        "Neither the orbiter in the plain nor the voyager in the ford is driven by the launcher of the lander in the fair.",
    ),
    tail=(
        "The probe does not lose any of its mass.",
        "Use relativistic mechanics, and take c = {c} km/s.",
    ),
    anchor="The launch is made, and the energy that the launcher must draw found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="An orbiter waits in a plain and a voyager waits in a ford, each on a launcher of its own.",
    scene_values_text="Before any session, the voyaging mass of the orbiter in the plain was {same} kg and the voyaging mass of the voyager in the ford was {diff} kg; the cradle weight of the orbiter in the plain was {same_d2} kg and the cradle weight of the voyager in the ford was {diff_d2} kg.",
    scene_values=((920.0, 1420.0), (1250.0, 760.0)),
    posture=_posture("stands ready in a fair", "An orbiter waits in a plain", "a voyager waits in a ford"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="How much energy must the launcher of the lander in the fair draw from its supply?",
    state_question="What is the voyaging mass of the lander in the fair when the launch is made?",
    state_prefix="The voyaging mass of the lander in the fair when the launch is made is",
    scene_question="What is the voyaging mass of {obj} when the launch in the fair is made?",
    scene_refs=("the orbiter in the plain", "the voyager in the ford"),
    attr_of=("the voyaging mass of",), attr_noun=("voyaging mass",),
    lo=110.0, hi=680.0, pattern="ddd",
    widened=(50.0, 20000.0, "the relativistic kinetic energy is proportional to every positive rest mass"),
    r_premises=("the voyaging mass of the lander in the fair", "changes only when instruments are bolted to that craft before it leaves or some are unbolted from it"),
    d0_physics="The orbiter and the voyager have launchers of their own.",
    d0_premises=("Neither the orbiter in the plain nor the voyager in the ford is driven by the launcher of the lander in the fair",),
    a16=("gam", "A relativity exercise gives a Lorentz factor of {v}."),
    a01_number="The group's model cabinet is numbered 37.",
    a01_text="The group has a walnut globe stand.",
    other="A launcher studied by an agency across town draws {v} {u}.",
    incompatible="A lamp by the model cabinet is rated at {v} {u}.",
    reference="An energy printed in a spaceflight almanac is {v} {u}.",
    ref_name="the energy in the spaceflight almanac",
    target_name="the energy that the launcher must draw",
    quoted="A rocketry primer quotes the figure {v} {u} in an example.",
    suggested="A member of the group suggests that the answer is {v} {u}.",
    d2=_d2("cradle_weight", "kg", (1500.0, 1800.0), "cradle weight",
           "The cradle stays on the ground and is not accelerated; its mass changes neither the probe nor the energy drawn.",
           ("the mass of the empty cradle that stays behind on the ground", "changes only when that cradle is rebuilt heavier or lighter"),
           "the lander in the fair", "when the launch is made", (100.0, 100000.0), "a positive mass of a cradle",
           ((1700.0, 2100.0), (1600.0, 1900.0))),
    scene_bounds=((50.0, 20000.0), (50.0, 20000.0)), scene_bound_reason="a positive rest mass",
)

_sc(
    "S413", refs=("the arch on the spit", "the hoop on the cape", "the conductor on the trail"),
    opener="Everything described here belongs to one magnetism study circle.",
    head=(
        "A flexible metal wire, bent as an arch, is held in shape by a plastic support on a spit: its middle part is a semicircle of arc length {s} cm, and two straight leads of equal length run on from its ends, parallel to each other and at right angles to the diameter of the semicircle.",
        "Before any session, the electron flow of the arch on the spit, the steady current of electrons that its wire carries, was {I} A.",
        "A steady uniform magnetic field of {B} mT, perpendicular to the plane of the wire, acts on the whole of the wire, leads included.",
    ),
    link=(
        "Each electron flow here changes only when the supply of that wire is turned up or down.",
        "Before any session, the trickle current of the arch on the spit, the current in a heating strip of its own under the foot of its support, was {d2} A, and this trickle current changes only when the dial of that strip's own supply is turned.",
    ),
    isolation=(
        "Neither the hoop on the cape nor the conductor on the trail shares a supply with the arch on the spit or lies near its field.",
    ),
    tail=(
        "The wires that bring the current to the free ends of the leads lie outside the field and are not counted as part of this wire.",
        "The heating strip lies outside the field and far from the wire, and exerts no force on it.",
    ),
    anchor="The field is applied, and the net force on the whole wire found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(2, 3),
    scene="A hoop is held on a cape and a conductor is held on a trail, each with a supply and a field of its own.",
    scene_values_text="Before any session, the electron flow of the hoop on the cape was {same} A, and the electron flow of the conductor on the trail was {diff} A; the trickle current of the hoop on the cape was {same_d2} A, and the trickle current of the conductor on the trail was {diff_d2} A.",
    scene_values=((9.5, 13.5), (14.5, 10.5)),
    posture=_posture("by a plastic support on a spit", "A hoop is held on a cape", "a conductor is held on a trail"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="What is the magnitude of the net magnetic force on the whole wire of the arch on the spit?",
    state_question="What is the electron flow of the arch on the spit when the field is applied?",
    state_prefix="The electron flow of the arch on the spit when the field is applied is",
    scene_question="What is the electron flow of {obj} when the field on the spit is applied?",
    scene_refs=("the hoop on the cape", "the conductor on the trail"),
    attr_of=("the electron flow of",), attr_noun=("electron flow",),
    body_b="{dest} had {its} {noun} [increased|reduced] by {q}",  # "had 2.5 A added" reads as "a a" to the linter
    lo=1.1, hi=7.4, pattern="d.d",
    widened=(0.2, 100.0, "the force on a current in a uniform field is proportional to every positive current"),
    r_premises=("the electron flow of the arch on the spit", "changes only when the supply of that wire is turned up or down"),
    d0_physics="The hoop and the conductor have supplies and fields of their own.",
    d0_premises=("Neither the hoop on the cape nor the conductor on the trail shares a supply with the arch on the spit or lies near its field",),
    a16=("a", "A geometry exercise gives a radius of {v} cm."),
    a01_number="The circle's compass case is numbered 37.",
    a01_text="The circle has a cork pinboard.",
    other="A wire studied at a laboratory across town feels a force of {v} {u}.",
    incompatible="A lamp by the compass case is rated at {v} {u}.",
    reference="A force printed in a magnetism casebook is {v} {u}.",
    ref_name="the force in the magnetism casebook",
    target_name="the net magnetic force on the whole wire",
    quoted="A field primer quotes the figure {v} {u} in an example.",
    suggested="A member of the circle suggests that the answer is {v} {u}.",
    d2=_d2("trickle_current", "A", (15.5, 17.5), "trickle current",
           "The heating strip has its own supply, lies outside the field and exerts no force on the wire.",
           ("the current in a heating strip of its own under the foot of its support", "changes only when the dial of that strip's own supply is turned"),
           "the arch on the spit", "when the field is applied", (0.5, 100.0), "a positive current in a strip",
           ((16.5, 19.5), (18.5, 12.5))),
    scene_bounds=((0.2, 100.0), (0.2, 100.0)), scene_bound_reason="a positive current",
)

_sc(
    "S568", refs=("the cask in the siding", "the casket in the scrub", "the keg in the hedge"),
    opener="Everything described here belongs to one radiation protection team.",
    head=(
        "A hollow lead cask in a siding holds at its centre a sealed cobalt-sixty point source whose activity stays at {A} MBq throughout today's session.",
        "Without any lead, the dose-equivalent rate of its gamma rays at a distance of one metre is {g} μSv per hour for each MBq of activity; it falls off with the inverse square of the distance, with no absorption in the air and no scattering from the room.",
        "The lead weakens the gamma rays as a narrow beam, exponentially along the radius, with a linear attenuation coefficient of {mu} per cm and no build-up.",
        "A worker stands {d} m from the source, outside the cask, and is not to receive a dose equivalent of more than {Hl} μSv.",
        "Before any session, the wall depth of the cask in the siding, the thickness of its lead measured along a radius, was {x} cm.",
    ),
    link=(
        "Each wall depth here changes only when a further sleeve of the same lead is fitted round that container, in perfect contact, or a layer of it is taken off.",
        "Before any session, the latch spacing of the cask in the siding, the distance between the two latches of the crate that it is shipped in, was {d2} cm, and this latch spacing changes only when a latch of that crate is moved along it.",
    ),
    isolation=(
        "Neither the casket in the scrub nor the keg in the hedge holds a source that reaches the worker at the cask in the siding.",
    ),
    tail=(
        "The hole through which the source was put in is too small to matter.",
    ),
    anchor="The worker arrives, and the time for which that worker may stay found, at the end of today's session. No measurement is made at any earlier time.",
    reorder=(1, 2),
    scene="A casket is put down in a scrub and a keg is put down in a hedge, each holding a source of its own.",
    scene_values_text="Before any session, the wall depth of the casket in the scrub was {same} cm and the wall depth of the keg in the hedge was {diff} cm; the latch spacing of the casket in the scrub was {same_d2} cm and the latch spacing of the keg in the hedge was {diff_d2} cm.",
    scene_values=((3.5, 4.5), (2.4, 3.4)),
    posture=_posture("cask in a siding", "A casket is put down in a scrub", "a keg is put down in a hedge"),
    valid=lambda v: v["x"] > 0 and v["d2"] > 0 and v["same"] > 0 and v["diff"] > 0,
    question="For how long can the worker stay beside the cask in the siding before the dose equivalent reaches the limit?",
    state_question="What is the wall depth of the cask in the siding when the worker arrives?",
    state_prefix="The wall depth of the cask in the siding when the worker arrives is",
    scene_question="What is the wall depth of {obj} when the worker arrives in the siding?",
    scene_refs=("the casket in the scrub", "the keg in the hedge"),
    attr_of=("the wall depth of",), attr_noun=("wall depth",),
    lo=0.4, hi=2.8, pattern="d.d", range_i=((0.4, 2.2), (0.4, 1.8)),
    widened=(0.1, 40.0, "narrow-beam exponential attenuation holds at every positive thickness of lead"),
    r_premises=("the wall depth of the cask in the siding", "changes only when a further sleeve of the same lead is fitted round that container"),
    d0_physics="The casket and the keg hold sources of their own that do not reach this worker.",
    d0_premises=("Neither the casket in the scrub nor the keg in the hedge holds a source that reaches the worker at the cask in the siding",),
    a16=("Tr", "A shielding exercise gives a surviving fraction of {v}."),
    a01_number="The team's dosimeter rack is numbered 37.",
    a01_text="The team has a yellow handcart.",
    other="A worker at a plant across town may stay for {v} {u}.",
    incompatible="A lamp by the dosimeter rack is rated at {v} {u}.",
    reference="A stay time printed in a protection handbook is {v} {u}.",
    ref_name="the time in the protection handbook",
    target_name="the time for which the worker can stay",
    quoted="A shielding primer quotes the figure {v} {u} in an example.",
    suggested="A trainee suggests that the answer is {v} {u}.",
    d2=_d2("latch_spacing", "cm", (9.5, 11.0), "latch spacing",
           "The latches of the shipping crate are no part of the shield around the source; their spacing changes neither the lead nor the dose.",
           ("the distance between the two latches of the crate that it is shipped in", "changes only when a latch of that crate is moved along it"),
           "the cask in the siding", "when the worker arrives", (1.0, 500.0), "a positive distance between latches",
           ((8.5, 12.5), (7.5, 10.5))),
    scene_bounds=((0.1, 40.0), (0.1, 40.0)), scene_bound_reason="a positive thickness of lead",
)

CK: dict[str, dict] = {
    "S394": {"C": _c("resistance of the connecting resistor", "Ω",
                     ("The resistor that joins the capacitors of the strobe in the shop has {q}.",
                      "The resistor that joins the capacitors of the strobe in the shop offers {q}."),
                     "a resistance of {q}", "resistance", (120.0, 330.0, 680.0), (150.0, 390.0), "joined through a resistor")},
    "S221": {"C": _c("pressure of the gas", "kPa",
                     ("The gas in the retort on the ramp is held at {q}.",
                      "The gas in the retort on the ramp stays at {q}."),
                     "a pressure of {q}", "pressure", (150.0, 220.0, 410.0), (180.0, 330.0), "heated slowly at constant pressure")},
    "S413": {"C": _c("length of each straight lead", "cm",
                     ("Each straight lead of the arch on the spit has {q}.",
                      "Each straight lead of the arch on the spit is cut to {q}."),
                     "a length of {q}", "length", (14.0, 25.0, 48.0), (18.0, 33.0), "two straight leads of equal length")},
}
K_BOUNDARY: dict = {}
NEW_K: dict = {}
NO_C = {
    "S463": "The rotatory power, the length and the entering power all survive; the beam width never enters (v1 reason).",
    "S659": "Every quantity of the base is an input that survives into the dose rate (v1 reason).",
    "S254": "Power, distance and absorption all survive; a frequency would change the coefficient, not cancel (v1 reason).",
    "S531": "Power, distance and reference intensity all survive (v1 reason).",
    "S383": "The beam rate would cancel only by construction (v1 reason).",
    "S384": "The launch duration would cancel only by construction (v1 reason).",
    "S568": "The gamma constant, activity, distance, wall, coefficient and limit all survive (v1 reason).",
}
NO_K = {
    "S463": "Malus's law holds at every angle; no quantity selects another law (v1 reason).",
    "S659": "The point-source law with exponential attenuation holds at every distance of the problem (v1 reason).",
    "S254": "A finite mouth would need a radiation pattern; there is no sharp threshold with an honest answer (v1 reason).",
    "S531": "A near field of a finite loudspeaker has no closed law in the stated quantities (v1 reason).",
    "S383": "The relativistic speed law holds at every energy; stopping is fixed by the stated values (v1 reason).",
    "S394": "Charge sharing follows one law at every value; a breakdown voltage would be an equipment rating (v1 reason).",
    "S221": "A partly excited vibration gives no definite heat from the stated relations (v1 reason).",
    "S384": "The relativistic kinetic energy holds at every speed with no sharp threshold (v1 reason).",
    "S413": "The force law is the same at every current; the field is stated to cover the whole wire (v1 reason).",
    "S568": "Build-up in a thick wall has no closed form in the stated quantities (v1 reason).",
}
NO_A16: tuple = ()

# --- checks of the generic destination wordings ----------------------------------------------------------------------------------

POOL_COMPONENTS = {
    sid: tuple((ref.split()[1], ref.split()[2], ref.split()[4]) for ref in (sd.dests[0][0]))
    for sid, sd in SPECS.items()
}
MOVER_VERBS: dict = {}
