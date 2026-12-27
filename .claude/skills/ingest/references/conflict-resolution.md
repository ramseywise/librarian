# Conflict Resolution Mode (`resolve`)

When invoked as `/ingest resolve`:

1. Read `data/wiki/_conflicts.md` in full.
2. List all **Unresolved** conflicts (Status: Unresolved).
3. For each conflict in turn:
   a. Display both claims with their source citations.
   b. Read the affected wiki page and both raw source files.
   c. Ask: *Which claim is correct, or should both be preserved with context?*
   d. On human answer:
      - Update the affected wiki page with the resolution (correct claim + context from both sources if needed).
      - Mark the conflict entry resolved in `_conflicts.md` with today's date and a one-sentence explanation.
      - Remove the `conflict` tag from the page frontmatter.
   e. Continue to the next conflict.
4. Run `/lint` to confirm all conflicts are resolved.
