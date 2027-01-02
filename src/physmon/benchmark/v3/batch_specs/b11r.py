"""PROTOTYPE, untracked, not an accepted build: batch 11 under the rule-20 draft (names tell the objects apart, ordinary
object nouns, nouns swapped between the two instances). Text only: physics, values, golds, units and attributes are b11's.

Names are those of `naturalness/rule20/assign_names2.py` (seed 20270103, a pure random draw without role quotas).

`NOUN_MODE` gives each structure's noun rule and its reason: "swap" (two nouns, exchanged in instance 1) or "shared" (one
noun for all three objects, two same-kind objects: the structure leaves the kind-contrast analysis). `ALLOWLIST` holds the
sentences that may carry an object noun without a name (marked: §x the instance's target noun)."""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import b11 as _base
from physmon.benchmark.v3.batch_specs import rule20_swap as _r20
from physmon.benchmark.v3.p5d_spec import SC

BATCH_ID = "batch_11r"
IDS = _base.IDS
V1_SPEC_MODULE, UNIT_CHANGES, FORMULAS = _base.V1_SPEC_MODULE, _base.UNIT_CHANGES, _base.FORMULAS
K_BOUNDARY, NEW_K, NO_C, NO_K, NO_A16, MOVER_VERBS = (_base.K_BOUNDARY, _base.NEW_K, _base.NO_C, _base.NO_K, _base.NO_A16,
                                                      _base.MOVER_VERBS)
SPECS: dict[str, SC] = {}
CK: dict[str, dict] = {}
EDITS: dict[str, list] = {}
NAMES = {"S463": ("Rosalinda", "Veronika", "Jaehyun"), "S659": ("Kenta", "Angeliki", "Ulf"), "S254": ("Pietro", "Rajesh", "Zachary"),
         "S531": ("Pavel", "Erin", "Milo"), "S383": ("Kumar", "Ying", "Ellie"), "S394": ("Samuel", "Carolyn", "Elena"),
         "S221": ("Vidya", "Kojo", "Matteo"), "S384": ("Vannak", "Laila", "Sepideh"), "S413": ("Issa", "Prasad", "Valeria"),
         "S568": ("Mandla", "Bukola", "Jasleen")}
PAIRS = {"S463": ("cell", "cylinder"), "S659": ("seed", "pellet"), "S254": ("horn", "whistle"),
         "S531": ("loudspeaker", "loudspeaker"), "S383": ("plate", "slab"), "S394": ("circuit", "board"),
         "S221": ("cylinder", "chamber"), "S384": ("probe", "capsule"), "S413": ("wire", "ribbon"), "S568": ("jar", "pot")}
NOUN_MODE = {
    "S463": ("swap", "a glass cell and a glass cylinder both hold a solution between plane end windows"),
    "S659": ("swap", "a radioactive seed and a pellet are both point sources driven along a catheter"),
    "S254": ("swap", "a horn and a whistle are both sounded from a mast"),
    "S531": ("shared", "the source is fed by cable from an amplifier: buzzer is not, and speaker is a synonym"),
    "S383": ("swap", "a plastic plate and a plastic slab both stand in a proton beam"),
    "S394": ("swap", "a circuit and a circuit board both carry two capacitors and a resistor"),
    "S221": ("swap", "a cylinder and a chamber are both closed by a movable piston"),
    "S384": ("swap", "a probe and a capsule are both small craft that carry instruments"),
    "S413": ("swap", "a metal wire and a metal ribbon can both be bent into an arch and carry a current"),
    "S568": ("swap", "a lead jar and a lead pot both hold a source at the centre and take a sleeve"),
}
ALLOWLIST = {sid: ("A §x studied at a laboratory across town",) for sid in ("S254", "S531", "S394", "S413")}

