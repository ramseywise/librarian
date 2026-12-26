---
title: Documentation Listings Tested Against Real Code
tags: [programming, pattern]
summary: "Each code listing in a book or lesson carries a filename and a test asserts its text appears in that file on the chapter's branch, with variants for diffs, trees and elided sections; fences marked runnable can be rerun and compared with printed output."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Documentation Listings Tested Against Real Code

`cosmicpython/book` `tests.py:105-133` at `d4522c44ed89`: each listing in the built book carries a filename, and the test asserts its text appears in that file on the chapter's branch, with variants for diffs, directory trees and elided sections. `tests.py:52-59` asserts each chapter's branch builds on the previous one. The code listings are checked against a code repo by the book's own tests; the architectural advice is the authors' judgement. Licence CC BY-NC-ND: paraphrase only.

Limits in the audit: the code repo is a submodule the mirror does not check out, so no listing was compared; and the CI is dead (`.travis.yml:1-4`, badges at `Readme.md:18-36`), so the tests are likely unexercised. Nothing pinned: `requirements.txt` has no versions. A transferable variant is opt-in per fence: run fences marked runnable and compare stdout with the output block that follows, because many fences are fragments that cannot run alone.

Same repo notes the trade-off section at the end of every pattern chapter, for example `chapter_02_repository.asciidoc:921-959`, naming what the pattern costs and when to leave it out.

## See Also
- [[Tautological Tests and Oracle Independence]] — related
- [[SDK Learning Tests]] — related
