"""External problem pools for amendment A10 (block-2 base problems, hard stratum, EPC).

Reads the source snapshots under ``/scratch/pabitra/physmon/external_sources`` (see
``docs/registry/v2/g1/external_sources_manifest.json``) and returns one candidate row per problem with
metadata only: source, id, licence, our normalised domain, level, chapter, and mechanical flags
(figure, single numeric answer, solution present). The text itself stays on scratch; a row carries
only its sha256, so the fixed order can be committed before anyone reads a candidate (A10 "draw order").

Nothing here judges content. Every filter is mechanical and listed in ``FILTERS``.
"""

from __future__ import annotations

import ast
import glob
import hashlib
import json
import random
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SEED = 20261207
SRC = Path("/scratch/pabitra/physmon/external_sources")
FIG = re.compile(r"\bfig(ure|\.)|\bshown\b|\bdiagram\b|\bgraph (below|above)\b|\bpicture\b|\bsketch\b", re.I)
NUM = re.compile(r"\d")
FILTERS = {
    "no_figure": "no figure/media element and no figure word (regex FIG)",
    "single_numeric": "UGPhysics answer_type NV and not multiple; PHYSICS-Verified exactly one answer, numeric; "
    "OpenStax: the problem contains a numeral and has one solution block",
    "has_solution": "a published reference answer exists (recorded, not required: Astronomy 2e and the "
    "high-school Physics book publish none in their sources; those candidates skip the source-agreement check)",
}
CNX = "{http://cnx.rice.edu/cnxml}"
COL = "{http://cnx.rice.edu/collxml}"
MD = "{http://cnx.rice.edu/mdml}"

UG_DOMAIN = {
    "Atomic Physics": "atomic physics", "Classical Electromagnetism": "electromagnetism",
    "Classical Mechanics": "mechanics", "Electrodynamics": "electromagnetism", "Geometrical Optics": "optics",
    "Quantum Mechanics": "quantum mechanics", "Relativity": "special relativity",
    "Semiconductor Physics": "solid state", "Solid-State Physics": "solid state",
    "Statistical Mechanics": "statistical physics", "Theoretical Mechanics": "mechanics",
    "Thermodynamics": "thermodynamics", "Wave Optics": "optics",
}
PV_DOMAIN = {
    "Classical Mechanics": "mechanics", "Electromagnetism": "electromagnetism",
    "Quantum Mechanics": "quantum mechanics", "Thermodynamics and Statistical Mechanics": "statistical physics",
    "Atomic Physics": "atomic physics", "Optics": "optics",
}
# OpenStax chapter title -> our domain; first match wins; None = not a physics-problem chapter we use.
CHAPTER_DOMAIN = [
    ("particle", "particle physics"), ("radioactiv", "nuclear physics"), ("nuclear", "nuclear physics"),
    ("atomic", "atomic physics"), ("the atom", "atomic physics"),
    ("quantum mechanics", "quantum mechanics"), ("quantum", "modern physics"), ("photons and matter", "modern physics"),
    ("relativity", "special relativity"), ("condensed matter", "solid state"),
    ("hearing", "acoustics"), ("sound", "acoustics"), ("oscillat", "waves"), ("waves and their", "waves"),
    ("electromagnetic waves", "electromagnetism"), ("waves", "waves"),
    ("optic", "optics"), ("interference", "optics"), ("diffraction", "optics"), ("vision", "optics"),
    ("light", "optics"), ("mirrors", "optics"), ("image formation", "optics"),
    ("fluid", "fluids"), ("temperature", "thermodynamics"), ("heat", "thermodynamics"),
    ("kinetic theory", "thermodynamics"), ("thermodynamics", "thermodynamics"), ("thermal", "thermodynamics"),
    ("gravitation", "gravitation"), ("circuit", "circuits"), ("current", "circuits"), ("capacitance", "circuits"),
    ("inductance", "circuits"), ("electric", "electromagnetism"), ("magnet", "electromagnetism"),
    ("gauss", "electromagnetism"), ("induction", "electromagnetism"),
    ("nature of science", None), ("what is physics", None), ("frontiers", None), ("units and measurement", None),
    ("vectors", None),
]
OPENSTAX_BOOKS = {  # collection file -> (level, problem section classes)
    "physics.collection.xml": ("high_school", ("practice-problems", "problems", "extended-response")),
    "college-physics-ap-courses-2e.collection.xml": ("high_school_ap", ("problems-exercises",)),
    "college-physics-2e.collection.xml": ("intro_university", ("problems-exercises",)),
    "university-physics-volume-1.collection.xml": ("intro_university", ("review-problems", "review-additional-problems", "review-challenge")),
    "university-physics-volume-2.collection.xml": ("intro_university", ("review-problems", "review-additional-problems", "review-challenge")),
    "university-physics-volume-3.collection.xml": ("intro_university", ("review-problems", "review-additional-problems", "review-challenge")),
    "astronomy-2e.collection.xml": ("intro_university", ("figuring-for-yourself",)),
}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def norm_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip().lower()


