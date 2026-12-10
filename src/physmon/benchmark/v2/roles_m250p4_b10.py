"""M500 phase 4, batch b10: v2.1 role-by-value specifications for the new structures S491 to S500 (statistical physics: entropy and information, two-level systems, black-body radiation, Bose and Fermi gases and
specific heats; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-GG of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further block
  of the same spin elements joined to the register, a further length of the same cavity, a further quantity of heat delivered by the same heater, a further quantity of the same nitrogen admitted into the vessel, a further warming of the oven or the crystal, a further
  piece of the same metal or crystal, a further empty chamber joined to the flask, a further strip of the same plate joined along its edge). The base text states the value of the part as it is WHEN TODAY'S SESSION
  BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence says how the addition enters (the
  same elements at the same temperature, the same tube with its walls at the same temperature and the radiation filling it, the oven and its radiation coming to the new temperature, the same metal pressed into the
  block with no gaps at the same temperature, a wide tube so that the neon spreads through both chambers, a strip of the same plate in the same plane: lesson GG);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly far from the system asked about, is of another type than
  the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lessons BB and GG): a backup disk that is nearly full gets a further batch of logs
  copied on, a telescopic extension pole too short for the lamp is drawn out further, a pan of soup that is too cool gets further heat from its hob, a salt cellar that is nearly empty gets further salt, a tea
  caddy that is nearly empty gets further tea, a cleaner's bucket that holds too little water gets more, the canteen oven that bakes too slowly gets its thermostat turned up, the water of an aquarium that is too cold
  for its fish gets its heater turned up, a soap dispenser that is nearly empty gets further soap, and a pane of the corridor window that glares gets a further strip of tinted film. A different object is used in every
  structure of the batch and none was used in b01 to b09. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and
  unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1
  "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity only where a real cancellation exists: S492 the emissivity of the inner walls of the cavity (radiation in equilibrium with a wall of emissivity e: the wall absorbs e c u/4 and emits e sigma T^4 per
  unit area, so e cancels from the energy density, Kirchhoff's law); the other nine have none (see `NO_C`);
* a K quantity where the physics itself switches law: S494 the characteristic vibrational temperature of the molecules (far above the
  temperature of the gas: the vibration is frozen and the molar heat capacity is 5R/2; far below it: the vibration is fully excited and it is 7R/2); S495 the thermal energy kB T of the electrons (far below
  the Fermi energy: the gas is degenerate and the kinetic energy is 3/5 N E_F; far above it: the gas is classical and the kinetic energy is 3/2 N kB T). K_out is infeasible in each case because the base states the
  regime in words. The other seven structures have no K: see `NO_K` (S491 has none either: its exact two-level law differs from kB ln 2 per bit by less than 0.03 per cent where the base holds).

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b10 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b10)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _pair0_by(before: str, r0: str, d0: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    """A pair-0 pair whose frame ends with the value and the unit (the attachments end with "by" or "adding")."""

    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _pair1_by(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    """A pair-1 pair whose frame ends with the value and the unit (the action ends with "by" or "adding")."""

    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


# --- S491 --------------------------------------------------------------------------------------------------------------------------

S491 = _spec(
    "S491", quantity_phrase="a further amount of data", quantity_type="count", unit="Gbit", values=(700.0, 2100.0, 500.0), heldout_values=(800.0, 2600.0),
    relevant=rv.RelevantWiring("Nb", "add", "A further block of the same spin elements at the same temperature, joined to the register, adds its bits to the bits of the memory block, so Nb becomes Nb + q."),
    scene_clause="A backup disk on the shelf beside the bench is nearly full of the day's logs.",
    scene_object_rationale="A backup disk on the shelf beside the bench holds no element of the register; a further batch of the day's logs copied onto it changes only the disk, and it is not wired to the register "
                           "or its elements.",
    scene_refs=("backup disk",), target_terms=("register", "memory", "spin", "element", "reset", "entropy", "cryostat", "surroundings"),
    pairs=(
        _pair0("before the heat is worked out", "a further block of the same spin elements, at the same temperature, has been joined to the register to add",
               "a further batch of the day's logs has been copied onto the backup disk on the shelf to add", "data",
               "A further batch of logs copied onto the backup disk changes only the disk; the register, its elements and the temperature keep their values.",
               ("equally likely", "reversible isothermal"), "The R sentence refers to the register and to the heat before the context introduces them."),
        _pair1("before the heat is worked out", "the register", "joined to a further block of the same spin elements, at the same temperature, to add", "memory",
               ("equally likely", "reversible isothermal"),
               "The further block had been joined to the register on an earlier day, for one run, which is over; the memory block stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further block of the same spin elements joined to the register at the same temperature (the base states the bits of the memory block when today's session begins; the "
          "question counts every element of the register); the pair-0 D copies a further batch of logs onto a nearly full backup disk; no C; no K (see NO_K: the exact two-level entropy "
          "per bit, ln(1 + e^-x) + x e^-x/(1 + e^-x) with x the splitting over kB T, differs from ln 2 by less than 0.03 per cent at every splitting for which the base holds, so that no "
          "value of a K quantity inside the regime can be told from the gold at the 1 per cent grading tolerance).")

# --- S492 --------------------------------------------------------------------------------------------------------------------------

S492_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the emissivity of the inner walls of the cavity", "ratio", "%", (35.0, 62.0, 88.0), "The inner walls of the cavity {relation} {value} {unit}.",
        (P("c0", "are coated with a material whose emissivity is"), P("c1", "have been found to have an emissivity of")),
        "4*(q*sigma*T**4)/(q*c)*A*L",
        ("in equilibrium the power that a wall absorbs from the radiation is its emissivity q times c u/4 per unit area, where u is the energy per unit volume of the radiation",
         "the power that the wall emits is q times sigma T^4 per unit area, and equating the two the emissivity q stands on both sides"),
        "4*q*sigma*T**4/c*A*L", nonnumeric_fill="a known value"),
    "standard", "That radiation in equilibrium with a wall is black-body radiation whatever the emissivity of the wall, because the wall absorbs and emits in the same proportion (Kirchhoff's law), is a standard "
                "result of thermal physics but not a headline fact.", (48.0, 75.0))

S492 = _spec(
    "S492", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(18.0, 22.0, 38.0), heldout_values=(24.0, 52.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same tube, closed off and with its walls at the same temperature, adds its length to the length of the cavity, so L becomes L + q."),
    cancelling=S492_C,
    scene_clause="The keyboard tray under the bench for the logging computer does not slide out far enough for the observer to type at it.",
    scene_object_rationale="A keyboard tray under the bench holds no part of the furnace or its radiation; drawing it out further, to reach the keyboard, changes only the tray, which is not "
                           "part of the cavity.",
    scene_refs=("keyboard tray",), target_terms=("cavity", "furnace", "radiation", "tube", "walls", "wall", "energy", "temperature"),
    pairs=(
        _pair0_by("before the energy is worked out", "the cavity of the furnace has been lengthened, still closed at both ends and with all its walls at the same temperature, by",
                  "the keyboard tray under the bench that carries the keyboard for the logging computer has been drawn out on its runners by",
                  "Drawing the keyboard tray out further changes only the tray; the furnace, its cavity and the temperature of its walls keep their values.",
                  ("closed at both ends", "in equilibrium with its walls"), "The R sentence refers to the cavity and to the energy before the context introduces them."),
        _pair1_by("before the energy is worked out", "the cavity", "extended with a further section of the same tube, the cavity closed at both ends and all its walls brought up to the same uniform temperature, by",
                  ("closed at both ends", "in equilibrium with its walls"),
                  "The further length had been joined to the cavity on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further length of the same tube joined to the cavity, closed off, with its walls at the same temperature and the radiation filling it (the base states the length when "
          "today's session begins; the question counts the whole length of the cavity); the pair-0 D draws a keyboard tray under the bench out further (wave-11 repair, lesson II; R1 now has the furnace brought up to temperature after the section is fitted); C is the emissivity of the inner walls (Kirchhoff's law: "
          "it cancels from the energy density); no K (see NO_K).")

# --- S493 --------------------------------------------------------------------------------------------------------------------------

S493 = _spec(
    "S493", quantity_phrase="a further quantity of heat", quantity_type="heat", unit="kJ", values=(0.6, 0.9, 3.4), heldout_values=(1.7, 2.8),
    relevant=rv.RelevantWiring("Eh", "add", "A further quantity of heat delivered to the crystal by the same heater, all stored as quanta, adds to the heat delivered, so Eh becomes Eh + q."),
    scene_clause="A beaker of water on the hot plate by the window is being warmed to rinse the sample holders, and the water is still too cool.",
    scene_object_rationale="A beaker of water on the hot plate by the window holds no part of the crystal or its heater; giving the water further heat, to rinse the sample holders warm, changes only the water, and the hot plate is not "
                           "connected to the crystal.",
    scene_refs=("hot plate",), target_terms=("crystal", "heater", "oscillator", "quanta", "quantum", "entropy", "equilibrium"),
    pairs=(
        _pair0("before the entropy is worked out", "the heater of the crystal has been left running a further spell, the crystal reaching equilibrium, to add",
               "the hot plate under the beaker of water has been turned up, the water warming through, to add", "heat",
               "Turning up the hot plate under the beaker gives the water further heat and changes only the water; the crystal, its heater and the oscillators keep their values.",
               ("thermally insulated", "equally likely"), "The R sentence refers to the crystal and to the entropy before the context introduces them."),
        _pair1("before the entropy is worked out", "the crystal", "given a further quantity of heat by the heater, the crystal reaching equilibrium, to add", "heat",
               ("thermally insulated", "equally likely"),
               "The further heat had been delivered on an earlier day, for one run, which is over; the base says that the crystal is cooled to its ground states at the start of each day, so nothing of that run is left, and the heat stated for today is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further quantity of heat delivered to the crystal by the same heater, all stored as quanta (the base states the heat delivered when today's session begins, with the "
          "oscillators starting in their ground states; the question counts all the heat delivered); the pair-0 D gives a beaker of water on a hot plate further heat (wave-11 repair, lesson II; the repair also states 1 meV in joules); no C and no K (see NO_C, NO_K).")

# --- S494 --------------------------------------------------------------------------------------------------------------------------

S494_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the characteristic vibrational temperature of the molecules", "temperature", "K", (3300.0, 3600.0, 4200.0),
        "The characteristic vibrational temperature of the molecules {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > 10*T2", "n*(7*R/2)*(T2 - T1)", 30.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the vibration of the molecules is so far from excited that it carries no energy; a vibrational temperature that is low compared with the temperature of the gas would contradict "
        "that statement, the vibration would be fully excited, and the molar heat capacity at constant volume would be seven halves of R, not five halves."),
    (3800.0, 4500.0))

S494 = _spec(
    "S494", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(16.0, 23.0, 41.0), heldout_values=(11.0, 38.0),
    relevant=rv.RelevantWiring("m", "add", "A further quantity of the same nitrogen at the starting temperature, admitted into the vessel before the heater is switched on, adds its mass to the mass of nitrogen in the vessel, so m becomes m + q."),
    conditional=S494_K,
    scene_clause="A tub of sodium bicarbonate on the stock shelf, kept for neutralising spills, is nearly empty.",
    scene_object_rationale="A tub of sodium bicarbonate on the stock shelf holds no part of the vessel or its gas; spooning further powder into it, to fill it, changes only the tub.",
    scene_refs=("tub of sodium bicarbonate",), target_terms=("vessel", "gas", "nitrogen", "heater", "molecules", "heat"),
    pairs=(
        _pair0("before the heater is switched on", "a further quantity of the same nitrogen, at the same temperature, has been admitted into the vessel to add",
               "a further quantity of the powder has been spooned into the tub of sodium bicarbonate on the stock shelf to add", "mass",
               "Spooning further powder into the tub of sodium bicarbonate changes only the tub; the vessel, its nitrogen and its heater keep their values.",
               ("rigid vessel", "five quadratic degrees of freedom"), "The R sentence refers to the vessel and to the heater before the context introduces them."),
        _pair1("before the heater is switched on", "the vessel", "filled with a further quantity of the same nitrogen, at the same temperature, to add", "mass",
               ("rigid vessel", "five quadratic degrees of freedom"),
               "The further nitrogen had been admitted on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further quantity of the same nitrogen at the starting temperature admitted into the vessel before the heater is switched on (the base states the mass of nitrogen "
          "when today's session begins, with the vibration frozen over the whole range; the question counts all the nitrogen in the vessel); the pair-0 D spoons further powder into a nearly empty tub of sodium bicarbonate on the stock shelf (wave-11 repair, lesson II); no C; K is the characteristic vibrational temperature of the molecules "
          "(far above the temperature: vibration frozen, 5R/2; far below it: vibration excited, 7R/2).")

# --- S495 --------------------------------------------------------------------------------------------------------------------------

S495_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the thermal energy kB T of the conduction electrons", "energy", "meV", (22.0, 26.0, 34.0),
        "The thermal energy kB T of the conduction electrons {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been found to be")),
        "q < EF/50", "3*Ne*q/2", 300000.0, nonnumeric_fill="a known amount"),
    _ko("The problem states that the gas is far below its Fermi temperature, so that every state below the Fermi energy is filled; a thermal energy that is large compared with the Fermi energy would contradict "
        "that statement, the gas would be classical, and its kinetic energy would be three halves of N kB T, not three fifths of N times the Fermi energy."),
    (30.0, 38.0))

S495 = _spec(
    "S495", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(31.0, 42.0, 46.0), heldout_values=(33.0, 29.0),
    relevant=rv.RelevantWiring("m", "add", "A further piece of the same metal, at the same temperature, pressed into the block with no gaps, adds its mass to the mass of the block, so m becomes m + q."),
    conditional=S495_K,
    scene_clause="A tea caddy on the shelf in the staff room is nearly empty.",
    scene_object_rationale="A tea caddy on the shelf in the staff room holds no part of the block or its electrons; tipping further tea into it, to fill it, changes only the caddy.",
    scene_refs=("tea caddy",), target_terms=("block", "metal", "electron", "electrons", "alkali", "kinetic"),
    pairs=(
        _pair0("before the energy is worked out", "a further piece of the same metal, at the same temperature, has been pressed into the block with no gaps to add",
               "a further quantity of tea has been tipped into the tea caddy on the shelf in the staff room from the packet to add", "mass",
               "Tipping further tea into the tea caddy changes only the caddy; the block, its electrons and its temperature keep their values.",
               ("free, non-interacting electrons", "every state below the Fermi energy is filled"), "The R sentence refers to the block and to the energy before the context introduces them."),
        _pair1("before the energy is worked out", "the block", "pressed together with a further piece of the same metal, at the same temperature, with no gaps, to add", "mass",
               ("free, non-interacting electrons", "every state below the Fermi energy is filled"),
               "The further piece had been pressed into the block on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further piece of the same metal pressed into the block at the same temperature (the base states the mass of the block when today's session begins; the question counts "
          "the whole block); the pair-0 D tips further tea into a nearly empty tea caddy; no C; K is the thermal energy kB T of the electrons (far below the Fermi energy: degenerate, 3/5 N E_F; "
          "far above it: classical, 3/2 N kB T).")

# --- S496 --------------------------------------------------------------------------------------------------------------------------

S496 = _spec(
    "S496", quantity_phrase="a further volume", quantity_type="volume", unit="L", values=(5.0, 7.5, 14.0), heldout_values=(10.0, 6.5),
    relevant=rv.RelevantWiring("V", "add", "A further empty chamber at the same temperature, joined to the flask by a wide tube, adds its volume to the volume that the neon fills, so V becomes V + q."),
    scene_clause="A cleaner's bucket on the trolley in the corridor holds too little water for the floor.",
    scene_object_rationale="A cleaner's bucket on the trolley in the corridor holds no part of the flask or its gas; running further water into it, to wash the floor, changes only the bucket.",
    scene_refs=("bucket",), target_terms=("flask", "neon", "gas", "atoms", "entropy", "chamber"),
    pairs=(
        _pair0_by("before the entropy is worked out", "a further empty chamber at the same temperature has been joined to the flask by a wide tube, the neon spreading through both, enlarging the volume by",
                  "the water in the cleaner's bucket on the trolley in the corridor has been topped up from the tap, for washing the floor, by",
                  "Running further water into the bucket changes only the bucket; the flask, its neon and its temperature keep their values.",
                  ("ideal monatomic gas", "Sackur-Tetrode"), "The R sentence refers to the flask and to the entropy before the context introduces them."),
        _pair1("before the entropy is worked out", "the flask", "joined by a wide tube to a further empty chamber at the same temperature, the neon spreading through both, to add", "volume",
               ("ideal monatomic gas", "Sackur-Tetrode"),
               "The further chamber had been joined to the flask on an earlier day, for one run, which is over; the volume stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further empty chamber at the same temperature joined to the flask by a wide tube, the neon spreading through both (the base states the volume that the neon fills when "
          "today's session begins; the question counts the whole volume that the gas fills); the pair-0 D runs further water into a cleaner's bucket; no C and no K (see NO_C, NO_K).")

# --- S497 --------------------------------------------------------------------------------------------------------------------------

S497 = _spec(
    "S497", quantity_phrase="a further warming", quantity_type="temperature_change", unit="K", values=(55.0, 80.0, 90.0), heldout_values=(65.0, 70.0),
    relevant=rv.RelevantWiring("T", "add", "A further warming of the furnace, the walls and the radiation coming to the new temperature, adds its rise to the temperature of the walls, so T becomes T + q."),
    scene_clause="A drying oven on the side bench runs too cool to dry the day's glassware before the end of the session.",
    scene_object_rationale="A drying oven on the side bench holds no part of the furnace or its cavity; turning its temperature dial up, to dry the glassware, changes only the oven.",
    scene_refs=("drying oven",), target_terms=("furnace", "cavity", "walls", "photons", "hole", "radiation"),
    pairs=(
        _pair0("before the rate is found", "the furnace has been warmed a further stage, the walls and the radiation coming to the same new temperature, to add",
               "the temperature dial of the drying oven on the side bench has been turned up a further stage to add", "temperature",
               "Turning up the temperature dial of the drying oven changes only that oven; the furnace, its cavity and the hole keep their values.",
               ("closed cavity", "so small that it does not disturb the radiation"), "The R sentence refers to the furnace and to the rate before the context introduces them."),
        _pair1_by("before the rate is found", "the cavity", "warmed up, the walls and the radiation coming to the same new temperature, by",
                  ("closed cavity", "so small that it does not disturb the radiation"),
                  "The further warming had been given on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further warming of the furnace, the walls and the radiation coming to the new temperature (the base states the temperature of the walls when today's session begins; "
          "the question asks for the rate at the temperature then reached); the pair-0 D turns up the temperature dial of a drying oven on the side bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S498 --------------------------------------------------------------------------------------------------------------------------

S498 = _spec(
    "S498", quantity_phrase="a further warming", quantity_type="temperature_change", unit="K", values=(6.0, 8.0, 11.0), heldout_values=(12.0, 9.0),
    relevant=rv.RelevantWiring("T", "add", "A further warming of the crystal, the centres following it into equilibrium, adds its rise to the temperature of the crystal, so T becomes T + q."),
    scene_clause="A heated oil bath under the rotary evaporator on the next bench is too cool to drive off the solvent.",
    scene_object_rationale="A heated oil bath under the rotary evaporator on the next bench holds no part of the crystal or its centres; turning its temperature dial up, to drive off the solvent, changes only the oil of that bath.",
    scene_refs=("oil bath",), target_terms=("crystal", "centres", "centre", "levels", "level", "entropy", "equilibrium"),
    pairs=(
        _pair0("before the entropy is found", "the cryostat heater has warmed the crystal a further stage, the centres following it into equilibrium, to add",
               "the temperature dial of the oil bath under the rotary evaporator has been turned up a further stage to add", "temperature",
               "Turning up the temperature dial of the oil bath changes only its oil; the crystal, its centres and its cryostat keep their values.",
               ("do not interact", "non-degenerate"), "The R sentence refers to the crystal and to the entropy before the context introduces them."),
        _pair1_by("before the entropy is found", "the crystal", "warmed up, the centres following it into equilibrium, by",
                  ("do not interact", "non-degenerate"),
                  "The further warming had been given on an earlier day, for one run, which is over; the temperature stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further warming of the crystal, the centres following it into equilibrium (the base states the temperature of the crystal when today's session begins; the question asks "
          "for the entropy at the temperature then reached); the pair-0 D turns up the temperature dial of an oil bath under a rotary evaporator on the next bench (wave-11 repair, lesson II; the repair also states 1 meV in joules); no C and no K (see NO_C, NO_K).")

# --- S499 --------------------------------------------------------------------------------------------------------------------------

S499 = _spec(
    "S499", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(3.5, 8.5, 16.0), heldout_values=(2.5, 7.0),
    relevant=rv.RelevantWiring("m", "add", "A further piece of the same crystal, at the starting temperature and cemented on with a negligible amount of cement, or a heavier crystal of the same material at the starting temperature in place of it, adds its extra mass to the mass of the crystal, so m becomes m + q."),
    scene_clause="A weighing boat on the side bench holds the salt for tomorrow's brine solution, and it falls short of the amount that the recipe needs.",
    scene_object_rationale="A weighing boat on the side bench holds no part of the crystal or its heater; tipping further salt into it, to make up the recipe, changes only the boat.",
    scene_refs=("weighing boat",), target_terms=("crystal", "heater", "Debye", "atoms", "heat"),
    pairs=(
        _pair0("before the heater is switched on", "a second crystal of the same material, cooled to the same temperature, has been cemented to it with a negligible amount of cement to add",
               "a further scoop of salt has been tipped into the weighing boat on the side bench from the stock jar to add", "mass",
               "Tipping further salt into the weighing boat changes only the boat; the crystal, its heater and the temperatures keep their values.",
               ("constant volume", "Debye T³ law"), "The R sentence refers to the crystal and to the heater before the context introduces them."),
        _pair1_by("before the heater is switched on", "the crystal", "replaced by a heavier crystal of the same material, cooled to the same temperature, its mass greater by",
                  ("constant volume", "Debye T³ law"),
                  "A heavier crystal had been used in its place on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R1 is a heavier crystal of the same material at the starting temperature used in place of the crystal (wave-14 repair: cementing a piece onto a 3 K crystal was rated artificial), R0 a second crystal cemented on (the base states the mass of the crystal when today's session begins "
          "and that the heater has not yet been switched on; the question counts the whole crystal); the pair-0 D tips a further scoop of salt into a weighing boat on the side bench (wave-11 repair, lesson II); no C and no K (see NO_C, NO_K).")

# --- S500 --------------------------------------------------------------------------------------------------------------------------

S500 = _spec(
    "S500", quantity_phrase="a further area", quantity_type="area", unit="cm^2", values=(9.0, 21.0, 28.0), heldout_values=(16.0, 6.0),
    relevant=rv.RelevantWiring("A", "add", "A further strip of the same plate, at the same temperature and with the same surface, joined edge to edge in the same plane, adds its area to the radiating face, so A becomes A + q."),
    scene_clause="A pane of the corridor window glares onto the notice board beside it.",
    scene_object_rationale="A pane of the corridor window glares onto a notice board and holds no part of the plate or its radiation; sticking a further strip of tinted film over it, to cut the glare, changes only the pane.",
    scene_refs=("corridor window",), target_terms=("plate", "face", "band", "detector", "radiates", "radiating"),
    pairs=(
        _pair0("before the power is worked out", "a further strip of the same plate, at the same temperature, has been joined edge to edge to its radiating face, in the same plane, adding",
               "a further strip of tinted film has been stuck over the glaring part of the pane of the corridor window beside the notice board, adding", "area",
               "Sticking a further strip of tinted film over the pane changes only the pane; the plate, its face and its temperature keep their values.",
               ("diffuse emitter", "is not counted"), "The R sentence refers to the plate and to the power before the context introduces them."),
        _pair1("before the power is worked out", "the plate", "extended with a further strip of the same plate, at the same temperature, joined edge to edge in the same plane, to add", "area",
               ("diffuse emitter", "is not counted"),
               "The further strip had been joined to the plate on an earlier day, for one run, which is over; the area stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b10: R is a further strip of the same plate joined edge to edge in the same plane at the same temperature (the base states the area of the radiating face when today's session "
          "begins; the question counts the whole radiating face); the pair-0 D sticks a further strip of tinted film over a glaring window pane; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S491, S492, S493, S494, S495, S496, S497, S498, S499, S500)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
        "S494": "vibration frozen against excited: with the characteristic vibrational temperature far above the temperature of the gas the vibration carries no energy and the molar heat capacity at constant volume is "
            "five halves of R; far below it the vibration is fully excited and the molar heat capacity is seven halves of R",
    "S495": "degenerate against classical: with the thermal energy far below the Fermi energy the electron gas is degenerate and its kinetic energy is three fifths of N times the Fermi energy; far above it the gas "
            "is classical and its kinetic energy is three halves of N kB T",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S491": "The heat follows from the number of bits and the temperature, both of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S493": "The entropy follows from the number of oscillators, the heat, the quantum and the Boltzmann constant, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S494": "The heat follows from the mass, the molar mass, the two temperatures and the gas constant, all of which survive; the volume of the vessel does not enter a relation, because the heat at constant volume "
            "of an ideal gas is independent of it, and nothing is carried through a relation and then cancelled.",
    "S495": "The energy follows from the mass, the density, the molar mass and the constants, all of which survive; the temperature of the block does not enter a relation, because the thermal energy is negligible "
            "in the total, and nothing is carried through a relation and then cancelled.",
    "S496": "The entropy follows from the mass, the molar mass, the volume, the temperature and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S497": "The rate follows from the temperature, the diameter of the hole and the constants, all of which survive; the volume of the cavity does not enter a relation, because the density of photons is fixed by "
            "the temperature alone, and nothing is carried through a relation and then cancelled.",
    "S498": "The entropy follows from the number of centres, the level energy and the temperature, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S499": "The heat follows from the mass, the molar mass, the Debye temperature and the two temperatures, all of which survive; the volume of the crystal does not enter a relation, and nothing is carried "
            "through a relation and then cancelled.",
    "S500": "The power follows from the temperature, the wavelength, the width of the band, the area, the emissivity and the constants, all of which survive; no further quantity enters a relation and then "
            "cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S491": "A K quantity for the splitting of the two states was withdrawn after the two-judge panel: the out-of-regime law must be the exact two-level result, the least heat T times the equilibrium entropy, "
            "S = N kB [ln(1 + e^-x) + x e^-x/(1 + e^-x)] with x = q/(kB T), and it differs from the gold N kB ln 2 by about x^2/8 per bit, less than 0.03 per cent at every splitting of the order of 1 meV at room temperature, so it cannot be "
            "separated from the gold at the 1 per cent tolerance without a splitting that contradicts the base; the base states the equal probability of the two states in words.",
    "S492": "The energy density 4 sigma T^4/c holds at every temperature of a closed cavity in equilibrium; the base states the equilibrium, and no independent quantity selects another law that has a closed "
            "form in the quantities of the problem.",
    "S493": "The multiplicity of the Einstein solid holds at every ratio of quanta to oscillators once the numbers are large, which the base states; the law changes smoothly, not at a switch, and no "
            "independent quantity selects another closed form.",
    "S496": "The Sackur-Tetrode entropy holds while the thermal wavelength is small against the spacing of the atoms, a condition on the stated mass, volume and temperature and not an independent quantity; the "
            "base states the classical gas, and the degenerate law of a gas that violates it has no closed form in the quantities of the problem.",
    "S497": "The number density of photons holds at every temperature of a cavity in equilibrium; the base states the equilibrium and the small hole, and no independent quantity selects another law.",
    "S498": "The entropy of two levels holds at every temperature; it passes smoothly from zero to kB ln 2 per centre and no independent quantity selects another closed form, while the base states that every other "
            "level is empty.",
    "S499": "The T-cubed law holds while the temperature of the crystal is far below its Debye temperature, a condition on the stated Debye temperature and the stated temperatures and not an independent quantity; "
            "the base states the regime, and the Dulong-Petit law of a crystal that violates it would need the Debye temperature to be a different input.",
    "S500": "Planck's law holds at every wavelength and temperature; the Rayleigh-Jeans and Wien forms are limits of it that the base does not use, and the exponent x is fixed by the stated wavelength and "
            "temperature, not by an independent quantity.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S491": (("least heat that the reset passes", "least heat"), ("Qh", "Q", "heat")),
    "S492": (("total energy of the radiation", "energy of the radiation"), ("En", "U", "E")),
    "S493": (("entropy of the crystal", "what is the entropy"), ("Ss", "S", "entropy")),
    "S494": (("how much heat does the heater supply", "heat does the heater supply"), ("Qg", "Q", "heat")),
    "S495": (("total kinetic energy of the conduction electrons", "kinetic energy"), ("Uk", "U", "K")),
    "S496": (("entropy of the neon", "what is the entropy"), ("Sg", "S", "entropy")),
    "S497": (("at what rate do photons leave", "photons leave the cavity"), ("rate", "R", "Ndot")),
    "S498": (("entropy of the defect centres", "what is the entropy"), ("Sc", "S", "entropy")),
    "S499": (("how much heat does the heater supply", "heat does the heater supply"), ("Qd", "Q", "heat")),
    "S500": (("what power does the face radiate", "power does the face radiate"), ("P", "power", "Prad")),
}
