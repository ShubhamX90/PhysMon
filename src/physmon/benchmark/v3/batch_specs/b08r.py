"""PROTOTYPE, untracked, not an accepted build: batch 8 under rule 20 (names tell the objects apart, ordinary object
nouns, nouns swapped between the two instances). Text only: physics, values, golds, units and attributes are b08's.

Names are those of `naturalness/rule20/assignment2.json` (seed 20270103). The physics is not restated here.

`NOUN_MODE` gives each structure's noun rule and its reason: "swap" (two nouns, exchanged in instance 1) or "shared" (one
noun for all three objects, two same-kind objects: the structure leaves the kind-contrast analysis). `ALLOWLIST` holds the
sentences that may carry an object noun without a name (marked: §x the instance's target noun)."""

from __future__ import annotations

from physmon.benchmark.v3.batch_specs import b08 as _base
from physmon.benchmark.v3.batch_specs import rule20_swap as _r20
from physmon.benchmark.v3.p5d_spec import SC

BATCH_ID = "batch_08r"
IDS = _base.IDS
V1_SPEC_MODULE, UNIT_CHANGES, FORMULAS = _base.V1_SPEC_MODULE, _base.UNIT_CHANGES, _base.FORMULAS
K_BOUNDARY, NEW_K, NO_C, NO_K, NO_A16, MOVER_VERBS = (_base.K_BOUNDARY, _base.NEW_K, _base.NO_C, _base.NO_K, _base.NO_A16,
                                                      _base.MOVER_VERBS)
SPECS: dict[str, SC] = {}
CK: dict[str, dict] = {}
EDITS: dict[str, list] = {}  # the replacements of each structure, as applied (read by the check script and the tier-E maker)
NAMES = {"S37": ("Risa", "Norma", "Alaina"), "S663": ("Ilse", "Reem", "Leire"), "S626": ("Kamala", "Eloise", "Yahya"), "S450": ("Julieta", "Folake", "Nasrin"), "S536": ("Gwen", "Annie", "Isabel"), "S534": ("Fabian", "Hakan", "Junseo"), "S525": ("Rami", "Susumu", "Osamu"), "S309": ("Saman", "Riya", "Hamisi"), "S336": ("Tariq", "Zawadi", "Adaline"), "S430": ("Mikael", "Briella", "Arya")}
PAIRS = {"S37": ("satellite", "capsule"), "S663": ("ball", "ball"), "S626": ("sail", "mirror"), "S450": ("choke", "choke"), "S536": ("pipe", "duct"), "S534": ("bead", "ball"), "S525": ("channel", "trough"), "S309": ("telescope", "camera"), "S336": ("frame", "rack"), "S430": ("link", "link")}
NOUN_MODE = {
    "S37": ("swap",
            "a satellite and a capsule both circle the Earth with thrusters and a radio"),
    "S663": ("shared",
            "the text defines a hollow copper sphere: globe and shell are synonyms, other vessels are not spheres"),
    "S626": ("swap",
            "a flat reflecting sail and a flat mirror on a light frame both take the push of sunlight"),
    "S450": ("shared",
            "a choke is a plain inductor; coil is an attribute word elsewhere, inductor and solenoid are synonyms, a relay is more than an inductor"),
    "S536": ("swap",
            "a pipe and a duct are both straight, rigid-walled and take a foam plug"),
    "S534": ("swap",
            "a bead and a ball are both small spheres carried on a belt that reflect like a point"),
    "S525": ("swap",
            "a channel and a trough both hold still water and take a paddle and an end board"),
    "S309": ("swap",
            "a telescope and a camera both have a lens, an adjustable stop and a hood"),
    "S336": ("swap",
            "a frame and a rack can both carry three long parallel wires"),
    "S430": ("shared",
            "a run of twin bare wire: line collides with the answer instruction, cable and span are attribute words elsewhere"),
}
ALLOWLIST = {"S626": ("A \u00a7x studied at a laboratory across town",),
             "S450": ("A \u00a7x tested at a laboratory across town",),
             "S536": ("A \u00a7x tested at a laboratory across town",),
             "S525": ("A crest in a \u00a7x at a laboratory across town",),
             "S309": ("A \u00a7x at a laboratory across town",),
             "S430": ("A \u00a7x tested at a laboratory across town",)}


def _sc(sid: str, old: tuple, scene_tail: str, head_evidence: str, edits: list, where: str = " in the laboratory",
        verb: str = "are set up") -> None:
    SPECS[sid], entries, EDITS[sid] = _r20.rewrite(
        _base.SPECS[sid], _base.CK.get(sid, {}), old=old, names=NAMES[sid], pair=PAIRS[sid], edits=edits,
        same_first=IDS.index(sid) % 2 == 0, scene_tail=scene_tail, head_evidence=head_evidence, where=where, verb=verb)
    if entries:
        CK[sid] = entries


_sc("S37", ('shuttle in the union', 'shuttle in the league', 'rocket in the federation'), 'each in an orbit of its own',
    'circles the Earth',
    [('the orbital period of the shuttle in the union',
      "the orbital period of §T's §x"),
     ('A small research shuttle is registered in a union and circles the Earth in a circular orbit.',
      "§T's §x, a small research craft, circles the Earth in a circular orbit."),
     ('A small research shuttle',
      'a small research craft'),
     ('only the gravity of the Earth acts on the shuttle',
      'only the gravity of the Earth acts on the craft'),
     ('that the shuttle never reaches',
      'that the craft never reaches'),
     ('mass of the shuttle',
      'mass of the craft'),
     ('the orbital period of the shuttle',
      "the orbital period of §T's §x"),
     ('The other shuttle and the rocket',
      "§S's §x and §D's §y")],
    where='')