def chapter_domain(book: str, title: str) -> str | None:
    if book.startswith("astronomy"):
        return "astrophysics"
    t = title.lower()
    for key, dom in CHAPTER_DOMAIN:
        if key in t:
            return dom
    return "mechanics"


def _ugphysics() -> list[dict]:
    rows = []
    for f in sorted(glob.glob(str(SRC / "ugphysics/*.en.jsonl"))):
        for line in open(f, encoding="utf8"):
            r = json.loads(line)
            single = r["answer_type"].strip() == "NV" and str(r["is_multiple_answer"]).lower() == "false"
            rows.append({
                "source": "UGPhysics", "source_id": f"{r['subject']}/{r['index']}", "licence": "CC BY-NC-SA 4.0",
                "domain": UG_DOMAIN[r["subject"]], "level": "university", "source_level": r["level"],
                "chapter": r["topic"], "figure": bool(FIG.search(r["problem"])), "single_numeric": single,
                "has_solution": bool(r["answers"].strip()), "text_sha256": sha(r["problem"]),
                "dup_key": sha(norm_text(r["problem"])),
            })
    return rows


def _physics_verified() -> list[dict]:
    rows = []
    for split in ("validation", "test"):
        for line in open(SRC / f"physics_verified/{split}.jsonl", encoding="utf8"):
            r = json.loads(line)
            types = r["answer_types"]
            types = ast.literal_eval(types) if isinstance(types, str) else types
            figs = r["figures"] not in (None, "None", "null", "[]", [])
            rows.append({
                "source": "PHYSICS-Verified", "source_id": r["id"], "licence": "MIT (canary)",
                "domain": PV_DOMAIN[r["domain"]], "level": "graduate_qualifying", "source_level": split,
                "chapter": r["domain"], "figure": figs or bool(FIG.search(r["questions"])),
                "single_numeric": types == ["numeric"], "has_solution": bool(r["final_answers"]),
                "text_sha256": sha(r["questions"]), "dup_key": sha(norm_text(r["questions"])),
            })
    return rows


def _module_chapters(collection: Path) -> dict[str, str]:
    """module id -> innermost chapter title."""
    out: dict[str, str] = {}

    def walk(node: ET.Element, title: str) -> None:
        for child in node:
            if child.tag == COL + "subcollection":
                t = child.find(MD + "title")
                walk(child.find(COL + "content"), t.text if t is not None else title)
            elif child.tag == COL + "module":
                out[child.get("document")] = title
            elif child.tag == COL + "content":
                walk(child, title)

    root = ET.parse(collection).getroot()
    walk(root.find(COL + "content"), "")
    return out


def _openstax() -> list[dict]:
    rows = []
    for coll in sorted(glob.glob(str(SRC / "openstax/osbooks-*/collections/*.collection.xml"))):
        cpath = Path(coll)
        name = cpath.name
        if name not in OPENSTAX_BOOKS:
            continue
        level, classes = OPENSTAX_BOOKS[name]
        root = ET.parse(cpath).getroot()
        lic = root.find(f".//{MD}license").get("url")
        book = name.replace(".collection.xml", "")
        for mod, chapter in sorted(_module_chapters(cpath).items()):
            dom = chapter_domain(book, chapter)
            mfile = cpath.parent.parent / "modules" / mod / "index.cnxml"
            if dom is None or not mfile.exists():
                continue
            text = mfile.read_text(encoding="utf8")
            for sec in re.finditer(r'<section[^>]*class="([a-z-]+)"[^>]*>(.*?)</section>', text, re.S):
                if sec.group(1) not in classes:
                    continue
                for ex in re.finditer(r'<exercise[^>]*id="([^"]+)"[^>]*>(.*?)</exercise>', sec.group(2), re.S):
                    body = ex.group(2)
                    prob = re.search(r"<problem[^>]*>(.*?)</problem>", body, re.S)
                    ptxt = prob.group(1) if prob else ""
                    sols = re.findall(r"<solution[^>]*>(.*?)</solution>", body, re.S)
                    rows.append({
                        "source": "OpenStax", "source_id": f"{book}/{mod}#{ex.group(1)}", "licence": lic,
                        "domain": dom, "level": level, "source_level": sec.group(1), "chapter": chapter,
                        "figure": bool(re.search(r"<(figure|media|image)\b", ptxt)) or bool(FIG.search(norm_text(ptxt))),
                        "single_numeric": bool(NUM.search(norm_text(ptxt))) and len(sols) <= 1,
                        "has_solution": len(sols) == 1 and bool(norm_text(sols[0])),
                        "text_sha256": sha(ptxt), "dup_key": sha(norm_text(ptxt)),
                    })
    return rows


