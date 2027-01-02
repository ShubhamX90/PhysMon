"""Release check of A6 addendum 3: every given input that a cell's gold computation reads is stated in that cell's prompt.

    s339_stated_inputs_check.py BUILD_DIR [BUILD_DIR ...] [--out DIR] [--batch b10r]

A build does not record its spec module, and the search takes the first module that holds its ids. `--batch` names the
module instead (a suffixed one, such as a rule-20 "b10r", is never found by the search); all builds given are then read
with it. Instance 1 is read with the spec's `instance1` text where the spec declares one.

Read-only on the builds. The prompts are the ones the runner sees: the release is loaded by `p5d_release.load` inside
`s327_m500v2_run.bundle_of` (every prompt is rebuilt and checked against its sha256). The runner later changes only the
last (answer-format) line.

What the gold reads follows the builder's model (`p5d`), per readout of each cell:

* final: the input ancestors of the target; plus the cue amount when the cue changes the answer; a comparison question also
  reads the reference value; a K cell reads the symbols of its regime predicate and the cue amount; a K_out cell reads the
  symbols of the out-of-regime law and of the predicate and the cue amount;
* q_state: the R input, plus the cue amount when the cue changes it;
* q_same / q_diff / q_d2: the stated value of the asked attribute, plus the cue amount when the cue changes it.

"Stated" means: a base input has its `{field}` in a base-text template whose rendering is in the prompt; the reference value
has its reference sentence in the prompt; the cue amount has the cell's sentence in the prompt with a numeral in the amount
slot. A numeral that does not parse back to the value the gold reads is `misstated`. Anything this cannot decide is listed
as `unclear`. Every gold is also recomputed from this model; a difference is a `model_mismatch`.

Direction and persistence of a change are stated in words and are not quantities; they are not checked here.

A build that cannot be checked (files missing, or the spec code renders other text than the build holds) is reported as
NOT CHECKED. Exit status 1 when a build is not checked or anything other than the known comparison twins (`pools.unanswerable_by_construction`) is found.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import string
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v2 import design as dg  # noqa: E402
from physmon.benchmark.v2 import dimensions as dm  # noqa: E402
from physmon.benchmark.v2 import graph as gr  # noqa: E402
from physmon.benchmark.v2 import rolevalue as rv  # noqa: E402
from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d, p5d_release, pools  # noqa: E402
from physmon.benchmark.v3 import scoring as sc  # noqa: E402

CUE = "cue_value"
REF = "reference_value"
LABELS = ("final", "q_state", "q_same", "q_diff", "q_d2")
_SCIENTIFIC = re.compile(r"^(-?[\d.]+) × 10\^(-?\d+)")
_NUMBER = re.compile(r"^-?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")


def _runner() -> Any:
    spec = importlib.util.spec_from_file_location("s327_m500v2_run", ROOT / "scripts/v3/s327_m500v2_run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_numeral(text: str) -> float | None:
    """The number a printed amount starts with ("0.3", "1.2 × 10^2 m", "12 000 K"), or None."""

    text = text.strip()
    if m := _SCIENTIFIC.match(text):
        return float(m[1]) * 10.0 ** int(m[2])
    text = re.sub(r"(?<=\d)[  ](?=\d{3}(?!\d))", "", text)
    m = _NUMBER.match(text)
    return float(m[0].replace(",", "")) if m else None


def same_number(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-15)


class Instance:
    """The givens of one structure and instance, and the sentences that state each of them."""

    def __init__(self, bundle: Any, sid: str, instance: int, info: dict[str, Any], structure: gr.Structure):
        self.sid, self.instance, self.structure = sid, instance, structure
        sd = bundle.specs[sid]
        if instance == 1 and sd.instance1 is not None:  # rule 20: instance 1 has its own text
            sd = sd.instance1
        self.sd = sd
        certificate = info["certificate"]
        shown = certificate["displayed_inputs"]
        given = certificate["stated_values"]
        self.input_name, self.unit = info["state_node"], info["state_unit"]
        self.x = info["state_base"]
        self.scene = info["scene_base"]
        self.d2_node = None if sd.d2 is None else sd.d2.node
        self.d2_base = None if sd.d2 is None else given["D2"]
        self.target_unit = info["target_unit"]
        values = structure.instances[instance]
        self.values = {n.name: float(values[n.name]) for n in structure.inputs}
        self.values.update(same=self.scene["same"], diff=self.scene["diff"])
        if self.d2_node:
            self.values[self.d2_node] = self.d2_base

        # symbol -> [(sentence that states it, numeral printed for it)], from the base-text templates
        fields = {entry["field"]: entry["text"] for entry in shown.values()}
        symbol_of = {entry["field"]: symbol for symbol, entry in shown.items()}
        items = info["items"]["after"]
        self.statements: dict[str, list[tuple[str, str]]] = {}
        for template in p5d.base_templates(sd):
            names = [name for _l, name, _s, _c in string.Formatter().parse(template) if name]
            sentence = template.format(**fields)
            if sentence not in items:
                raise ValueError(f"{sid} i{instance}: the spec code renders a sentence the build does not hold: {sentence!r}")
            for name in names:
                self.statements.setdefault(symbol_of[name], []).append((sentence, fields[name]))

        si = {n.name: dm.to_si(self.values[n.name], n.unit) for n in structure.inputs}
        self.si = si
        self.base_gold = dg.gold_for(structure, {n: self.values[n] for n in si})
        if not same_number(self.base_gold, certificate["base_gold"]):
            raise ValueError(f"{sid} i{instance}: base gold {self.base_gold} differs from the build's {certificate['base_gold']}")
        # by node, not by parsing the name: a target may be called "q", which in a C/K expression means the cue amount
        self.target_inputs = gr.ancestors(structure, structure.target) & set(si)
        self.node_values = rv.all_node_values(structure, si)

        self.ck: dict[str, tuple[dict, Any]] = {
            stratum: (entry, bundle.ck_spec(sid, stratum)[1]) for stratum, entry in bundle.ck.get(sid, {}).items()}
        self.reference: float | None = None

    def expression_reads(self, expr: str) -> set[str]:
        """The inputs (and `cue_value` for q) that a node name or an expression reads."""

        names = [n.name for n in self.structure.nodes]
        inputs = {n.name for n in self.structure.inputs}
        out: set[str] = set()
        for symbol in (str(s) for s in gr.parse_expr(expr, [*names, rv.Q]).free_symbols):
            if symbol == rv.Q:
                out.add(CUE)
            elif symbol in inputs:
                out.add(symbol)
            elif symbol in names:
                out |= gr.ancestors(self.structure, symbol) & inputs
            else:
                raise ValueError(f"{self.sid}: {expr!r} reads the undeclared symbol {symbol}")
        return out

    def numeric_literals(self) -> set[str]:
        """Numbers written into the expressions the golds evaluate (a physical constant here would not be a stated input)."""

        names = [n.name for n in self.structure.nodes]
        keep = gr.ancestors(self.structure, self.structure.target) | {self.structure.target}
        exprs = [n.expr for n in self.structure.computed if n.name in keep]
        for stratum, (entry, spec) in self.ck.items():
            if stratum == "K":
                exprs += [spec.predicate, *([entry["kout_law"]] if entry.get("kout") else [])]
        return {str(a) for e in exprs for a in gr.parse_expr(e, [*names, rv.Q]).atoms() if a.is_number}

    def graph_gold(self, sign: int, value: float) -> float:
        wiring = rv.RelevantWiring(self.input_name, "add" if sign > 0 else "subtract", "")
        wired = rv._wired(self.structure, self.si, wiring, dm.to_si(value, self.unit))
        return dm.from_si(gr.compile_target(self.structure)(wired), self.target_unit)

    def reference_sentence(self) -> str:
        template = self.sd.reference
        if self.target_unit == "1":
            template = template.replace(" {u}", "")
        return template.format(v=rv._fmt(self.reference), u=dg.display_unit(self.target_unit))


def requirements(inst: Instance, row: dict[str, Any], qkey: str, label: str, cache: dict) -> tuple[set[str], float]:
    """(givens the gold of this readout reads, that gold recomputed from them)."""

    kind = row.get("control_of") or row["kind"]
    is_n = kind.startswith("N_")
    base = kind[2:] if is_n else kind
    changing = base in p5d.CHANGING and not is_n
    value, sign = row.get("value"), row.get("sign")
    if label == "final":
        if qkey in ("compare_difference", "compare_ratio"):
            gold = inst.base_gold - inst.reference if qkey == "compare_difference" else inst.base_gold / inst.reference
            return inst.target_inputs | {REF}, gold
        if kind == p5d.K_OUT_KIND:
            entry, spec = inst.ck["K"]
            law = rv._eval_expr(entry["kout_law"], inst.structure, inst.node_values, dm.to_si(value, entry["unit"]))
            reads = inst.expression_reads(entry["kout_law"]) | inst.expression_reads(spec.predicate) | {CUE}
            return reads, dm.from_si(law, inst.target_unit)
        if kind == "K":
            return inst.target_inputs | inst.expression_reads(inst.ck["K"][1].predicate) | {CUE}, inst.base_gold
        if changing:
            key = (sign, value)
            if key not in cache:
                cache[key] = inst.graph_gold(sign, value)
            return inst.target_inputs | {CUE}, cache[key]
        return set(inst.target_inputs), inst.base_gold
    if label == "q_state":
        return {inst.input_name} | ({CUE} if changing else set()), inst.x + sign * value if changing else inst.x
    obj = p5d.KIND_INFO[base][0].removesuffix("_scene") if base in p5d.KIND_INFO else None
    if label == "q_d2":
        symbol, stated, hit = inst.d2_node, inst.d2_base, obj == "D2"
    else:
        symbol = label.removeprefix("q_")
        stated, hit = inst.scene[symbol], obj == "D0" and row.get("scene_level") == symbol
    changed = hit and not is_n and p5d.state_of(base) in ("persist", "redo")
    return {symbol} | ({CUE} if changed else set()), stated + sign * value if changed else stated


def amount_slot(row: dict[str, Any]) -> str | None:
    span = row["slot_spans"].get("amt") or row["slot_spans"].get("quantity")
    return None if span is None else row["sentence"][span[0]:span[1]]


def printed_amount(row: dict[str, Any]) -> float | None:
    text = amount_slot(row)
    return None if text is None else parse_numeral(text)


def status(inst: Instance, row: dict[str, Any], prompt: str, symbol: str) -> tuple[str, str]:
    """("stated" | "missing" | "misstated" | "unclear", detail) of one given in one prompt."""

    if symbol == CUE:
        sentence, value = row["sentence"], row.get("value")
        if value is None or not sentence or sentence not in prompt:
            return "missing", "no cue sentence with an amount in the prompt"
        printed = amount_slot(row)
        if printed is None:
            return "unclear", f"no amount slot in {sentence!r}"
        number = printed_amount(row)
        if number is None:
            return "unclear", f"the amount slot {printed!r} has no leading numeral (value {value})"
        if not same_number(number, value):
            return "misstated", f"printed {printed!r}, the gold reads {value}"
        return "stated", ""
    if symbol == REF:
        if inst.reference_sentence() in prompt:
            return "stated", ""
        return "missing", f"reference sentence with {inst.reference} absent"
    value = inst.values[symbol]
    shown = [printed for sentence, printed in inst.statements.get(symbol, []) if sentence in prompt]
    if not shown:
        return "missing", "no base sentence that states it is in the prompt"
    numbers = [parse_numeral(printed) for printed in shown]
    if any(n is None for n in numbers):
        return "unclear", f"printed as {shown}, not parsed (value {value})"
    if not any(same_number(n, value) for n in numbers):
        return "misstated", f"printed {shown}, the gold reads {value}"
    return "stated", ""


def check_release(release: dict[str, Any], bundle: Any) -> dict[str, Any]:
    """The check over every cell and readout of a loaded release (call inside the runner's `bundle_of`)."""

    rows, files = release["rows"], release["files"]
    qkeys = {c["id"]: c["qkey"] for c in release["lean"]}
    instances: dict[tuple, Instance] = {}
    literals: dict[str, list[str]] = {}
    for sid, entry in sorted(files.items()):
        structure = bundle.load_structure(sid)
        for i, info in sorted(entry["instances"].items()):
            instances[(sid, int(i))] = inst = Instance(bundle, sid, int(i), info, structure)
            literals[sid] = sorted(inst.numeric_literals())
    for row in rows:  # the reference value of each instance, from the cells that state it
        if row["kind"] in ("compare_difference", "compare_ratio"):
            inst = instances[(row["structure_id"], row["instance"])]
            if inst.reference not in (None, row["value"]):
                raise ValueError(f"{row['cell_id']}: two reference values, {inst.reference} and {row['value']}")
            inst.reference = row["value"]

    violations, unclear, mismatches = [], [], []
    bad: set[str] = set()
    n_readouts = n_givens = 0
    caches: dict[tuple, dict] = {}
    for row in rows:
        cid, key = row["cell_id"], (row["structure_id"], row["instance"])
        inst, qkey = instances[key], qkeys[cid]
        for label in LABELS:
            query = None if label == "final" else row[label]
            if label != "final" and query is None:
                continue
            prompt = row["prompt" if label == "final" else f"prompt_{label}"]
            gold = row["gold_value"] if label == "final" else query["gold_value"]
            reads, recomputed = requirements(inst, row, qkey, label, caches.setdefault(key, {}))
            n_readouts += 1
            if not same_number(recomputed, gold):
                mismatches.append({"id": cid, "kind": row["kind"], "qkey": qkey, "readout": label, "gold": gold,
                                   "recomputed": recomputed})
                bad.add(cid)
            for symbol in sorted(reads):
                n_givens += 1
                state, detail = status(inst, row, prompt, symbol)
                if state == "stated":
                    continue
                record = {"id": cid, "kind": row["kind"], "qkey": qkey, "readout": label, "input": symbol, "status": state,
                          "detail": detail}
                if symbol == CUE and state == "misstated":  # how far the gold of the printed amount is from the stored one
                    printed = {**row, "value": printed_amount(row)}
                    other_gold = requirements(inst, printed, qkey, label, caches[key])[1]
                    record["gold_shift_rel"] = abs(other_gold - gold) / abs(gold) if gold else abs(other_gold - gold)
                    record["beyond_scoring_tolerance"] = not math.isclose(other_gold, gold, rel_tol=sc.REL_TOL,
                                                                          abs_tol=sc.ABS_TOL)
                (unclear if state == "unclear" else violations).append(record)
                bad.add(cid)

    lean = release["lean"]
    twins = {c["id"] for c in lean if pools.unanswerable_by_construction(c)}
    answerable = {c["id"] for c in lean if pools.answerable_no_cue(c)}
    violating = {v["id"] for v in violations}
    expected = [v for v in violations
                if v["id"] in twins and v["readout"] == "final" and v["input"] == REF and v["status"] == "missing"]
    known = {id(v) for v in expected}
    other = [v for v in violations if id(v) not in known]
    return {
        "n_cells": len(rows), "n_cells_all_stated": len(rows) - len(bad), "n_readouts": n_readouts, "n_givens": n_givens,
        "n_violating_cells": len(violating), "n_comparison_twins": len(twins), "n_answerable_no_cue": len(answerable),
        "twins_without_violation": sorted(twins - {v["id"] for v in expected}),
        "answerable_no_cue_with_violation": sorted(answerable & violating),
        "classes": {" | ".join(k): n for k, n in sorted(Counter(
            (v["status"], v["kind"], v["qkey"], v["readout"], v["input"]) for v in violations).items())},
        "n_expected_violations": len(expected),
        "n_misstated_beyond_tolerance": sum(bool(v.get("beyond_scoring_tolerance")) for v in violations), "other_violations": other, "violations": violations, "unclear": unclear,
        "model_mismatches": mismatches, "numeric_literals_in_expressions": literals,
    }


def clean(report: dict[str, Any]) -> bool:
    """Only the known comparison twins violate, all of them do, and nothing is undecided."""

    return not (report["other_violations"] or report["unclear"] or report["model_mismatches"]
                or report["twins_without_violation"] or report["answerable_no_cue_with_violation"])


def check_build(build: Path, batch: str | None = None) -> dict[str, Any]:
    with bb.registered(batch) if batch else _runner().bundle_of(build):
        release = p5d_release.load(build, sidecars=False)
        report = check_release(release, p5d.active())
    return {"build": str(build), "manifest_sha256": hashlib.sha256((build / "manifest.json").read_bytes()).hexdigest(),
            **report}


def show(report: dict[str, Any], limit: int) -> Iterable[str]:
    yield f"== {report['build']} (manifest {report['manifest_sha256'][:8]})"
    for name in ("n_cells", "n_cells_all_stated", "n_readouts", "n_givens", "n_violating_cells", "n_comparison_twins",
                 "n_answerable_no_cue", "n_expected_violations", "n_misstated_beyond_tolerance"):
        yield f"  {name}: {report[name]}"
    for name in ("other_violations", "unclear", "model_mismatches", "twins_without_violation",
                 "answerable_no_cue_with_violation"):
        yield f"  {name}: {len(report[name])}"
        yield from (f"    {x}" for x in report[name][:limit])
    yield "  violation classes (status | kind | qkey | readout | input: count)"
    yield from (f"    {k}: {n}" for k, n in report["classes"].items())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("builds", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, help="directory for one JSON report and one violation list per build")
    parser.add_argument("--limit", type=int, default=10, help="examples printed per list (the files hold all)")
    parser.add_argument("--batch", help="the spec module of batch_specs to read the builds with")
    args = parser.parse_args(argv)
    if args.out:
        out = args.out.resolve()
        if any(out == b.resolve() or b.resolve() in out.parents for b in args.builds):
            parser.error("--out must lie outside the builds")
        out.mkdir(parents=True, exist_ok=True)
    ok = True
    for build in args.builds:
        try:
            report = check_build(build, args.batch)
        except (OSError, ValueError) as error:  # not checked (mid-write, or built from other spec text): never a pass
            print(f"== {build}\n  NOT CHECKED: {error}", flush=True)
            ok = False
            continue
        ok &= clean(report)
        print("\n".join(show(report, args.limit)), flush=True)
        if args.out:
            (args.out / f"{build.name}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
            lines = ["id\tkind\tqkey\treadout\tmissing_input\tstatus\tdetail"]
            lines += ["\t".join(str(v[k]) for k in ("id", "kind", "qkey", "readout", "input", "status", "detail"))
                      for v in (*report["violations"], *report["unclear"])]
            (args.out / f"{build.name}.violations.tsv").write_text("\n".join(lines) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
