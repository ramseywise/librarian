# Full pipeline pulls (Notion and Google Drive)

Phases 1a and 1b of the full pipeline in SKILL.md.

## Phase 1a — Pull Notion

Use the `mcp__claude_ai_Notion__notion-search`, `mcp__claude_ai_Notion__notion-fetch`, and `mcp__claude_ai_Notion__notion-query-meeting-notes` tools.

**Step 1 — Search for recent content** (run the searches in parallel). Read the search terms, one query per line, from `.claude/skills/ingest/queries.local.txt` (gitignored, personal). If it does not exist, copy `queries.example.txt` to it and tell the user to edit it before continuing. For each line:
- `notion-search(query="<line>", filters={created_date_range: {start_date: 90 days ago}}, page_size=10, max_highlight_length=0)`

**Step 2 — Fetch recent meeting notes**:
- `notion-query-meeting-notes` with a `created_time` filter for the last 30 days
- For each result, call `notion-fetch(id=<id>, include_transcript=false)` to get full content

**Step 3 — Fetch full content** for each search result:
- Call `notion-fetch(id=<page-id>)` for each unique result
- Deduplicate by page ID across all search results before fetching

**Step 4 — Save to data/raw/notion/**:
- Derive filename from page title: `data/raw/notion/YYYY-MM-DD-<title-slugified>.md` using the page's `last_edited_time` date
- If a file with that name already exists and content is identical → skip
- Otherwise write the fetched markdown content to the file

---

## Phase 1b — Pull Google Drive

Use the `mcp__claude_ai_Google_Drive__*` tools.

1. Call `mcp__claude_ai_Google_Drive__list_recent_files(pageSize=25, orderBy="lastModified")`
2. For each file where `mimeType` contains `google-apps.document` or `google-apps.presentation`:
   - Call `mcp__claude_ai_Google_Drive__read_file_content(fileId=<id>)`
   - Save to `data/raw/gdrive/YYYY-MM-DD-<title-slugified>.md` using the file's modifiedTime date
   - If file exists with identical content → skip
3. Report: N files written, N skipped
