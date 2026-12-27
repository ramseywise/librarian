"""Query-form labels (#304): schema, paraphrase-overlap check with teeth, labelling round trip."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from evals import forms, label_forms, run_eval
from evals.forms import MAX_SHARED_TERMS, overlap_violations
from evals.graders import GoldenEntry, load_golden_dataset

EVALS = Path(__file__).resolve().parents[2] / "evals"
EXCLUDED = {
    "golden_versions.json",
    "golden_grounding.json",
    "golden_adversarial.json",
    "golden_chat.json",
    "golden_codemap.json",
}


def _files() -> list[Path]:
    return [f for f in sorted(EVALS.glob("golden_*.json")) if f.name not in EXCLUDED]


def test_paraphrases_do_not_echo_their_page_title() -> None:
    files = _files()
    assert len(files) >= 4
    checked = 0
    for f in files:
        n, problems = overlap_violations(json.loads(f.read_text()))
        assert not problems, f"{f.name}: {problems}"
        checked += n
    # No entry is labelled yet, so nothing is checked today; this pins that, not a silent pass.
    labelled = sum(1 for f in files for e in json.loads(f.read_text()) if e.get("form"))
    assert checked == sum(
        1 for f in files for e in json.loads(f.read_text()) if e.get("form") == "paraphrase"
    )
    print(f"paraphrase entries checked: {checked} (labelled entries: {labelled})")


def test_existing_files_load_without_form() -> None:
    for f in _files():
        assert all(e.form is None or e.form in forms.FORMS for e in load_golden_dataset(str(f)))


def _page(root: Path) -> str:
    rel = "data/wiki/rag/hybrid-retrieval-fusion.md"
    page = root / rel
    page.parent.mkdir(parents=True)
    page.write_text(
        "---\ntitle: Hybrid Retrieval Fusion\ntags: [rag]\n---\n\n# Reciprocal Rank Fusion\n\nBody.\n"
    )
    return rel


def test_overlap_check_has_teeth(tmp_path: Path) -> None:
    rel = _page(tmp_path)
    bad = {
        "id": "bad",
        "form": "paraphrase",
        "query": "How does hybrid retrieval fusion work?",  # hybrid, retrieval, fusion = 3
        "source_pages": [rel],
    }
    ok = {
        "id": "ok",
        "form": "paraphrase",
        "query": "Merging keyword and vector result lists by rank, with fusion",  # fusion, rank = 2
        "source_pages": [rel],
    }
    other_form = {**bad, "id": "own", "form": "own-words"}
    assert MAX_SHARED_TERMS == 2
    checked, problems = overlap_violations([bad, ok, other_form], root=tmp_path)
    assert checked == 2
    assert len(problems) == 1 and problems[0].startswith("bad:")


def test_unknown_form_fails_loudly(tmp_path: Path) -> None:
    item = {
        "id": "x",
        "category": "c",
        "query": "q",
        "expected_answer": "a",
        "source_pages": ["data/wiki/a.md"],
        "difficulty": "easy",
        "form": "freestyle",
    }
    path = tmp_path / "g.json"
    path.write_text(json.dumps([item]))
    with pytest.raises(ValueError, match="freestyle"):
        load_golden_dataset(str(path))
    item["form"] = "identifier"
    path.write_text(json.dumps([item]))
    assert load_golden_dataset(str(path))[0].form == "identifier"


def test_form_table_is_report_only() -> None:
    def e(i: str, form: str | None) -> GoldenEntry:
        return GoldenEntry(i, "c", "q", "a", ["p.md"], "easy", form=form)

    class R:
        def __init__(self, entry_id: str, hit: bool) -> None:
            self.entry_id, self.hit = entry_id, hit

    entries = [e("a", "paraphrase"), e("b", "paraphrase"), e("c", None)]
    res = [R("a", True), R("b", False), R("c", True)]
    assert run_eval._form_rates(entries, res) == {"paraphrase": (0.5, 2), "unlabelled": (1.0, 1)}
    assert run_eval._form_rates([e("c", None)], [R("c", True)]) == {}


def _copy_golden(tmp_path: Path) -> tuple[Path, Path]:
    """The real golden file with its labels removed, in the golden files' own format."""
    golden = tmp_path / "golden.json"
    entries = json.loads((EVALS / "golden_wiki_uniform.json").read_text())
    for e in entries:
        e.pop("form", None)
    golden.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return golden, tmp_path / "sheet.csv"


def test_reserialisation_is_byte_identical(tmp_path: Path) -> None:
    golden, sheet = _copy_golden(tmp_path)
    before = golden.read_bytes()
    label_forms.export(golden, sheet)
    assert label_forms.apply(golden, sheet) == 0
    assert golden.read_bytes() == before


def test_export_apply_round_trip(tmp_path: Path) -> None:
    golden, sheet = _copy_golden(tmp_path)
    n = label_forms.export(golden, sheet)
    lines = sheet.read_text().splitlines()
    assert lines[0] == "id,query,source_page_titles,category,form"
    assert n == len(json.loads(golden.read_text()))
    rows = list(csv.reader(sheet.read_text().splitlines()))
    assert all(r[4] == "" for r in rows[1:])  # export never pre-fills
    rows[1][4] = "identifier"
    rows[3][4] = "own-words"
    with sheet.open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    assert label_forms.apply(golden, sheet) == 2
    out = {e["id"]: e.get("form") for e in json.loads(golden.read_text())}
    assert out[rows[1][0]] == "identifier"
    assert out[rows[3][0]] == "own-words"
    assert sum(1 for v in out.values() if v) == 2


def test_apply_refuses_invalid_form_and_names_row(tmp_path: Path) -> None:
    golden, sheet = _copy_golden(tmp_path)
    label_forms.export(golden, sheet)
    before = golden.read_bytes()
    rows = list(csv.reader(sheet.read_text().splitlines()))
    rows[2][4] = "freestyle"
    with sheet.open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    with pytest.raises(ValueError, match=rf"{rows[2][0]}.*freestyle"):
        label_forms.apply(golden, sheet)
    assert golden.read_bytes() == before
