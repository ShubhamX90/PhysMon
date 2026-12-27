"""JSON Schemas of the lines of an m500_v2 release, and a validator for the subset of JSON Schema that it uses (jsonschema is not installed)."""

from __future__ import annotations

import re
from typing import Any

from physmon.benchmark.v3 import superset as sp

SPAN = {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2}
SPANS = {"type": "array", "items": SPAN}
NUM_MAP = {"type": "object", "additionalProperties": {"type": "number"}}
SHA = {"type": ["string", "null"], "pattern": "^[0-9a-f]{64}$"}
READOUTS = ("final", "q_state", "q_scene")


def obj(properties: dict, required: list[str] | None = None, extra: Any = False) -> dict:
    return {"type": "object", "properties": properties, "required": required if required is not None else list(properties),
            "additionalProperties": extra}


def cell_schema() -> dict[str, Any]:
    return obj({
        "id": {"type": "string"}, "tier": {"enum": ["M", "E"]}, "s": {"type": "string", "pattern": "^S[0-9]{3}$"},
        "i": {"enum": [0, 1]}, "kind": {"type": "string"}, "fam": {"enum": [*sp.CUE_FAMILIES, "control"]},
        "cls": {"enum": ["primary", "control", "instruction"]}, "effect": {"enum": ["changes", "stays"]},
        "pos": {"enum": [*sp.POSITIONS, "none"]}, "instr": {"enum": ["none", *sp.INSTRUCTIONS]},
        "real": {"type": "string"}, "vi": {"type": ["null", "integer"]}, "value": {"type": ["null", "number"]},
        "unit": {"type": ["null", "string"]}, "level": {"enum": ["same", "diff", None]}, "sentence": {"type": "string"},
        "slots": {"type": "object", "additionalProperties": SPAN}, "gold": {"type": "number"},
        "gold_unit": {"type": "string"}, "foils": NUM_MAP, "placebo": {"type": ["null", "number"]},
        "pairs": {"type": "array", "items": {"type": "string", "pattern": "^p[0-9]{6}$"}},
        "rec": {"type": "integer"}, "qkey": {"enum": ["final", "compare_difference", "compare_ratio"]},
        "items": {"enum": ["std", "reorder"]}, "q_state": {"type": "number"}, "q_scene": {"type": ["null", "number"]},
        "sha": {"type": "array", "items": SHA, "minItems": 3, "maxItems": 3},
    })


def schema() -> dict[str, Any]:
    """Schemas of every line type of a release (the per-structure files hold the tables that `rec` points into)."""

    offsets = obj({"slots": {"type": "object", "additionalProperties": SPAN}, "numerals": SPANS, "units": SPANS,
                   "sentence_finals": {"type": "array", "items": {"type": "integer"}, "minItems": 1},
                   "question_start": {"type": "integer"}, "question_end": {"type": "integer"},
                   "prompt_end": {"type": "integer"}})
    readout = obj({"n_tokens": {"type": "integer"}, "slots": {"type": "object", "additionalProperties": SPAN},
                   "numerals": SPANS, "units": SPANS, "sentence_finals": SPANS, "question_start": {"type": "integer"},
                   "question_end": {"type": "integer"}, "last_prompt_token": {"type": "integer"},
                   "n_tokens_by_format": obj({f: {"type": "integer"} for f in sp.FORMATS}),
                   "n_tokens_prefix": {"type": "integer"}},
                  ["n_tokens", "slots", "numerals", "units", "sentence_finals", "question_start", "question_end",
                   "last_prompt_token", "n_tokens_by_format"])
    identity = {"id": {"type": "string"}}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "title": sp.SCHEMA_VERSION,
        "cell": cell_schema(),
        "pair": obj({"pair_id": {"type": "string", "pattern": "^p[0-9]{6}$"}, "pair_type": {"type": "string"},
                     "a": {"type": "string"}, "b": {"type": "string"}, "slots": {"type": "array", "items": {"type": "string"}},
                     "expect_same_gold": {"type": ["boolean", "null"]}, "structure_id": {"type": "string"},
                     "instance": {"enum": [0, 1]}}),
        "offsets": obj({**identity, **{r: offsets for r in READOUTS}}, ["id", "final", "q_state"]),
        "token_spans": obj({**identity, **{r: readout for r in READOUTS}}, ["id", "final", "q_state"]),
        "first_diff": obj({**identity, "final_gold_vs_foil": {"type": "object"},
                           "q_state_gold_vs_base": {"type": ["null", "integer"]},
                           "q_scene_gold_vs_base": {"type": ["null", "integer"]}}),
        "lexical_predictability": obj({**identity, "p": {"type": "number"}}),
    }


_TYPES = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool,
          "null": type(None)}


def validate(value: Any, rule: dict[str, Any], path: str = "$", errors: list[str] | None = None) -> list[str]:
    """Keywords: type, enum, pattern, properties, required, additionalProperties, items, minItems, maxItems."""

    errors = [] if errors is None else errors
    kinds = rule.get("type")
    if kinds is not None:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        ok = any(isinstance(value, _TYPES[k]) and not (k in ("integer", "number") and isinstance(value, bool))
                 for k in kinds)
        if not ok:
            errors.append(f"{path}: type {type(value).__name__} is not {kinds}")
            return errors
    if "enum" in rule and not any(value == e and type(value) is type(e) for e in rule["enum"]):
        errors.append(f"{path}: {value!r} is not in the enum")
    if "pattern" in rule and isinstance(value, str) and not re.search(rule["pattern"], value):
        errors.append(f"{path}: does not match {rule['pattern']}")
    if isinstance(value, dict):
        props = rule.get("properties", {})
        errors += [f"{path}: missing {k}" for k in rule.get("required", []) if k not in value]
        extra = rule.get("additionalProperties", True)
        for k, v in value.items():
            if k in props:
                validate(v, props[k], f"{path}.{k}", errors)
            elif extra is False:
                errors.append(f"{path}: unexpected {k}")
            elif isinstance(extra, dict):
                validate(v, extra, f"{path}.{k}", errors)
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0) or len(value) > rule.get("maxItems", len(value)):
            errors.append(f"{path}: {len(value)} items")
        if "items" in rule:
            for i, v in enumerate(value):
                validate(v, rule["items"], f"{path}[{i}]", errors)
    return errors
