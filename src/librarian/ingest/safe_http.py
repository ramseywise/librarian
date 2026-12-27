"""An outbound HTTP client that will not connect to internal addresses.

The scrapers, the presenter's image fetch and the release store follow redirects, and a feed, a
bookmark or a bucket can answer with a redirect to `http://169.254.169.254/` or `http://localhost:…`.
`safe_client()` returns an `httpx.Client` whose transport checks every request, the first one and
each redirect hop (httpx hands every hop to the transport):

1. the host is resolved once, here (a literal IP is not resolved);
2. if any resolved address is loopback, private (RFC 1918, ULA), link-local, multicast,
   unspecified, reserved or otherwise not globally routable, the request fails with
   `UnsafeAddressError` (an `httpx.TransportError`, so existing `except httpx.HTTPError` handlers
   treat it as a failed fetch). IPv4-mapped IPv6 addresses are judged as the IPv4 address;
3. the connection is made to the address that was checked, not to the name: the request URL's
   host is replaced by that IP, `Host` stays the original, and the TLS server name (SNI and
   certificate check) is the original host. A second lookup by the connection layer, which a
   rebinding DNS server could answer differently, never happens.

Where an internal address is legitimate, the operator says so explicitly: the caller passes
`allow_private_addresses=True`; the settings `LIBRARIAN_SCRAPE_ALLOW_PRIVATE_ADDRESSES` (scrapers
and the presenter) and `LIBRARIAN_RELEASE_ALLOW_PRIVATE_ADDRESSES` (the release store) feed it.
Allowing private addresses lifts the check for every address, so it is all or nothing per client.

Bodies are bounded too (`fetch_bounded`, `iter_bounded`): a total deadline that a server dripping
one byte at a time cannot stretch, and a byte cap on the raw body and on the decoded one (a gzip
bomb), enforced while streaming, so an oversized answer is never held whole in memory.

Environment proxies are not used (`trust_env=False`): through a proxy the proxy resolves the name,
which the check could not see.
"""

from __future__ import annotations

import ipaddress
import socket
import time
from collections.abc import Callable, Iterator, Sequence
from typing import Any

import httpx

# (host, port) -> addresses. Tests pass a fake; the default asks the system resolver.
Resolver = Callable[[str, int], Sequence[str]]

_DEFAULT_PORTS = {"http": 80, "https": 443}
MAX_REDIRECTS = 5

# Per-caller caps for `fetch_bounded` (bytes) and the total deadline (seconds). The release store
# sets its own for archives.
FEED_MAX_BYTES = 5 * 1024 * 1024
HTML_MAX_BYTES = 10 * 1024 * 1024
IMAGE_MAX_BYTES = 20 * 1024 * 1024
DEFAULT_DEADLINE_S = 30.0
IMAGE_DEADLINE_S = 60.0


class UnsafeAddressError(httpx.TransportError):
    """The request would reach an address `safe_client` does not allow."""


class TooLargeError(httpx.TransportError):
    """The body, as sent or after decoding, is larger than the caller's cap."""


class DeadlineExceededError(httpx.TimeoutException):
    """The whole fetch took longer than the caller's deadline."""


def system_resolver(host: str, port: int) -> list[str]:
    """Every address the system resolver gives for `host`, as text, in its order."""
    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return [str(info[4][0]) for info in infos]


