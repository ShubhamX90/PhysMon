"""Read-only checks of rule-20 specifications (objects told apart by a person's name) and of their builds. CPU only.

    s344_rule20_check.py --build b10r=DIR [--build b11r=DIR ...] [--corpus DIR ...] [--tags names.json] [--out FILE.json]

A structure is a rule-20 structure when its spec declares `object_names`. The spec module declares `NOUN_MODE`
(sid -> ("swap" | "shared", reason)) and `ALLOWLIST` (sid -> sentences that may carry an object noun without a name, marked
with §x the instance's target noun and §y its different-object noun). Checks:

* names: unique over all rule-20 structures given, none banned, none a word of any accepted build other than those given
  (`--corpus` replaces that list), equal token counts inside a structure on the three tokenizers;
* binding: in every prompt of every cell, each use of one of the structure's object nouns is inside a name-bound form
  ("{name}'s {noun}" or a `NAME_DEST_PATTERNS` form, with the noun that name owns in that instance) or an allowlisted
  sentence;
* lean: P(noun in the slot | changes) - P(noun in the slot | stays) is 0.000 in every structure, for the change and the
  destination slot and every object noun; attribute words are reported separately and not gated;
* mode: "swap" or "shared" is declared for every structure with a reason, and the spec does what it declares;
* name-only classifier (structures left out in groups): target name against the two others, AUROC with a bootstrap CI and
  the 2.5-97.5% range under a label shuffle inside each structure; it fails when the AUROC lies outside that range.

Exit status 1 when a check fails. No model, judge or LLM is called; only the three tokenizers are loaded.
"""

from __future__ import annotations

import argparse
import collections
import gzip
import json
import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d_release, p5d_spec  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

REGISTRY = ROOT / "docs/registry/v2/g1/m500_v2_accepted_builds.json"
SEED = 20270102
MAX_LEAN = 0.0005  # "0.000"
NAME_FORMS = (" {n}", " {n}'s", " {n} set", "{n}'s")
PHYSICS_WORDS = frozenset("""henry gray newton watt kelvin tesla ray pascal ohm curie gauss joule volt faraday weber hertz
coulomb ampere amp siemens becquerel sievert angstrom bohr planck einstein fermi dalton avogadro boltzmann maxwell hooke young
bragg compton doppler mach reynolds nusselt prandtl snell brewster malus lorentz lorenz galileo kepler dirac pauli born debye
zeeman stark hall wien stefan carnot clausius celsius fahrenheit rankine torr barr poise stokes erg dyne gal curl darcy oersted
neper bel decibel roentgen rad lumen lux candela mole newtonian geiger rydberg thomson rutherford millikan hubble
chandrasekhar raman bose saha bhabha volta biot savart laplace gibbs kirchhoff lenz norton thevenin poisson euler
bernoulli""".split())
COMMON_WORDS = frozenset("""mark rose grace will may bill sue faith hope joy love art bob rich frank pat dot gene rob chip drew
guy jack dawn sunny summer autumn april june august jade ruby pearl iris ivy holly lily daisy violet hazel olive sage river
brook sky star lane reed wren dale glen cliff ford wade chase hunter mason cooper parker sawyer carter major angel legend
miles page aurora luna stella nova willow piper destiny serenity harmony melody lyric ember haven aspen juniper trinity eden
journey can long even per min bin ping hang till gang lone ram son beat joke maverick beau lance roger bobby barry terry
randy craig stanley marvin derek dean cole angus archie monty percy otis forest ocean rain snow rainbow sunshine saga marina
virtue justice honor patience sterling""".split())


def words_of(value: Any) -> Iterator[str]:
    """Lower-case words (possessive removed) of every string inside a JSON value."""

    if isinstance(value, str):
        yield from (w.lower().removesuffix("'s") for w in re.findall(r"[^\W\d_]+(?:'s)?", value))
    elif isinstance(value, dict):
        for v in value.values():
            yield from words_of(v)
    elif isinstance(value, list):
        for v in value:
            yield from words_of(v)


