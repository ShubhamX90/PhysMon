#!/usr/bin/env python3
"""No-numbers recall probes (amendment A9, C2): the no-cue base problem with every stated number replaced by a letter.

The text is rendered from the structure's render spec (the sentence templates of the m500_v2 specification and the typed
graph's node names and units), never by searching free text for numbers. Each placeholder is replaced by its symbol and the
unit written after it is removed; where the template already names the symbol (`g = {g} m/s²`) the `= value unit` part is
dropped. A digit left in the problem body (a number the template states literally) is a build failure of that structure: it
is listed in `failures.json` and the structure gets no probe.

With `--builds`, the same templates filled with the numbers must reproduce the build's no-cue prompt (sha256), so a probe
differs from the built problem only where a number was.

Output (additive): `results/m500_v2/recall_probes/probes.jsonl` and `failures.json`.
"""

from __future__ import annotations

import argparse
import functools
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from physmon.benchmark.v2 import design as dg  # noqa: E402
from physmon.benchmark.v3 import batch_build, p5d  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

OUT = REPO_ROOT / "results/m500_v2/recall_probes"
ADMISSION = REPO_ROOT / "data/v2/dataset/m500_v1/admission"
DEFAULT_BUILDS = ("/scratch/pabitra/physmon/m500_v2/pilot_5d", "/scratch/pabitra/physmon/m500_v2/batch_01")
BATCHES = ("b01",)
FORMAT = "direct_w0"
INSTANCES = (0, 1)

# node name -> the letter written for it; other node names are letters already (checked: no digit survives)
SYMBOLS = {"eps0": "ε", "lam": "λ", "kap": "κ", "sigma": "σ", "rho": "ρ", "mu": "μ", "muB": "μ_B", "theta": "θ",
           "th1": "θ_a", "th2": "θ_b", "Tinf": "T_∞", "T1": "T_a", "r1": "r_a", "R0": "R", "R1": "R_a", "R2": "R_b",
           "R3": "R_c", "h0": "H", "v0": "u", "P0": "P", "p0": "p", "NA": "N_A", "kB": "k_B", "Icur": "I", "Lind": "L",
           "Lc": "L", "En": "E", "Rr": "R_ref", "Er": "E_ref", "tb": "t_b", "ts": "t_s", "rb": "s_b", "rs": "s_s"}
# other ways the templates write a graph unit
UNIT_WORDS = {"deg": ("degrees", "°"), "1/mol": ("per mole",), "N*m": ("N m per radian",)}
_FIELD = re.compile(r"\{(\w+)\}")
_NAMED = re.compile(r"(?<=\S) = $")
_DIGIT = re.compile(r"[0-9]")
# amendment A12: a constant introduced as "symbol = value" is named in words, not cut down to a bare letter
PHRASES = (
    ("Take g = {g} m/s²", "Take g as the gravitational acceleration"),
    ("with g = {g} m/s²", "with g as the gravitational acceleration"),
    ("with c = {c} m/s", "with c as the speed of light"),
    ("take the Stefan-Boltzmann constant σ = {sigma} W/(m²·K⁴)", "take σ as the Stefan-Boltzmann constant"),
    ("Take G = {G} N m²/kg²", "Take G as the gravitational constant"),
    ("with R_ref = {Rr} cm for the reference energy E_ref = {Er} MeV and the exponent p = {p}",
     "with R_ref as the reference range at the reference energy E_ref and p as the exponent"),
    ("Take Planck's constant to be h = {h} J·s", "Take h as Planck's constant"),
)


def phrased(template: str) -> str:
    for numbered, words in PHRASES:
        template = template.replace(numbered, words)
    return template


class ProbeError(ValueError):
    pass


def unit_forms(unit: str) -> list[str]:
    """The written forms of a graph unit, longest first."""

    base = dg.display_unit(unit).replace("^4", "\u2074")
    forms = {unit, base, base.replace("*", "\u00b7"), base.replace("*", " "), *UNIT_WORDS.get(unit, ())}
    return sorted(forms, key=lambda f: (-len(f), f))


