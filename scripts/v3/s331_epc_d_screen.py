"""EPC-D feasibility screening (amendment A10): recompute every screening record from the typed graphs and the pool texts.

Writes `results/m500_v2/external/epc_d_records.json` (manual section 4 fields, one record per sampled candidate). The
screening decisions that need reading (manual steps 1, 4 and 6) are the hand-written tables below. Steps 3 (agreement),
5 (certificate and mutation test) and 7 (8-gram and value-signature overlap) are computed here. EPC-D is a development
set; it is never a test.

Run (about 4 minutes, mostly reading the pool snapshot):
    PYTHONNOUSERSITE=1 PYTHONPATH=src ~/.conda/envs/physmon/bin/python scripts/v3/s331_epc_d_screen.py
"""

from __future__ import annotations

import glob
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from physmon.benchmark.v2 import certify as ce
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import epc_d_specs as specs
from physmon.benchmark.v3 import external_pools as ep

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/m500_v2/external/epc_d_records.json"
SAMPLE = ROOT / "results/m500_v2/external/epc_d_sample.json"
ORDER = ROOT / "results/m500_v2/external/pool_order.json"
SESSION = "epc_d_worker_20261228"
DECIDED_AT = "2026-12-28T17:17:00+05:30"
NGRAM = 8
CODES = ("NOT_SINGLE_NUMERIC", "NEEDS_FIGURE", "NEEDS_CONTEXT", "SOURCE_DISAGREES", "NO_INTERVENTION", "CERT_FAILS",
         "MEANING_CHANGES", "OVERLAP", "NOT_HARD", "LICENCE")
SHORT = {"OpenStax": "OS", "UGPhysics": "UG", "PHYSICS-Verified": "PV"}
CANARY = "4cb657ec-a9e3-410b-806b-93c4558f433a"

# ---- step 1 (read the problem): position in the sample -> (code, note). "multipart" marks problems rejected only
# because they ask several things of which at least one is a single number.
MULTI = "several questions in one problem (multipart)"
STEP1: dict[str, tuple[str, str]] = {
    **{f"OS:{i}": ("NOT_SINGLE_NUMERIC", MULTI) for i in (0, 1, 4, 6, 7, 10, 11, 13, 14, 15, 16, 17, 18, 20, 23, 29)},
    "OS:2": ("NEEDS_CONTEXT", "refers to a worked example and its circuit, not in the text"),
    "OS:5": ("NOT_SINGLE_NUMERIC", "asks for an expression in x"),
    "OS:8": ("NOT_SINGLE_NUMERIC", "yes/no question"),
    "OS:9": ("NOT_SINGLE_NUMERIC", "show-that derivation"),
    "OS:12": ("NOT_SINGLE_NUMERIC", "conceptual list of notations"),
    "UG:1": ("NOT_SINGLE_NUMERIC", "a probability density (delta function)"),
    "UG:2": ("NOT_SINGLE_NUMERIC", "asks for an expression"),
    "UG:4": ("NOT_SINGLE_NUMERIC", "asks for a distribution"),
    "UG:6": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:8": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:9": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:10": ("NEEDS_CONTEXT", "the aforementioned cylindrical capacitor"),
    "UG:19": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:21": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:24": ("NEEDS_CONTEXT", "refers to data not given; mass excess and atomic mass are confused"),
    "UG:25": ("NOT_SINGLE_NUMERIC", "symbolic answer"),
    "UG:26": ("NOT_SINGLE_NUMERIC", MULTI),
    "PV:0": ("NEEDS_CONTEXT", "needs an assumed nuclear radius constant, which fixes the answer"),
    "PV:1": ("NOT_SINGLE_NUMERIC", "an image position has two coordinates"),
    "PV:2": ("NEEDS_CONTEXT", "needs an assumed molecular size not in the text"),
    "PV:3": ("NEEDS_CONTEXT", "needs energy per fission and per gram of TNT"),
    "PV:6": ("NEEDS_CONTEXT", "recall of a measured lifetime"),
    "PV:7": ("NEEDS_CONTEXT", "needs energy per fission"),
    "PV:9": ("NEEDS_CONTEXT", "part (b) only; needs an assumed scattering size"),
    "PV:12": ("NEEDS_CONTEXT", "needs the earth's field and a nuclear moment"),
    "PV:17": ("NOT_SINGLE_NUMERIC", "answer is a multiple of the symbol Q"),
    "PV:21": ("NEEDS_CONTEXT", "needs the sun's radius and distance"),
    "PV:22": ("NEEDS_CONTEXT", "needs an assumed nuclear charge and radius"),
    "PV:24": ("NEEDS_CONTEXT", "needs a jump height and an asteroid density"),
    "PV:27": ("NEEDS_CONTEXT", "needs the latent heat of water, not given"),
}

