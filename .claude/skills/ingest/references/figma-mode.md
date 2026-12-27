# Figma Mode (`figma:<url>`)

For a user-provided Figma URL:

- **FigJam board** (URL path `/board/`): extract `fileKey` from URL, then call `mcp__claude_ai_Figma__get_figjam(fileKey=..., nodeId="0:1")` for the root board
- **Design file** (URL path `/design/`): call `mcp__claude_ai_Figma__get_metadata(fileKey=...)` to list pages, then `mcp__claude_ai_Figma__get_design_context(fileKey=..., nodeId=<page-id>)` for relevant pages

Save extracted content to `data/raw/figma/YYYY-MM-DD-<file-slug>.md`, then compile that file into wiki.

> Figma files are **not auto-discovered** in full pipeline mode — they must be passed explicitly as `figma:<url>`. This is intentional: design files need targeted extraction, not bulk scraping.
