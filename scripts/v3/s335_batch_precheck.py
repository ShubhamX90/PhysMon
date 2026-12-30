"""Fast pre-check of a scale-up batch: one instance (i0) per structure, before the full build (A12 addendum 2, rule 10). CPU only.

    s335_batch_precheck.py --batch bNN [--out FILE.json] [--ids S1,S2]
    s335_batch_precheck.py --batch bNN|pilot_5d --values-only      (rule 13, both instances)
    s335_batch_precheck.py --batch bNN --slots-from S1.json ...     (rule 16 over the reports of the --ids runs)

It reuses the gate functions of `p5d_checks` on the reduced build and adds two unit rules, the attribute-name balance (rule 11)
the uniqueness of nouns across builds (rule 15) and the
preposition and slot balance (rule 16). The 27 gates on the full build remain the test, and a pass here does not imply that
they pass (instance i1 is not built).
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
    builds += [bb.batch_module(f"b{n:02d}") for n in range(1, int(name[1:]))]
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
    for n in range(1, int(name[1:])):
        pool.update(bb.batch_module(f"b{n:02d}").POOL_COMPONENTS)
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


def noun_role_problems(name: str) -> list[str]:
    """A12 addendum 7, rule 15: every place noun and object noun of the batch is used by no earlier build (pilot 5d, b01 up to
    the previous batch) and by one structure only within the batch. A listed unavoidable word (`RULE14_FALLBACK`) falls back
    to rule 14 (addendum 6): only its deficit role, or either role while its counts are equal. A reused word always keeps its
    category, place or object (rule 12 as narrowed)."""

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
    parser.add_argument("--noun-table", type=Path, help="write the rule-14 noun-role table of the batch here and exit")
    parser.add_argument("--head-table", type=Path, help="write the rule-11 head-word table of the batch here and exit")
    parser.add_argument("--slots-from", type=Path, nargs="+",
                        help="rule 16 on the whole batch from the --out reports of the per-structure (--ids) runs, then exit")
    parser.add_argument("--values-only", action="store_true", help="rule 13 only; --batch may also be pilot_5d")
    args = parser.parse_args()
    if args.slots_from:
        rows = [r for f in args.slots_from for r in json.loads(f.read_text())["slot_rows"]]
        with bb.registered(args.batch) as batch:  # the gate reads each kind's state from the registered batch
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
        heads = head_table(batch)
        head_problems = head_balance_problems(batch, earlier_head_table(args.batch))
        role_problems = noun_role_problems(args.batch)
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
        "formula_markers": (formulas["gate_pass"], {"n_marker_checks": formulas["n_marker_checks"],
                                                    "found": formulas["standard_formulas_found"]}),
        "physically_valid": (validity["gate_pass"], {}),
        "null_phrase_length": (not any(nulls.values()), {m: {"n": len(v), "examples": v[:5]} for m, v in nulls.items()}),
        "matched_destinations": (not unmatched, {"unmatched": unmatched}),
        "attribute_head_balance": (not head_problems, {"violations": head_problems, "heads": heads}),
        "noun_roles": (not role_problems, {"violations": role_problems}),
        "slot_balance": (not slot_problems, {"violations": slot_problems, **slot_numbers}),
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
        saved = {**report, "slot_rows": slot_rows(rows)} if args.ids else report
        args.out.write_text(json.dumps(saved, indent=1, ensure_ascii=False, default=str) + "\n")
    print(text)
    for name, (passed, _d) in checks.items():
        print(f"CHECK {name}: {'PASS' if passed else 'FAIL'}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
