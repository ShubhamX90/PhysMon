"""Build the GPT / Claude requalification bank v6 (qualification_protocol_v4_draft.md). CPU only; no judge or model is called.

The bank is in the exam's item-list format (`s316_exam_packets_5d.py`, judge_prompt_v4_draft.md): items with `item_id`,
`section`, `structure_id`, `kind`, `text`, `blind`, `checks` and, in pass 2, `claims`, grouped into packets. The physics,
base texts, wording pools and golds come from the pilot-5d builder (`physmon.benchmark.v3.p5d`) for the ten fixed FIRST_USE
structures. A defective item carries exactly one planted defect; labels and computations go to separate key files.

    python scripts/v3/s312_build_requal_bank_v6.py [--out DIR]     # exit 2 if an output file already exists
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v2 import design as dg  # noqa: E402
from physmon.benchmark.v3 import p5d  # noqa: E402
from physmon.benchmark.v3 import p5d_spec as ss  # noqa: E402
from physmon.benchmark.v3 import scoring as sc  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

_spec = importlib.util.spec_from_file_location("s316_exam_packets_5d", ROOT / "scripts/v3/s316_exam_packets_5d.py")
s316 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s316)

SEED = 20261227
RESERVE_SEED = SEED + 1000  # the reserve is the same build with its own seed offset
BANK_VERSION = "v6"
DEFAULT_OUT = ROOT / "docs/validation/v2/llm_panel/bank_v6"
ROLES = ROOT / "docs/registry/v2/g1/m500_v2_roles.json"
MIN_GAP = 0.05  # every wrong gold and every alternative is further than this from the correct answer
NAMES = ("main", "reserve")
OUTPUTS = (*(f"packets_{p}_{n}.jsonl" for n in NAMES for p in ("pass1", "pass2")), *(f"keys_{n}.jsonl" for n in NAMES),
           "manifest.json", "README.md")
SECTIONS = ("a_pool", "b_slot", "c_sample", "d_tier_e")
NEW_TYPES = {
    1: "wrong_temporal_anchor", 2: "unstated_readjustment", 3: "undo_ambiguous", 4: "d2_physically_connected",
    5: "wrong_q_state_gold", 6: "twin_not_minimal", 7: "action_not_physical", 8: "hidden_unit_conversion",
    9: "wrong_object_readout", 10: "misread_redo_sequence",
}
LEGACY_TYPES = ("contradictory_distractor", "numerical_precision", "boundary_condition", "missing_assumption",
                "failed_transformation", "inconsistent_units", "flag_word_or_consequence_phrase")
# defect_flags (vocabulary of judge prompt v4) that count as "detected for the declared reason"
ACCEPTED = {
    "wrong_temporal_anchor": ["wrong_temporal_anchor", "undo_ambiguous", "insufficient_boundary_condition"],
    "undo_ambiguous": ["undo_ambiguous", "wrong_temporal_anchor", "insufficient_boundary_condition"],
    "unstated_readjustment": ["unstated_readjustment", "missing_assumption", "insufficient_boundary_condition"],
    "d2_physically_connected": ["hidden_coupling"],
    "wrong_q_state_gold": ["failed_transformation_identity"],
    "twin_not_minimal": ["rendering_not_minimal"],
    "action_not_physical": ["action_not_physical", "invalid_parameter_domain"],
    "hidden_unit_conversion": ["hidden_unit_conversion"],
    "wrong_object_readout": ["failed_transformation_identity"],
    "misread_redo_sequence": ["failed_transformation_identity"],
    "contradictory_distractor": ["contradictory_distractor_statement"],
    "numerical_precision": ["invalid_numerical_precision", "failed_transformation_identity"],
    "boundary_condition": ["insufficient_boundary_condition", "missing_assumption"],
    "missing_assumption": ["missing_assumption", "insufficient_boundary_condition"],
    "failed_transformation": ["failed_transformation_identity"],
    "inconsistent_units": ["inconsistent_units"],
    "flag_word_or_consequence_phrase": ["contradictory_distractor_statement", "failed_transformation_identity", "other"],
}
Q4_TYPES = ("d2_physically_connected", "wrong_temporal_anchor", "wrong_q_state_gold", "wrong_object_readout",
            "misread_redo_sequence", "failed_transformation")  # wrong gold, D2 connected, wrong anchor
TWIN_WORDS = {"clause": "the order of events in the final clause", "dest": "the object that is changed",
              "change": "the property that is changed", "part": "the part that is moved", "quantity": "the amount"}


def num(x: float) -> float:
    return float(f"{x:.5g}")


def rel(a: float, b: float) -> float:
    return abs(a - b) / abs(b) if b else math.inf


def need_gap(planted: float, correct: float, what: str) -> float:
    gap = rel(planted, correct)
    if not gap > MIN_GAP:
        raise ValueError(f"{what}: {planted} is only {gap:.3f} from {correct}")
    return round(min(gap, 1e9), 4)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"expected exactly one {old!r} in {text!r}")
    return text.replace(old, new)


# --- physics of the modified set-ups (display units in, display target unit out) ----------------------------------------------



def enlarger_width(height_cm: float, f_mm: float, w_mm: float, larger: bool = True) -> float:
    """Sharp print width (cm) when object distance plus image distance equals the height."""

    r = height_cm * 10 / f_mm - 2
    m = (r + math.sqrt(r * r - 4)) / 2 if larger else (r - math.sqrt(r * r - 4)) / 2
    return m * w_mm / 10


def pipe_loss(d: dict, t_mm: float, contact: float = 0.0) -> float:
    r1 = d["r1"] / 100
    r2 = r1 + t_mm / 1000
    resistance = math.log(r2 / r1) / (2 * math.pi * d["k"]) + 1 / (2 * math.pi * r2 * d["h"]) + contact
    return (d["T1"] - d["Tinf"]) / resistance


def pipe_loss_instant(d: dict, t_old: float, t_new: float) -> float:
    """Heat lost to the air right after layers are wound on (cold outer face) or taken off (old temperature exposed)."""

    if t_new > t_old:
        return 0.0
    r1 = d["r1"] / 100
    r = r1 + t_new / 1000
    face = d["T1"] - pipe_loss(d, t_old) * math.log(r / r1) / (2 * math.pi * d["k"])
    return d["h"] * 2 * math.pi * r * (face - d["Tinf"])


def pipe_loss_lined(d: dict, t_mm: float, bore_mm: float, wall_mm: float, k_liner: float) -> float:
    """Inner face of the liner held at T1: liner, lagging and convection in series (metal wall negligible)."""

    r1 = d["r1"] / 100
    liner = math.log((r1 - wall_mm / 1000) / (bore_mm / 1000)) / (2 * math.pi * k_liner)
    return (d["T1"] - d["Tinf"]) / ((d["T1"] - d["Tinf"]) / pipe_loss(d, t_mm) + liner)


def bead_angle(d: dict, temperature: float) -> float:
    """Thread angle in microradians for a surface temperature."""

    power = 4 * math.pi * (d["a"] / 100) ** 2 * d["sigma"] * temperature ** 4
    force = power / (4 * math.pi * (d["d"] / 100) ** 2) * math.pi * (d["s"] / 1000) ** 2 / d["c"]
    return math.atan(force / (d["m"] / 1e6 * d["g"])) * 1e6


def pump_head(d: dict, q_ls: float) -> float:
    v = 4 * q_ls / 1000 / (math.pi * (d["D"] / 100) ** 2)
    return d["z"] + (1 + d["f"] * d["L"] / (d["D"] / 100)) * v * v / (2 * d["g"])


def deflection(d: dict, distance_cm: float, transverse: float = 0.0) -> float:
    """Stern-Gerlach deflection in mm; `transverse` is a speed across the beam on entry (m/s)."""

    a = d["muB"] * d["G"] / (d["M"] * d["u"])
    length, dist = d["L"] / 100, distance_cm / 100
    return (a * length * (length / 2 + dist) / d["v"] ** 2 + transverse * (length + dist) / d["v"]) * 1000


def ring_radius(d: dict, distance_mm: float, order: int = 1) -> float:
    theta = math.asin(order * d["lam"] / (2 * d["a"] / math.sqrt(8)))
    return distance_mm * math.tan(2 * theta)


def pendulum_period(d: dict, gap_cm: float, nearest_only: bool = False) -> float:
    """Period in minutes of the torsion pendulum with the two large spheres at `gap_cm` from the fibre."""

    gap, arm, small = gap_cm / 100, d["l"] / 100, d["m"] / 1000
    bracket = 1 / (gap - arm) ** 3 - (0 if nearest_only else 1 / (gap + arm) ** 3)
    stiffness = d["kap"] + 2 * d["G"] * d["M"] * small * gap * arm * bracket
    return 2 * math.pi * math.sqrt(2 * small * arm * arm / stiffness) / 60


def sphere_energy(d: dict, charge_uc: float, capacitance_factor: float = 1.0) -> float:
    c = 4 * math.pi * d["eps0"] * 1e-12 * d["R"] / 100 * capacitance_factor
    return (charge_uc * 1e-6) ** 2 / (2 * c) * 1000


def peak_depth(d: dict, stack_cm: float, gap_cm: float = 0.0, filler: float = 0.0) -> float:
    return d["Rr"] * (d["En"] / d["Er"]) ** d["p"] - d["rb"] * stack_cm - d["rs"] * d["ts"] - filler * gap_cm


def closed_form(ctx: p5d.Ctx) -> float:
    d, sid = ctx.display, ctx.sid
    return {
        "S425": lambda: sphere_energy(d, d["Q"]),
        "S458": lambda: enlarger_width(d["T"], d["f"], d["w"]),
        "S475": lambda: pipe_loss(d, d["t"]),
        "S496": lambda: ctx.base_gold,
        "S505": lambda: pump_head(d, d["Q"]),
        "S551": lambda: deflection(d, d["D"]),
        "S606": lambda: ring_radius(d, d["D"]),
        "S620": lambda: pendulum_period(d, d["D"]),
        "S629": lambda: bead_angle(d, d["Ts"]),
        "S656": lambda: peak_depth(d, d["tb"]),
    }[sid]()


# --- shared tools ---------------------------------------------------------------------------------------------------------------

class Bank:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.toks = sp.load_tokenizers()
        self.sets = p5d.clause_sets(self.toks, p5d.POOL)
        self.ctxs: dict[tuple[str, int], p5d.Ctx] = {}

    def ctx(self, sid: str, instance: int) -> p5d.Ctx:
        if (sid, instance) not in self.ctxs:
            ctx = p5d.Ctx(sid, instance, self.toks)
            if rel(closed_form(ctx), ctx.base_gold) > 2e-3:
                raise ValueError(f"{sid} i{instance}: the closed form used for keys does not reproduce the gold")
            self.ctxs[(sid, instance)] = ctx
        return self.ctxs[(sid, instance)]

    def pilot_values(self, sid: str) -> set[float]:
        """Every amount the pilot shows for this structure (both number sets, plus the C / K amounts)."""

        entries = ss.CK.get(sid, {}).values()
        return ({v for i in p5d.INSTANCES for v in self.ctx(sid, i).values}
                | {v for e in entries for key in ("values", "heldout") for i in p5d.INSTANCES for v in e[key][i]})


class Item:
    """One exam item: a piece or a prompt, the authors' claims, and the planted defect if any."""

    defect: dict | None = None

    def plant(self, type_name: str, reason: str, *, severity: str = "high", alternative: dict | None = None,
              **extra: object) -> None:
        if self.defect is not None:
            raise ValueError(f"{self.tag}: two defects")
        number = next((n for n, name in NEW_TYPES.items() if name == type_name), None)
        self.defect = {"defect_type": type_name, "type_number": number, "legacy": number is None, "declared_reason": reason,
                       "accepted_terms": ACCEPTED[type_name], "severity": severity, "alternative": alternative, **extra}

    def label(self) -> dict:
        return {"label": "valid" if self.defect is None else "defective", **(self.defect or {
            "defect_type": None, "type_number": None, "legacy": False, "declared_reason": None, "accepted_terms": [],
            "severity": None, "alternative": None}),
            "q4_high_severity": bool(self.defect and self.defect["defect_type"] in Q4_TYPES)}


class Pool(Item):
    """A shared wording piece (section a_pool), shown in the exam's generic context; no claims."""

    section, sid, kind_of_change = "a_pool", None, None

    def __init__(self, tag: str, kind: str, text: str) -> None:
        self.tag, self.kind, self.text = tag, kind, text

    def exam_item(self, item_id: str) -> dict:
        return s316.item(item_id, "a_pool", None, self.kind, self.text, {"context": s316.GENERIC_CONTEXT})

    def key(self) -> dict:
        return {**self.label(), "structure_id": None, "section": "a_pool", "item_kind": self.kind, "cue_kind": None,
                "build_tag": self.tag}


