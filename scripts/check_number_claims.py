"""Fail when a number repeated across docs and code disagrees between surfaces.

`docs/number-claims.json` declares each repeated number once: an id, the value, the setup it holds
under, a context regex that finds a mention, and the surfaces (files) it appears on. The first
surface is the one that declares it. For every surface, every match of the context must carry the
declared value (the regex's capture groups joined with "/"); a surface with no match also fails,
since the claim is then stale. Put the date in the context where `docs/status.md` has dated history
rows that give different values on purpose.

    uv run --no-project python scripts/check_number_claims.py [--root DIR] [--claims PATH]

Exit 0 when every claim holds, 1 when one does not, 2 on a malformed claims file. This locks the
surfaces to the declared value; it does not re-measure anything. Skipped: nothing is read under
`private/`, and `data/raw/` is not a surface.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLAIMS = "docs/number-claims.json"


class ClaimsError(ValueError):
    """The claims file is malformed or names a surface the check may not read."""


@dataclass(frozen=True)
class Surface:
    file: str
    context: str


@dataclass(frozen=True)
class Claim:
    id: str
    value: str
    setup: str
    surfaces: tuple[Surface, ...]


def load_claims(path: Path) -> list[Claim]:
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ClaimsError(f"cannot read {path}: {exc}") from exc
    claims: list[Claim] = []
    seen: set[str] = set()
    for raw in spec.get("claims", []):
        cid = raw.get("id", "")
        for key in ("id", "value", "setup", "context", "surfaces"):
            if not raw.get(key):
                raise ClaimsError(f"claim {cid or raw!r}: missing {key!r}")
        if cid in seen:
            raise ClaimsError(f"duplicate claim id {cid!r}")
        seen.add(cid)
        surfaces: list[Surface] = []
        for item in raw["surfaces"]:
            file, context = (
                (item, raw["context"]) if isinstance(item, str) else (item["file"], item["context"])
            )
            if "private" in PurePosixPath(file).parts or file.startswith("data/raw/"):
                raise ClaimsError(f"claim {cid}: surface {file!r} is not allowed")
            surfaces.append(Surface(file, context))
        claims.append(Claim(cid, raw["value"], raw["setup"], tuple(surfaces)))
    return claims


def mentions(text: str, context: str) -> list[str]:
    """The value each match of `context` carries: its capture groups joined with "/"."""
    found: list[str] = []
    for m in re.finditer(context, text, re.S):
        groups = m.groups() or (m.group(0),)
        found.append("/".join(g or "" for g in groups))
    return found


def check(root: Path, claims: list[Claim]) -> list[str]:
    errors: list[str] = []
    for claim in claims:
        declaring = claim.surfaces[0].file
        for surface in claim.surfaces:
            path = root / surface.file
            if not path.is_file():
                errors.append(
                    f"{claim.id}: surface {surface.file} is missing (declared in {declaring})"
                )
                continue
            try:
                found = mentions(path.read_text(encoding="utf-8"), surface.context)
            except re.error as exc:
                raise ClaimsError(f"claim {claim.id}: bad context regex: {exc}") from exc
            if not found:
                errors.append(
                    f"{claim.id}: {surface.file} has no mention of it (declared in {declaring}); "
                    f"stale claim or the surface dropped it"
                )
            for got in found:
                if got.casefold() != claim.value.casefold():
                    errors.append(
                        f"{claim.id}: declared {claim.value!r} in {declaring} "
                        f"({claim.setup}); {surface.file} says {got!r}"
                    )
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--claims", type=Path, default=None)
    args = ap.parse_args(argv)
    claims_path = args.claims or args.root / DEFAULT_CLAIMS
    try:
        claims = load_claims(claims_path)
        errors = check(args.root, claims)
    except ClaimsError as exc:
        print(f"number-claims: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("number-claims FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"number-claims OK: {len(claims)} claims hold on every surface")
    return 0


if __name__ == "__main__":
    sys.exit(main())
