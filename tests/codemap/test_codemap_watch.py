"""The watched-repo mirror: watchlist parsing, star sync, pull state and the changes report.

Git runs against a local repository in a temp directory; nothing here touches the network.
"""

from __future__ import annotations

import subprocess
from datetime import date
from pathlib import Path

import pytest

from librarian.tools.codemap import watch
from librarian.tools.codemap.watch import WatchedRepo


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def upstream(tmp_path: Path) -> Path:
    """A local repository with one commit, standing in for a GitHub remote."""
    repo = tmp_path / "upstream"
    repo.mkdir()
    _git(repo, "init", "--quiet", "--initial-branch=main")
    (repo / "a.py").write_text("def a():\n    return 1\n")
    _git(repo, "add", "a.py")
    _git(repo, "commit", "--quiet", "-m", "first")
    return repo


@pytest.fixture
def local_urls(monkeypatch: pytest.MonkeyPatch, upstream: Path) -> None:
    """Every watched repo clones from the local upstream instead of github.com."""
    monkeypatch.setattr(WatchedRepo, "url", property(lambda self: str(upstream)))


def test_parse_reads_state_name_and_scope() -> None:
    repos = watch.parse_watchlist(
        "# comment\n\non  | Owner/Repo | agents | with a pipe\noff | a/b.c | other\n"
    )
    assert repos == [
        WatchedRepo("Owner/Repo", "agents | with a pipe", True),
        WatchedRepo("a/b.c", "other", False),
    ]


@pytest.mark.parametrize(
    "line",
    ["on | not-a-repo | x", "maybe | a/b | x", "on | a/b", "on | a/b/c | x", "on | ../b | x"],
)
def test_parse_rejects_a_malformed_line(line: str) -> None:
    with pytest.raises(ValueError, match="line 1"):
        watch.parse_watchlist(line)


def test_parse_rejects_a_repeated_repo_whatever_the_case() -> None:
    with pytest.raises(ValueError, match="listed twice"):
        watch.parse_watchlist("on | a/b | x\noff | A/B | y\n")


def test_slug_is_a_single_lowercase_directory_name() -> None:
    assert WatchedRepo("Future-House/paper-qa", "", True).slug == "future-house--paper-qa"


def test_shipped_watchlist_parses() -> None:
    repos = watch.load_watchlist()
    assert repos, "watch_repos.txt is empty"
    assert len({r.slug for r in repos}) == len(repos)
    assert any(r.enabled for r in repos)


def test_sync_stars_appends_new_ones_and_never_touches_existing_lines(tmp_path: Path) -> None:
    path = tmp_path / "watch.txt"
    path.write_text("off | a/b | turned off by hand\n")

    added = watch.sync_stars(path, [("A/B", "still starred"), ("c/d", "new | one\nline two")])

    assert added == ["c/d"]
    repos = watch.load_watchlist(path)
    assert repos[0] == WatchedRepo("a/b", "turned off by hand", False)
    assert repos[1] == WatchedRepo("c/d", "new / one line two", True)
    assert watch.sync_stars(path, [("c/d", "")]) == []


def test_sync_stars_gives_an_empty_description_a_scope(tmp_path: Path) -> None:
    path = tmp_path / "watch.txt"
    watch.sync_stars(path, [("a/b", "")])
    assert watch.load_watchlist(path) == [WatchedRepo("a/b", "starred", True)]


def test_select_opts_in_a_named_off_repo_and_rejects_an_unknown_one() -> None:
    repos = [WatchedRepo("a/b", "x", False), WatchedRepo("c/d", "y", True)]
    assert watch._select(repos, None) == repos
    assert watch._select(repos, ["A/B"]) == [WatchedRepo("a/b", "x", True)]
    with pytest.raises(ValueError, match="not in the watchlist"):
        watch._select(repos, ["e/f"])