def _parse(address: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    ip = ipaddress.ip_address(address.split("%", 1)[0])  # drop an IPv6 zone id ("fe80::1%en0")
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        return ip.ipv4_mapped
    return ip


def blocked_reason(address: str) -> str | None:
    """Why `address` is refused ("loopback", "private", ...), or None if it may be used."""
    ip = _parse(address)
    for reason, hit in (
        ("unspecified", ip.is_unspecified),
        ("loopback", ip.is_loopback),
        ("link-local", ip.is_link_local),
        ("multicast", ip.is_multicast),
        ("private", ip.is_private),
        ("reserved", ip.is_reserved),
        ("not globally routable", not ip.is_global),
    ):
        if hit:
            return reason
    return None


class SafeTransport(httpx.BaseTransport):
    """Resolve, check, then connect to the checked address (see the module docstring)."""

    def __init__(
        self,
        *,
        allow_private_addresses: bool = False,
        resolver: Resolver | None = None,
        inner: httpx.BaseTransport | None = None,
    ) -> None:
        self._allow = allow_private_addresses
        self._resolve = resolver or system_resolver
        self._inner = inner or httpx.HTTPTransport()

    def _addresses(self, host: str, port: int) -> list[str]:
        try:
            ipaddress.ip_address(host)
            literal = True
        except ValueError:
            literal = False
        if literal:
            addresses = [host]
        else:
            try:
                addresses = list(self._resolve(host, port))
            except OSError as exc:
                raise httpx.ConnectError(f"cannot resolve {host}: {exc}") from exc
        if not addresses:
            raise httpx.ConnectError(f"cannot resolve {host}: no addresses")
        if not self._allow:
            for address in addresses:
                reason = blocked_reason(address)
                if reason:
                    raise UnsafeAddressError(
                        f"refusing {host}: it resolves to {address} ({reason}). "
                        "An operator can allow internal addresses with "
                        "LIBRARIAN_SCRAPE_ALLOW_PRIVATE_ADDRESSES or "
                        "LIBRARIAN_RELEASE_ALLOW_PRIVATE_ADDRESSES."
                    )
        return addresses

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        host = request.url.host
        port = request.url.port or _DEFAULT_PORTS.get(request.url.scheme, 0)
        last: httpx.ConnectError | httpx.ConnectTimeout | None = None
        for address in self._addresses(host, port):
            pinned = httpx.Request(
                request.method,
                request.url.copy_with(host=address.split("%", 1)[0]),
                headers=request.headers,  # Host stays the original name
                stream=request.stream,
                extensions={**request.extensions, "sni_hostname": host},
            )
            try:
                return self._inner.handle_request(pinned)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                last = exc  # try the next address of the same name
        raise last if last is not None else httpx.ConnectError(f"cannot connect to {host}")

    def close(self) -> None:
        self._inner.close()


def safe_client(
    *,
    allow_private_addresses: bool | None = None,
    resolver: Resolver | None = None,
    transport: httpx.BaseTransport | None = None,
    **client_kwargs: Any,  # noqa: ANN401 - passed to httpx.Client (timeout, headers, ...)
) -> httpx.Client:
    """An `httpx.Client` that checks and pins every address it connects to; follows redirects.

    `allow_private_addresses` None means the `scrape_allow_private_addresses` setting. `resolver`
    and `transport` (the layer that really sends) are for tests. Other keyword arguments go to
    `httpx.Client`.
    """
    if allow_private_addresses is None:
        from librarian.config import get_settings

        allow_private_addresses = get_settings().scrape_allow_private_addresses
    client_kwargs.setdefault("follow_redirects", True)
    client_kwargs.setdefault("max_redirects", MAX_REDIRECTS)
    return httpx.Client(
        transport=SafeTransport(
            allow_private_addresses=allow_private_addresses, resolver=resolver, inner=transport
        ),
        trust_env=False,
        **client_kwargs,
    )


def iter_bounded(
    resp: httpx.Response,
    *,
    max_bytes: int,
    deadline_s: float,
    started: float | None = None,
) -> Iterator[bytes]:
    """Decoded chunks of a streaming response, stopping at a byte cap or a total deadline.

    `max_bytes` bounds both what came over the wire (`num_bytes_downloaded`) and what it decodes
    to, so a small gzip body that inflates to gigabytes is cut off after the piece that crosses
    the cap (one wire read, so at most one read's worth of inflation is held). The deadline is checked between chunks: it ends a server that sends a trickle, and
    one stalled read ends by the client's own read timeout. `started` is a `time.monotonic()`
    reading; the default is now.
    """
    started = time.monotonic() if started is None else started
    declared = resp.headers.get("content-length", "")
    if declared.isdigit() and int(declared) > max_bytes:
        raise TooLargeError(f"{resp.request.url}: content-length {declared} exceeds {max_bytes}")
    decoded = 0
    for chunk in resp.iter_bytes():  # no re-chunking: each piece is checked as it arrives
        decoded += len(chunk)
        if decoded > max_bytes or resp.num_bytes_downloaded > max_bytes:
            raise TooLargeError(f"{resp.request.url}: body exceeds {max_bytes} bytes")
        if time.monotonic() - started > deadline_s:
            raise DeadlineExceededError(f"{resp.request.url}: not finished in {deadline_s:g}s")
        yield chunk
    if time.monotonic() - started > deadline_s:
        raise DeadlineExceededError(f"{resp.request.url}: not finished in {deadline_s:g}s")


def fetch_bounded(
    client: httpx.Client,
    url: str,
    *,
    max_bytes: int,
    deadline_s: float = DEFAULT_DEADLINE_S,
    method: str = "GET",
    **kwargs: Any,  # noqa: ANN401 - passed to client.stream (params, headers, ...)
) -> httpx.Response:
    """Send a request and read the body under a byte cap and a total deadline.

    Returns an `httpx.Response` with its body read (and decoded), like `client.request`; the
    status is not checked here, but the body of an error answer is capped the same way. Raises
    `TooLargeError` over the cap and `DeadlineExceededError` over the deadline. The deadline
    covers the request, its redirects (each hop's headers are awaited under the client's own
    timeout) and the body.
    """
    started = time.monotonic()
    with client.stream(method, url, **kwargs) as resp:
        body = b"".join(
            iter_bounded(resp, max_bytes=max_bytes, deadline_s=deadline_s, started=started)
        )
        headers = httpx.Headers(resp.headers)
        for name in ("content-encoding", "content-length", "transfer-encoding"):
            headers.pop(name, None)  # the body is already decoded
        out = httpx.Response(
            resp.status_code,
            headers=headers,
            content=body,
            request=resp.request,
            extensions=resp.extensions,
        )
        out.history = list(resp.history)
        return out