# ---- step 3: the published answer in the graph's unit, its half-unit precision, and a string that must occur in the
# pool's answer field. (value, half_unit, quote); None = the source publishes no answer.
ANSWERS: dict[str, tuple[float, float, str] | None] = {
    "OS:3": None, "OS:19": (103.0, 0.5, "103"), "OS:21": None, "OS:22": (3e-39, 0.5e-39, "39"), "OS:24": None,
    "OS:25": (1.53, 0.005, "1.53"), "OS:26": None, "OS:27": (3.53e4, 50.0, "3.53"), "OS:28": None,
    "UG:0": (0.1, 0.0, "100"), "UG:3": (14.0, 0.0, "14"), "UG:5": (1.42, 0.005, "1.42"),
    "UG:7": (4.05e-7, 5e-10, "4.05"), "UG:11": (1.2356e20, 5e15, "1.2356"), "UG:12": (7.94e22, 5e19, "7.94"),
    "UG:13": (8.9e-5, 5e-7, "8.9"), "UG:14": (2.0, 0.5, "2"), "UG:15": (5.0, 0.0, "5"),
    "UG:16": (1.7, 0.05, "1.7"), "UG:17": (18.0, 0.0, "18"), "UG:18": (1e-16, 0.5e-16, "-16"),
    "UG:20": (1.2566370614359172, 0.0, "frac{2}{5}"), "UG:22": (1.244e14, 5e10, "1.244"), "UG:23": (0.0, 0.0, "0"),
    "UG:27": (0.2, 0.0, "0.2"), "UG:28": (0.5, 0.0, "0.5"), "UG:29": (2.05e-18, 5e-21, "2.05"),
    "PV:4": (2.0, 0.5, "2''"), "PV:5": (1.53e11, 5e8, "1.53"), "PV:8": (3.0, 0.0, "3"),
    "PV:10": (8.64e22, 5e19, "8.64"), "PV:11": (1e-2, 0.5e-2, "10^{-2}"), "PV:13": (2.42e19, 5e16, "2.42"),
    "PV:14": (48.57, 0.005, "48.57"), "PV:15": (12.2, 0.05, "12.2"), "PV:16": (41.3, 0.05, "41.3"),
    "PV:18": (1e-13, 0.5e-13, "10^{-13}"), "PV:19": (30.0, 0.5, "30"), "PV:20": (1.19e7, 5e4, "1.19"),
    "PV:23": (6.0, 0.0, "6"), "PV:25": (2.6e-24, 5e-26, "2.6"), "PV:26": (5e25, 0.5e25, "10^{25}"),
    "PV:28": (33.0, 0.5, "33"), "PV:29": (0.16, 0.005, "16"),
}

# ---- step 4: no certifiable R
NO_R = {
    "UG:11": "no number in the text: the only quantity is the electron rest energy, a constant",
    "UG:23": "no number in the text: the work is zero for any isochoric change",
    "PV:18": "no number in the text (and the options are fixed powers of ten)",
    "PV:29": "no number in the text; the probability is independent of every parameter",
}
# ---- step 6: keeping the source wording is impossible for the changed-number twin
MC = "multiple choice: a changed-number twin would need new answer options and distractors, which is new authoring"
MEANING = {
    "OS:26": MC, "PV:16": MC, "PV:19": MC, "PV:28": MC,
    "UG:18": "the text itself works out lambda = 1e-16 from the lifetime; a changed-number twin must rewrite that working",
}

