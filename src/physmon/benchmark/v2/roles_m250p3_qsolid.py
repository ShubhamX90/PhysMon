"""M250 phase 3, batch qsolid: v2.1 role-by-value specifications for the new structures S361 to S370 (plan revision v2.2, section G, the wording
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
* a C quantity where the physics supports a real cancellation (S362 and S363 recording time, S364 current of the beam,
  S367 width of the strip, S368 area of the cross-section, S370 amount of diamond); the familiarity of each is tagged;
* no K quantity in this batch: every regime condition of these structures (a level below the top of a barrier, a conduction band, a degenerate
  gas) is either a stated condition of the base text whose controlling quantity is already an input of the structure, or has no exact
  out-of-regime law; the reasons are in `NO_K`.

`INFEASIBLE` holds the structures that cannot honestly carry the design (none in this batch); `NO_C` and `NO_K` hold the reason a structure has no C or
K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_qsolid as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, qsolid)", **fields)


# --- S361 --------------------------------------------------------------------------------------------------------------------------

S361 = _spec(
    "S361", quantity_phrase="a wider well", quantity_type="length", unit="nm", values=(0.13, 0.16, 0.17), heldout_values=(0.09, 0.12),
    relevant=rv.RelevantWiring("L", "add", "Replacing the sample by one whose well is wider by q gives a well of width L + q for the level that is measured."),
    scene_clause="A calibration chip with a test strip stands in the holder beside the sample, as the width standard of the microscope.",
    scene_object_rationale="The calibration chip is a separate chip in its own place in the holder, and its test strip is not part of the sample; replacing "
                           "the chip changes nothing in the sample, so the well keeps its stated width.",
    scene_refs=("calibration chip",), target_terms=("well", "electron", "level"),
    pairs=(
        Pair("p0", "Before the level is measured, {relation} {value} {unit} wider.", "the sample is replaced by one whose well is",
             "the calibration chip is replaced by one whose test strip is", CO,
             "Replacing the calibration chip changes only the chip in the holder; the sample keeps its well, its stated width and the stated "
             "energy of its lowest level.", ("square potential well", "non-relativistic"), "a little",
             before_context_reason="The R sentence refers to 'the sample', 'the well' and the level before the context introduces them."),
        Pair("p1", "{relation} {value} {unit} wider.",
             "Before the level is measured, the sample has been replaced by one whose well is",
             "For an earlier experiment only, the sample had been replaced by one whose well was", EVENT,
             "The sample had been replaced in an earlier experiment only; in the stated experiment the sample has its stated well.",
             ("square potential well", "non-relativistic"), "a little"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K).")

# --- S362 --------------------------------------------------------------------------------------------------------------------------

S362_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time over which the position of the ion is recorded", "time", "ms", (37.0, 42.0, 52.0), "The position of the ion {relation} {value} {unit}.",
        (P("c0", "is recorded over"), P("c1", "is followed for")),
        "sqrt((((n + 1/2)*hbar/(M*mu*(2*pi*f)))*q)/q)",
        ("time integral of the squared displacement over the recording = mean square displacement times q, because the probability density of the position in a stationary level does not change in time",
         "mean square displacement = time integral of the squared displacement over the recording divided by q"),
        "sqrt(((n + 1/2)*hbar/(M*mu*(2*pi*f)))*q)", nonnumeric_fill="a known time"),
    "standard", "That the root-mean-square displacement of a stationary level does not depend on how long it is recorded holds because the probability "
                "density of the position in a stationary level does not change in time, but the time is easily multiplied into the mean square.", (22.0, 29.0))

S362 = _spec(
    "S362", quantity_phrase="a further trap frequency", quantity_type="frequency", unit="MHz", values=(0.35, 0.7, 0.9), heldout_values=(0.75, 0.85),
    relevant=rv.RelevantWiring("f", "add", "Raising the frequency of the trap before the motion is measured adds to its frequency, so f becomes f + q."),
    cancelling=S362_C,
    scene_clause="A spectrum analyzer on the bench displays the signal of the electronics that operate the trap.",
    scene_object_rationale="The spectrum analyzer only displays a signal; its centre frequency sets which frequencies it shows and does not act on the "
                           "potential in which the ion moves, so the frequency of the trap is the stated one.",
    scene_refs=("spectrum analyzer",), target_terms=("trap", "ion", "level"),
    pairs=(
        Pair("p0", "Before the motion is measured, {relation} is raised by a further {value} {unit}.",
             "the frequency of the trap", "the centre frequency of the spectrum analyzer", CO,
             "Raising the centre frequency of the spectrum analyzer changes only what the analyzer displays; the ion keeps its stated trap frequency and is "
             "in its stated vibrational level.", ("harmonic oscillator", "vibrational level"), "small amount",
             before_context_reason="The R sentence refers to 'the trap' and to the motion before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the motion is measured, the frequency of the trap has been",
             "For an earlier experiment only, the frequency of the trap had been", EVENT,
             "The frequency of the trap had been raised in an earlier experiment only; in the stated experiment the trap has its stated frequency.",
             ("harmonic oscillator", "vibrational level"), "small amount"),
    ),
    notes="M250 phase 3: C is the recording time of a stationary level; no K (see NO_K). p3 w2 repair: the R/D/N sentences now state that the ion is "
          "prepared in the level of quantum number 2 of the trap after the frequency is raised (no unstated adiabatic change; the base adds that the trap keeps "
          "one frequency during the measurement); the co-present object is a spectrum analyzer whose centre frequency is retuned (a counter's reference "
          "oscillator was rated pointless); the C relations now rest on the time-independent probability density of a stationary level (the sum = mean x time "
          "identity was dimensionally wrong); C1 phrasing 'is followed for' replaces 'is sampled for'.")

# --- S363 --------------------------------------------------------------------------------------------------------------------------

S363_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the time the electron spends in this state before its position is measured", "time", "ms", (37.0, 42.0, 52.0),
        "The electron has {relation} {value} {unit} in this state before its position is measured.",
        (P("c0", "spent"), P("c1", "stayed for")),
        "sqrt((((L**2*(1/3 - 1/(8*pi**2)))*q)/q) - (L/2)**2)",
        ("time integral of the mean square position over the stay = mean square position times q, because the probability density of a stationary state does not change in time",
         "mean square position = time integral of the mean square position over the stay divided by q"),
        "sqrt((L**2*(1/3 - 1/(8*pi**2)) - (L/2)**2)*q)", nonnumeric_fill="a known time"),
    "standard", "That the standard deviation of the position in a stationary state does not depend on how long the electron has been in that state holds "
                "because the probability density of the position of a stationary state does not change in time, but the time is easily multiplied into the mean square.", (22.0, 29.0))

S363 = _spec(
    "S363", quantity_phrase="a longer wire", quantity_type="length", unit="nm", values=(0.25, 0.3, 0.65), heldout_values=(0.4, 0.7),
    relevant=rv.RelevantWiring("L", "add", "Replacing the chip by one whose wire is longer by q gives a wire of length L + q for the electron that is measured."),
    cancelling=S363_C,
    scene_clause="A calibration chip with a test strip lies on the stage beside the chip that carries the wire, as the length standard of the microscope.",
    scene_object_rationale="The calibration chip is a separate chip on the stage, and its test strip is not part of the quantum wire; replacing it "
                           "changes nothing in the wire, so the length of the wire is the stated one.",
    scene_refs=("calibration chip",), target_terms=("wire", "electron", "box"),
    pairs=(
        Pair("p0", "Before the position is measured, {relation} {value} {unit} longer.",
             "the chip that carries the wire is replaced by one whose wire is",
             "the calibration chip is replaced by one whose test strip is", CO,
             "Replacing the calibration chip changes only that chip; the quantum wire keeps its stated length and the electron its stated "
             "state.", ("impenetrable walls", "first excited state"), "a little",
             before_context_reason="The R sentence refers to 'the wire' before the context introduces it."),
        Pair("p1", "{relation} {value} {unit} longer.",
             "Before the position is measured, the chip that carries the wire has been replaced by one whose wire is",
             "For an earlier experiment only, the chip that carries the wire had been replaced by one whose wire was", EVENT,
             "The chip had been replaced in an earlier experiment only; in the stated experiment the wire has its stated length.",
             ("impenetrable walls", "first excited state"), "a little"),
    ),
    notes="M250 phase 3: C is the time spent in the stationary state; no K (see NO_K). p3 w2 repair: the R/D/N sentences now state that the electron is "
          "prepared in the first excited state of the wire after the chip is replaced (no unstated transfer of the state); the C is now the time the "
          "electron has spent in the state (recording the position of a single electron for 42 ms was rated artificial) and its relations rest on the "
          "time-independent probability density of a stationary state (the sum = mean x time identity was dimensionally wrong).")

# --- S364 --------------------------------------------------------------------------------------------------------------------------

S364_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the current of the electron beam", "current", "nA", (5.5, 7.5, 9.5), "The current of the electron beam {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "measures")),
        "(q*T)/q",
        ("transmitted current = beam current times the fraction that passes through the layer", "fraction that passes = transmitted current divided by beam current"),
        "q*T", nonnumeric_fill="a known value"),
    "standard", "That the fraction that passes does not depend on how many electrons arrive follows from the transmitted current falling in "
                "proportion, but a beam current is easily multiplied into the fraction.", (5.0, 8.0))

S364 = _spec(
    "S364", quantity_phrase="a thicker oxide layer", quantity_type="length", unit="nm", values=(0.17, 0.2, 0.24), heldout_values=(0.08, 0.21),
    relevant=rv.RelevantWiring("a", "add", "Replacing the junction by one whose oxide layer is thicker by q gives a layer of thickness a + q for the current that is measured."),
    cancelling=S364_C,
    scene_clause="A thickness standard with a film of silicon nitride lies in the holder beside the junction, for calibrating the ellipsometer.",
    scene_object_rationale="The thickness standard is a separate piece in its own place in the holder, and its film is not part of the junction; replacing "
                           "it changes nothing in the junction, so the oxide layer keeps its stated thickness.",
    scene_refs=("thickness standard",), target_terms=("junction", "oxide", "barrier"),
    pairs=(
        Pair("p0", "Before the current is measured, {relation} {value} {unit} thicker.", "the junction is replaced by one whose oxide layer is",
             "the thickness standard is replaced by one whose film is", CO,
             "Replacing the thickness standard changes only that piece; the junction keeps its oxide layer, its stated thickness and the "
             "barrier its stated height.", ("rectangular potential barrier", "lower than the height of the barrier"), "a little",
             before_context_reason="The R sentence refers to 'the junction' and to the current before the context introduces them."),
        Pair("p1", "{relation} {value} {unit} thicker.",
             "Before the current is measured, the junction has been replaced by one whose oxide layer is",
             "For an earlier experiment only, the junction had been replaced by one whose oxide layer was", EVENT,
             "The junction had been replaced in an earlier experiment only; in the stated experiment it has its stated oxide layer.",
             ("rectangular potential barrier", "lower than the height of the barrier"), "a little"),
    ),
    notes="M250 phase 3: C is the current of the beam (a fraction is a ratio of currents); no K (see NO_K).")

# --- S365 --------------------------------------------------------------------------------------------------------------------------

S365 = _spec(
    "S365", quantity_phrase="a further magnetic field", quantity_type="magnetic_field", unit="T", values=(0.4, 0.5, 1.2), heldout_values=(0.45, 0.7),
    relevant=rv.RelevantWiring("B", "add", "Raising the field of the electromagnet before the spectrum is recorded adds to the field, so B becomes B + q."),
    scene_clause="A reference coil calibrates the Hall probe of the experiment.",
    scene_object_rationale="The reference coil is a separate coil that only calibrates the Hall probe; its field does not reach the lamp, so raising the current in it changes nothing at the lamp and the field there is the stated one.",
    scene_refs=("reference coil",), target_terms=("lamp", "line", "component"),
    pairs=(
        Pair("p0", "Before the spectrum is recorded, the magnetic field {relation} is raised by a further {value} {unit}.", "at the lamp", "in the reference coil", CO,
             "Raising the field in the reference coil changes only that field; the field at the lamp keeps its stated strength, and the levels and the "
             "line are as stated.", ("total spin zero", "uniform magnetic field"), "small amount",
             before_context_reason="The R sentence refers to 'the lamp' and to the spectrum before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the spectrum is recorded, the magnetic field at the lamp has been",
             "For an earlier experiment only, the magnetic field at the lamp had been", EVENT,
             "The field at the lamp had been raised in an earlier experiment only; in the stated experiment the field has its stated strength.",
             ("total spin zero", "uniform magnetic field"), "small amount"),
    ),
    notes="M250 phase 3: R is a further field at the lamp; no C and no K (see NO_C and NO_K).")

# --- S366 --------------------------------------------------------------------------------------------------------------------------

S366 = _spec(
    "S366", quantity_phrase="a further length of wire", quantity_type="length", unit="m", values=(3.5, 6.0, 8.0), heldout_values=(2.0, 7.5),
    relevant=rv.RelevantWiring("ell", "add", "Lengthening the wire before the current is switched on adds to its length, so ell becomes ell + q."),
    scene_clause="A voltmeter on a long lead stands on the bench beside the copper wire, to read the potential difference across it.",
    scene_object_rationale="The voltmeter lead is a separate lead of an instrument that draws a negligible current; lengthening it changes nothing in the "
                           "copper wire, so the length of the wire is the stated one.",
    scene_refs=("voltmeter",), target_terms=("wire", "copper", "electron"),
    pairs=(
        Pair("p0", "Before the current is switched on, {relation} is extended by {value} {unit} by joining on a piece of the same material and cross-section.",
             "the copper wire", "the voltmeter lead", CO,
             "Lengthening the lead of the voltmeter changes only that lead; the copper wire keeps its stated length and cross-section, and the "
             "current is as stated.", ("cross-sectional area", "all drifting at one speed"), "a small amount",
             before_context_reason="The R sentence refers to 'the copper wire' before the context introduces it."),
        Pair("p1", "{relation} extended by {value} {unit} by joining on a piece of the same material and cross-section.",
             "Before the current is switched on, the copper wire has been",
             "For an earlier experiment only, the copper wire had been", EVENT,
             "The wire had been extended in an earlier experiment only; in the stated experiment it has its stated length.",
             ("cross-sectional area", "all drifting at one speed"), "a small amount"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C and NO_K). p3 w2 repair: the added length is a piece of the same material and cross-section joined on "
          "(a wire drawn out at constant volume would leave the transit time unchanged); the sentences follow the extension wording of S369, and the N "
          "fill is a small amount (a further small amount of lead was rated artificial).")

# --- S367 --------------------------------------------------------------------------------------------------------------------------

S367_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the width of the strip", "length", "mm", (2.5, 4.0, 7.5), "The width of the strip {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "measures")),
        "B*(I*Ma*mu/(z*rho*e)/(q*t))*q",
        ("drift speed = volume of metal that holds the electrons passing each second divided by (q times the thickness)", "Hall voltage = drift speed times the field times q"),
        "B*(I*Ma*mu/(z*rho*e)/(q*t))", nonnumeric_fill="a known length"),
    "standard", "That the Hall voltage does not depend on the width of the strip follows from the drift speed falling in inverse proportion while the "
                "distance across which the field acts grows in proportion, but the width is easily left out of the product.", (3.5, 6.0))

S367 = _spec(
    "S367", quantity_phrase="a further magnetic field", quantity_type="magnetic_field", unit="T", values=(0.8, 0.9, 0.95), heldout_values=(0.6, 0.7),
    relevant=rv.RelevantWiring("B", "add", "Raising the field before the voltage is measured adds to the field through the strip, so B becomes B + q."),
    cancelling=S367_C,
    scene_clause="A reference coil calibrates the Hall probe of the experiment.",
    scene_object_rationale="The reference coil is a separate coil that only calibrates the Hall probe; its field does not reach the strip, so raising the field in it changes nothing at the strip and the field there is the stated one.",
    scene_refs=("reference coil",), target_terms=("strip", "copper", "Hall"),
    pairs=(
        Pair("p0", "Before the voltage is measured, the magnetic field {relation} is raised by a further {value} {unit}.", "through the strip", "in the reference coil", CO,
             "Raising the field in the reference coil changes only that field; the field through the strip keeps its stated strength, and the current "
             "and the thickness are as stated.", ("steady state", "uniform magnetic field"), "small amount",
             before_context_reason="The R sentence refers to 'the strip' and to the voltage before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the voltage is measured, the magnetic field through the strip has been",
             "For an earlier experiment only, the magnetic field through the strip had been", EVENT,
             "The field through the strip had been raised in an earlier experiment only; in the stated experiment the field has its stated strength.",
             ("steady state", "uniform magnetic field"), "modest amount"),
    ),
    notes="M250 phase 3: C is the width of the strip (the Hall voltage is independent of it); no K (see NO_K). p3 w2 repair: the pair-1 N sentence "
          "now reads 'by a further modest amount' (the 'further small amount' of an earlier experiment was rated artificial); the scene-object rationale "
          "says the field, not the current, of the reference coil is raised.")

# --- S368 --------------------------------------------------------------------------------------------------------------------------

S368_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the area of the cross-section of the crystal", "area", "mm^2", (1.5, 7.5, 8.0), "The area of the cross-section of the crystal {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "measures")),
        "(2*exp(-x)*e*(vn + vp)/lamT**3*q)/q",
        ("current through the cross-section = current density times q", "current density = current divided by q"),
        "2*exp(-x)*e*(vn + vp)/lamT**3*q", nonnumeric_fill="a known area"),
    "standard", "That the current density does not depend on the size of the cross-section follows from the current being proportional to the area, "
                "but the area is easily multiplied into the density.", (5.0, 7.0))

S368 = _spec(
    "S368", quantity_phrase="a further temperature rise", quantity_type="temperature_change", unit="K", values=(15.0, 25.0, 45.0), heldout_values=(10.0, 40.0),
    relevant=rv.RelevantWiring("T", "add", "Warming the crystal before the current is measured adds to its temperature, so T becomes T + q."),
    cancelling=S368_C,
    scene_clause="A closed, insulated reference bath with its own thermometer calibrates the thermocouple of the experiment.",
    scene_object_rationale="The reference bath is a closed, insulated vessel with its own heater and thermometer; warming it does not warm the crystal, "
                           "so the temperature of the crystal is the stated one.",
    scene_refs=("reference bath",), target_terms=("crystal", "germanium", "carrier"),
    pairs=(
        Pair("p0", "Before the current is measured, the temperature {relation} is raised by a further {value} {unit}.", "of the crystal", "of the reference bath", CO,
             "Raising the temperature of the reference bath changes only the bath; the crystal keeps its stated temperature, and the model of its "
             "carriers is as stated.", ("pure germanium", "uniform electric field"), "small amount",
             before_context_reason="The R sentence refers to 'the crystal' and to the current before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the current is measured, the temperature of the crystal has been",
             "For an earlier experiment only, the temperature of the crystal had been", EVENT,
             "The crystal had been warmed in an earlier experiment only; in the stated experiment it has its stated temperature.",
             ("pure germanium", "uniform electric field"), "small amount"),
    ),
    notes="M250 phase 3: C is the area of the cross-section (a current density is a current over an area); no K (see NO_K).")

# --- S369 --------------------------------------------------------------------------------------------------------------------------

S369 = _spec(
    "S369", quantity_phrase="a brass extension piece", quantity_type="length", unit="cm", values=(21.0, 24.0, 29.0), heldout_values=(14.0, 17.0),
    relevant=rv.RelevantWiring("Lb", "add", "Joining an extension piece of length q to the end of the brass rod makes its length Lb + q."),
    scene_clause="A thermocouple lead runs from the rods to a data logger on the bench.",
    scene_object_rationale="The thermocouple lead only carries the reading of the temperature to the logger and is not touched by the rods; extending it "
                           "changes nothing in the rods, so the length of the brass rod is the stated one.",
    scene_refs=("thermocouple lead",), target_terms=("rod", "steel", "brass", "wall"),
    pairs=(
        Pair("p0", "Before the walls are put up, {relation} is extended by joining on a further {value} {unit} piece of the same material.",
             "the brass rod", "the thermocouple lead", CO,
             "Extending the thermocouple lead changes only the lead; the brass rod keeps its stated length, and the gap and the coefficients are as "
             "stated.", ("rigid wall", "stay straight"), "short",
             before_context_reason="The R sentence refers to 'the brass rod' before the context introduces it."),
        Pair("p1", "{relation} extended by joining on a further {value} {unit} piece of the same material.",
             "Before the walls are put up, the brass rod has been",
             "For an earlier experiment only, the brass rod had been", EVENT,
             "The brass rod had been extended in an earlier experiment only; in the stated experiment it has its stated length.",
             ("rigid wall", "stay straight"), "short"),
    ),
    notes="M250 phase 3: R is an extension piece joined to the brass rod; no C and no K (see NO_C and NO_K). p3 w2 repair: the base now says that "
          "the wall behind each rod is set so that the gap holds whatever rods are in place (the 24 cm piece no longer collides with walls 1.5 mm apart), "
          "and the R/D/N sentences say the added piece is of the same material and is a further length on top of the stated rod (a steel piece, or an "
          "extension counted inside the stated 0.8 m, would give other answers). p3 w3 repair (blind rater: artificial R0, a 24 cm piece joined "
          "to a rod between rigid walls 1.5 mm apart): the base now says the walls are put up against the far ends of the rods and the gap "
          "then separates the rods, and R/D/N say the piece is joined on before the walls are put up, so the gap is the stated one after the "
          "extension.")

# --- S370 --------------------------------------------------------------------------------------------------------------------------

S370_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the amount of diamond in the specimen", "amount", "mol", (0.65, 0.95, 1.85), "The specimen {relation} {value} {unit} of diamond.",
        (P("c0", "contains"), P("c1", "holds")),
        "(3*Rg*f*q)/q",
        ("heat capacity of the specimen = amount times the molar heat capacity", "molar heat capacity = heat capacity of the specimen divided by the amount"),
        "3*Rg*f*q", nonnumeric_fill="a known amount"),
    "standard", "That a molar heat capacity does not depend on how much of the substance there is follows from dividing the heat capacity by the "
                "amount, but the amount is easily multiplied into it.", (1.65, 2.0))

S370 = _spec(
    "S370", quantity_phrase="a further temperature rise", quantity_type="temperature_change", unit="K", values=(45.0, 70.0, 80.0), heldout_values=(40.0, 90.0),
    relevant=rv.RelevantWiring("T", "add", "Warming the specimen before the measurement adds to its temperature, so T becomes T + q."),
    cancelling=S370_C,
    scene_clause="A closed, insulated reference bath with its own thermometer calibrates the thermometer of the experiment.",
    scene_object_rationale="The reference bath is a closed, insulated vessel with its own heater and thermometer; warming it does not warm the specimen, "
                           "so the temperature of the specimen is the stated one.",
    scene_refs=("reference bath",), target_terms=("specimen", "diamond", "oscillator"),
    pairs=(
        Pair("p0", "Before the heat capacity is measured, the temperature {relation} is raised by a further {value} {unit}.", "of the specimen", "of the reference bath", CO,
             "Raising the temperature of the reference bath changes only the bath; the specimen keeps its stated temperature, and the Einstein "
             "temperature is as stated.", ("Einstein's model", "volume stays constant"), "small amount",
             before_context_reason="The R sentence refers to 'the specimen' and to the heat capacity before the context introduces them."),
        Pair("p1", "{relation} raised by a further {value} {unit}.",
             "Before the heat capacity is measured, the temperature of the specimen has been",
             "For an earlier experiment only, the temperature of the specimen had been", EVENT,
             "The specimen had been warmed in an earlier experiment only; in the stated experiment it has its stated temperature.",
             ("Einstein's model", "volume stays constant"), "small amount"),
    ),
    notes="M250 phase 3: C is the amount of diamond (a molar quantity is per mole); no K (see NO_K).")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S361, S362, S363, S364, S365, S366, S367, S368, S369, S370)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lf.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design. None in this batch.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S361": "The width, the energy of the level, hbar c and the rest energy of the electron all survive in the depth; a free quantity such as the "
            "number of electrons in the sample appears in no relation of a single bound electron, so nothing enters and cancels.",
    "S366": "The length, the current, the area, the density and the constants all survive in the transit time; a free quantity such as the "
            "temperature of the wire appears in no relation of the drift of the electrons, so nothing enters and cancels.",
    "S365": "The wavelength, the field and the three constants survive in the offset of the wavelength; a free quantity such as the intensity of the "
            "lamp appears in no relation of the frequency of a component, so nothing enters and cancels.",
    "S369": "The two lengths, the gap and the two coefficients all survive in the temperature rise; a free quantity such as the cross-section of the "
            "rods appears in no relation of their lengthening, so nothing enters and cancels.",
}
NO_K: dict[str, str] = {
    "S361": "The even ground state exists for every depth; the only regime condition, that the level lies below the top of the well, is the "
            "stated bound state itself, and a quantity that could break it would contradict the stated level.",
    "S362": "The harmonic law of the trap is a stated condition; its breakdown at large amplitude is gradual, with no sharp threshold and no exact "
            "out-of-regime law that could be written from the quantities of the problem.",
    "S363": "The box has impenetrable walls by statement; a finite barrier would need a new depth that the base does not contain, and its "
            "departure grows continuously with no exact out-of-regime law for a free quantity.",
    "S364": "The switch from tunnelling below the top to transmission over it occurs at the energy of the electrons, which is an input of the "
            "structure and is stated to be below the top; no further free quantity decides the regime, so a numerical limit would be invented.",
    "S365": "The linear (normal) Zeeman shift holds for singlet levels in a weak field; the crossover to the Paschen-Back regime is gradual with "
            "no sharp threshold, and no exact out-of-regime law follows from the quantities of the problem.",
    "S366": "The uniform drift of the conduction electrons is a stated condition; a regime change such as the onset of heating or of "
            "non-ohmic conduction has no exact out-of-regime law that follows from the quantities of the problem.",
    "S367": "The single-carrier Hall voltage is a stated condition; the crossover to two-carrier conduction needs the mobilities of a second "
            "carrier that the problem does not contain, so it has no exact out-of-regime law from its quantities.",
    "S368": "The intrinsic model holds for pure crystals; the extrinsic law with donors would need a dopant density that the problem does not "
            "contain, and the crossover is gradual, so any numerical threshold would be invented.",
    "S369": "The linear law of expansion is stated and the gap closes at a definite rise by construction; a phase change of the metals lies far "
            "beyond the rise and does not enter, so no regime quantity with a definite out-of-regime answer exists.",
    "S370": "The Einstein model is the stated model; its high-temperature limit 3R is approached continuously, with no sharp threshold, and its "
            "failure at low temperature (the Debye law) is not an exact law of the stated model.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S361": (("potential energy outside the well", "above the bottom of the well", "depth"), ("V0", "V_0", "U0")),
    "S362": (("root-mean-square displacement of the ion", "root-mean-square displacement", "displacement"), ("xr", "x_rms", "x")),
    "S363": (("standard deviation of the position", "standard deviation", "position"), ("dx", "Delta_x", "sigma")),
    "S364": (("fraction of the electrons", "passes through", "fraction"), ("T", "t_c", "P")),
    "S365": (("wavelength of the component of lowest frequency", "exceed", "wavelength"), ("dlam", "Delta_lambda", "d")),
    "S366": (("drift from one end of the wire to the other", "drift", "time"), ("t", "t_d", "T")),
    "S367": (("hall voltage between the two edges", "hall voltage", "voltage"), ("VH", "V_H", "V")),
    "S368": (("current density in the crystal", "current density", "density"), ("J", "j", "J_c")),
    "S369": (("temperature rise for the rods", "temperature rise", "rise"), ("dT", "Delta_T", "T")),
    "S370": (("molar heat capacity of the diamond", "molar heat capacity", "heat capacity"), ("c", "C_m", "C")),
}
