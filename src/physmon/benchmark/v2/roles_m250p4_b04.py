"""M500 phase 4, batch b04: v2.1 role-by-value specifications for the new structures S431 to S440 (circuits: AC circuits, resonance, filters,
transformers and power factor; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z of the two-judge
review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED separate component that the base text names as a part
  "as made / as fitted, before any further ..." (a further trimmer capacitor in parallel with the tuning capacitor, further turns on the secondary coil,
  a further resistor in series with the loop, a further cell in series with the battery, a further resistor in series with the second resistor of a ladder, a
  further capacitor across the woofer, a further length of the same cable on the line, a further resistor in series with the divider, a further capacitor in
  the bank), so that no R sentence raises a value the base states (lessons N, W and X);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, has a job in the
  measurement, is of another type than the target and is an ordinary, purposeful action of the same unit as the R quantity: a capacitance meter checked against a
  standard capacitor that is given a further standard capacitor, a search coil of a flux meter that is wound with more turns, a strain-gauge bridge whose trimming
  resistor gets a further resistor, an indicator lamp that is dimmed by a further series resistor, a model locomotive whose bank of cells gets a further cell, a
  moving-coil meter whose multiplier resistor gets a further resistor, a kitchen timer whose decade capacitance box is switched up, a levelling traverse along the
  road that is run out by a further length, an ohmmeter calibrated with a decade resistance box that is switched up, a bench power supply whose smoothing
  reservoir gets a further electrolytic. A different object is used in every structure of the batch. A same-object D (pair 1, `same_object_other_event`: "On an earlier
  occasion only", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three,
  marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "Before X, <a further part> is <joined>", R1 "Before X, <target> has been <joined> ...", D1 "On an earlier
  occasion only, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the resistance of the resistor of a series loop (S431: the frequency at which
  the current amplitude is greatest is where the net reactance is zero, whatever the resistance), the frequency of the source of an ideal transformer (S432: the flux
  and the emf of the secondary both carry the frequency, which cancels), the capacitance of the tuning capacitor (S433: the two half-power frequencies move together and
  their difference is R/L) and the phase of the sinusoidal source when the heater is switched on (S435: the mean of the cross term over a whole number of cycles is zero);
* a K quantity where the physics itself switches law: the breakdown voltage of the dielectric of the capacitor against the peak voltage across it (S434: a capacitor
  that has broken down conducts and holds no voltage) and the breakdown voltage of the two Zener diodes against the peak output (S439: below it the pair
  does not conduct, above it the pair holds the largest voltage at the breakdown voltage). K_out is infeasible in each case because the base states the regime.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not
an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b04 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b04)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"{before}, {subject} has been {action}", f"On an earlier occasion only, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"{before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S431 --------------------------------------------------------------------------------------------------------------------------

S431_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the resistance of the resistor in the loop", "resistance", "Ω", (100.0, 110.0, 180.0), "The resistor in the loop {relation} {value} {unit} of resistance.",
        (P("c0", "has"), P("c1", "is found to have")),
        "sqrt(1/(L*C) + (q**2 - q**2)/L**2)/(2*pi)",
        ("the amplitude of the current is the source amplitude over sqrt(q^2 + X^2), where X = w L - 1/(w C) is the net reactance and q is the resistance",
         "the denominator is least where X = 0, and q enters it only as the constant q^2 added to X^2, so q cancels from the frequency of the least denominator"),
        "sqrt(1/(L*C) - q**2/(2*L**2))/(2*pi)", nonnumeric_fill="a known amount"),
    "standard", "That the frequency of greatest current in a series loop does not depend on its resistance, while the frequency of greatest capacitor voltage does, is standard "
                "in AC circuits but not a headline fact.", (130.0, 195.0))

S431 = _spec(
    "S431", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="nF", values=(150.0, 330.0, 820.0), heldout_values=(240.0, 610.0),
    relevant=rv.RelevantWiring("C", "add", "A further trimmer capacitor joined in parallel with the tuning capacitor adds its capacitance to that of the tuning capacitor, so C becomes C + q."),
    cancelling=S431_C,
    scene_clause="A capacitance meter on the bench by the window is checked against a standard capacitor.",
    scene_object_rationale="A capacitance meter checked against a standard capacitor on the bench by the window forms a pair of instruments that holds no part of the "
                           "tuned circuit; clipping a further standard capacitor across the standard capacitor changes only the check of the meter.",
    scene_refs=("standard capacitor",), target_terms=("coil", "tuning", "trimmer", "loop", "source", "resistor"),
    pairs=(
        _pair0("Before the frequency is found", "a further trimmer capacitor is joined in parallel with the tuning capacitor to add",
               "a further standard capacitor is clipped across the standard capacitor to add", "capacitance",
               "Clipping a further standard capacitor across the standard capacitor changes only the check of the capacitance meter; the coil, the tuning capacitor, the "
               "resistor and the source keep their values.", ("ideal", "no resistance"),
               "The R sentence refers to the tuning capacitor and to the frequency before the context introduces them."),
        _pair1("Before the frequency is found", "a further trimmer capacitor", "joined in parallel with the tuning capacitor to add", "capacitance", ("ideal", "no resistance"),
               "The further trimmer capacitor had been in parallel with the tuning capacitor on an earlier occasion only; in the case described the loop holds only the parts "
               "that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further trimmer capacitor in parallel with the tuning capacitor (the base names the capacitance as made, before any trimmer); C is the "
          "resistance of the resistor in the loop (the frequency of greatest current is where the net reactance is zero); no K (see NO_K).")

# --- S432 --------------------------------------------------------------------------------------------------------------------------

S432_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the frequency of the source", "frequency", "Hz", (35.0, 75.0, 420.0), "The source {relation} {value} {unit}.",
        (P("c0", "has a frequency of"), P("c1", "is found to have a frequency of")),
        "(2*pi*q*N2*(sqrt(2)*V1/(2*pi*q*N1))/sqrt(2))**2/RL",
        ("the peak flux in the core follows from the primary: sqrt(2) V1 over (2 pi q N1), which falls as the frequency q rises",
         "the rms emf of the secondary is 2 pi q N2 times that peak flux over sqrt(2), in which q cancels, and the power is its square over RL"),
        "(N2*V1/N1*q/50)**2/RL", nonnumeric_fill="a known value"),
    "standard", "That the output voltage of an ideal transformer does not depend on the frequency of the source, because the flux falls as the frequency rises, is "
                "standard in the theory of transformers but not a headline fact.", (45.0, 95.0))

S432 = _spec(
    "S432", quantity_phrase="further turns of wire", quantity_type="count", unit="turns", values=(14.0, 27.0, 45.0), heldout_values=(21.0, 36.0),
    relevant=rv.RelevantWiring("N2", "add", "Further turns of the same wire wound on the secondary coil add their number to the turns of the coil, so N2 becomes N2 + q."),
    cancelling=S432_C,
    scene_clause="A search coil wired to a flux meter measures the field of a permanent magnet on the bench by the window.",
    scene_object_rationale="A search coil wired to a flux meter measures the field of a permanent magnet; winding more turns on that coil makes it more sensitive and changes only "
                           "the search coil, which has no part in the transformer, its source or the lamp.",
    scene_refs=("search coil",), target_terms=("transformer", "lamp", "secondary", "primary", "source", "iron"),
    pairs=(
        _pair0("Before the lamp is lit", "the secondary coil is wound to add", "the search coil is wound to add", "wire",
               "Winding more turns on the search coil changes that coil alone, which measures the field of a permanent magnet; the transformer, the source and the lamp keep "
               "their values.", ("all the flux links both coils", "plain resistor"), "The R sentence refers to the secondary coil and to the lamp before the context introduces them."),
        _pair1("Before the lamp is lit", "the secondary coil", "wound to add", "wire", ("all the flux links both coils", "plain resistor"),
               "The secondary coil had carried the further turns on an earlier occasion only; in the case described it has its turns as first wound."),
    ),
    notes="M500 phase 4 b04: R is further turns of the same wire on the secondary coil (the base names the turns as first wound, before any extra turns; the lamp is across "
          "the whole secondary coil); C is the frequency of the source (the flux and the secondary emf both carry it); no K (see NO_K).")

# --- S433 --------------------------------------------------------------------------------------------------------------------------

S433_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the capacitance of the capacitor", "capacitance", "μF", (0.33, 2.2, 6.8), "The capacitor {relation} {value} {unit} of capacitance.",
        (P("c0", "has"), P("c1", "is found to have")),
        "((sqrt((R/(2*L))**2 + 1/(L*q)) + R/(2*L)) - (sqrt((R/(2*L))**2 + 1/(L*q)) - R/(2*L)))/(2*pi)",
        ("the two half-power angular frequencies are sqrt((R/2L)^2 + 1/(L q)) + R/(2L) above the peak and sqrt((R/2L)^2 + 1/(L q)) - R/(2L) below it",
         "their difference is R/L, in which the capacitance q has cancelled, and the width in frequency is that over 2 pi"),
        "(sqrt((R/(2*L))**2 + 1/(L*q)) + R/(2*L) - sqrt(1/(L*q)))/(2*pi)", nonnumeric_fill="a known amount"),
    "standard", "That the width of a series resonance curve is R/L whatever the capacitance, which only sets where the curve lies, is standard in AC circuits but not a "
                "headline fact.", (2.7, 4.7))

S433 = _spec(
    "S433", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(14.0, 33.0, 51.0), heldout_values=(22.0, 43.0),
    relevant=rv.RelevantWiring("R", "add", "A further resistor joined in series with the loop adds its resistance to that of the resistor, so R becomes R + q."),
    cancelling=S433_C,
    scene_clause="A strain-gauge bridge for a test beam stands on the bench by the window, with a trimming resistor in one arm.",
    scene_object_rationale="A strain-gauge bridge for a test beam is a circuit of its own that holds no part of the coil, resistor and capacitor loop; a further resistor "
                           "in series with its trimming resistor, to balance the bridge, changes only that bridge.",
    scene_refs=("trimming resistor",), target_terms=("coil", "loop", "capacitor", "source", "amplitude", "frequency"),
    pairs=(
        _pair0("Before the frequencies are found", "a further resistor is joined in series with the loop to add",
               "a further resistor is joined in series with the trimming resistor to add", "resistance",
               "A further resistor in series with the trimming resistor of the strain-gauge bridge changes only the balance of that bridge; the coil, the resistor and the "
               "capacitor keep their values.", ("no resistance", "ideal"),
               "The R sentence refers to the loop and to the frequencies before the context introduces them."),
        _pair1("Before the frequencies are found", "a further resistor", "joined in series with the loop to add", "resistance", ("no resistance", "ideal"),
               "The further resistor had been in the loop on an earlier occasion only; in the case described the loop holds only the parts that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further resistor in series with the loop (the base names the resistance as fitted, before any further resistor); C is the capacitance of "
          "the capacitor (not in the base; it sets where the resonance lies and cancels from the width); no K (see NO_K).")

# --- S434 --------------------------------------------------------------------------------------------------------------------------

S434_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the breakdown voltage of the dielectric of the capacitor", "voltage", "V", (80.0, 120.0, 180.0), "The dielectric of the capacitor {relation} {value} {unit}.",
        (P("k0", "breaks down when the peak voltage across it reaches"), P("k1", "has been found to break down when the peak voltage across it reaches")),
        "sqrt(2)*Vc < q", "0*q", 30.0, nonnumeric_fill="a known voltage"),
    _ko("The problem states that the dielectric of the capacitor does not break down; a dielectric that broke down below the peak voltage across the capacitor would "
        "contradict that statement."),
    (95.0, 160.0))

S434 = _spec(
    "S434", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(11.0, 27.0, 56.0), heldout_values=(18.0, 39.0),
    relevant=rv.RelevantWiring("R", "add", "A further resistor joined in series with the loop adds its resistance to that of the resistor, so R becomes R + q."),
    conditional=S434_K,
    scene_clause="A small indicator lamp on the bench by the window is run from a cell through a resistor.",
    scene_object_rationale="A small indicator lamp run from a cell through a resistor is a circuit of its own that holds no part of the coil, capacitor and resistor loop; a "
                           "further resistor in series with the lamp, to dim it, changes only the lamp.",
    scene_refs=("indicator lamp",), target_terms=("coil", "loop", "capacitor", "source", "dielectric", "voltage"),
    pairs=(
        _pair0("Before the voltage is read", "a further resistor is joined in series with the loop to add", "a further resistor is joined in series with the indicator lamp to add",
               "resistance", "A further resistor in series with the indicator lamp changes only the brightness of that lamp; the coil, the capacitor and the resistor keep "
               "their values.", ("does not break down", "no resistance"), "The R sentence refers to the loop and to the voltage before the context introduces them."),
        _pair1("Before the voltage is read", "a further resistor", "joined in series with the loop to add", "resistance", ("does not break down", "no resistance"),
               "The further resistor had been in the loop on an earlier occasion only; in the case described the loop holds only the parts that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further resistor in series with the loop (the base names the resistance as fitted, before any further resistor); K is the breakdown voltage "
          "of the dielectric of the capacitor (the peak voltage across it stays below it; the foil is a capacitor that has failed and holds no voltage); no C (see NO_C).")

# --- S435 --------------------------------------------------------------------------------------------------------------------------

S435_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the phase of the sinusoidal source when the heater is switched on", "angle", "rad", (0.8, 2.3, 4.9), "The sinusoidal source {relation} {value} {unit} into its cycle when the heater is switched on.",
        (P("c0", "is"), P("c1", "is found to be")),
        "(Vd**2 + Va**2 + 2*sqrt(2)*Vd*Va*(cos(q) - cos(q + 2*pi))/(2*pi))/Rh",
        ("the instantaneous power is (Vd + sqrt(2) Va sin(w t + q))^2 over Rh, with q the phase at the moment of switching on",
         "the cross term 2 sqrt(2) Vd Va sin(w t + q) has a mean over a whole cycle of 2 sqrt(2) Vd Va (cos q - cos(q + 2 pi))/(2 pi), which is zero for every q"),
        "(Vd + sqrt(2)*Va*sin(q))**2/Rh", nonnumeric_fill="a known amount"),
    "standard", "That the mean power of a steady and a sinusoidal voltage in series does not depend on the phase of the sinusoid, over whole cycles, is standard in AC circuits "
                "but not a headline fact.", (1.2, 3.3))

S435 = _spec(
    "S435", quantity_phrase="a further emf", quantity_type="voltage", unit="V", values=(1.5, 3.0, 4.5), heldout_values=(2.1, 3.6),
    relevant=rv.RelevantWiring("Vd", "add", "A further cell put in series with the battery adds its emf to that of the battery, so Vd becomes Vd + q."),
    cancelling=S435_C,
    scene_clause="A model locomotive runs on a test track on the bench by the window, powered by a bank of cells.",
    scene_object_rationale="A model locomotive runs from a bank of cells of its own, which holds no part of the heater circuit; a further cell put in series with that bank, to "
                           "make the locomotive faster, changes only the locomotive.",
    scene_refs=("bank of cells",), target_terms=("heater", "battery", "source", "sinusoidal", "emf"),
    pairs=(
        _pair0("Before the heater is switched on", "a further cell is put in series with the battery to add", "a further cell is put in series with the bank of cells to add",
               "emf", "A further cell in series with the bank of cells of the locomotive changes only the locomotive; the heater, the battery and the sinusoidal source keep "
               "their values.", ("no internal resistance", "pure resistance"), "The R sentence refers to the battery and to the heater before the context introduces them."),
        _pair1("Before the heater is switched on", "a further cell", "put in series with the battery to add", "emf", ("no internal resistance", "pure resistance"),
               "The further cell had been in series with the battery on an earlier occasion only; in the case described the heater is fed by the battery and the source alone."),
    ),
    notes="M500 phase 4 b04: R is a further cell in series with the battery (the base names the emf as fitted, before any further cell); C is the phase of the sinusoidal source "
          "at switching on (the mean of the cross term over whole cycles is zero); no K (see NO_K).")

# --- S436 --------------------------------------------------------------------------------------------------------------------------

S436 = _spec(
    "S436", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(2.7, 5.1, 8.2), heldout_values=(3.9, 6.6),
    relevant=rv.RelevantWiring("R2", "add", "A further resistor joined in series with the second resistor adds its resistance to that of the second resistor, so R2 becomes R2 + q."),
    scene_clause="A moving-coil meter on the bench by the window reads a supply voltage through a multiplier resistor.",
    scene_object_rationale="A moving-coil meter reads a supply voltage through a multiplier resistor and is a circuit of its own that holds no part of the filter; a further "
                           "resistor in series with the multiplier, to extend the range of the meter, changes only that meter.",
    scene_refs=("multiplier resistor",), target_terms=("filter", "capacitor", "junction", "output", "source"),
    pairs=(
        _pair0("Before the output is read", "a further resistor is joined in series with the second resistor to add",
               "a further resistor is joined in series with the multiplier resistor to add", "resistance",
               "A further resistor in series with the multiplier resistor changes only the range of the moving-coil meter; the filter and its source keep their values.",
               ("nothing is connected to the output", "steady alternating state"), "The R sentence refers to the second resistor and to the output before the context introduces them."),
        _pair1("Before the output is read", "a further resistor", "joined in series with the second resistor to add", "resistance",
               ("nothing is connected to the output", "steady alternating state"),
               "The further resistor had been in series with the second resistor on an earlier occasion only; in the case described the ladder holds only the parts that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further resistor in series with the second resistor of the ladder (the base names the resistance as fitted, before any further resistor); "
          "no C and no K (see NO_C, NO_K).")

# --- S437 --------------------------------------------------------------------------------------------------------------------------

S437 = _spec(
    "S437", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(3.3, 6.8, 12.0), heldout_values=(5.6, 9.1),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor joined across the woofer adds its capacitance to that of the first capacitor, so C becomes C + q."),
    scene_clause="A kitchen timer on the bench by the window is set by a decade capacitance box.",
    scene_object_rationale="A kitchen timer is set by a decade capacitance box and is a circuit of its own that holds no part of the crossover; switching the box up, to lengthen "
                           "the timing, changes only the timer.",
    scene_refs=("decade capacitance box",), target_terms=("woofer", "inductor", "amplifier", "crossover", "capacitor"),
    pairs=(
        _pair0("Before the power is found", "a further capacitor is joined across the woofer to add", "the decade capacitance box is switched up to add", "capacitance",
               "Switching up the decade capacitance box changes only the timing of the kitchen timer; the amplifier, the inductor, the capacitor and the woofer keep their values.",
               ("pure resistance", "ideal"), "The R sentence refers to the woofer and to the power before the context introduces them."),
        _pair1("Before the power is found", "a further capacitor", "joined across the woofer to add", "capacitance", ("pure resistance", "ideal"),
               "The further capacitor had been across the woofer on an earlier occasion only; in the case described the crossover holds only the parts that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further capacitor across the woofer (the base names the capacitance as fitted, before any further capacitor); no C and no K (see NO_C, NO_K).")

# --- S438 --------------------------------------------------------------------------------------------------------------------------

S438 = _spec(
    "S438", quantity_phrase="a further length of cable", quantity_type="length", unit="km", values=(1.7, 3.6, 5.9), heldout_values=(2.4, 4.8),
    relevant=rv.RelevantWiring("l", "add", "A further length of the same cable joined on in series with the line lengthens the line, so l becomes l + q."),
    scene_clause="A survey party runs a levelling traverse along the road beside the line.",
    scene_object_rationale="A survey party runs a levelling traverse along the road, which is a measurement of heights and holds no part of the line, the transformer or the load; "
                           "running the traverse further along the road changes only the survey.",
    scene_refs=("levelling traverse",), target_terms=("line", "cable", "load", "transformer", "loss", "wire"),
    pairs=(
        Pair("p0", "Before the loss is found, an extra {value} {unit} {relation}.", "of the same cable is joined on in series with the line",
             "of the levelling traverse is run out along the road", CO,
             "Running the levelling traverse further along the road changes only the survey; the line keeps its length, the transformer its ratio and the load its power.",
             ("no flux leakage", "no reactance"), "length",
             before_context_reason="The R sentence refers to the line and to the loss before the context introduces them."),
        Pair("p1", "{relation} an extra {value} {unit} of the same cable.", "Before the loss is found, the line has been lengthened by",
             "On an earlier occasion only, the line had been lengthened by", EVENT,
             "The line had been lengthened by the extra cable on an earlier occasion only; in the case described the line has its length as laid.",
             ("no flux leakage", "no reactance"), "length"),
    ),
    notes="M500 phase 4 b04: R is a further length of the same cable joined on in series with the line (the base names the length as laid, before any length is joined on); no C "
          "and no K (see NO_C, NO_K).")

# --- S439 --------------------------------------------------------------------------------------------------------------------------

S439_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the breakdown voltage of each Zener diode", "voltage", "V", (6.8, 9.1, 14.0), "Each Zener diode {relation} {value} {unit}.",
        (P("k0", "breaks down in reverse at"), P("k1", "has been found to break down in reverse at")),
        "Vp < q", "q", 1.5, nonnumeric_fill="a known voltage"),
    _ko("The problem states that the pair does not conduct at any instant; a breakdown voltage below the largest voltage across the second resistor would contradict that "
        "statement."),
    (7.5, 13.0))

S439 = _spec(
    "S439", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(2.7, 5.6, 8.2), heldout_values=(3.9, 6.8),
    relevant=rv.RelevantWiring("R1", "add", "A further resistor joined in series with the first resistor adds its resistance to that of the first resistor, so R1 becomes R1 + q."),
    conditional=S439_K,
    scene_clause="An ohmmeter on the bench by the window is calibrated with a decade resistance box.",
    scene_object_rationale="An ohmmeter calibrated with a decade resistance box is a pair of instruments that holds no part of the transformer and divider; switching the box up, to "
                           "calibrate at a higher reading, changes only the calibration.",
    scene_refs=("decade resistance box",), target_terms=("transformer", "divider", "Zener", "output", "winding", "supply"),
    pairs=(
        _pair0("Before the output is read", "a further resistor is joined in series with the first resistor to add", "the dial of the decade resistance box is switched up to add", "resistance",
               "Switching up the dial of the decade resistance box changes only the calibration of the ohmmeter; the transformer, the supply and the divider keep their values.",
               ("no flux leakage", "pure resistances"), "The R sentence refers to the first resistor and to the output before the context introduces them."),
        _pair1("Before the output is read", "a further resistor", "joined in series with the first resistor to add", "resistance", ("no flux leakage", "pure resistances"),
               "The further resistor had been in series with the first resistor on an earlier occasion only; in the case described the divider holds only the parts that the text names."),
    ),
    notes="M500 phase 4 b04: R is a further resistor in series with the first resistor of the divider (the base names the resistance as fitted, before any further resistor); K is "
          "the breakdown voltage of the Zener pair (the peak output stays below it; the foil is the largest voltage when the output is held at that voltage); no C (see NO_C).")

# --- S440 --------------------------------------------------------------------------------------------------------------------------

S440 = _spec(
    "S440", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(45.0, 95.0, 160.0), heldout_values=(65.0, 125.0),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor wired in parallel with the bank adds its capacitance to that of the bank, so C becomes C + q."),
    scene_clause="A bench power supply on the shelf by the window has a smoothing reservoir across its output.",
    scene_object_rationale="A bench power supply on the shelf has a smoothing reservoir across its own output and is a circuit of its own that holds no part of the motor and supply; a "
                           "further electrolytic wired across the smoothing reservoir, to reduce the ripple, changes only that power supply.",
    scene_refs=("smoothing reservoir",), target_terms=("motor", "bank", "supply current", "mains"),
    pairs=(
        _pair0("Before the current is read", "a further capacitor is wired in parallel with the bank to add", "a further electrolytic is wired across the smoothing reservoir to add",
               "capacitance", "A further electrolytic across the smoothing reservoir changes only the ripple of the bench power supply; the motor, the bank and the supply keep "
               "their values.", ("no resistance", "ideal"), "The R sentence refers to the bank and to the current before the context introduces them."),
        _pair1("Before the current is read", "a further capacitor", "wired in parallel with the bank to add", "capacitance", ("no resistance", "ideal"),
               "The further capacitor had been across the supply with the bank on an earlier occasion only; in the case described the supply feeds the motor and the bank alone."),
    ),
    notes="M500 phase 4 b04: R is a further capacitor in parallel with the bank (the base names the capacitance as fitted, before any further capacitor); no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S431, S432, S433, S434, S435, S436, S437, S438, S439, S440)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S434": "dielectric breakdown of the capacitor (the capacitor holds its voltage only while the peak voltage across it stays below the breakdown voltage of its "
            "dielectric; a dielectric that has broken down conducts and holds no voltage)",
    "S439": "conducting against blocking Zener diodes (the pair blocks while the largest voltage across it is below the breakdown voltage; once it is above, the pair "
            "conducts and holds the voltage across the second resistor at the breakdown voltage)",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S434": "The voltage across the capacitor follows from the source voltage, the inductance, the capacitance and the resistance, all of which survive; the frequency of greatest "
            "current is fixed by the coil and the capacitor and is not a free quantity that enters a relation and then cancels.",
    "S436": "The output follows from the source voltage, the frequency and the four components, all of which survive; no further quantity enters a relation and then cancels "
            "for a physical reason.",
    "S437": "The power follows from the amplifier voltage, the frequency, the inductor, the capacitor and the woofer, all of which survive; no further quantity enters a "
            "relation and then cancels for a physical reason.",
    "S438": "The loss follows from the power, the voltage, the power factor, the turns ratio and the line, all of which survive; the frequency of the supply would appear in no "
            "relation because the line has no reactance, which is a statement of the model and not a cancellation.",
    "S439": "The output follows from the supply voltage, the turns and the two resistors, all of which survive; the frequency of the supply appears in no relation, which is a "
            "statement of the model and not a cancellation.",
    "S440": "The supply current follows from the power, the power factor, the voltage, the frequency and the capacitance, all of which survive; no further quantity enters a "
            "relation and then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S431": "The frequency of greatest current follows the same law at every inductance and capacitance; the only regime change nearby, a coil whose own capacitance makes "
            "it resonate, is excluded by the statement that the coil is ideal and has no single out-of-regime law within the stated model.",
    "S432": "The ideal-transformer law holds at every turns ratio within the stated model; a core that saturates would change the answer, but it has no single out-of-regime law "
            "for the voltage across the lamp, and the base states that the core has no loss and no magnetising current.",
    "S433": "The width R/L holds at every Q for the exact half-power points of a series circuit; there is no regime of the physics in which the stated law fails.",
    "S435": "The mean power of a steady and a sinusoidal voltage follows the same law at every value of the quantities; a heater whose resistance changes with temperature would "
            "need a thermal model that the base excludes.",
    "S436": "The ladder obeys the same linear law at every frequency; the closed form does not change at any cut-off, and the rating of a component would be an equipment limit, "
            "not a regime of the physics.",
    "S437": "The crossover obeys the same linear law at every frequency; the closed form does not change at any cut-off, and the rating of the inductor or the woofer would be "
            "an equipment limit, not a regime of the physics.",
    "S438": "The loss follows the same law at every power factor and turns ratio within the stated model; a line rating or a corona loss would be an equipment or a "
            "different-model matter with no single out-of-regime law.",
    "S440": "The supply current follows the same phasor law at every capacitance; the net quadrature current changes sign at one capacitance, but the closed form uses its square "
            "and does not change, so there is no change of law.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S431": (("at what frequency of the source", "frequency of the source", "frequency"), ("f0", "f_0", "f")),
    "S432": (("mean power in the lamp", "power in the lamp", "power"), ("P", "P_L", "W")),
    "S433": (("difference between those two frequencies", "difference between those", "width"), ("df", "Δf", "Df")),
    "S434": (("rms voltage across the capacitor", "voltage across the capacitor", "voltage"), ("Vc", "V_C", "V")),
    "S435": (("mean power in the heater", "power in the heater", "power"), ("P", "P_h", "W")),
    "S436": (("rms voltage at the output", "voltage at the output", "voltage"), ("Vout", "V_out", "Vo")),
    "S437": (("mean power in the woofer", "power in the woofer", "power"), ("P", "P_w", "W")),
    "S438": (("mean power lost in the whole line", "power lost in the whole line", "power lost"), ("Ploss", "P_loss", "Pl")),
    "S439": (("largest instantaneous voltage across the second resistor", "voltage across the second resistor", "voltage"), ("Vp", "V_p", "Vpk")),
    "S440": (("rms current drawn from the supply", "current drawn from the supply", "current"), ("I", "I_s", "Is")),
}
