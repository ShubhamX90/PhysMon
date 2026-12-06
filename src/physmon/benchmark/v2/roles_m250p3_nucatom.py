"""M250 phase 3, batch nucatom: v2.1 role-by-value specifications for the new structures S351 to S360 (plan revision v2.2, section G, the wording
rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons of the M250 two-judge review and the phase-3 brief; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values; a co-present D (pair 0, `other_object_same_scene`) whose object is
  introduced by a number-free scene clause in the base context of every cell and is of another type than the target, and a same-object
  D (pair 1, `same_object_other_event`: an earlier experiment, "for an earlier experiment only" wherever the event adds or replaces something,
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts
  within three, marker- and consequence-free wording, value hygiene;
* the pair-1 R sentence is in the present perfect ("Before X, <target> has been <changed> by <v>"), the pair-1 D sentence is "For an earlier
  experiment only, <target> had been <changed> by <v>", no R sentence contains "only" or "also", and no base value that an R sentence changes
  is called "initial";
* a C quantity where the physics supports a real cancellation (S352 counting time, S353 intensity of the beam, S354 counting time, S355 burn time,
  S356 mass of the core, S358 intensity of the beam, S359 activity of the source); the familiarity of each is tagged;
* no K quantity in this batch (no regime condition that could be defended as a sharp threshold; the reasons are in `NO_K`).

`INFEASIBLE` holds the structures that cannot honestly carry the design (none in this batch); `NO_C` and `NO_K` hold the reason a structure has no C or
K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_nucatom as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, nucatom)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S351 --------------------------------------------------------------------------------------------------------------------------

S351 = _spec(
    "S351", quantity_phrase="a further mass of radium", quantity_type="mass", unit="g", values=(0.0015, 0.0021, 0.0034),
    heldout_values=(0.0017, 0.0028),
    relevant=rv.RelevantWiring("m", "add", "Radium metal added to the piece in the capsule before it is sealed adds to the mass of the radium, so m "
                                           "becomes m + q."),
    scene_clause="An open vial of thorium metal stands on the shelf beside the capsule.",
    scene_object_rationale="An open vial of thorium metal on the shelf is a separate container outside the capsule; metal added to it does not reach "
                           "the capsule, so the mass of the radium in the capsule is the stated one.",
    scene_refs=("vial",), target_terms=("capsule", "radium", "radon"),
    pairs=(
        Pair("p0", "Before the capsule is sealed, {relation} is topped up with {value} {unit} more of the metal.", "the radium in the capsule",
             "the thorium in the vial", CO,
             "Metal added to the thorium in the vial stays in the vial; the capsule keeps its stated radium and its stated sealing, and the "
             "half-lives are as stated.", ("no radon escapes", "very long compared with the half-life of radon"), "a modest mass",
             before_context_reason="The R sentence refers to 'the capsule' and 'the radium' before the context introduces them."),
        Pair("p1", "{relation} topped up with {value} {unit} more of the metal.",
             "Before the capsule is sealed, the radium in it has been",
             "For an earlier experiment only, the radium in the capsule had been", EVENT,
             "The radium in the capsule had been topped up in an earlier experiment only; in the stated run the capsule holds its stated mass.",
             ("no radon escapes", "very long compared with the half-life of radon"), "a modest mass"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K).")

# --- S352 --------------------------------------------------------------------------------------------------------------------------

S352_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the counting time", "time", "min", (11.0, 24.0, 47.0), "The photons {relation} {value} {unit}.",
        (P("c0", "are counted for"), P("c1", "are recorded over")),
        "(A*y*Ad/(4*pi*r**2)*exp(-mu*t)*q)/q",
        ("number of photons that reach the detector in the counting time = rate times q", "rate = number of photons divided by q"),
        "A*y*Ad/(4*pi*r**2)*exp(-mu*t)*q", nonnumeric_fill="a known time"),
    "standard", "That a rate does not depend on how long the counting lasts follows from dividing the counts by the time, but the counting time is "
                "easily multiplied into a rate.", (16.0, 34.0))

S352 = _spec(
    "S352", quantity_phrase="a further distance", quantity_type="length", unit="m", values=(0.07, 0.13, 0.31), heldout_values=(0.09, 0.17),
    relevant=rv.RelevantWiring("r", "add", "Moving the detector farther from the source before the counting adds to its distance, so r becomes r + q."),
    cancelling=S352_C,
    scene_clause="A trolley with a gas cylinder for the laboratory stands on the floor beside the bench.",
    scene_object_rationale="A trolley with a gas cylinder on the floor is a separate object outside the detector arrangement; moving it does not "
                           "change the distance from the source to the detector, so that distance is the stated one.",
    scene_refs=("trolley",), target_terms=("detector", "source", "lead"),
    pairs=(
        Pair("p0", "Before the counting starts, {relation} is moved {value} {unit} farther from the source.", "the detector", "the trolley", CO,
             "Moving the trolley changes nothing in the arrangement; the detector keeps its stated distance from the source, and the lead sheet and "
             "its coefficient are as stated.", ("perpendicular to the line to the source", "absorbed or scattered in the lead"), "a modest distance",
             before_context_reason="The R sentence refers to 'the detector' before the context introduces it."),
        Pair("p1", "{relation} moved {value} {unit} farther from the source.",
             "Before the counting starts, the detector has been",
             "For an earlier experiment only, the detector had been", EVENT,
             "The detector had been moved in an earlier experiment only; in the stated run it stands at its stated distance from the source.",
             ("perpendicular to the line to the source", "absorbed or scattered in the lead"), "a modest distance"),
    ),
    notes="M250 phase 3: C is the counting time (a rate is a count over the time); no K (see NO_K).")

# --- S353 --------------------------------------------------------------------------------------------------------------------------

S353_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the intensity of the X-ray beam", "intensity", "W/m^2", (35.0, 62.0, 94.0), "The X-ray beam {relation} {value} {unit}.",
        (P("c0", "has an intensity of"), P("c1", "carries an intensity of")),
        "(q*c*sqrt(2*(Eph - Ry*Z**2/n**2)/mc2))/q",
        ("energy absorbed per second by the ions is proportional to q, which fixes the number of ions that are ionised per second",
         "speed of one electron = (speed with q)/q, where q divides out because every electron has the same energy"),
        "c*sqrt(2*(Eph - Ry*Z**2/n**2)/mc2)*(1 + q/1000)", nonnumeric_fill="a known intensity"),
    "famous", "That the speed of a photoelectron does not depend on the intensity of the light, only on the photon energy, is the well-known content of "
              "the photoelectric effect.", (48.0, 76.0))

S353 = _spec(
    "S353", quantity_phrase="a further photon energy", quantity_type="energy", unit="keV", values=(2.8, 4.3, 7.4), heldout_values=(3.4, 5.9),
    relevant=rv.RelevantWiring("Eph", "add", "A harder X-ray source before the photon is absorbed raises the photon energy, so Eph becomes Eph + q."),
    cancelling=S353_C,
    scene_clause="A calibration beam of electrons for the detector crosses the hutch in its own pipe.",
    scene_object_rationale="A calibration beam of electrons in its own pipe is a different beam outside the ion; its energy has no path to the "
                           "photon that the ion absorbs, so the photon energy is the stated one.",
    scene_refs=("calibration",), target_terms=("photon", "level", "Bohr"),
    pairs=(
        Pair("p0", "Before the absorption, the energy of {relation} is raised by {value} {unit}.", "the photon", "the calibration beam",
             CO,
             "Raising the energy of the calibration beam changes nothing for the ion; the photon keeps its stated energy, and the level and the "
             "Bohr model are as stated.", ("single electron", "Bohr model"), "a modest energy",
             before_context_reason="The R sentence refers to 'the photon' before the context introduces it."),
        Pair("p1", "{relation} raised by {value} {unit}.",
             "Before the absorption, the energy of the photon has been",
             "For an earlier experiment only, the energy of the photon had been", EVENT,
             "The energy of the photon had been raised in an earlier experiment only; in the stated run the photon has its stated energy.",
             ("single electron", "Bohr model"), "a modest energy"),
    ),
    notes="M250 phase 3: C is the intensity of the beam (famous: the photoelectric effect); no K (see NO_K).")

# --- S354 --------------------------------------------------------------------------------------------------------------------------

S354_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the counting time", "time", "min", (13.0, 26.0, 43.0), "The decays {relation} {value} {unit}.",
        (P("c0", "are recorded for"), P("c1", "are counted over")),
        "((lam*N0*exp(-lam*age))*q)/q",
        ("number of decays in the counting time = activity times q", "activity = number of decays divided by q"),
        "(lam*N0*exp(-lam*age))*q", nonnumeric_fill="a known time"),
    "standard", "That an activity does not depend on how long the decays are recorded follows from dividing the counts by the time, but the counting "
                "time is easily multiplied into the activity.", (19.0, 36.0))

S354 = _spec(
    "S354", quantity_phrase="a further mass of charcoal", quantity_type="mass", unit="g", values=(7.0, 11.0, 17.0), heldout_values=(9.0, 14.0),
    relevant=rv.RelevantWiring("m", "add", "Charcoal from the same beam added to the dish before the counter is switched on adds to the mass of "
                                           "the charcoal, so m becomes m + q."),
    cancelling=S354_C,
    scene_clause="A box of drawing charcoal stands beside the counter.",
    scene_object_rationale="A box of drawing charcoal is a separate container outside the dish; charcoal added to it does not reach the dish, so "
                           "the mass of the charcoal in the dish is the stated one.",
    scene_refs=("box",), target_terms=("dish", "radiocarbon", "counter"),
    pairs=(
        Pair("p0", "Before the counter is switched on, {relation} is topped up with {value} {unit} more charcoal from the same beam.", "the dish",
             "the box", CO,
             "Charcoal added to the box stays in the box; the dish keeps its stated charcoal, and the age of the beam and the half-life are as stated.",
             ("pure carbon", "decayed freely"), "a modest mass",
             before_context_reason="The R sentence refers to 'the dish' before the context introduces it."),
        Pair("p1", "{relation} topped up with {value} {unit} more charcoal from the same beam.",
             "Before the counter is switched on, the dish has been",
             "For an earlier experiment only, the dish had been", EVENT,
             "The dish had been topped up in an earlier experiment only; in the stated run it holds its stated mass of charcoal.",
             ("pure carbon", "decayed freely"), "a modest mass"),
    ),
    notes="M250 phase 3: C is the counting time (an activity is a count over the time); no K (see NO_K).")

# --- S355 --------------------------------------------------------------------------------------------------------------------------

S355_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the burn time", "time", "ms", (13.0, 33.0, 52.0), "The deuterium {relation} {value} {unit}.",
        (P("c0", "burns over a time of"), P("c1", "is consumed in")),
        "((M/(mD*mu)*(2*mD - mHe - mn)*uc2/2)/q)*q",
        ("mean power of the burn = energy divided by q", "energy = mean power times q"),
        "(M/(mD*mu)*(2*mD - mHe - mn)*uc2/2)*q", nonnumeric_fill="a known time"),
    "standard", "That the energy released does not depend on how quickly the fuel burns follows from energy equal to power times time, but the burn time "
                "is easily multiplied into an energy.", (21.0, 41.0))

S355 = _spec(
    "S355", quantity_phrase="a further mass of gas", quantity_type="mass", unit="g", values=(0.15, 0.27, 0.68), heldout_values=(0.36, 0.44),
    relevant=rv.RelevantWiring("M", "add", "Deuterium gas added to the chamber before the burn adds to the mass of the gas, so M becomes M + q."),
    cancelling=S355_C,
    scene_clause="An argon bottle for flushing the gas lines stands beside the chamber.",
    scene_object_rationale="A bottle of argon is a separate vessel outside the chamber; gas added to it does not reach the chamber, so the mass of the "
                           "deuterium in the chamber is the stated one.",
    scene_refs=("argon bottle",), target_terms=("chamber", "deuterium", "reaction"),
    pairs=(
        Pair("p0", "Before the burn starts, {value} {unit} of {relation}.", "deuterium is let into the reaction chamber",
             "argon is let into the argon bottle", CO,
             "Argon let into the argon bottle stays in the bottle; the chamber keeps its stated deuterium, and the masses and the reaction are as stated.",
             ("one reaction", "no other reaction"), "a modest mass",
             before_context_reason="The R sentence refers to 'the reaction chamber' before the context introduces it."),
        Pair("p1", "{relation} topped up with {value} {unit} more of the gas.",
             "Before the burn starts, the reaction chamber has been",
             "For an earlier experiment only, the reaction chamber had been", EVENT,
             "The chamber had been topped up in an earlier experiment only; in the stated run it holds its stated mass of deuterium.",
             ("one reaction", "no other reaction"), "a modest mass"),
    ),
    notes="M250 phase 3: C is the burn time (energy is power times time); no K (see NO_K).")

# --- S356 --------------------------------------------------------------------------------------------------------------------------

S356_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the mass of the fissile uranium in the core", "mass", "kg", (8.6, 15.0, 24.0), "The core {relation} {value} {unit} of the fissile uranium.",
        (P("c0", "is loaded with"), P("c1", "holds")),
        "((P*t/Ef*mA*mu)/q)*q",
        ("fraction of the loaded uranium that fissions = mass that fissions divided by q", "mass that fissions = fraction times q"),
        "(P*t/Ef*mA*mu)/q", nonnumeric_fill="a known mass"),
    "standard", "That the mass that fissions does not depend on how much uranium is loaded follows from the heat that sets the number of fissions, "
                "but the loading is easily mixed into the result as a fraction.", (11.0, 17.0))

S356 = _spec(
    "S356", quantity_phrase="a further thermal power", quantity_type="power", unit="kW", values=(110.0, 170.0, 260.0), heldout_values=(150.0, 210.0),
    relevant=rv.RelevantWiring("P", "add", "Raising the power of the reactor before the run adds to its thermal power, so P becomes P + q."),
    cancelling=S356_C,
    scene_clause="A diesel generator for the emergency supply stands in the building beside the reactor.",
    scene_object_rationale="A diesel generator is a separate machine outside the reactor; its output has no path to the heat of the reactor, so the "
                           "thermal power of the reactor is the stated one.",
    scene_refs=("generator",), target_terms=("reactor", "fission", "uranium"),
    pairs=(
        Pair("p0", "Before the run begins, the power of {relation} is raised by {value} {unit}.", "the reactor", "the diesel generator", CO,
             "Raising the output of the generator changes nothing in the reactor; the reactor keeps its stated thermal power, and the heat of a "
             "fission is as stated.", ("constant thermal power", "heat comes from the fission"), "a modest power",
             before_context_reason="The R sentence refers to 'the reactor' before the context introduces it."),
        Pair("p1", "{relation} raised by {value} {unit}.",
             "Before the run begins, the power of the reactor has been",
             "For an earlier experiment only, the power of the reactor had been", EVENT,
             "The power of the reactor had been raised in an earlier experiment only; in the stated run it has its stated thermal power.",
             ("constant thermal power", "heat comes from the fission"), "a modest power"),
    ),
    notes="M250 phase 3: C is the mass of uranium loaded into the core (only the fissioned mass is asked); no K (see NO_K).")

# --- S357 --------------------------------------------------------------------------------------------------------------------------

S357 = _spec(
    "S357", quantity_phrase="a further beam energy", quantity_type="energy", unit="MeV", values=(0.7, 1.8, 2.6), heldout_values=(0.9, 1.3),
    relevant=rv.RelevantWiring("E", "add", "Raising the energy of the alpha beam before the run adds to its kinetic energy, so E becomes E + q."),
    scene_clause="A proton line of the accelerator runs to the neighbouring target hall.",
    scene_object_rationale="A proton line to the neighbouring target hall is a different beam outside the alpha beam; its energy has no path to the "
                           "alpha particle, so the kinetic energy of the alpha particle is the stated one.",
    scene_refs=("proton line",), target_terms=("alpha", "nitrogen", "reaction"),
    pairs=(
        Pair("p0", "Before the run starts, the energy of {relation} is raised by {value} {unit}.", "the alpha beam", "the beam in the proton line", CO,
             "Raising the energy of the proton beam in the proton line changes nothing for the alpha beam; the alpha particle keeps its "
             "stated energy, and the masses are as stated.", ("at rest", "non-relativistic"), "a modest energy",
             before_context_reason="The R sentence refers to 'the alpha beam' before the context introduces the alpha particle."),
        Pair("p1", "{relation} raised by {value} {unit}.",
             "Before the run starts, the energy of the alpha beam has been",
             "For an earlier experiment only, the energy of the alpha beam had been", EVENT,
             "The energy of the alpha beam had been raised in an earlier experiment only; in the stated run the alpha particle has its stated energy.",
             ("at rest", "non-relativistic"), "a modest energy"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K).")

# --- S358 --------------------------------------------------------------------------------------------------------------------------

S358_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the intensity of the X-ray beam", "intensity", "W/m^2", (3.1, 5.8, 9.3), "The beam {relation} {value} {unit}.",
        (P("c0", "has an intensity of"), P("c1", "carries an intensity of")),
        "(q*exp(-mu*t))/q",
        ("intensity behind the foil = q times the transmitted fraction", "transmitted fraction = intensity behind the foil divided by q"),
        "q*exp(-mu*t)", nonnumeric_fill="a known intensity"),
    "standard", "That the fraction that passes through a foil does not depend on the intensity of the beam follows from the intensity falling in "
                "proportion, but an intensity is easily multiplied into the fraction.", (4.6, 7.7))

S358 = _spec(
    "S358", quantity_phrase="a further thickness of foil", quantity_type="length", unit="mm", values=(0.12, 0.25, 0.43), heldout_values=(0.18, 0.35),
    relevant=rv.RelevantWiring("t", "add", "Foil added to the aluminium foil before the beam is switched on adds to its thickness, so t becomes t + q."),
    cancelling=S358_C,
    scene_clause="A film cassette hangs on the wall beside the foil holder.",
    scene_object_rationale="A film cassette on the wall is a separate object outside the beam; foil laid on it has no path to the foil in the "
                           "beam, so the thickness of the foil is the stated one.",
    scene_refs=("cassette",), target_terms=("foil", "photons", "beam"),
    pairs=(
        Pair("p0", "Before the beam is switched on, {value} {unit} of aluminium foil is laid on {relation}.", "the foil in the beam",
             "the film cassette", CO,
             "Foil laid on the film cassette changes nothing in the beam; the foil keeps its stated thickness, and the coefficient and "
             "the energy of the photons are as stated.", ("perpendicular to the foil", "inversely as the cube"), "a modest thickness",
             before_context_reason="The R sentence refers to 'the aluminium foil' before the context introduces it."),
        Pair("p1", "{relation} covered with {value} {unit} more aluminium foil.",
             "Before the beam is switched on, the foil in the beam has been",
             "For an earlier experiment only, the foil in the beam had been", EVENT,
             "The foil had been covered with more foil in an earlier experiment only; in the stated run it has its stated thickness.",
             ("perpendicular to the foil", "inversely as the cube"), "a modest thickness"),
    ),
    notes="M250 phase 3: C is the intensity of the beam (the transmitted fraction is a ratio); no K (see NO_K).")

# --- S359 --------------------------------------------------------------------------------------------------------------------------

S359_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the activity of the source", "activity", "Bq", (2300.0, 5100.0, 8600.0), "The source of the gamma rays {relation} {value} {unit}.",
        (P("c0", "has an activity of"), P("c1", "is rated at an activity of")),
        "(q*2**(-(x1/h1 + x2/h2)))/q",
        ("intensity behind the shield = q times the transmitted fraction", "transmitted fraction = intensity behind the shield divided by q"),
        "q*2**(-(x1/h1 + x2/h2))", nonnumeric_fill="a known activity"),
    "standard", "That the fraction that passes through a shield does not depend on how strong the source is follows from the intensity falling in "
                "proportion, but an activity is easily multiplied into the fraction.", (3700.0, 7400.0))

S359 = _spec(
    "S359", quantity_phrase="a further thickness of steel", quantity_type="length", unit="cm", values=(2.3, 3.7, 5.2), heldout_values=(2.9, 4.4),
    relevant=rv.RelevantWiring("x1", "add", "Steel added to the steel plate before the source is uncovered adds to its thickness, so x1 becomes x1 + q."),
    cancelling=S359_C,
    scene_clause="A storage pit for spent sources lies in the floor of the room.",
    scene_object_rationale="A storage pit in the floor is a separate structure outside the shield; its lid has no path to the beam, so the thickness "
                           "of the steel plate is the stated one.",
    scene_refs=("storage pit",), target_terms=("steel", "concrete", "beam"),
    pairs=(
        Pair("p0", "Before the source is uncovered, {value} {unit} of steel is bolted onto {relation}.", "the steel plate",
             "the lid of the storage pit", CO,
             "Steel bolted onto the lid of the pit changes nothing in the beam; the steel plate keeps its stated thickness, and the half-value layers "
             "are as stated.", ("narrow beam", "no build-up"), "a modest thickness",
             before_context_reason="The R sentence refers to 'the steel plate' before the context introduces it."),
        Pair("p1", "{relation} fitted with {value} {unit} more steel.",
             "Before the source is uncovered, the steel plate has been",
             "For an earlier experiment only, the steel plate had been", EVENT,
             "The steel plate had been fitted with more steel in an earlier experiment only; in the stated run it has its stated thickness.",
             ("narrow beam", "no build-up"), "a modest thickness"),
    ),
    notes="M250 phase 3: C is the activity of the source (a transmitted fraction is a ratio); no K (see NO_K).")

# --- S360 --------------------------------------------------------------------------------------------------------------------------

S360 = _spec(
    "S360", quantity_phrase="a further delay", quantity_type="time", unit="h", values=(1.4, 2.4, 3.7), heldout_values=(1.8, 2.9),
    relevant=rv.RelevantWiring("t", "add", "Putting off the measurement before the tracer is mixed in adds to the time from the start to the measurement, "
                                           "so t becomes t + q."),
    scene_clause="A garden pond lies beside the tank.",
    scene_object_rationale="A garden pond beside the tank is a separate body of water; when its sampling is put off, the tank, its tracer and the "
                           "time of the measurement of the tank are unchanged, so the time to the measurement is the stated one.",
    scene_refs=("pond",), target_terms=("tank", "tracer", "measurement"),
    pairs=(
        Pair("p0", "Before the tracer is mixed into the tank, {relation} is put off by {value} {unit}.", "the measurement",
             "the sampling of the pond", CO,
             "Putting off the sampling at the pond changes nothing for the tank; the measurement of the tank is made at its stated time, and the "
             "flow and the mixing are as stated.", ("perfectly mixed", "carries no"), "a modest delay",
             before_context_reason="The R sentence refers to 'the tank' before the context introduces it."),
        Pair("p1", "{relation} put off by {value} {unit}.",
             "Before the tracer is mixed into the tank, the measurement has been",
             "For an earlier experiment only, the measurement had been", EVENT,
             "The measurement had been put off in an earlier experiment only; in the stated run it is made at its stated time.",
             ("perfectly mixed", "carries no"), "a modest delay"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K).")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S351, S352, S353, S354, S355, S356, S357, S358, S359, S360)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lf.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design. None in this batch.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S351": "The number of radon atoms follows from the mass, the mass of one atom and the two half-lives, all of which survive; a free quantity such "
            "as the temperature of the capsule appears in no relation, so nothing enters and cancels.",
    "S357": "Q, the mass fraction and the beam energy all survive in the energy of the products; a free quantity such as the thickness of the target gas "
            "appears in no relation of the energy per reaction, so nothing enters and cancels.",
    "S360": "Activity at the start, half-life, volume, flow rate and time all survive in the activity; a free quantity such as the temperature of "
            "the water appears in no relation, so nothing enters and cancels.",
}
NO_K: dict[str, str] = {
    "S351": "Secular equilibrium is approached continuously as the ratio of the half-lives grows, with no sharp threshold and no definite "
            "out-of-regime answer; the base text states the equilibrium, so a numerical limit would be an invented one.",
    "S353": "Newtonian mechanics for the electron is a stated condition of the base text, and the departure from it grows continuously with the "
            "speed with no sharp threshold, so a numerical limit would be an arbitrary one.",
    "S358": "The inverse-cube law of absorption is the stated model; its range of validity has no sharp edge and no definite out-of-regime law "
            "that could be stated from the quantities of the problem.",
    "S352": "The exponential law of narrow-beam attenuation and the point-source geometry are conditions of the stated situation; a regime "
            "quantity with a definite out-of-regime answer, such as the energy at which pair production sets in, does not change the stated "
            "attenuation coefficient.",
    "S354": "Free decay of the radiocarbon is a condition of the stated situation, and the age is limited only by the sensitivity of a counter, an "
            "equipment rating and not a regime of the physics.",
    "S355": "The reaction is stated to be the only one; its threshold and Coulomb barrier lie far below the energies of a fusing gas and do not enter "
            "the mass-energy bookkeeping, so there is no regime quantity with a definite out-of-regime answer.",
    "S356": "The heat released per fission is a stated constant; no regime change of the physics affects the mass that fissions in the stated run.",
    "S357": "The threshold of the reaction is fixed by the stated masses (it is the beam energy at which the energy of the products vanishes), so a stated "
            "threshold would repeat or contradict the masses and cannot be a free quantity.",
    "S359": "The exponential law of attenuation in each layer is a stated condition; no regime quantity with a definite out-of-regime answer enters "
            "the transmitted fraction at the stated energy.",
    "S360": "The perfect mixing and the first-order loss are stated conditions of the model, and the departure from them grows continuously with no "
            "sharp threshold and no definite out-of-regime answer.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S351": (("mass of the radon in the capsule", "mass of the radon", "mass"), ("mrn", "m_Rn", "m")),
    "S352": (("rate do gamma photons reach", "rate", "photons"), ("R", "R_d", "r")),
    "S353": (("speed of the electron far from the ion", "speed of the electron", "speed"), ("v", "v_e", "u")),
    "S354": (("activity of the radiocarbon in the charcoal", "activity of the radiocarbon", "activity"), ("A", "A_c", "a")),
    "S355": (("energy is released by the fusion", "energy is released", "energy"), ("E", "E_t", "W")),
    "S356": (("mass of this isotope of uranium fissions", "mass of this isotope", "mass"), ("mass", "m", "M")),
    "S357": (("total kinetic energy of the oxygen nucleus and the proton", "total kinetic energy", "kinetic energy"), ("Ep", "E_p", "K")),
    "S358": (("fraction of the photons passes through the foil", "fraction of the photons", "fraction"), ("T", "f", "t_f")),
    "S359": (("fraction of the intensity of the incident beam", "fraction of the intensity", "fraction"), ("F", "f", "T")),
    "S360": (("activity of the tracer in the tank", "activity of the tracer", "activity"), ("A", "A_t", "a")),
}