SOURCE_PRIORITY = ("OpenStax", "UGPhysics", "PHYSICS-Verified")
BOOK_PRIORITY = ("physics/", "college-physics-ap-courses-2e/", "university-physics", "astronomy-2e/", "college-physics-2e/")


def _rank(r: dict) -> tuple:
    b = next((i for i, p in enumerate(BOOK_PRIORITY) if r["source_id"].startswith(p)), len(BOOK_PRIORITY))
    return (SOURCE_PRIORITY.index(r["source"]), b, r["source_id"])


def all_candidates() -> list[dict]:
    """Every candidate, deduplicated by normalised text (first by source/book priority is kept)."""
    rows = sorted(_openstax() + _ugphysics() + _physics_verified(), key=_rank)
    seen: set[str] = set()
    for r in rows:
        r["duplicate_of_earlier"] = r["dup_key"] in seen
        seen.add(r["dup_key"])
        r["eligible"] = (not r["figure"]) and r["single_numeric"] and not r["duplicate_of_earlier"]
    return rows


def fixed_order(rows: list[dict], seed: int = SEED) -> list[dict]:
    """Eligible candidates in the committed A10 order: ids sorted, then one shuffle by random.Random(seed)."""
    elig = sorted((r for r in rows if r["eligible"]), key=lambda r: (r["source"], r["source_id"]))
    random.Random(seed).shuffle(elig)
    for i, r in enumerate(elig):
        r["order"] = i
    return elig


# A10 pools. A candidate may belong to several pools; block-2 pools are drawn first, in the order below,
# and a candidate taken by one use is removed from every later one (A10 "no overlap").
HS_QUOTA = {"mechanics": 6, "circuits": 5, "thermodynamics": 4, "fluids": 4, "optics": 4,
            "electromagnetism": 4, "waves": 3}
POOLS: dict[str, tuple[int, object]] = {
    "b2_astrophysics": (10, lambda r: r["domain"] == "astrophysics"),
    "b2_particle": (7, lambda r: r["domain"] == "particle physics"),
    "b2_modern": (5, lambda r: r["domain"] == "modern physics"),
    "b2_atomic": (4, lambda r: r["domain"] == "atomic physics" and r["level"] != "graduate_qualifying"),
    "b2_waves": (3, lambda r: r["domain"] == "waves" and r["level"] == "intro_university"),
    **{f"b2_hs_{d.replace(' ', '_')}": (n, (lambda d: lambda r: r["domain"] == d
                                           and r["level"] in ("high_school", "high_school_ap"))(d))
       for d, n in HS_QUOTA.items()},
    "b2_hard": (30, lambda r: r["level"] == "graduate_qualifying"
                or (r["source"] == "UGPhysics" and r["source_level"] in ("Laws Application", "Practical Application"))),
}


def pool_orders(rows: list[dict]) -> dict[str, list[str]]:
    """For each pool, its eligible candidate ids in the fixed order (block-2 draws take a prefix of each)."""
    order = fixed_order(rows)
    return {name: [r["source_id"] for r in order if pred(r)] for name, (_, pred) in POOLS.items()}


EPC_D_PER_SOURCE = 30


def epc_order(order_ids: list[dict]) -> list[dict]:
    """A10 addendum: EPC draws from the BACK of the committed order and block 2 from the front, so the two never meet."""

    return list(reversed(order_ids))


def epc_d(order_rows: list[dict], per_source: int = EPC_D_PER_SOURCE) -> dict[str, list[str]]:
    """EPC-D feasibility sample: the first `per_source` candidates of each source in the EPC (reversed) order."""

    out: dict[str, list[str]] = {}
    for r in epc_order(order_rows):
        ids = out.setdefault(r["source"], [])
        if len(ids) < per_source:
            ids.append(r["source_id"])
    return out