@pytest.mark.usefixtures("local_urls")
def test_pull_changes_and_mark_audited(tmp_path: Path, upstream: Path) -> None:
    mirror = tmp_path / "mirror"
    repo = WatchedRepo("o/r", "scope", True)
    off = WatchedRepo("o/off", "scope", False)

    assert watch.pull_all([repo, off], mirror) == {"o/r": "new"}
    assert (mirror / "o--r" / "a.py").is_file()
    assert not (mirror / "o--off").exists()
    first = watch.load_state(mirror)["o/r"]["head"]
    assert first == _git(upstream, "rev-parse", "HEAD")

    # Never audited: reported as new, with no diff to read.
    report = watch.changes(repo, mirror, watch.load_state(mirror))
    assert report is not None and "never audited" in report

    assert watch.mark_audited([repo], mirror) == ["o/r"]
    assert watch.changes(repo, mirror, watch.load_state(mirror)) is None
    assert watch.mark_audited([repo], mirror) == []
    assert watch.pull_all([repo], mirror) == {"o/r": "unchanged"}

    (upstream / "b.py").write_text("def b():\n    return 2\n")
    _git(upstream, "add", "b.py")
    _git(upstream, "commit", "--quiet", "-m", "add b")

    assert watch.pull_all([repo], mirror) == {"o/r": "moved"}
    report = watch.changes(repo, mirror, watch.load_state(mirror))
    assert report is not None
    assert "1 commit(s)" in report and "add b" in report and "b.py" in report
    # The audited mark only moves when asked.
    assert watch.load_state(mirror)["o/r"]["audited"] == first


@pytest.mark.usefixtures("local_urls")
def test_pull_repairs_a_broken_checkout_and_follows_a_force_push(
    tmp_path: Path, upstream: Path
) -> None:
    mirror = tmp_path / "mirror"
    repo = WatchedRepo("o/r", "scope", True)
    watch.pull_all([repo], mirror)

    # A checkout that died half way: the file is gone from the working tree.
    (mirror / "o--r" / "a.py").unlink()
    assert watch.pull_all([repo], mirror) == {"o/r": "unchanged"}
    assert (mirror / "o--r" / "a.py").is_file()

    (upstream / "a.py").write_text("def a():\n    return 9\n")
    _git(upstream, "commit", "--quiet", "--amend", "-am", "rewritten")
    assert watch.pull_all([repo], mirror) == {"o/r": "moved"}
    assert "return 9" in (mirror / "o--r" / "a.py").read_text()


def test_a_failed_clone_is_reported_and_leaves_no_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(WatchedRepo, "url", property(lambda self: str(tmp_path / "missing")))
    mirror = tmp_path / "mirror"
    assert watch.pull_all([WatchedRepo("o/r", "s", True)], mirror) == {"o/r": "failed"}
    assert watch.load_state(mirror) == {}


@pytest.mark.usefixtures("local_urls")
def test_mirrored_repos_lists_only_cloned_on_repos(tmp_path: Path) -> None:
    mirror = tmp_path / "mirror"
    path = tmp_path / "watch.txt"
    path.write_text("on | o/r | x\non | o/notyet | y\noff | o/off | z\n")
    watch.pull_all([WatchedRepo("o/r", "x", True)], mirror)

    assert watch.mirrored_repos(path, mirror) == [("o--r", mirror / "o--r")]


def test_unreadable_state_is_treated_as_empty(tmp_path: Path) -> None:
    (tmp_path / watch.STATE_FILENAME).write_text("{not json")
    assert watch.load_state(tmp_path) == {}


def test_main_list_and_unknown_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CODEMAP_WATCH_DIR", str(tmp_path / "mirror"))
    path = tmp_path / "watch.txt"
    path.write_text("on | o/r | x\noff | o/off | z\n")

    assert watch.main(["--watch-file", str(path), "--list"]) == 0
    out = capsys.readouterr().out
    assert "on  o/r" in out and "off o/off" in out and "not pulled" in out

    assert watch.main(["--watch-file", str(path), "--only", "x/y"]) == 1
    assert "not in the watchlist" in capsys.readouterr().err


def _item(name: str, stars: int, created: str, **extra: object) -> dict:
    return {
        "full_name": name,
        "stargazers_count": stars,
        "created_at": f"{created}T00:00:00Z",
    } | extra


def test_rank_candidates_orders_by_stars_per_day_and_drops_known_forks_and_bad_rows() -> None:
    found = {
        "llm": [
            _item("a/slow", 9000, "2026-01-01"),
            _item("b/fast", 3000, "2026-06-21", language="Python", description="x | y"),
            _item("Known/Repo", 99999, "2026-06-01"),
            _item("c/fork", 99999, "2026-06-01", fork=True),
            _item("not a repo", 5, "2026-06-01"),
            _item("d/nodate", 5, ""),
        ],
        "rag": [_item("b/fast", 3000, "2026-06-21")],
    }
    ranked = watch.rank_candidates(found, {"known/repo"}, date(2026, 7, 1), per_topic=10)

    assert [c.full_name for c in ranked] == ["b/fast", "a/slow"]
    assert ranked[0].per_day == 300.0 and ranked[0].topics == ("llm", "rag")
    top = watch.rank_candidates(found, set(), date(2026, 7, 1), per_topic=1)
    assert [(c.full_name, c.topics[0]) for c in top] == [("Known/Repo", "llm"), ("b/fast", "rag")]


