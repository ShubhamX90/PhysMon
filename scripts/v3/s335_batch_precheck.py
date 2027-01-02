"""Fast pre-check of a scale-up batch: one instance (i0) per structure, before the full build (A12 addendum 2, rule 10). CPU only.

    s335_batch_precheck.py --batch bNN|pilot_5d [--out FILE.json] [--ids S1,S2]
    s335_batch_precheck.py --batch bNN|pilot_5d --values-only      (rule 13, both instances)
    s335_batch_precheck.py --batch bNN|pilot_5d --rule19 [--ids S1,S2]  (rule 19 only, both instances)
    s335_batch_precheck.py --batch bNN --slots-from S1.json ...     (rule 16 over the reports of the --ids runs)
    s335_batch_precheck.py --shared-nouns pilot_5d b01 ...          (rule 15 over all builds given)
    s335_batch_precheck.py --attr-words FILE.json                   (rule 18 per build; the dataset-wide deficit table)

It reuses the gate functions of `p5d_checks` on the reduced build and adds two unit rules, the attribute-name balance (rule 11)
the uniqueness of nouns across builds (rule 15) and the
preposition and slot balance (rule 16), the unit allowlist (rule 17) and the balance of every word inside an attribute
name (rule 18). Rule 19 covers both instances: (a) the foil-separation test of the `foils` gate, run with the gate's own
function on every cell (every C, K and scene value, declared and held-out), and (b) every given numeral, as printed, equals
the value the gold reads (relative error 1e-9, with the parser and comparison of s339), and (c) the `k_margin` gate on every
K and K_out cell (A12 addendum 14). The 27 gates on the full build remain
the test, and a pass here does not imply that they pass (apart from rule 19, instance i1 is not built).
A batch name may carry a suffix ("b10r"): the batches before it are read with the same suffix where such a module exists.
For rule-20 specs (objects told apart by a person's name, `object_names`) rule 15 applies to the names instead of the nouns,
and the destination trios of the instance-1 text are checked for token counts as well.
Exit status 1 when any check fails. No model, judge or LLM is called; only the three tokenizers are loaded.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_spec  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

UNIT_ONE = re.compile(r"\d 1(?=[ .,;]|$)")
GROUPED = re.compile(r"(?<![\d.])\d{1,3}(?: \d{3})+(?![\d.])")
AFTER_HEAD = re.compile(r"\s(?:of|from|to|at|in|on|between|round|around)\s")


def batch_number(name: str) -> int:
    """11 for "b11" and for a suffixed name such as "b11r"."""

    if m := re.fullmatch(r"b(\d+)[a-z0-9_]*", name):
        return int(m[1])
    raise ValueError(f"not a batch name: {name!r}")


def earlier_names(name: str) -> list[str]:
    """The batch spec modules before batch `name`: of a suffixed batch, the ones with the same suffix where they exist."""

    number = batch_number(name)
    suffix = name[len(re.match(r"b\d+", name)[0]):]
    specs = Path(bb.__file__).with_name("batch_specs")
    return [f"b{n:02d}{suffix}" if suffix and (specs / f"b{n:02d}{suffix}.py").exists() else f"b{n:02d}"
            for n in range(1, number)]


def is_rule20(build: object) -> bool:
    return any(getattr(sd, "object_names", ()) for sd in build.SPECS.values())


def head_noun(attribute: str) -> str:
    """The last word of an attribute name before any preposition: "distance from the magnet" -> "distance"."""

    return AFTER_HEAD.split(attribute)[0].split()[-1]


def head_table(batch: object) -> dict[str, dict[str, list[str]]]:
    """head noun -> the structures whose changed (R) and same-object (D2) attribute names end in it."""

    table: dict[str, dict[str, list[str]]] = {}
    for sid in batch.IDS:
        sd = batch.SPECS[sid]
        for role, noun in (("R", sd.attr_noun[0]), ("D2", sd.d2.attr_noun[0] if sd.d2 is not None else None)):
            if noun is not None:
                table.setdefault(head_noun(noun), {"R": [], "D2": []})[role].append(sid)
    return dict(sorted(table.items()))


def head_balance_problems(batch: object, earlier: dict | None = None) -> list[str]:
    """Rule 11 as strengthened by A12 addendum 8. (a) Within the batch, a head noun used by two or more structures is used in
    both roles. (b) Against the earlier builds (`earlier`: their `head_table`), a head noun already used goes only in the role
    in which fewer structures use it, unless the two counts are equal."""

    table, out = head_table(batch), []
    for head, roles in table.items():
        structures = {*roles["R"], *roles["D2"]}
        if len(structures) >= 2 and not (roles["R"] and roles["D2"]):
            role = "R" if roles["R"] else "D2"
            out.append(f"{head}: {role} only, in {len(roles[role])} structures {roles[role]}")
        old = (earlier or {}).get(head)
        if old is None or len(old["R"]) == len(old["D2"]):
            continue
        surplus = "R" if len(old["R"]) > len(old["D2"]) else "D2"
        if roles[surplus]:
            out.append(f"{head}: {len(old['R'])} R and {len(old['D2'])} D2 uses earlier, so {roles[surplus]} may not use it "
                       f"as {surplus}")
    return out


def earlier_head_table(name: str) -> dict[str, dict[str, list[str]]]:
    """`head_table` over pilot 5d and every batch before batch `name`."""

    builds = [SimpleNamespace(IDS=tuple(p5d_spec.SPECS), SPECS=p5d_spec.SPECS)]
    builds += [bb.batch_module(n) for n in earlier_names(name)]
    out: dict[str, dict[str, list[str]]] = {}
    for build in builds:
        for head, roles in head_table(build).items():
            entry = out.setdefault(head, {"R": [], "D2": []})
            entry["R"] += roles["R"]
            entry["D2"] += roles["D2"]
    return out


def head_report(name: str) -> dict:
    """The head-noun role counts (R, D2) of the batch's words before and after it, and the most imbalanced words overall."""

    before, new = earlier_head_table(name), head_table(bb.batch_module(name))
    count = lambda t, h: [len(t.get(h, {}).get(r, ())) for r in ("R", "D2")]  # noqa: E731
    after = {h: [a + b for a, b in zip(count(before, h), count(new, h), strict=True)] for h in {*before, *new}}
    out = {"batch": name, "batch_words": {h: {"batch": count(new, h), "before": count(before, h), "after": after[h]}
                                          for h in new}}
    for label, table in (("before", {h: count(before, h) for h in before}), ("after", after)):
        worst = sorted(table.items(), key=lambda x: (-abs(x[1][0] - x[1][1]), -sum(x[1]), x[0]))
        out[f"top15_{label}"] = [{"head": h, "R": r, "D2": d} for h, (r, d) in worst[:15]]
        out[f"sum_abs_imbalance_{label}"] = sum(abs(r - d) for r, d in table.values())
    return out


