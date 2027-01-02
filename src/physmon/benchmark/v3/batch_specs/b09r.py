"""PROTOTYPE, untracked, not an accepted build: batch 9 under rule 20 (names tell the objects apart, ordinary object
nouns, nouns swapped between the two instances). Text only: physics, values, golds, units and attributes are b09's.

Names are those of `naturalness/rule20/assignment2.json` (seed 20270103). The physics is not restated here.

`NOUN_MODE` gives each structure's noun rule and its reason: "swap" (two nouns, exchanged in instance 1) or "shared" (one
noun for all three objects, two same-kind objects: the structure leaves the kind-contrast analysis). `ALLOWLIST` holds the
sentences that may carry an object noun without a name (marked: §x the instance's target noun)."""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import b09 as _base
from physmon.benchmark.v3.batch_specs import rule20_swap as _r20
from physmon.benchmark.v3.p5d_spec import SC

BATCH_ID = "batch_09r"
IDS = _base.IDS
V1_SPEC_MODULE, UNIT_CHANGES, FORMULAS = _base.V1_SPEC_MODULE, _base.UNIT_CHANGES, _base.FORMULAS
K_BOUNDARY, NEW_K, NO_C, NO_K, NO_A16, MOVER_VERBS = (_base.K_BOUNDARY, _base.NEW_K, _base.NO_C, _base.NO_K, _base.NO_A16,
                                                      _base.MOVER_VERBS)
SPECS: dict[str, SC] = {}
CK: dict[str, dict] = {}
EDITS: dict[str, list] = {}  # the replacements of each structure, as applied (read by the check script and the tier-E maker)
NAMES = {"S15": ("Willem", "Camila", "Fajar"), "S523": ("Marzia", "Lamine", "Renata"), "S362": ("Mwangi", "Jitka", "Evgeny"), "S387": ("Neha", "Severin", "Aubree"), "S359": ("Giacomo", "Trygve", "Prasert"), "S05": ("Saki", "Colleen", "Antonia"), "S385": ("Esther", "Regina", "Donna"), "S218": ("Gerd", "Mutya", "Ido"), "S220": ("Daisuke", "Ayodele", "Evangeline"), "S428": ("Radha", "Talia", "Modou")}
PAIRS = {"S15": ("circuit", "board"), "S523": ("rope", "chain"), "S362": ("ion", "ion"), "S387": ("station", "satellite"), "S359": ("partition", "barrier"), "S05": ("wheel", "roller"), "S385": ("plate", "slab"), "S218": ("capacitor", "capacitor"), "S220": ("capacitor", "capacitor"), "S428": ("frame", "rack")}
NOUN_MODE = {
    "S15": ("swap",
            "a circuit and a circuit board both carry a battery and two resistors"),
    "S523": ("swap",
            "a perfectly flexible rope and a fine chain of uniform density both carry a transverse wave under a hung load"),
    "S362": ("shared",
            "only a charged particle is held by the voltages of a trap: an atom or a molecule does not fit"),
    "S387": ("swap",
            "a station and a satellite can both be at rest in space with instruments fixed to them and a licensed cargo"),
    "S359": ("swap",
            "a partition and a barrier can both have a steel layer, a concrete layer and a stone footing"),
    "S05": ("swap",
            "a wheel and a solid roller both turn about a central axis under torques"),
    "S385": ("swap",
            "a plate and a slab of lead both convert photons and take further sheets behind them"),
    "S218": ("shared",
            "the text is about an air-filled parallel-plate capacitor: other words are synonyms or not this device"),
    "S220": ("shared",
            "the text is about a parallel-plate capacitor with a slab: other words are synonyms or vaguer"),
    "S428": ("swap",
            "a frame and a rack can both hold two vertical plates dipping into a liquid"),
}
ALLOWLIST = {"S15": ("A \u00a7x built by a laboratory across town",),
             "S362": ("An \u00a7x studied at a laboratory across town",)}


def _sc(sid: str, old: tuple, scene_tail: str, head_evidence: str, edits: list, where: str = " in the laboratory",
        verb: str = "are set up") -> None:
    SPECS[sid], entries, EDITS[sid] = _r20.rewrite(
        _base.SPECS[sid], _base.CK.get(sid, {}), old=old, names=NAMES[sid], pair=PAIRS[sid], edits=edits,
        same_first=IDS.index(sid) % 2 == 0, scene_tail=scene_tail, head_evidence=head_evidence, where=where, verb=verb)
    if entries:
        CK[sid] = entries


_sc("S15", ('gadget in the bedroom', 'gadget in the coop', 'apparatus in the den'), 'each with a battery of its own',
    'is set up on a laboratory bench',
    [('A small gadget is wired up in a bedroom: a battery',
      "§T's §x is set up on a laboratory bench: a battery"),
     ('with the battery of that circuit',
      'with the battery that feeds it'),
     ('A circuit built',
      'A §x built'),
     ('A circuits primer',
      'An electronics primer'),
     ('The other gadget and the apparatus',
      "§S's §x and §D's §y")])

_sc("S523", ('rope in the inlet', 'rope in the creek', 'chain in the canal'), 'each with a vibrator and a load of its own',
    'is stretched level',
    [('A long, uniform, perfectly flexible rope of linear density {mu} g/m is stretched level in an inlet from a vibrator',
      "§T's §x, long, uniform and perfectly flexible, with a linear density of {mu} g/m, is stretched level in the laboratory from a vibrator"),
     ('no energy is lost along the rope.',
      "no energy is lost along §T's §x."),
     ('The other rope and the chain',
      "§S's §x and §D's §y")])

