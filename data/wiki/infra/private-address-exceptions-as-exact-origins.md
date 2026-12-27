---
title: Private Address Exceptions as Exact Origins
tags: [infra, pattern]
summary: Allow a private-network fetch only for an exact scheme-host-port origin supplied per run, rejecting paths, queries, credentials and wildcards, while still pinning the resolved address, so a redirect off that origin to an internal address is still refused.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Private Address Exceptions as Exact Origins

`atomicstrata/llm-wiki-compiler` (`58aa247c8837`) `src/ingest/web-fetch.ts`: `privateOrigin()` accepts only a full origin such as `https://host:port/`; `destinations()` uses the exception only when the URL's origin is in the set and still pins the resolved address. The flag is per run (`--allow-private-origin`; documented in `docs/cli/ingest.mdx`, self-reported).

Contrast: a boolean "allow private addresses" for the whole client means that enabling it for one internal feed lets a redirect from that feed reach any internal address. Test shape: an allowed origin works; a redirect from it to a link-local metadata address is refused; a path or wildcard in the setting is a config error.

Also noted: hand-written IPv6 classifiers are unnecessary where the standard library already blocks mapped, NAT64, 6to4 and Teredo ranges (checked on Python 3.12.14 in the audit).

## See Also
- [[Bounded Web Fetch Deadline and Decoded Size Cap]] — related
- [[Agent Credential Ceiling]] — related