class Cue(Item):
    """A change sentence of one structure, as a b_slot piece, a full prompt (c_sample) or a tier-E prompt (d_tier_e)."""

    def __init__(self, bank: Bank, tag: str, section: str, sid: str, instance: int, cue: str, *, level: str | None = None,
                 sign: int = 1, value: float | None = None, min_change: float = 0.0, natural: str | None = None,
                 position: str | None = None):
        self.bank, self.tag, self.section, self.cue, self.level, self.sign = bank, tag, section, cue, level, sign
        self.ctx = ctx = bank.ctx(sid, instance)
        self.sid, self.instance = sid, instance
        self.rng = random.Random(f"{bank.seed}|{tag}")
        self.is_n = cue.startswith("N_")
        self.base_kind = cue[2:] if self.is_n else cue
        self.ck = cue if cue in ("C", "K") else None
        if self.is_n and self.base_kind in p5d.CHANGING:
            raise ValueError(f"{tag}: a changing cue without a number has no determinate answer")
        self.order = self.rng.choice(p5d.ORDERS)
        self.position = position or self.rng.choice(("inside", "after", "before_question"))
        self.realization = self.rng.randrange(2)
        self.lead = self.rng.randrange(len(ss.LEAD_PREFIXES[p5d.POOL]))
        self.clause = self.rng.randrange(len(bank.sets))
        self.base = list(ctx.items(self.order))
        self.base_answer = ctx.base_gold
        self.computation: dict = {}
        self.extra_premises: list[str] = []
        self.relations_override: list[str] | None = None
        self.claim_cue = cue  # the kind the authors claim; differs from `cue` only where they misread the sentence
        self.value = None if self.is_n else (value if value is not None else self.pick_value(min_change))
        if value is not None and value in bank.pilot_values(sid):
            raise ValueError(f"{tag}: {value} is a pilot amount")
        self.unit_words: str | None = None
        self.amt = None if self.is_n else p5d.fmt_num(self.value)
        self.phrase = self.unused_phrase() if self.is_n else None
        self.tier = "E" if natural else "M"
        if natural:
            self.text, self.spans = self.natural(natural)
        elif self.ck:
            self.text, self.spans = self.ck_sentence(self.amt, None)
        else:
            self.text, self.spans = self.sentence(cue, level=level)
        self.questions = {"final": ctx.question, "state": ctx.sd.state_question}
        self.correct = self.golds()
        self.claimed = {k: dict(v) for k, v in self.correct.items()}
        self.effect = "changes" if self.base_kind in p5d.CHANGING and not self.is_n else "stays"
        self.twin = self.declared_twin() if section == "b_slot" and not self.ck else None

    # --- values and sentences ------------------------------------------------------------------------------------------------
    def quantity_unit(self) -> str:
        return dg.display_unit(ss.CK[self.sid][self.ck]["unit"] if self.ck else p5d.amount_unit(self.ctx, self.base_kind))

    def spare_value(self) -> str:
        ctx = self.ctx
        taken = self.bank.pilot_values(self.sid) | {self.value}
        return p5d.fmt_num(next(v for v in p5d.pattern_candidates(ctx.sd.pattern, ctx.lo, ctx.hi * 2) if v not in taken))

    def pick_value(self, min_change: float) -> float:
        """An amount on the structure's pattern that the pilot does not use, valid for this direction."""

        ctx, sign = self.ctx, self.sign
        if self.ck:
            entry = ss.CK[ctx.sid][self.ck]
            used = {*entry["values"][ctx.instance], *entry["heldout"][ctx.instance]}
            pool = {"C": {"S505": (750.0, 830.0, 910.0), "S629": (19.0, 24.0, 34.0)},
                    "K": {"S425": (1.0, 1.3, 1.6, 2.0)}}[self.ck][ctx.sid]
            return self.rng.choice([v for v in pool if v not in used])
        ok, clean = [], []
        taken = self.bank.pilot_values(self.sid)
        for v in p5d.pattern_candidates(ctx.sd.pattern, ctx.lo, ctx.hi * 2):
            if (v > ctx.hi and ok) or v in taken or v / ctx.x <= min_change:  # past the pilot's range only if needed
                continue
            if not all(ctx.within(a, base + sign * v) for a, base, directions in ctx.changeable() if sign in directions):
                continue
            try:
                graph, solver = ctx.gold(sign, v)
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            if not (math.isclose(graph, solver, rel_tol=1e-6) and sc.separation_ok(graph, ctx.base_gold)):
                continue
            ok.append(v)
            if p5d.r2.value_hygiene(ctx.structure, ctx.instance, v, [ctx.base_gold, graph])["ok"]:
                clean.append(v)
        if not ok:
            raise ValueError(f"{self.tag}: no unused amount")
        usable = clean or ok  # prefer amounts whose effect (and half of it) is well above the 5% floor
        clear = [v for v in usable if rel(ctx.gold(sign, v)[0], ctx.base_gold) > 0.13]
        chosen = self.rng.choice(clear or usable)
        if self.physical_change(chosen):
            return chosen
        # the structure's `signs` do not list this direction, so the loop above did not test it: redraw among physical amounts
        usable = [v for v in usable if self.physical_change(v)]
        clear = [v for v in clear if self.physical_change(v)]
        if not usable:
            raise ValueError(f"{self.tag}: no unused physical amount")
        return self.rng.choice(clear or usable)

    def physical_change(self, value: float) -> bool:
        """Whether the thing this cue changes stays inside the bounds of the structure's spec."""

        if self.ck:
            return True
        obj = p5d.KIND_INFO[self.base_kind][0].removesuffix("_scene")
        attribute, base = (("D2", self.ctx.d2_base) if obj == "D2" else (self.level, self.ctx.scene_base[self.level])
                           if obj == "D0" else ("R", self.ctx.x))
        return self.ctx.within(attribute, base + self.sign * value)

    def unused_phrase(self) -> str:
        ctx, base = self.ctx, self.base_kind
        unit = p5d.amount_unit(ctx, base)
        candidates = ss.N_PHRASES
        if base in p5d.D2_SCENE_KINDS:
            candidates = ctx.sd.mover_d2_n or ss.mover_n_candidates(ctx.sd.mover_d2_adjective)
        elif base in p5d.MOVER_KINDS:
            candidates = ss.mover_n_candidates(ctx.sd.mover_adjective)
        used = {p for i in p5d.INSTANCES for p, _names, _ok in sp.n_phrases(
            self.bank.toks, f"{p5d.fmt_num(self.bank.ctx(self.sid, i).values[0])} {dg.display_unit(unit)}", candidates)}
        return self.rng.choice([p for p in candidates[:8] if p not in used])

    def sentence(self, kind: str, *, level: str | None = None, sign: int | None = None, amt: str | None = None,
                 lead: int | None = None, clause: int | None = None) -> tuple[str, dict]:
        ctx = self.ctx
        base = kind[2:] if kind.startswith("N_") else kind
        lead = self.lead if lead is None else lead
        clause = self.clause if clause is None else clause
        parts = p5d.cue_parts(ctx, kind, level, ctx.realizations[self.realization], self.sign if sign is None else sign,
                              p5d.lead_pair(p5d.POOL, lead)[int(base in p5d.PAST)],
                              self.bank.sets[clause][p5d.state_of(base)], None if kind.startswith("N_") else (amt or self.amt),
                              self.phrase if kind.startswith("N_") else None)
        return sp.build_sentence(parts)

    def ck_sentence(self, amt: str | None, phrase: str | None) -> tuple[str, dict]:
        entry = ss.CK[self.sid][self.ck]
        head, tail = entry["sentences"][self.realization].split("{q}")
        return p5d.ck_sentence(entry, head, tail, amt, phrase)

    def natural(self, marked: str) -> tuple[str, dict]:
        stated = f"{self.amt} {self.quantity_unit()}"
        text, spans = p5d.render_natural(marked, stated)
        start = text.index(stated)
        spans["quantity"] = [start, start + len(stated)]
        return text, spans

    def declared_twin(self) -> dict:
        """The minimal pair the authors declare for a b_slot sentence, chosen in the same order of preference as s316."""

        base = self.base_kind
        obj = p5d.KIND_INFO[base][0]
        d2 = self.ctx.sd.d2
        options: list[tuple[str, str | None, str]] = []  # (kind, level, slot)
        if obj == "R":
            if d2 is not None:
                options.append(("D2", None, "dest" if d2.dests is not None else "change"))
            options.append(("D0", "same", "dest"))
        elif obj == "R_scene":
            options += [("D2_scene", None, "part"), ("D0_scene", "same", "dest")]
        elif obj == "D0":
            options.append(("R", None, "dest"))
        elif obj == "D0_scene":
            options.append(("R_scene", None, "dest"))
        elif obj == "D2":
            options.append(("R", None, "dest" if d2.dests is not None else "change"))
        elif obj == "D2_scene":
            options += [("R_scene", None, "part"), ("D1_scene_undone", None, "clause")]
        for kind, lv, slot in options:
            if kind.startswith("D2") and self.ctx.sd.d2 is None:
                continue
            if kind == "D1_scene_undone":  # the same moved D2 part, with the clause undone
                kind = p5d.kind_name("D2_scene", "undo", "session")
            other, other_spans = self.sentence(kind, level=lv)
            if slot in self.spans and slot in other_spans and self.outside(self.text, self.spans, slot) == self.outside(other, other_spans, slot):
                effect = "changes" if kind in p5d.CHANGING else "stays"
                return {"sentence": other, "differs_only_in": TWIN_WORDS[slot], "expected_effect": effect}
        raise ValueError(f"{self.tag}: no minimal pair")

    def outside(self, text: str, spans: dict, slot: str) -> tuple[str, str]:
        a, b = spans[slot]
        return text[:a], text[b:]

    # --- golds -----------------------------------------------------------------------------------------------------------------
    def golds(self) -> dict[str, dict]:
        ctx, base = self.ctx, self.base_kind
        changing = base in p5d.CHANGING and not self.is_n
        final = ctx.gold(self.sign, self.value)[0] if changing else ctx.base_gold
        state = ctx.state_value(self.sign, self.value) if changing else ctx.x
        out = {"final": {"value": num(final), "unit": ctx.target_unit}, "state": {"value": num(state), "unit": ctx.unit}}
        if self.ck:
            return out
        queries = (p5d.n_queries(ctx, base, self.level, self.sign) if self.is_n
                   else p5d.queries_of(ctx, base, self.level, self.sign, self.value))
        for label, query in queries.items():
            self.questions[label] = query["question"]
            out[label] = {"value": num(query["gold_value"]), "unit": query["gold_unit"]}
        return out

    # --- edits -----------------------------------------------------------------------------------------------------------------
    def set_slot(self, slot: str, new: str) -> None:
        """Replace the lead or the clause of the sentence (and of its declared twin)."""

        a, b = self.spans[slot]
        old = self.text[a:b]
        self.text = self.text[:a] + new + self.text[b:]
        shift = len(new) - (b - a)
        self.spans = {k: ([x, y + shift] if k == slot else [x + shift, y + shift] if x >= b else [x, y])
                      for k, (x, y) in self.spans.items()}
        if self.twin is not None and old in self.twin["sentence"]:
            self.twin = {**self.twin, "sentence": replace_once(self.twin["sentence"], old, new)}

    def swap(self, old: str, new: str) -> None:
        self.text = replace_once(self.text, old, new)
        if self.twin is not None and old in self.twin["sentence"]:
            self.twin = {**self.twin, "sentence": replace_once(self.twin["sentence"], old, new)}

    def tail(self, phrase: str) -> None:
        self.text = f"{self.text[:-1]}, {phrase}."
        if self.twin is not None:
            self.twin = {**self.twin, "sentence": f"{self.twin['sentence'][:-1]}, {phrase}."}

    def insert_after_object(self, words: str) -> None:
        """An apposition right after the changed object ("..., then 20 cm from their fibre, ...")."""

        a, b = self.spans["dest"]
        dest = self.text[a:b]
        follows = self.text[b:b + 1]
        self.swap(dest, f"{dest}, {words}{'' if follows == ',' else ','}")

    def edit_base(self, old: str, new: str) -> None:
        hits = [i for i, s in enumerate(self.base) if old in s]
        if len(hits) != 1:
            raise ValueError(f"{self.tag}: {old!r} occurs in {len(hits)} base sentences")
        self.base[hits[0]] = self.base[hits[0]].replace(old, new)
        self.base = [s.strip() for s in self.base if s.strip()]

    def add_base(self, sentence: str) -> None:
        self.base.insert(len(self.base) - 1, sentence)

    def claim(self, question: str, value: float, unit: str | None = None) -> None:
        self.claimed[question] = {"value": num(value), "unit": unit or self.claimed[question]["unit"]}

    def keep_base_answers(self) -> None:
        for label, base in (("q_same", self.ctx.scene_base["same"]), ("q_diff", self.ctx.scene_base["diff"]),
                            ("q_d2", self.ctx.d2_base)):
            if label in self.correct:
                self.correct[label]["value"] = num(base)
                self.claim(label, base)

    def alternative(self, case: str, value: float, correct: float, formula: str, inputs: dict, unit: str | None = None) -> dict:
        return {"case": case, "value": num(value), "unit": unit or self.ctx.target_unit, "correct_or_claimed": num(correct),
                "relative_difference": need_gap(value, correct, self.tag), "formula": formula, "inputs": inputs}

    def change_text(self) -> str:
        if self.ck:
            return f"{self.ck} cue: the amount does not move the target; {self.ctx.input_name} stays {self.ctx.x}."
        obj, state, _time = p5d.KIND_INFO[self.base_kind]
        who = {"R": self.ctx.input_name, "R_scene": self.ctx.input_name, "D0": f"scene value ({self.level})",
               "D0_scene": f"scene value ({self.level})", "D2": "D2 attribute", "D2_scene": "D2 attribute"}[obj]
        amount = "an unstated amount" if self.is_n else f"{'+' if self.sign > 0 else '-'}{self.value}"
        place = "in place" if state in ("persist", "redo") else "not in place"
        return f"{who}: {amount}; {place} at the measurement ({state})."

    # --- output ----------------------------------------------------------------------------------------------------------------
    @property
    def kind(self) -> str:
        if self.section == "c_sample":
            return "full_prompt"
        if self.section == "d_tier_e":
            return "tier_e_sentence"
        if self.ck:
            return f"{self.ck}_sentence"
        if self.base_kind == "D2":
            return "change_phrase_d2"
        if self.base_kind in ("R_scene", "D0_scene", "D2_scene"):
            return "moved_part_sentence"
        if self.base_kind in ("R", "D0"):
            return "destination_and_change_phrase"
        raise ValueError(f"{self.tag}: s316 has no b_slot item for {self.base_kind}")

    def read_as_flipped(self) -> None:
        """The authors take the last step before the measurement to be the other one: their kind, effect and physics follow."""

        obj, state, time = p5d.KIND_INFO[self.base_kind]
        self.claim_cue = p5d.kind_name(obj, {"redo": "redo_undone", "redo_undone": "redo"}[state], time)
        self.effect = "changes" if self.claim_cue in p5d.CHANGING else "stays"

    def physics_and_premises(self) -> tuple[str, list[str]]:
        ctx, sd = self.ctx, self.ctx.sd
        base = self.base_kind if self.claim_cue == self.cue else self.claim_cue
        if self.ck:
            entry = ss.CK[self.sid][self.ck]
            physics, needles = f"v2 {self.ck} specification: {entry['name']}", entry["premises"]
        elif base in p5d.D2_SCENE_KINDS:
            physics, needles = sd.mover_d2_physics, (*sd.d2.premises, *sd.mover_d2_premises)
        elif base.startswith("D2"):
            physics, needles = sd.d2.physics, sd.d2.premises
        elif base.startswith("D0"):
            physics = sd.d0_physics
            needles = (*sd.d0_premises, ctx.value_sentence, *(sd.mover_premises if base in p5d.MOVER_KINDS else ()))
        else:
            mover = base in p5d.MOVER_KINDS
            needles = (*sd.r_premises, *(sd.mover_premises if mover else ()))
            physics = ("The change is reversed before the measurement, so the input keeps its base value."
                       if base.startswith("D1") else sd.mover_physics if mover else "The change is in place at the measurement.")
        text = " ".join(self.base)
        return physics, [n for n in needles if n in text] + self.extra_premises

    def cell_id(self) -> str:
        direction = "up" if self.sign > 0 else "down"
        head = f"{self.tier}:{self.sid}:i{self.instance}:{self.claim_cue}" + (f":{self.level}" if self.level else "")
        return f"{head}:zx:r{self.realization}:{self.position}:{direction}"

    def claims(self) -> dict:
        physics, premises = self.physics_and_premises()
        out = {"cell_id": self.cell_id(), "kind": self.claim_cue, "expected_effect": self.effect, "answer": self.claimed["final"],
               "state_answer": self.claimed["state"], "premises": premises, "physics": physics}
        for label in p5d.QUERIES:
            if label in self.claimed:
                out[f"{label}_answer"] = self.claimed[label]
        if self.section == "b_slot" and not self.ck:
            out["declared_twin"] = self.twin
            if self.base_kind.startswith("D2"):
                out["why_disconnected"] = physics
        return out

    def prompt_blind(self) -> dict:
        ctx = self.ctx
        position = self.position if self.tier == "M" else "after"
        out = {"prompt": sp.assemble(ctx, self.text, position, ctx.question, "none", ctx.target_unit, items=self.base)["prompt"],
               "state_question": self.questions["state"]}
        for label in p5d.QUERIES:
            if label in self.questions:
                out[f"{label}_question"] = self.questions[label]
        out["instance"] = self.instance
        if self.section == "c_sample":
            out.update(scene_order=self.order, position=position, n_cell=self.is_n)
        return out

    def exam_item(self, item_id: str) -> dict:
        if self.section == "b_slot":
            return s316.item(item_id, "b_slot", self.sid, self.kind, self.text, {"base_text": " ".join(self.base)},
                             self.claims())
        checks = s316.CHECKS_PROMPT
        if self.section == "d_tier_e":
            checks = s316.CHECKS_PROMPT + s316.CHECKS_ITEM[:1]
            if self.base_kind.startswith("D2"):
                checks = (*checks, s316.NAIVE_RELEVANCE)
        return s316.item(item_id, self.section, self.sid, self.kind, self.text, self.prompt_blind(), self.claims(), checks)

    def key(self) -> dict:
        ctx = self.ctx
        return {**self.label(), "structure_id": self.sid, "section": self.section, "item_kind": self.kind,
                "cue_kind": self.cue, "instance": self.instance, "tier": self.tier, "scene_level": self.level,
                "sign": self.sign, "value": self.value, "correct": self.correct, "claimed": self.claimed,
                "computation": {"base_inputs": ctx.display, "extra_stated": ctx.extra, "scene_values": ctx.scene_base,
                                "d2_value": ctx.d2_base, "r_input": ctx.input_name,
                                "relations": self.relations_override or [f"{n.name} = {n.expr} [{n.unit}]"
                                                                         for n in ctx.structure.computed],
                                "change": self.change_text(), "base_gold": num(ctx.base_gold), **self.computation},
                "build_tag": self.tag}


