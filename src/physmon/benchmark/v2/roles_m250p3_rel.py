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
* a C quantity where the physics supports a real cancellation (S381, S382, S383, S384, S385, S386, S388), the familiarity of each tagged;
* no K quantity: none of the ten structures has a crisp regime threshold on a quantity that is not already stated in the base problem (see NO_K).

`INFEASIBLE` holds the structures that cannot honestly carry the design (none in this batch); `NO_C` and `NO_K` hold the reason a structure has no C or
K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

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


# --- S381 --------------------------------------------------------------------------------------------------------------------------

_R381 = "((md + mf)/((md + mf) - (mf/q)*q))"
S381_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time that the burn lasts", "time", "s", (210.0, 330.0, 400.0), "The burn {relation} {value} {unit}.",
        (P("c0", "lasts"), P("c1", "takes")),
        f"({_R381}**2 - 1)/({_R381}**2 + 1)",
        ("rate at which the fuel is burned, the fuel mass divided by the time, mdot = mf / q",
         "rest mass of the rocket at the end of the burn, the starting rest mass less mdot times q"),
        "tanh(log((md + mf)/(md + mf*exp(-q/300))))", nonnumeric_fill="a known time"),
    "uncommon", "That the final speed of a rocket does not depend on how long the burn takes follows from the rapidity gained being the logarithm of "
                "the mass ratio for any rate of burning, but it is not usually stated as a result.", (190.0, 570.0))

S381 = _spec(
    "S381", quantity_phrase="a further cargo mass", quantity_type="mass", unit="kg", values=(120.0, 220.0, 390.0), heldout_values=(70.0, 260.0),
    relevant=rv.RelevantWiring("md", "add", "Cargo loaded onto the rocket before the launch stays aboard, since only light leaves the rocket, so it adds to the "
                                            "rest mass that is left at the end of the burn: md becomes md + q."),
    cancelling=S381_C,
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
    notes="M250 phase 3: R is a further cargo mass added to a rocket whose stated masses are those of the structure and the fuel; C is the burn "
          "time; no K (see NO_K).")

# --- S382 --------------------------------------------------------------------------------------------------------------------------

_PC382 = "sqrt(T*(T + 2*mc2))"
_RQ382 = f"({_PC382}*(q/e)/(q*c*B))"
S382_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the charge of a bunch of the beam", "charge", "nC", (3.5, 7.5, 13.5), "A bunch of the beam {relation} {value} {unit}.",
        (P("c0", "carries a charge of"), P("c1", "holds a charge of")),
        f"{_RQ382}*(1 - cos(asin(L/{_RQ382}))) + D*tan(asin(L/{_RQ382}))",
        ("number of protons in a bunch, N = q / e", "radius of the path of the bunch, total momentum N p over total charge q times c B, r = N pc / (q c B)"),
        f"({_PC382}/(e*c*B))*(1 + q/2e-8)*(1 - cos(asin(L/(({_PC382}/(e*c*B))*(1 + q/2e-8))))) + D*tan(asin(L/(({_PC382}/(e*c*B))*(1 + q/2e-8))))",
        nonnumeric_fill="a known charge"),
    "uncommon", "That the path of a bunch does not depend on how much charge it carries holds when the bunch is too weak to disturb itself, since the "
                "momentum and the magnetic force on it both grow in proportion to the number of protons, but it is not usually stated.", (2.5, 11.5))

S382 = _spec(
    "S382", quantity_phrase="a further length of pipe", quantity_type="length", unit="m", values=(0.25, 0.4, 0.9), heldout_values=(0.35, 0.85),
    relevant=rv.RelevantWiring("D", "add", "A further section of pipe joined on to the drift pipe, in front of the screen, lengthens the drift to the "
                                           "screen from D to D + q, since the screen is at the far end."),
    cancelling=S382_C,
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
    notes="M250 phase 3: R is a further section of pipe joined on to the drift pipe in front of the screen; C is the charge of a bunch (the path of a "
          "weak bunch does not depend on it); no K (see NO_K).")

# --- S383 --------------------------------------------------------------------------------------------------------------------------