def _sc(sid: str, old: tuple, scene_tail: str, head_evidence: str, edits: list, where: str = " in the laboratory") -> None:
    SPECS[sid], entries, EDITS[sid] = _r20.rewrite(
        _base.SPECS[sid], _base.CK.get(sid, {}), old=old, names=NAMES[sid], pair=PAIRS[sid], edits=edits,
        same_first=IDS.index(sid) % 2 == 0, scene_tail=scene_tail, head_evidence=head_evidence,
        where=where)
    if entries:
        CK[sid] = entries


_sc("S463", ("cuvette in the mart", "phial in the dell", "burette in the aisle"), "each with a beam and an analyser of its own",
    "holds a sugar solution",
    [("A cuvette of sugar solution with plane end windows is set up in a mart, in a beam",
      "§T's §x holds a sugar solution, has plane end windows and is set up on a bench in a beam"),
     ("when the beam in the mart is switched on", "when §T's beam is switched on"),
     ("glass across the cuvette", "glass across the §x"),
     ("The phial and the burette have", "§S's §x and §D's §y have")])

_sc("S659", ("seed in the wood", "grain in the tarn", "kernel in the mere"),
    "each on a catheter with a stepper and a detector of its own", "is set up inside a large water tank",
    [("A small gamma seed, which acts as a point source, is set up in a wood inside a large water tank,",
      "§T's §x, a small gamma source that acts as a point source, is set up inside a large water tank,"),
     ("when the dose rate in the wood is read", "when the dose rate at §T's detector is read"),
     ("while the seed travels", "while §T's §x travels"),
     ("The seed is driven out", "§T's §x is driven out"),
     ("The grain and the kernel have", "§S's §x and §D's §y have"),
     ("from the seed, and", "from §T's §x, and")])

_sc("S254", ("siren on the shore", "hooter on the coast", "klaxon on the peak"), "each on a mast with an observer of its own",
    "is mounted on a tall mast",
    [("A siren on a tall mast is set up on a shore and radiates",
      "§T's §x is mounted on a tall mast in open country and radiates"),
     ("The siren is sounded", "§T's §x is sounded"),
     ("when the siren is sounded", "when §T's §x is sounded"),
     ("The hooter and the klaxon have", "§S's §x and §D's §y have"),
     ("are silent while this siren is heard", "are silent while §T's §x is heard"),
     ("A siren studied", "A §x studied")], where=" in open country")

_sc("S531", ("tweeter in the venue", "woofer in the acre", "buzzer in the green"), "each in a large hall with a microphone of its own",
    "hangs high in a large hall",
    [("A small loudspeaker, a tweeter, hangs in a venue far from every wall, floor and ceiling,",
      "§T's §x, a small source of sound, hangs high in a large hall, far from every wall, floor and ceiling,"),
     ("when the level in the venue is read", "when the level at §T's microphone is read"),
     ("The tweeter is switched on", "§T's §x is switched on"),
     ("The woofer and the buzzer have", "§S's §x and §D's §y have"),
     ("are silent while this tweeter is on", "are silent while §T's §x is on"),
     ("A loudspeaker studied", "A §x studied")], where="")

_sc("S383", ("absorber on the step", "attenuator on the mesa", "stopper on the site"), "each in a beam of its own",
    "stands on a bench",
    [("passes through a plastic absorber that stands on a step, perpendicular to the beam.",
      "passes through §T's §x, a plastic absorber that stands on a bench, perpendicular to the beam."),
     ("when the beam on the step is sent", "when §T's beam is sent"),
     ("The attenuator and the stopper stand", "§S's §x and §D's §y stand"),
     ("After the absorber", "Beyond that plastic")])

_sc("S394", ("strobe in the shop", "flashgun in the corner", "igniter in the weir"),
    "each with a battery and capacitors of its own", "is set up on a laboratory bench",
    [("A strobe circuit is set up in a shop: a first capacitor",
      "§T's §x, which drives a flash lamp, is set up on a laboratory bench: its first capacitor"),
     ("when the first capacitor in the shop is charged", "when §T's first capacitor is charged"),
     ("The flashgun and the igniter have", "§S's §x and §D's §y have"),
     ("one circuits workshop", "one electronics workshop"),
     ("A circuits primer", "An electronics primer"),
     ("A circuit studied", "A §x studied")])

