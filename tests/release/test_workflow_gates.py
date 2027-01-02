"""No workflow job pushes an image or publishes to the release bucket without a gate: it must
wait on other jobs (`needs:`) or on an approval (`environment:`)."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"
# Text in a job's steps that means it pushes an image or publishes content.
PUBLISHING = ("packages: write", "imagetools create", "s3 cp ")


def _jobs() -> list[tuple[str, str, dict]]:
    out = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for name, job in (yaml.safe_load(path.read_text()).get("jobs") or {}).items():
            out.append((path.name, name, job))
    return out


def _publishes(job: dict) -> bool:
    text = yaml.safe_dump(job)
    return any(marker in text for marker in PUBLISHING)


@pytest.mark.parametrize(("workflow", "name", "job"), [j for j in _jobs() if _publishes(j[2])])
def test_publishing_jobs_are_gated(workflow: str, name: str, job: dict) -> None:
    assert job.get("needs") or job.get("environment"), f"{workflow}:{name}"


def test_the_image_is_pushed_only_after_the_blocking_checks() -> None:
    ci = yaml.safe_load((WORKFLOWS / "ci.yml").read_text())["jobs"]
    needs = set(ci["docker"]["needs"])
    assert {"ci", "architecture", "postgres", "e2e-container"} <= needs
    assert needs <= set(ci) - {"docker"}


def test_a_content_release_publishes_from_main_behind_an_environment() -> None:
    jobs = yaml.safe_load((WORKFLOWS / "content-release.yml").read_text())["jobs"]
    assert jobs["publish"].get("environment")
    runs = " ".join(str(s.get("run", "")) for s in jobs["checks"]["steps"])
    assert 'git merge-base --is-ancestor "$GITHUB_SHA" origin/main' in runs


def test_both_production_jobs_wait_on_the_production_environment() -> None:
    # Its required reviewers are a repository setting; this pins only that both jobs that write
    # to production (the GHCR `production` tag, the release bucket) ask for that environment.
    promote = yaml.safe_load((WORKFLOWS / "promote.yml").read_text())["jobs"]["promote"]
    publish = yaml.safe_load((WORKFLOWS / "content-release.yml").read_text())["jobs"]["publish"]
    assert promote.get("environment") == "production"
    assert publish.get("environment") == "production"


# A non-blocking job must say when to look at it again, so advisory does not become permanent.
REVISIT = re.compile(r"#\s*revisit:\s*(\d{4}-\d{2}-\d{2})\b")


def _advisory_jobs() -> list[tuple[str, str, dict]]:
    return [j for j in _jobs() if j[2].get("continue-on-error") is True]


def _revisit_date(workflow: str, name: str) -> date | None:
    """The date on a `# revisit: YYYY-MM-DD` comment between the job's key and its first step."""
    lines = (WORKFLOWS / workflow).read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln == f"  {name}:")
    for ln in lines[start + 1 :]:
        if re.match(r"  \S", ln):  # next job
            break
        if m := REVISIT.search(ln):
            return date.fromisoformat(m.group(1))
    return None


def test_continue_on_error_jobs_have_a_future_revisit_date() -> None:
    # One test over every advisory job, not one case per job: with no advisory job left it passes
    # instead of skipping, and `test-extras` fails on any skip outside tests/known_skips.txt.
    problems = []
    for workflow, name, _job in _advisory_jobs():
        when = _revisit_date(workflow, name)
        if when is None:
            problems.append(f"{workflow}:{name} has continue-on-error and no `# revisit: DATE`")
        elif when < date.today():
            problems.append(f"{workflow}:{name} revisit date {when} has passed")
    assert not problems, "\n".join(problems)


ROOT = WORKFLOWS.parents[1]


def _check_names() -> set[tuple[str, str]]:
    """Every `courses check <name>` in a workflow `run:` line or a Makefile recipe, with where."""
    texts = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for name, job in (yaml.safe_load(path.read_text()).get("jobs") or {}).items():
            for step in job.get("steps") or []:
                texts[f"{path.name}:{name}"] = (
                    texts.get(f"{path.name}:{name}", "") + "\n" + str(step.get("run", ""))
                )
    texts["Makefile"] = (ROOT / "Makefile").read_text()
    found = set()
    for where, text in texts.items():
        for m in re.finditer(r"librarian courses check(?:[ \t]+(\S+))?", text):
            found.add((where, m.group(1) or ""))
    return found


def test_every_named_course_check_exists() -> None:
    from librarian.cli import _CHECKS

    found = _check_names()
    assert found, "no `courses check` call found: the scan is broken"
    bad = sorted((w, n) for w, n in found if n not in _CHECKS and not n.startswith("$"))
    assert not bad, f"unknown or missing check names (a bare name exits 2): {bad}"


def test_rehearsal_never_writes_latest_or_reloads_and_force_is_an_input() -> None:
    wf = yaml.safe_load((WORKFLOWS / "content-release.yml").read_text())
    inputs = wf[True]["workflow_dispatch"]["inputs"]  # PyYAML reads the key `on` as True
    assert inputs["rehearsal"]["type"] == "boolean"
    assert inputs["force"]["type"] == "boolean"
    steps = wf["jobs"]["publish"]["steps"]
    upload = next(s for s in steps if str(s.get("name", "")).startswith("Upload"))
    run = upload["run"]
    assert "$BUCKET/rehearsal" in run
    assert "check_release_ancestry.py" in run
    # `latest` is written only on the non-rehearsal branch, after the guard.
    assert run.index("check_release_ancestry.py") < run.index('"$BUCKET/latest" --cache-control')
    reload = next(s for s in steps if str(s.get("name", "")).startswith("Ask the host"))
    assert "inputs.rehearsal" in reload["if"]


def _uses() -> list[tuple[str, str]]:
    """Every `uses:` in the workflows, job-level (reusable workflow) and step-level."""
    out = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for job_name, job in (yaml.safe_load(path.read_text()).get("jobs") or {}).items():
            refs = [job["uses"]] if "uses" in job else []
            refs += [s["uses"] for s in job.get("steps") or [] if "uses" in s]
            out += [(f"{path.name}:{job_name}", ref) for ref in refs]
    return out


@pytest.mark.parametrize(("where", "ref"), [u for u in _uses() if not u[1].startswith("./")])
def test_every_action_is_pinned_to_a_commit(where: str, ref: str) -> None:
    _, _, version = ref.partition("@")
    assert re.fullmatch(r"[0-9a-f]{40}", version), (
        f"{where}: {ref} is not pinned to a 40-hex commit"
    )


def test_the_workflows_use_some_actions() -> None:
    assert len(_uses()) > 10