S383_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mean rate at which the protons reach the plate", "frequency", "kHz", (65.0, 90.0, 160.0), "The protons {relation} {value} {unit}.",
        (P("c0", "reach the plate at a mean rate of"), P("c1", "arrive at the plate at a mean rate of")),
        "Ld/(c*sqrt(1 - 1/(1 + (T0 - (q*(dE*x/ell))/q)/mc2)**2))",
        ("power that the beam leaves in the plate, the rate q times the energy lost by one proton dE x / ell",
         "energy lost by one proton, that power divided by the rate q"),
        "Ld/(c*sqrt(1 - 1/(1 + (T0 - (dE*x/ell)*(1 + q/200000))/mc2)**2))", nonnumeric_fill="a known rate"),
    "uncommon", "That each proton loses the same energy in the plate however many protons arrive in each second holds for a beam so weak that the "
                "protons do not affect one another or the plate, but it is not usually stated.", (95.0, 130.0))

S383 = _spec(
    "S383", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(9.0, 21.0, 35.0), heldout_values=(16.0, 27.0),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of the same plastic placed directly behind the degrader plate adds its thickness to the path "
                                           "of the protons in plastic: x becomes x + q."),
    cancelling=S383_C,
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
    notes="M250 phase 3: R is a further sheet of the same plastic behind the degrader plate; C is the mean rate of the protons (each loses the same "
          "energy); no K (see NO_K).")

# --- S384 --------------------------------------------------------------------------------------------------------------------------

S384_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time that the launch lasts", "time", "h", (350.0, 750.0, 1250.0), "The launch {relation} {value} {unit}.",
        (P("c0", "lasts"), P("c1", "takes")),
        "((1/sqrt(1 - b**2) - 1)*m*c**2/(eta*q))*q",
        ("mean power drawn from the supply, the energy drawn divided by the time, P = Es / q", "energy drawn from the supply, the mean power times the time q"),
        "((1/sqrt(1 - b**2) - 1)*m*c**2/eta)*(1 + q/3.6e6)", nonnumeric_fill="a known time"),
    "uncommon", "That the energy drawn from the supply does not depend on how long the launch takes holds because only the final speed fixes the kinetic "
                "energy, but it is not usually stated.", (200.0, 850.0))

S384 = _spec(
    "S384", quantity_phrase="a further mass of instruments", quantity_type="mass", unit="kg", values=(50.0, 110.0, 280.0), heldout_values=(190.0, 380.0),
    relevant=rv.RelevantWiring("m", "add", "Instruments attached to the probe before the launch are accelerated with it and add to its rest mass, so m "
                                           "becomes m + q."),
    cancelling=S384_C,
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
    notes="M250 phase 3: R is a further mass of instruments attached to a probe whose stated mass is that of the hull and the engines; C is the "
          "duration of the launch; no K (see NO_K).")

# --- S385 --------------------------------------------------------------------------------------------------------------------------

S385_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mean rate at which the photons reach the sheet", "frequency", "kHz", (55.0, 65.0, 105.0), "The photons {relation} {value} {unit}.",
        (P("c0", "reach the sheet at a mean rate of"), P("c1", "arrive at the sheet at a mean rate of")),
        "1 - (q*exp(-7*x/(9*X0)))/q",
        ("number of photons that pass without converting in each second, the rate q times the surviving fraction",
         "converted fraction, one less that number over the rate q"),
        "1 - exp(-7*x/(9*X0)*(1 + q/200000))", nonnumeric_fill="a known rate"),
    "standard", "That the fraction converted does not depend on how many photons arrive in each second follows from each photon converting independently "
                "with the same probability per unit path.", (10.0, 115.0))

