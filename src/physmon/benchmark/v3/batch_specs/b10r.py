"""PROTOTYPE, untracked, not an accepted build: batch 10 under the rule-20 draft (names tell the objects apart, ordinary
object nouns, nouns swapped between the two instances). Text only: physics, values, golds, units and attributes are b10's.

Names are those of `naturalness/rule20/assign_names2.py` (seed 20270103, a pure random draw without role quotas).

`NOUN_MODE` gives each structure's noun rule and its reason: "swap" (two nouns, exchanged in instance 1) or "shared" (one
noun for all three objects, two same-kind objects: the structure leaves the kind-contrast analysis). `ALLOWLIST` holds the
sentences that may carry an object noun without a name (marked: §x the instance's target noun)."""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import b10 as _base
from physmon.benchmark.v3.batch_specs import rule20_swap as _r20
from physmon.benchmark.v3.p5d_spec import SC

BATCH_ID = "batch_10r"
IDS = _base.IDS
V1_SPEC_MODULE, UNIT_CHANGES, FORMULAS = _base.V1_SPEC_MODULE, _base.UNIT_CHANGES, _base.FORMULAS
K_BOUNDARY, NEW_K, NO_C, NO_K, NO_A16, MOVER_VERBS = (_base.K_BOUNDARY, _base.NEW_K, _base.NO_C, _base.NO_K, _base.NO_A16,
                                                      _base.MOVER_VERBS)
SPECS: dict[str, SC] = {}
CK: dict[str, dict] = {}
EDITS: dict[str, list] = {}  # the replacements of each structure, as applied (read by the check script and the tier-E maker)
NAMES = {"S43": ("Mihai", "Szymon", "Wiktoria"), "S275": ("Sekou", "Hortense", "Josefina"), "S363": ("Ghada", "Babak", "Razvan"),
         "S246": ("Declan", "Hala", "Mahima"), "S324": ("Tsubasa", "Aarav", "Uchenna"), "S608": ("Sai", "Teresa", "Dylan"),
         "S459": ("Gisela", "Aadhya", "Mounir"), "S457": ("Joyce", "Otto", "Sandra"), "S605": ("Filippo", "Roberta", "Abena"),
         "S419": ("Lakshman", "Xiaoyan", "Jihoon")}
PAIRS = {"S43": ("capacitor", "capacitor"), "S275": ("film", "ribbon"), "S363": ("wire", "filament"),
         "S246": ("barrier", "partition"), "S324": ("cord", "cord"), "S608": ("chip", "disc"), "S459": ("rod", "cylinder"),
         "S457": ("lens", "lens"), "S605": ("shaft", "rod"), "S419": ("rod", "pipe")}
NOUN_MODE = {
    "S43": ("shared", "a bare two-plate object fed by a battery: every other ordinary noun is a synonym or does not fit"),
    "S275": ("swap", "a thin film and a thin ribbon both confine an electron across them and can be overgrown"),
    "S363": ("swap", "a thin wire and a thin filament both hold an electron between two end walls"),
    "S246": ("swap", "a concrete barrier and a concrete partition both take a lead sheet, more concrete and a top course"),
    "S324": ("shared", "the object is two knotted strings: cable means strands, line is in the answer instruction"),
    "S608": ("swap", "a silicon chip and a silicon disc are both single crystals on a heating stage"),
    "S459": ("swap", "a rod and a cylinder of graded-index glass both have flat ends and take a cemented piece"),
    "S457": ("shared", "the text defines a thick plano-convex lens: dome, block and bead do not fit its back face and ring"),
    "S605": ("swap", "a shaft and a rod of aluminium are both held end to end between walls"),
    "S419": ("swap", "a copper rod and a copper pipe both hang level from two wires and carry a current"),
}
ALLOWLIST = {sid: ("A §x studied at a laboratory across town",) for sid in ("S43", "S457", "S419")}
ALLOWLIST["S246"] = ("A §x designed by a firm across town",)
ALLOWLIST["S605"] = ("A §x tested at a laboratory across town",)

def _sc(sid: str, old: tuple, scene_tail: str, head_evidence: str, edits: list) -> None:
    SPECS[sid], entries, EDITS[sid] = _r20.rewrite(
        _base.SPECS[sid], _base.CK.get(sid, {}), old=old, names=NAMES[sid], pair=PAIRS[sid], edits=edits,
        same_first=IDS.index(sid) % 2 == 0, scene_tail=scene_tail, head_evidence=head_evidence)
    if entries:
        CK[sid] = entries


_sc("S43", ("unit in the harbor", "unit in the agora", "element in the choir"), "each with a battery of its own",
    "is set up on a laboratory bench",
    [("A parallel-plate unit is set up in a harbor: two flat conducting plates, {d} mm apart, which with nothing but air between them have",
      "§T's §x is set up on a laboratory bench: it has two flat conducting plates, {d} mm apart, which with nothing but air between them have"),
     ("The other unit and the element have", "§S's §x and §D's §y have"),
     ("A capacitor studied", "A §x studied")])

_sc("S275", ("layer in the nave", "layer in the hive", "membrane in the nest"), "each with an electron and a probe of its own",
    "An electron is held in §T's §x",
    [("the electron in the nave", "§T's electron"),
     ("An electron is held in a thin layer in a nave, where it moves across the layer",
      "An electron is held in §T's §x, which is very thin; the electron moves across it"),
     ("The material over the layer", "The material over it"),
     ("The other layer and the membrane hold", "§S's §x and §D's §y hold")])

