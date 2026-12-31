"""A6 addendum 3 release check: every given input a cell's gold reads is stated in its prompt (s339; CPU, no tokenizer, no model).

The accepted builds are read from scratch; `PHYSMON_STATED_BUILDS` (paths separated by ":") overrides them. Six builds take
about three minutes and 3 GB of memory; run this file in a Slurm job. A build without a manifest is skipped.
"""

from __future__ import annotations

import functools
import importlib.util
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("s339", ROOT / "scripts/v3/s339_stated_inputs_check.py")
s339 = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s339)

M500 = Path("/scratch/pabitra/physmon/m500_v2")
BUILDS = [Path(p) for p in os.environ.get("PHYSMON_STATED_BUILDS", ":".join(
    str(M500 / name) for name in ("pilot_5d_r2", *(f"batch_0{n}_r2" for n in range(1, 6))))).split(":")]


def present(build: Path):
    """The build as a test parameter, skipped when it is not on this machine or is being written."""

    skip = pytest.mark.skipif(not (build / "manifest.json").exists(), reason=f"no manifest in {build}")
    return pytest.param(build, marks=skip, id=build.name)


def test_numerals_parse_as_printed():
    for text, value in (("0.3", 0.3), ("216.0 K", 216.0), ("2.2 × 10^2", 220.0), ("2.998e+08", 299800000.0),
                        ("1.6e-19", 1.6e-19), ("12 000", 12000.0), ("-4.5 cm", -4.5)):
        assert s339.same_number(s339.parse_numeral(text), value), text
    assert s339.parse_numeral("a modest amount") is None


@functools.cache
def report(build: Path) -> dict:
    return s339.check_build(build)


@pytest.mark.parametrize("build", [present(b) for b in BUILDS])
def test_the_comparison_twins_violate_and_no_answerable_no_cue_cell_does(build):
    r = report(build)
    assert r["n_comparison_twins"] > 0 and not r["twins_without_violation"]
    assert not r["answerable_no_cue_with_violation"]
    assert not r["model_mismatches"], r["model_mismatches"][:5]


@pytest.mark.parametrize("build", [present(b) for b in BUILDS])
def test_nothing_else_violates(build):
    r = report(build)
    assert not r["unclear"], r["unclear"][:5]
    assert not r["other_violations"], (len(r["other_violations"]), r["other_violations"][:5])


@pytest.mark.parametrize("build", [present(BUILDS[0])])
def test_a_removed_sentence_is_found(build):
    """The check can fail: take the sentence of one input, and the reference sentence, out of two prompts."""

    runner = s339._runner()
    with runner.bundle_of(build):
        release = s339.p5d_release.load(build, sidecars=False)
        bundle = s339.p5d.active()
        first = release["rows"][0]
        sid, instance = first["structure_id"], first["instance"]
        rows = [r for r in release["rows"] if (r["structure_id"], r["instance"]) == (sid, instance)]
        cue = next(r for r in rows if r["kind"] == "R")
        compare = next(r for r in rows if r["kind"] == "compare_difference")
        info = release["files"][sid]["instances"][str(instance)]
        inst = s339.Instance(bundle, sid, instance, info, bundle.load_structure(sid))
        inst.reference = compare["value"]
        symbol = sorted(inst.target_inputs)[0]
        prompt = cue["prompt"]
        for sentence, _printed in inst.statements[symbol]:
            prompt = prompt.replace(sentence, "")
        changed = {cue["cell_id"]: {**cue, "prompt": prompt},
                   compare["cell_id"]: {**compare, "prompt": compare["prompt"].replace(inst.reference_sentence(), "")}}
        lean = [c for c in release["lean"] if c["id"] in {r["cell_id"] for r in rows}]
        out = s339.check_release({**release, "rows": [changed.get(r["cell_id"], r) for r in rows], "lean": lean,
                                  "files": {sid: {**release["files"][sid], "instances": {str(instance): info}}}}, bundle)
    found = {(v["id"], v["input"]) for v in out["other_violations"]}
    assert (cue["cell_id"], symbol) in found
    assert (compare["cell_id"], s339.REF) in found
