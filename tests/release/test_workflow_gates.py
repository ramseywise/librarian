"""No workflow job pushes an image or publishes to the release bucket without a gate: it must
wait on other jobs (`needs:`) or on an approval (`environment:`)."""

from __future__ import annotations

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
