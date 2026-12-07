"""M250 phase 3, batch rel: v2.1 role-by-value specifications for the new structures S381 to S390 (plan revision v2.2, section G, the wording
rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Q of the M250 two-judge reviews and the BRIEF_3 additions; admission standard
3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is in every case an ADDED separate entity that the base problem
  does not quantify (cargo loaded onto the rocket, instruments attached to the probe, instruments placed on the target craft, a further sheet of the same
  material placed behind a plate, a further section of pipe joined on in front of the screen), so that every stated base value keeps exactly one reading
  (lesson N);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, has a
  job in the set-up (a scale that weighs crates, a shield wall of the counting room, a chiller that cools the magnet, a light shield of the
  photomultiplier) and is of another type than the target (lesson M); a same-object D (pair 1, `same_object_other_event`: "On an earlier run only, ...
  had ..."), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free
  wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 present tense "Before X, <attachment> is ...", R1 perfect tense "Before X, <target> has
  <added> ...", D1 "On an earlier run only, <target> had ..."; no "only" or "also" in an R sentence;
* no C quantity: the seven C quantities of the first draft (burn time, bunch charge, beam rate, launch time, muon count) cancelled only by construction
  (a rate times a time, then divided by the same rate; lesson S) and are dropped, so none of the ten structures has one (see NO_C);
* no K quantity: none of the ten structures has a crisp regime threshold on a quantity that is not already stated in the base problem (see NO_K).

`INFEASIBLE` holds the structures that cannot honestly carry the design (none in this batch); `NO_C` and `NO_K` hold the reason a structure has no C or
K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

import dataclasses

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_rel as lw
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, rel)", **fields)


def _sheet_pairs(event: str, r_target: str, d_object: str, d_rationale: str, d1_rationale: str, conditions: tuple[str, ...], placed: str, why_before: str) -> tuple:
    """The two pairs of a spec whose R entity is a further sheet of the same material placed against the target plate."""

    return (
        Pair("p0", f"{event}, a further {{value}} {{unit}} sheet of the same material is {placed} {{relation}}.", r_target, d_object, CO, d_rationale,
             conditions, "thin", before_context_reason=why_before),
        Pair("p1", f"{{relation}} a further {{value}} {{unit}} sheet of the same material {placed} it.", f"{event}, {r_target} has",
             f"On an earlier run only, {r_target} had", EVENT, d1_rationale, conditions, "thin"),
    )


def _p0(pairs: tuple, frame: str, r_attach: str, d_attach: str) -> tuple:
    """The sheet pairs with a pair-0 frame that names the material in the attachment, so that the co-present action reads as an ordinary one."""

    return (dataclasses.replace(pairs[0], frame=frame, r_attach=r_attach, d_attach=d_attach), pairs[1])


# --- S381 --------------------------------------------------------------------------------------------------------------------------

S381 = _spec(
    "S381", quantity_phrase="a further cargo mass", quantity_type="mass", unit="kg", values=(120.0, 220.0, 390.0), heldout_values=(70.0, 260.0),
    relevant=rv.RelevantWiring("md", "add", "Cargo loaded onto the rocket before the launch stays aboard, since only light leaves the rocket, so it adds to the "
                                            "rest mass that is left at the end of the burn: md becomes md + q."),
    scene_clause="A platform scale in the loading bay beside the launch pad is used to weigh crates.",
    scene_object_rationale="The platform scale in the loading bay stands apart from the rocket; cargo placed on it changes only its reading, so the "
                           "rocket and its fuel keep their stated rest masses.",
    scene_refs=("platform scale",), target_terms=("rocket", "engine", "fuel"),
    pairs=(
        Pair("p0", "Before the launch, a further {value} {unit} of cargo is loaded onto {relation}.", "the rocket", "the platform scale", CO,
             "Cargo loaded onto the platform scale is only weighed there; the rocket keeps its stated structure and fuel, so the speed at the end of the "
             "burn is the stated one.", ("nothing but this light ever leaves the rocket", "far from every other body"), "small amount",
             before_context_reason="The R sentence refers to 'the rocket' before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} of cargo loaded onto it.", "Before the launch, the rocket has",
             "On an earlier run only, the rocket had", EVENT,
             "The cargo had been loaded onto the rocket on an earlier run only, which is over; in the stated run the rocket carries only its stated "
             "structure and fuel.", ("nothing but this light ever leaves the rocket", "far from every other body"), "small amount"),
    ),
    notes="M250 phase 3: R is a further cargo mass added to a rocket whose stated masses are those of the structure and the fuel; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S382 --------------------------------------------------------------------------------------------------------------------------

S382 = _spec(
    "S382", quantity_phrase="a further length of pipe", quantity_type="length", unit="m", values=(0.25, 0.4, 0.9), heldout_values=(0.35, 0.85),
    relevant=rv.RelevantWiring("D", "add", "A further section of pipe joined on to the drift pipe, in front of the screen, lengthens the drift to the "
                                           "screen from D to D + q, since the screen is at the far end."),
    scene_clause="A chiller on the floor beside the beamline cools the magnet coils through a water pipe of its own.",
    scene_object_rationale="The water pipe of the chiller carries coolant to the coils of the magnet and is not part of the beam path; joining more pipe "
                           "on to it changes the cooling circuit only, so the drift pipe keeps its stated length.",
    scene_refs=("chiller",), target_terms=("drift pipe", "screen", "beam"),
    pairs=(
        Pair("p0", "Before the beam is observed, a further {value} {unit} of pipe is joined on to {relation}.", "the drift pipe, in front of the screen",
             "the water pipe of the chiller", CO,
             "Pipe joined on to the water pipe of the chiller only lengthens the cooling circuit of the coils; the drift pipe keeps its stated length, so "
             "the spot is where the stated lengths put it.", ("vacuum pipe of length", "radiation losses are neglected"), "short length",
             before_context_reason="The R sentence refers to 'the drift pipe' and the screen before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} of pipe joined on to it, in front of the screen.", "Before the beam is observed, the drift pipe has",
             "On an earlier run only, the drift pipe had", EVENT,
             "The further pipe had been joined on to the drift pipe on an earlier run only, which is over; in the stated run the drift pipe has its "
             "stated length.", ("vacuum pipe of length", "radiation losses are neglected"), "short length"),
    ),
    notes="M250 phase 3: R is a further section of pipe joined on to the drift pipe in front of the screen (p3 w3 pre-panel pass: the base now says that the length of the pipe is measured along the initial direction of the beam, as the solver takes it, lesson A; the further pipe is read the same way); no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S383 --------------------------------------------------------------------------------------------------------------------------

S383 = _spec(
    "S383", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(9.0, 21.0, 35.0), heldout_values=(16.0, 27.0),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of the same plastic placed directly behind the degrader plate adds its thickness to the path "
                                           "of the protons in plastic: x becomes x + q."),
    scene_clause="A lead-brick wall beside the beamline shields the electronics rack of the counter from stray radiation.",
    scene_object_rationale="The lead-brick wall stands beside the beamline and shields the electronics rack only; a further sheet placed behind it is not in "
                           "the path of the beam, so the protons keep their stated path in the degrader plate.",
    scene_refs=("lead-brick wall",), target_terms=("degrader plate", "protons", "counter"),
    pairs=_sheet_pairs(
        "Before the beam is sent", "the degrader plate", "the lead-brick wall",
        "A sheet of lead placed behind the lead-brick wall only thickens the shield of the electronics rack, which is beside the beamline; the protons "
        "cross only the degrader plate, so their energy after it is the stated one.",
        "The further sheet had been placed behind the degrader plate on an earlier run only, which is over; in the stated run the protons cross only the "
        "stated plate.", ("travel in vacuum along a straight drift path", "no further loss of energy"), "placed directly behind",
        "The R sentence refers to 'the degrader plate' and the beam before the context introduces them."),
    notes="M250 phase 3: R is a further sheet of the same plastic behind the degrader plate; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S384 --------------------------------------------------------------------------------------------------------------------------

S384 = _spec(
    "S384", quantity_phrase="a further mass of instruments", quantity_type="mass", unit="kg", values=(50.0, 110.0, 280.0), heldout_values=(190.0, 380.0),
    relevant=rv.RelevantWiring("m", "add", "Instruments attached to the probe before the launch are accelerated with it and add to its rest mass, so m "
                                           "becomes m + q."),
    scene_clause="A crane scale hangs from a gantry in the assembly hall and is used to weigh equipment.",
    scene_object_rationale="The crane scale hangs from a gantry in the assembly hall, apart from the probe; instruments attached to it change only its reading, "
                           "so the probe keeps its stated rest mass.",
    scene_refs=("crane scale",), target_terms=("probe", "launcher", "hull"),
    pairs=(
        Pair("p0", "Before the launch, a further {value} {unit} of instruments is attached to {relation}.", "the probe", "the crane scale", CO,
             "Instruments attached to the crane scale are only weighed; the probe keeps the stated rest mass of its hull and engines, so the energy "
             "drawn is the stated one.", ("does not lose any of its mass", "far from every other body"), "small amount",
             before_context_reason="The R sentence refers to 'the probe' and its launch before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} of instruments attached to it.", "Before the launch, the probe has",
             "On an earlier run only, the probe had", EVENT,
             "The instruments had been attached to the probe on an earlier run only, which is over; in the stated run the probe has only the stated hull "
             "and engines.", ("does not lose any of its mass", "far from every other body"), "small amount"),
    ),
    notes="M250 phase 3: R is a further mass of instruments attached to a probe whose stated mass is that of the hull and the engines; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S385 --------------------------------------------------------------------------------------------------------------------------

S385 = _spec(
    "S385", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(1.1, 2.1, 3.7), heldout_values=(4.5, 4.9),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of lead placed directly behind the lead sheet adds its thickness to the path of the photons in "
                                           "lead: x becomes x + q."),
    scene_clause="A cast-iron wall beside the beam line shields the counting room from stray radiation.",
    scene_object_rationale="The cast-iron wall stands beside the beam line and shields the counting room only; a further sheet placed behind it is not in the "
                           "path of the photons, so they cross only the stated lead sheet.",
    scene_refs=("cast-iron wall",), target_terms=("lead sheet", "photons", "converts"),
    pairs=_p0(_sheet_pairs(
        "Before the beam is sent", "the lead sheet", "the cast-iron wall",
        "A sheet of cast iron placed behind the cast-iron wall only thickens the shield of the counting room, which is beside the beam line; the photons "
        "cross only the lead sheet, so the fraction that converts is the stated one.",
        "The further sheet had been placed behind the lead sheet on an earlier run only, which is over; in the stated run the photons cross only the "
        "stated sheet.", ("Only conversion removes photons from the beam", "covers the whole beam"), "placed directly behind",
        "The R sentence refers to 'the lead sheet' and the beam before the context introduces them."),
        "Before the beam is sent, a further {value} {unit} sheet {relation}.", "of lead is placed directly behind the lead sheet",
        "of cast iron is placed directly behind the cast-iron wall"),
    notes="M250 phase 3: R is a further sheet of lead behind the lead sheet; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S386 --------------------------------------------------------------------------------------------------------------------------

S386 = _spec(
    "S386", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(6.0, 12.0, 18.0), heldout_values=(9.0, 15.0),
    relevant=rv.RelevantWiring("t", "add", "A further sheet of acrylic stacked against the acrylic plate adds its thickness to the path of the muon in "
                                           "acrylic: t becomes t + q."),
    scene_clause="A photomultiplier tube that watches the plate from the side is wrapped in a foam light shield.",
    scene_object_rationale="The foam light shield wraps the photomultiplier tube, which watches the plate from the side; a further sheet of foam stacked against "
                           "it changes what the tube sees and not the plate, so the muon crosses only the stated plate.",
    scene_refs=("light shield",), target_terms=("acrylic plate", "muon", "photons"),
    pairs=_p0(_sheet_pairs(
        "Before the muon is sent through", "the acrylic plate", "the foam light shield",
        "A sheet of foam stacked against the foam light shield only thickens the cover of the photomultiplier tube, which is beside the plate; the muon "
        "crosses only the acrylic plate, so the photons it emits in the acrylic are the stated number.",
        "The further sheet had been stacked against the acrylic plate on an earlier run only, which is over; in the stated run the muon crosses only "
        "the stated plate.", ("not slowed or deflected", "every wavelength"), "stacked against",
        "The R sentence refers to 'the acrylic plate' and the muon before the context introduces them."),
        "Before the muon is sent through, a further {value} {unit} sheet {relation}.", "of acrylic is stacked against the acrylic plate",
        "of foam is wrapped round the light shield of the tube"),
    notes="M250 phase 3: R is a further sheet of acrylic stacked against the plate; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S387 --------------------------------------------------------------------------------------------------------------------------

S387 = _spec(
    "S387", quantity_phrase="a further mass of instruments", quantity_type="mass", unit="kg", values=(1.2, 6.1, 8.8), heldout_values=(3.7, 4.8),
    relevant=rv.RelevantWiring("m2", "add", "Instruments fixed to the target craft before the collision are part of the body that the probe hits, so the rest "
                                            "mass of the target becomes m2 + q."),
    scene_clause="A distant relay platform carries a camera that films the collision.",
    scene_object_rationale="The relay platform stands apart from the collision and only carries the camera that films it; instruments fixed to the platform add "
                           "nothing to the probe or the target craft, so the target craft keeps its stated rest mass.",
    scene_refs=("relay platform",), target_terms=("target craft", "probe", "collision"),
    pairs=(
        Pair("p0", "Before the collision, a further {value} {unit} of instruments is {relation}.", "fixed to the target craft", "fixed to the relay platform", CO,
             "Instruments fixed to the relay platform stay on that platform; the target craft keeps its stated rest mass, so the speed after the collision is "
             "the stated one.", ("No other body acts on them", "nothing leaves the combined body"), "small amount",
             before_context_reason="The R sentence refers to 'the target craft' and the collision before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} of instruments fixed to it.", "Before the collision, the target craft has",
             "On an earlier run only, the target craft had", EVENT,
             "The instruments had been fixed to the target craft on an earlier run only, which is over; in the stated run the craft has only its stated "
             "rest mass.", ("No other body acts on them", "nothing leaves the combined body"), "small amount"),
    ),
    notes="M250 phase 3: R is a further mass of instruments fixed to the target craft (rel review: man-made bodies, not ballast on a rock; p3 w3 pre-panel pass: 'fixed to', so that the instruments cannot fall off and are part of the body that moves on, lesson U); no C and no K "
          "(see NO_C, NO_K).")

# --- S388 --------------------------------------------------------------------------------------------------------------------------

S388 = _spec(
    "S388", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(0.7, 1.6, 4.3), heldout_values=(2.4, 2.9),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of tungsten placed directly behind the tungsten plate adds its thickness to the path of the "
                                           "electrons in tungsten: x becomes x + q."),
    scene_clause="A steel shield wall beside the beam line protects the control room from stray radiation.",
    scene_object_rationale="The steel shield wall stands beside the beam line and protects the control room only; a further sheet placed behind it is not in the "
                           "path of the electrons, so they cross only the stated plate.",
    scene_refs=("steel shield wall",), target_terms=("tungsten plate", "electrons", "Lorentz factor"),
    pairs=_p0(_sheet_pairs(
        "Before the beam is sent", "the tungsten plate", "the steel shield wall",
        "A sheet of steel placed behind the steel shield wall only thickens the protection of the control room, which is beside the beam line; the "
        "electrons cross only the tungsten plate, so their Lorentz factor is the stated one.",
        "The further sheet had been placed behind the tungsten plate on an earlier run only, which is over; in the stated run the electrons cross only "
        "the stated plate.", ("only by radiating photons", "keep their direction"), "placed directly behind",
        "The R sentence refers to 'the tungsten plate' and the beam before the context introduces them."),
        "Before the beam is sent, a further {value} {unit} sheet {relation}.", "of tungsten is placed directly behind the tungsten plate",
        "of lead is placed directly behind the steel shield wall"),
    notes="M250 phase 3: R is a further sheet of tungsten behind the plate; no C and no K (see NO_C, NO_K). p3 w3 pre-panel pass: the C quantity (an identity by construction, lesson S) is dropped.")

# --- S389 --------------------------------------------------------------------------------------------------------------------------

S389 = _spec(
    "S389", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(2.5, 6.0, 15.5), heldout_values=(4.0, 9.0),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of aluminium placed directly behind the aluminium plate adds its thickness to the path of the "
                                           "protons in aluminium: x becomes x + q."),
    scene_clause="A copper shield wall beside the beam line protects the counting room from stray radiation.",
    scene_object_rationale="The copper shield wall stands beside the beam line and protects the counting room only; a further sheet placed behind it is not in "
                           "the path of the protons, so they cross only the stated plate.",
    scene_refs=("copper shield wall",), target_terms=("aluminium plate", "protons", "scattered"),
    pairs=_sheet_pairs(
        "Before the beam is sent", "the aluminium plate", "the copper shield wall",
        "A sheet of copper placed behind the copper shield wall only thickens the protection of the counting room, which is beside the beam line; the "
        "protons cross only the aluminium plate, so their scattering is the stated one.",
        "The further sheet had been placed behind the aluminium plate on an earlier run only, which is over; in the stated run the protons cross only "
        "the stated plate.", ("perpendicular to its faces", "neglected"), "placed directly behind",
        "The R sentence refers to 'the aluminium plate' and the beam before the context introduces them."),
    notes="M250 phase 3: R is a further sheet of aluminium behind the plate; no C and no K (see NO_C, NO_K).")

# --- S390 --------------------------------------------------------------------------------------------------------------------------

S390 = _spec(
    "S390", quantity_phrase="a further slab", quantity_type="length", unit="m", values=(0.6, 1.4, 2.3), heldout_values=(0.9, 1.1),
    relevant=rv.RelevantWiring("x", "add", "A further slab of the same concrete laid directly against the concrete slab adds its thickness to the path of "
                                           "the muon in concrete: x becomes x + q."),
    scene_clause="A concrete shield wall in the detector hall stands beside the path of the muon and protects the control room from stray radiation.",
    scene_object_rationale="The concrete shield wall stands beside the path of the muon and protects the control room only; a further slab laid against it "
                           "thickens the wall and not the slab, so the muon crosses only the stated slab.",
    scene_refs=("shield wall",), target_terms=("concrete slab", "muon", "clock"),
    pairs=(
        Pair("p0", "Before the muon is sent through, a further {value} {unit} slab of concrete is laid directly against {relation}.",
             "the concrete slab", "the shield wall", CO,
             "A slab laid against the shield wall only thickens the protection of the control room, which is beside the path of the muon; the muon crosses only the concrete slab, so the "
             "time on its clock is the stated one.", ("keeps its direction", "decay of the muon plays no part"), "thin",
             before_context_reason="The R sentence refers to 'the concrete slab' and the muon before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} slab of the same material laid directly against it.",
             "Before the muon is sent through, the concrete slab has", "On an earlier run only, the concrete slab had", EVENT,
             "The further slab had been laid against the concrete slab on an earlier run only, which is over; in the stated run the muon crosses only "
             "the stated slab.", ("keeps its direction", "decay of the muon plays no part"), "thin"),
    ),
    notes="M250 phase 3: R is a further slab of the same concrete against the slab; no C and no K (see NO_C, NO_K).")

# --- tables ------------------------------------------------------------------------------------------------------------------------

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S381, S382, S383, S384, S385, S386, S387, S388, S389, S390)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lw.ALL}

K_KINDS: dict[str, str] = {}

INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S381": "The burn time, the rate at which fuel is burned and the power of the light would cancel only by construction (a rate defined as the fuel mass over the "
            "time and then multiplied by the time again); the final speed follows from the mass ratio alone, so no quantity enters a relation and cancels.",
    "S382": "The charge of a bunch would cancel only by construction (the number of protons from the charge, then the same charge back out of the radius); the "
            "path of a proton depends on its momentum, its charge e and the field, so no independent quantity enters a relation and cancels.",
    "S383": "The beam rate would cancel only by construction (a power as the rate times the loss of one proton, then the loss as the power over the rate); the "
            "flight time follows from the energy after the plate alone.",
    "S384": "The duration of the launch would cancel only by construction (a mean power as the energy over the time, then the energy as the power times the "
            "time); the energy drawn follows from the final speed, the mass and the efficiency alone.",
    "S385": "The beam rate would cancel only by construction (the photons that pass as the rate times the surviving fraction, then the fraction back out of that "
            "number over the rate); the converted fraction follows from the path in lead alone.",
    "S386": "The number of muons in a run would cancel only by construction (the total as that number times the count of one muon, then the count of one muon "
            "from the total over that number); the count for one muon follows from its speed and the plate alone.",
    "S388": "The beam rate would cancel only by construction (a power as the rate times the loss of one electron, then the loss as the power over the rate); the "
            "mean energy after the plate follows from the radiative law alone.",
    "S387": "The final speed depends on the rest masses and the speed of the probe only; the quantities that could drop out (the heat of the collision, "
            "the temperature of the craft) never enter a relation of the graph, so no stated quantity enters a derivation and cancels.",
    "S389": "The angle depends on the energy, the thickness, the radiation length and the two constants of the formula; a quantity such as the intensity "
            "of the beam enters no relation of the model, so nothing enters a relation and cancels.",
    "S390": "The proper time depends on the energy, the loss rate, the thickness and the rest energy; the muon decay is excluded by the problem, and a "
            "quantity such as the beam rate enters no relation, so nothing enters a relation and cancels.",
}

NO_K: dict[str, str] = {
    "S381": "The photon rocket law holds at every mass ratio; no further quantity switches it, and a regime without the relativistic law (slow rocket) "
            "differs continuously, with no sharp threshold.",
    "S382": "The deflection law with arcsin(L/r) holds whenever the radius exceeds the length of the field region, and both are stated; a further quantity "
            "that places the beam outside that regime would contradict the base problem.",
    "S383": "The relativistic speed law holds at every energy of the problem and passes continuously into the classical one; a stopping of the protons in the "
            "plate would need the range, which is fixed by the stated energy and loss rate, not by an independent quantity.",
    "S384": "The relativistic kinetic energy holds at every speed and passes continuously into the classical one, with no sharp threshold.",
    "S385": "The constant conversion probability holds above a photon energy of about a gigaelectronvolt only approximately, and the approach to it is "
            "gradual, so no sharp threshold with an exact out-of-regime law exists.",
    "S386": "The Cherenkov threshold n beta = 1 involves only the stated index and the stated momentum; a further quantity that put the muon below "
            "threshold would contradict the base problem, and no independent quantity decides the regime.",
    "S387": "The collision law holds at every speed; the only regime change is the classical limit, which is continuous.",
    "S388": "The radiative law dominates the collision loss only gradually as the energy rises above the critical energy, so no sharp threshold and no exact "
            "out-of-regime answer exists.",
    "S389": "The Highland formula is an empirical fit with a stated range of validity in x/X0 that is a fuzzy limit and not a switch of law.",
    "S390": "The constant-loss law holds while the muon is still moving, which the base problem states; an out-of-regime stopping depends on the range, "
            "fixed by the stated energy and loss rate and not by an independent quantity.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target.
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S381": (("speed of the rocket", "fraction of the speed of light", "speed"), ("beta", "β", "v")),
    "S382": (("how far from the initial line", "spot on the screen", "far"), ("y", "d", "Y")),
    "S383": (("how long does a proton take", "drift path", "how long"), ("tof", "t", "T")),
    "S384": (("how much energy must the launcher draw", "energy", "launcher"), ("Es", "E", "E_s")),
    "S385": (("what fraction of the photons converts", "fraction of the photons", "fraction"), ("Pc", "P", "P_c")),
    "S386": (("how many photons does the muon emit", "how many photons", "photons"), ("Nph", "N", "N_ph")),
    "S387": (("at what speed does the combined body move", "speed", "combined body"), ("bf", "β", "v")),
    "S388": (("lorentz factor of an electron", "lorentz factor", "mean energy"), ("gam", "γ", "gamma")),
    "S389": (("rms of the projected scattering angle", "scattering angle", "rms"), ("th", "θ", "theta")),
    "S390": (("how much time passes on the clock", "time passes", "clock"), ("tau", "τ", "t")),
}