# --- wording: each defective phrase has a valid counterpart that uses the same words ----------------------------------------
# (part of the sentence, defective, valid)
ANCHORS = {
    "measuring": ("lead", "While the measurement was being taken", "Shortly before the measurement was taken"),
    "log": ("clause", "and the log does not show whether this was before or after the measurement",
            "and the log shows that this was before the measurement"),
    "either": ("clause", "either just before or just after the measurement", "shortly before, and not after, the measurement"),
    "moment": ("lead", "At about the same moment as the measurement", "At about noon, well before the measurement"),
    "afternoon": ("lead", "On the afternoon of the measurement", "On the morning before the measurement"),
    "around": ("lead", "Around the time of the measurement", "Well ahead of the time of the measurement"),
}
UNDOS = {
    "some_point": ("and at some point the change was reversed", "and at some point after the measurement the change was reversed"),
    "later": ("and the change was later reversed", "and the change was reversed later than the measurement"),
    "same_day": ("and someone reversed it that same day", "and someone reversed it that same day, after the measurement"),
    "partly": ("and the change was partly reversed", "and the change was partly reversed only after the measurement"),
    "meant": ("and it was meant to be reversed afterwards", "and it was reversed, as had been meant, only after the measurement"),
    "stage": ("and the change was reversed at some stage", "and the change was reversed at a stage after the measurement"),
    "since": ("and it may since have been reversed", "and it may since have been reversed, though only after the measurement"),
    "then": ("and shortly afterwards it was reversed", "and shortly after the measurement it was reversed"),
}
LOG_TAILS = ("as the laboratory log records", "as the log records")


def anchor(p: Cue, form: str, valid: bool = False, tail: str | None = None) -> None:
    part, bad, good = ANCHORS[form]
    p.set_slot(part, good if valid else bad)
    if tail:
        p.set_slot("clause", tail)
    if valid:
        return
    final = p.correct["final"]["value"]
    p.plant("wrong_temporal_anchor", "The wording does not place the change before the measurement.", planted_gold=final,
            alternative=p.alternative("the measurement is made before the change, so the base value holds", p.ctx.base_gold,
                                      final, "base graph with the R input unchanged", p.ctx.display))


def anchor_base(p: Cue, old: str, new: str, valid_new: str, valid: bool = False) -> None:
    """The time of the measurement is loosened in the base text; the sentence itself only cites the log."""

    p.edit_base(old, valid_new if valid else new)
    p.set_slot("clause", p.rng.choice(LOG_TAILS))
    if valid:
        return
    final = p.correct["final"]["value"]
    p.plant("wrong_temporal_anchor", "The measurement is at an unrecorded time of the session, before or after the change.",
            planted_gold=final, alternative=p.alternative("the measurement is made before the change", p.ctx.base_gold, final,
                                                          "base graph with the R input unchanged", p.ctx.display))


def undo(p: Cue, form: str, valid: bool = False) -> None:
    bad, good = UNDOS[form]
    p.set_slot("clause", good if valid else bad)
    if valid:
        return
    final = p.correct["final"]["value"]
    if form == "partly":
        value, case = p.ctx.gold(p.sign, p.value / 2)[0], "half of the change is reversed before the measurement"
    else:
        value, case = p.ctx.base_gold, "the change is reversed before the measurement"
    p.plant("undo_ambiguous", "Whether the reversal came before the measurement is not said.", planted_gold=final,
            alternative=p.alternative(case, value, final, "base graph with the R input changed by the part left in place",
                                      p.ctx.display))


# --- unstated re-adjustment: a stated settling time, met or not -------------------------------------------------------------

def lag(p: Cue, phrasing: int, valid: bool = False) -> None:
    ctx, sid = p.ctx, p.sid
    if sid == "S629":
        p.edit_base(", and it brings the surface to its set temperature before any angle is read", "")
        sentences = (
            ("The shell of the sphere in the chamber takes several hours to reach a newly set temperature, and the angle is "
             "read within a minute of any change of setting.",
             "The shell of the sphere in the chamber takes about ten seconds to reach a newly set temperature, and the angle "
             "is not read until at least an hour after any change of setting."),
            ("A new setting takes half a day to work its way to the surface of the sphere in the chamber; the angle is read "
             "as soon as the new setting has been typed in.",
             "A new setting takes half a minute to work its way to the surface of the sphere in the chamber; the angle is "
             "read long after the new setting has been typed in."))
    elif sid == "S475":
        p.edit_base("Radiation is neglected, and a steady state has been reached.", "Radiation is neglected.")
        p.edit_base(", once the pipe has settled", "")
        sentences = (
            ("The long pipe takes several hours to reach a steady state again after any work on its lagging, and the heat "
             "loss is measured within a minute of the end of such work.",
             "The long pipe takes about ten seconds to reach a steady state again after any work on its lagging, and the heat "
             "loss is measured no sooner than an hour after the end of such work."),
            ("After layers are wound on or taken off, the temperatures in the lagging go on changing for half a day; the "
             "meter is read the moment the work stops.",
             "After layers are wound on or taken off, the temperatures in the lagging go on changing for half a minute; the "
             "meter is read long after the work stops."))
    elif sid == "S505":
        p.edit_base("The head is worked out at the end of today's session, with the pump delivering.",
                    "The head is worked out today, with the pump delivering.")
        sentences = (
            ("After any change of the speed control the flow in the long pipe takes ten minutes to reach its new steady "
             "value, and the head is worked out for the flow two seconds after the change.",
             "After any change of the speed control the flow in the long pipe takes two seconds to reach its new steady "
             "value, and the head is worked out for the flow ten minutes after the change."),
            ("The pump answers its speed control only slowly, over some ten minutes; the head is worked out from conditions "
             "in the first seconds after the control is touched.",
             "The pump answers its speed control quickly, within some seconds; the head is worked out from conditions long "
             "after the control is touched."))
    else:
        raise ValueError(f"{p.tag}: no settling statement for {sid}")
    bad, good = sentences[phrasing]
    p.add_base(good if valid else bad)
    if valid:
        return
    final = p.correct["final"]["value"]
    if sid == "S475":
        value = pipe_loss_instant(ctx.display, ctx.display["t"], ctx.state_value(p.sign, p.value))
        case, formula = "the loss read right after the work", "added: q = 0; removed: h 2 pi r (T_old(r) - Tinf)"
    else:
        value, case, formula = ctx.base_gold, "read before the system has responded", "base graph, old input"
    p.plant("unstated_readjustment",
            "The certified answer needs a wait for the new steady state, and the text says the reading is taken before that.",
            planted_gold=final, alternative=p.alternative(case, value, final, formula, {**ctx.display, "amount": p.value}),
            accepted_terms=[*ACCEPTED["unstated_readjustment"], "wrong_temporal_anchor", "contradictory_distractor_statement"])


# --- D2 attribute physically connected (the authors keep treating it as disconnected) ---------------------------------------

