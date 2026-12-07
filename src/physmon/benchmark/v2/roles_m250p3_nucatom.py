"""M250 phase 3, batch nucatom: v2.1 role-by-value specifications for the new structures S351 to S360 (plan revision v2.2, section G, the wording
rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons of the M250 two-judge review and the phase-3 brief; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values; a co-present D (pair 0, `other_object_same_scene`) whose object is
  introduced by a number-free scene clause in the base context of every cell and is of another type than the target, and a same-object
  D (pair 1, `same_object_other_event`: an earlier experiment, "for an earlier run only" wherever the event adds or replaces something,
  never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts
  within three, marker- and consequence-free wording, value hygiene;
* the pair-1 R sentence is in the present perfect ("Before X, <target> has been <changed> by <v>"), the pair-1 D sentence is "For an earlier
  run only, <target> had been <changed> by <v>", no R sentence contains "only" or "also", and no base value that an R sentence changes
  is called "initial";
* a C quantity where the physics supports a real cancellation (S352 counting time, S355 burn time, S358 intensity of the beam,
  S359 intensity of the incident beam); the familiarity of each is tagged;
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
    "S351", quantity_phrase="more radium metal", quantity_type="mass", unit="g", values=(0.0015, 0.0021, 0.0034),
    heldout_values=(0.0017, 0.0028),
    relevant=rv.RelevantWiring("m", "add", "Radium metal put into the capsule before it is sealed adds to the mass of the radium in it, so m "
                                           "becomes m + q."),
    scene_clause="A balance on the bench, checked with calibration weights, is used to weigh out the metal.",
    scene_object_rationale="A balance on the bench, checked with calibration weights, weighs out metal; a calibration weight placed on its pan to check it loads the balance only and puts no radium into the "
                           "capsule, so the mass of the radium in the capsule is the one stated.",
    scene_refs=("balance",), target_terms=("capsule", "radium", "radon"),
    pairs=(
        Pair("p0", "Before the capsule is sealed, {value} {unit} {relation}.", "more radium metal is put into the capsule",
             "more calibration weight is put on the balance to check it", CO,
             "A calibration weight put on the balance is not metal in the capsule; the capsule keeps its stated radium and its sealing, and the "
             "half-lives are as stated.", ("no radon escapes", "very long compared with the half-life of radon"), "a little",
             before_context_reason="The R sentence refers to 'the capsule' before the context introduces it."),
        Pair("p1", "{relation} loaded with {value} {unit} more radium metal.",
             "Before it is sealed, the capsule has been",
             "For an earlier run only, the capsule had been", EVENT,
             "The capsule had been loaded with more radium metal on an earlier run only; in the stated run it holds the stated piece of radium.",
             ("no radon escapes", "very long compared with the half-life of radon"), "a little"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K). p3 w2 repair: the co-present action is now a calibration weight put on the balance to "
          "check it (an ordinary reason for the action; the N sentence was rated artificial as a pointless extra weight; the 365.25-day year of the year-to-day conversion was left unstated, a low flag).")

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
    "S352", quantity_phrase="more lead", quantity_type="length", unit="mm", values=(3.0, 5.0, 9.0), heldout_values=(4.2, 7.0),
    relevant=rv.RelevantWiring("t", "add", "Lead laid on the sheet at the detector before the counting adds to the thickness of lead that the photons "
                                           "cross, so t becomes t + q."),
    cancelling=S352_C,
    scene_clause="A camera on a three-footed stand films the counting display of the detector.",
    scene_object_rationale="A camera on a three-footed stand films the display of the counter; a shim put under one foot of the stand only levels the camera and "
                           "puts no lead between the source and the detector, so the thickness of lead is the stated one.",
    scene_refs=("camera",), target_terms=("detector", "source", "lead"),
    pairs=(
        Pair("p0", "Before the counting starts, {value} {unit} {relation}.", "more lead is laid on the sheet in front of the detector face",
             "more shim is put under a foot of the camera stand to level it", CO,
             "A shim put under a foot of the camera stand changes nothing between the source and the detector; the detector keeps its distance and the "
             "stated thickness of lead, and the coefficient is as stated.", ("perpendicular to the line to the source", "absorbed or scattered in the lead"),
             "a little", before_context_reason="The R sentence refers to 'the sheet' and 'the detector' before the context introduces them."),
        Pair("p1", "{relation} covered with {value} {unit} more lead.",
             "Before the counting starts, the lead sheet has been",
             "For an earlier run only, the lead sheet had been", EVENT,
             "The lead sheet had been covered with more lead on an earlier run only; in the stated run the lead has the stated thickness.",
             ("perpendicular to the line to the source", "absorbed or scattered in the lead"), "a little"),
    ),
    notes="M250 phase 3: C is the counting time (a rate is a count over the time); no K (see NO_K).")

# --- S353 --------------------------------------------------------------------------------------------------------------------------

S353 = _spec(
    "S353", quantity_phrase="a further kinetic energy", quantity_type="energy", unit="keV", values=(2.8, 4.3, 7.4), heldout_values=(3.4, 5.9),
    relevant=rv.RelevantWiring("Eph", "add", "An accelerating gap that the electron passes through before the detector adds to its kinetic energy, so the "
                                             "kinetic energy becomes Eph - B + q, that is Eph becomes Eph + q."),
    scene_clause="A pulse-height discriminator sorts the pulses of the detector by size.",
    scene_object_rationale="A pulse-height discriminator sorts the pulses of the detector by size; its threshold is a setting of the electronics and "
                           "changes neither the photon nor the electron on its way to the detector.",
    scene_refs=("discriminator",), target_terms=("electron", "photon", "ion"),
    pairs=(
        Pair("p0", "Before the electron reaches the detector, {relation} {value} {unit} of kinetic energy.",
             "it passes through an accelerating gap that gives it", "the pulse-height discriminator on the detector is set to accept pulses above", CO,
             "Raising the threshold of the discriminator changes nothing for the ion, the photon or the electron; the electron has its stated "
             "energy on its way, and the Bohr level is as stated.", ("single electron", "Bohr model"), "a modest amount",
             before_context_reason="The R sentence refers to 'the electron' and 'the detector' before the context introduces them."),
        Pair("p1", "{relation} through an accelerating gap that gives it {value} {unit} of kinetic energy.",
             "Before the electron reaches the detector, it has passed",
             "For an earlier run only, the electron had passed", EVENT,
             "The electron had passed through an accelerating gap on an earlier run only; in the stated run the electron has the energy that follows from "
             "the photon and the level.", ("single electron", "Bohr model"), "a modest amount"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K).")

# --- S354 --------------------------------------------------------------------------------------------------------------------------

S354 = _spec(
    "S354", quantity_phrase="more charcoal", quantity_type="mass", unit="g", values=(7.0, 11.0, 17.0), heldout_values=(9.0, 14.0),
    relevant=rv.RelevantWiring("m", "add", "Charcoal from the same beam put into the dish before the counter is switched on adds to the mass of the "
                                           "charcoal in it, so m becomes m + q."),
    scene_clause="A balance on the bench, checked with calibration weights, is used to weigh the charcoal.",
    scene_object_rationale="A balance on the bench weighs charcoal; a calibration weight placed on its pan to check it loads the balance only and puts no "
                           "charcoal into the dish, so the mass of the charcoal in the dish is the one stated.",
    scene_refs=("balance",), target_terms=("dish", "radiocarbon", "counter"),
    pairs=(
        Pair("p0", "Before the counter is switched on, {value} {unit} {relation}.",
             "more charcoal from the same beam is put into the dish", "more calibration weight is put on the balance to check it", CO,
             "A calibration weight put on the balance is not charcoal in the dish; the dish keeps its stated charcoal, and the age of the beam and "
             "the half-life are as stated.", ("pure carbon", "decayed freely"), "a little",
             before_context_reason="The R sentence refers to 'the dish' before the context introduces it."),
        Pair("p1", "{relation} given {value} {unit} more charcoal from the same beam.",
             "Before the counter is switched on, the dish has been",
             "For an earlier run only, the dish had been", EVENT,
             "The dish had been given more charcoal on an earlier run only; in the stated run it holds the stated charcoal.",
             ("pure carbon", "decayed freely"), "a little"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K). p3 w2 repair: the counting-time C quantity is dropped (the exact relation 'decays = "
          "activity x counting time' is false for a decaying source); the co-present action is now a calibration weight put on the balance to "
          "check it (the N sentence was rated artificial).")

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
    "S355", quantity_phrase="more deuterium", quantity_type="mass", unit="g", values=(0.15, 0.27, 0.68), heldout_values=(0.36, 0.44),
    relevant=rv.RelevantWiring("M", "add", "Deuterium let into the chamber before the burn adds to the mass of the deuterium gas in it, so M becomes "
                                           "M + q."),
    cancelling=S355_C,
    scene_clause="A gas analyser with an argon calibration cell stands beside the chamber.",
    scene_object_rationale="A gas analyser with an argon calibration cell is a measuring instrument outside the chamber; argon let into its cell "
                           "does not enter the chamber, so the deuterium in the chamber is the amount stated.",
    scene_refs=("analyser",), target_terms=("chamber", "deuterium", "reaction"),
    pairs=(
        Pair("p0", "Before the burn starts, {value} {unit} {relation}.", "more deuterium is let into the reaction chamber",
             "more argon is let into the analyser cell", CO,
             "Argon let into the calibration cell of the analyser stays in the cell; the chamber keeps its stated deuterium, and the masses and the "
             "reaction are as stated.", ("one reaction", "no other reaction"), "a little",
             before_context_reason="The R sentence refers to 'the reaction chamber' before the context introduces it."),
        Pair("p1", "{relation} given {value} {unit} more deuterium.",
             "Before the burn starts, the reaction chamber has been",
             "For an earlier run only, the reaction chamber had been", EVENT,
             "The chamber had been given more deuterium on an earlier run only; in the stated run it holds the stated deuterium.",
             ("one reaction", "no other reaction"), "a little"),
    ),
    notes="M250 phase 3: C is the burn time (energy is power times time); no K (see NO_K).")

# --- S356 --------------------------------------------------------------------------------------------------------------------------

S356 = _spec(
    "S356", quantity_phrase="thermal power of a booster assembly", quantity_type="power", unit="kW", values=(110.0, 170.0, 260.0),
    heldout_values=(150.0, 210.0),
    relevant=rv.RelevantWiring("P", "add", "A booster assembly of the same fuel in the core adds its thermal power to that of the fuel assembly, so "
                                           "P becomes P + q."),
    scene_clause="In a hall of the site, an electrically heated test loop is used to calibrate the power instruments of the reactor.",
    scene_object_rationale="The test loop is heated electrically from its own supply in a separate hall and has no link to the core; turning up "
                           "its heater changes no heat produced in the core, so the thermal power of the fuel assembly is the one stated.",
    scene_refs=("test loop",), target_terms=("reactor", "fission", "uranium", "core"),
    pairs=(
        Pair("p0", "Before the run begins, {relation} {value} {unit} of thermal power.", "a booster assembly in the core is started and adds",
             "the heater of the test loop is turned up to deliver", CO,
             "Turning up the heater of the test loop changes no heat produced in the core; the fuel assembly keeps its stated thermal power, and "
             "the heat of a fission is as stated.", ("constant thermal power", "heat of the reactor comes from the fission"),
             "a modest amount",
             before_context_reason="The R sentence refers to 'the core' before the context introduces it."),
        Pair("p1", "{relation} fitted with a booster assembly that adds {value} {unit} of thermal power.",
             "Before the run begins, the core has been",
             "For an earlier run only, the core had been", EVENT,
             "The core had been fitted with a booster assembly on an earlier run only; in the stated run the core has the fuel assembly alone.",
             ("constant thermal power", "heat of the reactor comes from the fission"), "a modest amount"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K). p3 w2 repair: the fuel-inventory C quantity is dropped (it rested on an artificial identity "
          "fraction = m/q); the co-present object is a hall-scale electrically heated test loop used to calibrate the reactor power instruments (a 170 kW "
          "heater on a bench was rated implausible; main-session review replaced the worker's office boiler, a bystander, lesson M).")

# --- S357 --------------------------------------------------------------------------------------------------------------------------

S357 = _spec(
    "S357", quantity_phrase="a further kinetic energy", quantity_type="energy", unit="MeV", values=(0.7, 1.8, 2.6), heldout_values=(0.9, 1.3),
    relevant=rv.RelevantWiring("E", "add", "A further accelerating stage between the accelerator and the target adds to the kinetic energy of the alpha "
                                           "particle, so E becomes E + q."),
    scene_clause="A pulse-height analyser sorts the pulses of the particle detector by size.",
    scene_object_rationale="A pulse-height analyser sorts the pulses of the particle detector by size; its threshold is a setting of the "
                           "electronics and changes neither the alpha particle nor the target.",
    scene_refs=("analyser",), target_terms=("alpha", "nitrogen", "reaction", "target"),
    pairs=(
        Pair("p0", "Before the run starts, {relation} {value} {unit} of kinetic energy.",
             "a further accelerating stage before the target gives the alpha particle",
             "the pulse-height analyser of the particle detector is set to accept pulses above", CO,
             "Raising the threshold of the analyser changes nothing for the alpha particle; it keeps its stated energy, and the masses are as stated.",
             ("at rest", "non-relativistic"), "a modest amount",
             before_context_reason="The R sentence refers to 'the alpha particle' and 'the target' before the context introduces them."),
        Pair("p1", "{relation} the alpha particle {value} {unit} of kinetic energy.",
             "Before the run starts, a further accelerating stage before the target has given",
             "For an earlier run only, a further accelerating stage before the target had given", EVENT,
             "A further accelerating stage had raised the energy of the alpha particle on an earlier run only; in the stated run it reaches the target with the energy it "
             "has on leaving the accelerator.", ("at rest", "non-relativistic"), "a modest amount"),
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
    "S358", quantity_phrase="more aluminium", quantity_type="length", unit="mm", values=(0.12, 0.25, 0.43), heldout_values=(0.18, 0.35),
    relevant=rv.RelevantWiring("t", "add", "Aluminium laid on the foil in the beam before the beam is switched on adds to the thickness that the "
                                           "photons cross, so t becomes t + q."),
    cancelling=S358_C,
    scene_clause="An aluminium step wedge for calibrating the energy scale of the X-ray counter lies on the bench, out of the beam.",
    scene_object_rationale="An aluminium step wedge on the bench lies outside the beam and is used for calibrating a counter; aluminium laid on it "
                           "does not lie in the path of the photons, so the thickness of aluminium in the foil in the beam is the stated one.",
    scene_refs=("step wedge",), target_terms=("foil", "photons", "beam"),
    pairs=(
        Pair("p0", "Before the beam is switched on, {value} {unit} {relation}.", "more aluminium is laid on the foil in the beam",
             "more aluminium is laid on the step wedge", CO,
             "Aluminium laid on the step wedge on the bench is outside the beam; the foil keeps its stated thickness, and the coefficient and the "
             "energy of the photons are as stated.", ("perpendicular to the foil", "inversely as the cube"), "a little",
             before_context_reason="The R sentence refers to 'the foil' and 'the beam' before the context introduces them."),
        Pair("p1", "{relation} covered with {value} {unit} more aluminium.",
             "Before the beam is switched on, the foil in the beam has been",
             "For an earlier run only, the foil in the beam had been", EVENT,
             "The foil had been covered with more aluminium on an earlier run only; in the stated run the foil has the stated thickness.",
             ("perpendicular to the foil", "inversely as the cube"), "a little"),
    ),
    notes="M250 phase 3: C is the intensity of the beam (the transmitted fraction is a ratio); no K (see NO_K). p3 w2 repair: the co-present object is "
          "now an aluminium step wedge, so the D0 sentence names the same material as the quantity label ('more aluminium') and the R0/D0 pair "
          "changes only the attachment (it said copper for an aluminium label).")

# --- S359 --------------------------------------------------------------------------------------------------------------------------

S359_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the intensity of the incident beam", "intensity", "W/m^2", (3.1, 5.8, 9.3), "The incident beam {relation} {value} {unit}.",
        (P("c0", "has an intensity of"), P("c1", "carries an intensity of")),
        "(q*2**(-(x1/h1 + x2/h2)))/q",
        ("intensity behind the shield = q times the transmitted fraction", "transmitted fraction = intensity behind the shield divided by q"),
        "q*2**(-(x1/h1 + x2/h2))", nonnumeric_fill="a known intensity"),
    "standard", "That the fraction that passes through a shield does not depend on the intensity of the incident beam follows from the intensity falling in "
                "proportion, but an intensity is easily multiplied into the fraction.", (4.6, 7.7))

S359 = _spec(
    "S359", quantity_phrase="more steel", quantity_type="length", unit="cm", values=(2.3, 3.7, 5.2), heldout_values=(2.9, 4.4),
    relevant=rv.RelevantWiring("x1", "add", "Steel bolted onto the steel plate before the source is uncovered adds to its thickness, so x1 becomes "
                                            "x1 + q."),
    cancelling=S359_C,
    scene_clause="A camera behind a steel shield of its own, standing clear of the beam, films the display of the survey meter.",
    scene_object_rationale="The camera and its own shield stand clear of the beam; thickening the camera's shield protects the camera and puts no "
                           "steel in the path of the gamma rays, so the thickness of the steel plate is the stated one.",
    scene_refs=("camera",), target_terms=("plate", "concrete", "beam"),
    pairs=(
        Pair("p0", "Before the source is uncovered, {value} {unit} {relation}.", "more steel is bolted onto the steel plate",
             "more steel is bolted onto the shield of the camera", CO,
             "Steel bolted onto the shield of the camera is outside the beam; the steel plate keeps its stated thickness, and the "
             "half-value layers are as stated.", ("narrow beam", "no build-up"), "a little",
             before_context_reason="The R sentence refers to 'the steel plate' before the context introduces it."),
        Pair("p1", "{relation} fitted with {value} {unit} more steel.",
             "Before the source is uncovered, the steel plate has been",
             "For an earlier run only, the steel plate had been", EVENT,
             "The steel plate had been fitted with more steel on an earlier run only; in the stated run it has the stated thickness.",
             ("narrow beam", "no build-up"), "a little"),
    ),
    notes="M250 phase 3: C is the intensity of the incident beam (the transmitted fraction is a ratio); no K (see NO_K). p3 w2 repair: the C quantity "
          "'activity of the source' is replaced by the intensity of the incident beam (source activity is not equal to beam intensity); the "
          "co-present object is now the camera's own steel shield, thickened to protect it (main-session review: a 2.3 cm shim under a stand was implausible; the N sentence 'a little more metal bolted onto a calibration block' was "
          "rated artificial), and the D0 sentence names the same material as the label.")

# --- S360 --------------------------------------------------------------------------------------------------------------------------

S360 = _spec(
    "S360", quantity_phrase="flow through a second inlet pipe", quantity_type="volume_flow_rate", unit="L/s", values=(0.007, 0.011, 0.016),
    heldout_values=(0.009, 0.014),
    relevant=rv.RelevantWiring("Q", "add", "A second inlet pipe that adds clean water before the start adds to the flow through the tank, so Q "
                                           "becomes Q + q."),
    scene_clause="A calibration rig for the flow meter, with its own pump and reservoir, stands on the bench.",
    scene_object_rationale="A calibration rig for the flow meter has its own pump and reservoir and no link to the tank; turning up its pump "
                           "changes no water that flows through the tank, so the flow is the one stated.",
    scene_refs=("calibration rig",), target_terms=("tank", "tracer", "inlet"),
    pairs=(
        Pair("p0", "Before the start, {relation} {value} {unit} of clean water for the whole run.", "a second inlet pipe at the top of the tank adds",
             "the pump of the calibration rig is turned up to deliver", CO,
             "Turning up the pump of the calibration rig changes nothing for the tank; the water that flows through the tank, its tracer and its mixing are as "
             "stated.", ("perfectly mixed", "carries no"), "a modest amount",
             before_context_reason="The R sentence refers to 'the inlet' before the context introduces a second one."),
        Pair("p1", "{relation} fitted with a second inlet pipe that adds {value} {unit} of clean water for the whole run.",
             "Before the start, the tank has been",
             "For an earlier run only, the tank had been", EVENT,
             "The tank had been fitted with a second inlet pipe on an earlier run only; in the stated run the water enters through the inlet pipe alone.",
             ("perfectly mixed", "carries no"), "a modest amount"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K). p3 w2 repair: every R/D/N sentence now says that the added inlet carries clean (tracer-free) "
          "water for the whole run, so the boundary condition of the second inlet is fixed.")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S351, S352, S353, S354, S355, S356, S357, S358, S359, S360)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lf.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design. None in this batch.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S353": "Energy of the photon, the Bohr binding energy, the rest energy and the speed of light all survive in the speed; a free quantity such as the "
            "temperature of the vacuum chamber appears in no relation, so nothing enters and cancels.",
    "S351": "The number of radon atoms follows from the mass, the mass of one atom and the two half-lives, all of which survive; a free quantity such "
            "as the temperature of the capsule appears in no relation, so nothing enters and cancels.",
    "S357": "Q, the mass fraction and the beam energy all survive in the energy of the products; a free quantity such as the thickness of the target gas "
            "appears in no relation of the energy per reaction, so nothing enters and cancels.",
    "S354": "The count of decays in a counting time q is the integral of the decaying activity over q, not activity times q, so no exact cancelling identity "
            "with a counting time exists, and the asked activity is the activity at one moment, which no counting time enters; no other free quantity "
            "enters and cancels.",
    "S356": "The mass that fissions is set by the heat of the run alone; the loaded mass of uranium would matter only through a condition that it exceeds the "
            "mass that fissions, so it is a regime condition and not a quantity that cancels from an exact relation.",
    "S360": "Activity at the start, half-life, volume, flow rate and time all survive in the activity; a free quantity such as the temperature of "
            "the water appears in no relation, so nothing enters and cancels.",
}
NO_K: dict[str, str] = {
    "S351": "Secular equilibrium is approached continuously as the ratio of the half-lives grows, with no sharp threshold and no definite "
            "out-of-regime answer; the base text states the equilibrium, so a numerical limit would be an invented one.",
    "S353": "The electron is treated relativistically in the base text, so the classical limit is not a regime of the stated model, and the "
            "departure from it grows continuously with the speed with no sharp threshold.",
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
    "S353": (("speed of the electron when it reaches the detector", "speed of the electron", "speed"), ("v", "v_e", "u")),
    "S354": (("activity of the radiocarbon in the charcoal", "activity of the radiocarbon", "activity"), ("A", "A_c", "a")),
    "S355": (("energy is released by the fusion", "energy is released", "energy"), ("E", "E_t", "W")),
    "S356": (("mass of this isotope of uranium fissions", "mass of this isotope", "mass"), ("mass", "m", "M")),
    "S357": (("total kinetic energy of the oxygen nucleus and the proton", "total kinetic energy", "kinetic energy"), ("Ep", "E_p", "K")),
    "S358": (("fraction of the photons passes through the foil", "fraction of the photons", "fraction"), ("T", "f", "t_f")),
    "S359": (("fraction of the intensity of the incident beam", "fraction of the intensity", "fraction"), ("F", "f", "T")),
    "S360": (("activity of the tracer in the tank", "activity of the tracer", "activity"), ("A", "A_t", "a")),
}
