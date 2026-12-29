"""Fast pre-check of a scale-up batch: one instance (i0) per structure, before the full build (A12 addendum 2, rule 10). CPU only.

    s335_batch_precheck.py --batch bNN [--out FILE.json] [--ids S1,S2]
    s335_batch_precheck.py --batch bNN|pilot_5d --values-only      (rule 13, both instances)

It reuses the gate functions of `p5d_checks` on the reduced build and adds two unit rules, the attribute-name balance (rule 11)
and the noun roles across batches (rule 12). The 27 gates on the full build remain the test, and a pass here does not imply that they pass (instance i1 is not built).
Exit status 1 when any check fails. No model, judge or LLM is called; only the three tokenizers are loaded.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_spec  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

UNIT_ONE = re.compile(r"\d 1(?=[ .,;]|$)")
GROUPED = re.compile(r"(?<![\d.])\d{1,3}(?: \d{3})+(?![\d.])")
HEAD_LIMIT = 3  # rule 11: a head noun may not be in this many structures in one role only
AFTER_HEAD = re.compile(r"\s(?:of|from|to|at|in|on|between|round|around)\s")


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


def head_balance_problems(batch: object) -> list[str]:
    """A12 addendum 3, rule 11."""

    return [f"{head}: {role} only, in {len(roles[role])} structures {roles[role]}"
            for head, roles in head_table(batch).items() for role, other in (("R", "D2"), ("D2", "R"))
            if len(roles[role]) >= HEAD_LIMIT and not roles[other]]


def noun_roles(pool: dict) -> dict[str, set[str]]:
    """noun -> its roles among "target object" (the same-object noun counts), "scene object" and "place"."""

    roles: dict[str, set[str]] = {}
    for triples in pool.values():
        target = triples[0][0]
        for noun, _prep, place in triples:
            roles.setdefault(noun, set()).add("target object" if noun == target else "scene object")
            roles.setdefault(place, set()).add("place")
    return roles


def noun_role_problems(name: str) -> list[str]:
    """A12 addendum 3, rule 12: a noun of an earlier build (pilot 5d, batches before this one) keeps its role."""

    earlier: dict[str, dict[str, set[str]]] = {"pilot_5d": noun_roles(p5d_spec.POOL_COMPONENTS)}
    for n in range(1, int(name[1:])):
        earlier[f"b{n:02d}"] = noun_roles(bb.batch_module(f"b{n:02d}").POOL_COMPONENTS)
    out = []
    for noun, roles in sorted(noun_roles(bb.batch_module(name).POOL_COMPONENTS).items()):
        seen = {build: found[noun] for build, found in earlier.items() if noun in found}
        new = roles - set().union(*seen.values()) if seen else set()
        if new:
            out.append(f"{noun}: {sorted(new)} here, {({b: sorted(r) for b, r in seen.items()})} earlier")
    return out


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


def build_first_instances(toks: dict, ids: tuple[str, ...] = ()) -> tuple[list[dict], list[dict], list[dict]]:
    """`p5d.build_all` restricted to instance 0 of every structure."""

    sets = p5d.clause_sets(toks, p5d.POOL)
    rows, certificates, minimal = [], [], set()
    for sid in ids or p5d.active().ids:
        ctx = p5d.Ctx(sid, 0, toks)
        if p5d.mover_attr_minimal(ctx, toks):
            minimal.add((sid, 0))
        built = p5d.twin_cells(ctx, toks, sets) + p5d.ck_cells(ctx, toks)
        controls, _dropped = p5d.control_cells(ctx, toks, sets)
        built += controls + p5d.natural_cells(ctx)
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


def multi_token_nouns(batch: object, toks: dict) -> list[str]:
    words = sorted({w for triples in batch.POOL_COMPONENTS.values() for noun, _prep, place in triples for w in (noun, place)})
    return [w for w in words if any(len(t.tok(f" {w}", add_special_tokens=False)["input_ids"]) > 1 for t in toks.values())]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--ids", help="comma-separated structures: build only these (one process per structure)")
    parser.add_argument("--values-only", action="store_true", help="rule 13 only; --batch may also be pilot_5d")
    args = parser.parse_args()
    if args.values_only:
        toks = sp.load_tokenizers()
        with contextlib.nullcontext() if args.batch == "pilot_5d" else bb.registered(args.batch):
            problems = declared_value_problems(toks)
        print(json.dumps({"batch": args.batch, "declared_value_problems": problems}, indent=1, ensure_ascii=False))
        print(f"CHECK declared_values: {'FAIL' if problems else 'PASS'}")
        return 1 if problems else 0
    declared = bb.display_unit_problems(bb.batch_module(args.batch))
    toks = sp.load_tokenizers()
    with bb.registered(args.batch) as batch:
        rows, pairs, certificates = build_first_instances(toks, tuple(args.ids.split(",")) if args.ids else ())
        value_problems = declared_value_problems(toks) if not args.ids else []
        linter = chk.linter_gate(rows, certificates)
        foils = chk.foil_report(rows)
        counts = chk.count_gate(rows, certificates)
        formulas = chk.formula_gate(rows, certificates)
        validity = chk.validity_gate(certificates)
        nulls = null_phrase_lengths(rows, pairs, toks)
        nouns = multi_token_nouns(batch, toks)
        heads, head_problems = head_table(batch), head_balance_problems(batch)
        role_problems = noun_role_problems(args.batch)
    unmatched = [f"{c['structure_id']} {r['form']}: {key}" for c in certificates for r in c["realizations"]
                 for key in ("dest_matched", "attr_matched") if not r.get(key, True)]
    sentences = sorted({r["sentence"] for r in rows})
    checks = {
        "linter": (linter["gate_pass"], {"errors": linter["errors"][:40], "n_errors": linter["n_errors"],
                                         "duplicates": linter["duplicate_examples"]}),
        "mention_counts": (not counts["structures_with_unequal_mentions"],
                           {"unequal": counts["structures_with_unequal_mentions"]}),
        "foil_collisions": (foils["gate_pass"], {"n_failures": foils["n_failures"], "failures": foils["failures"][:10]}),
        "formula_markers": (formulas["gate_pass"], {"n_marker_checks": formulas["n_marker_checks"],
                                                    "found": formulas["standard_formulas_found"]}),
        "physically_valid": (validity["gate_pass"], {}),
        "null_phrase_length": (not any(nulls.values()), {m: {"n": len(v), "examples": v[:5]} for m, v in nulls.items()}),
        "matched_destinations": (not unmatched, {"unmatched": unmatched}),
        "attribute_head_balance": (not head_problems, {"violations": head_problems, "heads": heads}),
        "noun_roles": (not role_problems, {"violations": role_problems}),
        "declared_values": (not value_problems, {"violations": value_problems}),
        "unit_rules": (not declared and not any(UNIT_ONE.search(s) or GROUPED.search(s) for s in sentences),
                       {"declared": declared, "unit_1": [s for s in sentences if UNIT_ONE.search(s)][:5],
                        "digit_grouping": [s for s in sentences if GROUPED.search(s)][:5]}),
    }
    report = {"batch": args.batch, "n_cells_i0": len(rows), "multi_token_nouns_not_gated": nouns,
              "checks": {k: {"pass": bool(p), **d} for k, (p, d) in checks.items()},
              "pass": all(bool(p) for p, _d in checks.values())}
    text = json.dumps(report, indent=1, ensure_ascii=False, default=str)
    if args.out:
        args.out.write_text(text + "\n")
    print(text)
    for name, (passed, _d) in checks.items():
        print(f"CHECK {name}: {'PASS' if passed else 'FAIL'}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
