"""The compose tmpfs masks are the image-side gate that keeps data/*/private out of the
containers. No workflow runs the compose e2e, so this reads the file itself."""

from __future__ import annotations

from pathlib import Path

import yaml

COMPOSE = Path(__file__).resolve().parents[2] / "docker-compose.yml"
MASKS = {"/app/data/wiki/private", "/app/data/courses/private"}
# Runs only `mkdir -p` to create the mountpoints the masks need, so it cannot carry them itself.
MOUNTPOINT_MAKER = "prepare"


def _services() -> dict[str, dict]:
    return yaml.safe_load(COMPOSE.read_text())["services"]


def test_indexer_and_api_mask_both_private_trees() -> None:
    services = _services()
    for name in ("indexer", "librarian"):
        assert set(services[name].get("tmpfs") or []) >= MASKS, name


def test_every_service_that_mounts_data_masks_the_private_trees() -> None:
    for name, svc in _services().items():
        mounts = [str(v).split(":")[0] for v in svc.get("volumes") or []]
        if "./data" in mounts and name != MOUNTPOINT_MAKER:
            assert set(svc.get("tmpfs") or []) >= MASKS, name


def test_the_mountpoint_maker_only_makes_directories() -> None:
    assert _services()[MOUNTPOINT_MAKER]["entrypoint"][:2] == ["mkdir", "-p"]