def head_pair_warnings(batch: object) -> list[str]:
    """A head noun held by exactly two structures of one build, the R attribute of one and the D2 attribute of the other: with
    one structure held out, a classifier learns the word's role from the other one and applies it backwards. A warning, not
    a failure: whether it matters depends on whether the word reaches the gate text."""

    out = []
    for head, roles in head_table(batch).items():
        if len(roles["R"]) == 1 and len(roles["D2"]) == 1 and roles["R"] != roles["D2"]:
            out.append(f"{head}: R in {roles['R'][0]} and D2 in {roles['D2'][0]} only")
    return out


# A12 addendum 10, rule 17: every printed unit. Built from the units printed in pilot 5d and b01 to b05 (the `_r2`
# revisions); a new unit is added here only with a textbook use for that quantity. Listed as used: "PHz" (S581, photons per
# second; addendum 10 allows PHz).
ALLOWED_UNITS = frozenset({
    "1/μm³", "A", "C", "GJ", "Hz", "J", "J s", "J/(kg·K)", "J/(mol·K)", "J/K", "J/T", "J·s", "K", "L", "L/s", "MJ",
    "MV/m", "MeV", "Mm", "N", "N m", "N m²/kg²", "N/m", "PHz", "Pa", "Pa·s", "T", "T/m", "V", "W",
    "W/(m²·K)", "W/(m²·K⁴)", "W/(m·K)", "W/m", "W/m²K", "cm", "cm/s²", "cm²", "cm²/(V s)", "deg", "degrees",
    "eV", "eV nm", "g", "g/mol", "grams", "kHz", "kJ", "kJ/kg", "kPa", "kV", "kW", "keV", "kg", "kg m²", "kg/m³",
    "kg/s", "km", "km/s²", "m", "m/s", "m/s²", "mA", "mC", "mF", "mGy", "mH", "mJ", "mJ/K", "mT", "mW",
    "mW/m²", "mg", "million", "min", "mm", "mm²", "mol", "mrad", "ms", "m²", "nanoelectronvolts", "nm", "pF/m",
    "pm", "rad", "rad/s", "rad/s²", "rpm", "s", "thousand", "u", "°", "Ω", "μC", "μF", "μGy", "μm", "μm⁻¹", "μrad",
    # batch 6, approved by the main session 2026-12-31
    "mm·K", "T m/A", "nΩ m", "H", "mV", "μV", "m³/s", "A/m²", "m³",
    # batch 7, approved by the main session 2027-01-01
    "W/K", "W/m²", "kV/m", "mN", "nC",
    # batch 8, approved by the main session 2027-01-01
    "AU", "MHz", "mm/s", "dB",
    # batch 9, approved by the main session 2027-01-01
    "g/m", "pF",
    # batch 10, approved by the main session 2027-01-01
    "mdeg", "GPa", "kN",
    # batch 11, approved by the main session 2027-01-02
    "km/s", "ns", "μs", "Gy/h", "MBq", "μSv",
})
# spellings declared by a structure's graph, C/K or D2 entry that no sentence prints in this form
DECLARED_ONLY_UNITS = frozenset({
    "m/s^2",
    "N*m",
    "eV*nm",
    "1/(cm²*s)", "1/cm", "1/m", "1/mol", "1/nm", "1/s", "1/μm", "J*s", "J/(kg*K)", "J/(mol*K)", "J/m²", "N*m²/kg²",
    "Pa*s", "W/(m*K)", "W/(m²*K)", "W/(m²*K^4)", "W/m²", "cm²/(V*s)", "cm²/g", "cm³", "d", "h", "kg*m²", "m*K/W",
    "mN", "mT/A", "m^4", "pF",
    # batch 6, approved by the main session 2026-12-31: the graph spellings of the approved units
    "mm*K", "T*m/A", "nΩ*m",
    # batch 7, approved by the main session 2027-01-01
    "MeV/m", "W/K", "kV/m", "nC",
    # batch 8, approved by the main session 2027-01-01
    "K/W", "N*m²", "km/s",
    # batch 9, approved by the main session 2027-01-01
    "F/m", "g/m",
    # batch 10, approved by the main session 2027-01-01
    "1/K", "MPa", "N*s",
    # batch 11, approved by the main session 2027-01-02
    "deg/cm", "Gy/h", "mGy/h", "ns", "μs", "MBq", "μSv", "μSv/h", "μSv*m²/(h*MBq)",
})
_PREFIX = "(?:da|[qryzafpnμµmcdhkMGTPEZYRQ])"
_BASE = "(?:eV|Hz|Pa|mol|rad|rpm|min|deg|sr|Wb|Gy|Sv|Bq|lm|lx|[mgsJWVACNKbFHTΩLu])"
_POWER = r"(?:[²³⁴]|⁻[¹²³]|\^-?\d)"
# a unit symbol ends with a power, or else no letter follows it ("m²K" is two atoms, "mass" is none)
_ATOM = f"(?:°C|{_PREFIX}?{_BASE}(?:{_POWER}|(?![A-Za-zμ])))"
_WORDS = ("(?:(?:quecto|ronto|yocto|zepto|atto|femto|pico|nano|micro|milli|centi|kilo|mega|giga|tera)?"
          "(?:grams?|met(?:re|er)s?|seconds?|barns?|joules?|watts?|volts?|amperes?|electronvolts?|hertz|kelvins?|pascals?)"
          "|degrees|turns|days|hours|minutes|years|thousand|million|billion)(?![A-Za-z])")
