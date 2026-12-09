"""M500 phase 4, batch b07: v2.1 role-by-value specifications for the new structures S461 to S470 (optics: wave optics, interference, thin films, diffraction, gratings,
polarization and coherence; plan revision v2.2, section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-FF of the two-judge review; admission
standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity is always an ADDED piece of a named part (a further section of the rail between the slit and the
  screen, a further foil in the stack that holds the plates apart, a further tube of sugar solution in line, a further section of rail between the slit and the biprism, a further
  shim under the holder of the slit, a further strip of the ruled area uncovered by the mask, a further layer of the coating, a further shim in the spacer of the etalon, a further
  slab of the filter glass, a further section of the gas cell). The base text states the value of the part it joins as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does
  not name the added piece, so that each R sentence is a change made during the run with one reading (lessons N, W and X);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, is plainly not part of the light
  path, is of another type than the target and receives a routine action of the same unit as the R quantity, for a reason that the scene clause shows (lesson BB): a laptop whose
  power lead does not reach the socket gets a further length of extension lead, a box of lens tissues whose cling-film cover has split gets a further layer of cling film, a sink whose tap hose
  does not reach the bucket gets a further length of hose, a monitor whose video cable is too short gets a further length of cable, a drawing board that rocks on a low corner gets a
  further sheet of paper under it, a door whose draught excluder is too narrow gets a further strip of foam, an electron-microscope specimen that must conduct gets a further layer of
  gold, a balance that is off level gets a further slip of card under its foot, a cork board whose pins poke through gets a further layer of cork tile, and a telescopic stand that holds the run sheet too low
  gets a further section drawn out of its post. A different object is used in every structure of the batch. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for
  one run", never a change applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and
  consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, <a further part> has been <joined>", R1 "During the session, before X, <target> has
  been <joined> ...", D1 "On an earlier day, for one run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* a C quantity where a real cancellation exists and the quantity is not in the base: the length of the other arm of the Michelson interferometer (S470: the count of fringes is the
  extra optical path of the filled cell over the evacuated cell, and the path through the other arm is the same in both states, so that it cancels from the difference);
* a K quantity where the physics itself switches law: S462 the refractive index of the bottom plate against that of the oil (the half-wave change of the reflection at the bottom face
  of the oil, and with it which fringe is dark at the edge), S466 the diameter of the beam against the uncovered width of the grating (the lines that are lit), S467 the refractive
  index of the glass against that of the coating (the half-wave change at the glass, and with it the order of the minimum), S469 the coherence length of the laser against the path
  difference of the beams (amplitudes add in a coherent sum, intensities add in an incoherent one). K_out is infeasible in each case because the base states the regime in words.
  S461, S463, S464, S465, S468 and S470 have no K: see `NO_K`.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b07 as lg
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
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b07)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


# --- S461 --------------------------------------------------------------------------------------------------------------------------

S461 = _spec(
    "S461", quantity_phrase="a further length", quantity_type="length", unit="m", values=(0.8, 1.4, 2.2), heldout_values=(0.9, 1.6),
    relevant=rv.RelevantWiring("L", "add", "A further section bolted into the rail adds its length to the length of rail between the slit and the screen, so L becomes L + q."),
    scene_clause="A laptop that logs the room temperature stands on the bench, and its power lead does not reach the wall socket.",
    scene_object_rationale="A laptop that logs the room temperature holds no part of the diffraction; a further length of extension lead plugged into its power lead, to reach the "
                           "wall socket, changes only the supply of the laptop and sends no light to the screen.",
    scene_refs=("laptop",), target_terms=("slit", "screen", "rail", "pattern", "band", "minima", "diffraction"),
    pairs=(
        _pair0("before the pattern is measured", "a further section of rail has been bolted into the rail between the slit and the screen to add",
               "a further length of extension lead has been plugged into the laptop's power lead to add", "length",
               "A further length of extension lead plugged into the power lead of the laptop changes only where the laptop can be plugged in; the slit, the screen and the light keep their values.",
               ("far-field", "all angles are small"), "The R sentence refers to the rail and to the pattern before the context introduces them."),
        _pair1("before the pattern is measured", "the rail between the slit and the screen", "lengthened by a further section, to add", "length", ("far-field", "all angles are small"),
               "The further section had been in the rail on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further section of rail between the slit and the screen (the base states the length of rail when today's session begins and that the screen is "
          "mounted at its end; the question counts every section between the slit and the screen); the pair-0 D lengthens the power lead of a laptop with an extension lead; no C and "
          "no K (see NO_C, NO_K).")

# --- S462 --------------------------------------------------------------------------------------------------------------------------

S462_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the refractive index of the glass of the bottom plate", "refractive_index", "1", (1.46, 1.50, 1.52),
        "The glass of the bottom plate {relation} {value}.",
        (P("k0", "has a refractive index of"), P("k1", "is known to have a refractive index of")),
        "q < n", "lam*Lw/(4*n*h)", 1.85, nonnumeric_fill="a known value"),
    _ko("The problem states that both plates are of glass of lower refractive index than the oil; a bottom plate of higher index than the oil would contradict that statement, and the "
        "reflection at the bottom face of the oil would then change phase by half a wavelength as well, which the problem excludes."),
    (1.44, 1.48))

S462 = _spec(
    "S462", quantity_phrase="a further thickness", quantity_type="length", unit="μm", values=(7.0, 11.0, 15.0), heldout_values=(9.0, 13.0),
    relevant=rv.RelevantWiring("h", "add", "A further foil slid into the stack adds its thickness to the thickness of the stack, so h becomes h + q."),
    conditional=S462_K,
    scene_clause="A dish of rinsing water on the side bench is kept covered with cling film against dust, and the film has split along one side.",
    scene_object_rationale="A dish of rinsing water on the side bench holds no part of the wedge; a further layer of cling film stretched over it, to keep the dust out, "
                            "changes only the cover of the dish and sends no light into the oil.",
    scene_refs=("dish of rinsing water",), target_terms=("plates", "oil", "foil", "fringe", "edge", "wedge", "glass"),
    pairs=(
        _pair0("before the fringes are viewed", "a further foil has been slid into the stack of foils between the two plates, adding",
               "the split cling film over the dish of rinsing water has been mended with a further layer, adding", "thickness",
               "A further layer of cling film mended over the split cover of the dish of rinsing water changes only the cover of the dish; the plates, the oil and the stack of foils keep their values.",
               ("small", "normal incidence"), "The R sentence refers to the stack and to the fringes before the context introduces them."),
        _pair1("before the fringes are viewed", "the stack of foils", "built up with a further foil, to add", "thickness", ("small", "normal incidence"),
               "The further foil had been in the stack on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further foil in the stack that holds the plates apart (the base states the thickness of the stack when today's session begins; the question counts every "
          "foil in it); the pair-0 D mends the split cling film over a dish of rinsing water on the same bench with a further layer (wave-11 repair, lesson II: the object is on the side bench of the same laboratory); no C; K is the index of the bottom plate (below the oil's, the edge is dark and the first dark fringe "
          "is where the round trip is one wavelength; above the oil's, the edge is bright and the first dark fringe is at half of that).")

# --- S463 --------------------------------------------------------------------------------------------------------------------------

S463 = _spec(
    "S463", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(18.0, 21.0, 24.0), heldout_values=(19.0, 23.0),
    relevant=rv.RelevantWiring("L", "add", "A further tube of the same solution placed in line adds its length to the length of solution in the beam, so L becomes L + q."),
    scene_clause="A sink beside the bench has a rubber hose on its tap that does not reach the bucket on the floor.",
    scene_object_rationale="A sink with a hose on its tap holds no part of the beam; a further length of rubber hose pushed onto the tap hose, to reach the bucket, changes only "
                           "where the water runs and sends no light along the tube.",
    scene_refs=("sink",), target_terms=("tube", "solution", "beam", "analyser", "polarisation", "power"),
    pairs=(
        _pair0("before the power is measured", "a further tube of the same solution has been placed in line with the first to add",
               "a further length of rubber hose has been pushed onto the sink's tap hose to add", "length",
               "A further length of rubber hose pushed onto the tap hose of the sink changes only where the water runs; the solution, the windows and the analyser keep their values.",
               ("ideal analyser", "same sense"), "The R sentence refers to the first tube and to the power before the context introduces them."),
        _pair1("before the power is measured", "the column of solution", "joined to a further tube of the same solution in line, to add", "length", ("ideal analyser", "same sense"),
               "The further tube had been in line on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further tube of the same solution in line (the base states the length of the tube in the beam when today's session begins and that the analyser is "
          "parallel to the plane of the light that enters the first tube; the question counts every length of tube); the pair-0 D lengthens the tap hose of a sink; no C and no K "
          "(see NO_C, NO_K).")

# --- S464 --------------------------------------------------------------------------------------------------------------------------

S464 = _spec(
    "S464", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(22.0, 28.0, 40.0), heldout_values=(24.0, 26.0),
    relevant=rv.RelevantWiring("a", "add", "A further section of rail fitted between the slit and the biprism adds its length to the distance from the slit to the biprism, so a becomes a + q."),
    scene_clause="A monitor on a trolley beside the bench shows the logged readings to the class, and its video cable is too short to reach the computer.",
    scene_object_rationale="A monitor on a trolley that shows the logged readings holds no part of the interference; a further length of video cable plugged into its cable, to reach the "
                           "computer, changes only that cable and sends no light to the screen of the fringes.",
    scene_refs=("monitor",), target_terms=("biprism", "slit", "fringe", "rail", "screen", "interference"),
    pairs=(
        _pair0("before the fringes are measured", "a further section of rail has been fitted between the slit and the biprism to add",
               "a further length of video cable has been plugged into the monitor's video cable to add", "length",
               "A further length of video cable plugged into the cable of the monitor changes only the reach of that cable; the biprism, the slit and the screen keep their values.",
               ("thin glass biprism", "angles are small"), "The R sentence refers to the biprism and to the fringes before the context introduces them."),
        _pair1("before the fringes are measured", "the rail between the slit and the biprism", "lengthened by a further section, to add", "length", ("thin glass biprism", "angles are small"),
               "The further section had been in the rail on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further section of rail between the slit and the biprism (the base states the distance from the slit to the biprism when today's session begins and "
          "that the screen stands a fixed distance behind the biprism; the question counts every section of rail between the slit and the biprism); the pair-0 D lengthens the video "
          "cable of a monitor; no C and no K (see NO_C, NO_K).")

# --- S465 --------------------------------------------------------------------------------------------------------------------------

S465 = _spec(
    "S465", quantity_phrase="a further thickness", quantity_type="length", unit="μm", values=(130.0, 180.0, 240.0), heldout_values=(160.0, 220.0),
    relevant=rv.RelevantWiring("h", "add", "A further shim under the holder of the slit adds its thickness to the thickness of the shims, so h becomes h + q."),
    scene_clause="A drawing board on which the observer sketches the pattern rocks on one low corner.",
    scene_object_rationale="A drawing board on which the observer sketches holds no part of the light path; a further sheet of paper slipped under its low corner, to stop the rocking, "
                           "changes only the board.",
    scene_refs=("drawing board",), target_terms=("slit", "mirror", "fringe", "shim", "screen", "holder"),
    pairs=(
        _pair0("before the fringe is located", "a further shim has been put under the holder of the slit on the mirror to add",
               "a further sheet of paper has been slipped under the low corner of the drawing board to add", "thickness",
               "A further sheet of paper under the low corner of the drawing board changes only the steadiness of the board; the slit, the mirror and the screen keep their values.",
               ("small grazing angles", "half a wavelength"), "The R sentence refers to the holder of the slit and to the fringe before the context introduces them."),
        _pair1("before the fringe is located", "the stack of shims under the holder", "stacked with a further shim, to add", "thickness", ("small grazing angles", "half a wavelength"),
               "The further shim had been in the stack under the holder on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further shim under the holder of the slit (the base states the thickness of the shims when today's session begins; the question counts every shim); "
          "the pair-0 D steadies a rocking drawing board with a sheet of paper; no C and no K (see NO_C, NO_K).")

# --- S466 --------------------------------------------------------------------------------------------------------------------------

S466_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the diameter of the beam on the grating", "length", "mm", (30.0, 38.0, 45.0),
        "The beam on the grating {relation} {value} {unit} across.",
        (P("k0", "is"), P("k1", "is measured to be")),
        "q > w", "lam*d/(m*q)", 5.0, nonnumeric_fill="a known width"),
    _ko("The problem states that the beam is wide enough to flood the whole uncovered strip; a beam narrower than the strip would contradict that statement, and the lit rulings "
        "would then be those that the beam covers, which the question does not describe."),
    (35.0, 42.0))

S466 = _spec(
    "S466", quantity_phrase="a further width", quantity_type="length", unit="mm", values=(9.0, 16.0, 22.0), heldout_values=(14.0, 18.0),
    relevant=rv.RelevantWiring("w", "add", "A further strip of the ruled area uncovered by sliding the mask back adds its width to the uncovered width, so w becomes w + q."),
    conditional=S466_K,
    scene_clause="The door of the room has a draught excluder along its foot that is too narrow to close the gap above the floor, and the draught stirs the papers on the bench.",
    scene_object_rationale="A door with a draught excluder along its foot holds no part of the grating or its beam; a further strip of foam stuck onto the excluder, to close the gap, "
                           "changes only the door and sends no light to the grating.",
    scene_refs=("draught excluder",), target_terms=("grating", "mask", "rulings", "lines", "order", "beam"),
    pairs=(
        _pair0("before the lines are examined", "the mask has been opened out to uncover a further part of the ruled area to add",
               "a further piece of foam has been stuck onto the draught excluder of the door to add", "width",
               "A further piece of foam stuck onto the draught excluder of the door changes only the gap under the door; the grating, the mask and the beam keep their values.",
               ("ideal", "wide enough to flood the whole uncovered strip"), "The R sentence refers to the mask and to the lines before the context introduces them."),
        _pair1("before the lines are examined", "the mask", "opened out to uncover a further part of the ruled area, to add", "width", ("ideal", "wide enough to flood the whole uncovered strip"),
               "The further strip had been uncovered on an earlier day, for one run, which is over; the width stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further strip of the ruled area uncovered by the mask (the base states the uncovered width when today's session begins and that the beam floods all of "
          "it; the question counts every part of the ruled area that the mask uncovers); the pair-0 D closes the gap under a door with a further strip of foam; no C; K is the diameter "
          "of the beam (wider than the uncovered strip, all of its rulings are lit; narrower, only the rulings that the beam covers are).")

# --- S467 --------------------------------------------------------------------------------------------------------------------------

S467_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the refractive index of the glass of the lens", "refractive_index", "1", (1.50, 1.60, 1.75),
        "The glass of the lens {relation} {value}.",
        (P("k0", "has a refractive index of"), P("k1", "is known to have a refractive index of")),
        "q > nf", "2*nf*t", 1.15, nonnumeric_fill="a known value"),
    _ko("The problem states that the glass has a higher refractive index than the coating and that both reflections change phase by half a wavelength; a glass of lower index would "
        "contradict that statement, and the reflection at the glass would then not change phase, which the problem excludes."),
    (1.47, 1.90))

S467 = _spec(
    "S467", quantity_phrase="a further thickness", quantity_type="length", unit="nm", values=(24.0, 32.0, 40.0), heldout_values=(27.0, 36.0),
    relevant=rv.RelevantWiring("t", "add", "A further layer of the same coating material evaporated onto the coating adds its thickness to the thickness of the coating, so t becomes t + q."),
    conditional=S467_K,
    scene_clause="A specimen for the electron microscope sits in the sputter coater on the next bench and its surface must be made to conduct by a film of gold.",
    scene_object_rationale="A specimen in the sputter coater on the next bench holds no part of the lens or its coating; a further layer of gold sputtered onto the specimen, to make it "
                           "conduct, changes only the specimen.",
    scene_refs=("specimen",), target_terms=("lens", "coating", "glass", "wavelength", "reflected", "coated"),
    pairs=(
        _pair0("before the reflected light is analysed", "a further layer of the same material has been evaporated onto the coating to add",
               "a further layer of gold has been sputtered onto the specimen to add", "thickness",
               "A further layer of gold sputtered onto the specimen changes only the specimen; the lens, its coating and the light keep their values.",
               ("higher refractive index than the coating", "normal incidence"), "The R sentence refers to the coating and to the reflected light before the context introduces them."),
        _pair1("before the reflected light is analysed", "the coating", "built up with a further layer of the same material, to add", "thickness",
               ("higher refractive index than the coating", "normal incidence"),
               "The further layer had been on the coating on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further layer of the same coating material (the base states the thickness of the coating when today's session begins; the question counts every "
          "layer); the pair-0 D sputters a further layer of gold onto an electron-microscope specimen; no C; K is the index of the glass (above the coating's, both reflections change "
          "phase and the longest minimum has half a wavelength in the extra path; below it, only one does and the longest minimum has a whole wavelength).")

# --- S468 --------------------------------------------------------------------------------------------------------------------------

S468 = _spec(
    "S468", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(1.4, 1.8, 2.5), heldout_values=(1.6, 2.2),
    relevant=rv.RelevantWiring("L", "add", "A further shim put into the spacer adds its thickness to the thickness of the spacer, so L becomes L + q."),
    scene_clause="A laboratory balance beside the bench rocks on one foot, and its bubble level shows that it is off level.",
    scene_object_rationale="A laboratory balance beside the bench holds no part of the etalon; a slip of card slid under its low foot, to bring it level, changes only the balance.",
    scene_refs=("balance",), target_terms=("etalon", "mirrors", "spacer", "peak", "transmission", "width"),
    pairs=(
        _pair0("before the peak is measured", "a further shim has been put into the spacer between the mirrors to add",
               "a further slip of card has been slid under the balance's low foot to add", "thickness",
               "A further slip of card under the low foot of the balance changes only the level of the balance; the mirrors, the spacer and the light keep their values.",
               ("absorb nothing", "normal incidence"), "The R sentence refers to the spacer and to the peak before the context introduces them."),
        _pair1("before the peak is measured", "the spacer", "built up with a further shim, to add", "thickness", ("absorb nothing", "normal incidence"),
               "The further shim had been in the spacer on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further shim in the spacer of the etalon (the base states the thickness of the spacer when today's session begins and that the gap between the mirrors "
          "is air; the question counts every shim in the spacer); the pair-0 D levels a laboratory balance with a slip of card; no C and no K (see NO_C, NO_K).")

# --- S469 --------------------------------------------------------------------------------------------------------------------------

S469_K = r2.ConditionalV2(
    rv.ConditionalSpec(
        "the coherence length of the laser as a multiple of the path difference of the beams", "ratio", "1", (180.0, 320.0, 750.0),
        "The coherence length of the laser {relation} {value} times the path difference between the two beams.",
        (P("k0", "is"), P("k1", "has been measured as")),
        "q > 100.0", "I1 + I2*exp(-alpha*t)", 0.01, nonnumeric_fill="many"),
    _ko("The problem states that the paths of the beams differ by so little compared with the coherence length that the beams are treated as fully coherent; a coherence length "
        "no longer than the path difference would contradict that statement, and the intensities would then add instead of the fields, which the question does not describe."),
    (250.0, 500.0))

S469 = _spec(
    "S469", quantity_phrase="a further thickness", quantity_type="length", unit="mm", values=(5.0, 7.0, 9.0), heldout_values=(5.5, 8.0),
    relevant=rv.RelevantWiring("t", "add", "A further slab of the same filter glass laid against the first adds its thickness to the thickness of glass in the second beam, so t becomes t + q."),
    conditional=S469_K,
    scene_clause="A cork board on the wall carries the printed instructions, and its drawing pins are too long for the thin board and poke through the back.",
    scene_object_rationale="A cork board on the wall holds no part of the beams; a further layer of cork tile glued onto it, so that the pins no longer poke through, changes only the board.",
    scene_refs=("cork board",), target_terms=("beam", "glass", "fringe", "screen", "intensity", "laser", "slab"),
    pairs=(
        _pair0("before the fringes are recorded", "a further slab of the same glass has been laid against the filter glass to add",
               "a further layer of cork tile has been glued onto the cork board to add", "thickness",
               "A further layer of cork tile glued onto the cork board changes only the board; the beams, the glass and the screen keep their values.",
               ("fully coherent", "plane parallel faces"), "The R sentence refers to the filter glass and to the fringes before the context introduces them."),
        _pair1("before the fringes are recorded", "the filter glass", "built up with a further slab of the same glass, to add", "thickness", ("fully coherent", "plane parallel faces"),
               "The further slab had been laid against the filter glass on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further slab of the same filter glass in the second beam (the base states the thickness of the slab when today's session begins; the question counts "
          "all of the glass that the second beam passes); the pair-0 D glues a further layer of cork tile onto a cork board; no C; K is the coherence length of the laser (far longer "
          "than the path difference the fields add; much shorter, the intensities add).")

# --- S470 --------------------------------------------------------------------------------------------------------------------------

S470_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the length of the other arm of the interferometer", "length", "cm", (14.0, 21.0, 32.0), "The length of the other arm of the interferometer {relation} {value} {unit}.",
        (P("c0", "is"), P("c1", "has been measured as")),
        "(2*q + 2*L*(1 + d0*(P/p0)*(T0/T)))/lam - (2*q + 2*L)/lam",
        ("with the cell filled, the optical path to the end mirror and back is 2 q in the other arm, where q is its length, and 2 L (1 + dn) in the cell arm",
         "with the cell evacuated, the optical paths are 2 q and 2 L; the fringes counted are the change of the difference of the two paths over the wavelength, in which 2 q is "
         "the same in both states and cancels"),
        "(2*q + 2*L*d0*(P/p0)*(T0/T))/lam", nonnumeric_fill="a fixed length"),
    "standard", "That the number of fringes counted in a Michelson interferometer depends only on the change of the optical path in one arm and not on the length of the other arm is standard "
                "in the treatment of the instrument but not a headline fact.", (18.0, 26.0))

S470 = _spec(
    "S470", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(11.0, 16.0, 22.0), heldout_values=(14.0, 18.0),
    relevant=rv.RelevantWiring("L", "add", "A further section of cell joined in line, with the same windows and gas, adds its length to the length of the cell, so L becomes L + q."),
    cancelling=S470_C,
    scene_clause="The run sheet is clipped to a telescopic stand beside the bench, and the stand is set too low for the observer to read the sheet.",
    scene_object_rationale="The stand that holds the run sheet holds no part of the interferometer; a further section drawn out of its post, to bring the sheet up "
                           "to the observer's eye, changes only the stand.",
    scene_refs=("telescopic stand",), target_terms=("cell", "gas", "interferometer", "fringes", "detector", "arm", "mirror"),
    pairs=(
        _pair0("before the gas is let in", "a further section of cell has been coupled in line to the cell to add",
               "a further section has been drawn out of the post of the telescopic stand to add", "length",
               "A further section drawn out of the post of the stand changes only the length of the stand; the cell, the gas and the light keep their values.",
               ("ideal-gas law", "plane and parallel"), "The R sentence refers to the cell and to the gas before the context introduces them."),
        _pair1("before the gas is let in", "the gas cell", "coupled to a further section of cell in line, to add", "length", ("ideal-gas law", "plane and parallel"),
               "The further section had been joined to the cell on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b07: R is a further section of cell joined in line (the base states the length of the cell when today's session begins and that the cell is evacuated before it "
          "fills; the question counts every section of cell in the arm); the pair-0 D draws a further section out of the post of a telescopic stand that holds the run sheet too low; C is the length of the other arm (the fringes "
          "counted are the change of the optical path, and the other arm is the same in both states); no K (see NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S461, S462, S463, S464, S465, S466, S467, S468, S469, S470)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {
    "S462": "reflection phase of a thin film: a bottom plate of lower index than the oil gives one half-wave change, so the edge of the wedge is dark; a bottom plate of higher index "
            "gives two, so the edge is bright and the first dark fringe is at half the distance",
    "S466": "within against beyond the width of the beam on the grating: a beam wider than the uncovered strip lights all of its rulings; a narrower one lights only the rulings that it "
            "covers, and the resolving power is set by the beam",
    "S467": "reflection phase of a thin film: a glass of higher index than the coating gives two half-wave changes, so the longest minimum has half a wavelength in the extra path; a glass "
            "of lower index gives one, so it has a whole wavelength",
    "S469": "coherent against incoherent sum: when the paths differ by far less than the coherence length the fields add and the brightest intensity is the square of the sum of the "
            "amplitudes; when they differ by far more, the intensities add",
}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S461": "The width follows from the wavelength, the slit width and the length of rail, all of which survive; the length of the slit and the power of the laser do not enter a relation "
            "and then cancel, they simply do not enter.",
    "S462": "The distance follows from the wavelength, the index of the oil, the thickness of the stack and its distance from the edge, all of which survive; no further quantity enters a "
            "relation and then cancels for a physical reason.",
    "S463": "The power follows from the rotatory power, the length and the entering power, all of which survive; the width of the beam does not enter a relation and then cancel, it simply "
            "does not enter for a uniform beam.",
    "S464": "The fringe width follows from the wavelength, the two distances, the index and the refracting angle, all of which survive; the width of the slit does not enter a relation and "
            "then cancel, it only sets the sharpness of the fringes.",
    "S465": "The height follows from the wavelength, the height of the slit and the distance to the screen, all of which survive; the length of the mirror does not enter a relation and "
            "then cancel, it only has to reach the foot of the screen.",
    "S466": "The difference follows from the wavelength, the ruling density, the width and the order, all of which survive; no further quantity enters a relation and then cancels for a "
            "physical reason.",
    "S467": "The wavelength follows from the index and the thickness of the coating, both of which survive; the index of the glass decides the regime and is a K quantity, and no further "
            "quantity enters a relation and then cancels.",
    "S468": "The width follows from the speed of light, the thickness of the spacer and the reflectance, all of which survive; the wavelength of the light does not enter the frequency "
            "width, but it is not a quantity of any relation of the problem, so that no cancellation is claimed for it.",
    "S469": "The intensity follows from the two intensities, the absorption coefficient and the thickness, all of which survive; the wavelength does not enter a relation and then cancel, "
            "it simply does not enter once the absorption coefficient is stated.",
}
NO_K: dict[str, str] = {
    "S461": "The width 2 lambda L over a holds at every length of rail that keeps the screen in the far field; the far-field condition L much greater than a squared over lambda is a "
            "condition on the stated quantities and not on an independent one, and the base states it.",
    "S463": "Malus's law holds at every angle that the solution turns the plane through; the sense of the turning would change only the sign of the angle, and the power depends on its cosine "
            "squared, so that no regime switch belongs to an independent quantity.",
    "S464": "The closed form holds at every distance for which the two deflected beams overlap on the screen; the overlap is a condition on the stated distances and the angle and not on an "
            "independent quantity, and the base states that the fringes are formed where the beams overlap.",
    "S465": "The first bright fringe is half a fringe spacing above the mirror at every height within the small-angle model; the half-wave change on reflection is stated in the base, so no "
            "independent quantity selects a regime.",
    "S468": "The Airy width holds at every reflectance between zero and one; the narrow-peak approximation with the finesse would be a different law at high reflectance, but the base states "
            "the full multiple-beam sum and no independent quantity selects between them.",
    "S470": "The count is proportional to the pressure ratio at every pressure in the ideal-gas model; the departure of a real gas from it would be a gradual effect and not a switch of law, "
            "and the base states the model.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S461": (("how wide is the central bright band", "central bright band", "band"), ("W", "w", "Wc")),
    "S462": (("first dark fringe beyond the edge", "first dark fringe", "fringe"), ("x", "x1", "xd")),
    "S463": (("what power passes the analyser", "passes the analyser", "power"), ("P", "Pa", "Pout")),
    "S464": (("distance between neighbouring bright fringes", "neighbouring bright fringes", "fringes"), ("beta", "β", "w")),
    "S465": (("lowest bright fringe", "height above the surface of the mirror", "fringe"), ("y1", "y", "h1")),
    "S466": (("smallest difference of wavelength", "difference of wavelength", "resolve"), ("dl", "Δλ", "dlam")),
    "S467": (("longest wavelength in vacuum", "longest wavelength", "minimum"), ("lam", "λ", "lmax")),
    "S468": (("full width, in frequency", "one transmission peak", "width"), ("dnu", "Δν", "dv")),
    "S469": (("intensity at the brightest point", "brightest point", "intensity"), ("Im", "Imax", "I")),
    "S470": (("how many fringes pass the detector", "fringes pass the detector", "fringes"), ("N", "nf", "Nf")),
}
