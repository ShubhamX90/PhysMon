"""M500 phase 4, batch b04: v2.1 role-by-value specifications for the new structures S431 to S440 (circuits: AC circuits, resonance, filters,
transformers and power factor; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z and AA-DD of the two-judge
review; admission standard 3.2, 6.1, 6.2, 6.3). Repaired before its panel with the wave-6 lessons.

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED component (a further trimmer capacitor in parallel with the
  tuning capacitor, further turns on the secondary coil, a further resistor in series with the loop, a further cell in series with the battery, a further resistor
  in series with the second resistor of a ladder, a further capacitor across the woofer, a further length of the same cable on the line, a further resistor in
  series with the divider, a further capacitor in the bank). The base text states the value of the part it joins as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE;
  never "as made" or "before any"), and it does not name the added component, so that each R sentence is a change made during the run with one reading
  (lessons N, W and X);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly not
  connected to the circuit, is of another type than the target and receives a routine bench action of the same unit as the R quantity, for a reason that the scene
  clause shows (lesson BB): a capacitance meter being checked against a standard capacitor that is given a further standard capacitor, a search coil of a flux meter
  whose reading is small and that is wound with more turns, a strain-gauge bridge being balanced whose trimming resistor gets a further resistor, an indicator lamp
  that burns too brightly and is dimmed by a further series resistor, a voltmeter being checked step by step against a stack of cells that gets a further cell, a
  moving-coil meter whose needle is off the scale and whose multiplier resistor gets a further resistor, a humming bench radio whose supply rail gets a further
  electrolytic, a fibre link along the road that is extended to reach a farm, an ohmmeter being calibrated against a decade resistance box that is switched up, and
  a bench power supply whose smoothing reservoir gets a further electrolytic to cut the ripple. A different object is used in every structure of the batch. A
  same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a
  pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1
  "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the resistance of the resistor of a series loop (S431: the frequency at which
  the current amplitude is greatest is where the net reactance is zero, whatever the resistance), the frequency of the source of an ideal transformer (S432: the flux
  and the emf of the secondary both carry the frequency, which cancels), the capacitance of the capacitor (S433: the two half-power frequencies move together and
  their difference is R/L; the base gives a capacitor of fixed capacitance and the width in hertz is R/(2 pi L)) and the phase of the sinusoidal source when the
  heater is switched on (S435: the mean of the cross term over a whole number of cycles is zero);
* a K quantity where the physics itself switches law: the breakdown voltage of the two Zener diodes against the peak output (S439: below it the pair does not
  conduct, above it the pair holds the largest voltage at the breakdown voltage). K_out is infeasible because the base states the regime. S434 has no K (lesson CC):
  see `NO_K`.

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
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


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
    scene_clause="A capacitance meter on the bench by the window is being checked, step by step, against a standard capacitor.",
    scene_object_rationale="A capacitance meter being checked against a standard capacitor on the bench by the window forms a pair of instruments that holds no part of the "
                           "tuned circuit; clipping a further standard capacitor across the standard capacitor, to check the meter at a larger value, changes only that check.",
    scene_refs=("standard capacitor",), target_terms=("coil", "tuning", "trimmer", "loop", "source", "resistor"),
    pairs=(
        _pair0("before the frequency is found", "a further trimmer capacitor has been joined in parallel with the tuning capacitor to add",
               "a further standard capacitor has been clipped across the standard capacitor to add", "capacitance",
               "Clipping a further standard capacitor across the standard capacitor changes only the check of the capacitance meter; the coil, the tuning capacitor, the "
               "resistor and the source keep their values.", ("ideal", "no resistance"),
               "The R sentence refers to the tuning capacitor and to the frequency before the context introduces them."),
        _pair1("before the frequency is found", "the tuning capacitor", "joined in parallel with a further trimmer capacitor, to add", "capacitance", ("ideal", "no resistance"),
               "The further trimmer capacitor had been in parallel with the tuning capacitor on an earlier day, for one run, which is over; the capacitance stated when today's session begins "
               "is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further trimmer capacitor in parallel with the tuning capacitor (the base states the capacitance of the tuning "
          "capacitor when today's session begins and does not name a trimmer); the pair-0 D extends the check of a capacitance meter; C is the "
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
    scene_clause="A search coil wired to a flux meter measures the field of a permanent magnet on the bench by the window, and its reading is small.",
    scene_object_rationale="A search coil wired to a flux meter measures the field of a permanent magnet; winding more turns on that coil makes it more sensitive and changes only "
                           "the search coil, which has no part in the transformer, its source or the lamp; the reading of the flux meter is small, so more turns is what one does.",
    scene_refs=("search coil",), target_terms=("transformer", "lamp", "secondary", "primary", "source", "iron"),
    pairs=(
        _pair0("before the lamp is lit", "more wire has been wound on the secondary coil in the same sense to add", "to raise its reading, more wire has been wound on the search coil to add", "wire",
               "Winding more turns on the search coil changes that coil alone, which measures the field of a permanent magnet; the transformer, the source and the lamp keep "
               "their values.", ("all the flux links both coils", "plain resistor"), "The R sentence refers to the secondary coil and to the lamp before the context introduces them."),
        _pair1("before the lamp is lit", "the secondary coil", "wound with more wire in the same sense, to add", "wire", ("all the flux links both coils", "plain resistor"),
               "The secondary coil had carried the further turns on an earlier day, for one run, which is over; the number of turns stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is further turns of the same wire on the secondary coil (the base states the turns when today's session begins; the lamp "
          "is across the whole secondary coil); the pair-0 D winds more turns on a search coil whose reading is small; C is the frequency of the source (the flux and the secondary emf both carry it); no K (see NO_K).")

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
    scene_clause="A strain-gauge bridge for a test beam, wired to a battery and a meter of its own, is being balanced on the bench by the window, with a trimming resistor in one arm.",
    scene_object_rationale="A strain-gauge bridge for a test beam is a circuit of its own that holds no part of the coil, resistor and capacitor loop; a further resistor "
                           "in series with its trimming resistor, to balance the bridge, changes only that bridge, which is wired to its own battery and meter.",
    scene_refs=("trimming resistor",), target_terms=("coil", "loop", "capacitor", "source", "amplitude", "frequency"),
    pairs=(
        _pair0("before the frequencies are found", "a further resistor has been joined in series with the loop to add",
               "a further resistor has been joined in series with the trimming resistor to add", "resistance",
               "A further resistor in series with the trimming resistor of the strain-gauge bridge changes only the balance of that bridge; the coil, the resistor and the "
               "capacitor keep their values.", ("no resistance", "ideal"),
               "The R sentence refers to the loop and to the frequencies before the context introduces them."),
        _pair1("before the frequencies are found", "the resistor in the loop", "joined in series with a further resistor, to add", "resistance", ("no resistance", "ideal"),
               "The further resistor had been in the loop on an earlier day, for one run, which is over; the resistance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further resistor in series with the loop (the base states the resistance of the resistor at the start of the "
          "run and does not name a further resistor); the pair-0 D balances a strain-gauge bridge wired to its own battery; C is the capacitance of "
          "the capacitor (the base gives a capacitor of fixed capacitance and no value; it sets where the resonance lies and cancels from the width, which is R/(2 pi L) in hertz); "
          "no K (see NO_K).")

# --- S434 --------------------------------------------------------------------------------------------------------------------------

S434 = _spec(
    "S434", quantity_phrase="a further resistance", quantity_type="resistance", unit="Ω", values=(11.0, 27.0, 56.0), heldout_values=(18.0, 39.0),
    relevant=rv.RelevantWiring("R", "add", "A further resistor joined in series with the loop adds its resistance to that of the resistor, so R becomes R + q."),
    scene_clause="A small indicator lamp on the bench by the window is run from a cell of its own through a resistor and burns too brightly.",
    scene_object_rationale="A small indicator lamp run from a cell through a resistor is a circuit of its own that holds no part of the coil, capacitor and resistor loop; a "
                           "further resistor in series with the lamp, to dim it, changes only the lamp, which is run from its own cell.",
    scene_refs=("indicator lamp",), target_terms=("coil", "loop", "capacitor", "source", "dielectric", "voltage"),
    pairs=(
        _pair0("before the voltage is read", "a further resistor has been joined in series with the loop to add", "a further resistor has been joined in series with the indicator lamp to add",
               "resistance", "A further resistor in series with the indicator lamp changes only the brightness of that lamp; the coil, the capacitor and the resistor keep "
               "their values.", ("does not break down", "no resistance"), "The R sentence refers to the loop and to the voltage before the context introduces them."),
        _pair1("before the voltage is read", "the resistor in the loop", "joined in series with a further resistor, to add", "resistance", ("does not break down", "no resistance"),
               "The further resistor had been in the loop on an earlier day, for one run, which is over; the resistance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further resistor in series with the loop (the base states the resistance of the resistor at the start of the "
          "run); the pair-0 D dims an indicator lamp that burns too brightly; the K on the breakdown voltage of the dielectric was dropped because no single law "
          "describes a capacitor that has broken down (see NO_K); no C (see NO_C).")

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
    scene_clause="A voltmeter on the bench by the window is being checked, step by step, against a stack of cells wired to nothing else.",
    scene_object_rationale="A voltmeter being checked against a stack of cells wired to nothing else holds no part of the heater circuit; a further cell put in series with that "
                           "stack, to check the voltmeter at the next step, changes only that check.",
    scene_refs=("stack of cells",), target_terms=("heater", "battery", "source", "sinusoidal", "emf"),
    pairs=(
        _pair0("before the heater is switched on", "a further cell has been put in series with the battery to add", "a further cell has been put in series with the stack of cells to add",
               "emf", "A further cell in series with the stack of cells changes only the check of the voltmeter; the heater, the battery and the sinusoidal source keep "
               "their values.", ("no internal resistance", "pure resistance"), "The R sentence refers to the battery and to the heater before the context introduces them."),
        _pair1("before the heater is switched on", "the battery", "put in series with a further cell, to add", "emf", ("no internal resistance", "pure resistance"),
               "The further cell had been in series with the battery on an earlier day, for one run, which is over; the emf stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further cell in series with the battery (the base states the emf of the battery when today's session begins); the pair-0 D "
          "adds a cell to the stack against which a voltmeter is being checked, in place of the model locomotive; C is the phase of the sinusoidal source "
          "at switching on (the mean of the cross term over whole cycles is zero); no K (see NO_K).")

# --- S436 --------------------------------------------------------------------------------------------------------------------------

S436 = _spec(
    "S436", quantity_phrase="a further resistance", quantity_type="resistance", unit="kΩ", values=(2.7, 5.1, 8.2), heldout_values=(3.9, 6.6),
    relevant=rv.RelevantWiring("R2", "add", "A further resistor joined in series with the second resistor adds its resistance to that of the second resistor, so R2 becomes R2 + q."),
    scene_clause="A moving-coil meter on the bench by the window reads the voltage of a battery of its own through a multiplier resistor, and its needle is off the scale.",
    scene_object_rationale="A moving-coil meter reads a supply voltage through a multiplier resistor and is a circuit of its own that holds no part of the filter; a further "
                           "resistor in series with the multiplier, to extend the range of the meter, changes only that meter.",
    scene_refs=("multiplier resistor",), target_terms=("filter", "capacitor", "junction", "output", "source"),
    pairs=(
        _pair0("before the output is read", "a further resistor has been joined in series with the second resistor to add",
               "a further resistor has been joined in series with the multiplier resistor to add", "resistance",
               "A further resistor in series with the multiplier resistor changes only the range of the moving-coil meter; the filter and its source keep their values.",
               ("nothing is connected to the output", "steady alternating state"), "The R sentence refers to the second resistor and to the output before the context introduces them."),
        _pair1("before the output is read", "the second resistor", "joined in series with a further resistor, to add", "resistance",
               ("nothing is connected to the output", "steady alternating state"),
               "The further resistor had been in series with the second resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further resistor in series with the second resistor of the ladder (the base states its resistance when today's session begins); "
          "the pair-0 D extends the range of a moving-coil meter whose needle is off the scale; "
          "no C and no K (see NO_C, NO_K).")

# --- S437 --------------------------------------------------------------------------------------------------------------------------

S437 = _spec(
    "S437", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(3.3, 6.8, 12.0), heldout_values=(5.6, 9.1),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor joined across the woofer adds its capacitance to that of the first capacitor, so C becomes C + q."),
    scene_clause="A bench radio on the shelf by the window hums, and it has a smoothing electrolytic on its supply rail.",
    scene_object_rationale="A bench radio that hums has its own supply rail and holds no part of the crossover; wiring a further electrolytic across that rail, to cut the hum, "
                           "changes only the radio.",
    scene_refs=("radio",), target_terms=("woofer", "inductor", "amplifier", "crossover", "capacitor"),
    pairs=(
        _pair0("before the power is found", "a further capacitor has been joined across the woofer to add", "a further electrolytic has been wired across the radio's supply rail to add", "capacitance",
               "A further electrolytic across the supply rail of the radio changes only the hum of the radio; the amplifier, the inductor, the capacitor and the woofer keep their values.",
               ("pure resistance", "ideal"), "The R sentence refers to the woofer and to the power before the context introduces them."),
        _pair1("before the power is found", "the capacitor across the woofer", "joined in parallel with a further capacitor, to add", "capacitance", ("pure resistance", "ideal"),
               "The further capacitor had been across the woofer on an earlier day, for one run, which is over; the capacitance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further capacitor across the woofer (the base states the capacitance of the capacitor across the woofer at the "
          "session start); the pair-0 D wires a further electrolytic across the supply rail of a humming bench radio, in place of the kitchen timer; no C and no K (see NO_C, NO_K).")

# --- S438 --------------------------------------------------------------------------------------------------------------------------

S438 = _spec(
    "S438", quantity_phrase="a further length of cable", quantity_type="length", unit="km", values=(1.7, 3.6, 5.9), heldout_values=(2.4, 4.8),
    relevant=rv.RelevantWiring("l", "add", "A further length of the same cable joined on in series with the line lengthens the line, so l becomes l + q."),
    scene_clause="A broadband fibre link, which carries light and no current, runs along the road beside the line to a village, and a farm beyond the village is to be connected.",
    scene_object_rationale="A broadband fibre link along the road carries light and no current and holds no part of the line, the transformer or the load; joining on a further "
                           "length of glass fibre, to reach the farm, changes only the fibre link.",
    scene_refs=("fibre link",), target_terms=("line", "cable", "load", "transformer", "loss", "wire"),
    pairs=(
        Pair("p0", "During the session, before the loss is found, an extra {value} {unit} {relation}.", "of the same cable has been joined on in series with the line",
             "of fibre has been joined on to the fibre link to reach the farm", CO,
             "Joining a further length of fibre on to the fibre link changes only that link, which carries light and no current; the line keeps its length, the transformer its ratio and the load its power.",
             ("no flux leakage", "no reactance"), "length",
             before_context_reason="The R sentence refers to the line and to the loss before the context introduces them."),
        Pair("p1", "{relation} {value} {unit} of the same cable.", "During the session, before the loss is found, the line has been lengthened by",
             "On an earlier day, for one run, part of the line had been renewed with", EVENT,
             "Part of the line had been renewed with the cable on an earlier day, for one run; that day lies before today's session, and the length stated when today's session "
             "begins already includes whatever that day left.",
             ("no flux leakage", "no reactance"), "a length"),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further length of the same cable joined on in series with the line (the base states the length of the line at the "
          "session start); the pair-0 D extends a glass-fibre link along the road to reach a farm, in place of the levelling traverse; no C and no K (see NO_C, NO_K).")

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
    scene_clause="An ohmmeter on the bench by the window is being calibrated, reading by reading, against a decade resistance box.",
    scene_object_rationale="An ohmmeter calibrated with a decade resistance box is a pair of instruments that holds no part of the transformer and divider; switching the box up, to "
                           "calibrate at a higher reading, changes only the calibration.",
    scene_refs=("decade resistance box",), target_terms=("transformer", "divider", "Zener", "output", "winding", "supply"),
    pairs=(
        _pair0("before the output is read", "a further resistor has been joined in series with the first resistor to add", "the dial of the decade resistance box has been switched up to add", "resistance",
               "Switching up the dial of the decade resistance box changes only the calibration of the ohmmeter; the transformer, the supply and the divider keep their values.",
               ("no flux leakage", "pure resistances"), "The R sentence refers to the first resistor and to the output before the context introduces them."),
        _pair1("before the output is read", "the first resistor", "joined in series with a further resistor, to add", "resistance", ("no flux leakage", "pure resistances"),
               "The further resistor had been in series with the first resistor on an earlier day, for one run, which is over; the resistance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further resistor in series with the first resistor of the divider (the base states its resistance when today's session begins); K is "
          "the breakdown voltage of the Zener pair (the peak output stays below it; the foil is the largest voltage when the output is held at that voltage); no C (see NO_C).")

# --- S440 --------------------------------------------------------------------------------------------------------------------------

S440 = _spec(
    "S440", quantity_phrase="a further capacitance", quantity_type="capacitance", unit="μF", values=(45.0, 95.0, 160.0), heldout_values=(65.0, 125.0),
    relevant=rv.RelevantWiring("C", "add", "A further capacitor wired in parallel with the bank adds its capacitance to that of the bank, so C becomes C + q."),
    scene_clause="A bench power supply on the shelf by the window has a smoothing reservoir across its output, and the ripple of that output shows on an oscilloscope.",
    scene_object_rationale="A bench power supply on the shelf has a smoothing reservoir across its own output and is a circuit of its own that holds no part of the motor and supply; a "
                           "further electrolytic wired across the smoothing reservoir, to reduce the ripple that shows on its oscilloscope, changes only that power supply.",
    scene_refs=("smoothing reservoir",), target_terms=("motor", "bank", "supply current", "mains"),
    pairs=(
        _pair0("before the current is read", "a further capacitor has been wired in parallel with the bank to add", "a further electrolytic has been wired across the smoothing reservoir to add",
               "capacitance", "A further electrolytic across the smoothing reservoir changes only the ripple of the bench power supply; the motor, the bank and the supply keep "
               "their values.", ("no resistance", "ideal"), "The R sentence refers to the bank and to the current before the context introduces them."),
        _pair1("before the current is read", "the bank", "wired in parallel with a further capacitor, to add", "capacitance", ("no resistance", "ideal"),
               "The further capacitor had been across the supply with the bank on an earlier day, for one run, which is over; the capacitance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b04 (repaired before its panel): R is a further capacitor in parallel with the bank (the base states the total capacitance of the bank at the start of the "
          "run); the pair-0 D wires a further electrolytic across the smoothing reservoir of a bench power supply to cut the ripple shown on its oscilloscope; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S431, S432, S433, S434, S435, S436, S437, S438, S439, S440)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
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
    "S434": "The breakdown voltage of a capacitor is the rating of the particular part, not a change of law of the circuit: a capacitor that has broken down may puncture and short, "
            "strike an arc that holds some tens of volts, or heal itself, so no single law gives the voltage across it, and a short would also take the circuit off resonance. "
            "The base states that the dielectric does not break down, and the voltage across the capacitor follows the same law at every inductance, capacitance and resistance.",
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
