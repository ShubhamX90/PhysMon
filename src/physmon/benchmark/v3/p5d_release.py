"""The m500_v2 cell release of pilot 5d (schema m500_v2-cell-3): lean cells, sidecars, per-structure files and a manifest.

Same layout as `p5c_release`, with the two scene questions as separate readouts (Q_same, Q_diff) beside Q_D2. Every file is written in a fixed order with a zero gzip time stamp.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from physmon.benchmark.v3 import p5d as p5c
from physmon.benchmark.v3 import release as rl
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_schema as sch

SHARED_FIELDS = ("gold_trace", "premises", "foils_by_value", "confounded", "confounded_by_value", "similarity", "provenance",
                 "certificate_physics", "frame", "regime_checks", "lure")
LEAN = (("id", "cell_id"), ("tier", "tier"), ("s", "structure_id"), ("i", "instance"), ("kind", "kind"),
        ("fam", "kind_family"), ("cls", "cell_class"), ("effect", "expected_effect"), ("pos", "position"),
        ("instr", "instruction"), ("real", "realization_id"), ("vi", "value_index"), ("value", "value"), ("unit", "unit"),
        ("level", "scene_level"), ("sign", "sign"), ("order", "scene_order"), ("sentence", "sentence"), ("slots", "slot_spans"),
        ("gold", "gold_value"), ("gold_unit", "gold_unit"), ("foils", "foils"), ("placebo", "placebo"), ("pairs", "pair_ids"), ("role", "role"))
READOUTS = tuple(label for label, _key in p5c.READOUTS)
PROMPT_KEYS = tuple(key for _label, key in p5c.READOUTS)
DERIVED = (*PROMPT_KEYS, *(f"{k}_sha256" for k in PROMPT_KEYS), "offsets", "token_spans", "first_diff_token",
           "lexical_predictability", "mask_spans", "mask_spans_prompt", "scoring", "q_state",
           "question_final", "q_state_prefix", "schema_version", "cluster_id", "frame_pool", "formula_given")
DERIVED = (*DERIVED, *p5c.QUERIES)

dumps, gz_write, gz_read, jsonl = rl.dumps, rl.gz_write, rl.gz_read, rl.jsonl


def split(rows: list[dict], contexts: dict, certificates: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    """(lean cells, structure files)."""

    files: dict[str, dict] = {}
    tables: dict[str, dict[str, rl.Table]] = {}
    for (sid, instance), ctx in contexts.items():
        entry = files.setdefault(sid, {"structure_id": sid, "instances": {}})
        entry["instances"][str(instance)] = {
            "items": {order: ctx.items(order) for order in p5c.ORDERS},
            "items_reorder": {order: ctx.items(order, True) for order in p5c.ORDERS},
            "inside_at": ctx.inside_at, "questions": {"final": ctx.question},
            "state_question": ctx.sd.state_question, "state_prefix": ctx.sd.state_prefix, "state_unit": ctx.unit,
            "state_node": ctx.input_name, "state_base": ctx.x, "scene_base": ctx.scene_base,
            "queries": {label: {k: v for k, v in q.items() if k not in ("gold_value", "asked_changed")}
                        for label, q in p5c.queries_of(ctx, None, None, 1, None).items()},
            "target_unit": ctx.target_unit, "equivalent_unit": ctx.equivalent, "formula_given": ctx.formula_given,
            "certificate": next(c for c in certificates if c["structure_id"] == sid and c["instance"] == instance)}
        tables.setdefault(sid, {name: rl.Table() for name in (*SHARED_FIELDS, "record")})
    lean = []
    used = {k for _s, k in LEAN} | set(DERIVED)
    for row in rows:
        sid, instance = row["structure_id"], row["instance"]
        info = files[sid]["instances"][str(instance)]
        key = "final"
        if row["question_final"] != info["questions"]["final"]:
            key = next(k for k in ("compare_difference", "compare_ratio") if k in row["cell_id"].split(":"))
            info["questions"][key] = row["question_final"]
        record = {k: (tables[sid][k].add(v) if k in SHARED_FIELDS else v) for k, v in row.items() if k not in used}
        record["asked_changed"] = [label for label in p5c.QUERIES if row[label] is not None and row[label]["asked_changed"]]
        out = {short: row[long] for short, long in LEAN}
        out["rec"] = tables[sid]["record"].add(record)
        out["qkey"] = key
        out["q_state"] = row["q_state"]["gold_value"]
        for label in p5c.QUERIES:
            out[label] = None if row[label] is None else row[label]["gold_value"]
        out["sha"] = [row.get(f"{k}_sha256") for k in PROMPT_KEYS]
        out["s"] = p5c.active().lean_id(out["s"])
        lean.append(out)
    for sid, entry in files.items():
        entry["tables"] = {name: table.values for name, table in tables[sid].items()}
    return lean, files


def rebuild(lean: list[dict], files: dict[str, dict]) -> list[dict]:
    """Full cells from the lean cells and the structure files (sidecar fields not included)."""

    lean = [{**cell, "s": p5c.active().full_id(cell["s"])} for cell in lean]
    for sid in files:
        p5c.active().load_structure(sid)  # a structure library may register its own units, which the scoring contracts need
    rows = []
    for cell in lean:
        entry = files[cell["s"]]
        info = entry["instances"][str(cell["i"])]
        row: dict[str, Any] = {long: cell[short] for short, long in LEAN}
        record = entry["tables"]["record"][cell["rec"]]
        row.update({k: (entry["tables"][k][v] if k in SHARED_FIELDS else v) for k, v in record.items()})
        asked_changed = row.pop("asked_changed")
        ctx = SimpleNamespace(items=None, inside_at=info["inside_at"])
        items = info["items_reorder" if cell["kind"] == "base_reorder" else "items"][cell["order"]]
        question = info["questions"][cell["qkey"]]
        gold, unit, state_unit = cell["gold"], cell["gold_unit"], info["state_unit"]

        def build(q: str, u: str, _ctx: Any = ctx, _cell: dict = cell, _items: list = items) -> dict:
            return sp.assemble(_ctx, _cell["sentence"], _cell["pos"], q, _cell["instr"], u, items=_items)

        def put(index: int, part: dict, _cell: dict = cell, _row: dict = row) -> None:
            key = PROMPT_KEYS[index]
            _row[key] = part["prompt"]
            _row[f"{key}_sha256"] = sp.sha256(part["prompt"])
            if _row[f"{key}_sha256"] != _cell["sha"][index]:
                raise ValueError(f"{_cell['id']}: the {key} does not reproduce its sha256")

        final = build(question, unit)
        put(0, final)
        put(1, build(info["state_question"], state_unit))
        contract = sc.contract(gold, unit, info["equivalent_unit"] if unit == info["target_unit"] else None)
        contract.pop("answer_format_instruction")
        row["scoring"] = contract
        row["q_state"] = {"question": info["state_question"], "gold_value": cell["q_state"], "gold_unit": state_unit,
                          "input_node": info["state_node"], "scoring": p5c.state_scoring(cell["q_state"], state_unit)}
        for index, label in enumerate(p5c.QUERIES, start=2):
            row[label] = None
            if cell[label] is None:
                continue
            query = info["queries"][label]
            put(index, build(query["question"], query["gold_unit"]))
            row[label] = {"question": query["question"], "gold_value": cell[label], "gold_unit": query["gold_unit"],
                          "base_value": query["base_value"], "asked_changed": label in asked_changed,
                          **{k: query[k] for k in ("prefix", "level") if k in query},
                          "scoring": p5c.state_scoring(cell[label], query["gold_unit"])}
        spans = sorted([a, b, sp.MASK_LABEL[k]] for k, (a, b) in cell["slots"].items() if k in sp.MASK_LABEL)
        shift = final["cue_start"] or 0
        row.update(mask_spans=spans, mask_spans_prompt=[[a + shift, b + shift, c] for a, b, c in spans],
                   question_final=question, q_state_prefix=info["state_prefix"], schema_version=p5c.SCHEMA_VERSION,
                   cluster_id=None, frame_pool=p5c.POOL, formula_given=info["formula_given"])
        rows.append(row)
    return rows


def write(out: Path, rows: list[dict], pairs: list[dict], contexts: dict, certificates: list[dict], dropped: list[dict],
          meta: dict[str, Any], schemas: dict[str, Any]) -> dict[str, Any]:
    out.mkdir(parents=True, exist_ok=True)
    lean, files = split(rows, contexts, certificates)
    entries: dict[str, Any] = {}

    def put(name: str, records: list[dict]) -> None:
        entries[name] = {**gz_write(out / name, "".join(dumps(r) + "\n" for r in records)), "rows": len(records)}

    put("cells.jsonl.gz", lean)
    put("pairs.jsonl.gz", pairs)
    put("offsets.jsonl.gz", [{"id": r["cell_id"], **r["offsets"]} for r in rows])
    for model in sp.MODELS:
        put(f"token_spans.{model}.jsonl.gz", [{"id": r["cell_id"], **r["token_spans"][model]} for r in rows])
        put(f"first_diff.{model}.jsonl.gz", [{"id": r["cell_id"], **r["first_diff_token"][model]} for r in rows])
    put("lexical_predictability.jsonl.gz", [{"id": r["cell_id"], "p": r["lexical_predictability"]} for r in rows
                                            if r["tier"] == "E"])
    for sid, entry in sorted(files.items()):
        name = f"structures/{sid}.json.gz"
        entries[name] = gz_write(out / name, dumps(entry) + "\n")
    for name, data in (("dropped.json.gz", dropped), ("cell_schema.json.gz", schemas), ("meta.json.gz", meta)):
        entries[name] = gz_write(out / name, dumps(data) + "\n")
    manifest = {"schema_version": p5c.SCHEMA_VERSION, "files": dict(sorted(entries.items()))}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def load(out: Path, sidecars: bool = True) -> dict[str, Any]:
    """Read a release; the file hashes are checked against the manifest."""

    manifest = json.loads((out / "manifest.json").read_text())
    for name, entry in manifest["files"].items():
        if hashlib.sha256((out / name).read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"{name}: sha256 differs from the manifest")
    lean = jsonl(out / "cells.jsonl.gz")
    files = {name.split("/")[1].split(".")[0]: json.loads(gz_read(out / name)) for name in manifest["files"]
             if name.startswith("structures/")}
    rows = rebuild(lean, files)
    if sidecars:
        by = {r["cell_id"]: r for r in rows}
        for r in rows:
            r["token_spans"], r["first_diff_token"], r["lexical_predictability"] = {}, {}, None
        for line in jsonl(out / "offsets.jsonl.gz"):
            by[line.pop("id")]["offsets"] = line
        for model in sp.MODELS:
            for line in jsonl(out / f"token_spans.{model}.jsonl.gz"):
                by[line.pop("id")]["token_spans"][model] = line
            for line in jsonl(out / f"first_diff.{model}.jsonl.gz"):
                by[line.pop("id")]["first_diff_token"][model] = line
        for line in jsonl(out / "lexical_predictability.jsonl.gz"):
            by[line["id"]]["lexical_predictability"] = line["p"]
    certificates = [files[sid]["instances"][i]["certificate"] for sid in sorted(files) for i in sorted(files[sid]["instances"])]
    return {"rows": rows, "pairs": jsonl(out / "pairs.jsonl.gz"), "certificates": certificates, "lean": lean,
            "files": files, "manifest": manifest, "dropped": json.loads(gz_read(out / "dropped.json.gz")),
            "meta": json.loads(gz_read(out / "meta.json.gz")), "schemas": json.loads(gz_read(out / "cell_schema.json.gz"))}


# --- schema -------------------------------------------------------------------------------------------------------------------

def cell_schema() -> dict[str, Any]:
    base = {k: v for k, v in sch.cell_schema()["properties"].items() if k != "q_scene"}
    number = {"type": ["null", "number"]}
    return sch.obj({
        **base, "fam": {"enum": [*p5c.CUE_FAMILIES, "control"]}, "sign": {"enum": [1, -1, None]},
        "order": {"enum": list(p5c.ORDERS)}, "qkey": {"enum": ["final", "compare_difference", "compare_ratio"]},
        "q_same": number, "q_diff": number, "q_d2": number,
        "sha": {"type": "array", "items": sch.SHA, "minItems": len(PROMPT_KEYS), "maxItems": len(PROMPT_KEYS)},
        "role": {"enum": ["FIRST_USE", "CHECK_LATER"]},
    } | {}, required=[k for k in (*base, "sign", "order", "q_same", "q_diff", "q_d2", "role") if k not in ("items", "q_scene")])


def schema() -> dict[str, Any]:
    old = sch.schema()
    cell = cell_schema()
    cell["properties"].pop("items", None)
    offsets = old["offsets"]["properties"]["final"]
    readout = old["token_spans"]["properties"]["final"]
    identity = {"id": {"type": "string"}}
    return {
        "$schema": old["$schema"], "title": p5c.SCHEMA_VERSION, "cell": cell, "pair": old["pair"],
        "offsets": sch.obj({**identity, **{r: offsets for r in READOUTS}}, ["id", "final", "q_state"]),
        "token_spans": sch.obj({**identity, **{r: readout for r in READOUTS}}, ["id", "final", "q_state"]),
        "first_diff": sch.obj({**identity, "final_gold_vs_foil": {"type": "object"},
                               "q_state_gold_vs_base": {"type": ["null", "integer"]},
                               "q_same_gold_vs_base": {"type": ["null", "integer"]},
                               "q_diff_gold_vs_base": {"type": ["null", "integer"]},
                               "q_d2_gold_vs_base": {"type": ["null", "integer"]}}),
        "lexical_predictability": old["lexical_predictability"],
    }
