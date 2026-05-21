## Why

The current PoC requires users to supply three API keys and upload two file types before anything renders — too much friction for a demo aimed at SDRs evaluating the concept. This refactor strips the demo down to its essential value: paste one key, upload a lead list, watch the AI match and draft.

## What Changes

- **Simulated leads upload**: the file uploader widget stays for demo narrative, but clicking it auto-loads the bundled `sample_leads.xml` — no real file required
- **BREAKING — Materials upload removed**: the multi-file uploader and `extract_material_text` pipeline are replaced by a repo-hosted `materials.json` catalog
- **New materials catalog**: `materials.json` holds 5 Appier case studies, each with `subject`, `link`, `summary` (matching brief), and `content` (pitch narrative) fields — editable without code changes
- **BREAKING — Tavily removed**: `_research_company` + `_summarize_research` and the Tavily API key input are removed; company research uses Claude's native `web_search_20250305` tool instead
- **Two-phase pipeline**: generation splits into a fast match phase (summary-only → table populated immediately) and an async draft phase (full content → status updates per lead: `Matching…` → `Drafting…` → `Ready`)
- **Sidebar simplified**: "Tavily API Key" field removed; only Anthropic and SendGrid keys remain

## Capabilities

### New Capabilities

- `materials-catalog`: repo-hosted JSON catalog of marketing materials with subject, link, summary, and content fields; consumed by the AI pipeline for matching and drafting

### Modified Capabilities

- `lead-ingestion`: materials upload requirement removed; leads upload becomes a simulated widget that loads bundled sample data
- `ai-pipeline`: Tavily dependency replaced with Claude native web search; pipeline splits into match phase and async draft phase
- `review-ui`: Status column extended to surface two-phase progress (`Matching…`, `Drafting…`, `Ready`, `Error`)

## Impact

- Affected code: `app.py`, `pipeline.py`, `ingestion.py`
- New files: `materials.json`
- Removed dependency: `tavily-python` (remove from `requirements.txt`)
- Affected specs: `lead-ingestion`, `ai-pipeline`, `review-ui`
