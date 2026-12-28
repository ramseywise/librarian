"""The stdlib course checks (`librarian courses check ...`): tmp_path fixtures plus one real-tree smoke each.

The real-tree tests assert only that a check completes and prints a summary, never how many findings
there are: content findings are the course's business, not this suite's.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from librarian.cli import main as cli
from librarian.courses.checks import (
    check_chapters,
    check_drills,
    check_manifest,
    common,
    crosswalk,
    curriculum_map,
    link_check,
    smoke_labs,
)

PRIVATE_NAME = "zq-secret-solution"


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def note(body: str = "Body.\n", **meta: str) -> str:
    front = "".join(f"{k}: {v}\n" for k, v in meta.items())
    return f"---\ntitle: T\n{front}---\n{body}"


@pytest.fixture
def courses(tmp_path: Path) -> Path:
    return tmp_path / "courses"


# --- common ---------------------------------------------------------------------------------------


def test_public_files_skip_private(courses: Path) -> None:
    write(courses / "a" / "b" / "one.md", note())
    write(courses / "private" / "a" / f"{PRIVATE_NAME}.md", note())
    assert common.public_files(courses) == ["a/b/one.md"]
    assert common.is_private(courses / "private" / "x.md", courses)
    assert not common.is_private(courses / "a" / "x.md", courses)


def test_resolve_arg_strips_data_courses(courses: Path) -> None:
    assert common.resolve_arg("data/courses/a/b", courses) == courses / "a" / "b"


# --- check_chapters -------------------------------------------------------------------------------


def test_origin_is_optional_until_required(courses: Path) -> None:
    lesson = write(courses / "c" / "m" / "01-a.md", note())
    assert check_chapters.metadata_problems(lesson.read_text(), lesson, courses) == []
    problems = check_chapters.metadata_problems(
        lesson.read_text(), lesson, courses, require_origin=True
    )
    assert any("origin" in p for p in problems)


def test_illegal_origin_fails(courses: Path) -> None:
    lesson = write(courses / "c" / "m" / "01-a.md", note(origin="notes"))
    problems = check_chapters.metadata_problems(lesson.read_text(), lesson, courses)
    assert any("origin 'notes'" in p for p in problems)


def test_language_subset_sections() -> None:
    assert check_chapters.in_language_subset(Path("programming/typescript/notes/04-generics.md"))
    assert not check_chapters.in_language_subset(Path("programming/python/notes/x.md"))
    assert check_chapters.language_subset_problems("# T\n\nShort.\n")


def test_run_counts_a_short_lesson_and_hides_private(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(courses / "c" / "m" / "notes" / "01-a.md", note("Too short.\n"))
    write(courses / "private" / "c" / "m" / "notes" / f"{PRIVATE_NAME}.md", note("Too short.\n"))
    count, bad, lines = check_chapters.run([courses / "c" / "m"], courses)
    assert (count, bad) == (1, 1)
    assert PRIVATE_NAME not in "\n".join(lines)
    assert check_chapters.main(["--root", str(courses), "c/m", "--strict"]) == 1
    assert PRIVATE_NAME not in capsys.readouterr().out


def test_chapters_real_tree_completes(capsys: pytest.CaptureFixture[str]) -> None:
    check_chapters.main(["--all"])
    assert "notes meet" in capsys.readouterr().out


# --- link_check -----------------------------------------------------------------------------------


def test_broken_link_found_and_fence_ignored(courses: Path) -> None:
    write(courses / "c" / "m" / "02-b.md", note())
    lesson = write(
        courses / "c" / "m" / "01-a.md",
        note("[ok](02-b.md) [bad](03-missing.md) [web](https://x.io/a)\n```\n[no](nope.md)\n```\n"),
    )
    assert link_check.broken_links(lesson, lesson.read_text(), courses) == ["03-missing.md"]


def test_link_into_private_is_skipped_and_never_named(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(courses / "private" / "c" / "m" / f"{PRIVATE_NAME}.md", note())
    write(
        courses / "c" / "m" / "01-a.md",
        note(f"[x](../../private/c/m/{PRIVATE_NAME}.md) [y](missing.md)\n"),
    )
    assert link_check.main(["--root", str(courses)]) == 1
    out = capsys.readouterr().out
    assert "missing.md" in out
    assert PRIVATE_NAME not in out


def test_sources_link_is_no_error_without_a_library(
    courses: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(link_check.sources, "sources_root", lambda: None)
    lesson = write(courses / "c" / "m" / "01-a.md", note("[p](sources/paper.pdf)\n"))
    assert link_check.broken_links(lesson, lesson.read_text(), courses) == []


def test_built_deck_link_resolves_through_its_spec(courses: Path) -> None:
    slides = courses / "c" / "01-mod" / "slides"
    write(slides / "deck.yaml", "deck:\n  output: mod.pptx\nparts: []\n")
    write(slides / "lectures" / "02-lec.yaml", "deck:\n  title: L\nparts: []\n")
    lesson = write(
        courses / "c" / "01-mod" / "readme.md",
        note(
            "[d](slides/mod.pptx) [p](slides/mod.pdf) [l](slides/lectures/02-lec.pptx)\n"
            "[none](slides/other.pptx) [nolec](slides/lectures/03-gone.pdf)\n"
        ),
    )
    assert link_check.broken_links(lesson, lesson.read_text(), courses) == [
        "slides/other.pptx",
        "slides/lectures/03-gone.pdf",
    ]


def test_deck_output_matches_deck_stamp(courses: Path) -> None:
    from librarian.tools.slides import deck_stamp

    named = write(
        courses / "c" / "01-mod" / "slides" / "deck.yaml", "deck:\n  output: x.pptx\nparts: []\n"
    )
    default = write(
        courses / "c" / "02-two" / "slides" / "deck.yaml", "deck:\n  title: T\nparts: []\n"
    )
    lecture = write(courses / "c" / "02-two" / "slides" / "lectures" / "03-l.yaml", "parts: []\n")
    for spec in (named, default, lecture):
        assert link_check.deck_output(spec) == deck_stamp.pptx_for(spec)


def test_asset_link_unverifiable_only_without_an_overlay(courses: Path) -> None:
    lesson = write(
        courses / "c" / "m" / "notes" / "01-a.md",
        note(
            "![f](../assets/sources/images/fig.png) ![g](../assets/practice/g.png) [n](02-gone.md)\n"
        ),
    )
    # No private/ tree (a clean checkout): asset links cannot be checked; other links still are.
    assert link_check.broken_links(lesson, lesson.read_text(), courses) == ["02-gone.md"]
    # With an overlay, an asset must exist in the tree or the mirror.
    write(courses / "private" / "c" / "m" / "assets" / "sources" / "images" / "fig.png", "png")
    assert link_check.broken_links(lesson, lesson.read_text(), courses) == [
        "../assets/practice/g.png",
        "02-gone.md",
    ]


def test_links_real_tree_completes(capsys: pytest.CaptureFixture[str]) -> None:
    link_check.main([])
    out = capsys.readouterr().out
    assert "broken links found" in out or "All links OK" in out


# --- curriculum_map -------------------------------------------------------------------------------


def test_curriculum_build_and_cli(
    courses: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(courses / "ai" / "01-a" / "readme.md", note("Start: [one](notes/01-one.md)\n"))
    write(courses / "ai" / "01-a" / "notes" / "01-one.md", note("[two](02-two.md)\n"))
    write(courses / "ai" / "01-a" / "notes" / "02-two.md", note("End.\n"))
    out = tmp_path / "map.json"
    assert curriculum_map.main(["--root", str(courses), "--out", str(out), "build"]) == 0
    data = json.loads(out.read_text())
    assert data
    assert curriculum_map.main(["--root", str(courses), "--out", str(out), "issues"]) in (0, 1)
    assert "wrote" in capsys.readouterr().out or out.exists()


def test_curriculum_never_lists_private(courses: Path, tmp_path: Path) -> None:
    write(courses / "ai" / "01-a" / "notes" / "01-one.md", note())
    write(courses / "private" / "ai" / "01-a" / "notes" / f"{PRIVATE_NAME}.md", note())
    out = tmp_path / "map.json"
    curriculum_map.main(["--root", str(courses), "--out", str(out), "build"])
    assert PRIVATE_NAME not in out.read_text()


def test_curriculum_real_tree_completes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "map.json"
    assert curriculum_map.main(["--out", str(out), "build"]) == 0
    assert out.exists()
    curriculum_map.main(["--out", str(out), "issues"])
    assert "issue" in capsys.readouterr().out


# --- check_drills ---------------------------------------------------------------------------------

DRILL = (
    "---\ntitle: D\ntrack: python\ntopic: t\ndifficulty: easy\ntimebox_min: 5\nsource: own\n---\n"
    "## Prompt\n\nx\n\n## Starter\n\ny\n\n## Tests\n\nz\n"
)


def test_drill_schema(courses: Path) -> None:
    write(courses / "programming" / "drills" / "python" / "ok.md", DRILL)
    write(
        courses / "programming" / "drills" / "python" / "bad.md",
        DRILL.replace("difficulty: easy\n", "difficulty: brutal\n"),
    )
    write(courses / "private" / "programming" / "drills" / f"{PRIVATE_NAME}.md", "---\n---\n")
    files, lines = check_drills.run(courses, ["programming/drills"])
    assert files == 2
    assert any("bad.md: unknown difficulty" in line for line in lines)
    assert PRIVATE_NAME not in "\n".join(lines)


def test_drills_real_tree_completes(capsys: pytest.CaptureFixture[str]) -> None:
    check_drills.main([])
    assert "files" in capsys.readouterr().out


# --- check_manifest -------------------------------------------------------------------------------


def test_manifest_optional_by_default_required_on_request(courses: Path) -> None:
    write(courses / "data-science" / "01-m" / "practice" / "lab.py", "print(1)\n")
    assert check_manifest.run(courses)[1] == []
    assert check_manifest.run(courses, require_manifest=True)[1]


def test_manifest_entry_must_exist(courses: Path) -> None:
    base = courses / "data-science" / "01-m" / "practice"
    write(base / "lab.py", "print(1)\n")
    write(
        base / "manifest.yaml",
        'examples:\n  - path: "practice/gone.py"\n    purpose: "x"\n    licence: "course"\n',
    )
    _, problems = check_manifest.run(courses)
    assert any("does not exist" in p for p in problems)


def test_manifest_depth_is_optional_and_must_be_a_depth() -> None:
    entry = (
        '  - path: "practice/lab.py"\n    purpose: "x"\n    demonstrates: []\n    pattern: analysis\n'
        "    language: python\n    runs_offline: true\n    verified_by: none\n    licence: course\n"
    )
    tracked = {"data-science/01-m/practice/lab.py"}

    def problems(extra: str) -> list[str]:
        text = "examples:\n" + entry + extra
        return check_manifest.check_pillar("data-science/01-m", text, tracked, None)

    assert problems("") == []
    assert problems("    depth: deep\n") == []
    assert any("depth 'hard'" in p for p in problems("    depth: hard\n"))


def test_manifest_real_tree_completes(capsys: pytest.CaptureFixture[str]) -> None:
    check_manifest.main([])
    assert "manifest-check" in capsys.readouterr().out


# --- crosswalk ------------------------------------------------------------------------------------


def test_crosswalk_unit_must_exist_and_output_is_stable(courses: Path, tmp_path: Path) -> None:
    write(courses / "programming" / "sql" / "01.md", note())
    write(
        courses / "programming" / "drills" / "sql" / "q.md",
        note(units="[programming/sql, programming/nope]"),
    )
    out = tmp_path / "cw.md"
    code, lines = crosswalk.run(courses, out)
    assert code == 1 and any("programming/nope" in line for line in lines)
    write(courses / "programming" / "drills" / "sql" / "q.md", note(units="[programming/sql]"))
    assert crosswalk.run(courses, out)[0] == 0
    assert "programming/sql" in out.read_text()
    assert crosswalk.run(courses, out, check=True)[0] == 0
    out.write_text("stale")
    assert crosswalk.run(courses, out, check=True)[0] == 1


def test_crosswalk_unit_must_match_case(courses: Path, tmp_path: Path) -> None:
    write(courses / "programming" / "sql" / "01.md", note())
    write(courses / "programming" / "drills" / "q.md", note(units="[programming/SQL]"))
    code, lines = crosswalk.run(courses, tmp_path / "cw.md")
    assert code == 1 and any("unit does not exist: programming/SQL" in line for line in lines)


def test_crosswalk_skips_private_links_silently(courses: Path, tmp_path: Path) -> None:
    write(courses / "private" / "x" / f"{PRIVATE_NAME}.md", note())
    write(
        courses / "interviewing" / "r.md",
        note(f"[a](../private/x/{PRIVATE_NAME}.md)\n"),
    )
    code, lines = crosswalk.run(courses, tmp_path / "cw.md")
    assert code == 0
    assert PRIVATE_NAME not in "\n".join(lines)


def test_crosswalk_real_tree_completes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    crosswalk.main(["--out", str(tmp_path / "cw.md")])
    assert "crosswalk:" in capsys.readouterr().out


# --- smoke_labs -----------------------------------------------------------------------------------


def test_find_folder_refuses_private(courses: Path, tmp_path: Path) -> None:
    (courses / "c" / "practice").mkdir(parents=True)
    (courses / "private" / "c").mkdir(parents=True)
    sources = tmp_path / "src"
    assert smoke_labs.find_folder("c/practice", courses, sources) == courses / "c" / "practice"
    assert smoke_labs.find_folder("private/c", courses, sources) is None


def test_smoke_labs_runs_and_reports(courses: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = courses / "c" / "m" / "practice"
    write(folder / "ok.py", "print('hi')\n")
    write(folder / "boom.py", "raise SystemExit(3)\n")
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 1
    assert "boom" in capsys.readouterr().out


def test_smoke_labs_does_not_run_a_helper_module(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The manifest's `pattern: other` with no `demonstrates` is an imported helper, not a lab."""
    folder = courses / "c" / "m" / "practice"
    write(folder / "ok.py", "print('hi')\n")
    write(folder / "style.py", "raise SystemExit(3)  # a helper: not runnable on its own\n")
    write(
        folder / "manifest.yaml",
        "examples:\n"
        "  - {path: practice/ok.py, pattern: other, demonstrates: [notes/01-a.md]}\n"
        "  - {path: practice/style.py, pattern: other, demonstrates: []}\n",
    )
    assert smoke_labs.helpers(folder) == {"style.py"}
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 0
    out = capsys.readouterr().out
    assert "1 of 1 labs passed" in out and "style.py" not in out