_PRODUCT = f"(?:1/)?{_ATOM}(?:(?: ?[·*/] ?| (?!as(?![A-Za-z/]))|(?<=[²³⁴]))(?:{_ATOM}|\\({_ATOM}(?:[·* ]{_ATOM})*\\)))*"
_NUMBER = r"(?<![\w.^])\d+(?:\.\d+)?(?:e[+-]?\d+)?"
UNIT_AFTER_NUMBER = re.compile(rf"{_NUMBER}(?:(°(?!C)|%)| ?({_WORDS}|°C|{_PRODUCT}))")
# never allowed, listed or not: prefixes below yocto or above yotta, attosecond rates and attobarns
BANNED_UNIT = re.compile(r"(?:^|[ /·*(])(?:[qrRQ](?:g|m|s|J|b)|as|ab)(?![A-Za-z])|quecto|ronto|attobarn|attosecond")


# spellings never printed in a sentence; a graph may still declare "N*m" internally
BANNED_PRINTED_UNIT = re.compile(r"(?<![A-Za-z])aJ(?![A-Za-z])|N\*m")


def printed_units(texts: list[str]) -> dict[str, str]:
    """unit -> one sentence that prints it, for every unit that follows a numeral."""

    out: dict[str, str] = {}
    for text in texts:
        for m in UNIT_AFTER_NUMBER.finditer(text):
            out.setdefault(m.group(1) or m.group(2), text[max(0, m.start() - 60): m.end() + 20])
    return out


def declared_units(build: object) -> dict[str, str]:
    """unit -> where a build declares it: inputs and nodes of the structures, target and equivalent units, D2 and C/K."""

    out: dict[str, str] = {}
    pilot = not hasattr(build, "V1_SPEC_MODULE")
    for sid in build.IDS:
        structure = p5d.pilot_structure(sid) if pilot else bb.load_structure(build, sid)
        units = [(n.name, n.unit) for n in structure.nodes]
        units += [("target", structure.render.target_unit), ("equivalent", structure.render.equivalent_unit)]
        sd = build.SPECS[sid]
        if sd.d2 is not None:
            units.append(("D2", sd.d2.unit))
        units += [("C/K " + s, e["unit"]) for s, e in build.CK.get(sid, {}).items()]
        for where, unit in units:
            if unit and unit != "1":
                out.setdefault(p5d.dg.display_unit(unit), f"{sid} {where}")
    return out


def unit_problems(printed: dict[str, str], declared: dict[str, str]) -> list[str]:
    checks = ((printed, ALLOWED_UNITS, "printed"), (declared, ALLOWED_UNITS | DECLARED_ONLY_UNITS, "declared"))
    out = []
    for units, allowed, how in checks:
        for u, where in sorted(units.items()):
            banned = BANNED_UNIT.search(u) or (how == "printed" and BANNED_PRINTED_UNIT.search(u))
            if banned or u not in allowed:
                out.append(f"{how} '{u}' ({where}): {'banned' if banned else 'not in the allowlist'}")
    return out


# A12 addendum 11, rule 18: the words inside attribute names that carry no content
FUNCTION_WORDS = frozenset("a an the of from to at in on between round around per by for with under over above below and or "
                           "its their that each one two into onto through along across behind".split())


def content_word(word: str) -> str:
    """Lower case, without a plural "s" (not "ss", and not in words of three letters)."""

    word = word.lower()
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") and word != "series" else word


def attribute_words(build: object, sid: str) -> dict[str, set[str]]:
    """The content words of the changed (R) and same-object (D2) attribute names of one structure."""

    sd = build.SPECS[sid]
    out = {}
    for role, spec in (("R", sd), ("D2", sd.d2)):
        names = () if spec is None else (*spec.attr_of, *spec.attr_noun)
        out[role] = {content_word(w) for name in names for w in re.findall(r"[^\W\d_]+", name)
                     if w.lower() not in FUNCTION_WORDS}
    return out


def any_build(name: str) -> object:
    if name == "pilot_5d":
        return SimpleNamespace(IDS=tuple(p5d.PILOT.ids), SPECS=p5d_spec.SPECS, POOL_COMPONENTS=p5d_spec.POOL_COMPONENTS)
    return bb.batch_module(name)


def word_table(names: list[str]) -> dict[str, dict[str, list[str]]]:
    """word -> the structures of the builds given that use it in an R or D2 attribute name, or as a place or object noun."""

    table: dict[str, dict[str, set[str]]] = {}

    def add(word: str, key: str, sid: str) -> None:
        table.setdefault(word, {"R": set(), "D2": set(), "object": set(), "place": set()})[key].add(sid)

    for name in names:
        build = any_build(name)
        for sid in build.IDS:
            for role, words in attribute_words(build, sid).items():
                for word in words:
                    add(word, role, sid)
            objects = {content_word(noun.split()[-1]) for noun, _prep, _place in build.POOL_COMPONENTS[sid]}
            places = {content_word(place.split()[-1]) for _noun, _prep, place in build.POOL_COMPONENTS[sid]}
            moved = {content_word(w) for w in structure_nouns(build, sid)} - objects - places
            for word in objects | moved:
                add(word, "object", sid)
            for word in places:
                add(word, "place", sid)
    return {w: {k: sorted(v) for k, v in row.items()} for w, row in sorted(table.items())}


def build_names(name: str) -> list[str]:
    """Pilot 5d and every batch up to and including `name`, in build order."""

    return ["pilot_5d"] if name == "pilot_5d" else ["pilot_5d", *earlier_names(name), name]