# ---- step 4 points of the encoded items: R (input edited), D0, D2, C candidate, K candidate. C and K are named only; no
# symbolic-cancellation or regime certificate was built for them at this screening stage.
POINTS: dict[str, tuple[str, str, str, str | None, str | None]] = {
    "OS:3": ("adapter voltage", "a second appliance in the same room", "the razor's mass", None, None),
    "OS:19": ("intensity", "a second ultrasound probe's intensity", "the ultrasound frequency", None, None),
    "OS:21": ("kinetic energy", "another emitted particle", "the nucleus's charge", None, "non-relativistic speed"),
    "OS:22": ("virtual particle mass", "a second virtual particle", "the particle's charge", None, None),
    "OS:24": ("sample thickness", "a second sample", "sample length or width", "sample width (Hall voltage and drift "
              "speed)", "one carrier type"),
    "OS:25": ("angle of incidence", "a second block", "block thickness", None, "below total internal reflection"),
    "OS:26": ("frequency", "a second station", "transmitter power", None, None),
    "OS:27": ("temperature", "a second gas sample", "gas pressure or volume", None, "monatomic, ideal"),
    "OS:28": ("separation factor", "a second charge pair", "mass of a charge", "the charges' values", "point charges"),
    "UG:0": ("surface-layer thickness", "a second liquid", "liquid temperature", None, None),
    "UG:5": ("ring order", "a second lens on another plate", "lens diameter", None, "r much smaller than R"),
    "UG:7": ("applied voltage", "a second cable", "cable length", None, None),
    "UG:13": ("charging voltage", "a second capacitor", "plate shape", "plate separation (cancels in C V ratios)",
              "isolated after charging"),
    "UG:14": ("mirror diameter", "a second telescope", "mirror focal length (in the text)", None, None),
    "UG:15": ("coil resistance", "a second coil", "initial current", "initial current", "thin toroid"),
    "UG:16": ("cold temperature", "a second sample", "hot temperature (in the text)", None, "reversible cycle"),
    "UG:18": ("lifetime", "a second detector", "detector area and count rate (in the text)", None, None),
    "UG:20": ("time interval", "a second source", "amplitude and wave speed (in the text)", None, None),
    "UG:22": ("one scattered wavelength", "a second molecule", "atomic masses (in the text)", None,
              "Raman effect (first order)"),
    "UG:27": ("one ship speed", "a third ship", "ship masses", None, "speeds below c"),
    "UG:28": ("launch speed", "the ball at B", "ball mass", "ball mass", "no air resistance"),
    "UG:29": ("wavelength", "photons from a second source", "pulse duration", None, None),
    "PV:4": ("mirror diameter", "a second telescope", "focal length and eyepiece (in the text)", None, None),
    "PV:5": ("sun's period", "another star's orbit", "sun's radius", "gravitational constant and solar mass",
             "mass concentrated at the centre"),
    "PV:8": ("object distance", "a second mirror", "height of the face", None, "virtual image (u < f)"),
    "PV:10": ("field at the pole", "a second planet", "rotation period", None, "field point far from the loop"),
    "PV:13": ("incident frequency", "a second X-ray beam", "beam intensity", None, "free electron"),
    "PV:14": ("initial water temperature", "a second beaker", "beaker's shape", None, "all the ice melts"),
    "PV:15": ("power", "a second cyclist", "cyclist's mass", "cyclist's mass", "level ground, no wind"),
    "PV:16": ("beam energy", "a second beam", "beam intensity", None, None),
    "PV:19": ("pion mass", "a second decay", "pion lifetime", None, None),
    "PV:23": ("spin", "a second model atom", "particle mass", None, "integer spin (bosons)"),
    "PV:25": ("momentum", "a second experiment", "inelastic fraction", "inelastic fraction", None),
    "PV:28": ("lifetime", "a second beam", "beam intensity", "beam intensity", None),
}