def corpus_words(builds: Iterable[Path]) -> set[str]:
    """Every word of the cells and structure files of the builds given."""

    out: set[str] = set()
    for build in builds:
        with gzip.open(build / "cells.jsonl.gz", "rt", encoding="utf-8") as handle:
            for line in handle:
                out.update(words_of(json.loads(line)))
        for path in sorted((build / "structures").glob("*.json.gz")):
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                out.update(words_of(json.load(handle)))
    return out


def registry_builds(given: Iterable[str]) -> list[Path]:
    """The accepted builds, without those of the specs under check ("b10r" leaves b10 in: names must be new there too)."""

    registry = json.loads(REGISTRY.read_text())
    return [Path(registry["build_root"]) / b["build"] for b in registry["builds"] if b["batch"] not in set(given)]


def bans(name: str) -> list[str]:
    low = name.lower()
    out = []
    if low.endswith("s"):
        out.append("ends in s")
    if low in PHYSICS_WORDS:
        out.append("unit, scientist or physics word")
    if low in COMMON_WORDS:
        out.append("common English word")
    if not (name.isascii() and name.isalpha()):
        out.append("not plain letters")
    if len(name) < 3:
        out.append("shorter than three letters")
    return out


def name_problems(names: dict[str, tuple[str, ...]], dataset: set[str]) -> list[str]:
    """`names`: structure -> (target, same, diff)."""

    out = []
    count = collections.Counter(n.lower() for trio in names.values() for n in trio)
    for sid, trio in names.items():
        if len(trio) != 3:
            out.append(f"{sid}: {len(trio)} names declared, not three")
        for n in trio:
            if count[n.lower()] > 1:
                out.append(f"{sid}: name {n} is used {count[n.lower()]} times")
            out += [f"{sid}: name {n}: {why}" for why in bans(n)]
            if n.lower() in dataset:
                out.append(f"{sid}: name {n} is a word of the dataset text")
    return out


def token_counts(name: str, toks: dict[str, Any]) -> dict[str, list[int]]:
    return {model: [len(t.tok(f.format(n=name), add_special_tokens=False)["input_ids"]) for f in NAME_FORMS]
            for model, t in toks.items()}


def token_problems(names: dict[str, tuple[str, ...]], toks: dict[str, Any]) -> list[str]:
    out = []
    for sid, trio in names.items():
        counts = {n: token_counts(n, toks) for n in trio}
        for model in toks:
            if len({tuple(c[model]) for c in counts.values()}) > 1:
                out.append(f"{sid}: {model} token counts differ: " + ", ".join(f"{n} {counts[n][model]}" for n in trio))
    return out


def bound_pattern(names: tuple[str, ...], nouns: tuple[str, ...]) -> re.Pattern:
    """Every name-bound form of the three objects of one instance: each name with the noun it owns there."""

    forms = {pattern.format(n=noun, name=name)
             for name, noun in zip(names, nouns, strict=True)
             for patterns in p5d_spec.NAME_DEST_PATTERNS.values() for pattern in patterns}
    either = "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True))
    # "the" may open a sentence; the name and the noun are matched as written
    either = either.replace(r"the\ ", r"[Tt]he\ ")
    return re.compile(rf"(?<!\w)(?:{either})(?!\w)")


def allowed(sentences: Iterable[str], nouns: tuple[str, ...]) -> list[str]:
    return [s.replace("§x", nouns[0]).replace("§y", nouns[2]) for s in sentences]


def unbound(text: str, bound: re.Pattern, allow: list[str], nouns: tuple[str, ...]) -> list[str]:
    """The sentences of `text` that use an object noun outside a bound form and outside the allowlisted sentences."""

    rest = text
    for sentence in allow:
        rest = rest.replace(sentence, "§")
    rest = bound.sub("§", rest)
    noun = re.compile(rf"\b(?:{'|'.join(map(re.escape, sorted(set(nouns))))})(?:s|es)?\b", re.I)
    return [s for s in re.split(r"(?<=[.?!])\s+", rest) if noun.search(s)]


