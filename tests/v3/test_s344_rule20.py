"""s344 (rule 20 checks): each check passes on a small clean structure and fails on a tampered one. No model is loaded."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def s344() -> object:
    spec = importlib.util.spec_from_file_location("s344_rule20_check", ROOT / "scripts/v3/s344_rule20_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NAMES = ("Mihai", "Szymon", "Wiktoria")


class Tok:
    """One token per word and per "'s": every name counts alike unless listed as longer."""

    def __init__(self, longer: tuple[str, ...] = ()):
        self.longer = longer

    def tok(self, text: str, add_special_tokens: bool = False) -> dict:
        parts = re.findall(r"'s|[A-Za-z]+", text)
        return {"input_ids": [0] * (len(parts) + sum(p in self.longer for p in parts))}


def sd(nouns: tuple, other: tuple | None = None) -> SimpleNamespace:
    second = None if other is None else SimpleNamespace(object_nouns=other, object_names=NAMES)
    return SimpleNamespace(object_nouns=nouns, object_names=NAMES, instance1=second, attr_noun=("slice width",), d2=None)


SPEC = sd(("film", "film", "ribbon"), ("ribbon", "ribbon", "film"))
ALLOW = {"S90": ("A §x studied at a laboratory across town",)}


def rows(prompts: dict[int, str]) -> list[dict]:
    return [{"structure_id": "S090", "instance": i, "prompt": text} for i, text in prompts.items()]


def test_binding_clean_and_stray_noun(s344):
    clean = {0: "Mihai's film is thin. The film Szymon set up is wide. A film studied at a laboratory across town is 3 nm.",
             1: "Mihai's ribbon is thin. The ribbon Szymon set up is wide. Wiktoria's film is long."}
    assert s344.binding_problems(rows(clean), {"S90": SPEC}, ALLOW)["problems"] == []
    stray = {**clean, 1: clean[1] + " The wall is 3 nm from the film."}
    found = s344.binding_problems(rows(stray), {"S90": SPEC}, ALLOW)["problems"]
    assert len(found) == 1 and "S90 i1" in found[0] and "from the film" in found[0]
    # a name with the other object's noun is not a bound form
    wrong = {**clean, 1: clean[1] + " Wiktoria's ribbon is long."}
    assert s344.binding_problems(rows(wrong), {"S90": SPEC}, ALLOW)["problems"]
    # the allowlisted sentence carries the instance's target noun only
    allow = {**clean, 1: clean[1] + " A film studied at a laboratory across town is 3 nm."}
    assert s344.binding_problems(rows(allow), {"S90": SPEC}, ALLOW)["problems"]


def test_names_clean_repeated_banned_and_in_dataset(s344):
    assert s344.name_problems({"S90": NAMES}, {"film"}) == []
    assert any("used 2 times" in p for p in s344.name_problems({"S90": NAMES, "S91": ("Mihai", "Sekou", "Hala")}, set()))
    assert any("ends in s" in p for p in s344.name_problems({"S90": ("Mihai", "Szymon", "Nils")}, set()))
    assert any("dataset text" in p for p in s344.name_problems({"S90": NAMES}, {"szymon"}))


def test_token_mismatch(s344):
    assert s344.token_problems({"S90": NAMES}, {"m": Tok()}) == []
    found = s344.token_problems({"S90": NAMES}, {"m": Tok(longer=("Szymon",))})
    assert len(found) == 1 and "token counts differ" in found[0]


def test_mode_declared_with_reason(s344):
    specs = {"S90": SPEC}
    assert s344.mode_problems(["S90"], specs, {"S90": ("swap", "both are thin")}) == []
    assert "without a reason" in s344.mode_problems(["S90"], specs, {"S90": ("swap", " ")})[0]
    assert "neither" in s344.mode_problems(["S90"], specs, {})[0]
    assert "declared shared" in s344.mode_problems(["S90"], specs, {"S90": ("shared", "one noun")})[0]
    shared = {"S90": sd(("cord",) * 3, ("cord",) * 3)}
    assert s344.mode_problems(["S90"], shared, {"S90": ("shared", "one noun")}) == []


def test_noun_lean(s344):
    def cell(i: int, effect: str, dest: str) -> dict:
        sentence = f"The slice width of {dest} was increased."
        start = sentence.index(dest)
        return {"structure_id": "S090", "instance": i, "tier": "M", "expected_effect": effect, "sentence": sentence,
                "slot_spans": {"dest": [start, start + len(dest)], "change": [0, 14]}}

    swapped = [cell(0, "changes", "Mihai's film"), cell(0, "stays", "Szymon's film"), cell(0, "stays", "Wiktoria's ribbon"),
               cell(1, "changes", "Mihai's ribbon"), cell(1, "stays", "Szymon's ribbon"), cell(1, "stays", "Wiktoria's film")]
    assert s344.lean_table(swapped, {"S90": SPEC})["problems"] == []
    unswapped = [cell(i, e, d) for i in (0, 1) for e, d in (("changes", "Mihai's film"), ("stays", "Szymon's film"),
                                                            ("stays", "Wiktoria's ribbon"))]
    assert s344.lean_table(unswapped, {"S90": SPEC})["problems"]


def test_name_audit_runs(s344):
    trios = {f"S{k}": (f"Ab{chr(97 + k)}a", f"Ce{chr(97 + k)}o", f"Fi{chr(97 + k)}u") for k in range(12)}
    report = s344.name_audit(trios, {"m": Tok()}, {}, n_boot=20, n_shuffle=10)
    # the target names here share a prefix, so the audit must see them
    assert report["auroc"] > 0.9 and report["pass"] is False