def after_unit(rest: str, units: tuple[str, ...]) -> str | None:
    """`rest` without the leading unit, or None when none of the units starts it."""

    for unit in units:
        for form in unit_forms(unit):
            for lead in (" ", "") if form == "°" else (" ",):
                text = lead + form
                if rest.startswith(text) and not rest[len(text):len(text) + 1].isalnum():
                    return rest[len(text):]
    return None


def letterise(template: str, symbols: dict[str, str], units: dict[str, tuple[str, ...]]) -> str:
    """The template with every `{field} unit` replaced by the field's letter."""

    out, at = "", 0
    for match in _FIELD.finditer(template):
        name = match.group(1)
        if name not in symbols:
            raise ProbeError(f"no symbol for the field {{{name}}}")
        out += template[at:match.start()]
        rest = template[match.end():]
        stripped = after_unit(rest, units[name])
        if stripped is None and units[name] != ("1",):
            raise ProbeError(f"the unit {units[name]} of {{{name}}} does not follow it in {template!r}")
        at = len(template) - len(rest if stripped is None else stripped)
        # "g = {g} m/s²" -> "g": the template already names the letter
        out = out[:-3] if _NAMED.search(out) else out + symbols[name]
    return out + template[at:]


def bundle_of(sid: str) -> p5d.Bundle:
    if sid in p5d.PILOT.ids:
        return p5d.PILOT
    for name in BATCHES:
        bundle = cached_bundle(name)
        if sid in bundle.ids:
            return bundle
    raise ProbeError(f"{sid}: no structure tables")


@functools.cache
def cached_bundle(name: str) -> p5d.Bundle:
    return batch_build.bundle(name)


def structures() -> list[str]:
    return [*p5d.PILOT.ids, *(sid for name in BATCHES for sid in cached_bundle(name).ids)]


def body_templates(sd: Any) -> list[str]:
    """The sentences of the no-cue problem in the scene-before order (as `p5d.Ctx.items("before")`)."""

    return [sd.opener, sd.scene, sd.scene_values_text, *sd.head, *sd.link, *sd.isolation, *sd.tail, sd.anchor]


def fields_of(sid: str, instance: int) -> dict[str, Any]:
    """Numbers, symbols and units of every placeholder of one structure and instance."""

    bundle = bundle_of(sid)
    sd = bundle.specs[sid]
    structure = bundle.load_structure(sid)
    display = dict(structure.instances[instance])
    values = {n.name: dg.input_text(structure, n.name, display[n.name]) for n in structure.inputs}
    units = {n.name: (n.unit,) for n in structure.inputs}
    symbols = {n.name: SYMBOLS.get(n.name, n.name) for n in structure.inputs}
    r_input = sd.r_input or bundle.r_input(sid)
    for name, value, mark in (("same", sd.scene_values[instance][0], "′"), ("diff", sd.scene_values[instance][1], "″")):
        values[name], units[name] = sp.fmt_num(value), units[r_input]
        symbols[name] = f"{symbols[r_input]}{mark}"
    if sd.d2 is not None:
        values["d2"], units["d2"] = sp.fmt_num(sd.d2.base[instance]), (sd.d2.unit,)
        symbols["d2"] = f"{sd.d2.node.split('_')[-1][0]}_e"
        for name, mark, at in (("same_d2", "′", 0), ("diff_d2", "″", 1)):
            if sd.d2.scene:
                values[name], units[name] = sp.fmt_num(sd.d2.scene[instance][at]), (sd.d2.unit,)
                symbols[name] = symbols["d2"] + mark
    known = tuple(sorted({u for unit in units.values() for u in unit if u != "1"}))
    for name, pair in sd.extra_fields:  # their units are not declared: any unit of the structure may follow
        values[name], units[name] = sp.fmt_num(pair[instance]), known
        symbols[name] = f"{name[0]}_x"
    if len(set(symbols.values())) != len(symbols):
        raise ProbeError(f"two quantities share a letter: {symbols}")
    return {"structure": structure, "display": display, "values": values, "units": units, "symbols": symbols, "spec": sd}


def prompt_of(sentences: list[str], question: str, gold_unit: str) -> str:
    line = sp.FORMATS[FORMAT]
    if gold_unit == "1":
        line = line.replace(" <unit>", "")
    return " ".join(sentences) + "\n\n" + question + "\n" + line


