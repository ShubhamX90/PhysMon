"""M500 phase 4, batch b12: v2.1 role-by-value specifications for the new structures S511 to S520 (fluids: hydrostatics, buoyancy, surface tension, capillarity and manometers; plan revision v2.2, section G,
the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-HH of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further depth of the same oil poured onto
  the oil layer, a further cargo loaded onto the deck of the barge, a further depth of the same water poured into the cylinder or the dish, a tube tilted a further angle about its open end, a further height of the same liquid let into
  the tank above a fixed window, a tube swung down a further angle towards the horizontal about its joint, a further mass of lead shot fixed to the diver or dropped into the cup, a further length of the water column in the limb). The base
  states the value of the part as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X); every R sentence
  says how the addition enters (the same oil at the same temperature lying on top of the layer, the cargo spread evenly so that the barge stays level, the tube turning about its open end that stays just below the surface of the mercury, the same
  liquid let into the tank above a fixed window, the supply pressure unchanged, the lead shot of negligible volume: lesson GG) and what is held fixed;
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, stands in the same laboratory or workshop near the apparatus and is tended by the
  experimenter as part of running the session (lesson II of the wave-11 panel), holds no liquid of the experiment, is no part of the vessel or the line, is of another type than the target and receives a routine action
  of the same unit as the R quantity, for a reason that the scene clause shows (lessons BB, GG and II): a fire bucket by the laboratory door that holds too little sand gets a further depth, the counterweight carrier of a jib
  crane in the workshop bay gets a further mass of ballast plates, a tray of vermiculite for cooling crucibles gets a further depth, an inspection mirror on a stand is tilted up a further stage, a rubber gas tube of a Bunsen
  burner gets a further length joined on, a spill tray under the solvent cabinet gets a further depth of granules, the sloping top of a sample cabinet is let down a further stage, a cork pendulum bob gets a further lump of
  putty, the rail of an optical bench gets a further length bolted on, and a hacksaw blade clamped for a vibration demonstration gets a lump of putty on its tip. A different object is used in every structure of the batch
  and none was used in b01 to b14 or elsewhere in the batch. A same-object D (pair 1,
  `same_object_other_event`: "On an earlier day, for one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and
  consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, a further part has been <added> ...", R1 "During the session, before X, <target> has been <given> ...", D1 "On an earlier day, for one run, <target>
  had been <given> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity only where a real cancellation exists: S515 the density of the liquid (the pressure on a strip of the window is the density times g times its depth, so the density stands in the force and in its moment and cancels in the depth
  of the centre of pressure); the other nine have none (see `NO_C`);
* a K quantity where the physics itself switches law, whose value does not enter the gold inside the regime: S512 the depth of the water in the basin (a barge floating clear of the bottom against a barge resting on it), S513 the volume of
  the block (a block that floats displaces its mass of water, one that sinks displaces its volume) and S514 the length of the tube (a barometer with a vacuum above the mercury against a tube that the mercury fills). K_out is infeasible in each
  case because the base states the regime in words. The other seven structures have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b12 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"
KNOWN = FILL  # N fill stays the dataset-wide "a modest amount" (review, J15.1-115)


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b12)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    tail = f" of {noun}" if noun else ""
    return Pair("p1", f"{{relation}} {{value}} {{unit}}{tail}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    tail = f" of {noun}" if noun else ""
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}}{tail}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S511 --------------------------------------------------------------------------------------------------------------------------

S511 = _spec(
    "S511", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(9.0, 14.0, 21.0), heldout_values=(11.0, 17.0),
    relevant=rv.RelevantWiring("ho", "add", "A further depth of the same oil, at the same temperature, poured onto the oil layer and coming to rest on top of it, adds its depth to the depth of the oil layer, so ho becomes ho + q."),
    scene_clause="A fire bucket by the door of the laboratory holds too little sand to smother a spill fire.",
    scene_object_rationale="A fire bucket by the door of the laboratory holds sand and no liquid of the tank, and is no part of it; pouring a further depth of sand into the bucket changes only the bucket, which has no connection with the tank, its water or its oil.",
    scene_refs=("fire bucket",), target_terms=("tank", "oil", "water", "pressure", "liquid", "bottom"),
    pairs=(
        _pair0("before the pressure is read", "a further depth of the same oil, at the same temperature, has been poured onto the top of the oil layer, the liquids coming to rest, to add",
               "a further depth of sand has been poured into the fire bucket by the door from the sack in the stock cupboard, to smother a spill fire, to add", "depth",
               "Pouring a further depth of sand into the fire bucket changes only the bucket; the tank, its water and its oil keep their values.",
               ("both liquids are incompressible and at rest", "the boundary between them is flat and horizontal"), "The R sentence refers to the oil and to the pressure before the context introduces them."),
        _pair1("before the pressure is read", "the tank", "given a further depth of the same oil, at the same temperature, poured onto the top of the oil layer, the liquids coming to rest, to add", "depth",
               ("both liquids are incompressible and at rest", "the boundary between them is flat and horizontal"),
               "The further depth of oil had been poured onto the layer on an earlier day, for one run, which is over; the depth of the oil layer stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b12: R is a further depth of the same oil poured onto the oil layer, the liquids coming to rest, the water keeping its depth (the base states the depth of the oil layer when today's session begins; the question counts all the oil in the tank); the pair-0 D pours a further depth of sand into a fire bucket by the laboratory door; no C and no K (see NO_C, NO_K).")

# --- S512 --------------------------------------------------------------------------------------------------------------------------

S512_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the depth of the water in the basin", "length", "m", (1.6, 2.2, 2.9),
        "The depth of the water in the basin {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured at")),
        "q > dr", "H - q", 0.12, nonnumeric_fill="a known value"),
    _ko("The problem states that the barge floats clear of the bottom of the basin, so that the water is deeper than the draught of the barge; a basin so shallow that its depth q is less than the draught would contradict that statement, "
        "the hull would rest on the bottom with the water q deep along its side, and the deck would stand at the height of the hull less q above the water, whatever the mass of the cargo."),
    (1.9, 2.5))

S512 = _spec(
    "S512", quantity_phrase="a further mass", quantity_type="mass", unit="kg", values=(1500.0, 3500.0, 4500.0), heldout_values=(2200.0, 3700.0),
    relevant=rv.RelevantWiring("mc", "add", "A further cargo, spread evenly over the deck so that the barge stays level and floats clear of the bottom, adds its mass to the mass of the cargo aboard, so mc becomes mc + q."),
    conditional=S512_K,
    scene_clause="The counterweight carrier of the jib crane in the workshop bay carries too little ballast to balance the heavy casting that the crane is to lift.",
    scene_object_rationale="The counterweight carrier of the jib crane in the workshop bay of the laboratory carries no cargo of the barge and floats on nothing; hanging a further mass of ballast plates on the carrier changes only the crane, which has no connection with the barge or the basin.",
    scene_refs=("jib crane",), target_terms=("barge", "cargo", "water", "basin", "deck", "hull", "harbour"),
    pairs=(
        _pair0("before the deck is measured", "a further cargo has been loaded onto the barge and spread evenly over the deck, the barge staying level and floating clear of the bottom, to add",
               "a further mass of ballast plates has been hung on the counterweight carrier of the jib crane in the workshop bay to balance the heavy casting, to add", "",
               "Hanging a further mass of ballast plates on the counterweight carrier of the jib crane changes only the crane; the barge, its cargo, the basin and the water keep their values.",
               ("closed watertight box", "keel clear of the bottom of the basin"), "The R sentence refers to the barge and to the height of its deck before the context introduces them.", fill=KNOWN),
        _pair1("before the deck is measured", "the barge", "loaded with a further cargo, spread evenly over the deck, the barge staying level and floating clear of the bottom, to add", "",
               ("closed watertight box", "keel clear of the bottom of the basin"),
               "The further cargo had been loaded onto the barge on an earlier day, for one run, which is over; the mass of the cargo stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further cargo spread evenly over the deck so that the barge stays level and floats clear of the bottom (the base states the mass of the cargo aboard when today's session begins; the question counts all the cargo aboard); the pair-0 D hangs a further mass of ballast plates on the counterweight carrier of a jib crane in the workshop bay; no C; K is the depth of the water in the basin (a barge floating clear of the bottom against a barge resting on it).")

# --- S513 --------------------------------------------------------------------------------------------------------------------------

S513_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the volume of the block", "volume", "cm^3", (1200.0, 1500.0, 1800.0),
        "The volume of the block {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been found to be")),
        "q > m/rho", "h + q/A", 300.0, nonnumeric_fill="a known value"),
    _ko("The problem states that the block floats freely, so that its mean density is below that of the water; a block so small for its mass that its volume q is less than the mass over the density of the water would contradict that "
        "statement, it would sink, displace its whole volume, and the water, deep enough to cover it, would stand at the depth h + q/A, whatever its mass."),
    (1350.0, 1650.0))

S513 = _spec(
    "S513", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(2.5, 5.0, 7.0), heldout_values=(4.5, 9.0),
    relevant=rv.RelevantWiring("h", "add", "A further depth of the same water at the same temperature, poured into the cylinder before the block is lowered and coming to rest, adds its depth to the depth of the water, so h becomes h + q."),
    conditional=S513_K,
    scene_clause="A tray of vermiculite on the stock shelf, in which hot crucibles are set to cool, is too shallow to steady them.",
    scene_object_rationale="A tray of vermiculite on the stock shelf holds no water and is no part of the cylinder; spooning a further depth of vermiculite into the tray changes only the tray, which has no connection with the cylinder, its water or its block.",
    scene_refs=("tray",), target_terms=("cylinder", "water", "block", "bench", "floats"),
    pairs=(
        _pair0("before the block is lowered", "a further depth of the same water, at the same temperature, has been poured into the cylinder, the water coming to rest, deepening it by",
               "a further depth of vermiculite has been spooned into the tray on the stock shelf, to steady the hot crucibles, deepening it by", "",
               "Spooning a further depth of vermiculite into the tray on the stock shelf changes only the tray; the cylinder, its water and the block keep their values.",
               ("No water spills over the top", "at one constant temperature"), "The R sentence refers to the cylinder and to the block before the context introduces them.", fill=KNOWN),
        _pair1("before the block is lowered", "the cylinder", "filled with a further depth of the same water, at the same temperature, the water coming to rest, to add", "",
               ("No water spills over the top", "at one constant temperature"),
               "The further depth of water had been poured into the cylinder on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further depth of the same water at the same temperature poured into the cylinder before the block is lowered (the base states the depth of the water when today's session begins; the question counts all the water in the cylinder as it stands once the block floats); the pair-0 D spoons a further depth of vermiculite into a cooling tray on the stock shelf; no C; K is the volume of the block (a floating block displaces its mass of water, a sinking one its volume).")

# --- S514 --------------------------------------------------------------------------------------------------------------------------

S514_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the length of the tube from its closed end to its open end", "length", "m", (1.4, 1.65, 1.9),
        "The length of the tube from its closed end to its open end {relation} {value} {unit}.",
        (P("k0", "is"), P("k1", "has been measured at")),
        "q > ell", "q", 0.5, nonnumeric_fill="a known value"),
    _ko("The problem states that the tube is long enough for a vacuum space to remain above the mercury, so that the column has the length p/(rho g cos(alpha)) along the tube; a tube so short that its length q, measured from the closed end "
        "down to the open end just below the surface of the dish, is less than that length would contradict that statement, the mercury would fill the whole tube, held up by the pressure of the air, and the column "
        "would be q long, whatever the tilt."),
    (1.45, 1.75))

S514 = _spec(
    "S514", quantity_phrase="a further tilt", quantity_type="angle", unit="deg", values=(6.0, 12.0, 18.0), heldout_values=(9.0, 15.0),
    relevant=rv.RelevantWiring("alpha", "add", "A further tilt of the straight tube about its open end, which stays just below the surface of the mercury in the dish, adds its angle to the tilt from the vertical, so alpha becomes alpha + q."),
    cancelling=None,
    conditional=S514_K,
    scene_clause="An inspection mirror on a stand beside the bench faces too far down to show the rear panel of the instrument that is to be checked.",
    scene_object_rationale="An inspection mirror on a stand beside the bench holds no mercury and is no part of the barometer; tilting it up a further stage on its pivot changes only the mirror, which has no connection with the tube, the dish or the air in the laboratory.",
    scene_refs=("inspection mirror",), target_terms=("tube", "mercury", "barometer", "column", "dish", "vacuum"),
    pairs=(
        _pair0("before the column is read", "the tube has been tilted further from the vertical in the same plane, still turning about its open end, to add",
               "the inspection mirror on the stand has been tilted up a further stage on its pivot, to show the rear panel, to add", "tilt",
               "Tilting the inspection mirror up a further stage on its pivot changes only the mirror; the tube, the mercury in it and the dish keep their values.",
               ("uniform temperature", "capillary depression of the mercury in the tube is neglected"), "The R sentence refers to the tube and to the column before the context introduces them."),
        _pair1("before the column is read", "the barometer", "given a further tilt of its tube from the vertical in the same plane, the tube still turning about its open end, to add", "tilt",
               ("uniform temperature", "capillary depression of the mercury in the tube is neglected"),
               "The further tilt had been given to the tube on an earlier day, for one run, which is over; the tilt stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b12: R is a further tilt of the straight tube about its open end, which stays just below the surface of the mercury (the base states the tilt when today's session begins; the question counts the tilt as it stands when the column is read); the pair-0 D tilts an inspection mirror up a further stage on its stand; no C (the bore of the tube has no honest dimensionally consistent wrong law); K is the length of the tube (a vacuum above the mercury against a tube that the mercury fills).")

# --- S515 --------------------------------------------------------------------------------------------------------------------------

S515_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the density of the liquid", "density", "kg/m^3", (790.0, 1050.0, 1260.0), "The liquid {relation} {value} {unit}.",
        (P("c0", "has a density of"), P("c1", "has been weighed at a density of")),
        "(q*g*(Ic + A*yc**2))/(q*g*A*yc) - yc",
        ("the force of the liquid on a strip of the window at the depth y is q g y times the area of the strip, where q is the density, so the force on the whole window is q g times the first moment of its area, q g A yc",
         "the moment of those forces about the line of the free surface is q g times the second moment of the area, q g (Ic + A yc^2), and the depth of the centre of pressure is the moment over the force, in which q g cancels"),
        "(Ic/(A*yc))*q/1000", nonnumeric_fill="a known value"),
    "standard", "That the centre of pressure of a submerged plane area does not depend on the density of the liquid is a standard result of hydrostatics: the pressure on every strip is proportional to the density, so the density stands in the "
                "force and in its moment and cancels in their ratio.", (860.0, 1230.0))

S515 = _spec(
    "S515", quantity_phrase="a further height", quantity_type="length", unit="m", values=(0.6, 1.2, 1.8), heldout_values=(0.9, 1.5),
    relevant=rv.RelevantWiring("yc", "add", "More of the same liquid, let into the tank of uniform cross-section above the fixed window, which stays entirely below the free surface, lifts the free surface by the stated height, so the depth of the centre of the window yc becomes yc + q."),
    cancelling=S515_C,
    scene_clause="The rubber gas tube from the tap to the Bunsen burner on the side bench is too short to let the burner stand under its tripod.",
    scene_object_rationale="The rubber gas tube of a Bunsen burner holds no liquid and is no part of the tank or its window; joining a further length of rubber tubing to it changes only the burner supply, which has no connection with the tank or its liquid.",
    scene_refs=("gas tube",), target_terms=("window", "tank", "liquid", "pressure", "surface", "plane"),
    pairs=(
        _pair0("before the window is observed", "the free surface of the liquid has been lifted by letting in more of the same liquid, at the same temperature, the liquid coming to rest, to add",
               "a further length of rubber tubing has been joined on to the gas tube of the Bunsen burner with a straight connector, to reach the tripod, to add", "",
               "Joining a further length of rubber tubing to the gas tube of the Bunsen burner changes only the burner supply; the tank, its liquid and its window keep their values.",
               ("incompressible and at rest", "only the pressure due to the liquid counts"), "The R sentence refers to the window and to the tank before the context introduces them.", fill=KNOWN),
        _pair1("before the window is observed", "the tank", "given more of the same liquid, at the same temperature, up to a higher free surface, the liquid coming to rest, to add", "",
               ("incompressible and at rest", "only the pressure due to the liquid counts"),
               "The further height of liquid had been let into the tank on an earlier day, for one run, which is over; the depth of the centre of the window stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further height of the same liquid let into the tank above the fixed window, which stays entirely below the free surface (the base states the depth of the centre of the window when today's session begins; the question counts the liquid as it stands when the window is observed); the pair-0 D joins a further length of rubber tubing to the gas tube of a Bunsen burner; C is the density of the liquid (it cancels in the centre of pressure); no K (see NO_K).")

# --- S516 --------------------------------------------------------------------------------------------------------------------------

S516 = _spec(
    "S516", quantity_phrase="a further depth", quantity_type="length", unit="cm", values=(1.5, 3.0, 4.5), heldout_values=(2.0, 3.5),
    relevant=rv.RelevantWiring("d", "add", "A further depth of the same water at the same temperature, poured into the dish and coming to rest, adds its depth to the depth of the water in the dish, so d becomes d + q."),
    scene_clause="The spill tray under the solvent cabinet has only a thin bed of absorbent granules and would not soak up a spill.",
    scene_object_rationale="The spill tray under the solvent cabinet holds granules and none of the water of the dish, and is no part of the tube or the dish; pouring a further depth of granules into the tray changes only the tray, which has no connection with the tube, the dish or the water.",
    scene_refs=("spill tray",), target_terms=("tube", "water", "dish", "meniscus", "glass", "bore"),
    pairs=(
        _pair0("before the tube is read", "a further depth of the same water, at the same temperature, has been poured into the dish, the water coming to rest, to add",
               "a further depth of absorbent granules has been poured into the spill tray under the solvent cabinet, to soak up a spill, to add", "",
               "Pouring a further depth of absorbent granules into the spill tray changes only the tray; the tube, the dish and the water keep their values.",
               ("spherical cap", "one constant temperature"), "The R sentence refers to the dish and to the tube before the context introduces them.", fill=KNOWN),
        _pair1("before the tube is read", "the dish", "filled with a further depth of the same water, at the same temperature, the water coming to rest, to add", "",
               ("spherical cap", "one constant temperature"),
               "The further depth of water had been poured into the dish on an earlier day, for one run, which is over; the depth stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further depth of the same water at the same temperature poured into the dish, the lower end of the tube staying clear of the bottom and below the surface (the base states the depth of the water in the dish when today's session begins; the question counts all the water in the dish as it stands when the tube is read); the pair-0 D pours a further depth of absorbent granules into a spill tray under the solvent cabinet; no C and no K (see NO_C, NO_K).")

# --- S517 --------------------------------------------------------------------------------------------------------------------------

S517 = _spec(
    "S517", quantity_phrase="a further slope", quantity_type="angle", unit="deg", values=(8.0, 13.0, 16.0), heldout_values=(10.0, 14.0),
    relevant=rv.RelevantWiring("alpha", "subtract", "A further swing of the tube down towards the horizontal about its joint with the cistern, which stays at the zero level, takes its angle off the inclination of the tube to the horizontal, so alpha becomes alpha - q."),
    scene_clause="The hinged sloping top of the sample cabinet beside the bench stands too steeply, and the run sheets laid on it slide off.",
    scene_object_rationale="The sloping top of the sample cabinet holds no oil and is no part of the manometer; letting it down a further stage on its chain stays changes only the cabinet, which has no connection with the tube, the cistern or the gas supply.",
    scene_refs=("sample cabinet",), target_terms=("tube", "cistern", "oil", "manometer", "gas", "reading"),
    pairs=(
        _pair0("before the reading is taken", "the tube has been swung down further about its joint with the cistern, in the same vertical plane, the supply pressure unchanged, to cut",
               "the sloping top of the sample cabinet has been let down a further stage on its chain stays, to stop the run sheets sliding, to cut", "slope",
               "Letting the sloping top of the sample cabinet down a further stage on its chain stays changes only the cabinet; the tube, the oil in it and the gas supply keep their values.",
               ("flat surfaces", "weight of the gas are neglected"), "The R sentence refers to the tube and to the reading before the context introduces them."),
        _pair1("before the reading is taken", "the manometer", "given a further swing of its tube down about the joint with the cistern, the supply pressure unchanged, to cut", "slope",
               ("flat surfaces", "weight of the gas are neglected"),
               "The further swing had been given to the tube on an earlier day, for one run, which is over; the inclination stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b12: R is a further swing of the tube down towards the horizontal about its joint with the cistern, the supply pressure unchanged (the base states the inclination when today's session begins; the question counts the tube as it stands when the reading is taken); the pair-0 D lets the sloping top of a sample cabinet down a further stage; no C and no K (see NO_C, NO_K).")

# --- S518 --------------------------------------------------------------------------------------------------------------------------

S518 = _spec(
    "S518", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(0.5, 0.9, 1.4), heldout_values=(0.7, 1.2),
    relevant=rv.RelevantWiring("m", "add", "A further mass of lead shot of negligible volume, fixed to the diver with the trapped air unchanged, adds its mass to the mass of the diver, so m becomes m + q."),
    scene_clause="A cork pendulum hangs from the stand beside the bench to mark seconds, and its bob is too light to keep swinging steadily.",
    scene_object_rationale="A cork pendulum on the stand beside the bench is no part of the tank and is in no liquid; pressing a further lump of putty into its bob changes only the pendulum, which has no connection with the diver, the tank or the water.",
    scene_refs=("pendulum",), target_terms=("diver", "tube", "glass", "water", "tank", "air", "depth"),
    pairs=(
        _pair0("before the diver is lowered", "a further mass of lead shot of negligible volume has been fixed to the diver, the trapped air unchanged, to add",
               "a further lump of putty has been pressed into the cork bob of the pendulum on the stand, to steady its swing, to add", "",
               "Pressing a further lump of putty into the cork bob of the pendulum changes only the pendulum; the diver, the tank and the water keep their values.",
               ("the water is incompressible", "ideal gas at the constant temperature of the water"), "The R sentence refers to the diver before the context introduces it.", fill=KNOWN),
        _pair1("before the diver is lowered", "the diver", "fixed with a further mass of lead shot of negligible volume, the trapped air unchanged, to add", "",
               ("the water is incompressible", "ideal gas at the constant temperature of the water"),
               "The further lead shot had been fixed to the diver on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further mass of lead shot of negligible volume fixed to the diver, the trapped air unchanged (the base states the mass of the diver when today's session begins; the question counts everything fixed to the diver as it stands when it is lowered); the pair-0 D presses a further lump of putty into the cork bob of a pendulum; no C and no K (see NO_C, NO_K).")

# --- S519 --------------------------------------------------------------------------------------------------------------------------

S519 = _spec(
    "S519", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(15.0, 25.0, 35.0), heldout_values=(22.0, 32.0),
    relevant=rv.RelevantWiring("d", "add", "A further volume of the same water, poured into the left limb, whose bore it fills for the stated length, lengthens the column of water, measured from the boundary with the mercury up to its free surface, by that length, so d becomes d + q."),
    scene_clause="The rail of the optical bench on the side table is too short for the lamp and the screen to be set at the distances that the exercise sheet gives.",
    scene_object_rationale="The rail of the optical bench on the side table holds no liquid and is no part of the U-tube; bolting a further length of rail to its end changes only the optical bench, which has no connection with the U-tube, its mercury or its water.",
    scene_refs=("optical bench",), target_terms=("limb", "mercury", "water", "boundary", "U-tube", "column"),
    pairs=(
        _pair0("before the level is read", "a further length of the same water, measured in the bore of the left limb, has been poured into it, the boundary with the mercury coming to rest, to add",
               "a further length of rail has been bolted on to the end of the rail of the optical bench on the side table, to carry the screen, to add", "",
               "Bolting a further length of rail to the end of the rail of the optical bench changes only the optical bench; the U-tube, its mercury and its water keep their values.",
               ("incompressible and at rest", "no water gets into the right limb"), "The R sentence refers to the left limb and to the level before the context introduces them.", fill=KNOWN),
        _pair1("before the level is read", "the left limb", "topped up with more of the same water, the boundary with the mercury coming to rest, to lengthen the column of water by", "",
               ("incompressible and at rest", "no water gets into the right limb"),
               "The further length of water had been poured into the left limb on an earlier day, for one run, which is over; the length of the column stated when today's session begins is not changed by it.", fill=KNOWN),
    ),
    notes="M500 phase 4 b12: R is a further length of the same water poured into the left limb, so that the column measured from the boundary to its free surface is longer by that amount, the boundary coming to rest again (the base states the length of the column when today's session begins; the question counts the column as it stands when the level is read); the pair-0 D bolts a further length of rail to the rail of an optical bench; no C and no K (see NO_C, NO_K).")

# --- S520 --------------------------------------------------------------------------------------------------------------------------

S520 = _spec(
    "S520", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(1.2, 2.5, 3.5), heldout_values=(1.8, 3.0),
    relevant=rv.RelevantWiring("ml", "add", "A further mass of lead shot dropped into the cup, which hangs from the threads clear of the water, adds its mass to the mass of the cup and its shot, so ml becomes ml + q."),
    scene_clause="A hacksaw blade clamped at the edge of the side bench for a demonstration of vibration vibrates too fast for the class to count its swings.",
    scene_object_rationale="A hacksaw blade clamped at the edge of the side bench touches no water and is no part of the balance; pressing a further lump of putty onto its free tip changes only the blade, which has no connection with the ring, the film or the balance.",
    scene_refs=("hacksaw blade",), target_terms=("ring", "balance", "film", "cup", "shot", "water", "threads"),
    pairs=(
        _pair0("before the force is read", "a further mass of lead shot has been dropped into the cup, which stays clear of the water, to add",
               "a further lump of putty has been pressed onto the tip of the hacksaw blade, to slow its vibration, to add", "mass",
               "Pressing a further lump of putty onto the free tip of the hacksaw blade changes only the blade; the ring, the film and the balance keep their values.",
               ("hangs vertically from the ring", "buoyancy of the ring"), "The R sentence refers to the cup and to the force before the context introduces them."),
        _pair1("before the force is read", "the cup", "given a further mass of lead shot, which stays clear of the water, to add", "mass",
               ("hangs vertically from the ring", "buoyancy of the ring"),
               "The further lead shot had been dropped into the cup on an earlier day, for one run, which is over; the mass of the cup and its shot stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b12: R is a further mass of lead shot dropped into the cup that hangs from the threads clear of the water (the base states the mass of the cup and its shot when today's session begins; the question counts the cup and all the shot in it as it stands then); the pair-0 D presses a further lump of putty onto the free tip of a clamped hacksaw blade; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S511, S512, S513, S514, S515, S516, S517, S518, S519, S520)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S512": "a barge floating clear of the bottom against a barge resting on it: with the basin deeper than the draught, the freeboard is the height of the hull less the draught (Wh/g + mc)/(rho L W), independent of the "
            "depth of the basin; with the basin shallower than the draught, the hull rests on the bottom and the deck stands the height of the hull less the depth of the water above the water",
    "S513": "a floating block against a sinking block: with a mean density below that of the water, the block displaces its mass of water, so that the depth is h + m/(rho A), independent of its volume; with a mean density above "
            "that of the water, it sinks and displaces its whole volume, so that the depth is h + V/A",
    "S514": "a vacuum above the mercury against a tube that the mercury fills: with the tube longer than the column, the column along the tube is p/(rho g cos(alpha)), independent of the length of the tube; with the tube shorter "
            "than that, the mercury fills the whole tube, held up by the air, and the column is as long as the tube",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S511": "The pressure follows from the depths and densities of the two layers and g, all of which survive; the cross-section of the tank, which would cancel in the weight over the area, does not enter a relation as such, and "
            "nothing is carried through a relation and then cancelled for a physical reason.",
    "S512": "The freeboard follows from the dimensions of the hull, the masses and the density of the water, all of which survive; g cancels in the balance of weight and buoyancy but does not enter a relation of the graph, "
            "and nothing is carried through a relation and then cancelled for a physical reason.",
    "S513": "The depth follows from the cross-section, the depth of the water, the density and the mass of the block, all of which survive; the volume of the block does not enter a relation, and nothing is carried through a "
            "relation and then cancelled.",
    "S514": "The column follows from the pressure, the density, g and the tilt, all of which survive; the bore of the tube cancels in the balance of force and weight, but a wrong law that keeps the bore and has the "
            "dimension of a length would need a reference length that the graph does not provide, so no honest C sentence exists.",
    "S516": "The height follows from the depth of the dish, the radius of the bore, the surface tension, the contact angle, the density and g, all of which survive; no further quantity enters a relation and then cancels for a "
            "physical reason.",
    "S517": "The reading follows from the pressure, the two diameters, the inclination, the density and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S518": "The depth follows from the volumes of the air and the glass, the mass, the density, the air pressure and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S519": "The rise follows from the two diameters, the length of the column, the two densities and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S520": "The force follows from the radius, the two masses, the surface tension and g, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
}
NO_K: dict[str, str] = {
    "S511": "The pressure on the bottom is the sum of the density times g times the thickness of each layer whichever liquid is above, so no independent quantity selects another law; the order of the layers is stated by the base.",
    "S515": "The centre of pressure of a window that is entirely below the free surface follows the second-moment law; a window that rose through the free surface would be a different problem with a different geometry, and no "
            "independent quantity of the problem selects it, because the depth of the centre is the quantity that R changes.",
    "S516": "The narrow-tube law holds while the radius of the bore is small compared with the capillary length of the water, a condition on the radius, which is an input of the gold; the base states the narrow tube, "
            "and no independent quantity of the problem selects another law with a closed form in the stated quantities.",
    "S517": "The manometer law holds while the oil stays in the tube, a condition on the reading, which is the answer, and on the length of the tube, which the base does not state; no independent quantity selects another "
            "law with a closed form.",
    "S518": "The depth follows from Boyle's law for the air at the constant temperature of the water; the isothermal law is stated by the base, and no independent quantity of the problem selects another law with a closed "
            "form in the stated quantities.",
    "S519": "The balance of the two columns holds while neither liquid leaves the tube, a condition on the lengths of the limbs, which the base states only as long enough, and on the answer; no independent quantity selects "
            "another law with a closed form.",
    "S520": "The pull of the film is 4 pi R sigma while the film hangs vertically from both edges of a ring of negligible thickness, a condition stated by the base; no independent quantity of the problem selects another "
            "law with a closed form in the stated quantities.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S511": (("what pressure do the two liquids produce", "pressure do the two liquids produce"), ("p", "P", "pressure")),
    "S512": (("how high is the deck above the water surface", "deck above the water surface"), ("fb", "freeboard", "h")),
    "S513": (("how deep is the water in the cylinder", "deep is the water in the cylinder"), ("Hf", "H", "depth")),
    "S514": (("how long is the column of mercury", "column of mercury in the tube"), ("ell", "l", "length")),
    "S515": (("how far below the centre of the window", "far below the centre of the window"), ("off", "e", "offset")),
    "S516": (("how high above the bottom of the dish", "lowest point of the meniscus"), ("Hm", "H", "height")),
    "S517": (("what is the reading", "reading, the distance along the tube"), ("ell", "l", "reading")),
    "S518": (("at what depth below the surface is the diver", "diver neutrally buoyant"), ("hs", "h", "depth")),
    "S519": (("by how much has the surface of the mercury in the right limb risen", "surface of the mercury in the right limb risen"), ("xr", "x", "rise")),
    "S520": (("what force does the balance show", "force does the balance show"), ("F", "Fb", "force")),
}