def test_extract_python_strips_ipython_lines() -> None:
    md = (
        "# T\n\n```python\n%matplotlib inline\nx = 1\n```\ntext\n"
        "```python\n%%timeit\n!pip install foo\nls\nls -l data\nhead = 3\n"
        "for i in range(2):\n    %time print(i)\nobj?\n```\n```bash\nls\n```\n"
    )
    code = smoke_labs.extract_python(md)
    lines = code.splitlines()
    assert "x = 1" in lines and "head = 3" in lines
    assert "    pass" in lines and lines.count("pass") == 6
    assert "%" not in code and "!" not in code and "bash" not in code
    compile(code, "nb", "exec")


def test_packages_for_maps_imports() -> None:
    code = "import os\nimport numpy as np\nfrom sklearn.x import y\n"
    assert smoke_labs.packages_for(code) == ["numpy", "scikit-learn"]


def test_smoke_labs_notebooks_run_and_skip(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = courses / "c" / "m" / "practice"
    write(folder / "good.md", "```python\n%time\nls\nprint(1)\n```\n")
    write(folder / "bad.md", "```python\nraise SystemExit(3)\n```\n")
    write(folder / "net.md", "```python\nraise SystemExit(4)\n```\n")
    write(
        folder / "manifest.yaml",
        "examples:\n"
        "  - {path: practice/good.md, language: jupyter, runs_offline: true}\n"
        "  - {path: practice/bad.md, language: jupyter}\n"
        "  - {path: practice/net.md, language: jupyter, runs_offline: false}\n"
        "  - {path: practice/dir, language: jupyter}\n",
    )
    assert smoke_labs.notebook_labs(folder) == {"good.md": True, "bad.md": True, "net.md": False}
    assert smoke_labs.main([str(folder), "--timeout", "60"]) == 1
    out = capsys.readouterr().out
    assert "ok" in out and "FAILED" in out and "skipped" in out
    assert "1 of 2 labs passed, 1 skipped" in out
    assert list(folder.iterdir()) and not list(
        folder.glob("*.py")
    )  # nothing written beside the labs


def test_smoke_labs_include_online_runs_skipped_notebook(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = courses / "c" / "m" / "practice"
    write(folder / "net.md", "```python\nprint(1)\n```\n")
    write(
        folder / "manifest.yaml",
        "examples:\n  - {path: practice/net.md, language: jupyter, runs_offline: false}\n",
    )
    assert smoke_labs.main([str(folder), "--include-online"]) == 0
    assert "1 of 1 labs passed" in capsys.readouterr().out


def test_smoke_labs_skips_an_online_py_lab(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """`runs_offline: false` on a `.py` entry means skipped, as it does for a notebook."""
    folder = courses / "c" / "m" / "practice"
    write(folder / "ok.py", "print('hi')\n")
    write(folder / "net.py", "raise SystemExit(4)  # would need the network\n")
    write(
        folder / "manifest.yaml",
        "examples:\n"
        "  - {path: practice/ok.py, pattern: analysis, runs_offline: true}\n"
        "  - {path: practice/net.py, pattern: analysis, runs_offline: false}\n",
    )
    assert smoke_labs.online_labs(folder) == {"net.py"}
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 0
    assert "1 of 1 labs passed, 1 skipped" in capsys.readouterr().out
    assert smoke_labs.main([str(folder), "--timeout", "20", "--include-online"]) == 1


def test_smoke_labs_skips_a_lab_whose_needs_are_missing(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """`needs` names files a lab reads and does not make; missing means skipped, present means run."""
    folder = courses / "c" / "m" / "practice"
    write(folder / "ok.py", "print('hi')\n")
    write(folder / "reads.py", "print(open('data/rows.csv').read())\n")
    write(
        folder / "manifest.yaml",
        "examples:\n"
        "  - {path: practice/ok.py, pattern: analysis, runs_offline: true}\n"
        "  - {path: practice/reads.py, pattern: analysis, runs_offline: true, needs: [data/rows.csv]}\n",
    )
    assert smoke_labs.missing_needs(folder) == {"reads.py": ["data/rows.csv"]}
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 0
    out = capsys.readouterr().out
    assert "1 of 1 labs passed, 1 skipped" in out
    assert "needs data/rows.csv (not in this checkout)" in out
    write(folder / "data" / "rows.csv", "a\n1\n")
    assert smoke_labs.missing_needs(folder) == {}
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 0
    assert "2 of 2 labs passed" in capsys.readouterr().out


def test_smoke_labs_scratch_copy_keeps_sibling_paths(
    courses: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A lab reaches a sibling module's practice folder, by path and by import, from the copy."""
    folder = courses / "c" / "m1" / "practice"
    write(courses / "c" / "m2" / "practice" / "style.py", "NAME = 'shared'\n")
    write(courses / "c" / "m2" / "practice" / "data" / "rows.csv", "a\n1\n")
    write(
        folder / "lab.py",
        "import sys\nfrom pathlib import Path\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'm2' / 'practice'))\n"
        "import style\n"
        "assert Path('../../m2/practice/data/rows.csv').read_text() == 'a\\n1\\n'\n"
        "Path('out.txt').write_text(style.NAME)\n",
    )
    assert smoke_labs.main([str(folder), "--timeout", "20"]) == 0, capsys.readouterr().out
    assert not (folder / "out.txt").exists()  # output stays in the copy
    # `style` is on disk next door, so it is not asked of the package index
    assert "style" in smoke_labs.local_modules(folder)
    assert smoke_labs.packages_for(
        "import style\nimport numpy\n", smoke_labs.local_modules(folder)
    ) == ["numpy"]


def test_has_script_header() -> None:
    assert smoke_labs.has_script_header("# /// script\n# dependencies = []\n# ///\nprint(1)\n")
    assert not smoke_labs.has_script_header('"""Mentions # /// script in prose."""\nprint(1)\n')


def test_smoke_labs_real_tree_completes() -> None:
    assert smoke_labs.main(["no-such-folder"]) == 2


# --- cli ------------------------------------------------------------------------------------------


def test_cli_dispatch(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli(["courses", "check", "--help"]) == 0
    assert "smoke-labs" in capsys.readouterr().out
    assert cli(["courses", "check", "nope"]) == 2
    assert cli(["courses", "review", "nope"]) == 2


def test_bare_check_and_review_exit_2(capsys: pytest.CaptureFixture[str]) -> None:
    # A workflow step `courses check` with no name must fail, not go green without a check.
    assert cli(["courses", "check"]) == 2
    assert "usage:" in capsys.readouterr().err
    assert cli(["courses", "review"]) == 2


# --- concept homes --------------------------------------------------------------------------------


def _concept_registry(tmp_path: Path) -> Path:
    registry = {
        "concepts": {
            "softmax": {
                "pattern": "\\bsoftmax\\b",
                "homes": [
                    "generative-ai/01-a/notes/01-home.md#softmax",
                    "data-science/01-b/notes/09-deep.md",
                ],
            }
        }
    }
    return write(tmp_path / "concept_homes.json", json.dumps(registry))


def _concept_issues(courses: Path, registry: Path) -> list[dict]:
    issues = curriculum_map.build(courses, None, registry)["issues"]
    return [i for i in issues if i["kind"] == "concept_unlinked"]


def test_concept_homes_report_only_the_unlinked_use(courses: Path, tmp_path: Path) -> None:
    write(
        courses / "generative-ai/01-a/notes/01-home.md",
        note("# Home\n\n## Softmax\n\nSoftmax lives here.\n"),
    )
    write(
        courses / "generative-ai/01-a/notes/02-linked.md",
        note("A [softmax](01-home.md#softmax) again.\n"),
    )
    write(
        courses / "generative-ai/01-a/notes/03-unlinked.md",
        note("intro\n\nThe Softmax of the scores.\n"),
    )
    write(courses / "generative-ai/01-a/notes/04-fenced.md", note("```\nsoftmax(x)\n```\n"))
    write(
        courses / "generative-ai/01-a/notes/05-deeper.md",
        note("softmax, see [deep](../../../data-science/01-b/notes/09-deep.md).\n"),
    )
    write(courses / "data-science/01-b/notes/09-deep.md", note("softmax in depth\n"))
    found = _concept_issues(courses, _concept_registry(tmp_path))
    assert [i["path"] for i in found] == ["generative-ai/01-a/notes/03-unlinked.md"]
    assert "line 6" in found[0]["detail"]
    assert "generative-ai/01-a/notes/01-home.md#softmax" in found[0]["detail"]
    assert "concept_unlinked" in curriculum_map.INFO_KINDS


def test_concept_homes_without_a_registry_report_nothing(courses: Path, tmp_path: Path) -> None:
    write(courses / "generative-ai/01-a/notes/03-unlinked.md", note("The softmax.\n"))
    assert _concept_issues(courses, tmp_path / "missing.json") == []