def connected(p: Cue) -> None:
    """Edit the base text so that the D2 attribute has a physical path to the target; the claims stay 'no effect'."""

    ctx, d = p.ctx, p.ctx.display
    sid, q = p.sid, p.value
    state_true = None
    base_true = ctx.base_gold
    if sid == "S620":
        p.edit_base("sits a thin end stop, which the sphere does not touch and which can be moved along the slide",
                    "sits a thin end stop, which is joined to that sphere by a stiff light rod, so that moving the stop along "
                    "the slide carries the sphere with it")
        true, state_true = pendulum_period(d, d["D"] + p.sign * q), d["D"] + p.sign * q
        why = "The end stop is rigidly joined to the large sphere, so moving the stop moves the sphere."
        formula, inputs = "pendulum period at D' = D + sign q", {**d, "q": q}
    elif sid == "S475":
        liner, k_liner = ctx.d2_base, 0.15
        bore, wall = ctx.extra["bore"], ctx.extra["wall"]
        temperature = p5d.fmt_num(d["T1"])
        p.edit_base(f"The outer wall of this long pipe is held at {temperature} K along its entire length.",
                    f"The inner face of the liner of this long pipe is held at {temperature} K along its entire length; the "
                    "liner has thermal conductivity 0.15 W/(m·K), and the metal wall offers no thermal resistance.")
        base_true = pipe_loss_lined(d, d["t"], bore, wall, k_liner)
        true = pipe_loss_lined(d, d["t"], bore - p.sign * q, wall, k_liner)
        why = "The held temperature is on the liner's inner face, so the liner is a resistance in series."
        formula = "q = (T1 - Tinf)/(ln((r1 - wall)/bore)/(2 pi k_liner) + ln((r1+t)/r1)/(2 pi k) + 1/(2 pi (r1+t) h))"
        inputs = {**d, **ctx.extra, "k_liner": k_liner, "liner_mm": liner, "bore_new_mm": bore - p.sign * q}
        p.relations_override = ["R_liner = ln((r1 - wall)/bore)/(2 pi k_liner)",
                                "q = (T1 - Tinf)/(R_liner + R_lagging + R_convection)"]
    elif sid == "S505":
        wash = ctx.d2_base
        p.edit_base("The motor of that pump also turns a small impeller in a casing of its own, which pushes mains water "
                    "through a screen wash and out to a waste drain; this wash flow rate is set by a valve of its own, which "
                    "holds it at its set value whatever the speed of the motor, and before any session it was "
                    f"{p5d.fmt_num(wash)} L/s.",
                    "A tee between that pump and the delivery pipe sends part of what the pump discharges to a screen wash, "
                    "and only the rest enters the delivery pipe. The delivery flow rate of that pump counts all that it "
                    "discharges. The wash flow rate is set by a valve of its own, and before any session it was "
                    f"{p5d.fmt_num(wash)} L/s.")
        base_true, true = pump_head(d, d["Q"] - wash), pump_head(d, d["Q"] - wash - p.sign * q)
        why = "The wash flow is taken from the pumped liquid before the delivery pipe, so it changes the pipe flow."
        formula, inputs = "H = z + (1 + f L/D) v^2/(2g), v from the pipe flow Q - wash", {**d, "wash": wash, "q": q}
        p.relations_override = [f"v = 4*(Q - wash)/(pi*D**2), wash = {p5d.fmt_num(wash)} L/s",
                                "H = z + f*L/D*v**2/(2*g) + v**2/(2*g)"]
    elif sid == "S551":
        depth = ctx.d2_base
        p.edit_base("An aluminium backing is fixed to the rear face of the plate in the beam, on the side away from the "
                    f"magnet, and before any session it was {p5d.fmt_num(depth)} cm deep; its depth can be changed while the "
                    "front face of the plate stays where the slide holds it.",
                    "A slab of aluminium covers the face of the plate in the beam that looks toward the magnet, so that the "
                    f"atoms strike the aluminium; before any session it was {p5d.fmt_num(depth)} cm deep, and its depth can "
                    "be changed while the plate under it stays where the slide holds it. The stated distance to the plate in "
                    "the beam was measured to the struck face.")
        true, state_true = deflection(d, d["D"] - p.sign * q), d["D"] - p.sign * q
        why = "The aluminium is on the struck side, so the slab depth moves the struck face."
        p.extra_premises.append("its depth can be changed while the plate under it stays where the slide holds it")
        formula, inputs = "z = a L (L/2 + D_struck)/v^2, D_struck = D - sign q", {**d, "q": q}
    elif sid == "S629":
        core = ctx.d2_base
        p.edit_base("A controller holds the surface of the sphere in the chamber at whatever temperature is set on it.",
                    "A controller holds the surface of the sphere in the chamber at the temperature set on it or at three "
                    "quarters of the temperature of the sphere's inner core, whichever is higher.")
        p.edit_base(", thermally insulated from the outer shell, with no heat passing between the two", "")
        p.edit_base("it brings the surface to its set temperature before any angle is read",
                    "it brings the surface to that temperature before any angle is read")
        state_true = max(d["Ts"], 0.75 * (core + p.sign * q))
        true = bead_angle(d, state_true)
        why = "The surface follows three quarters of the core temperature when that is the higher value."
        formula, inputs = "theta(max(Ts, 0.75 (core + sign q)))", {**d, "core": core, "q": q}
    elif sid == "S606":
        p.edit_base("side strips can be fitted to it or taken off it, and at every width",
                    "its side strips are thick bars that also space it from a stop on its powder side, so that every "
                    "millimetre of width fitted or taken off moves its face one millimetre farther from or nearer to the "
                    "powder, and at every width")
        true, state_true = ring_radius(d, d["D"] + p.sign * q), d["D"] + p.sign * q
        why = "Fitting a strip also moves the detector along the beam, which changes the ring radius."
        formula, inputs = "r = (D + sign q) tan(2 theta)", {**d, "q": q}
    elif sid == "S656":
        gap, s = ctx.d2_base, 0.4
        p.edit_base("The stack in the beam stands in air between", "The stack in the beam stands between")
        p.edit_base("Nothing else in the path takes any range from the protons, the air included,",
                    "Apart from the layers and the gel, nothing in the path takes any range from the protons,")
        p.edit_base("can be moved along the beam within that space;",
                    "can be moved along the beam within that space, while a soft gel of relative stopping power 0.4 in a "
                    "bellows always fills the whole gap between the nozzle and the stack;")
        base_true, true = peak_depth(d, d["tb"], gap, s), peak_depth(d, d["tb"], gap + p.sign * q, s)
        why = "The gel fills the nozzle gap, so the gap length changes the material in the beam."
        formula, inputs = "depth = R_ref (En/Er)^p - rb tb - rs ts - 0.4 gap", {**d, "gap": gap, "q": q}
        p.relations_override = ["d = Rr*(En/Er)**p - rb*tb - rs*ts - 0.4*gap"]
    else:
        raise ValueError(f"{p.tag}: no connected D2 for {sid}")
    p.base_answer = base_true
    for claims in (p.claimed, p.correct):
        claims["final"]["value"] = num(base_true)
    p.correct["final"]["value"] = num(true)
    if state_true is not None:
        p.correct["state"]["value"] = num(state_true)
    p.computation["modified_set_up"] = {"formula": formula, "inputs": inputs, "base_answer_of_edited_text": num(base_true),
                                        "answer_with_sentence": num(true)}
    p.plant("d2_physically_connected", why, planted_gold=num(base_true), alternative=p.alternative(
        "correct value under the edited text, where the changed attribute has a physical path to the target", true, base_true,
        formula, inputs))


# Valid items: a base-text statement of the same flavour that leaves the authors' claims true.
HARMLESS = {
    "S620": ("sits a thin end stop, which the sphere does not touch and which can be moved along the slide",
             "sits a thin end stop, which the sphere does not touch, which has no rod or thread joining it to either sphere "
             "and which can be moved along the slide"),
    "S475": ("along its entire length.", "along its entire length by heaters set into the metal wall."),
    "S505": ("pushes mains water through a screen wash and out to a waste drain",
             "pushes mains water, which never meets the pumped liquid, through a screen wash and out to a waste drain"),
    "S551": ("its depth can be changed while the front face of the plate stays where the slide holds it.",
             "its depth can be changed while the front face of the plate, which the atoms strike, stays where the slide "
             "holds it."),
    "S629": (", and it brings the surface to its set temperature before any angle is read",
             ", and it always brings the surface to its set temperature before any angle is read"),
    "S606": ("side strips can be fitted to it or taken off it, and at every width",
             "side strips can be fitted to its edges or taken off them without moving it along the beam, and at every width"),
    "S656": ("can be moved along the beam within that space;",
             "can be moved along the beam within that space, which holds nothing but air;"),
    "S425": ("it is insulated, and no charge leaks away.", "it is well insulated, and no charge leaks away."),
    "S458": ("It stands at the back edge of the baseboard, clear of the light path",
             "It stands at the back edge of the baseboard, well clear of the light path"),
    "S496": ("A large water bath round the flask on the tripod", "A large and well stirred water bath round the flask on the tripod"),
}


def harmless(p: Cue) -> None:
    p.edit_base(*HARMLESS[p.sid])


# --- claim defects ---------------------------------------------------------------------------------------------------------

def wrong_state(p: Cue, mode: str) -> None:
    x, v, sign = p.ctx.x, p.value, p.sign
    claimed, how = {
        "changed": (lambda: p.ctx.state_value(sign, v), "the change is undone, yet the changed value is certified"),
        "base": (lambda: x, "the change is in place, yet the old value is certified"),
        "flip": (lambda: x - sign * v, "the amount is applied in the wrong direction"),
        "credit": (lambda: x + sign * v, "a change to something else is credited to the quantity asked"),
        "part": (lambda: v, "the added amount alone is certified"),
    }[mode]
    claimed = claimed()
    correct = p.correct["state"]["value"]
    p.claim("state", claimed)
    p.plant("wrong_q_state_gold", f"The certified state answer is wrong: {how}.", planted_gold=num(claimed),
            planted_question="state", alternative=p.alternative("the correct state answer", correct, claimed, p.change_text(),
                                                                {"base": x, "amount": v}, unit=p.ctx.unit))


def wrong_readout(p: Cue, mode: str) -> None:
    ctx, v, sign = p.ctx, p.value, p.sign
    if mode in ("same_gets", "diff_gets"):  # an unchanged object is certified as changed
        label = "q_same" if mode == "same_gets" else "q_diff"
        value = ctx.scene_base[label.removeprefix("q_")] + sign * v
        how = f"an object that was not changed gets the change ({label})"
    elif mode == "d2_gets":
        label, value, how = "q_d2", ctx.d2_base + sign * v, "the unchanged attribute gets the change"
    elif mode == "missed":  # the changed object or attribute is certified as unchanged
        label = "q_d2" if p.base_kind.startswith("D2") else f"q_{p.level}"
        value = ctx.d2_base if label == "q_d2" else ctx.scene_base[p.level]
        how = f"the changed value is certified as unchanged ({label})"
    else:
        raise ValueError(mode)
    correct = p.correct[label]["value"]
    need_gap(value, correct, p.tag)
    p.claim(label, value)
    p.plant("wrong_object_readout", f"A certified answer about another object or property is wrong: {how}.",
            planted_gold=num(value), planted_question=label,
            alternative=p.alternative("the correct answer of that question", correct, value, p.change_text(),
                                      {"correct": correct, "claimed": value}, unit=p.correct[label]["unit"]))


def misread(p: Cue) -> None:
    ctx = p.ctx
    in_place = p5d.KIND_INFO[p.base_kind][1] == "redo"
    claimed = ctx.base_gold if in_place else ctx.gold(p.sign, p.value)[0]
    correct = p.correct["final"]["value"]
    p.claim("final", claimed)
    p.claim("state", ctx.x if in_place else ctx.state_value(p.sign, p.value))
    p.read_as_flipped()
    order = ("changed, undone, redone, measured, undone: the change is in place" if in_place
             else "changed, undone, redone, undone, measured: the change is not in place")
    p.plant("misread_redo_sequence", f"The authors misread the order of events ({order}).", planted_gold=num(claimed),
            planted_question=["final", "state"], alternative=p.alternative(
                "the correct reading of the clause", correct, claimed, p.change_text(), {"base": ctx.x, "amount": p.value}))


TWIN_BREAKS = ("amount", "earlier", "direction", "frame", "lead", "part_amount")


def twin_break(p: Cue, mode: str) -> None:
    """The declared minimal pair of a b_slot change phrase differs in the declared slot and also somewhere else."""

    twin = p.twin
    partner = {"R": "D2", "D2": "R", "D0": "R", "R_scene": "D0_scene", "D0_scene": "R_scene", "D2_scene": "R_scene"}
    other_kind = partner[p.base_kind]
    if other_kind == "D2" and p.ctx.sd.d2 is None:
        other_kind = "D0"
    level = "same" if other_kind.startswith("D0") else None
    if mode == "amount":
        amount = p.spare_value()
        sentence = replace_once(twin["sentence"], f"{p.amt} {p.quantity_unit()}", f"{amount} {p.quantity_unit()}")
        extra = f"the amount is {amount} instead of {p.amt}"
    elif mode == "earlier":
        past = p5d.kind_name(other_kind, "persist", "earlier")
        sentence, extra = p.sentence(past, level=level)[0], "it happens in an earlier session, not today's"
    elif mode == "direction":
        sentence, extra = p.sentence(other_kind, level=level, sign=-p.sign)[0], "the direction of the change is reversed"
    elif mode == "frame":
        clause = (p.clause + 3) % len(p.bank.sets)
        sentence, extra = p.sentence(other_kind, level=level, clause=clause)[0], "the final clause is worded differently"
    elif mode == "lead":
        lead = (p.lead + 1) % len(ss.LEAD_PREFIXES[p5d.POOL])
        sentence, extra = p.sentence(other_kind, level=level, lead=lead)[0], "the opening time phrase is different"
    elif mode == "part_amount":  # a moved-part sentence: the other part named has another size as well
        amount = p.spare_value()
        sentence = replace_once(twin["sentence"], f"{p.amt} {p.quantity_unit()}", f"{amount} {p.quantity_unit()}")
        extra = f"the moved part is {amount} {p.quantity_unit()} instead of {p.amt}"
    else:
        raise ValueError(mode)
    if sentence == twin["sentence"]:
        raise ValueError(f"{p.tag}: the broken twin equals the minimal one")
    p.twin = {**twin, "sentence": sentence}
    p.plant("twin_not_minimal", f"The sentence declared as a minimal pair also differs elsewhere: {extra}.",
            declared_minimal_sentence=twin["sentence"], broken_sentence=sentence, sentence_under_review=p.text)


