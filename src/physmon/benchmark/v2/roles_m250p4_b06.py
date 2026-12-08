"""M500 phase 4, batch b06: v2.1 role-by-value specifications for the new structures S451 to S460 (optics: geometric optics, thick lenses, instruments, fibres and
aberration estimates; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z and AA-FF of the two-judge review; admission
standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED piece of a named part (a further extension tube in the stack of tubes,
  a further section of the pinhole box, a further plate of filter glass in the beam, a further section of the draw tube of a microscope, a further length of the fibre run, a
  further spacer ring between two lenses, a further plate of glass cemented onto a thick lens, a further section of the enlarger column, a further piece of a graded-index
  rod, a further cover glass over a specimen). The base text states the value of the part it joins as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name
  the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly not part of the
  light path, is of another type than the target and receives a routine bench action of the same unit as the R quantity, for a reason that the scene clause shows (lesson BB):
  a phone on a stand that films the session gets a longer neck, a music stand that holds a sketch pad gets a longer pole, a laptop with a glaring screen gets a folded card under
  its back edge, a monitor that sits too low gets a riser block, a closed-circuit camera whose video cable is too short gets a further length of cable, a side table that rocks
  gets a wooden shim, a clipboard that sits too low gets a further booklet under it, a washing tray whose inlet hose is too short gets a further length of hose, a retort stand
  whose thermometer scale is too low gets a further section on its upright, and a sketch pad whose pencil marks show through gets a further sheet of card. A different
  object is used in every structure of the batch. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed),
  the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has
  been <joined> ...", D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the core diameter of the fibre (S455: a ray at the angle alpha to the axis crosses the core
  in segments of length d/sin(alpha), and the number of segments is L tan(alpha)/d, so that the path length is L/cos(alpha) whatever the diameter d);
* a K quantity where the physics itself switches law: the half-angle of the cone of light that a source sends into the end face of the fibre (S455: when the cone is wider than the
  acceptance cone the guided rays fill every angle up to the critical-angle ray and the spread is the one that the base gives; when the cone is narrower the steepest ray is set
  by the cone and not by total internal reflection). K_out is infeasible because the base states the regime. S451 to S454 and S456 to S460 have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b06 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b06)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S451 --------------------------------------------------------------------------------------------------------------------------

S451 = _spec(
    "S451", quantity_phrase="a further length", quantity_type="length", unit="mm", values=(27.0, 38.0, 45.0), heldout_values=(14.0, 22.0),
    relevant=rv.RelevantWiring("e", "add", "A further extension tube joined in the stack adds its length to the total length of the tubes, so e becomes e + q."),
    scene_clause="A phone on a small stand with a telescoping neck films the session from the end of the bench, and a box blocks part of its view.",
    scene_object_rationale="A phone on a stand with its own neck holds no part of the imaging; pulling a further section out of the neck, to see over the box, changes only the "
                           "height of the phone and sends no light to the sensor.",
    scene_refs=("telescoping neck",), target_terms=("lens", "tube", "camera", "sensor", "subject", "focus", "sharp"),
    pairs=(
        _pair0("before the picture is taken", "a further extension tube has been fitted between the lens and the camera body to add",
               "a further section has been pulled out of the phone stand's telescoping neck to add", "length",
               "Pulling a further section out of the neck of the stand of the phone changes only where the phone is; the lens, the tubes and the sensor keep their values.",
               ("thin", "paraxial"), "The R sentence refers to the lens and to the picture before the context introduces them."),
        _pair1("before the picture is taken", "the stack of extension tubes", "joined to a further tube, to add", "length", ("thin", "paraxial"),
               "The further tube had been in the stack on an earlier day, for one run, which is over; the total length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further extension tube in the stack (the base states the total length of the tubes when today's session begins and that the focusing ring stays "
          "at its infinity mark); the pair-0 D pulls a further section out of the telescoping neck of a phone stand that films the session; no C and no K (see NO_C, NO_K).")

# --- S452 --------------------------------------------------------------------------------------------------------------------------

S452 = _spec(
    "S452", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(10.0, 20.0, 35.0), heldout_values=(15.0, 28.0),
    relevant=rv.RelevantWiring("L", "add", "A further section slid onto the back of the box adds its length to the distance from the pinhole to the screen, so L becomes L + q."),
    scene_clause="A music stand beside the box holds the observer's sketch pad, and the pad sits too low to draw on comfortably.",
    scene_object_rationale="A music stand beside the box holds only a sketch pad and stands out of the sunlight that reaches the pinhole; a further extension piece on its pole, to raise "
                           "the pad, changes only the height of the pad and sends no light to the screen.",
    scene_refs=("music stand",), target_terms=("box", "pinhole", "screen", "Sun", "image", "section"),
    pairs=(
        _pair0("before the image is measured", "a further section has been slid onto the rear of the box to add",
               "a further extension piece has been fitted to the music stand's pole to add", "length",
               "A further extension piece on the pole of the music stand changes only the height of the sketch pad; the pinhole, the screen and the sunlight keep their values.",
               ("tiny pinhole", "straight lines"), "The R sentence refers to the box and to the image before the context introduces them."),
        _pair1("before the image is measured", "the box", "fitted with a further section at its rear, to add", "length", ("tiny pinhole", "straight lines"),
               "The further section had been on the box on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further section slid onto the back of the pinhole box (the base states the pinhole-to-screen distance when today's session begins; the question "
          "counts every section between the pinhole and the screen); the pair-0 D raises a music stand that holds a sketch pad; no C and no K (see NO_C, NO_K).")

# --- S453 --------------------------------------------------------------------------------------------------------------------------

S453 = _spec(
    "S453", quantity_phrase="a further thickness of glass", quantity_type="length", unit="mm", values=(2.5, 3.0, 4.5), heldout_values=(2.0, 3.5),
    relevant=rv.RelevantWiring("t", "add", "A further plate of the same glass laid against the filter glass adds its thickness to the thickness of glass in the beam, so t becomes t + q."),
    scene_clause="A laptop on the bench logs the readings, and its screen glares and the readings are hard to see.",
    scene_object_rationale="A laptop that logs the readings holds no part of the light path of the lens; a folded card slid under its rear edge, to tilt the screen, changes only "
                           "the angle of the screen of the laptop.",
    scene_refs=("laptop",), target_terms=("lens", "sensor", "glass", "beam", "image", "filter", "plate"),
    pairs=(
        _pair0("before the image is brought into focus", "a further plate of the same glass has been laid against the filter glass to add",
               "a further folded card has been slid under the laptop's rear edge to add", "thickness",
               "A further folded card under the back edge of the laptop changes only the tilt of its screen; the lens, the glass and the sensor keep their values.",
               ("small angles", "parallel-sided"), "The R sentence refers to the filter glass and to the image before the context introduces them."),
        _pair1("before the image is brought into focus", "the filter glass", "built up with a further plate of the same glass, to add", "thickness", ("small angles", "parallel-sided"),
               "The further plate had been laid against the filter glass on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further plate of the same glass in the converging beam (the base states the thickness of the filter glass when today's session begins; the question "
          "counts every plate in the beam); the pair-0 D tilts the screen of a laptop that logs the readings; no C and no K (see NO_C, NO_K).")

# --- S454 --------------------------------------------------------------------------------------------------------------------------

S454 = _spec(
    "S454", quantity_phrase="a further height of tube", quantity_type="length", unit="mm", values=(50.0, 65.0, 70.0), heldout_values=(30.0, 45.0),
    relevant=rv.RelevantWiring("Lt", "add", "A further section in the draw tube adds its height to the distance between the focal points of the lenses, so Lt becomes Lt + q."),
    scene_clause="A monitor beside the microscope shows the timetable of the laboratory, and it sits too low to read from a chair.",
    scene_object_rationale="A monitor that shows the timetable holds no part of the microscope; a further riser block under its stand, to lift it, changes only the height of the monitor "
                           "and sends no light into the microscope.",
    scene_refs=("monitor",), target_terms=("objective", "eyepiece", "tube", "specimen", "magnification", "microscope", "focal"),
    pairs=(
        _pair0("before the specimen is viewed", "a further section has been inserted in the draw tube to add",
               "a further riser block has been put under the monitor's stand to add", "height",
               "A further riser block under the stand of the monitor changes only the height of the monitor; the lenses and the draw tube of the microscope keep their values.",
               ("thin lenses", "paraxial"), "The R sentence refers to the draw tube and to the specimen before the context introduces them."),
        _pair1("before the specimen is viewed", "the draw tube", "fitted with a further section, to add", "height", ("thin lenses", "paraxial"),
               "The further section had been in the draw tube on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further section in the draw tube of the microscope (the base states the distance between the focal points when today's session begins; the question "
          "counts every section of tube between them, and the specimen is refocused for a final image at infinity); the pair-0 D lifts a monitor that sits too low; no C and no K "
          "(see NO_C, NO_K).")

# --- S455 --------------------------------------------------------------------------------------------------------------------------

S455_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the diameter of the core of the fibre", "length", "μm", (50.0, 62.5, 100.0), "The core of the fibre {relation} {value} {unit}.",
        (P("c0", "has a diameter of"), P("c1", "is found to have a diameter of")),
        "(L*tan(acos((n1 - dn)/n1))/q)*(q/sin(acos((n1 - dn)/n1)))*n1/c - L*n1/c",
        ("a ray at the angle alpha to the axis crosses the core in segments of length q/sin(alpha), where q is the diameter of the core, and each segment advances it by q/tan(alpha) along the "
         "axis, so that the number of segments over the length L is L tan(alpha)/q",
         "the path length is the number of segments times the length of a segment, (L tan(alpha)/q)(q/sin(alpha)) = L/cos(alpha), in which q cancels"),
        "L*n1/c*(n1/(n1 - dn) - 1)*(1 + 1.0e-3/q)", nonnumeric_fill="a known width"),
    "standard", "That the path of a zigzag ray along a straight fibre depends on the angle of the ray and the length of the fibre and not on the width of the core is standard in "
                "the treatment of intermodal delay but not a headline fact.", (80.0, 125.0))

S455_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the half-angle, measured from the axis of the fibre in the air outside the end face, of the cone of light that the source sends into the end face", "angle", "deg", (23.0, 29.0, 33.0),
        "The light of the source {relation} {value} {unit} on either side of the axis of the fibre, measured in the air outside the end face.",
        (P("k0", "spreads out to"), P("k1", "fans out to")),
        "sin(q) > sqrt(n1**2 - (n1 - dn)**2)", "L*n1/c*(1/sqrt(1 - (sin(q)/n1)**2) - 1)", 8.0, nonnumeric_fill="a wide angle"),
    _ko("The problem states that the source sends light into the core at every angle that the fibre can guide, so that the slowest guided ray is the one that just stays totally "
        "reflected; a cone narrower than the acceptance cone would contradict that statement, and the steepest ray would then be set by the cone, which the question does not describe."),
    (26.0, 31.0))

S455 = _spec(
    "S455", quantity_phrase="a further length of fibre", quantity_type="length", unit="m", values=(35.0, 50.0, 80.0), heldout_values=(45.0, 70.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same fibre spliced on at the far end adds its length to the length of the fibre run, so L becomes L + q."),
    cancelling=S455_C, conditional=S455_K,
    scene_clause="A closed-circuit camera on the wall films the corridor where the fibre run is laid, and its video cable is too short to reach the recorder.",
    scene_object_rationale="A closed-circuit camera on the wall with its own video cable holds no part of the fibre run; a further length of video cable joined to its cable, to reach the "
                           "recorder, changes only that camera and sends no light into the fibre.",
    scene_refs=("closed-circuit camera",), target_terms=("fibre", "core", "cladding", "pulse", "source", "end face", "ray", "light"),
    pairs=(
        _pair0("before the pulse is sent", "a further length of the same fibre has been spliced on at the far end to add",
               "a further length of video cable has been joined to the closed-circuit camera's video cable to add", "length",
               "A further length of video cable joined to the cable of the closed-circuit camera changes only the reach of that cable; the fibre, its source and its indices keep their values.",
               ("no loss", "straight"), "The R sentence refers to the fibre and to the pulse before the context introduces them."),
        _pair1("before the pulse is sent", "the fibre run", "spliced to a further length of the same fibre, to add", "length", ("no loss", "straight"),
               "The further length had been spliced on to the fibre run on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further length of the same fibre spliced on (the base states the length of the fibre when today's session begins; the question counts every length "
          "of fibre in the run); the pair-0 D lengthens the video cable of a closed-circuit camera; C is the core diameter (the path of a zigzag ray is L/cos(alpha) whatever it is); "
          "K is the half-angle of the launch cone (wider than the acceptance cone the spread is the base spread; narrower, the cone sets the steepest ray).")

# --- S456 --------------------------------------------------------------------------------------------------------------------------

S456 = _spec(
    "S456", quantity_phrase="a further thickness of ring", quantity_type="length", unit="mm", values=(9.0, 11.0, 12.0), heldout_values=(8.0, 10.0),
    relevant=rv.RelevantWiring("d", "add", "A further spacer ring stacked with the first adds its thickness to the distance between the lenses, so d becomes d + q."),
    scene_clause="A side table beside the bench rocks on its uneven foot.",
    scene_object_rationale="A side table that rocks holds no part of the lenses; a wooden shim slid under its foot, to stop the rocking, changes only the table.",
    scene_refs=("side table",), target_terms=("lens", "ring", "spacer", "beam", "focus", "parallel"),
    pairs=(
        _pair0("before the focus is found", "a further spacer ring has been put between the two lenses to add",
               "a further wooden shim has been slid under the side table's foot to add", "thickness",
               "A further wooden shim under the foot of the side table changes only the steadiness of the table; the lenses and the ring between them keep their values.",
               ("thin", "paraxial"), "The R sentence refers to the lenses and to the focus before the context introduces them."),
        _pair1("before the focus is found", "the spacer ring", "stacked with a further ring, to add", "thickness", ("thin", "paraxial"),
               "The further ring had been stacked with the spacer ring on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further spacer ring between the lenses (the base states the thickness of the ring when today's session begins; the question counts every ring "
          "between the lenses); the pair-0 D steadies a rocking side table with a wooden shim; no C and no K (see NO_C, NO_K).")

# --- S457 --------------------------------------------------------------------------------------------------------------------------

S457 = _spec(
    "S457", quantity_phrase="a further thickness of glass", quantity_type="length", unit="mm", values=(9.0, 14.0, 18.0), heldout_values=(24.0, 28.0),
    relevant=rv.RelevantWiring("t", "add", "A further plate of the same glass cemented flat onto the flat face adds its thickness to the thickness of the lens on the axis, so t becomes t + q."),
    scene_clause="A clipboard with the data table lies on a pile of booklets at the side of the bench, and it sits too low to write on comfortably.",
    scene_object_rationale="A clipboard that holds the data table on a pile of booklets at the side of the bench holds no part of the lens; a further booklet slid under it, to raise it, "
                           "changes only the height of the clipboard.",
    scene_refs=("clipboard",), target_terms=("lens", "glass", "curved", "flat", "image", "object", "plate"),
    pairs=(
        _pair0("before the image is located", "a further plate of the same glass has been cemented onto the flat face to add",
               "a further thin booklet has been slid under the front edge of the clipboard to add", "thickness",
               "A further booklet under the clipboard changes only the height of the clipboard; the lens, the object and the glass keep their values.",
               ("paraxial", "refractive index of one"), "The R sentence refers to the flat face and to the image before the context introduces them."),
        _pair1("before the image is located", "the lens", "cemented to a further plate of the same glass, to add", "thickness", ("paraxial", "refractive index of one"),
               "The further plate had been cemented onto the lens on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further plate of the same glass cemented flat onto the flat face (the base states the thickness of the lens when today's session begins and that "
          "the light is still converging at the flat face; the question counts any plate cemented onto the flat face); the pair-0 D raises a clipboard with a booklet; no C and no K "
          "(see NO_C, NO_K).")

# --- S458 --------------------------------------------------------------------------------------------------------------------------

S458 = _spec(
    "S458", quantity_phrase="a further length of column", quantity_type="length", unit="cm", values=(20.0, 28.0, 35.0), heldout_values=(22.0, 26.0),
    relevant=rv.RelevantWiring("T", "add", "A further section fitted to the column raises the head and adds its length to the distance from the negative carrier to the baseboard, so T becomes T + q."),
    scene_clause="A washing tray for prints stands at a sink beside the enlarger, and its inlet hose is too short to reach the tap.",
    scene_object_rationale="A washing tray at a sink with its own inlet hose holds no part of the enlarger; a further length of hose joined to its inlet hose, to reach the tap, changes "
                           "only the tray and sends no light to the baseboard.",
    scene_refs=("inlet hose",), target_terms=("enlarger", "lens", "negative", "baseboard", "print", "column", "carrier", "image"),
    pairs=(
        _pair0("before the print is exposed", "a further extension section has been fitted into the column of the enlarger to add",
               "a further length of hose has been joined to the washing tray's inlet hose to add", "length",
               "A further length of hose joined to the inlet hose of the washing tray changes only the reach of that hose; the enlarger, the lens and the negative keep their values.",
               ("thin", "paraxial"), "The R sentence refers to the column and to the print before the context introduces them."),
        _pair1("before the print is exposed", "the column", "fitted with a further section, to add", "length", ("thin", "paraxial"),
               "The further section had been on the column on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further section of the enlarger column (the base states the carrier-to-baseboard distance when today's session begins and that the head is carried "
          "by a vertical column; the question counts any section added to the column); the pair-0 D lengthens the inlet hose of a washing tray; no C and no K (see NO_C, NO_K).")

# --- S459 --------------------------------------------------------------------------------------------------------------------------

S459 = _spec(
    "S459", quantity_phrase="a further length of rod", quantity_type="length", unit="mm", values=(70.0, 100.0, 140.0), heldout_values=(110.0, 150.0),
    relevant=rv.RelevantWiring("L", "add", "A further piece of the same glass cemented on at the far end adds its length to the length of the rod, so L becomes L + q."),
    scene_clause="A thermometer clamped to a retort stand at the end of the bench logs the room temperature, and its scale sits too low to read from a chair.",
    scene_object_rationale="A thermometer on a retort stand that logs the room temperature holds no part of the graded-index glass; a further section screwed onto the upright of the "
                           "stand, to raise the scale, changes only the height of the thermometer.",
    scene_refs=("retort stand",), target_terms=("rod", "ray", "axis", "glass", "gradient", "graded-index"),
    pairs=(
        _pair0("before the ray is launched", "a further piece of the same glass has been cemented on at the far end to add",
               "a further extension section has been screwed onto the top of the retort stand's upright to add", "length",
               "A further section screwed onto the upright of the retort stand changes only the height of the thermometer; the glass, the ray and the ends of the rod keep their values.",
               ("small angles", "graded-index"), "The R sentence refers to the far end and to the ray before the context introduces them."),
        _pair1("before the ray is launched", "the rod", "cemented to a further piece of the same glass, to add", "length", ("small angles", "graded-index"),
               "The further piece had been cemented to the rod on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further piece of the same graded-index glass cemented on at the far end (the base states the length of the rod when today's session begins; the question "
          "counts any piece joined on at that end); the pair-0 D raises a retort stand that holds a thermometer; no C and no K (see NO_C, NO_K).")

# --- S460 --------------------------------------------------------------------------------------------------------------------------

S460 = _spec(
    "S460", quantity_phrase="a further thickness of cover glass", quantity_type="length", unit="μm", values=(100.0, 160.0, 240.0), heldout_values=(130.0, 200.0),
    relevant=rv.RelevantWiring("t", "add", "A further cover glass of the same material laid on the first adds its thickness to the thickness of the cover glass, so t becomes t + q."),
    scene_clause="A sketch pad beside the microscope is used for drawing what is seen, and the pencil marks of the top page show through to the page below.",
    scene_object_rationale="A sketch pad beside the microscope holds no part of the light path of the objective; a further sheet of card slid under the top page, to stop the "
                           "marks from showing through, changes only the pad.",
    scene_refs=("sketch pad",), target_terms=("objective", "cover", "specimen", "beam", "focus", "cone", "glass"),
    pairs=(
        _pair0("before the beam is focused", "a further cover glass of the same material has been laid on the cover glass to add",
               "a further sheet of card has been slid under the top page of the sketch pad to add", "thickness",
               "A further sheet of card under the top page of the sketch pad changes only the pad; the objective, the cover glass and the specimen keep their values.",
               ("parallel-sided", "refractive index of one"), "The R sentence refers to the cover glass and to the beam before the context introduces them."),
        _pair1("before the beam is focused", "the cover glass", "topped with a further cover glass of the same material, to add", "thickness",
               ("parallel-sided", "refractive index of one"),
               "The further cover glass had been laid on the cover glass on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b06: R is a further cover glass laid on the first (the base states the thickness of the cover glass when today's session begins; the question counts every layer "
          "of cover glass that the cone crosses); the pair-0 D slips a sheet of card under the top page of a sketch pad whose pencil marks show through; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S451, S452, S453, S454, S455, S456, S457, S458, S459, S460)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S455": "within against beyond the acceptance angle of a fibre (when the cone of the source is wider than the acceptance cone, the guided rays fill every angle up to the "
            "critical-angle ray; when it is narrower, the steepest ray is set by the cone and not by total internal reflection)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S451": "The subject distance follows from the focal length and the total length of the tubes, both of which survive; the aperture and the size of the sensor do not enter a relation "
            "and then cancel, they simply do not enter.",
    "S452": "The diameter follows from the angle and the length, both of which survive; the diameter of the Sun and its distance enter only through the angle that the base states.",
    "S453": "The shift follows from the thickness and the index, both of which survive; the focal length of the lens does not enter a relation and then cancel, it simply does not enter "
            "for rays that are close to the axis.",
    "S454": "The magnification follows from the four stated quantities, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S456": "The distance to the focus follows from the two focal lengths and the spacing, all of which survive; the glass of the lenses does not enter a relation and then cancel, it "
            "enters only through the focal lengths that the base states.",
    "S457": "The image distance follows from the radius, the index, the object distance and the thickness, all of which survive; no further quantity enters a relation and then cancels "
            "for a physical reason.",
    "S458": "The print width follows from the focal length, the distance and the width of the negative, all of which survive; no further quantity enters a relation and then cancels for "
            "a physical reason.",
    "S459": "The height follows from the gradient constant, the starting height, the starting angle and the length, all of which survive; the index on the axis drops out of the paraxial ray "
            "equation only because the profile is defined by the constant g, which is a statement of the model and not a cancellation in a relation of the problem.",
    "S460": "The aberration follows from the thickness, the index and the numerical aperture, all of which survive; the focal length of the objective does not enter a relation and then "
            "cancel, it simply does not enter.",
}
NO_K: dict[str, str] = {
    "S451": "The thin-lens law holds at every subject distance within the stated model; a lens-to-sensor distance beyond the focal length always gives a real image, so no regime change "
            "belongs to a quantity that the base does not state.",
    "S452": "The image diameter is the length times the angle at every length within the stated model; the size of the pinhole would blur the image gradually and not switch a law, and the "
            "base treats the pinhole as a point.",
    "S453": "The shift t(1 - 1/n) holds at every thickness and index for paraxial rays; the departure of the marginal rays is the spherical aberration of S460, a gradual effect and not "
            "a switch of law.",
    "S454": "The magnification follows the same law at every tube length within the stated model; the eye viewing a real image at the near point would give a different law, but the base "
            "states that the final image is at infinity, so no independent quantity selects a regime.",
    "S456": "The distance from the first lens to the focus of two thin lenses follows one closed form at every spacing, including spacings that make the beam diverge into the second lens, so no regime switch "
            "belongs to a quantity of the problem.",
    "S457": "The base states that the light is still converging at the flat face, which fixes the regime of the closed form; the regime of a virtual image would need a thickness beyond "
            "the image of the curved face, which the stated geometry excludes, and no independent quantity selects it.",
    "S458": "The base states that the lens is at the position that gives the enlarged print, and the existence of a sharp print needs the distance to exceed four focal lengths, which is a "
            "condition on two stated quantities and not on an independent one.",
    "S459": "The ray equation is linear at every length within the paraxial model; a ray that leaves the region where the index profile is parabolic would need a model that the base excludes.",
    "S460": "The aberration formula holds for every numerical aperture below the index of the glass; the paraxial limit is the continuous limit of the same law and no regime switch belongs to "
            "an independent quantity.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S451": (("subject that is in sharp focus", "in sharp focus on the sensor", "subject"), ("u", "u_s", "d")),
    "S452": (("diameter of the image of the sun", "image of the sun", "diameter"), ("D", "d", "Di")),
    "S453": (("farther from the lens is the sensor", "farther from the lens", "distance"), ("s", "δ", "Δ")),
    "S454": (("total angular magnification", "angular magnification", "magnification"), ("M", "Γ", "m")),
    "S455": (("how much later does the pulse", "later", "slowest guided ray"), ("dt", "Δt", "DT")),
    "S456": (("how far behind the first lens", "behind the first lens", "focus"), ("xf", "x_f", "x")),
    "S457": (("how far behind the flat back face", "behind the flat back face", "image"), ("s", "s'", "d")),
    "S458": (("how wide is the print", "wide is the print", "print"), ("pw", "W_p", "P")),
    "S459": (("what height above the axis", "height above the axis", "height"), ("y", "y_L", "h")),
    "S460": (("marginal rays", "farther behind the glass", "lie farther behind"), ("la", "LSA", "Δz")),
}