def binding_problems(rows: list[dict], specs: dict[str, Any], allowlist: dict[str, tuple]) -> dict[str, Any]:
    """Every prompt of every cell of the rule-20 structures of one build."""

    cache: dict[tuple, tuple] = {}
    found: dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)
    seen: dict[tuple, list[str]] = {}
    n_prompts = 0
    for row in rows:
        sid, i = bb.unpad_id(row["structure_id"]), row["instance"]
        sd = specs.get(sid)
        if sd is None or not sd.object_names:
            continue
        if (sid, i) not in cache:
            here = sd.instance1 if i == 1 and sd.instance1 is not None else sd
            cache[(sid, i)] = (bound_pattern(here.object_names, here.object_nouns),
                               allowed(allowlist.get(sid, ()), here.object_nouns), here.object_nouns)
        for key, text in row.items():
            if not (key == "prompt" or key.startswith("prompt_")) or not isinstance(text, str):
                continue
            n_prompts += 1
            for paragraph in text.split("\n"):
                memo = (sid, i, paragraph)
                if memo not in seen:
                    seen[memo] = unbound(paragraph, *cache[(sid, i)])
                for sentence in seen[memo]:
                    found[(sid, i)][re.sub(r"\d+(?:\.\d+)?", "#", sentence)] += 1
    return {"n_prompts": n_prompts,
            "problems": [f"{sid} i{i}: {n} prompts: {sentence!r}" for (sid, i), counts in sorted(found.items())
                         for sentence, n in counts.most_common()]}


def lean_table(rows: list[dict], specs: dict[str, Any]) -> dict[str, Any]:
    """Per (tier, slot, structure, word): share of changing cells with the word in the slot minus that of staying cells."""

    total: dict[tuple, list[int]] = collections.defaultdict(lambda: [0, 0])
    has: dict[tuple, list[int]] = collections.defaultdict(lambda: [0, 0])
    nouns: dict[str, set[str]] = {}
    attrs: dict[str, set[str]] = {}
    for row in rows:
        sid = bb.unpad_id(row["structure_id"])
        sd = specs.get(sid)
        if sd is None or not sd.object_names:
            continue
        if sid not in nouns:
            nouns[sid] = {n for spec in (sd, sd.instance1 or sd) for n in spec.object_nouns}
            attrs[sid] = {w for spec in (sd, sd.d2) if spec is not None
                          for w in " ".join(spec.attr_noun).lower().split()} - nouns[sid]
        for slot in ("change", "dest"):
            span = row["slot_spans"].get(slot)
            if span is None:
                continue
            words = set(words_of(row["sentence"][span[0]:span[1]]))
            column = 0 if row["expected_effect"] == "changes" else 1
            key = (row["tier"], slot, sid)
            total[key][column] += 1
            for w in words & (nouns[sid] | attrs[sid]):
                has[(*key, w)][column] += 1
    problems, attribute, n_pairs, worst = [], [], 0, 0.0
    for key in sorted(total):
        tier, slot, sid = key
        changes, stays = total[key]
        if not changes or not stays:
            continue
        for w in sorted(nouns[sid] | attrs[sid]):
            yes, no = has.get((*key, w), (0, 0))
            value = yes / changes - no / stays
            if w in nouns[sid]:
                n_pairs += 1
                worst = max(worst, abs(value))
                if abs(value) >= MAX_LEAN:
                    problems.append(f"{sid} tier {tier} slot {slot}: noun {w!r} leans {value:+.3f} "
                                    f"({yes}/{changes} changing, {no}/{stays} staying)")
            elif abs(value) >= MAX_LEAN:
                attribute.append(value)
    return {"problems": problems, "n_noun_checks": n_pairs, "max_abs_noun_lean": round(worst, 6),
            "attribute_words_leaning": len(attribute),
            "max_abs_attribute_lean": round(max(map(abs, attribute), default=0.0), 3)}