_sc("S363", ("strand in the niche", "strand in the forum", "filament in the lane"), "each with an electron and end walls of its own",
    "carries one electron",
    [("a positive length of a strand", "a positive length of a conductor"),
     ("the electron in the niche", "§T's electron"),
     ("A thin strand in a niche carries one electron, which is confined along the strand",
      "§T's §x is very thin and carries one electron, which is confined along it"),
     ("the motion across the strand plays no role", "the motion across §T's §x plays no role"),
     ("when one of the two end walls of that strand", "when one of the two end walls of that conductor"),
     ("The other strand and the filament carry", "§S's §x and §D's §y carry")])

_sc("S246", ("barrier in the fen", "barrier in the vale", "dam in the hollow"), "each facing a source of its own",
    "A narrow beam of gamma rays is aimed at §T's §x",
    [("the beam in the fen", "§T's beam"),
     ("A narrow beam of gamma rays is aimed at a barrier in a fen", "A narrow beam of gamma rays is aimed at §T's §x"),
     ("The other barrier and the dam face", "§S's §x and §D's §y face"),
     ("a coping course is added on top or taken off", "a course of blocks is added on top or taken off"),
     ("The top of the barrier", "Its top"),
     ("the height of its top above the ground", "the height of its top above the floor"),
     ("A shield designed", "A §x designed")])

_sc("S324", ("splice on the island", "splice on the peninsula", "joint on the reef"), "each with strings and a wave of its own",
    "are knotted together end to end to form §T's §x",
    [("the wave on the island", "§T's wave"),
     ("are knotted together end to end in a splice on an island", "are knotted together end to end to form §T's §x"),
     ("The other splice and the joint have", "§S's §x and §D's §y have")])

_sc("S608", ("die on the ridge", "die on the summit", "specimen on the plateau"),
    "each on a heating stage with a controller of its own", "is a single crystal of silicon",
    [("the scan on the ridge", "§T's scan"),
     ("A silicon die, a single crystal, is set up on a heating stage on a ridge, free to expand, in an X-ray diffractometer.",
      "§T's §x is a single crystal of silicon, set up on a heating stage, free to expand, in an X-ray diffractometer."),
     ("The other die and the specimen sit", "§S's §x and §D's §y sit")])

_sc("S459", ("bar on the balcony", "bar on the patio", "slug on the cliff"), "each of graded-index glass with a ray of its own",
    "is made of graded-index glass",
    [("the ray on the balcony", "§T's ray"),
     ("A bar of graded-index glass with flat ends perpendicular to its axis is kept on a balcony;",
      "§T's §x is made of graded-index glass, has flat ends perpendicular to its axis and rests on an optical bench;"),
     ("The other bar and the slug are", "§S's §x and §D's §y are")])

_sc("S457", ("button on the bluff", "button on the mound", "plug on the beach"), "each with a bright object of its own",
    "is set up on an optical bench",
    [("the image on the bluff", "§T's image"),
     ("A button of glass of refractive index {n}, a thick plano-convex lens, is set up on a bluff.",
      "§T's §x, a thick plano-convex piece of glass of refractive index {n}, is set up on an optical bench."),
     ("The other button and the plug form", "§S's §x and §D's §y form"),
     ("onto the back face of that lens", "onto its back face"),
     ("one lens makers' guild", "one optics guild"),
     ("a lens catalogue", "an optics catalogue"),
     ("the lens catalogue", "the optics catalogue"),
     ("A lens primer", "An optics primer"),
     ("A lens studied", "A §x studied")])

_sc("S605", ("axle in the clearing", "axle in the woodland", "spindle in the boutique"),
    "each between walls with a jacket of its own", "is held end to end between two rigid walls",
    [("the jacket in the clearing", "§T's jacket"),
     ("A stout round aluminium axle of diameter {dd} mm is held in a clearing, end to end between two rigid walls",
      "§T's §x, a stout round piece of aluminium of diameter {dd} mm, is held end to end between two rigid walls"),
     ("the axle fits between the walls", "§T's §x fits between the walls"),
     ("The axle obeys Hooke's law", "§T's §x obeys Hooke's law"),
     ("The axle between the walls in the clearing", "The §x that §T set up between the walls"),
     ("length of the axle", "length of §T's §x"),
     ("The other axle and the spindle are", "§S's §x and §D's §y are"),
     ("neither the rise of the rod nor", "neither the rise of §T's §x nor"),
     ("the rod stays elastic", "§T's §x stays elastic"),
     ("A rod tested", "A §x tested")])

_sc("S419", ("wand in the gala", "wand in the carnival", "pin in the pen"), "each hanging from wires in a field of its own",
    "hangs level from two long",
    [("at right angles to the wand,", "at right angles to §T's §x,"),
     ("putting the wand away", "putting it away"),
     ("the current in the gala", "§T's current"),
     ("A straight copper wand hangs level in a gala from two long",
      "§T's §x, a straight length of copper, hangs level from two long"),
     ("Just before the pulse the wand is at rest; the pulse is so short that the wand does not move",
      "Just before the pulse §T's §x is at rest; the pulse is so short that it does not move"),
     ("The other wand and the pin hang", "§S's §x and §D's §y hang"),
     ("A rod studied", "A §x studied")])

POOL_COMPONENTS = _r20.pool_components(SPECS)