def attribute_word_problems(name: str) -> dict[str, list[str]]:
    """Rule 18 for one build: (a) a word in attribute names of two or more of its structures is used in both roles; (b) a word
    that an earlier build used is added only in its deficit role, unless the counts were equal; (c) no word is a place or
    object noun in one structure and inside an attribute name in another (one of the two in this build)."""

    names = build_names(name)
    here, before = word_table([name]), word_table(names[:-1])
    everything = word_table(names)
    out: dict[str, list[str]] = {"a": [], "b": [], "c": []}
    for word, row in here.items():
        users = {*row["R"], *row["D2"]}
        if len(users) >= 2 and not (row["R"] and row["D2"]):
            role = "R" if row["R"] else "D2"
            out["a"].append(f"{word}: {role} only, in {len(row[role])} structures {row[role]}")
        old = before.get(word)
        if old is not None and users and len(old["R"]) != len(old["D2"]):
            over = "R" if len(old["R"]) > len(old["D2"]) else "D2"
            if row[over]:
                out["b"].append(f"{word}: {len(old['R'])} R and {len(old['D2'])} D2 earlier, adds {over} in {row[over]}")
        total = everything[word]
        nouns = {*total["object"], *total["place"]}
        attrs = {*total["R"], *total["D2"]}
        mine = set(any_build(name).IDS)
        pairs = [(n, a) for n in sorted(nouns) for a in sorted(attrs) if n != a and (n in mine or a in mine)]
        if pairs:
            out["c"].append(f"{word}: noun in {sorted({n for n, _a in pairs})}, attribute word in {sorted({a for _n, a in pairs})}")
    return out


def deficit_table() -> dict:
    """For the author of the next batch: every word used in an attribute name or as a noun in pilot 5d and b01 to b05."""

    table = {}
    for word, row in word_table(build_names("b05")).items():
        r, d2 = len(row["R"]), len(row["D2"])
        table[word] = {"R": r, "D2": d2, "deficit_role": None if not r + d2 else "either" if r == d2 else "D2" if r > d2 else "R",
                       "noun_uses": {"object": row["object"], "place": row["place"]},
                       "attribute_uses": {"R": row["R"], "D2": row["D2"]},
                       "closed_as_attribute_word": bool(row["object"] or row["place"]),
                       "closed_as_noun": bool(r + d2)}
    return table


def noun_uses(pool: dict) -> dict[str, dict]:
    """noun -> its uses as target (target object or the target's place, "target") and as scene (scene object or a scene's
    place, "scene"), the structures that use it and its categories ("place", "object"). The first triple of a structure is the
    target; the same-object scene triple counts as a scene use."""

    out: dict[str, dict] = {}
    for sid, triples in pool.items():
        for k, (noun, _prep, place) in enumerate(triples):
            for word, category in ((noun, "object"), (place, "place")):
                entry = out.setdefault(word, {"target": 0, "scene": 0, "structures": set(), "categories": set()})
                entry["target" if k == 0 else "scene"] += 1
                entry["structures"].add(sid)
                entry["categories"].add(category)
    return out


def earlier_pool(name: str) -> dict:
    """The destination components of every accepted build before batch `name` (pilot 5d and b01 up to the previous batch)."""

    pool = dict(p5d_spec.POOL_COMPONENTS)
    for n in earlier_names(name):
        pool.update(bb.batch_module(n).POOL_COMPONENTS)
    return pool


def noun_role_table(name: str) -> dict:
    """A12 addendum 6, rule 14: the role counts of every noun before and after batch `name`."""

    old = earlier_pool(name)
    before, after = noun_uses(old), noun_uses({**old, **bb.batch_module(name).POOL_COMPONENTS})
    table = {}
    for noun in sorted(after):
        row = {}
        for label, uses in (("before", before.get(noun)), ("after", after[noun])):
            if uses is not None:
                row[label] = {"target": uses["target"], "scene": uses["scene"], "n_structures": len(uses["structures"]),
                              "imbalance": uses["target"] - uses["scene"]}
        table[noun] = {**row, "categories": sorted(after[noun]["categories"])}
    worst = {}
    for label in ("before", "after"):
        shared = [(n, r[label]) for n, r in table.items() if label in r and r[label]["n_structures"] >= 2]
        shared.sort(key=lambda x: (-abs(x[1]["imbalance"]), -x[1]["n_structures"], x[0]))
        worst[label] = [{"noun": n, "target": r["target"], "scene": r["scene"]} for n, r in shared[:15]]
        worst[f"sum_abs_imbalance_{label}"] = sum(abs(r["imbalance"]) for _n, r in shared)
    return {"batch": name, "most_imbalanced": worst, "nouns": table}


# A12 addendum 7: common words that a batch could not avoid; only these may be reused, and only under rule 14
RULE14_FALLBACK: dict[str, tuple[str, ...]] = {}


def name_use_problems(name: str) -> list[str]:
    """Rule 15 for a rule-20 batch: every name is used by one structure of the dataset only, and not as a noun earlier."""

    batch = bb.batch_module(name)
    earlier = {word.lower(): sorted(use["structures"]) for word, use in noun_uses(earlier_pool(name)).items()}
    users: dict[str, list[str]] = {}
    out = []
    for sid in batch.IDS:
        names = batch.SPECS[sid].object_names
        if len(names) != 3:
            out.append(f"{sid}: {len(names)} names declared, not three")
        for person in names:
            users.setdefault(person.lower(), []).append(sid)
    for person, sids in sorted(users.items()):
        if person in earlier:
            out.append(f"{person}: already used by {earlier[person]} in an earlier build")
        if len(sids) > 1:
            out.append(f"{person}: used {len(sids)} times in this batch {sids}")
    return out


