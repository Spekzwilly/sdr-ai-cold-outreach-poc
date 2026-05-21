## Context

The PoC is a Streamlit app (`app.py`, `pipeline.py`, `ingestion.py`) that generates personalized cold outreach for SDRs. The current implementation requires Tavily for company research and a multi-file materials upload before generation can begin. For a demo context this setup is unnecessarily complex: it demands two extra API keys and two file uploads from a non-technical audience.

This design removes those friction points while preserving — and improving — the core AI-driven matching and drafting workflow.

## Goals / Non-Goals

**Goals:**

- Reduce onboarding to one required input: Anthropic API key
- Replace runtime materials upload with a static, repo-hosted catalog editable by non-engineers
- Replace Tavily with Claude's native `web_search_20250305` tool for company research
- Split generation into a fast match phase and a visible async draft phase so the table populates immediately

**Non-Goals:**

- Real Google Drive / NAS integration (future work; the catalog JSON is the stand-in)
- Persistent storage of generated drafts across sessions
- Multi-user or authentication support

## Decisions

### Use Claude native web search instead of Tavily

Claude's Messages API supports a server-side `web_search_20250305` tool declared in the `tools` array. When included, Claude autonomously searches the web as part of its reasoning and returns results inline — no separate client, no separate key.

The current two-step approach (`_research_company` calls Tavily, `_summarize_research` calls Claude) collapses into a single `_research_company` call that passes the `web_search_20250305` tool to Claude with a prompt asking it to summarize recent company news. Output format and token budget remain the same (≤400 tokens).

**Alternative rejected**: keep Tavily with an optional key. Rejected because it adds a second billing relationship and SDK dependency for functionality Claude already provides natively.

### Repo-hosted `materials.json` catalog

Marketing materials are stored as a JSON array at `materials.json` in the project root. Each entry has four fields:

```json
{
  "subject": "string — title used in UI and as matched_material value",
  "link":    "string — source URL shown in the drawer as a CTA",
  "summary": "string — matching brief: 'Best for: [persona] struggling with [pain]. [Product] delivered [metric].'",
  "content": "string — 200-300 word pitch narrative passed to Claude during drafting"
}
```

`summary` is the sole input to the match phase. `content` is passed to Claude during the draft phase. `link` is surfaced in the drawer UI and may be included as a CTA in email drafts.

**Alternative rejected**: fetch page content at draft time via `web_search`. Rejected because it adds per-lead latency and a network dependency for content we control.

### Simulated leads upload

The Streamlit file uploader widget is retained for demo narrative (SDRs should see "this is where you'd paste your CRM export") but its `on_change` handler auto-loads `sample_leads.xml` from the repo regardless of what file the user actually selects. The file contents are discarded; the bundled file is parsed. The success banner still shows the real lead count.

### Two-phase pipeline

Generation splits into two sequential async phases per lead:

**Phase 1 — Match** (fast, ~1s per lead):  
Claude receives the lead profile + all material `summary` fields. Returns `matched_material` (subject string) and `reasoning`. The table row is written immediately with status `Matching… ✓` and a draft preview of `—`.

**Phase 2 — Draft** (slower, ~3-5s per lead):  
Claude receives the lead profile + company research + the matched material's full `content`. Returns the channel-appropriate draft. The table row updates to `Ready`.

Both phases share the same `asyncio.Semaphore(5)` concurrency cap. A failure in either phase sets the row to `Error` without blocking other leads.

Status progression: `Matching…` → `Drafting…` → `Ready` (or `Error`).

## Implementation Contract

### `materials.json` shape

An array of objects at the project root. Each object MUST have `subject` (string), `link` (string), `summary` (string), `content` (string). Loaded once at app startup via `json.load`. If the file is missing or malformed, the app SHALL show an error on startup and block generation.

### `pipeline.py` interface changes

- `_research_company(company, client)` — signature drops `tavily_key`; uses `web_search_20250305` tool in a `client.messages.create` call; returns a summary string (empty string on failure)
- `_match_material(lead, research, materials, client)` — new function; takes lead dict + research string + materials list; returns `{matched_material, reasoning}`
- `_draft_message(lead, research, matched_material, style, client)` — new function; takes lead + research + single matched material dict + style; returns draft string
- `run_pipeline(leads, materials, style, anthropic_key, on_result)` — drops `tavily_key` parameter; calls `on_result` twice per lead: once after match (with `status: "drafting"`) and once after draft (with `status: "pending"`)

### `ingestion.py` interface changes

- `extract_material_text` removed
- `load_sample_leads()` added — reads `sample_leads.xml` from the project root, calls existing `parse_leads_xml`, returns `(leads, warnings)`

### `app.py` sidebar changes

- "2 · Materials" section removed entirely
- "0 · API Keys" section: Tavily key input removed
- Leads uploader `on_change` calls `load_sample_leads()` regardless of uploaded file
- `_run_generation` signature drops `tavily_key`

### Status column values

The table `Status` column uses these values: `Matching…`, `Drafting…`, `Ready` (replaces `Pending`), `✅ Approved`, `Error`. Approve action changes `Ready` → `✅ Approved`.

### Acceptance criteria

- App starts with only `ANTHROPIC_API_KEY` set; no error, generation enabled after leads loaded
- Clicking leads uploader (with any file or no file) shows "N leads loaded" banner
- Table populates with Matched Material and Reasoning immediately after match phase
- Draft text area fills in per-lead as draft phase completes
- No Tavily key field visible in the sidebar
- `materials.json` missing → clear startup error message

## Risks / Trade-offs

- **[Risk] Claude native web search availability**: `web_search_20250305` is a dated tool name and may change. → Mitigation: wrap the call in a try/except; fall back to empty research string (same behavior as current Tavily-absent path).
- **[Risk] Match phase adds a round-trip**: splitting match and draft doubles API calls per lead. → Acceptable: match calls are small and fast; the UX benefit of immediate table population outweighs the marginal cost.
- **[Risk] `sample_leads.xml` hardcoded**: demo always shows the same leads. → Acceptable for PoC; real upload can be re-enabled later by reverting the `on_change` handler.
