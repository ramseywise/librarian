"""The host's data lives on a volume that outlives the instance (review P10).

`user_data_replace_on_change = true` replaces the instance whenever user_data changes. Its
root disk is deleted with it, so nothing that must survive may live there: the repository
with .env and Docker's data root (Postgres, search index, Caddy certificates) sit on
`aws_ebs_volume.data`, which has `prevent_destroy`, and the first-boot script mounts that
volume at /srv without ever formatting one that already holds a filesystem.

These are text checks on the HCL and the script. `terraform validate` in CI checks the
schema; nothing here reads from AWS.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

INFRA = Path(__file__).resolve().parents[2] / "infra"
MAIN_TF = INFRA / "main.tf"
TEMPLATE = INFRA / "user_data.sh.tftpl"


def _block(text: str, header: str) -> str:
    """Return the brace-balanced block that starts at `header`."""
    start = text.find(header)
    assert start != -1, f"{header!r} not found"
    depth = 0
    for i in range(text.index("{", start), len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start : i + 1]
    raise AssertionError(f"unbalanced block {header!r}")


@pytest.fixture(scope="module")
def main_tf() -> str:
    return MAIN_TF.read_text()


@pytest.fixture(scope="module")
def template() -> str:
    return TEMPLATE.read_text()


def test_the_data_volume_is_its_own_resource_and_cannot_be_destroyed(main_tf: str) -> None:
    volume = _block(main_tf, 'resource "aws_ebs_volume" "data"')
    assert re.search(r"prevent_destroy\s*=\s*true", volume)
    assert re.search(r"encrypted\s*=\s*true", volume)
    assert "data.aws_subnet.host.availability_zone" in volume


def test_the_volume_is_attached_to_the_instance(main_tf: str) -> None:
    attachment = _block(main_tf, 'resource "aws_volume_attachment" "data"')
    assert "aws_ebs_volume.data.id" in attachment
    assert "aws_instance.host.id" in attachment
    assert re.search(r"stop_instance_before_detaching\s*=\s*true", attachment)


def test_the_instance_boots_with_the_volume_id(main_tf: str) -> None:
    instance = _block(main_tf, 'resource "aws_instance" "host"')
    assert "templatefile(" in instance
    assert "data_volume_id = aws_ebs_volume.data.id" in instance
    # The instance and the volume must be in the same subnet's zone.
    assert "subnet_id              = local.subnet_id" in instance


def test_the_template_has_one_template_value_and_no_stray_interpolation(template: str) -> None:
    # Terraform interpolates ${...} and %{...}; a shell ${VAR} would be read as a template
    # reference and fail the plan, or worse, render empty.
    assert re.findall(r"\$\{([^}]*)\}", template) == ["data_volume_id"]
    assert "%{" not in template


def test_an_existing_filesystem_is_never_formatted(template: str) -> None:
    lines = template.splitlines()
    mkfs = [i for i, line in enumerate(lines) if "mkfs" in line]
    assert len(mkfs) == 1
    guard = lines[mkfs[0] - 1]
    assert guard.strip().startswith('if ! blkid "$DATA_DEVICE"'), guard


def test_docker_is_pointed_at_the_volume_before_it_is_installed(template: str) -> None:
    mount = template.index('mount "$DATA_MOUNT"')
    data_root = template.index('"data-root": "/srv/docker"')
    requires_mount = template.index("RequiresMountsFor=/srv/docker")
    install = template.index("apt-get install -y docker-ce")
    assert mount < data_root < install
    assert requires_mount < install
    assert template.index("mkdir -p /srv/librarian") > mount