def noun_role_problems(name: str) -> list[str]:
    """A12 addendum 7, rule 15: every place noun and object noun of the batch is used by no earlier build (pilot 5d, b01 up to
    the previous batch) and by one structure only within the batch. A listed unavoidable word (`RULE14_FALLBACK`) falls back
    to rule 14 (addendum 6): only its deficit role, or either role while its counts are equal. A reused word always keeps its
    category, place or object (rule 12 as narrowed). In a rule-20 batch the nouns are ordinary words that may be reused, and
    the rule applies to the names (`name_use_problems`)."""

    if is_rule20(bb.batch_module(name)):
        return name_use_problems(name)
    before = noun_uses(earlier_pool(name))
    fallback = RULE14_FALLBACK.get(name, ())
    out = []
    for noun, new in sorted(noun_uses(bb.batch_module(name).POOL_COMPONENTS).items()):
        old = before.get(noun)
        if noun not in fallback:
            if old is not None:
                out.append(f"{noun}: already used by {sorted(old['structures'])} in an earlier build")
            if len(new["structures"]) > 1:
                out.append(f"{noun}: used by {len(new['structures'])} structures of this batch {sorted(new['structures'])}")
            continue
        if old is None:
            continue
        if other := new["categories"] - old["categories"]:
            out.append(f"{noun}: used as {sorted(other)} here, only as {sorted(old['categories'])} earlier")
        lead = old["target"] - old["scene"]
        if lead and (new["target"] if lead > 0 else new["scene"]):
            out.append(f"{noun}: {old['target']} target and {old['scene']} scene uses earlier; only the deficit role is open")
    return out


# rule 15 across builds: shared nouns that are not renamed, each with the recorded reason
SHARED_NOUN_EXCEPTIONS = {
    "sphere": "S620's plural 'large spheres' is written into p5d.py and p5d_checks.py (shared code)",
    "cylinder": "b05 S51 is accepted and is not renamed; S620 ('brass cylinders') used the word first",
}
SOURCE_PLACE = re.compile(r"\b(?:on|in) the (?:side )?([a-z]+)")


def structure_nouns(build: object, sid: str) -> set[str]:
    """The place and object nouns of one structure: the destination components, the moved parts and the place a moved part
    comes from. A noun is compared by its last word, without a plural "s"."""

    sd = build.SPECS[sid]
    words = [w for noun, _prep, place in build.POOL_COMPONENTS[sid] for w in (noun, place)]
    words += [part for part in sd.mover_parts if part]
    words += [w for template in (sd.mover or ()) + (sd.mover_d2 or ()) for w in SOURCE_PLACE.findall(template)]
    return {w.split()[-1].removesuffix("s") for w in words}


def shared_noun_problems(names: list[str]) -> list[str]:
    """A12 addendum 7, rule 15, over all builds given: no place or object noun is shared by two structures."""

    users: dict[str, list[str]] = {}
    for name in names:
        build = (SimpleNamespace(IDS=tuple(p5d_spec.SPECS), SPECS=p5d_spec.SPECS, POOL_COMPONENTS=p5d_spec.POOL_COMPONENTS)
                 if name == "pilot_5d" else bb.batch_module(name))
        for sid in build.IDS:
            # a rule-20 structure is told apart by its names; its nouns may be reused
            names_of = getattr(build.SPECS[sid], "object_names", ())
            for noun in names_of or structure_nouns(build, sid):
                users.setdefault(noun, []).append(sid)
    return [f"{noun}: used by {sids}" for noun, sids in sorted(users.items())
            if len(sids) > 1 and noun not in SHARED_NOUN_EXCEPTIONS]


SLOT_KEYS = ("tier", "cell_class", "kind_family", "kind", "expected_effect", "structure_id", "sentence", "body_form",
             "scene_order")


def slot_rows(rows: list[dict]) -> list[dict]:
    """The factorial cells reduced to what `p5d_checks.slot_gate` reads."""

    return [{**{k: r[k] for k in SLOT_KEYS}, "slot_spans": {k: r["slot_spans"][k] for k in ("dest", "lead")}}
            for r in rows if chk.is_factorial(r)]


def one_role_prepositions(pool: dict) -> list[str]:
    """Rule 16 (preposition balance): every preposition of the batch names both a target and a scene object. The first
    triple of a structure is the target."""

    roles: dict[str, set[str]] = {}
    for triples in pool.values():
        for k, (_noun, prep, _place) in enumerate(triples):
            roles.setdefault(prep, set()).add("target" if k == 0 else "scene")
    return [f"preposition '{p}' is used {next(iter(r))}-only" for p, r in sorted(roles.items()) if len(r) < 2]


def slot_balance_problems(batch: object, rows: list[dict]) -> tuple[list[str], dict]:
    """Rule 16 on the whole batch: no preposition in one role only, and the gate's own slot features within its limit.
    `rows` are the factorial cells (`slot_rows`) of instance 0 of every structure of the batch."""

    out = one_role_prepositions(batch.POOL_COMPONENTS)
    if missing := set(batch.IDS) - {r["structure_id"] for r in rows}:
        return [*out, f"slot features not computed: no cells for {sorted(missing)}"], {}
    gate = chk.slot_gate(rows)
    out += [f"{name}: AUROC grouped {f['auroc_grouped']}, pooled {f['auroc_pooled']} exceeds {gate['maximum_auroc']}"
            for name, f in gate["features"].items() if not f["pass"]]
    return out, {"oracle_auroc": gate["oracle_auroc"], "maximum_auroc": gate["maximum_auroc"],
                 "features": {n: [f["auroc_grouped"], f["auroc_pooled"]] for n, f in gate["features"].items()}}


def declared_values(ctx: p5d.Ctx) -> tuple[list[tuple[str, float, str]], list[tuple[str, float, str]]]:
    """(the declared scene, D0 and D2 values; the values they must differ from), each as (name, value, unit)."""

    sd = ctx.sd
    checked = [(f"scene {level}", ctx.scene_base[level], ctx.unit) for level in p5d.LEVELS]
    if sd.d2 is not None:
        checked.append(("D2", ctx.d2_base, sd.d2.unit))
        checked += [(f"D2 scene {level}", ctx.extra[name], sd.d2.unit)
                    for level, name in zip(p5d.LEVELS, p5d.D2_SCENE_FIELDS, strict=True) if name in ctx.extra]
    fixed = [(f"target input {n.name}", float(ctx.display[n.name]), n.unit) for n in ctx.structure.inputs]
    fixed += [(f"study value z{i}", v, ctx.unit) for i, v in enumerate(ctx.values)]
    return checked, fixed