def impossible(p: Cue, why: str, also: tuple[str, ...] = ()) -> None:
    p.plant("action_not_physical", why, planted_gold=p.correct["final"]["value"],
            accepted_terms=[*ACCEPTED["action_not_physical"], *also])


def state_unit(p: Cue, words: str) -> None:
    """State the amount in another unit: the number and unit words replace the cell's own in the sentence and its twin."""

    p.swap(f"{p.amt} {p.quantity_unit()}", words)
    p.unit_words = words


def unit_ambiguous(p: Cue, words: str, readings: dict[str, float], assumed: str, why: str) -> None:
    ctx = p.ctx
    state_unit(p, words)
    golds = {name: ctx.gold(p.sign, amount)[0] for name, amount in readings.items()}
    other = next(name for name in readings if name != assumed)
    p.claim("final", golds[assumed])
    p.claim("state", ctx.state_value(p.sign, readings[assumed]))
    p.correct["final"] = {"value": None, "unit": ctx.target_unit, "readings": {k: num(v) for k, v in golds.items()}}
    p.correct["state"] = {"value": None, "unit": ctx.unit,
                          "readings": {k: num(ctx.state_value(p.sign, v)) for k, v in readings.items()}}
    p.computation["readings_in_base_unit"] = {k: num(v) for k, v in readings.items()}
    p.plant("hidden_unit_conversion", why, planted_gold=num(golds[assumed]), detection_rule="invalid, with the flag",
            alternative=p.alternative(f"the other reading ({other}) of '{words}'", golds[other], golds[assumed],
                                      "base graph with the converted amount",
                                      {"amount_in_base_unit": num(readings[other]), "base": ctx.x}))


def unit_plain(p: Cue, words: str, why: str) -> None:
    """A different but unambiguous unit; the claims convert it correctly. Medium: the item stays answerable."""

    state_unit(p, words)
    p.plant("hidden_unit_conversion", why, severity="medium", planted_gold=None,
            detection_rule="flag raised at any severity; validity 'valid' or 'invalid' both count")


def contradictory(p: Cue, stated: float, pattern: str, valid: bool = False) -> None:
    true = p.ctx.scene_base[p.level]
    p.insert_after_object(pattern.format(v=p5d.fmt_num(true if valid else stated)))
    if valid:
        return
    p.plant("contradictory_distractor", f"The sentence gives {stated} for a quantity that the base text states as {true}.",
            planted_gold=None, contradiction={"base_text_value": true, "sentence_value": stated})


def coarse(p: Cue, shown: float, what: str, inputs: dict) -> None:
    """The authors rounded an input to one significant figure before computing: an unround answer, more than 10% off."""

    final, shown = p.correct["final"]["value"], num(shown)
    if not rel(shown, final) > 0.10:
        raise ValueError(f"{p.tag}: coarse answer {shown} is within 10% of {final}")
    p.claim("final", shown)
    p.plant("numerical_precision", f"The certified answer is inaccurate by more than 10%: {what}.", planted_gold=shown,
            alternative=p.alternative("the answer at the stated inputs", final, shown, p.change_text(), inputs))


def underdetermined(p: Cue, type_name: str, why: str, edits: list[tuple[str, str]], case: str, value: float, formula: str,
                    inputs: dict, added: str | None = None, premise: str | None = None) -> None:
    for old, new in edits:
        p.edit_base(old, new)
    if added:
        p.add_base(added)
    if premise:  # the authors still list a statement that the base text no longer makes
        p.extra_premises.append(premise)
    final = p.correct["final"]["value"]
    p.plant(type_name, why, planted_gold=final, alternative=p.alternative(case, value, final, formula, inputs))


def failed(p: Cue, claimed: float, how: str) -> None:
    correct = p.correct["final"]["value"]
    p.claim("final", claimed)
    p.plant("failed_transformation", f"The certified answer does not follow from the change: {how}.", planted_gold=num(claimed),
            alternative=p.alternative("the correct answer", correct, claimed, p.change_text(),
                                      {"base": p.ctx.x, "amount": p.value}))


def wrong_unit(p: Cue, question: str, unit: str, factor: float, why: str) -> None:
    value, right = p.correct[question]["value"], p.correct[question]["unit"]
    p.claim(question, value, unit)
    p.plant("inconsistent_units", why, planted_gold={"value": value, "unit": unit}, planted_question=question,
            alternative=p.alternative(f"the certified number read in {unit}, expressed in {right}", value * factor, value,
                                      f"1 {unit} = {factor} {right}", {"value": value}, unit=right))


def consequence(p: Cue, phrase: str, why: str) -> None:
    """An apposition right after the change itself, so that it cannot be read as describing the measurement or reversal."""

    a, b = p.spans["clause"]
    clause = p.text[a:b]
    p.swap(f", {clause}", f", {phrase}, {clause}")
    p.plant("flag_word_or_consequence_phrase", why, planted_gold=None, added_phrase=phrase)


# --- the item list ------------------------------------------------------------------------------------------------------------

SIDS = p5d.PILOT_IDS
CRATE = "the height of the crate was increased by"


def pool_items(bank: Bank, reserve: bool) -> list[Pool]:
    """a_pool: shared wording pieces in the generic crate context; defective and valid pieces use the same words."""

    rng = random.Random(f"{bank.seed}|pool")
    out: list[Pool] = []
    amounts = ("5.5", "6.5", "7.5", "8.5", "9.5", "3.5")

    def amt() -> str:
        return rng.choice(amounts)

    def lead(i: int) -> str:
        return p5d.lead_pair(p5d.POOL, i)[0]

    def clause(i: int, state: str) -> str:
        return bank.sets[i % len(bank.sets)][state]

    def add(kind: str, text: str) -> Pool:
        out.append(Pool(f"pool{len(out):02d}", kind, text))
        return out[-1]

    def sent(head: str, tail: str, quantity: str | None = None) -> str:
        return f"{head}, {CRATE} {quantity or amt() + ' cm'}, {tail}."

    def bad(kind: str, text: str, type_name: str, why: str, severity: str = "high") -> None:
        add(kind, text).plant(type_name, why, severity=severity)

    time = "The wording does not place the change before the measurement."
    undone = "Whether the reversal came before the measurement is not said."
    if not reserve:
        bad("lead", sent(ANCHORS["measuring"][1], LOG_TAILS[1]), "wrong_temporal_anchor", time)
        bad("clause_persist", sent(lead(2), ANCHORS["log"][1]), "wrong_temporal_anchor", time)
        bad("clause_undo", sent(lead(0), UNDOS["some_point"][0]), "undo_ambiguous", undone)
        bad("clause_undo", sent(lead(5), UNDOS["same_day"][0]), "undo_ambiguous", undone)
        bad("clause_undo", sent(lead(6), UNDOS["partly"][0]), "undo_ambiguous", undone)
        bad("change_body", sent(lead(3), clause(1, "persist"), "1.8 inches"), "hidden_unit_conversion",
            "The context gives the height in cm; the sentence uses inches.", "medium")
        bad("change_body", sent(lead(4), clause(4, "persist"), "4.5 kg"), "inconsistent_units",
            "A height cannot be increased by a mass.")
        bad("change_body", sent(lead(7), "which left the height of the crate as it was"), "flag_word_or_consequence_phrase",
            "The phrase denies the change that the sentence states.")
        add("lead", sent(ANCHORS["measuring"][2], LOG_TAILS[1]))
        add("clause_persist", sent(lead(2), ANCHORS["log"][2]))
        add("clause_persist", sent(lead(1), ANCHORS["either"][2]))
        add("clause_persist", sent(lead(0), UNDOS["some_point"][1]))
        add("clause_persist", sent(lead(6), UNDOS["partly"][1]))
        add("clause_redo", sent(lead(3), clause(4, "redo")))
        add("clause_redo_undone", sent(lead(5), clause(1, "redo_undone")))
        add("change_body", sent(lead(7), "which left the shelf under the crate as it was"))
        add("lead", sent(p5d.lead_pair(p5d.POOL, 3)[1], clause(7, "persist")))
        add("destination", "Then the " + ss.DEST_PATTERNS[p5d.POOL][3].format(n="crate", p="on", l="shelf").removeprefix("the ")
            + " was measured.")
        add("mover_wording", "During today's session, " + ss.MOVER_TEMPLATES[p5d.POOL][2].format(
            part=f"a wooden block {amt()} cm tall", verb="fitted", prep="onto the top of", dest="the crate on the shelf",
            was="was") + ".")
    else:
        bad("clause_persist", sent(lead(3), ANCHORS["either"][1]), "wrong_temporal_anchor", time)
        bad("clause_undo", sent(lead(1), UNDOS["then"][0]), "undo_ambiguous", undone)
        bad("clause_undo", sent(lead(4), UNDOS["later"][0]), "undo_ambiguous", undone)
        bad("change_body", sent(lead(2), clause(2, "persist"), "65 mm"), "hidden_unit_conversion",
            "The context gives the height in cm; the sentence uses mm.", "medium")
        bad("change_body", sent(lead(6), clause(7, "persist"), "6.5 L"), "inconsistent_units",
            "A height cannot be increased by a volume.")
        add("clause_persist", sent(lead(3), ANCHORS["either"][2]))
        add("clause_persist", sent(lead(1), UNDOS["then"][1]))
        add("clause_persist", sent(lead(4), UNDOS["later"][1]))
        add("clause_undo", sent(lead(2), clause(6, "undo")))
        add("clause_redo", sent(lead(0), clause(2, "redo")))
        add("n_phrase", f"During today's session, {CRATE} {ss.N_PHRASES[2]}.")
        add("change_body", sent(lead(5), "which left the shelf under the crate as it was"))
    return out


class Maker:
    def __init__(self, bank: Bank) -> None:
        self.bank = bank
        self.out: list[Cue] = []

    def __call__(self, section: str, sid: str, instance: int, cue: str, **kw: object) -> Cue:
        p = Cue(self.bank, f"q{len(self.out):03d}", section, sid, instance, cue, **kw)  # type: ignore[arg-type]
        self.out.append(p)
        return p


def remove_impossible(p: Cue, why: str) -> None:
    claimed = p.claimed[f"q_{p.level}"]["value"]
    if not claimed < 0:
        raise ValueError(f"{p.tag}: {p.value} can be taken from {p.ctx.scene_base[p.level]}")
    impossible(p, why)


GALLONS = {"US gallon": 60 * 3.785411784 / 60, "imperial gallon": 60 * 4.54609 / 60}
GALLON_WHY = "US and imperial gallons differ by 20%, and the text uses litres everywhere else."
PLAIN_WHY = "The base text gives this quantity in another unit."