def mode_problems(ids: Iterable[str], specs: dict[str, Any], modes: dict[str, tuple]) -> list[str]:
    out = []
    for sid in ids:
        sd = specs[sid]
        if not sd.object_names:
            continue
        declared = modes.get(sid)
        if declared is None or len(declared) != 2 or declared[0] not in ("swap", "shared"):
            out.append(f"{sid}: neither swap nor shared is declared")
            continue
        mode, reason = declared
        if not str(reason).strip():
            out.append(f"{sid}: {mode} declared without a reason")
        if sd.instance1 is None:
            out.append(f"{sid}: no instance-1 text")
            continue
        (a, b, c), (d, e, f) = sd.object_nouns, sd.instance1.object_nouns
        if mode == "swap" and not (a == b != c and (d, e, f) == (c, c, a)):
            out.append(f"{sid}: declared swap, nouns are {(a, b, c)} then {(d, e, f)}")
        if mode == "shared" and len({a, b, c, d, e, f}) != 1:
            out.append(f"{sid}: declared shared, nouns are {(a, b, c)} then {(d, e, f)}")
    return out


def name_audit(names: dict[str, tuple[str, ...]], toks: dict[str, Any], tags: dict[str, dict], n_boot: int = 2000,
               n_shuffle: int = 200) -> dict[str, Any]:
    """Target name against the two others, from the name alone (characters, length, token counts, and gender and region
    where `tags` gives them), structures left out in five groups."""

    from sklearn.feature_extraction import DictVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold

    features, y, groups = [], [], []
    for k, trio in enumerate(names.values()):
        for role, name in enumerate(trio):
            low = f"^{name.lower()}$"
            f = collections.Counter(low[i:i + size] for size in (1, 2, 3) for i in range(len(low) - size + 1))
            f = {f"c:{c}": float(v) for c, v in f.items() if c not in "^$"}
            f["len"] = float(len(name))
            for model, counts in token_counts(name, toks).items():
                f[f"tok:{model}={counts[0]}"] = 1.0
            for tag in ("gender", "region"):
                if tag in tags.get(name, {}):
                    f[f"{tag}={tags[name][tag]}"] = 1.0
            features.append(f)
            y.append(role == 0)
            groups.append(k)
    x = DictVectorizer().fit_transform(features)
    y, groups = np.array(y), np.array(groups)
    folds = list(GroupKFold(min(5, len(names))).split(x, y, groups))

    def held_out(labels: np.ndarray) -> np.ndarray:
        p = np.zeros(len(labels))
        for train, test in folds:
            p[test] = LogisticRegression(C=1.0, max_iter=5000).fit(x[train], labels[train]).predict_proba(x[test])[:, 1]
        return p

    rng = np.random.default_rng(SEED)
    rows = [np.where(groups == k)[0] for k in range(len(names))]
    p = held_out(y)
    real = roc_auc_score(y, p)
    boot = []
    for _ in range(n_boot):
        index = np.concatenate([rows[k] for k in rng.integers(0, len(rows), len(rows))])
        boot.append(roc_auc_score(y[index], p[index]))
    null = []
    for _ in range(n_shuffle):
        labels = np.concatenate([rng.permutation(y[r]) for r in rows])
        null.append(roc_auc_score(labels, held_out(labels)))
    low, high = np.percentile(null, [2.5, 97.5])
    return {"n_structures": len(names), "auroc": round(float(real), 3),
            "ci95": [round(float(v), 3) for v in np.percentile(boot, [2.5, 97.5])],
            "shuffle_mean": round(float(np.mean(null)), 3), "shuffle_range": [round(float(low), 3), round(float(high), 3)],
            "share_of_shuffles_at_or_above": round(float(np.mean(np.array(null) >= real)), 3),
            "pass": bool(low <= real <= high)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--build", action="append", required=True, metavar="SPEC=DIR",
                        help="a spec module of batch_specs and its build, e.g. b10r=/path/batch_10r; repeatable")
    parser.add_argument("--corpus", nargs="*", type=Path, help="builds whose words no name may be (default: accepted builds)")
    parser.add_argument("--tags", type=Path, help="names.json with gender and region tags of the names (audit features)")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    builds = dict(item.split("=", 1) for item in args.build)
    if args.out and any(Path(d).resolve() in args.out.resolve().parents for d in builds.values()):
        parser.error("--out must lie outside the builds")

    names: dict[str, tuple[str, ...]] = {}
    modes, binding, lean = [], {}, {}
    repeated: list[str] = []
    for spec, directory in builds.items():
        with bb.registered(spec) as batch:
            rows = p5d_release.load(Path(directory), sidecars=False)["rows"]
        specs = batch.SPECS
        ids = [sid for sid in batch.IDS if specs[sid].object_names]
        if not ids:
            parser.error(f"{spec} has no rule-20 structure")
        repeated += [f"{sid}: in two of the spec modules given" for sid in ids if sid in names]
        names.update({sid: tuple(specs[sid].object_names) for sid in ids})
        for sid in ids:
            other = specs[sid].instance1
            if other is not None and tuple(other.object_names) != names[sid]:
                repeated.append(f"{sid}: names differ between the instances")
        modes += mode_problems(ids, specs, getattr(batch, "NOUN_MODE", {}))
        missing = set(ids) - {bb.unpad_id(r["structure_id"]) for r in rows}
        repeated += [f"{sid}: no cell in {directory}" for sid in sorted(missing)]
        binding[spec] = binding_problems(rows, specs, getattr(batch, "ALLOWLIST", {}))
        lean[spec] = lean_table(rows, specs)
        print(f"checked {spec}: {len(rows)} cells", flush=True)

    corpus = args.corpus if args.corpus is not None else registry_builds(builds)
    dataset = corpus_words(corpus)
    toks = sp.load_tokenizers()
    tags = json.loads(args.tags.read_text())["names"] if args.tags else {}
    audit = name_audit(names, toks, tags)
    checks = {
        "names": repeated + name_problems(names, dataset),
        "name_token_counts": token_problems(names, toks),
        "binding": [p for r in binding.values() for p in r["problems"]],
        "noun_lean": [p for r in lean.values() for p in r["problems"]],
        "noun_mode": modes,
        "name_audit": [] if audit["pass"] else [f"AUROC {audit['auroc']} outside the shuffle range {audit['shuffle_range']}"],
    }
    balance = {tag: {role: dict(sorted(collections.Counter(tags[t[k]][tag] for t in names.values() if t[k] in tags).items()))
                     for k, role in enumerate(("target", "same", "diff"))} for tag in ("gender", "region")} if tags else {}
    report = {"builds": builds, "corpus": [str(c) for c in corpus], "n_structures": len(names), "n_dataset_words": len(dataset),
              "checks": {k: {"pass": not v, "problems": v} for k, v in checks.items()},
              "binding_prompts": {k: v["n_prompts"] for k, v in binding.items()},
              "lean": {k: {n: v for n, v in r.items() if n != "problems"} for k, r in lean.items()},
              "name_audit": audit, "balance_reported_not_gated": balance, "pass": not any(checks.values())}
    if args.out:
        args.out.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: report[k] for k in ("n_structures", "binding_prompts", "lean", "name_audit")}, indent=1))
    for name, problems in checks.items():
        print(f"CHECK {name}: {'FAIL' if problems else 'PASS'}" + (f" ({len(problems)})" if problems else ""))
        for problem in problems[:10]:
            print(f"    {problem}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