def test_discover_writes_a_report_and_fails_when_every_search_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "watch.txt"
    path.write_text("on | o/r | x\n")
    today = date.today().isoformat()
    monkeypatch.setattr(
        watch,
        "search_topic",
        lambda topic, since, min_stars: (
            [_item("o/r", 9, today), _item("n/new", 700, today)] if topic == "llm" else None
        ),
    )
    found = watch.discover(path, tmp_path / "m", since_days=30, min_stars=1, per_topic=5)
    assert found is not None and [c.full_name for c in found] == ["n/new"]
    report = (tmp_path / "m" / watch.CANDIDATES_FILENAME).read_text()
    assert "| n/new |" in report and "o/r" not in report

    monkeypatch.setattr(watch, "search_topic", lambda *a: None)
    assert watch.discover(path, tmp_path / "m2", 30, 1, 5) is None
    assert not (tmp_path / "m2").exists()


def test_audit_order_puts_never_audited_first_then_oldest_audit() -> None:
    repos = watch.parse_watchlist(
        "on | a/new | x\non | b/old | x\non | c/recent | x\non | d/new | x\n"
    )
    state = {"b/old": {"audited_on": "2026-01-01"}, "c/recent": {"audited_on": "2026-06-01"}}
    assert [r.full_name for r in watch.audit_order(repos, state)] == [
        "a/new",
        "d/new",
        "b/old",
        "c/recent",
    ]


def test_bare_mark_audited_is_refused_away_from_a_terminal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "watch.txt"
    path.write_text("on | o/r | x\n")
    monkeypatch.setenv("CODEMAP_WATCH_DIR", str(tmp_path / "m"))
    assert watch.main(["--watch-file", str(path), "--mark-audited"]) == 1
    assert "name the repos" in capsys.readouterr().err


def test_backlog_overview_ranks_by_priority_and_groups_by_repo(tmp_path: Path) -> None:
    audits = tmp_path / watch.AUDITS_DIRNAME
    audits.mkdir()
    assert watch.write_backlog_overview(tmp_path, date(2026, 12, 25)) is None
    (audits / watch.BACKLOG_FILENAME).write_text(
        "# Repo audit backlog\n\n## Open\n"
        "- [ ] B001 | P2 | course | a/one | Second thing | small | r.md §1\n"
        "- [ ] B002 | prototyping | b/two | No priority yet | medium | r.md §2\n"
        "- [x] B003 | P1 | librarian | a/one | Fix | the pipe | small | r.md §3\n"
        "\n## Filed\n- [ ] B004 | P1 | course | b/two | Has an issue | large | r.md §4\n"
        "\n## Declined\n- a/one | An idea | a reason | 2026-12-25\n",
        encoding="utf-8",
    )
    out, count = watch.write_backlog_overview(tmp_path, date(2026, 12, 25)) or (None, 0)
    assert out == audits / watch.OVERVIEW_FILENAME and count == 4
    text = out.read_text(encoding="utf-8")
    ranked = [line.split("|")[1].strip() for line in text.splitlines() if line.startswith("| B")]
    assert ranked == ["B003", "B004", "B001", "B002"]
    assert "| B003 | P1 | librarian | small | Fix | the pipe | a/one | done |" in text
    assert "| B004 | P1 | course | large | Has an issue | b/two | filed |" in text
    assert "- P? B002 (prototyping, medium, open): No priority yet [r.md §2]" in text
    assert text.index("### a/one") < text.index("### b/two")
    assert "An idea" not in text


@pytest.mark.usefixtures("local_urls")
def test_changes_strips_invisible_characters_and_caps_commit_subjects(
    tmp_path: Path, upstream: Path
) -> None:
    mirror = tmp_path / "mirror"
    repo = WatchedRepo("o/r", "scope", True)
    watch.pull_all([repo], mirror)
    watch.mark_audited([repo], mirror)
    # zero-width space, right-to-left override, a tag-block character, and a backtick.
    hostile = "fix\u200b bug \u202egnirts\u202c \U000e0041 `x`"
    for i, subject in enumerate([hostile, "y" * 500]):
        (upstream / f"c{i}.py").write_text(f"x = {i}\n")
        _git(upstream, "add", ".")
        _git(upstream, "commit", "--quiet", "-m", subject)
    watch.pull_all([repo], mirror)
    report = watch.changes(repo, mirror, watch.load_state(mirror))
    assert report is not None
    log_lines = [ln for ln in report.splitlines() if ln.startswith("`")]
    assert len(log_lines) == 2
    for ch in ("\u200b", "\u202e", "\u202c", "\U000e0041"):
        assert ch not in report
    assert any("fix bug gnirts" in ln for ln in log_lines)
    # The backticks of the subject cannot close the span early.
    assert all(ln.count("`") == 2 for ln in log_lines)
    assert max(len(ln) for ln in log_lines) <= watch.MAX_SUBJECT_CHARS + 2