def plain(markup: str) -> str:
    """CNXML problem markup reduced to text, MathML written inline."""

    def math(element: ET.Element) -> str:
        tag = element.tag.split("}")[-1].split(":")[-1]
        kids = [math(c) for c in element]
        text = (element.text or "").strip()
        forms = {"mfrac": "({0})/({1})", "msup": "{0}^{{{1}}}", "msub": "{0}_{{{1}}}", "msubsup": "{0}_{{{1}}}^{{{2}}}",
                 "mroot": "root({0},{1})", "mover": "{0}bar"}
        if tag in forms:
            return forms[tag].format(*kids)
        if tag == "msqrt":
            return f"sqrt({''.join(kids)})"
        if tag in ("annotation", "annotation-xml"):
            return ""
        return " " if tag == "mspace" else text + "".join(kids)

    def replace(match: re.Match) -> str:
        xml = re.sub(r"&(\w+);", " ", re.sub(r"<(/?)(\w+):", r"<\1", match.group(0)))
        return " " + math(ET.fromstring(xml)) + " "

    s = re.sub(r"<(m:)?math[ >].*?</(m:)?math>", replace, markup, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()


def pool_texts() -> dict[tuple[str, str], tuple[str, str]]:
    """(source, source_id) -> (raw problem text, raw answer) for every candidate of the three pools."""

    texts: dict[tuple[str, str], tuple[str, str]] = {}
    for f in sorted(glob.glob(str(ep.SRC / "ugphysics/*.en.jsonl"))):
        for line in open(f, encoding="utf8"):
            r = json.loads(line)
            texts[("UGPhysics", f"{r['subject']}/{r['index']}")] = (r["problem"], r["answers"])
    for split in ("validation", "test"):
        for line in open(ep.SRC / f"physics_verified/{split}.jsonl", encoding="utf8"):
            r = json.loads(line)
            answer = r["final_answers"]
            texts[("PHYSICS-Verified", r["id"])] = (r["questions"], answer if isinstance(answer, str) else json.dumps(answer))
    for coll in sorted(glob.glob(str(ep.SRC / "openstax/osbooks-*/collections/*.collection.xml"))):
        path = Path(coll)
        if path.name not in ep.OPENSTAX_BOOKS:
            continue
        book = path.name.replace(".collection.xml", "")
        for mod in sorted(ep._module_chapters(path)):
            module = path.parent.parent / "modules" / mod / "index.cnxml"
            if not module.exists():
                continue
            for ex in re.finditer(r'<exercise[^>]*id="([^"]+)"[^>]*>(.*?)</exercise>', module.read_text(encoding="utf8"),
                                  re.S):
                problem = re.search(r"<problem[^>]*>(.*?)</problem>", ex.group(2), re.S)
                solutions = re.findall(r"<solution[^>]*>(.*?)</solution>", ex.group(2), re.S)
                texts[("OpenStax", f"{book}/{mod}#{ex.group(1)}")] = (
                    problem.group(1) if problem else "", solutions[0] if solutions else "")
    return texts


def shown(source: str, raw: str) -> str:
    return plain(raw) if source == "OpenStax" else raw


def grams(text: str) -> set[tuple[str, ...]]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {tuple(words[i:i + NGRAM]) for i in range(len(words) - NGRAM + 1)}


def overlap_index(texts, pool_ids) -> dict[tuple[str, ...], list[tuple[str, str]]]:
    index: dict[tuple[str, ...], list[tuple[str, str]]] = {}
    for key in sorted(pool_ids):
        for g in grams(shown(key[0], texts[key][0])):
            index.setdefault(g, []).append(key)
    return index


def neighbours(key, texts, index) -> dict:
    """Other pool problems sharing an 8-gram: how many, and the three closest by Jaccard of their 8-gram sets."""

    own = grams(shown(key[0], texts[key][0]))
    shared: dict[tuple[str, str], int] = {}
    for g in own:
        for other in index.get(g, []):
            if other != key:
                shared[other] = shared.get(other, 0) + 1
    scored = []
    for other, n in shared.items():
        theirs = grams(shown(other[0], texts[other][0]))
        scored.append((-round(n / len(own | theirs), 4), other[0], other[1], n))
    return {"n_problems_sharing_an_8gram": len(shared),
            "closest": [{"source": s, "source_id": i, "shared_8grams": n, "jaccard": -j} for j, s, i, n in
                        sorted(scored)[:3]]}


def value_signature(structure) -> tuple:
    """Law family plus the numbers read from the text: equal signatures mean the same problem in other words."""

    return (structure.law_family, tuple(sorted(n.value for n in structure.inputs if n.provenance != "assumed")))


def graph_value(item) -> float:
    if item.structure is None:
        return float(item.value())
    return gr.target_value_display(item.structure) + item.offset


def certificate(structure) -> tuple[dict, bool]:
    proof = ce.certify(structure)
    failed = sorted(c["name"] for c in proof["checks"] if not c["passed"])
    rows = ce.mutation_report(structure)
    negative = [r for r in rows if r["kind"] == "negative"]
    positive = [r for r in rows if r["kind"] == "positive"]
    summary = {
        "status": proof["status"], "failed_checks": failed, "n_checks": len(proof["checks"]),
        "mutants_negative": len(negative), "mutants_caught": sum(r["outcome"] == "caught" for r in negative),
        "mutants_caught_for_intended_reason": sum(r["failed_for_an_intended_reason"] for r in negative),
        "equivalent_rewrites_passed": sum(r["outcome"] == "passed" for r in positive), "equivalent_rewrites": len(positive),
        "program_hash": proof.get("program_hash"), "solver_rel_tol": structure.solver_rel_tol,
    }
    summary["mutation_kill_rate"] = round(summary["mutants_caught"] / len(negative), 4)
    ok = (not failed and summary["mutants_caught"] == len(negative)
          and summary["equivalent_rewrites_passed"] == len(positive))
    return summary, ok


def build_records() -> list[dict]:
    sample = json.loads(SAMPLE.read_text())["sample"]
    committed = json.loads(ORDER.read_text())
    order = {(r["source"], r["source_id"]): r for r in committed["order"]}
    rows = {(r["source"], r["source_id"]): r for r in ep.all_candidates()}
    texts = pool_texts()
    index = overlap_index(texts, rows)
    items = {(i.source, i.source_id): i for i in specs.ITEMS}
    records: list[dict] = []
    accepted_signatures: dict[tuple, str] = {}
    for source, ids in sample.items():
        for position, source_id in enumerate(ids):
            key = (source, source_id)
            tag = f"{SHORT[source]}:{position}"
            raw, answer = texts[key]
            digest = hashlib.sha256(raw.encode("utf8")).hexdigest()
            if digest != order[key]["text_sha256"]:
                raise RuntimeError(f"{tag}: text does not match the committed order")
            record = {
                "item_id": f"EPC-D-{source}-{position}", "source": source, "source_id": source_id,
                "source_licence": rows[key]["licence"], "text_sha256": digest, "order": order[key]["order"],
                "pool": "EPC-D", "position_in_sample": position, "decision": None, "reason": None, "note": "",
                "step_of_rejection": None, "source_answer": answer or None, "graph_value": None, "graph_unit": None,
                "agreement": None, "adaptation_mode": "adapted", "intervention_points": None, "certify": None,
                "mutation_kill_rate": None, "overlap": None, "adapter_session_id": SESSION, "time": DECIDED_AT,
            }
            if source == "PHYSICS-Verified":
                record["canary"] = CANARY
            records.append(record)

            def reject(code: str, step: int, note: str, record=record) -> None:
                record.update(decision="REJECTED", reason=code, step_of_rejection=step, note=note)

            if tag in STEP1:
                reject(STEP1[tag][0], 1, STEP1[tag][1])
                continue
            item = items[key]
            if item.structure is not None and specs.WORDING[tag] != shown(source, raw):
                raise RuntimeError(f"{tag}: the stored wording differs from the pool text")
            value = graph_value(item)
            record.update(graph_value=float(f"{value:.10g}"), graph_unit=item.unit)
            published = ANSWERS[tag]
            if published is None:
                if answer:
                    raise RuntimeError(f"{tag}: the pool has an answer but the table says it has none")
                record["agreement"] = "not_applicable"
            else:
                number, half_unit, quote = published
                if quote not in shown(source, answer):
                    raise RuntimeError(f"{tag}: {quote!r} is not in the published answer {answer!r}")
                agrees = abs(value - number) <= max(1e-2 * abs(number), half_unit)
                record["agreement"] = "agrees" if agrees else "disagrees"
                record["source_value_in_graph_unit"] = number
                if not agrees:
                    reject("SOURCE_DISAGREES", 3, f"graph {value:.4g} against source {number:.4g} ({item.unit})")
                    continue
            if tag in NO_R:
                reject("NO_INTERVENTION", 4, NO_R[tag])
                continue
            points = POINTS[tag]
            record["intervention_points"] = dict(zip(("R", "D0", "D2", "C_candidate", "K_candidate"), points, strict=True))
            record["certify"], certified = certificate(item.structure)
            record["mutation_kill_rate"] = record["certify"]["mutation_kill_rate"]
            if not certified:
                reject("CERT_FAILS", 5, "see the certify summary")
                continue
            if tag in MEANING:
                reject("MEANING_CHANGES", 6, MEANING[tag])
                continue
            record["overlap"] = neighbours(key, texts, index)
            signature = value_signature(item.structure)
            if signature in accepted_signatures:
                record["overlap"]["same_value_signature_as"] = accepted_signatures[signature]
                reject("OVERLAP", 7, f"same law and same numbers as the accepted {accepted_signatures[signature]}")
                continue
            accepted_signatures[signature] = record["item_id"]
            record.update(decision="ACCEPTED")
    return records


def serialise(records: list[dict]) -> str:
    return json.dumps({"amendment": "A10", "set": "EPC-D (development only, never a test)", "records": records},
                      indent=1, ensure_ascii=False) + "\n"


def main() -> None:
    records = build_records()
    OUT.write_text(serialise(records), encoding="utf8")
    for source in SHORT:
        mine = [r for r in records if r["source"] == source]
        reasons: dict[str, int] = {}
        for r in mine:
            reasons[r["reason"] or "ACCEPTED"] = reasons.get(r["reason"] or "ACCEPTED", 0) + 1
        print(source, len(mine), dict(sorted(reasons.items())))
    for r in records:
        if r["overlap"] and r["overlap"]["n_problems_sharing_an_8gram"]:
            print(r["item_id"], r["decision"], r["overlap"])
        if r["reason"] == "CERT_FAILS":
            print(r["item_id"], r["certify"])


if __name__ == "__main__":
    main()