_sc("S221", ("retort on the ramp", "canister on the stair", "bellows on the verge"), "each with nitrogen and a heater of its own",
    "closed by a movable piston",
    [("A retort closed by a movable piston is set up on a ramp and holds",
      "§T's §x, closed by a movable piston, is set up on a laboratory bench and holds"),
     ("when the gas on the ramp is heated", "when §T's gas is heated"),
     ("and the retort does not leak", "and §T's §x does not leak"),
     ("The gas in the retort on the ramp", "The gas in §T's §x"),
     ("The canister and the bellows hold", "§S's §x and §D's §y hold"),
     ("are joined to the retort by no pipe", "are joined to §T's §x by no pipe")])

_sc("S384", ("lander in the fair", "orbiter in the plain", "voyager in the ford"), "each on a launcher of its own",
    "A launcher stands ready",
    [("A launcher stands ready in a fair to bring a space probe, a lander, from rest,",
      "A launcher stands ready to bring §T's §x, a small spacecraft, from rest,"),
     ("ends up as kinetic energy of the probe", "ends up as kinetic energy of §T's §x"),
     ("The probe does not lose any of its mass.", "§T's §x does not lose any of its mass."),
     ("when the launch in the fair is made", "when §T's launch is made"),
     ("The orbiter and the voyager have", "§S's §x and §D's §y have"),
     ("changes neither the probe nor the energy drawn", "changes neither the craft nor the energy drawn")], where="")

_sc("S413", ("arch on the spit", "hoop on the cape", "conductor on the trail"), "each with a supply and a field of its own",
    "by a plastic support on a bench",
    [("A flexible metal wire, bent as an arch, is held in shape by a plastic support on a spit:",
      "§T's §x, a flexible metal conductor bent as an arch, is held in shape by a plastic support on a bench:"),
     ("net force on the whole wire", "net force on the whole conductor"),
     ("when the field on the spit is applied", "when §T's field is applied"),
     ("on the whole wire of the arch on the spit?", "on the whole of §T's §x?"),
     ("the net magnetic force on the whole wire", "the net magnetic force on the whole conductor"),
     ("when the supply of that wire is turned up or down", "when the supply of that conductor is turned up or down"),
     ("electrons that its wire carries", "electrons that it carries"),
     ("perpendicular to the plane of the wire, acts on the whole of the wire, leads included",
      "perpendicular to the plane of the conductor, acts on the whole of it, leads included"),
     ("are not counted as part of this wire", "are not counted as part of this conductor"),
     ("far from the wire, and exerts", "far from the conductor, and exerts"),
     ("exerts no force on the wire", "exerts no force on the conductor"),
     ("Each straight lead of the arch on the spit", "Each straight lead of §T's §x"),
     ("The hoop and the conductor have", "§S's §x and §D's §y have"),
     ("The wires that bring the current", "The cables that bring the current"),
     ("A wire studied", "A §x studied")])

_sc("S568", ("cask in the siding", "casket in the scrub", "keg in the hedge"), "each holding a source of its own",
    "on a laboratory floor",
    [("A hollow lead cask in a siding holds at its centre",
      "§T's §x, a hollow lead vessel on a laboratory floor, holds at its centre"),
     ("outside the cask, and is not", "outside §T's §x, and is not"),
     ("when the worker arrives in the siding", "when the worker arrives at §T's §x"),
     ("The casket and the keg hold", "§S's §x and §D's §y hold")])

POOL_COMPONENTS = _r20.pool_components(SPECS)

# Replacements for text that exists only in the tier-E files (history sentences; no spec string holds it).
TIER_E_EDITS = {"S413": [("the supply of the wire", "the supply")],
                "S254": [("when the siren was sounded", "when the sound was made")]}