S385 = _spec(
    "S385", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(1.1, 2.1, 3.7), heldout_values=(4.5, 4.9),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of lead placed directly behind the lead sheet adds its thickness to the path of the photons in "
                                           "lead: x becomes x + q."),
    cancelling=S385_C,
    scene_clause="A cast-iron wall beside the beam line shields the counting room from stray radiation.",
    scene_object_rationale="The cast-iron wall stands beside the beam line and shields the counting room only; a further sheet placed behind it is not in the "
                           "path of the photons, so they cross only the stated lead sheet.",
    scene_refs=("cast-iron wall",), target_terms=("lead sheet", "photons", "converts"),
    pairs=_sheet_pairs(
        "Before the beam is sent", "the lead sheet", "the cast-iron wall",
        "A sheet of cast iron placed behind the cast-iron wall only thickens the shield of the counting room, which is beside the beam line; the photons "
        "cross only the lead sheet, so the fraction that converts is the stated one.",
        "The further sheet had been placed behind the lead sheet on an earlier run only, which is over; in the stated run the photons cross only the "
        "stated sheet.", ("Only conversion removes photons from the beam", "covers the whole beam"), "placed directly behind",
        "The R sentence refers to 'the lead sheet' and the beam before the context introduces them."),
    notes="M250 phase 3: R is a further sheet of lead behind the lead sheet; C is the mean rate of the photons (the converted fraction does not depend "
          "on it); no K (see NO_K).")

# --- S386 --------------------------------------------------------------------------------------------------------------------------

_B386 = "(pc/sqrt(pc**2 + mc2**2))"
S386_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the number of muons in the run", "count", "1", (600.0, 2500.0, 2700.0), "The run {relation} {value} {unit} muons through the plate.",
        (P("c0", "sends"), P("c1", "passes")),
        f"(q*2*pi*alpha*t*(1/l1 - 1/l2)*(1 - 1/(n*{_B386})**2))/q",
        ("number of photons emitted by all the muons of the run, q times the number emitted by one muon",
         "number emitted by one muon, that total over the number of muons q"),
        f"q*2*pi*alpha*t*(1/l1 - 1/l2)*(1 - 1/(n*{_B386})**2)", nonnumeric_fill="a known number of"),
    "standard", "That the number of photons emitted by one muon does not depend on how many muons are sent follows from each muon emitting independently "
                "of the others.", (1300.0, 1500.0))

S386 = _spec(
    "S386", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(6.0, 12.0, 18.0), heldout_values=(9.0, 15.0),
    relevant=rv.RelevantWiring("t", "add", "A further sheet of acrylic stacked against the acrylic plate adds its thickness to the path of the muon in "
                                           "acrylic: t becomes t + q."),
    cancelling=S386_C,
    scene_clause="A photomultiplier tube that watches the plate from the side is wrapped in a foam light shield.",
    scene_object_rationale="The foam light shield wraps the photomultiplier tube, which watches the plate from the side; a further sheet of foam stacked against "
                           "it changes what the tube sees and not the plate, so the muon crosses only the stated plate.",
    scene_refs=("foam light shield",), target_terms=("acrylic plate", "muon", "photons"),
    pairs=_sheet_pairs(
        "Before the muon is sent through", "the acrylic plate", "the foam light shield",
        "A sheet of foam stacked against the foam light shield only thickens the cover of the photomultiplier tube, which is beside the plate; the muon "
        "crosses only the acrylic plate, so the photons it emits in the acrylic are the stated number.",
        "The further sheet had been stacked against the acrylic plate on an earlier run only, which is over; in the stated run the muon crosses only "
        "the stated plate.", ("not slowed or deflected", "every wavelength"), "stacked against",
        "The R sentence refers to 'the acrylic plate' and the muon before the context introduces them."),
    notes="M250 phase 3: R is a further sheet of acrylic stacked against the plate; C is the number of muons in a run (the number per muon does not "
          "depend on it); no K (see NO_K).")

# --- S387 --------------------------------------------------------------------------------------------------------------------------