_sc("S362", ('ion in the parliament', 'ion in the council', 'atom in the congregation'), 'each in a trap of its own',
    'is held alone in a trap',
    [('the root-mean-square displacement of the ion in the parliament',
      "the root-mean-square displacement of §T's §x"),
     ('A single ion of mass {M} atomic mass units is held in a parliament, confined',
      "§T's §x has a mass of {M} atomic mass units and is held alone in a trap in the laboratory, confined"),
     ('by a trap in which its potential energy',
      'by the trap, in which its potential energy'),
     ('the ion is prepared in the vibrational level',
      "§T's §x is prepared in the vibrational level"),
     ('The ion is prepared, and the spread',
      "§T's §x is prepared, and the spread"),
     ('the light from the ion',
      'the light from it'),
     ('An ion studied',
      'An §x studied'),
     ('the root-mean-square displacement of the ion',
      "the root-mean-square displacement of §T's §x"),
     ('the level in which the ion is prepared',
      "the level in which §T's §x is prepared"),
     ('The other ion and the atom',
      "§S's §x and §D's §y")])

_sc("S387", ('craft in the region', 'craft in the sector', 'vehicle in the zone'), 'neither of them in the path of the probe',
    'a target at rest in that frame',
    [('straight towards a target craft that is stationed in a region, at rest in that frame.',
      "straight towards §T's §x, a target at rest in that frame."),
     ('the whole mass of the target craft',
      'the whole mass of that target'),
     ('on the probe or the craft',
      "on the probe or §T's §x"),
     ('The probe hits the craft head-on',
      "The probe hits §T's §x head-on"),
     ('no part of the mass of the craft',
      "no part of the mass of §T's §x"),
     ('a licensed limit of a small craft',
      'a licensed limit of a small vessel'),
     ('The other craft and the vehicle',
      "§S's §x and §D's §y")],
    where=' in space')

_sc("S359", ('partition in the trench', 'partition in the metro', 'fence in the wilderness'), 'each with a steel layer of its own',
    'stands in the laboratory',
    [('passes perpendicularly through a partition that stands in a trench, through its steel layer',
      "passes perpendicularly through §T's §x, which stands in the laboratory, through its steel layer"),
     ('behind the partition',
      "behind §T's §x"),
     ('The other partition and the fence',
      "§S's §x and §D's §y")])

_sc("S05", ('wheel in the street', 'wheel in the alley', 'crank in the avenue'), 'each a solid disc on a shaft of its own',
    'is mounted on a bench',
    [('the angular acceleration of the wheel in the street',
      "the angular acceleration of §T's §x"),
     ('A wheel, a uniform solid disc of radius {r} m, is mounted in a street and turns',
      "§T's §x, a uniform solid disc of radius {r} m, is mounted on a bench and turns"),
     ('the angular acceleration of the wheel',
      "the angular acceleration of §T's §x"),
     ('stand apart from the wheel, so',
      "stand apart from §T's §x, so"),
     ('a packing crate for a small wheel',
      'a packing crate for a small disc'),
     ('The other wheel and the crank',
      "§S's §x and §D's §y")])

_sc("S385", ('converter in the crater', 'converter in the volcano', 'shutter in the glacier'), 'each of lead, in front of a beam of its own',
    'set up in the laboratory',
    [('strikes a converter of lead set up in a crater, perpendicular to its faces.',
      "strikes §T's §x of lead, set up in the laboratory, perpendicular to its faces."),
     ('The other converter and the shutter',
      "§S's §x and §D's §y")])

_sc("S218", ('capacitor in the cemetery', 'capacitor in the ruin', 'collector in the monument'), 'each with a battery of its own',
    'is housed in the laboratory',
    [('The plates of an air-filled parallel-plate capacitor, housed in a cemetery, start {d0} mm apart, where the capacitance is {C0} pF.',
      "§T's §x, an air-filled one with parallel plates, is housed in the laboratory; its plates start {d0} mm apart, where the capacitance is {C0} pF."),
     ('The capacitor stays connected',
      "§T's §x stays connected"),
     ('The other capacitor and the collector',
      "§S's §x and §D's §y")])

_sc("S220", ('component in the nation', 'component in the frontier', 'item in the fraternity'), 'each with a slab and a battery of its own',
    'is fixed in the laboratory',
    [('A component fixed in a nation is an air-filled parallel-plate capacitor of capacitance {C0} pF with plates {ell} cm long,',
      "§T's §x is fixed in the laboratory; it is air-filled, has a capacitance of {C0} pF and parallel plates {ell} cm long,"),
     ('into the capacitor of the component in the nation',
      "into §T's §x"),
     ('The capacitor stays connected',
      "§T's §x stays connected"),
     ('The other component and the item',
      "§S's §x and §D's §y")])

_sc("S428", ('fork in the pond', 'fork in the lake', 'comb in the stream'), 'each with a supply and a bath of its own',
    'is set up on a laboratory bench',
    [('A fork of two vertical rectangular metal plates of the same width, {d} mm apart and much closer together than their width, is set up in a pond,',
      "§T's §x holds two vertical rectangular metal plates of the same width, {d} mm apart and much closer together than their width, and is set up on a laboratory bench,"),
     ('The other fork and the comb',
      "§S's §x and §D's §y")])

POOL_COMPONENTS = _r20.pool_components(SPECS)

# Replacements for text that exists only in the tier-E files (history sentences; no spec string holds it).
TIER_E_EDITS = {'S387': [('instruments to the craft', 'instruments to the body'), ('instruments were fixed to the craft', 'instruments were fixed to the body')], 'S220': [('tested the component anew', 'tested the device anew')]}