def test_scope_text_drops_invisible_characters() -> None:
    assert watch._scope_text("a\u200b b\u202e | c\n\U000e0041d") == "a b / c d"


def test_a_mirror_dir_can_bring_its_own_watchlist(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "watch_repos.txt").write_text("on | plant/one | fixture\n")
    monkeypatch.setenv("CODEMAP_WATCH_DIR", str(tmp_path))
    assert [r.full_name for r in watch.load_watchlist()] == ["plant/one"]
    monkeypatch.delenv("CODEMAP_WATCH_DIR")
    assert "plant/one" not in [r.full_name for r in watch.load_watchlist()]


@pytest.mark.usefixtures("local_urls")
def test_diff_prints_one_mirrored_commit_and_refuses_anything_else(
    tmp_path: Path,
    upstream: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mirror = tmp_path / "mirror"
    monkeypatch.setenv("CODEMAP_WATCH_DIR", str(mirror))
    watch_file = tmp_path / "watch.txt"
    watch_file.write_text("on | o/r | scope\n")
    repo = WatchedRepo("o/r", "scope", True)
    (upstream / "b.py").write_text("def b():\n\treturn\u202e 2\n" + "x = 1\n" * 900)
    _git(upstream, "add", "b.py")
    _git(upstream, "commit", "--quiet", "-m", "add b")
    sha = _git(upstream, "rev-parse", "HEAD")
    watch.pull_all([repo], mirror)

    report = watch.commit_diff(repo, mirror, sha[:10])
    assert report is not None
    assert report.startswith(f"## o/r {sha[:12]} `add b`")
    assert "b.py" in report and "+\treturn 2" in report and "\u202e" not in report
    assert "more line(s); read the files at" in report
    assert len(report.splitlines()) < watch.MAX_DIFF_LINES + 10

    # Not a hash, an option in disguise, or a commit the mirror does not hold.
    assert watch.commit_diff(repo, mirror, "HEAD") is None
    assert watch.commit_diff(repo, mirror, "--output=/tmp/x") is None
    assert watch.commit_diff(repo, mirror, "0" * 40) is None
    assert watch.commit_diff(WatchedRepo("o/none", "s", True), mirror, sha) is None

    base = ["--watch-file", str(watch_file)]
    assert watch.main([*base, "--diff", sha, "--only", "o/r"]) == 0
    assert "add b" in capsys.readouterr().out
    assert watch.main([*base, "--diff", sha]) == 1
    assert watch.main([*base, "--diff", "0" * 40, "--only", "o/r"]) == 1


def test_backlog_overview_glosses_checklist_codes_with_titles(tmp_path: Path) -> None:
    audits = tmp_path / watch.AUDITS_DIRNAME
    audits.mkdir()
    (audits / watch.CHECKLIST_FILENAME).write_text(
        "| id | Check | who |\n|---|---|---|\n"
        "| S1 | Tenant scope is enforced at the boundary | R |\n"
        "| S4 | Owner check on thread ids | R |\n"
        "| C6 | CI never hides a failure with `\\|\\| true` | R |\n",
        encoding="utf-8",
    )
    titles = watch.parse_checklist_titles((audits / watch.CHECKLIST_FILENAME).read_text())
    assert titles["C6"] == "CI never hides a failure with `|| true`"
    backlog = audits / watch.BACKLOG_FILENAME
    backlog.write_text(
        "## Open\n- [ ] B272 | P1 | atlas | ours/kiez | Tenancy | medium | "
        "parity.md atlas S1 S4 ; filed atlas#135\n",
        encoding="utf-8",
    )
    out, _ = watch.write_backlog_overview(tmp_path, date(2026, 12, 26)) or (None, 0)
    assert out is not None
    text = out.read_text(encoding="utf-8")
    assert (
        "[parity.md atlas S1 (Tenant scope is enforced at the boundary) "
        "S4 (Owner check on thread ids) ; filed atlas#135]" in text
    )
    backlog.write_text(backlog.read_text().replace("S4", "S9"), encoding="utf-8")
    with pytest.raises(ValueError, match="S9"):
        watch.write_backlog_overview(tmp_path, date(2026, 12, 26))
