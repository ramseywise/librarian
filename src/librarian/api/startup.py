"""Startup checks for the API: configuration that would fail later, said once at the start."""

from __future__ import annotations

import difflib
from urllib.parse import urlsplit

from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from librarian.config import Settings, known_env_names, unknown_env_vars
from librarian.pricing import PRICES, price_for


def is_loopback(host: str) -> bool:
    return host in {"localhost", "::1"} or host.startswith("127.")


# The compose defaults, which are for a laptop: public mode refuses them.
DEFAULT_POSTGRES_PASSWORD = "librarian-dev"
DEFAULT_GRAFANA_PASSWORD = "admin"


def is_public_deployment(settings: Settings) -> bool:
    """Public mode with a public URL that is not this machine: `docker compose up` on a laptop
    runs the image in public mode too (https://localhost), and keeps its laptop defaults."""
    if not settings.public_mode:
        return False
    host = urlsplit(settings.public_url).hostname or ""
    return bool(host) and not is_loopback(host)


def find_default_password_problems(settings: Settings) -> list[str]:
    """On a public deployment, the compose default Postgres or Grafana password is an error naming the variable."""
    if not is_public_deployment(settings):
        return []
    problems = []
    try:
        pg_password = make_url(settings.database_url).password if settings.database_url else None
    except ArgumentError:
        pg_password = None
    if pg_password == DEFAULT_POSTGRES_PASSWORD:
        problems.append(
            "POSTGRES_PASSWORD is the default on a public deployment (LIBRARIAN_PUBLIC with a non-local LIBRARIAN_PUBLIC_URL): set your own in .env"
        )
    if settings.grafana_admin_password == DEFAULT_GRAFANA_PASSWORD:
        problems.append(
            "GRAFANA_ADMIN_PASSWORD is the default on a public deployment (LIBRARIAN_PUBLIC with a non-local LIBRARIAN_PUBLIC_URL): set your own in .env"
        )
    return problems


def find_problems(
    settings: Settings, *, host: str | None = None, insecure: bool = False
) -> tuple[list[str], list[str]]:
    """(errors, warnings), one line each. The API refuses to start on any error.

    Errors: the wiki or courses directory is missing, the chat model is not in the price table,
    the chat is enabled with no key for its provider, open mode (no login and no LIBRARIAN_API_TOKEN)
    where the API is reachable from outside (public mode, or a non-loopback `host` without
    `insecure`), a login method without LIBRARIAN_PUBLIC_URL or the session secret, and on a public deployment the default Postgres or Grafana password. Warnings:
    a non-loopback `host` served open under `insecure`.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not settings.wiki_dir.is_dir():
        errors.append(f"wiki directory missing: {settings.wiki_dir}")
    if not settings.courses_dir.is_dir():
        errors.append(f"courses directory missing: {settings.courses_dir}")
    errors.extend(find_model_problems(settings))
    if settings.chat_enabled and not settings.chat_api_key:
        key = "GEMINI_API_KEY" if settings.chat_provider == "gemini" else "ANTHROPIC_API_KEY"
        errors.append(f"{key} is not set (or set LIBRARIAN_CHAT_ENABLED=false)")
    if settings.open_mode:
        if settings.public_mode:
            errors.append(
                "neither a login method nor LIBRARIAN_API_TOKEN is set in public mode (LIBRARIAN_PUBLIC)"
            )
        elif host is not None and not is_loopback(host):
            line = f"no login method or LIBRARIAN_API_TOKEN is set and the API binds {host}"
            if insecure:
                warnings.append(f"{line}: serving it open (--insecure)")
            else:
                errors.append(f"{line} (set one, or pass --insecure to serve unauthenticated)")
    errors.extend(find_login_problems(settings))
    errors.extend(find_default_password_problems(settings))
    warnings.extend(find_unknown_env_warnings())
    return errors, warnings


def find_unknown_env_warnings() -> list[str]:
    """One warning per `LIBRARIAN_*` variable nothing reads, with the closest known name."""
    known = sorted(known_env_names())
    out = []
    for name in unknown_env_vars():
        near = difflib.get_close_matches(name, known, n=1)
        hint = f" (did you mean {near[0]}?)" if near else ""
        out.append(f"unknown environment variable {name}: ignored{hint}")
    return out


def find_login_problems(settings: Settings) -> list[str]:
    """A login method needs the URL its links point at, and OAuth a secret to sign its state."""
    methods = settings.login_methods
    if not methods:
        return []
    problems = []
    if not settings.public_url.startswith(("https://", "http://localhost", "http://127.")):
        problems.append(
            "LIBRARIAN_PUBLIC_URL must be the https URL users open (or http://localhost) "
            f"when login is configured ({', '.join(methods)})"
        )
    if set(methods) & {"google", "github"} and len(settings.session_secret) < 32:
        problems.append("LIBRARIAN_SESSION_SECRET must be at least 32 characters for OAuth login")
    return problems


def find_model_problems(settings: Settings) -> list[str]:
    """The configured chat model must be in the price table, or the spend cap cannot count it."""
    if price_for(settings.chat_model) is None:
        name = "GEMINI_MODEL" if settings.chat_provider == "gemini" else "ANTHROPIC_MODEL"
        return [
            f"{name} {settings.chat_model!r} has no entry in the price table "
            f"(librarian.pricing); known: {', '.join(sorted(PRICES))}"
        ]
    return []