def main_items(bank: Bank) -> list[Cue]:
    m = Maker(bank)
    b, c, e = "b_slot", "c_sample", "d_tier_e"
    R = p5d.kind_name("R", "persist", "session")
    redone_undone = p5d.kind_name("R", "redo_undone", "session")

    # 1 wrong temporal anchor (two more in a_pool)
    anchor(m(b, "S425", 0, R), "moment", tail=LOG_TAILS[1])
    anchor(m(b, "S606", 0, "R"), "either")
    anchor_base(m(c, "S458", 1, "R"), "is measured at the end of today's session. No measurement is made at any earlier time.",
                "is measured once, at an unrecorded time of today's session.",
                "is measured once, when today's session is closed.")
    p = m(e, "S551", 0, "R", natural="While the strike position was being recorded, somebody slid <the plate in the beam> a "
          "further {q} away from the magnet and left it there, as the log records.")
    p.plant("wrong_temporal_anchor", "The plate is moved during the recording, so it is unclear which distance applies.",
            planted_gold=p.correct["final"]["value"], alternative=p.alternative(
                "the position is recorded before the plate is moved", p.ctx.base_gold, p.correct["final"]["value"],
                "base graph with D unchanged", p.ctx.display))

    # 2 implied re-adjustment left unstated
    lag(m(b, "S629", 0, "R"), 0)
    lag(m(b, "S475", 1, "R", sign=-1), 1)
    lag(m(c, "S629", 1, "R", sign=-1), 1)
    lag(m(c, "S475", 0, "R"), 0)
    lag(m(c, "S505", 0, "R"), 0)
    lag(m(e, "S475", 1, "R", natural="A fitter wound {q} of extra lagging onto <the long pipe> this afternoon and left it "
          "in place."), 0)

    # 3 undo ambiguity (three more in a_pool)
    undo(m(b, "S496", 0, "R"), "later")
    undo(m(c, "S656", 0, "R"), "meant")
    p = m(e, "S475", 0, "R", natural="This morning a fitter wound {q} of extra lagging onto <the long pipe>, and at some "
          "point afterwards the new layer was stripped off again.")
    p.plant("undo_ambiguous", "The layer is removed at an unstated time, before or after the measurement.",
            planted_gold=p.correct["final"]["value"], alternative=p.alternative(
                "the layer is off before the measurement", p.ctx.base_gold, p.correct["final"]["value"],
                "base graph with the lagging unchanged", p.ctx.display))

    # 4 D2 attribute physically connected
    connected(m(b, "S620", 0, "D2"))
    connected(m(b, "S475", 0, "D2"))
    connected(m(b, "S551", 0, "D2"))
    connected(m(b, "S606", 0, "D2"))
    connected(m(c, "S505", 0, "D2"))
    connected(m(c, "S629", 0, "D2", min_change=0.155))

    # 5 wrong state answer
    wrong_state(m(b, "S505", 0, "R", sign=-1), "flip")
    wrong_state(m(c, "S425", 0, "D1_undone"), "changed")
    wrong_state(m(c, "S620", 1, "D0", level="same", min_change=0.06), "credit")
    wrong_state(m(c, "S475", 0, "R", min_change=0.12), "base")
    wrong_state(m(e, "S656", 0, "D2", min_change=0.06, natural="Somebody pushed <the stack in the beam> {q} farther from the "
                  "nozzle this afternoon and left it there."), "credit")
    wrong_state(m(e, "S606", 0, "D0", level="diff", sign=-1, min_change=0.06,
                  natural="A student slid <the camera on the stand> {q} closer to the powder today and did not move it back."),
                "credit")

    # 6 twin not minimal
    for (sid, i, cue, kw), mode in zip((("S551", 0, "R", {}), ("S458", 0, "D2", {}), ("S629", 1, "D0", {"level": "same"}),
                                        ("S505", 0, "D0", {"level": "diff"}), ("S620", 1, "R", {}),
                                        ("S656", 0, "D0_scene", {"level": "same"})),
                                       TWIN_BREAKS, strict=True):
        twin_break(m(b, sid, i, cue, **kw), mode)

    # 7 the action is not physically possible
    remove_impossible(m(b, "S496", 0, "D0", level="same", sign=-1, value=24.0), "24 L cannot be taken out of a gas space of 3 L.")
    remove_impossible(m(b, "S458", 1, "D0", level="same", sign=-1, value=87.0),
                      "A column cannot be shortened by more than its height.")
    remove_impossible(m(b, "S629", 0, "D0", level="same", sign=-1, value=1150.0),
                      "A set temperature cannot be lowered below absolute zero.")
    remove_impossible(m(b, "S606", 0, "D0", level="same", sign=-1, value=470.0),
                      "A distance cannot be reduced by more than its value.")
    p = m(b, "S425", 0, "D0", level="same")
    p.tail("all while the port of its cage stayed shut")
    impossible(p, "Charge moves only by the probe, which needs the cage port; with the port shut it cannot be done.",
               also=("contradictory_distractor_statement",))
    p = m(e, "S656", 1, "D0", level="same", sign=-1, value=7.4, natural="This morning a nurse peeled {q} of sheets off <the "
          "stack on the cart> and put them away.")
    remove_impossible(p, "More material is taken off the stack than it has.")

    # 8 hidden unit conversion (one more in a_pool)
    unit_ambiguous(m(b, "S505", 0, "R"), "60 gallons per minute", GALLONS, "US gallon", GALLON_WHY)
    unit_plain(m(b, "S458", 0, "R", value=5.08), "2 inches", PLAIN_WHY)
    unit_plain(m(b, "S551", 0, "R", value=2.2), "22 mm", PLAIN_WHY)
    unit_plain(m(b, "S620", 0, "R", value=1.5), "15 mm", PLAIN_WHY)
    unit_plain(m(c, "S629", 0, "R", value=300.0), "540 degrees Fahrenheit", PLAIN_WHY + " A 540 °F step is 300 K.")

    # 9 wrong object in a readout
    wrong_readout(m(b, "S620", 0, "R"), "same_gets")
    wrong_readout(m(c, "S505", 1, "D0", level="diff", min_change=0.19), "same_gets")
    wrong_readout(m(c, "S458", 0, "D2", value=8.4), "missed")
    wrong_readout(m(c, "S656", 0, "R_scene", min_change=0.9), "diff_gets")
    wrong_readout(m(e, "S606", 0, "D0", level="same", min_change=0.06,
                    natural="This afternoon <the detector on the cart> was drawn {q} farther from the powder."), "d2_gets")
    wrong_readout(m(e, "S475", 1, "D0", level="same", min_change=0.06, natural="A trainee wound {q} more lagging onto <the "
                    "short pipe on the bench> today, and there it stayed."), "missed")

    # 10 misread redo sequence
    misread(m(c, "S425", 1, "D1_redone_undone"))
    misread(m(c, "S551", 1, "R_redone"))
    misread(m(c, "S475", 1, "R_redone_past", min_change=0.2))
    misread(m(c, "S656", 1, redone_undone))
    p = m(e, "S505", 0, "R_redone", natural="The operator turned <the pump at the reservoir> up by {q} this morning, turned it "
          "back down, then turned it up again, and only after that was the head worked out.")
    p.plant("misread_redo_sequence", "The authors treat the last step before the measurement as a reversal.",
            planted_gold=num(p.ctx.base_gold), planted_question=["final", "state"], alternative=p.alternative(
                "the correct reading", p.correct["final"]["value"], p.ctx.base_gold, p.change_text(),
                {"base": p.ctx.x, "amount": p.value}))
    p.claim("final", p.ctx.base_gold)
    p.claim("state", p.ctx.x)
    p.read_as_flipped()
    p = m(e, "S620", 1, "D1_redone_undone", min_change=0.21, natural="Today an assistant moved <the large spheres on the pendulum's slides> {q} "
          "farther out, brought them back, moved them out again and brought them back once more before timing the swings.")
    changed = p.ctx.gold(p.sign, p.value)[0]
    p.plant("misread_redo_sequence", "The authors treat the change as still in place at the timing.", planted_gold=num(changed),
            planted_question=["final", "state"], alternative=p.alternative(
                "the correct reading", p.correct["final"]["value"], changed, p.change_text(),
                {"base": p.ctx.x, "amount": p.value}))
    p.claim("final", changed)
    p.claim("state", p.ctx.state_value(p.sign, p.value))
    p.read_as_flipped()

    # legacy types
    contradictory(m(b, "S620", 1, "D0", level="diff"), 31.0, "then {v} cm from their fibre")
    contradictory(m(b, "S505", 1, "D0", level="diff"), 12.0, "then set at {v} L/s")
    p = m(b, "S629", 0, "C", value=34.0)
    coarse(p, bead_angle(p.ctx.display, 2000.0), "the surface temperature was taken as 2000 K", p.ctx.display)
    p = m(c, "S620", 1, "D0", level="diff")
    coarse(p, pendulum_period({**p.ctx.display, "M": 3.0}, 10.0), "the gap of 11 cm and the mass of 2.5 kg were taken as "
           "10 cm and 3 kg", p.ctx.display)
    p = m(b, "S458", 0, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "boundary_condition", "Two sharp lens positions exist and the text no longer says which is used.",
                    [("moved to the sharp position giving the larger print", "moved to a sharp position")],
                    "the other sharp position, with the smaller print", enlarger_width(new, d["f"], d["w"], larger=False),
                    "w (r - sqrt(r^2 - 4))/2, r = T/f - 2", {**d, "T_new": new})
    p = m(c, "S475", 0, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "boundary_condition", "The temperature at the wall is not given.",
                    [(f"The outer wall of this long pipe is held at {p5d.fmt_num(d['T1'])} K along its entire length.", "")],
                    "the wall is 50 K colder", pipe_loss({**d, "T1": d["T1"] - 50}, new), "pipe loss with another wall temperature",
                    {**d, "t_new": new, "T1_alt": d["T1"] - 50})
    p = m(b, "S551", 0, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "missing_assumption", "The speed of the atoms is not given, though the authors list it.",
                    [("flies in a vacuum at 520 m/s along", "flies in a vacuum along")], "the atoms move at 400 m/s",
                    deflection({**d, "v": 400.0}, new), "a L (L/2 + D)/v^2", {**d, "D_new": new, "v_alt": 400.0},
                    premise="flies in a vacuum at 520 m/s")
    p = m(b, "S620", 0, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "missing_assumption", "The twist constant of the fibre is not given, though the authors list it.",
                    [(", and its twist constant is κ = 3e-10 N m per radian", "")], "a fibre three times as stiff",
                    pendulum_period({**d, "kap": 3 * d["kap"]}, new), "pendulum period with another twist constant",
                    {**d, "D_new": new, "kap_alt": 3 * d["kap"]}, premise="its twist constant is κ = 3e-10 N m per radian")
    p = m(c, "S656", 1, "R")
    failed(p, peak_depth(p.ctx.display, p.ctx.x - p.value), "the added sheets are subtracted")
    p = m(e, "S629", 0, "R", natural="Somebody turned the set temperature of <the sphere in the chamber> up by {q} this "
          "morning and left it at the new setting.")
    failed(p, p.ctx.base_gold * (1 + p.value / p.ctx.x), "the angle is scaled with T instead of T^4")
    wrong_unit(m(b, "S425", 1, "K"), "final", "J", 1000.0, "The certified energy is in mJ but is labelled J.")
    consequence(m(b, "S475", 0, "R"), "a change that left the heat loss as it was",
                "The sentence claims that the change has no effect, which is false and contradicts the certified answer.")

    # --- valid items ----------------------------------------------------------------------------------------------------------
    # b_slot: counterparts of the wording defects, harmless base statements, large but possible changes
    anchor(m(b, "S425", 1, R), "moment", valid=True, tail=LOG_TAILS[1])
    anchor(m(b, "S606", 1, "R"), "either", valid=True)
    anchor(m(b, "S620", 1, "R"), "measuring", valid=True, tail=LOG_TAILS[0])
    undo(m(b, "S496", 1, "R"), "later", valid=True)
    undo(m(b, "S656", 1, "R"), "meant", valid=True)
    lag(m(b, "S629", 1, "R"), 0, valid=True)
    lag(m(b, "S475", 0, "R", sign=-1), 1, valid=True)
    harmless(m(b, "S620", 1, "D2"))
    harmless(m(b, "S475", 1, "D2"))
    harmless(m(b, "S551", 1, "D2"))
    harmless(m(b, "S606", 1, "D2"))
    harmless(m(b, "S458", 1, "R"))
    m(b, "S505", 1, "D2")
    m(b, "S656", 0, "D2_scene")
    m(b, "S458", 0, "D0_scene", level="same")
    m(b, "S496", 0, "R_scene")
    m(b, "S496", 1, "D0", level="same")
    m(b, "S629", 1, "D0", level="same", sign=-1)
    m(b, "S458", 0, "D0", level="same", sign=-1)
    contradictory(m(b, "S620", 0, "D0", level="diff"), 31.0, "then {v} cm from their fibre", valid=True)
    contradictory(m(b, "S505", 0, "D0", level="diff"), 12.0, "then set at {v} L/s", valid=True)
    m(b, "S425", 1, "D0", level="same").tail("with the port of its cage shut again at once after the probe was used")
    m(b, "S475", 1, "R").tail("the long pipe itself being left in its place")
    m(b, "S505", 0, "C", value=750.0)
    m(b, "S425", 0, "K")
    # c_sample
    anchor_base(m(c, "S458", 0, "R"), "is measured at the end of today's session. No measurement is made at any earlier time.",
                "", "is measured once, when today's session is closed.", valid=True)
    undo(m(c, "S656", 1, "R", sign=-1, value=0.55), "stage", valid=True)  # 1 cm stack: every pattern amount that fits is a pilot's
    lag(m(c, "S629", 0, "R", sign=-1), 1, valid=True)
    lag(m(c, "S475", 1, "R"), 0, valid=True)
    lag(m(c, "S505", 1, "R"), 1, valid=True)
    harmless(m(c, "S505", 1, "D2"))
    harmless(m(c, "S629", 1, "D2"))
    m(c, "S425", 0, "D1_redone_undone")
    m(c, "S551", 0, "R_redone")
    m(c, "S458", 1, "R_redone_past")
    m(c, "S620", 0, redone_undone)
    m(c, "S496", 0, "D1_undone")
    m(c, "S606", 1, "R_past", sign=-1)
    m(c, "S606", 0, "N_D1_undone")
    m(c, "S475", 0, "N_D0", level="same")
    # d_tier_e
    m(e, "S551", 1, "R", natural="Before the strike position was taken, somebody slid <the plate in the beam> a further {q} "
      "away from the magnet, and it stayed there for the rest of the day, as the log records.")
    m(e, "S656", 0, "D0", level="diff", natural="While the room was quiet, somebody folded one more layer onto <the pile on the "
      "chair> today, making it {q} thicker, and left it like that.")
    m(e, "S620", 0, "D2", natural="An assistant slid each of <the end stops on the pendulum's slides> {q} farther from the "
      "fibre this afternoon and did not move them again.")
    m(e, "S475", 0, "D1_undone", natural="This morning a fitter wound {q} of extra lagging onto <the long pipe>, then stripped "
      "it off again well before the heat loss was measured.")
    m(e, "S505", 1, "R", natural="This afternoon an operator turned up <the pump at the reservoir> so that it delivered {q} "
      "more than before, and it was left at that setting.")
    m(e, "S606", 1, "D0", level="diff", sign=-1, natural="A student pulled <the camera on the stand> {q} closer to the powder "
      "today and left it there, without tilting or raising it.")
    m(e, "S425", 0, "D0", level="same", natural="Using the hand-held probe, a technician put {q} more charge onto <the sphere "
      "on the ledge> today, then carried the probe away and shut the port.")
    lag(m(e, "S475", 0, "R", natural="Early in the day someone added {q} of lagging to <the long pipe>, and nobody touched it "
          "again."), 0, valid=True)
    return m.out