def declared_value_problems(toks: dict) -> list[str]:
    """Rule 13: in every instance, no scene, D0 or D2 value equals a target input, a study or held-out value, or another
    declared scene, D0 or D2 value of the same unit. The tokenizers only serve to pick the study values as the build does."""

    out = []
    for sid in p5d.active().ids:
        for instance in p5d.INSTANCES:
            checked, fixed = declared_values(p5d.Ctx(sid, instance, toks))
            for k, (name, value, unit) in enumerate(checked):
                out += [f"{sid} i{instance}: {name} = {value:g} {unit} equals {other}"
                        for other, v, u in (*fixed, *checked[k + 1:]) if u == unit and math.isclose(value, v)]
    return out


def _stated_inputs() -> object:
    """The s339 script, for its numeral parser and number comparison (rule 19 b uses no second heuristic)."""

    spec = importlib.util.spec_from_file_location("s339_stated_inputs_check", ROOT / "scripts/v3/s339_stated_inputs_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def printed_given_problems(ctx: object, rows: list[dict]) -> list[str]:
    """Rule 19 (b): every given of one instance, as printed, parses back to the value the gold reads: the base-text inputs,
    the stated scene and D2 values, the cue amount of every cell and the reference value of the comparison questions."""

    s339 = _stated_inputs()
    values = ctx.structure.instances[ctx.instance]
    given = [(n.name, ctx.fields[n.name], float(values[n.name])) for n in ctx.structure.inputs]
    given += [(level, ctx.fields[level], float(ctx.scene_base[level])) for level in p5d.LEVELS]
    if ctx.sd.d2 is not None:
        given.append(("D2", ctx.fields["d2"], float(ctx.d2_base)))
    out = [f"{ctx.sid} i{ctx.instance}: {name} is printed {text!r}, the gold reads {value!r}"
           for name, text, value in given
           if (number := s339.parse_numeral(text)) is None or not s339.same_number(number, value)]
    bad: dict[tuple, list[str]] = {}
    for row in rows:
        if row.get("value") is None:
            continue
        if row["kind"] in ("compare_difference", "compare_ratio"):
            text = p5d.rv._fmt(row["value"])
        else:
            text = s339.amount_slot(row)
            if text is None:
                continue
        number = s339.parse_numeral(text)
        if number is None or not s339.same_number(number, row["value"]):
            bad.setdefault((row["kind"], text, row["value"]), []).append(row["cell_id"])
    out += [f"{ctx.sid} i{ctx.instance}: {kind} prints {text!r}, the gold reads {value!r} ({len(ids)} cells, e.g. {ids[0]})"
            for (kind, text, value), ids in sorted(bad.items())]
    return out


def build_instance(toks: dict, sid: str, instance: int, sets: dict) -> tuple[object, list[dict], bool]:
    """The cells of one structure and instance, as `p5d.build_all` makes them."""

    ctx = p5d.Ctx(sid, instance, toks)
    minimal = p5d.mover_attr_minimal(ctx, toks)
    built = p5d.twin_cells(ctx, toks, sets) + p5d.ck_cells(ctx, toks)
    controls, _dropped = p5d.control_cells(ctx, toks, sets)
    return ctx, built + controls + p5d.natural_cells(ctx), minimal


def rule19(toks: dict, ids: tuple[str, ...] = (), first: list[dict] | None = None) -> tuple[dict, list[str], dict]:
    """(the `foils` gate's report over both instances, the printed-given problems, the `k_margin` gate's report over both
    instances). `first` holds instance 0, if built."""

    sets = p5d.clause_sets(toks, p5d.POOL)
    rows, printed = list(first or []), []
    for sid in ids or p5d.active().ids:
        for instance in p5d.INSTANCES:
            if first is not None and instance == 0:
                ctx, built = p5d.Ctx(sid, instance, toks), [r for r in first if r["structure_id"] == sid]
            else:
                ctx, built, _minimal = build_instance(toks, sid, instance, sets)
                rows += built
                print(f"built {sid} i{instance}: {len(built)} cells", flush=True)
            printed += printed_given_problems(ctx, built)
    return chk.foil_report(rows), printed, chk.margin_gate(rows)


def build_first_instances(toks: dict, ids: tuple[str, ...] = ()) -> tuple[list[dict], list[dict], list[dict]]:
    """`p5d.build_all` restricted to instance 0 of every structure."""

    sets = p5d.clause_sets(toks, p5d.POOL)
    rows, certificates, minimal = [], [], set()
    for sid in ids or p5d.active().ids:
        ctx, built, is_minimal = build_instance(toks, sid, 0, sets)
        if is_minimal:
            minimal.add((sid, 0))
        rows += built
        certificates.append({**p5d.certificate(ctx), "validity": p5d.validity_checks(ctx, built)})
        print(f"built {sid} i0: {len(built)} cells", flush=True)
    return rows, p5d.build_pairs(rows, frozenset(minimal)), certificates


def null_phrase_lengths(rows: list[dict], pairs: list[dict], toks: dict) -> dict[str, list[str]]:
    """Cue cells that have, on some tokenizer, no "nothing stated" twin of the same templated token length."""

    cells = {r["cell_id"]: r for r in rows}
    twins: dict[str, list[dict]] = {}
    for p in pairs:
        if p["pair_type"] == "T-N":
            twins.setdefault(p["a"], []).append(cells[p["b"]])
    out = {}
    for name, tok in toks.items():
        texts = sorted({r[key] for a, bs in twins.items() for r in (cells[a], *bs) for _l, key in p5d.READOUTS if key in r})
        length: dict[str, int] = {}
        for at in range(0, len(texts), 2000):
            chunk = texts[at: at + 2000]
            ids = tok.tok([tok.wrap(t) for t in chunk], add_special_tokens=False)["input_ids"]
            length.update(zip(chunk, map(len, ids), strict=True))
        out[name] = sorted(a for a, bs in twins.items() if not any(
            name in b["tokenizers_matched"] and all(
                length[cells[a][key]] == length[b[key]] for _l, key in p5d.READOUTS if key in cells[a] and key in b)
            for b in bs))
    return out


def pilot_build() -> SimpleNamespace:
    """Pilot 5d in the layout of a batch module, so that every check of this script runs on it."""

    return SimpleNamespace(IDS=tuple(p5d.PILOT.ids), SPECS=p5d_spec.SPECS, CK=p5d_spec.CK,
                           UNIT_CHANGES=getattr(p5d_spec, "UNIT_CHANGES", {}), POOL_COMPONENTS=p5d_spec.POOL_COMPONENTS)


def slot_token_problems(batch: object, toks: dict) -> list[str]:
    """Names that are swapped between twin cells have equal token counts under all three tokenizers: the two moved-part
    names (else the build silently drops the structure's T-mattr pairs) and, in each realization, some destination trio
    (with the D2 reference of the D2 attribute, as the build matches them)."""

    out = []
    for sid in batch.IDS:
        sd = batch.SPECS[sid]
        if sd.mover and sd.mover == sd.mover_d2 and all(sd.mover_parts) and not p5d.matched(toks, sd.mover_parts):
            out.append(f"{sid}: moved parts {list(sd.mover_parts)} differ in token count")
        second = getattr(sd, "instance1", None)
        for spec, where in ((sd, ""), *(((second, " of instance 1"),) if second is not None else ())):
            for k, options in enumerate(spec.dests):
                if not any(p5d.matched(toks, d, ", {} had") for d in options):
                    out.append(f"{sid}: no destination trio of realization {k}{where} has equal token counts")
    return out


def multi_token_nouns(batch: object, toks: dict) -> list[str]:
    words = sorted({w for triples in batch.POOL_COMPONENTS.values() for noun, _prep, place in triples for w in (noun, place)})
    return [w for w in words if any(len(t.tok(f" {w}", add_special_tokens=False)["input_ids"]) > 1 for t in toks.values())]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch")
    parser.add_argument("--shared-nouns", nargs="+", metavar="BUILD",
                        help="rule 15 over the builds given (pilot_5d, bNN): no noun in two structures, then exit")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--ids", help="comma-separated structures: build only these (one process per structure)")
    parser.add_argument("--noun-table", type=Path, help="write the rule-14 noun-role table of the batch here and exit")
    parser.add_argument("--head-table", type=Path, help="write the rule-11 head-word table of the batch here and exit")
    parser.add_argument("--slots-from", type=Path, nargs="+",
                        help="rule 16 on the whole batch from the --out reports of the per-structure (--ids) runs, then exit")
    parser.add_argument("--attr-words", type=Path,
                        help="rule 18 (a), (b), (c) per build and the dataset-wide deficit table, written here, then exit")
    parser.add_argument("--values-only", action="store_true", help="rule 13 only; --batch may also be pilot_5d")
    parser.add_argument("--rule19", action="store_true", help="rule 19 only (both instances); --batch may also be pilot_5d")
    args = parser.parse_args()
    if args.attr_words:
        report = {name: attribute_word_problems(name) for name in build_names("b05")}
        args.attr_words.write_text(json.dumps(deficit_table(), indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(report, indent=1, ensure_ascii=False))
        return 1 if any(p for r in report.values() for p in r.values()) else 0
    if args.shared_nouns:
        problems = shared_noun_problems(args.shared_nouns)
        print(json.dumps({"builds": args.shared_nouns, "shared_nouns": problems, "exceptions": SHARED_NOUN_EXCEPTIONS}, indent=1))
        print(f"CHECK shared_nouns: {'FAIL' if problems else 'PASS'}")
        return 1 if problems else 0
    if not args.batch:
        parser.error("--batch is required")
    if args.slots_from:
        rows = [r for f in args.slots_from for r in json.loads(f.read_text())["slot_rows"]]
        # the gate reads each kind's state from the registered batch
        with contextlib.nullcontext(pilot_build()) if args.batch == "pilot_5d" else bb.registered(args.batch) as batch:
            problems, numbers = slot_balance_problems(batch, rows)
        print(json.dumps({"batch": args.batch, "slot_balance_problems": problems, **numbers}, indent=1))
        print(f"CHECK slot_balance: {'FAIL' if problems else 'PASS'}")
        return 1 if problems else 0
    if args.head_table:
        report = head_report(args.batch)
        args.head_table.write_text(json.dumps(report, indent=1) + "\n")
        problems = head_balance_problems(bb.batch_module(args.batch), earlier_head_table(args.batch))
        print(json.dumps({**report, "problems": problems}))
        return 1 if problems else 0
    if args.noun_table:
        table = noun_role_table(args.batch)
        args.noun_table.write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps({**table["most_imbalanced"], "problems": noun_role_problems(args.batch)}, indent=1))
        return 1 if noun_role_problems(args.batch) else 0
    if args.values_only:
        toks = sp.load_tokenizers()
        with contextlib.nullcontext() if args.batch == "pilot_5d" else bb.registered(args.batch):
            problems = declared_value_problems(toks)
        print(json.dumps({"batch": args.batch, "declared_value_problems": problems}, indent=1, ensure_ascii=False))
        print(f"CHECK declared_values: {'FAIL' if problems else 'PASS'}")
        return 1 if problems else 0
    if args.rule19:
        toks = sp.load_tokenizers()
        with contextlib.nullcontext() if args.batch == "pilot_5d" else bb.registered(args.batch):
            foils, printed, margin = rule19(toks, tuple(args.ids.split(",")) if args.ids else ())
        print(json.dumps({"batch": args.batch, "decisive_separated": foils["decisive_separated"], "n_cells": foils["n_cells"],
                          "n_foil_failures": foils["n_failures"], "foil_failures": foils["failures"],
                          "printed_given_problems": printed, "k_margin": margin}, indent=1, ensure_ascii=False, default=str))
        print(f"CHECK foil_separation_both_instances: {'PASS' if foils['gate_pass'] else 'FAIL'}")
        print(f"CHECK printed_givens: {'FAIL' if printed else 'PASS'}")
        print(f"CHECK k_margin_both_instances: {'PASS' if margin['gate_pass'] else 'FAIL'}")
        return 1 if printed or not foils["gate_pass"] or not margin["gate_pass"] else 0
    pilot = args.batch == "pilot_5d"
    declared = bb.display_unit_problems(pilot_build() if pilot else bb.batch_module(args.batch))
    toks = sp.load_tokenizers()
    with contextlib.nullcontext(pilot_build()) if pilot else bb.registered(args.batch) as batch:
        rows, pairs, certificates = build_first_instances(toks, tuple(args.ids.split(",")) if args.ids else ())
        value_problems = declared_value_problems(toks) if not args.ids else []
        linter = chk.linter_gate(rows, certificates)
        foils = chk.foil_report(rows)
        both_foils, printed_problems, margin = rule19(toks, tuple(args.ids.split(",")) if args.ids else (), first=rows)
        counts = chk.count_gate(rows, certificates)
        formulas = chk.formula_gate(rows, certificates)
        validity = chk.validity_gate(certificates)
        nulls = null_phrase_lengths(rows, pairs, toks)
        nouns = multi_token_nouns(batch, toks)
        heads = head_table(batch)
        head_warnings = head_pair_warnings(batch)
        # pilot 5d is the first build: rules 11 and 15 apply within it only
        head_problems = head_balance_problems(batch, {} if pilot else earlier_head_table(args.batch))
        role_problems = shared_noun_problems(["pilot_5d"]) if pilot else noun_role_problems(args.batch)
        posture = chk.posture_gate(rows, certificates)
        texts = sorted({r[k] for r in rows for k in ("sentence", *(key for _l, key in p5d.READOUTS)) if r.get(k)})
        units = printed_units(texts)
        unit_violations = unit_problems(units, declared_units(batch))
        word_problems = attribute_word_problems(args.batch)
        token_problems = slot_token_problems(batch, toks)
        # rule 16: the gate's numbers need the whole batch; a --ids run only writes its cells for --slots-from
        if args.ids:
            slot_problems, slot_numbers = one_role_prepositions({i: batch.POOL_COMPONENTS[i] for i in batch.IDS}), {}
        else:
            slot_problems, slot_numbers = slot_balance_problems(batch, slot_rows(rows))
    unmatched = [f"{c['structure_id']} {r['form']}: {key}" for c in certificates for r in c["realizations"]
                 for key in ("dest_matched", "attr_matched") if not r.get(key, True)]
    sentences = sorted({r["sentence"] for r in rows})
    checks = {
        "linter": (linter["gate_pass"], {"errors": linter["errors"][:40], "n_errors": linter["n_errors"],
                                         "duplicates": linter["duplicate_examples"]}),
        "mention_counts": (not counts["structures_with_unequal_mentions"],
                           {"unequal": counts["structures_with_unequal_mentions"]}),
        "foil_collisions": (foils["gate_pass"], {"n_failures": foils["n_failures"], "failures": foils["failures"][:10]}),
        "foil_separation_both_instances": (both_foils["gate_pass"], {"n_failures": both_foils["n_failures"],
                                                                   "failures": both_foils["failures"][:10]}),
        "printed_givens": (not printed_problems, {"violations": printed_problems[:40], "n": len(printed_problems)}),
        "k_margin_both_instances": (margin["gate_pass"], {"n_failures": margin["n_failures"], "failures": margin["failures"][:10],
                                                          "nearest": margin["nearest_value_over_threshold"]}),
        "formula_markers": (formulas["gate_pass"], {"n_marker_checks": formulas["n_marker_checks"],
                                                    "found": formulas["standard_formulas_found"]}),
        "physically_valid": (validity["gate_pass"], {}),
        "null_phrase_length": (not any(nulls.values()), {m: {"n": len(v), "examples": v[:5]} for m, v in nulls.items()}),
        "matched_destinations": (not unmatched, {"unmatched": unmatched}),
        "attribute_head_balance": (not head_problems, {"violations": head_problems, "heads": heads}),
        "noun_roles": (not role_problems, {"violations": role_problems}),
        "slot_balance": (not slot_problems, {"violations": slot_problems, **slot_numbers}),
        "declared_values": (not value_problems, {"violations": value_problems}),
        "posture": (posture["gate_pass"], {"errors": posture.get("errors", [])[:20]}),
        "slot_token_counts": (not token_problems, {"violations": token_problems}),
        "unit_allowlist": (not unit_violations, {"violations": unit_violations, "printed": sorted(units)}),
        "attribute_word_balance": (not (word_problems["a"] or word_problems["b"]),
                                   {"a_within_build": word_problems["a"], "b_deficit_role": word_problems["b"]}),
        "noun_attribute_cross": (not word_problems["c"], {"c": word_problems["c"]}),
        "unit_rules": (not declared and not any(UNIT_ONE.search(s) or GROUPED.search(s) for s in sentences),
                       {"declared": declared, "unit_1": [s for s in sentences if UNIT_ONE.search(s)][:5],
                        "digit_grouping": [s for s in sentences if GROUPED.search(s)][:5]}),
    }
    report = {"batch": args.batch, "n_cells_i0": len(rows), "multi_token_nouns_not_gated": nouns,
              "checks": {k: {"pass": bool(p), **d} for k, (p, d) in checks.items()},
              "warnings": {"head_in_two_structures_with_opposite_roles": head_warnings},
              "pass": all(bool(p) for p, _d in checks.values())}
    text = json.dumps(report, indent=1, ensure_ascii=False, default=str)
    if args.out:
        saved = {**report, "slot_rows": slot_rows(rows)} if args.ids else report
        args.out.write_text(json.dumps(saved, indent=1, ensure_ascii=False, default=str) + "\n")
    print(text)
    for name, (passed, _d) in checks.items():
        print(f"CHECK {name}: {'PASS' if passed else 'FAIL'}")
    for warning in head_warnings:
        print(f"WARNING head in two structures with opposite roles: {warning}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
