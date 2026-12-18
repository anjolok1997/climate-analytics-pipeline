"""Hand-typed findings numbers in README.md and docs/findings.md agree with dbt/seeds/reviewed_findings.csv."""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SEED = {(r["finding_id"], r["window_start"]): r
        for r in csv.DictReader((ROOT / "dbt/seeds/reviewed_findings.csv").open())}


def pct(finding: str, window: str, col: str) -> str:
    return f"{float(SEED[(finding, window)][col]):.1f}%"


def value_cells() -> dict[str, str]:
    table = (ROOT / "docs/findings.md").read_text()
    return {m[1]: m[2].strip() for m in re.finditer(r"^\| (F\d+) \|.*\|([^|]+)\|$", table, re.M)}


@pytest.mark.parametrize("finding,expected", [
    ("F1", lambda: f"{pct('F1', '2010', 'value_1')} → {pct('F1', '2010', 'value_2')}"),
    ("F2", lambda: f"{SEED[('F2', '2010')]['k']} of {SEED[('F2', '2010')]['n_countries']}"),
    ("F4", lambda: f"{SEED[('F4', '2010')]['k']} of {SEED[('F4', '2010')]['n_countries']}"),
    ("F6", lambda: f"{SEED[('F6', '2010')]['k']} of {SEED[('F6', '2010')]['n_countries']}"),
])
def test_findings_value_cell_matches_seed(finding, expected):
    assert value_cells()[finding] == expected()


@pytest.mark.parametrize("path", ["README.md", "docs/findings.md"])
def test_f1_text_matches_seed(path):
    text = (ROOT / path).read_text()
    for number in (pct("F1", "2010", "value_1"), pct("F1", "2010", "value_2"), pct("F1s", "2010", "value_2")):
        assert number in text, f"{path} does not state {number} from the reviewed F1 values"
    f2 = SEED[("F2", "2010")]
    if path == "docs/findings.md":
        assert f"{f2['k']} of the {f2['n_countries']} countries" in text