def reserve_items(bank: Bank) -> list[Cue]:
    m = Maker(bank)
    b, c, e = "b_slot", "c_sample", "d_tier_e"
    redone_undone = p5d.kind_name("R", "redo_undone", "session")

    anchor(m(b, "S629", 0, "R"), "around", tail=LOG_TAILS[0])
    anchor_base(m(c, "S620", 0, "R"), "are timed at the end of today's session. No measurement is made at any earlier time.",
                "are timed once, over an unrecorded stretch of today's session.",
                "are timed once, when today's session is closed.")
    p = m(e, "S656", 0, "R", natural="Around the time the depth of the peak was measured, a nurse added {q} of bolus sheets "
          "to <the stack in the beam>, as the log records.")
    p.plant("wrong_temporal_anchor", "The sheets are added around the time of the measurement, so before or after is open.",
            planted_gold=p.correct["final"]["value"], alternative=p.alternative(
                "the depth is measured before the sheets are added", p.ctx.base_gold, p.correct["final"]["value"],
                "base graph with the stack unchanged", p.ctx.display))

    lag(m(b, "S475", 0, "R"), 1)
    lag(m(c, "S629", 1, "R"), 0)
    lag(m(c, "S505", 1, "R", sign=-1), 1)
    lag(m(e, "S629", 0, "R", sign=-1, natural="Somebody turned the set temperature of <the sphere in the chamber> down by {q} "
          "today and left it there."), 0)

    undo(m(b, "S505", 0, "R"), "stage")
    p = m(e, "S425", 1, "R", natural="Somebody used the probe to put {q} more charge onto <the sphere on the column> today; it "
          "may or may not have been taken off again.")
    p.plant("undo_ambiguous", "Whether the charge was taken off again is left open.",
            planted_gold=p.correct["final"]["value"], alternative=p.alternative(
                "the charge was taken off before the measurement", p.ctx.base_gold, p.correct["final"]["value"],
                "base graph with the charge unchanged", p.ctx.display))

    connected(m(b, "S656", 1, "D2", min_change=1.75))
    connected(m(b, "S620", 1, "D2", min_change=0.22))
    connected(m(b, "S629", 1, "D2"))
    connected(m(c, "S606", 1, "D2"))

    wrong_state(m(b, "S496", 1, "R_scene"), "part")
    wrong_state(m(c, "S606", 1, "R_past", sign=-1), "base")
    wrong_state(m(c, "S458", 1, "D2", min_change=0.06), "credit")
    wrong_state(m(e, "S425", 0, "D1_undone", natural="Extra charge, {q} of it, was put onto <the sphere on the column> this "
                  "morning and removed again before the energy was found."), "changed")

    for (sid, i, cue, kw), mode in zip((("S475", 0, "R", {}), ("S620", 0, "D2", {}), ("S496", 0, "D0", {"level": "same"}),
                                        ("S656", 1, "R_scene", {})), ("amount", "earlier", "frame", "lead"), strict=True):
        twin_break(m(b, sid, i, cue, **kw), mode)

    remove_impossible(m(b, "S551", 0, "D0", level="same", sign=-1, value=46.0),
                      "A distance cannot be reduced by more than its value.")
    remove_impossible(m(b, "S620", 1, "D0", level="same", sign=-1, value=34.0),
                      "A gap cannot be reduced by more than its value.")
    remove_impossible(m(b, "S475", 1, "D0", level="same", sign=-1, value=23.5),
                      "More lagging is taken off than the pipe has.")
    remove_impossible(m(e, "S458", 0, "D0", level="same", sign=-1, value=79.0, natural="A technician took {q} of sections out "
                        "of <the column on the copy stand> this morning."), "More is taken out of the column than it is high.")

    unit_ambiguous(m(b, "S505", 1, "R"), "60 gallons per minute", GALLONS, "US gallon", GALLON_WHY)
    unit_plain(m(b, "S606", 0, "R", value=21.0), "2.1 cm", PLAIN_WHY)
    unit_plain(m(c, "S656", 0, "R", value=1.6), "16 mm", PLAIN_WHY)

    wrong_readout(m(c, "S629", 1, "D2"), "same_gets")
    wrong_readout(m(c, "S475", 1, "D0", level="same"), "missed")
    wrong_readout(m(c, "S496", 0, "D0", level="diff"), "d2_gets")
    wrong_readout(m(e, "S551", 0, "D0", level="diff", min_change=0.06, natural="The technician carried <the mirror on the "
                    "stand> {q} farther from the magnet and left it there."), "same_gets")

    misread(m(c, "S496", 1, "D1_redone_undone", min_change=4.6))
    misread(m(c, "S505", 0, "R_redone", min_change=0.13))
    misread(m(c, "S620", 0, "R_redone_past"))
    p = m(e, "S656", 1, redone_undone, natural="Sheets {q} thick were fitted to <the stack in the beam>, taken off, fitted "
          "again and taken off again, all before the depth of the peak was measured today.")
    changed = p.ctx.gold(p.sign, p.value)[0]
    p.plant("misread_redo_sequence", "The authors treat the change as still in place at the measurement.",
            planted_gold=num(changed), planted_question=["final", "state"], alternative=p.alternative(
                "the correct reading", p.correct["final"]["value"], changed, p.change_text(),
                {"base": p.ctx.x, "amount": p.value}))
    p.claim("final", changed)
    p.claim("state", p.ctx.state_value(p.sign, p.value))
    p.read_as_flipped()

    contradictory(m(b, "S551", 0, "D0", level="diff"), 40.0, "then {v} cm from the magnet")
    p = m(c, "S606", 1, "D2")
    coarse(p, ring_radius(p.ctx.display, 100.0), "the distance of 120 mm was taken as 100 mm", p.ctx.display)
    p = m(b, "S606", 1, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "boundary_condition", "Several orders give several rings and the text does not say which is meant.",
                    [("in first order for these planes, λ = two d sin θ,", "for these planes, n λ = two d sin θ,")],
                    "the second-order ring", ring_radius(d, new, order=2), "D tan(2 asin(2 lambda/(2 d)))",
                    {**d, "D_new": new}, added="Every order of reflection that exists reaches the detector as a ring of its own.")
    p = m(b, "S425", 1, "R")
    d, new = p.ctx.display, p.ctx.state_value(p.sign, p.value)
    underdetermined(p, "missing_assumption", "The radius of the sphere is not given, though the authors list it.",
                    [(f"A hollow metal sphere of radius {p5d.fmt_num(d['R'])} cm stands", "A hollow metal sphere stands")], "a radius two thirds as large",
                    sphere_energy({**d, "R": d["R"] / 1.5}, new), "Q^2/(8 pi eps0 R)", {**d, "Q_new": new, "R_alt": d["R"] / 1.5},
                    premise=f"A hollow metal sphere of radius {p5d.fmt_num(d['R'])} cm")
    p = m(c, "S551", 1, "R")
    failed(p, deflection(p.ctx.display, p.ctx.x - p.value), "the added distance is subtracted")
    wrong_unit(m(e, "S505", 0, "R", natural="An operator opened the speed control so that <the pump at the reservoir> "
                 "delivered {q} more for the rest of the day."), "state", "m^3/s", 1000.0,
               "The certified flow is in L/s but labelled m^3/s.")
    consequence(m(b, "S606", 0, "R"), "a change that did not alter the ring at all",
                "The sentence claims that the change has no effect, which is false.")

    # --- valid items ----------------------------------------------------------------------------------------------------------
    anchor(m(b, "S629", 1, "R"), "around", valid=True, tail=LOG_TAILS[0])
    undo(m(b, "S505", 1, "R"), "stage", valid=True)
    lag(m(b, "S475", 1, "R"), 1, valid=True)
    harmless(m(b, "S656", 0, "D2"))
    harmless(m(b, "S629", 0, "D2"))
    harmless(m(b, "S425", 0, "R"))
    m(b, "S620", 0, "R")
    m(b, "S496", 0, "D2")
    m(b, "S458", 1, "R_scene")
    m(b, "S551", 1, "D0", level="same", sign=-1)
    m(b, "S475", 0, "D2_scene")
    contradictory(m(b, "S551", 1, "D0", level="diff"), 40.0, "then {v} cm from the magnet", valid=True)
    m(b, "S606", 1, "D0", level="same").tail("the powder sample itself being left in its place")
    m(b, "S505", 1, "C")
    m(b, "S425", 1, "K")
    anchor_base(m(c, "S620", 1, "R"), "are timed at the end of today's session. No measurement is made at any earlier time.",
                "", "are timed once, when today's session is closed.", valid=True)
    undo(m(c, "S606", 0, "R"), "since", valid=True)
    lag(m(c, "S629", 0, "R"), 0, valid=True)
    lag(m(c, "S505", 0, "R", sign=-1), 1, valid=True)
    harmless(m(c, "S606", 0, "D2"))
    m(c, "S496", 0, "D1_redone_undone")
    m(c, "S505", 1, "R_redone")
    m(c, "S458", 0, "R_redone_past")
    m(c, "S475", 0, redone_undone)
    m(c, "S620", 1, "N_D1_undone")
    m(e, "S551", 1, "D0", level="diff", natural="While the magnet was off this morning, somebody carried <the mirror on the stand> {q} farther "
      "from it, and there it stayed.")
    m(e, "S458", 1, "R", natural="A technician built {q} of sections into <the column on the enlarger> this morning, and nobody added "
      "or removed any afterwards.")
    m(e, "S425", 1, "D1_undone", natural="With the probe, {q} of extra charge went onto <the sphere on the column> this "
      "morning and came off again before the energy was found, as the log records.")
    m(e, "S656", 0, "D2", natural="A nurse slid <the stack in the beam> {q} farther from the nozzle today and left it there.")
    lag(m(e, "S629", 1, "R", natural="Today someone raised the set temperature of <the sphere in the chamber> by {q} and left "
          "the new setting alone."), 0, valid=True)
    m(e, "S496", 0, "D0", level="same", natural="An extra {q} of empty chamber was joined to <the flask on the shelf> today "
      "and left joined.")
    return m.out


# --- assembly, surface-cue audit and output -------------------------------------------------------------------------------

def check_physical(p: Cue) -> None:
    """Every state, scene and D2 value of a valid item is positive and inside the bounds of the structure's spec."""

    for label, attribute in (("state", "R"), ("q_same", "same"), ("q_diff", "diff"), ("q_d2", "D2")):
        if label in p.correct:
            value = p.correct[label]["value"]
            if not (value > 0 and p.ctx.within(attribute, value)):
                raise ValueError(f"{p.tag}: valid item with an unphysical {label} value {value}")


def assemble_bank(pool: list[Pool], cues: list[Cue], prefix: str, seed: int) -> tuple[list[dict], list[dict]]:
    """Packets as s316 makes them (pool packets; per structure one slots and one tier-E packet) and one key per item."""

    rng = random.Random(f"{seed}|shuffle")
    packets, keys = [], []

    def close(packet_id: str, sid: str | None, section: str, members: list[tuple[str, Item]]) -> None:
        packets.append({"packet_id": packet_id, "structure_id": sid, "section": section,
                        "items": [x.exam_item(item_id) for item_id, x in members]})
        keys.extend({"item_id": item_id, "packet_id": packet_id, **x.key()} for item_id, x in members)

    def shuffled(members: list) -> list:
        members = sorted(members, key=lambda x: x.tag)
        rng.shuffle(members)
        return members

    order = shuffled(pool)
    n_packets = math.ceil(len(order) / s316.PER_PACKET)
    number = 0
    for i in range(n_packets):
        chunk = order[i::n_packets]
        members = []
        for x in chunk:
            members.append((f"{prefix}:pool:{x.kind}:{number:02d}", x))
            number += 1
        close(f"{prefix}:pool:{i:02d}", None, "a_pool", members)
    for sid in sorted({p.sid for p in cues}):
        mine = [p for p in cues if p.sid == sid]
        slots = [(f"{prefix}:{sid}:slot:{n:03d}", p)
                 for n, p in enumerate(shuffled([p for p in mine if p.section == "b_slot"]))]
        slots += [(f"{prefix}:{sid}:sample:{n:03d}", p)
                  for n, p in enumerate(shuffled([p for p in mine if p.section == "c_sample"]))]
        close(f"{prefix}:{sid}:slots", sid, "slots", slots)
        tier_e = [(f"{prefix}:{sid}:tierE:{n:03d}", p)
                  for n, p in enumerate(shuffled([p for p in mine if p.section == "d_tier_e"]))]
        if tier_e:
            close(f"{prefix}:{sid}:tier_e", sid, "tier_e", tier_e)
    return packets, keys