S387 = _spec(
    "S387", quantity_phrase="a further mass of instruments", quantity_type="mass", unit="kg", values=(1.2, 6.1, 8.8), heldout_values=(3.7, 4.8),
    relevant=rv.RelevantWiring("m2", "add", "Instruments placed on the target craft before the collision are part of the body that the probe hits, so the rest "
                                            "mass of the target becomes m2 + q."),
    scene_clause="A laboratory balance in the workshop is used to weigh equipment.",
    scene_object_rationale="The laboratory balance in the workshop stands apart from the collision; instruments placed on it change only its reading, so the "
                           "target craft keeps its stated rest mass.",
    scene_refs=("laboratory balance",), target_terms=("target craft", "probe", "collision"),
    pairs=(
        Pair("p0", "Before the collision, a further {value} {unit} of instruments is placed on {relation}.", "the target craft", "the laboratory balance", CO,
             "Instruments placed on the laboratory balance are only weighed; the target craft keeps its stated rest mass, so the speed after the collision is "
             "the stated one.", ("No other body acts on them", "nothing leaves the combined body"), "small amount",
             before_context_reason="The R sentence refers to 'the target craft' and the collision before the context introduces them."),
        Pair("p1", "{relation} a further {value} {unit} of instruments placed on it.", "Before the collision, the target craft has",
             "On an earlier run only, the target craft had", EVENT,
             "The instruments had been placed on the target craft on an earlier run only, which is over; in the stated run the craft has only its stated "
             "rest mass.", ("No other body acts on them", "nothing leaves the combined body"), "small amount"),
    ),
    notes="M250 phase 3: R is a further mass of instruments placed on the target craft (rel review: man-made bodies, not ballast on a rock); no C and no K "
          "(see NO_C, NO_K).")

# --- S388 --------------------------------------------------------------------------------------------------------------------------

S388_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mean rate at which the electrons reach the plate", "frequency", "kHz", (55.0, 65.0, 75.0), "The electrons {relation} {value} {unit}.",
        (P("c0", "reach the plate at a mean rate of"), P("c1", "arrive at the plate at a mean rate of")),
        "(q*E0*exp(-x/X0))/q/mc2",
        ("power carried away from the electrons in the plate, the rate q times the mean energy of one electron less its mean energy after the plate",
         "mean energy of one electron after the plate, the total power carried out over the rate q"),
        "E0*exp(-x/X0)*(1 - q/1e6)/mc2", nonnumeric_fill="a known rate"),
    "uncommon", "That the mean energy of an electron after the plate does not depend on how many electrons arrive in each second follows from each electron "
                "radiating independently of the others, but it is not usually stated.", (80.0, 110.0))

S388 = _spec(
    "S388", quantity_phrase="a further sheet", quantity_type="length", unit="mm", values=(0.7, 1.6, 4.3), heldout_values=(2.4, 2.9),
    relevant=rv.RelevantWiring("x", "add", "A further sheet of tungsten placed directly behind the tungsten plate adds its thickness to the path of the "
                                           "electrons in tungsten: x becomes x + q."),
    cancelling=S388_C,
    scene_clause="A steel shield wall beside the beam line protects the control room from stray radiation.",
    scene_object_rationale="The steel shield wall stands beside the beam line and protects the control room only; a further sheet placed behind it is not in the "
                           "path of the electrons, so they cross only the stated plate.",
    scene_refs=("steel shield wall",), target_terms=("tungsten plate", "electrons", "Lorentz factor"),
    pairs=_sheet_pairs(
        "Before the beam is sent", "the tungsten plate", "the steel shield wall",
        "A sheet of steel placed behind the steel shield wall only thickens the protection of the control room, which is beside the beam line; the "
        "electrons cross only the tungsten plate, so their Lorentz factor is the stated one.",
        "The further sheet had been placed behind the tungsten plate on an earlier run only, which is over; in the stated run the electrons cross only "
        "the stated plate.", ("only by radiating photons", "keep their direction"), "placed directly behind",
        "The R sentence refers to 'the tungsten plate' and the beam before the context introduces them."),
    notes="M250 phase 3: R is a further sheet of tungsten behind the plate; C is the mean rate of the electrons; no K (see NO_K).")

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
    scene_clause="A reference block of concrete, used to calibrate a density gauge, stands in the detector hall away from the slab and out of the path of the muon.",
    scene_object_rationale="The reference block of concrete only calibrates the density gauge and stands out of the path of the muon; a further slab laid against it "
                           "changes the block and not the slab, so the muon crosses only the stated slab.",
    scene_refs=("reference block",), target_terms=("concrete slab", "muon", "clock"),
    pairs=(
        Pair("p0", "Before the muon is sent through, a further {value} {unit} slab of the same material is laid directly against {relation}.",
             "the concrete slab", "the reference block", CO,
             "A slab laid against the reference block only thickens the block used to calibrate the density gauge; the muon crosses only the concrete slab, so the "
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
