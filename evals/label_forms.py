"""Hand-labelling sheet for query forms on golden_wiki_uniform.json (issue #304).

    uv run python -m evals.label_forms export   # writes evals/labels/golden_wiki_uniform_forms.csv
    uv run python -m evals.label_forms apply    # reads the CSV, writes `form` for labelled rows

Fill the `form` column by hand with one of:
- own-words: a question someone would ask in their own words without having seen the page.
- paraphrase: a restatement of a sentence or claim on the page in different words.
- identifier: a query built on an exact name, symbol or term the page uses.

Empty rows stay unlabelled. `export` never fills a label. The CSV has no comment lines; the
definitions are printed on export. Labelling changes the golden file's bytes, so
`golden_set_hash` changes: re-record the baselines afterwards.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from evals.forms import FORMS, REPO_ROOT, page_title_parts

EVALS = Path(__file__).resolve().parent
GOLDEN = EVALS / "golden_wiki_uniform.json"
SHEET = EVALS / "labels" / "golden_wiki_uniform_forms.csv"
COLUMNS = ["id", "query", "source_page_titles", "category", "form"]

DEFINITIONS = (
    "own-words: a question someone would ask in their own words without having seen the page.\n"
    "paraphrase: a restatement of a sentence or claim on the page in different words.\n"
    "identifier: a query built on an exact name, symbol or term the page uses."
)


def _dump(data: list[dict]) -> str:
    """The golden files' format: indent 2, UTF-8 unescaped, trailing newline."""
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _titles(entry: dict, root: Path) -> str:
    out = []
    for sp in entry.get("source_pages", []):
        title, heading = page_title_parts(root / sp)
        text = title if title == heading or not heading else f"{title} / {heading}"
        out.append(text or heading or sp)
    return " | ".join(out)


def export(golden: Path = GOLDEN, sheet: Path = SHEET, root: Path = REPO_ROOT) -> int:
    data = json.loads(golden.read_text(encoding="utf-8"))
    sheet.parent.mkdir(parents=True, exist_ok=True)
    with sheet.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for e in data:
            w.writerow([e["id"], e["query"], _titles(e, root), e["category"], e.get("form") or ""])
    return len(data)


def apply(golden: Path = GOLDEN, sheet: Path = SHEET) -> int:
    """Write labelled rows' `form` into the golden file; returns the number written.

    Validates every row before writing anything; raises ValueError naming the row.
    """
    with sheet.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    data = json.loads(golden.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in data}
    labels: dict[str, str] = {}
    for n, row in enumerate(rows, start=2):  # line 1 is the header
        form = (row.get("form") or "").strip()
        if not form:
            continue
        if row["id"] not in by_id:
            raise ValueError(f"row {n} ({row['id']}): id not in {golden.name}")
        if form not in FORMS:
            raise ValueError(
                f"row {n} ({row['id']}): invalid form {form!r}; allowed: {', '.join(FORMS)}"
            )
        labels[row["id"]] = form
    for e in data:
        if e["id"] in labels:
            e["form"] = labels[e["id"]]
    golden.write_text(_dump(data), encoding="utf-8")
    return len(labels)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("command", choices=["export", "apply"])
    args = p.parse_args(argv)
    if args.command == "export":
        n = export()
        print(DEFINITIONS)
        print(f"\nWrote {n} rows to {SHEET}")
        return 0
    try:
        n = apply()
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote form on {n} entries in {GOLDEN.name}. Re-record the baselines (golden_set_hash).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
