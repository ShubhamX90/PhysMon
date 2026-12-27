"""The m500_v2 cell release: lean cells, sidecars keyed by cell id, per-structure files and a manifest.

`write` splits fully built cells into these files and `load` puts them together again; the builder checks that the loaded cells
equal the built ones. Every file is written with a fixed order and a zero gzip time stamp, so that a rebuild is byte-identical.

    cells.jsonl.gz                    identity, factors, cue sentence and slots, golds, foils, placebo, pair ids, prompt sha256
    pairs.jsonl.gz                    pair id, type, the two cells, declared slots
    offsets.jsonl.gz                  character offsets per readout
    token_spans.<model>.jsonl.gz      token spans per readout
    first_diff.<model>.jsonl.gz       first differing numeric token per foil
    lexical_predictability.jsonl.gz   tier-E out-of-fold probability
    structures/<id>.json.gz           base sentences, questions, certificates, and tables of gold traces, premises and other
                                      per-record fields that many cells share
    manifest.json                     sha256, size and row count of every file
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp

SHARED_FIELDS = ("gold_trace", "premises", "foils_by_value", "confounded", "confounded_by_value", "similarity", "provenance",
                 "certificate_physics", "frame", "regime_checks")
LEAN = (("id", "cell_id"), ("tier", "tier"), ("s", "structure_id"), ("i", "instance"), ("kind", "kind"),
        ("fam", "kind_family"), ("cls", "cell_class"), ("effect", "expected_effect"), ("pos", "position"),
        ("instr", "instruction"), ("real", "realization_id"), ("vi", "value_index"), ("value", "value"), ("unit", "unit"),
        ("level", "scene_level"), ("sentence", "sentence"), ("slots", "slot_spans"), ("gold", "gold_value"),
        ("gold_unit", "gold_unit"), ("foils", "foils"), ("placebo", "placebo"), ("pairs", "pair_ids"))
DERIVED = ("prompt", "prompt_q_state", "prompt_q_scene", "prompt_sha256", "prompt_q_state_sha256", "prompt_q_scene_sha256",
           "offsets", "token_spans", "first_diff_token", "lexical_predictability", "mask_spans", "mask_spans_prompt",
           "scoring", "q_state", "q_scene", "question_final", "q_state_prefix", "schema_version", "cluster_id", "frame_pool",
           "scene_order", "formula_given")


def dumps(data: object) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def gz_write(path: Path, text: str) -> dict[str, Any]:
    raw = text.encode("utf-8")
    buffer = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buffer, mtime=0, compresslevel=6) as fh:
        fh.write(raw)
    data = buffer.getvalue()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "uncompressed_bytes": len(raw)}


def gz_read(path: Path) -> str:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return fh.read()


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in gz_read(path).split("\n") if line]


class Table:
    """Deduplicated values in first-seen order."""

    def __init__(self) -> None:
        self.values: list[Any] = []
        self.index: dict[str, int] = {}

    def add(self, value: Any) -> int:
        key = dumps(value)
        if key not in self.index:
            self.index[key] = len(self.values)
            self.values.append(value)
        return self.index[key]


def question_key(row: dict[str, Any]) -> str:
    return row["kind"].removeprefix("no_cue") if row["kind"] in ("compare_difference", "compare_ratio") else \
        next((k for k in ("compare_difference", "compare_ratio") if row["cell_id"].endswith(f":no_cue:{k}")), "final")


def items_key(row: dict[str, Any]) -> str:
    return "reorder" if row["kind"] == "base_reorder" else "std"


def split(rows: list[dict], contexts: dict, certificates: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    """(lean cells, structure files)."""

    files: dict[str, dict] = {}
    tables: dict[str, dict[str, Table]] = {}
    for (sid, instance), ctx in contexts.items():
        entry = files.setdefault(sid, {"structure_id": sid, "instances": {}})
        i, j = ctx.sd.reorder
        a, b = ctx.context_sentences[i], ctx.context_sentences[j]
        entry["instances"][str(instance)] = {
            "items": ctx.items, "items_reorder": [b if s == a else a if s == b else s for s in ctx.items],
            "inside_at": ctx.inside_at, "scene_order": ctx.scene_order, "questions": {"final": ctx.question},
            "state_question": ctx.sd.state_question, "state_prefix": ctx.sd.state_prefix, "state_unit": ctx.unit,
            "state_node": ctx.input_name, "state_base": ctx.x, "scene_base": ctx.scene_base,
            "scene_questions": {level: ctx.sd.scene_question.format(obj=ctx.scene_refs[level]) for level in sp.LEVELS},
            "target_unit": ctx.target_unit, "equivalent_unit": ctx.equivalent, "formula_given": ctx.spec.formula_given,
            "certificate": next(c for c in certificates if c["structure_id"] == sid and c["instance"] == instance)}
        tables.setdefault(sid, {name: Table() for name in (*SHARED_FIELDS, "record")})
    lean = []
    for row in rows:
        sid, instance = row["structure_id"], row["instance"]
        info = files[sid]["instances"][str(instance)]
        key = question_key(row)
        if key != "final":
            info["questions"][key] = row["question_final"]
        used = {k for _s, k in LEAN} | set(DERIVED)
        record = {k: (tables[sid][k].add(v) if k in SHARED_FIELDS else v) for k, v in row.items() if k not in used}
        out = {short: row[long] for short, long in LEAN}
        out["rec"] = tables[sid]["record"].add(record)
        out["qkey"] = key
        out["items"] = items_key(row)
        out["q_state"] = row["q_state"]["gold_value"]
        out["q_scene"] = None if row["q_scene"] is None else row["q_scene"]["gold_value"]
        out["sha"] = [row["prompt_sha256"], row["prompt_q_state_sha256"], row.get("prompt_q_scene_sha256")]
        lean.append(out)
    for sid, entry in files.items():
        entry["tables"] = {name: table.values for name, table in tables[sid].items()}
    return lean, files


def rebuild(lean: list[dict], files: dict[str, dict]) -> list[dict]:
    """Full cells from the lean cells and the structure files (sidecar fields not included)."""

    for sid in files:
        p4.structure_of(sid)  # a structure library may register its own units, which the scoring contracts need
    rows = []
    for cell in lean:
        entry = files[cell["s"]]
        info = entry["instances"][str(cell["i"])]
        row: dict[str, Any] = {long: cell[short] for short, long in LEAN}
        record = entry["tables"]["record"][cell["rec"]]
        row.update({k: (entry["tables"][k][v] if k in SHARED_FIELDS else v) for k, v in record.items()})
        ctx = SimpleNamespace(items=info["items"], inside_at=info["inside_at"])
        items = info["items_reorder"] if cell["items"] == "reorder" else info["items"]
        question = info["questions"][cell["qkey"]]
        gold, unit = cell["gold"], cell["gold_unit"]
        state_unit = info["state_unit"]

        def build(q: str, u: str, _ctx: Any = ctx, _cell: dict = cell, _items: list = items) -> dict:
            return sp.assemble(_ctx, _cell["sentence"], _cell["pos"], q, _cell["instr"], u, items=_items)

        final, state = build(question, unit), build(info["state_question"], state_unit)
        row["prompt"], row["prompt_q_state"] = final["prompt"], state["prompt"]
        row["prompt_sha256"], row["prompt_q_state_sha256"] = sp.sha256(final["prompt"]), sp.sha256(state["prompt"])
        if [row["prompt_sha256"], row["prompt_q_state_sha256"]] != cell["sha"][:2]:
            raise ValueError(f"{cell['id']}: a prompt does not reproduce its sha256")
        contract = sc.contract(gold, unit, info["equivalent_unit"] if unit == info["target_unit"] else None)
        contract.pop("answer_format_instruction")
        row["scoring"] = contract
        row["q_state"] = {"question": info["state_question"], "gold_value": cell["q_state"], "gold_unit": state_unit,
                          "input_node": info["state_node"], "scoring": state_scoring(cell["q_state"], state_unit)}
        row["q_scene"] = None
        if cell["q_scene"] is not None:
            level = cell["level"]
            part = build(info["scene_questions"][level], state_unit)
            row["prompt_q_scene"], row["prompt_q_scene_sha256"] = part["prompt"], sp.sha256(part["prompt"])
            if row["prompt_q_scene_sha256"] != cell["sha"][2]:
                raise ValueError(f"{cell['id']}: the Q_scene prompt does not reproduce its sha256")
            row["q_scene"] = {"question": info["scene_questions"][level], "gold_value": cell["q_scene"],
                              "gold_unit": state_unit, "level": level, "base_value": info["scene_base"][level]}
        spans = sorted([a, b, sp.MASK_LABEL[k]] for k, (a, b) in cell["slots"].items() if k in sp.MASK_LABEL)
        shift = final["cue_start"] or 0
        row.update(mask_spans=spans, mask_spans_prompt=[[a + shift, b + shift, c] for a, b, c in spans],
                   question_final=question, q_state_prefix=info["state_prefix"], schema_version=sp.SCHEMA_VERSION,
                   cluster_id=None, frame_pool=sp.POOL, scene_order=info["scene_order"],
                   formula_given=info["formula_given"])
        rows.append(row)
    return rows


def state_scoring(value: float, unit: str) -> dict[str, Any]:
    contract = sc.contract(value, unit, None)
    contract.pop("answer_format_instruction")
    contract["accepted_units"] = sp.state_units(unit)
    return contract


SIDECARS = ("offsets", "lexical_predictability")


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
    manifest = {"schema_version": sp.SCHEMA_VERSION, "files": dict(sorted(entries.items()))}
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