def render(sid: str, instance: int) -> dict[str, Any]:
    """{numeric: the no-cue prompt, probe: the no-numbers prompt, gold, gold_unit}."""

    f = fields_of(sid, instance)
    sd, structure = f["spec"], f["structure"]
    gold_unit = structure.render.target_unit
    templates = body_templates(sd)
    numeric = prompt_of([t.format(**f["values"]) for t in templates], sd.question, gold_unit)
    probe = prompt_of([letterise(phrased(t), f["symbols"], f["units"]) for t in templates], sd.question, gold_unit)
    return {"numeric": numeric, "probe": probe, "gold": dg.gold_for(structure, f["display"]), "gold_unit": gold_unit}


def leftover_digits(prompt: str) -> list[str]:
    """The sentences of the problem body (everything above the format line) that still hold a digit."""

    body = prompt.rpartition("\n")[0]
    return [s for s in re.split(r"(?<=[.?])\s+", body) if _DIGIT.search(s)]


def familiarity(sid: str) -> str | None:
    """The textbook-familiarity tag of the m500_v1 admission record (it describes the structure's C construction)."""

    path = ADMISSION / f"{sid}.json"
    return json.loads(path.read_text(encoding="utf-8"))["summary"].get("c_familiarity") if path.exists() else None


def built_no_cue(builds: list[Path]) -> dict[str, dict]:
    out = {}
    for build in builds:
        with gzip.open(build / "cells.jsonl.gz", "rt", encoding="utf-8") as handle:
            for line in handle:
                if ':no_cue:before"' in line[:80]:
                    cell = json.loads(line)
                    out[cell["id"]] = cell
    return out


def build_probes(ids: list[str], built: dict[str, dict] | None = None) -> tuple[list[dict], list[dict]]:
    """(probe rows, failures); a structure with any failure in either instance gets no row."""

    probes: list[dict] = []
    failures: list[dict] = []
    for sid in ids:
        try:
            rendered = {i: render(sid, i) for i in INSTANCES}
            problems = []
            for i, r in rendered.items():
                problems += [f"instance {i}: digit left in {s!r}" for s in leftover_digits(r["probe"])]
                if built is not None:
                    cell = built.get(f"M:{sid}:i{i}:no_cue:before")
                    if cell is None:
                        problems.append(f"instance {i}: the build has no no-cue cell")
                    elif hashlib.sha256(r["numeric"].encode("utf-8")).hexdigest() != cell["sha"][0]:
                        problems.append(f"instance {i}: the templates do not reproduce the built no-cue prompt")
                    elif abs(cell["gold"] - r["gold"]) > 1e-9 * abs(r["gold"]):
                        problems.append(f"instance {i}: gold {r['gold']} differs from the build's {cell['gold']}")
        except ProbeError as error:
            problems = [str(error)]
        if problems:
            failures.append({"structure_id": sid, "problems": sorted(set(problems))})
            continue
        for i, r in rendered.items():
            other = rendered[1 - i]
            probes.append({"structure_id": sid, "instance": i, "probe_id": f"P:{sid}:i{i}:no_numbers", "prompt": r["probe"],
                           "gold": r["gold"], "gold_unit": r["gold_unit"], "gold_other_instance": other["gold"],
                           "same_text_as_other_instance": r["probe"] == other["probe"],
                           "textbook_familiarity": familiarity(sid)})
    return probes, failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--builds", nargs="*", type=Path, default=[Path(b) for b in DEFAULT_BUILDS],
                        help="builds whose no-cue prompts the numeric rendering must reproduce (empty: no check)")
    args = parser.parse_args(argv)
    built = built_no_cue(args.builds) if args.builds else None
    probes, failures = build_probes(structures(), built)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "probes.jsonl").write_text("".join(json.dumps(p, sort_keys=True, ensure_ascii=False) + "\n" for p in probes),
                                           encoding="utf-8")
    (args.out / "failures.json").write_text(json.dumps(
        {"checked_against_builds": [str(b) for b in args.builds], "failures": failures}, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8")
    print(json.dumps({"n_probes": len(probes), "n_failed_structures": len(failures), "failures": failures},
                     indent=1, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
