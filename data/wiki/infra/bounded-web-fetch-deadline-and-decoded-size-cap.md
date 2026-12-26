---
title: Bounded Web Fetch Deadline and Decoded Size Cap
tags: [infra, pattern]
summary: Fetch untrusted URLs under one wall-clock deadline raced against DNS and socket, with byte caps applied both on the wire and after decompression so a gzip or brotli bomb stops at the cap; per-read timeouts alone let a slow-drip server hold a job open.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Bounded Web Fetch Deadline and Decoded Size Cap

## Mechanism

`atomicstrata/llm-wiki-compiler` (`58aa247c8837`) `src/ingest/web-fetch.ts`: `TIMEOUT_MS = 30_000` as one deadline raced against DNS and socket (`fetchWebDocument`); `MAX_BYTES = 32 MiB` applied by `bounded()` both before the decoder and after it; `MAX_REDIRECTS = 5`; destination re-checked and pinned at every hop; only HTTP(S) without credentials.

Why both caps: an HTTP-client timeout is usually per connect or read, not total, so a server dripping a byte every 20 s keeps the call alive, and a compressed body can expand far past what was counted on the wire. In Python with httpx, stream and count raw (`iter_raw`) and decoded (`iter_bytes`) bytes and enforce a total deadline.

## See Also
- [[Private Address Exceptions as Exact Origins]] — related
- [[Agent Security Risk Taxonomy]] — related