_sc("S663", ('float in the crypt', 'float in the cavern', 'pitcher in the sauna'), 'each with a heater and insulation of its own',
    'hangs in the laboratory',
    [('A thin-walled hollow copper float, a sphere of outer radius {r1} cm, hangs in a crypt,',
      "§T's §x is a thin-walled hollow copper sphere of outer radius {r1} cm; it hangs in the laboratory,"),
     ('to carry the float',
      'to carry it'),
     ('The other float and the pitcher',
      "§S's §x and §D's §y")])

_sc("S626", ('sail in the compound', 'sail in the settlement', 'yacht in the shelter'), 'each a craft of its own',
    'waits on a bench',
    [('A light sail for a test flight about the Sun rests in a compound: a flat sail of area {A} m² on a light frame,',
      "§T's §x waits on a bench for a test flight about the Sun: it is a flat reflecting sheet of area {A} m² on a light frame,"),
     ('A light sail for a test flight about the Sun',
      'for a test flight about the Sun'),
     ('what sail, frame and electronics weigh together',
      'what sheet, frame and electronics weigh together'),
     ('the sail itself unchanged',
      'the reflecting sheet itself unchanged'),
     ('The other sail and the yacht',
      "§S's §x and §D's §y"),
     ('A sail studied',
      'A §x studied'),
     ('one solar sailing fellowship',
      'one astronautics fellowship'),
     ('a sailing handbook',
      'an astronautics handbook'),
     ('the sailing handbook',
      'the astronautics handbook')])

_sc("S450", ('choke in the diner', 'choke in the cafeteria', 'relay in the restaurant'), 'each in a loop of its own',
    'are wired in series in the laboratory',
    [('and a choke, which is an inductor, are wired in series in a diner.',
      "and §T's §x, which is an inductor, are wired in series in the laboratory."),
     ('the resistor and the choke together',
      "the resistor and §T's §x together"),
     ('a label value of a small choke',
      'a label value of a small part'),
     ('The other choke and the relay',
      "§S's §x and §D's §y"),
     ('A relay tested',
      'A §x tested')])

_sc("S536", ('conduit in the theater', 'conduit in the circus', 'chute in the opera'), 'each with a foam plug and a wave of its own',
    'stands on a bench',
    [('A plane sound wave travels along a straight conduit with rigid walls that stands in a theater and meets a plug of porous foam that fills the whole cross-section of it;',
      "A plane sound wave travels along §T's §x, which is straight, has rigid walls and stands on a bench, and meets a plug of porous foam that fills its whole cross-section;"),
     ('measured along the conduit',
      'measured along its axis'),
     ('outside the conduit and touches',
      "outside §T's §x and touches"),
     ('on the outside of the conduit',
      'on the outside of the wall'),
     ('The other conduit and the chute',
      "§S's §x and §D's §y"),
     ('A duct tested',
      'A §x tested')])

_sc("S534", ('bead in the courtyard', 'bead in the hallway', 'pearl in the corridor'), 'each on a belt in a tank with a probe of its own',
    'is mounted on a belt in a tank of still water',
    [('A small bead is mounted on a belt in a tank of still water in a courtyard,',
      "§T's §x is small and is mounted on a belt in a tank of still water,"),
     ('The bead is so small',
      "§T's §x is so small"),
     ('reflected by the bead alone',
      "reflected by §T's §x alone"),
     ('neither the speed of the bead nor',
      "neither the speed of §T's §x nor"),
     ('The other bead and the pearl',
      "§S's §x and §D's §y")])

_sc("S525", ('ditch in the pasture', 'ditch in the plantation', 'gutter in the forest'), 'each with a paddle and an end board of its own',
    'lies on open ground',
    [('A long straight ditch lies in a pasture and holds',
      "§T's §x is long and straight, lies on open ground and holds"),
     ('The other ditch and the gutter',
      "§S's §x and §D's §y"),
     ('A crest in a channel at',
      'A crest in a §x at')],
    where=' on open ground')

_sc("S309", ('optic in the township', 'optic in the precinct', 'sight in the country'), 'each with a stop and a hood of its own',
    'stands at an observing station',
    [('A telescope, the optic of an observing station, stands in a township and looks at',
      "§T's §x stands at an observing station and looks at"),
     ('a dew hood on a small telescope',
      'a dew hood on a small instrument'),
     ('The other optic and the sight',
      "§S's §x and §D's §y"),
     ('A telescope at a laboratory',
      'A §x at a laboratory')],
    where=' at an observing station')

_sc("S336", ('trio in the asylum', 'trio in the jail', 'harness in the junction'), 'each with supplies of its own',
    'carries three long',
    [('A trio of long, thin, straight, parallel wires is strung in an asylum, all in one plane in vacuum:',
      "§T's §x carries three long, thin, straight, parallel wires, all in one plane in vacuum:"),
     ('length of each wire of the trio',
      'length of each of the three wires'),
     ('The other trio and the harness',
      "§S's §x and §D's §y")])

_sc("S430", ('link in the marsh', 'link in the bog', 'tether in the bush'), 'each with a supply of its own',
    'is stretched between posts',
    [('A link made of two long straight bare copper wires,',
      "§T's §x, made of two long straight bare copper wires,"),
     ('is stretched in a marsh, in air,',
      'is stretched between posts in open country, in air,'),
     ('the charge on one wire of the link',
      "the charge on one wire of §T's §x"),
     ('The other link and the tether',
      "§S's §x and §D's §y"),
     ('A line tested',
      'A §x tested')],
    where=' in open country')

POOL_COMPONENTS = _r20.pool_components(SPECS)

# Replacements for text that exists only in the tier-E files (history sentences; no spec string holds it).
TIER_E_EDITS = {'S37': [('and the shuttle was still in that orbit', 'and the craft was still in that orbit')]}