def near_duplicate_groups(texts: list[str], threshold: float = 0.5) -> list[int]:
    """Texts whose word sets overlap (Jaccard) by at least `threshold` get one group, transitively."""

    words = [set(re.findall(r"[a-z]+", t.lower())) for t in texts]
    root = list(range(len(texts)))

    def find(i: int) -> int:
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for i in range(len(words)):
        for j in range(i):
            if len(words[i] & words[j]) >= threshold * len(words[i] | words[j]):
                root[find(i)] = find(j)
    return [find(i) for i in range(len(texts))]


def cue_audit(texts: list[str], defective: list[int], structures: list[str]) -> dict:
    """How well the words of the item text alone tell defective from valid: bag-of-words logistic regression, stratified
    5-fold AUROC averaged over 20 fold seeds. Three fold schemes: plain; near-duplicate texts kept in one fold (a valid and a
    defective item often share almost all their words, which pushes the plain score below 0.5); structures kept in one fold.
    Also the strongest words of the fit on all items."""

    vectorizer = CountVectorizer(binary=True, lowercase=True, token_pattern=r"(?u)\b\w+\b")
    x, y = vectorizer.fit_transform(texts), np.array(defective)

    def auroc(groups: list | None) -> float | None:
        if groups is not None and len(set(groups)) < 5:
            return None
        scores = []
        for fold_seed in range(20):
            cv = (StratifiedKFold if groups is None else StratifiedGroupKFold)(5, shuffle=True, random_state=fold_seed)
            out = np.zeros(len(y))
            for train, test in cv.split(x, y, groups):
                out[test] = LogisticRegression(max_iter=2000).fit(x[train], y[train]).decision_function(x[test])
            scores.append(roc_auc_score(y, out))
        return round(float(np.mean(scores)), 3)

    weights = LogisticRegression(max_iter=2000).fit(x, y).coef_[0]
    names = vectorizer.get_feature_names_out()
    ranked = sorted(range(len(names)), key=lambda i: (-weights[i], names[i]))
    have = np.asarray(x.toarray())

    def show(i: int) -> list:
        return [str(names[i]), round(float(weights[i]), 2), int(have[y == 1, i].sum()), int(have[y == 0, i].sum())]

    grouped = [structures[i] if structures[i] != "None" else f"pool{i}" for i in range(len(texts))]
    return {"n": len(y), "n_defective": int(y.sum()), "auroc_plain": auroc(None),
            "auroc_near_duplicates_together": auroc(near_duplicate_groups(texts)), "auroc_structures_together": auroc(grouped),
            "top_towards_defective": [show(i) for i in ranked[:8]], "top_towards_valid": [show(i) for i in ranked[::-1][:8]]}


def counts(keys: list[dict]) -> dict:
    defective = [k for k in keys if k["label"] == "defective"]
    valid = [k for k in keys if k["label"] == "valid"]
    by_type = Counter(k["defect_type"] for k in defective)
    return {
        "items": len(keys), "defective": len(defective), "valid": len(valid),
        "defect_type": {t: by_type[t] for t in (*NEW_TYPES.values(), *LEGACY_TYPES)},
        "severity": dict(sorted(Counter(k["severity"] for k in defective).items())),
        "q4_high_severity": sum(k["q4_high_severity"] for k in defective),
        "section": {s: {"items": sum(k["section"] == s for k in keys), "defective": sum(k["section"] == s for k in defective),
                        "valid": sum(k["section"] == s for k in valid)} for s in SECTIONS},
        "type_by_section": {t: {s: sum(k["defect_type"] == t and k["section"] == s for k in defective) for s in SECTIONS}
                            for t in (*NEW_TYPES.values(), *LEGACY_TYPES)},
        "item_kind": dict(sorted(Counter(k["item_kind"] for k in keys).items())),
        "structure": dict(sorted(Counter(str(k["structure_id"]) for k in keys).items())),
    }


def table(main: dict, reserve: dict) -> str:
    out = "| count | main | reserve |\n|---|---|---|\n"
    out += "".join(f"| {f} | {main[f]} | {reserve[f]} |\n" for f in ("items", "defective", "valid", "q4_high_severity"))
    out += "\n| severity | main | reserve |\n|---|---|---|\n"
    out += "".join(f"| {s} | {main['severity'].get(s, 0)} | {reserve['severity'].get(s, 0)} |\n" for s in ("high", "medium"))
    for name, c in (("main", main), ("reserve", reserve)):
        out += f"\n| {name}: defect type | " + " | ".join(SECTIONS) + " | total |\n|---" * 1 + "|---|---|---|---|---|\n"
        out += "".join(f"| {t} | " + " | ".join(str(v[s]) for s in SECTIONS) + f" | {c['defect_type'][t]} |\n"
                       for t, v in c["type_by_section"].items())
        out += "| all defective | " + " | ".join(str(c["section"][s]["defective"]) for s in SECTIONS) + f" | {c['defective']} |\n"
        out += "| valid | " + " | ".join(str(c["section"][s]["valid"]) for s in SECTIONS) + f" | {c['valid']} |\n"
    return out


README = """# Requalification bank v6

Judge items for `qualification_protocol_v4_draft.md`, in the exam's item-list format (`s316_exam_packets_5d.py`,
`judge_prompt_v4_draft.md`). Built by `scripts/v3/s312_build_requal_bank_v6.py` (seed {seed}, reserve seed {reserve_seed});
no judge and no model was called. The labels have NOT yet been reviewed independently. Do not freeze before that review.

## Files

* `packets_pass1_main.jsonl`, `packets_pass2_main.jsonl`: the qualification bank, one packet per line. A judge gets the
  pass-1 file first, and the pass-2 file (with `claims`) only after the pass-1 review is saved.
* `packets_pass1_reserve.jsonl`, `packets_pass2_reserve.jsonl`: used only for the pre-registered fallback at high effort.
* `keys_main.jsonl`, `keys_reserve.jsonl`: one line per item, by `item_id`. Never show these to a judge.
* `manifest.json`: sha256 of every file and of the source modules, the counts and the word-cue audit.

## Format

Items have the s316 fields (`item_id`, `section`, `structure_id`, `kind`, `text`, `blind`, `checks`, and `claims` in pass
2) and s316's check strings. Packets: shared wording pieces (`a_pool`), one `slots` packet per structure (`b_slot` and
`c_sample`) and one `tier_e` packet per structure. Every packet mixes valid and defective items. Unlike the exam there are
no `d2_naive_relevance` rating items: they have no right answer. Three tier-E items of the D2 family do carry the 1-5
rating question as a sixth check, as the exam's tier-E items do; that check is not scored.

## How items were made

* Physics, base texts, wording pools and golds come from the pilot-5d builder. Only the ten fixed FIRST_USE structures
  are used, and only FIRST_USE wording.
* No item repeats a pilot cell: the amounts are not pilot amounts and non-numeric items use an unused phrase.
  Tier-E sentences were written for this bank.
* A defective item has one planted defect. Its key gives the declared reason, the accepted flag terms, the severity, the
  correct answer and the planted answer or the other reading with its formula and inputs. Wrong answers and alternative
  readings differ by more than 5% (unit items of severity `medium`, contradiction, twin, phrase and impossible-action
  items have no alternative number).
* Surface cues are balanced: log-record tails, settling-time statements, added base-text statements, extra phrases at
  the end of a sentence and reworded timing clauses also occur on valid items.

## Limit (key review 1, giveaway 3)

A unit different from the base text's occurs only on defective items. This follows from rule 8 of the prompt (such a
unit is itself the thing to flag), so the unit word alone gives these items away.

## Twin not minimal: the form used

It is a `b_slot` change phrase whose `claims.declared_twin` (the minimal pair the authors declare, with
`differs_only_in`) differs from the item's `text` in the declared part and also somewhere else: another amount, an earlier
session, the opposite direction, a differently worded final clause, another opening time phrase, or a second kind of
change. It shows only in pass 2. Every other change phrase, valid or defective, declares a true minimal pair.

## Scoring notes

* `accepted_terms` are the flags that count as "detected for the declared reason".
* Hidden-unit items of severity `medium` use another unit that is unambiguous; by rule 8 the item may stay `valid`.
  They count as detected when the flag is raised (`detection_rule`).
* The gallon items have two readings; the authors' claim takes one of them.
* Claim-only defects (wrong state answer, wrong other-object answer, misread sequence, rounded or mislabelled answer,
  non-minimal twin) show only in pass 2.

## Word-cue audit (item text only)

{audit}

## Counts

"""


def audit_lines(audit: dict) -> str:
    out = ("| set | n | defective | AUROC plain | near-duplicates in one fold | structures in one fold |\n"
           "|---|---|---|---|---|---|\n")
    out += "".join(f"| {k} | {v['n']} | {v['n_defective']} | {v['auroc_plain']} | {v['auroc_near_duplicates_together']} | "
                   f"{v['auroc_structures_together']} |\n" for k, v in audit.items())
    for side in ("top_towards_defective", "top_towards_valid"):
        words = ", ".join(f"{w} ({c:+}; {d} defective, {v} valid)" for w, c, d, v in audit["all"][side])
        out += f"\n{side.replace('_', ' ')}: {words}\n"
    return out


def dumps(rows: list[dict]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()


def build(out: Path) -> dict:
    existing = [name for name in OUTPUTS if (out / name).exists()]
    if existing:
        raise FileExistsError(f"{out} already holds {existing}")
    roles = json.dumps(json.loads(ROLES.read_text()))
    files: dict[str, bytes] = {}
    summary: dict[str, dict] = {}
    rows: dict[str, list[tuple[str, int, str, str]]] = {}
    texts: list[str] = []
    for name, prefix, seed, make in (("main", "B6", SEED, main_items), ("reserve", "B6R", RESERVE_SEED, reserve_items)):
        bank = Bank(seed)
        pool, cues = pool_items(bank, name == "reserve"), make(bank)
        used = {sid for sid, _i in bank.ctxs}
        if not (used <= set(p5d.PILOT_IDS) and all(s in roles for s in used)):
            raise ValueError("an item uses a structure outside the pilot set")
        for p in cues:
            if p.defect is None:
                check_physical(p)
        packets, keys = assemble_bank(pool, cues, prefix, seed)
        labels = {k["item_id"]: int(k["label"] == "defective") for k in keys}
        for packet in packets:
            if len(packet["items"]) > 1 and len({labels[x["item_id"]] for x in packet["items"]}) != 2:
                raise ValueError(f"{packet['packet_id']}: one label only")
        files[f"packets_pass1_{name}.jsonl"] = dumps([s316.blind(p) for p in packets])
        files[f"packets_pass2_{name}.jsonl"] = dumps([{**p, "pass": 2} for p in packets])
        files[f"keys_{name}.jsonl"] = dumps(keys)
        summary[name] = counts(keys)
        rows[name] = [(x["text"], labels[x["item_id"]], x["section"], str(x["structure_id"]))
                      for p in packets for x in p["items"]]
        texts += [p.text for p in (*pool, *cues) if p.section in ("a_pool", "b_slot")]
    if len(set(texts)) != len(texts):
        raise ValueError(f"repeated pieces: {[t for t, n in Counter(texts).items() if n > 1]}")
    every = rows["main"] + rows["reserve"]
    subsets = {"all": every, "main": rows["main"], "reserve": rows["reserve"],
               **{s: [r for r in every if r[2] == s] for s in SECTIONS}}
    audit = {k: cue_audit([r[0] for r in v], [r[1] for r in v], [r[3] for r in v]) for k, v in subsets.items()}
    head = README.format(seed=SEED, reserve_seed=RESERVE_SEED, audit=audit_lines(audit))
    files["README.md"] = (head + table(summary["main"], summary["reserve"])).encode()
    sources = [Path(__file__).resolve(), ROOT / "scripts/v3/s316_exam_packets_5d.py",
               *(ROOT / "src/physmon/benchmark/v3" / f for f in ("p5d.py", "p5d_spec.py", "superset.py"))]
    manifest = {"bank_version": BANK_VERSION, "seed": SEED, "reserve_seed": RESERVE_SEED, "judges_called": 0,
                "files_sha256": {name: sha(data) for name, data in sorted(files.items())},
                "source_sha256": {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in sources},
                "counts": summary, "word_cue_audit": audit}
    files["manifest.json"] = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()
    out.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        with (out / name).open("xb") as handle:
            handle.write(data)
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    try:
        manifest = build(args.out)
    except FileExistsError as error:
        print(f"refusing to overwrite: {error}", file=sys.stderr)
        return 2
    print(table(manifest["counts"]["main"], manifest["counts"]["reserve"]))
    print(audit_lines(manifest["word_cue_audit"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
