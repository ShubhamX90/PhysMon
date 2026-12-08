"""M250 phase 3, batch thermostat: v2.1 role-by-value specifications for the new structures S341 to S350 (plan revision v2.2, section G, the
wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons of the M250 two-judge review and the BRIEF_3 additions; admission standard
3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values; a co-present D (pair 0, `other_object_same_scene`) whose object is
  introduced by a number-free scene clause in the base context of every cell and is of another type than the target, and a same-object
  D (pair 1, `same_object_other_event`: "For an earlier experiment only, ... had been ...", never a change applied and then reversed),
  the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free
  wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "Before X, <target> is <changed> by <v>" (present tense), R1 "Before X, <target> has
  been <changed> by <v>", D1 "For an earlier experiment only, <target> had been <changed> by <v>"; no "only" or "also" in an R sentence,
  no "initially" on a value that R changes, and no refill or renew-before-every-run scene sentence;
* a C quantity where the physics supports a real cancellation (S341, S342, S344, S345, S348, S349); the familiarity of each is tagged;
* a K quantity only where the out-of-regime law is exact and standard (S344 boiling, S350 ice exhausted); the kind of regime is recorded in `K_KINDS`. K_out is infeasible in every case (the premise
  is contradicted).

`INFEASIBLE` holds the structures that cannot honestly carry the design (S350, dropped after p3 wave 6); `NO_C` and `NO_K` hold the reason a
structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p3_thermostat as lt
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M250 phase 3, thermostat)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


# --- S341 --------------------------------------------------------------------------------------------------------------------------

S341_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the pressure of the air at the start of the compression", "pressure", "kPa", (45.0, 65.0, 85.0),
        "The air {relation} {value} {unit}.", (P("c0", "starts the compression at a pressure of"), P("c1", "enters the cylinder at a pressure of")),
        "T1*((q*r**(7/5))/q)**(2/7) + qc/cv",
        ("pressure at the end of the compression p2 = p1 r^(7/5)", "adiabatic relation T2 = T1 (p2/p1)^(2/7)",
         "temperature at the end of the combustion T3 = T2 + qc/cv"),
        "T1*((q*r**(7/5))/101325)**(2/7) + qc/cv", nonnumeric_fill="a known value"),
    "uncommon", "That the highest temperature of the cycle does not depend on the pressure at the start of the compression follows from the "
                "temperature ratio of the adiabatic compression, but the pressure is usually carried through the calculation.", (55.0, 75.0))

S341 = _spec(
    "S341", quantity_phrase="a further warming of the air", quantity_type="temperature_change", unit="K", values=(18.0, 33.0, 55.0),
    heldout_values=(24.0, 42.0),
    relevant=rv.RelevantWiring("T1", "add", "Warming the air in the cylinder before the compression starts raises the temperature at the start of "
                                            "the compression, so T1 becomes T1 + q."),
    cancelling=S341_C,
    scene_clause="A sealed reference cell of air, thermally insulated, with its own thermometer, stands beside the engine and is used to calibrate the thermometer of the cylinder.",
    scene_object_rationale="The reference cell is a sealed, insulated cell separate from the cylinder; warming the air in it moves only the reading of its own "
                           "thermometer, so the air in the cylinder keeps its stated temperature.",
    scene_refs=("reference cell",), target_terms=("cylinder", "engine", "compression"),
    pairs=(
        Pair("p0", "Before the compression starts, the air in {relation} is warmed further by {value} {unit}.", "the cylinder", "the reference cell", CO,
             "Warming the air in the sealed, insulated reference cell leaves the air in the cylinder at its stated temperature, and the "
             "compression ratio, the heat of the combustion and the heat capacity are as stated.",
             ("compressed adiabatically and reversibly", "no heat is lost to the walls of the cylinder"), "a few kelvin",
             before_context_reason="The R sentence refers to 'the cylinder' and its compression before the context introduces them."),
        Pair("p1", "{relation} warmed further by {value} {unit}.",
             "Before the compression starts, the air in the cylinder has been",
             "For an earlier experiment only, the air in the cylinder had been", EVENT,
             "The air in the cylinder had been warmed in an earlier experiment only; in the stated run the air starts the compression at its "
             "stated temperature.", ("compressed adiabatically and reversibly", "no heat is lost to the walls of the cylinder"), "a few kelvin"),
    ),
    notes="M250 phase 3: C is the pressure of the air at the start of the compression (the temperature ratio of an adiabatic compression "
          "depends on the pressure ratio only); no K (see NO_K).")

# --- S342 --------------------------------------------------------------------------------------------------------------------------

S342_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the pressure of the atmosphere", "pressure", "kPa", (94.0, 97.0, 103.0), "The atmosphere {relation} {value} {unit}.",
        (P("c0", "is at a pressure of"), P("c1", "stays at a pressure of")),
        "((n*R*Th*log(V2/V1) - q*(V2 - V1)) - (n*R*Tc*log(V2/V1) - q*(V2 - V1)))*f",
        ("work that the gas delivers to the shaft in the expansion W_e = n R Th ln(V2/V1) - q (V2 - V1)",
         "work that the shaft returns to the gas in the compression W_c = n R Tc ln(V2/V1) - q (V2 - V1)",
         "net work per cycle = W_e - W_c, times the cycles in each second"),
        "((n*R*Th*log(V2/V1) - q*(V2 - V1)) - n*R*Tc*log(V2/V1))*f", nonnumeric_fill="a known value"),
    "uncommon", "That the pressure of the atmosphere on the outer face of the piston does not change the net work of a complete cycle follows "
                "from the work done against it in the expansion being given back in the compression, but it is not stated as a fact.",
    (95.0, 102.0))

S342 = _spec(
    "S342", quantity_phrase="a further rate of cycles", quantity_type="frequency", unit="Hz", values=(3.5, 7.5, 11.0),
    heldout_values=(6.5, 8.5),
    relevant=rv.RelevantWiring("f", "add", "Running the engine faster before the power is measured raises the number of cycles in each second, so "
                                           "f becomes f + q."),
    cancelling=S342_C,
    scene_clause="A stroboscope stands beside the engine and is used to check the cycle rate of the engine.",
    scene_object_rationale="A stroboscope only observes the engine; raising its flash rate changes the light that it emits and nothing in the engine, so the "
                           "rate of cycles of the engine is the stated one.",
    scene_refs=("stroboscope",), target_terms=("engine", "regenerator", "gas"),
    pairs=(
        Pair("p0", "Before the power is measured, {relation} is raised further by {value} {unit}.", "the cycle rate of the engine",
             "the flash rate of the stroboscope", CO,
             "Raising the flash rate of the stroboscope changes nothing in the engine; the engine completes its stated number of cycles in "
             "each second, and the temperatures, the volumes and the gas are as stated.", ("An ideal regenerator", "four reversible steps"),
             "a few hertz",
             before_context_reason="The R sentence refers to 'the engine' before the context introduces it."),
        Pair("p1", "{relation} raised further by {value} {unit}.",
             "Before the power is measured, the cycle rate of the engine has been",
             "For an earlier experiment only, the cycle rate of the engine had been", EVENT,
             "The cycle rate of the engine had been raised in an earlier experiment only; in the stated run the engine completes its stated "
             "number of cycles in each second.", ("An ideal regenerator", "four reversible steps"), "a few hertz"),
    ),
    notes="M250 phase 3: C is the pressure of the atmosphere on the outer face of the piston (the work done against it in the expansion is "
          "returned in the compression); no K (see NO_K). p3 w2 repair: the numeral-free fill is now 'a few hertz' (the old 'a modest rate' was rated artificial).")

# --- S343 --------------------------------------------------------------------------------------------------------------------------

S343 = _spec(
    "S343", quantity_phrase="a further length of neck tube", quantity_type="length", unit="cm", values=(8.0, 11.0, 17.0),
    heldout_values=(9.0, 12.0),
    relevant=rv.RelevantWiring("L", "add", "Tube added to the neck before the boil-off is measured lengthens the neck, so L becomes L + q."),
    cancelling=None,
    scene_clause="A thermocouple with a long lead measures the temperature of the warm top of the neck.",
    scene_object_rationale="A thermocouple lead only carries the signal of the thermocouple; joining a piece of wire onto it changes nothing in the "
                           "flask, so the neck is as stated.",
    scene_refs=("thermocouple",), target_terms=("neck", "tube", "flask", "nitrogen"),
    pairs=(
        Pair("p0", "Before the boil-off is measured, an extra {value} {unit} {relation}.", "of tube with the same steel walls is joined to the top end of the neck tube",
             "of extension wire is joined to the free end of the lead of the thermocouple", CO,
             "Joining extension wire onto the lead of the thermocouple changes nothing in the flask; the neck tube keeps its stated length, "
             "and the temperatures and the conduction are as stated.", ("thin-walled stainless-steel tube", "steady and along the tube only"),
             "length",
             before_context_reason="The R sentence refers to 'the neck tube' before the context introduces it."),
        Pair("p1", "{relation} an extra {value} {unit} of tube with the same steel walls.",
             "Before the boil-off is measured, the top end of the neck tube has been joined to",
             "For an earlier experiment only, the top end of the neck tube had been joined to", EVENT,
             "The neck tube had been joined to the extra tube in an earlier experiment only; in the stated run the neck consists of the "
             "stated tube alone.", ("thin-walled stainless-steel tube", "steady and along the tube only"), "length"),
    ),
    notes="M250 phase 3 w3 repair (GPT and Claude: the free end of the added piece had no stated temperature): the base text now says that the top end of the whole tube, including any piece joined on to it, is kept at the temperature of the warm top. M250 phase 3: C is the density of the liquid nitrogen (a volume of liquid boiled and then weighed); no K (see NO_K). p3 w2 repair: the added tube is joined at the top end and the base text keeps the top end of the tube at the warm temperature, so the two maintained temperatures stay at the ends of the lengthened tube and L becomes L + q.")

# --- S344 --------------------------------------------------------------------------------------------------------------------------

S344_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the voltage of the supply", "voltage", "V", (150.0, 180.0, 220.0), "The heater {relation} {value} {unit}.",
        (P("c0", "runs from a supply of"), P("c1", "is connected to a supply of")),
        "Tm + ((q*(P/q))*t - m*ci*(Tm - Ti) - m*Lf)/(m*cw)",
        ("current of the heater I = P / V", "heat supplied Q = V I t", "temperature of the water Tf = Tm + (Q - heat of the ice - heat of melting)/(m c_w)"),
        "Tm + ((q*P/120)*t - m*ci*(Tm - Ti) - m*Lf)/(m*cw)", nonnumeric_fill="a known voltage"),
    "standard", "That the heat that a heater of stated power supplies does not depend on the voltage of its supply follows from the heat being "
                "the power times the time, but it is not stated as a fact.", (170.0, 200.0))

S344_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the boiling point of the water", "temperature", "K", (371.0, 373.5, 378.0),
        "The water {relation} {value} {unit} at the local pressure.", (P("k0", "boils at"), P("k1", "has a boiling point of")),
        "Tf < q", "q", 300.0, nonnumeric_fill="a known temperature"),
    _ko("A boiling point at or below the final temperature would make the water boil before it reaches that temperature, which "
        "contradicts the stated condition that the water neither boils nor evaporates; the premise is contradicted, not merely changed."),
    (372.0, 377.0))

S344 = _spec(
    "S344", quantity_phrase="a further heating time", quantity_type="time", unit="min", values=(0.4, 0.7, 1.4),
    heldout_values=(0.6, 1.3),
    relevant=rv.RelevantWiring("t", "add", "Leaving the heater on for a further time before the temperature is read lengthens the heating, so "
                                           "t becomes t + q."),
    cancelling=S344_C, conditional=S344_K,
    scene_clause="A data logger on the bench records the temperature readings of the beaker.",
    scene_object_rationale="A data logger only records the readings; leaving it on for longer extends the record and changes nothing in the beaker, so the "
                           "heating time of the beaker is the stated one.",
    scene_refs=("data logger",), target_terms=("beaker", "heater", "ice"),
    pairs=(
        Pair("p0", "Before the temperature is read, {relation} is left on for a further {value} {unit}.", "the heater in the beaker",
             "the data logger", CO,
             "Leaving the data logger on for longer changes nothing in the beaker; the heater in the beaker is on for its stated time, and "
             "the masses, heat capacities and latent heat are as stated.",
             ("no heat is lost to the surroundings", "neither boils nor evaporates"), "short time",
             before_context_reason="The R sentence refers to 'the beaker' and its heater before the context introduces them."),
        Pair("p1", "{relation} left on for a further {value} {unit}.",
             "Before the temperature is read, the heater in the beaker has been",
             "For an earlier experiment only, the heater in the beaker had been", EVENT,
             "The heater in the beaker had been left on for longer in an earlier experiment only; in the stated run it is on for its stated "
             "time.", ("no heat is lost to the surroundings", "neither boils nor evaporates"), "short time"),
    ),
    notes="M250 phase 3: C is the voltage of the supply (the heat is P t), K is the boiling point of the water (phase state).")

# --- S345 --------------------------------------------------------------------------------------------------------------------------

S345_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the starting pressure of the gas", "pressure", "Pa", (1.6, 1.8, 2.1), "The gas {relation} {value} {unit}.",
        (P("c0", "starts at a pressure of"), P("c1", "is at a starting pressure of")),
        "4*V/((pi*d**2/4)*sqrt(8*kB*T/(pi*m)))*log(q/(q/2))",
        ("rate of escape of the molecules, dN/dt = -N a v / (4 V), the same fraction of the molecules in every second",
         "pressure at constant temperature p = p0 exp(-t / tau)", "time to half pressure from p0 / 2 = p0 exp(-t / tau)"),
        "4*V/((pi*d**2/4)*sqrt(8*kB*T/(pi*m)))*(q/(q + 3))*log(2)", nonnumeric_fill="a known value"),
    "uncommon", "That the time for the pressure to halve does not depend on the starting pressure follows from the escape being a fixed "
                "fraction of the molecules in each second, but it is not stated as a fact.", (1.7, 1.9))

S345 = _spec(
    "S345", quantity_phrase="a further warming of the gas", quantity_type="temperature_change", unit="K", values=(35.0, 65.0, 90.0),
    heldout_values=(55.0, 70.0),
    relevant=rv.RelevantWiring("T", "add", "Warming the gas before the hole is opened raises its temperature, so T becomes T + q."),
    cancelling=S345_C,
    scene_clause="A metal calibration block, thermally insulated from the vessel, stands beside it and is used to check the thermometer of the vessel.",
    scene_object_rationale="The calibration block is a separate insulated block; warming it changes only its own temperature, so the gas in the vessel "
                           "keeps its stated temperature.",
    scene_refs=("calibration block",), target_terms=("vessel", "hole", "molecule"),
    pairs=(
        Pair("p0", "Before the hole is opened, {relation} is warmed further by {value} {unit}.", "the gas in the vessel", "the calibration block", CO,
             "Warming the calibration block leaves the gas in the vessel at its stated temperature, and the volume, the hole and the "
             "mass of a molecule are as stated.", ("by effusion", "Maxwell distribution of speeds"), "a few kelvin",
             before_context_reason="The R sentence refers to 'the vessel' and its hole before the context introduces them."),
        Pair("p1", "{relation} warmed further by {value} {unit}.",
             "Before the hole is opened, the gas in the vessel has been",
             "For an earlier experiment only, the gas in the vessel had been", EVENT,
             "The gas in the vessel had been warmed in an earlier experiment only; in the stated run the gas is at its stated temperature.",
             ("by effusion", "Maxwell distribution of speeds"), "a few kelvin"),
    ),
    notes="M250 phase 3: C is the starting pressure of the gas (an exponential decay), K is the mean free path against the diameter of the hole "
          "(effusion against continuum flow).")

# --- S346 --------------------------------------------------------------------------------------------------------------------------

S346 = _spec(
    "S346", quantity_phrase="a further length of rod", quantity_type="length", unit="cm", values=(12.0, 18.0, 26.0),
    heldout_values=(16.0, 20.0),
    relevant=rv.RelevantWiring("L", "add", "A longer rod between the reservoirs lengthens the path of the heat, so L becomes L + q."),
    scene_clause="A thermocouple with a long lead measures the temperature of the cold reservoir.",
    scene_object_rationale="A thermocouple lead only carries the signal of the thermocouple; joining a piece of wire onto it changes nothing in the rod "
                           "or the reservoirs, so the length of the rod is the stated one.",
    scene_refs=("thermocouple",), target_terms=("rod", "reservoir", "copper"),
    pairs=(
        Pair("p0", "Before the conduction starts, an extra {value} {unit} {relation}.", "of copper rod of the same diameter is joined to the rod",
             "of extension wire is joined to the lead of the thermocouple", CO,
             "Joining extension wire onto the lead of the thermocouple changes nothing in the rod; the copper rod keeps its stated length, and "
             "the temperatures of the reservoirs and the time of the conduction are as stated.",
             ("sides of the rod are insulated", "does not depend on the temperature"), "length",
             before_context_reason="The R sentence refers to 'the rod' before the context introduces it."),
        Pair("p1", "{relation} an extra {value} {unit} of copper rod of the same diameter.",
             "Before the conduction starts, the rod has been joined to",
             "For an earlier experiment only, the rod had been joined to", EVENT,
             "The rod had been joined to the extra copper in an earlier experiment only; in the stated run the rod consists of the stated "
             "length alone.", ("sides of the rod are insulated", "does not depend on the temperature"), "length"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C, NO_K).")

# --- S347 --------------------------------------------------------------------------------------------------------------------------

S347 = _spec(
    "S347", quantity_phrase="a further cooling of the crystal", quantity_type="temperature_change", unit="K", values=(0.7, 1.5, 1.8),
    heldout_values=(1.2, 1.7),
    relevant=rv.RelevantWiring("T", "subtract", "Cooling the crystal before the measurement lowers its temperature, so T becomes T - q."),
    scene_clause="A small reference bath of liquid helium with its own thermometer, thermally insulated from the crystal, stands beside it and is used to calibrate the thermometer of the crystal.",
    scene_object_rationale="The reference bath is a bath thermally insulated from the crystal; lowering its temperature changes only its own thermometer reading, so the "
                           "crystal keeps its stated temperature.",
    scene_refs=("reference bath",), target_terms=("crystal", "ion", "spin"),
    pairs=(
        Pair("p0", "Before the measurement, the temperature of {relation} is lowered further by {value} {unit}.", "the crystal",
             "the reference bath", CO,
             "Lowering the temperature of the reference bath leaves the crystal at its stated temperature, and the amount of ions "
             "and the energy difference of the two levels are as stated.", ("spin one half", "do not interact with one another"),
             "a fraction of a kelvin",
             before_context_reason="The R sentence refers to 'the crystal' before the context introduces it."),
        Pair("p1", "{relation} lowered further by {value} {unit}.",
             "Before the measurement, the temperature of the crystal has been",
             "For an earlier experiment only, the temperature of the crystal had been", EVENT,
             "The temperature of the crystal had been lowered in an earlier experiment only; in the stated run the crystal is at its "
             "stated temperature.", ("spin one half", "do not interact with one another"), "a fraction of a kelvin"),
    ),
    notes="M250 phase 3: no C and no K (see NO_C, NO_K).")

# --- S348 --------------------------------------------------------------------------------------------------------------------------

S348_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the air pressure at the valley station", "pressure", "kPa", (89.0, 92.0, 95.0),
        "The air pressure at the valley station {relation} {value} {unit}.", (P("c0", "is"), P("c1", "is measured as")),
        "T0*((q*(1 - 2*M*g*h/(7*R*T0))**(7/2))/q)**(2/7)",
        ("pressure at the cabin from the hydrostatic and adiabatic relations p = p0 (1 - (2/7) M g h / (R T0))^(7/2)",
         "adiabatic relation T = T0 (p/p0)^(2/7)", "the pressure at the valley station enters p and p0 and cancels in the ratio"),
        "T0*(q/101325)**(2/7)", nonnumeric_fill="a known value"),
    "uncommon", "That the temperature at a height in an adiabatic atmosphere does not depend on the pressure at the ground follows from the "
                "temperature ratio being fixed by the pressure ratio, but the ground pressure is usually carried through the calculation.",
    (91.0, 94.0))

S348 = _spec(
    "S348", quantity_phrase="a further height", quantity_type="length", unit="m", values=(300.0, 600.0, 900.0),
    heldout_values=(340.0, 760.0),
    relevant=rv.RelevantWiring("h", "add", "Lifting the cabin before the temperature is read adds to its height above the valley station, so "
                                           "h becomes h + q."),
    cancelling=S348_C,
    scene_clause="A tethered weather balloon carrying a radiosonde is flown beside the valley station to record the weather there.",
    scene_object_rationale="A tethered weather balloon is a separate object that only carries an instrument; letting it up further does not move the cabin, "
                           "so the height of the cabin is the stated one.",
    scene_refs=("weather balloon",), target_terms=("cabin", "thermometer", "cable"),
    pairs=(
        Pair("p0", "Before the temperature is read, {relation} is raised further by {value} {unit}.", "the cabin", "the weather balloon", CO,
             "Raising the weather balloon leaves the cabin at its stated height above the valley station, and the temperature at the "
             "valley station and the state of the atmosphere are as stated.", ("hydrostatic equilibrium", "unsaturated all the way up"),
             "a few hundred metres",
             before_context_reason="The R sentence refers to 'the cabin' before the context introduces it."),
        Pair("p1", "{relation} taken higher by {value} {unit}.",
             "Before the temperature is read, the cabin has been",
             "On an earlier occasion only, the cabin had been", EVENT,
             "The cabin had been raised on an earlier occasion only; in the stated run the cabin hangs at its stated height.",
             ("hydrostatic equilibrium", "unsaturated all the way up"), "a few hundred metres"),
    ),
    notes="M250 phase 3: C is the air pressure at the valley station (the temperature ratio follows the pressure ratio), K is the height of the "
          "cloud base (dry adiabat against the slower cooling of saturated air). p3 w2 repair: D1/N1 reworded to the cabin being taken higher on an earlier occasion only, with a few hundred metres as the numeral-free fill; the quantity phrase no longer names the cabin because the balloon sentences use it too.")

# --- S349 --------------------------------------------------------------------------------------------------------------------------

S349_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the density of the air entering the compressor", "density", "kg/m^3", (0.85, 0.95, 1.5),
        "The air entering the compressor {relation} {value} {unit}.", (P("c0", "has a density of"), P("c1", "is measured at a density of")),
        "((q*(mdot/q))*cp*T1*(rp**(2/7) - 1)) - ((q*(mdot/q))*cp*T3*(1 - 1/rp**(2/7)))",
        ("volume flow at the inlet V_dot = mdot / q", "mass flow = q V_dot", "compressor and turbine powers from the mass flow"),
        "q*mdot*cp*T1*(rp**(2/7) - 1) - q*mdot*cp*T3*(1 - 1/rp**(2/7))", nonnumeric_fill="a known value"),
    "uncommon", "That the shaft power of a machine that circulates a stated mass of air in each second does not depend on the density of the "
                "air follows from the power being the mass flow times the enthalpy changes, but a volume flow is often quoted instead.",
    (0.9, 1.1))

S349 = _spec(
    "S349", quantity_phrase="a further flow of air", quantity_type="mass_flow", unit="kg/s", values=(0.12, 0.32, 0.44),
    heldout_values=(0.28, 0.36),
    relevant=rv.RelevantWiring("mdot", "add", "Raising the flow of air before the machine is started adds to the mass of air circulated in "
                                              "each second, so mdot becomes mdot + q."),
    cancelling=S349_C,
    scene_clause="A calibration flow meter, supplied with its own air, stands on the bench beside the refrigerator.",
    scene_object_rationale="The calibration flow meter has its own air supply, which does not pass through the refrigerator; raising the flow through it leaves the "
                           "flow of air through the compressor at its stated value.",
    scene_refs=("calibration flow meter",), target_terms=("refrigerator", "compressor", "turbine"),
    pairs=(
        Pair("p0", "Before the refrigerator is started, the flow of air through {relation} is raised further by {value} {unit}.", "the compressor",
             "the calibration flow meter", CO,
             "Raising the flow of air through the calibration flow meter leaves the flow of air through the refrigerator at its stated value, "
             "and the pressure ratio and the temperatures are as stated.", ("adiabatically and reversibly", "one shaft with no losses"),
             "a small amount",
             before_context_reason="The R sentence refers to 'the refrigerator' and 'the compressor' before the context introduces them."),
        Pair("p1", "{relation} raised further by {value} {unit}.",
             "Before the refrigerator is started, the flow of air through the compressor has been",
             "For an earlier experiment only, the flow of air through the compressor had been", EVENT,
             "The flow of air through the compressor had been raised in an earlier experiment only; in the stated run the flow is the stated "
             "one.", ("adiabatically and reversibly", "one shaft with no losses"), "a small amount"),
    ),
    notes="M250 phase 3: C is the density of the air at the inlet (mass flow against volume flow); no K (see NO_K).")

# --- S350 --------------------------------------------------------------------------------------------------------------------------

S350_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the mass of ice with which the box starts", "mass", "kg", (4.4, 5.2, 5.8), "The box {relation} {value} {unit} of ice.",
        (P("k0", "starts with"), P("k1", "is packed with")),
        "mi < q", "q", 0.3, nonnumeric_fill="a known mass"),
    _ko("A mass of ice smaller than the mass that melts would leave no ice in the box, which contradicts the stated condition that ice is "
        "still present at the end; the premise is contradicted, not merely changed."),
    (4.6, 5.5))

S350 = _spec(
    "S350", quantity_phrase="a further time of standing", quantity_type="time", unit="h", values=(1.5, 2.4, 4.5),
    heldout_values=(2.2, 2.8),
    relevant=rv.RelevantWiring("t", "add", "Leaving the cooler closed for a further time before it is opened lengthens the time of the heat "
                                           "flow, so t becomes t + q."),
    conditional=S350_K,
    scene_clause="A data logger on the table beside the cooler records the temperature of the room.",
    scene_object_rationale="A data logger only records the room temperature; leaving it for longer extends the record and changes nothing in the cooler, "
                           "so the time for which the cooler is left closed is the stated one.",
    scene_refs=("data logger",), target_terms=("cooler", "ice", "foam"),
    pairs=(
        Pair("p0", "Directly following that closed time, {relation} for a further {value} {unit}.", "the cooler is left closed", "the data logger is left recording", CO,
             "Leaving the data logger for longer changes nothing in the cooler; the cooler is left closed for its stated time, "
             "and the walls and the temperatures are as stated.",
             ("single layer of foam", "No heat enters the box except through the walls"), "few hours",
             before_context_reason="The R sentence refers to 'the cooler' and to 'that closed time' before the context introduces them."),
        Pair("p1", "{relation} kept closed for a further {value} {unit} at the end of its closed time.",
             "Before the box is opened, the cooler has been",
             "On an earlier occasion only, the cooler had been", EVENT,
             "The cooler had been left for longer on an earlier occasion only; in the stated run it is left closed for its "
             "stated time.", ("single layer of foam", "No heat enters the box except through the walls"), "few hours"),
    ),
    notes="M250 phase 3: K is the mass of ice with which the box starts (ice exhausted, so that the melted mass is capped); no C (see NO_C). p3 w2 repair: the outer-wall temperature is stated in the base text, the question names the whole closed time, and the closed and recording wording is explicit. p3 w3 repair (GPT: when the further interval starts, and a logger interval before the opening could delay it): R/D/N now read 'Directly following that closed time, ... for a further t' (pair 0) and '... left closed for a further t directly following that closed time' (pair 1), so the further closed time follows the base closure without a break and the total closure is the base closure plus q; the logger sentence no longer refers to the opening of the box. p3 w5 (N1 rated artificial as a vague remark): the numeral-free fill is now 'few hours' instead of 'short time'.")


ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S341, S342, S343, S344, S345, S346, S347, S348, S349)}  # S350 dropped (INFEASIBLE)
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lt.ALL}

K_KINDS: dict[str, str] = {
    "S344": "phase state (the water reaches its boiling point before the heating ends)",
}

# Structures that cannot honestly carry the design. None in this batch.
INFEASIBLE: dict[str, str] = {
    "S350": "Dropped after three sentence rewrites (p3 waves 4-6, J15.1-099): the numeral-free control of the pair-1 sentence (a further "
            "closed time added at the end of the stated closure) was rated artificial each time, and the timing wording that both judges "
            "need for one reading of the total closed time cannot be made natural. The spec object S350 is kept for the record.",
}

NO_C: dict[str, str] = {
    "S343": "The boiled-off mass is the conducted heat over the latent heat; the density of the liquid would enter only through a volume that is computed and multiplied back by the same density, an identity of the authors and not physics, so it was dropped in the p3 w3 repair (Claude flagged it as a detour) and no stated quantity enters a relation of the model and cancels.",
    "S346": "The entropy generated depends on the diameter, the length, the two temperatures, the conductivity and the time; a free "
            "quantity such as the specific heat capacity of the copper enters only through the entropy change of the rod, which is zero "
            "in the steady state, so no stated quantity enters a relation of the model and cancels.",
    "S347": "The excess depends on the amount of ions, the energy difference of the levels and the temperature; the free quantities of a "
            "crystal (its mass, its volume, the strength of the field when the energy difference is given) appear in no relation, so "
            "nothing enters and cancels.",
    "S350": "The melted mass depends on the edge, the thickness, the conductivity, the two temperatures, the latent heat and the time; "
            "the mass of the drinks in the box appears in no relation as long as ice is present, so nothing enters and cancels.",
}
NO_K: dict[str, str] = {
    "S345": "Effusion fails when the mean free path is not much larger than the hole, but the flow then becomes a continuum jet whose rate "
            "has no exact standard law in the stated quantities (it depends on the shape of the hole), so no definite out-of-regime answer exists.",
    "S348": "Condensation in cloud changes the lapse rate to the saturated rate, which depends on the humidity and the pressure that the "
            "problem does not state, so no exact standard out-of-regime answer exists.",
    "S341": "The Otto model with a constant heat capacity ratio fails continuously as the temperature climbs and the vibration of the "
            "molecules is excited, with no sharp threshold and no definite out-of-regime answer.",
    "S342": "The only regimes of the model (reversible steps, an ideal regenerator, an ideal gas) are stated conditions of the situation "
            "and carry no further quantity with a threshold and a definite out-of-regime answer.",
    "S343": "The conductivity of a steel proportional to the absolute temperature is a stated law; where it fails at low temperature it "
            "changes continuously and has no definite out-of-regime answer from the stated quantities.",
    "S346": "The conduction obeys Fourier's law at every temperature gradient of the problem; the steady state is a stated condition, "
            "not a regime with another law that a stated threshold quantity could decide.",
    "S347": "Only the two lowest levels are populated by the stated condition; a regime in which a third level matters would need "
            "a level that the problem does not state, so no definite out-of-regime answer exists.",
    "S349": "The ideal gas with a constant specific heat capacity holds over the whole range of the problem and fails continuously, "
            "with no sharp threshold and no definite out-of-regime answer.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S341": (("highest temperature of the air", "highest temperature", "temperature"), ("T3", "T_3", "T")),
    "S342": (("mean power does the engine deliver", "mean power", "power"), ("P", "P_m", "W")),
    "S343": (("mass of nitrogen boils away", "mass of nitrogen", "mass"), ("m", "M", "m_b")),
    "S344": (("temperature of the water", "temperature", "switched off"), ("Tf", "T_f", "T")),
    "S345": (("pressure of the gas in the vessel to fall to half", "fall to half", "how long"), ("th", "t_h", "t")),
    "S346": (("entropy is generated", "entropy generated", "entropy"), ("dS", "ΔS", "S")),
    "S347": (("ions with their spin along the field exceed", "exceed the ions", "amount"), ("dn", "Δn", "n")),
    "S348": (("temperature of the air at the cabin", "temperature of the air", "temperature"), ("T", "T_c", "T_cab")),
    "S349": (("net power must the motor supply", "net power", "power"), ("W", "W_net", "P")),
    "S350": (("mass of ice melts", "mass of ice", "mass"), ("mi", "m_i", "m")),
}
