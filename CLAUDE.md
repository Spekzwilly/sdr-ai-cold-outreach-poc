# Project Overview

## Purpose

SDR AI Cold Outreach PoC — a Streamlit app that automates personalized cold outreach for sales development representatives (SDRs). Given a list of leads, it researches each company via Claude's native web search, matches the best-fit Appier case study from a local catalog, and drafts a channel-appropriate email or LinkedIn message. The SDR reviews, edits, approves, and sends from one UI.

This is a **demo/PoC** for Appier's internal SDR team. UX is intentionally simplified for demos — leads are pre-loaded, materials are hardcoded, one API key required.

## File Structure

```
app.py            Streamlit UI — sidebar, results table, review drawer, delivery actions
pipeline.py       Async AI pipeline — web research, material matching, message drafting
ingestion.py      Data loading — load_sample_leads() and load_materials()
materials.json    Appier case study catalog (5 entries, editable without code changes)
sample_leads.xml  Demo lead list (4 valid leads + 1 intentionally invalid for demo)
requirements.txt  Python deps — streamlit, anthropic, pandas, pdfplumber, sendgrid
.env.example      Template for ANTHROPIC_API_KEY and optional SENDGRID_API_KEY
```

Specs and change history live in `openspec/`.

## Architecture

### Two-phase async pipeline (pipeline.py)

Each lead goes through two sequential Claude API calls, both inside `asyncio.gather` with `Semaphore(5)`:

1. **Match phase** — sends lead profile + all material `summary` fields → returns `matched_material` + `reasoning`. Fires `on_result` with `status: "drafting"` so the table row populates immediately.
2. **Draft phase** — sends lead profile + company research + matched material `content` field → returns the draft. Fires `on_result` with `status: "pending"` (shown as "Ready" in the UI).

`run_pipeline(leads, materials, style, anthropic_key, on_result)` — note: **no `tavily_key`**, Tavily was removed.

### Materials catalog (materials.json)

Each entry: `subject` (match identifier), `link` (CTA URL), `summary` (matching brief for phase 1), `content` (pitch narrative for phase 2). The `summary` is written as *"Best for: [persona] struggling with [pain]. [Product] delivered [metric]."* — this format is intentional and improves match quality.

### Status flow

`Matching…` → `Drafting…` → `Ready` → `✅ Approved` (or `Error` at any phase)

### Company research

Uses Claude's native `web_search_20250305` tool — no Tavily. Falls back to empty string on failure without blocking the lead.

### Session state keys (app.py)

`leads`, `materials`, `results`, `approved` (set), `selected_lead`, `drafts`, `ingestion_warnings`, `anthropic_key`

## Running Locally

Dependencies are installed in `.venv/` (hidden virtualenv — not on PATH by default). Always use the venv binaries directly:

```bash
# Launch the app
.venv/bin/streamlit run app.py

# Or activate first
source .venv/bin/activate
streamlit run app.py
```

Do **not** use the system `python3` or `pip3` — they point to Homebrew Python 3.14 which does not have the project deps.

## No-Gos

- **Do not re-add Tavily** — removed intentionally; Claude native web search replaces it
- **Do not re-add the materials file uploader** — materials come from `materials.json` only
- **Do not re-add the SendGrid sidebar input** — SendGrid key reads from `SENDGRID_API_KEY` env var silently; the UI feature is parked for a future change
- **Do not change `st.file_uploader` back for leads** — the "Load Sample Leads" button is intentional for demo UX; it must not open the device file picker
- **Do not add `asyncio` intermediate reruns** — `asyncio.run()` blocks the main thread; calling `st.rerun()` inside the callback will break; the two `on_result` calls per lead are the progress signal
- **Do not put `content` in the match phase prompt** — only `subject` + `summary` go to phase 1; `content` is phase 2 only (keeps phase 1 fast and focused)

---

<!-- SPECTRA:START v1.0.2 -->

# Spectra Instructions

This project uses Spectra for Spec-Driven Development(SDD). Specs live in `openspec/specs/`, change proposals in `openspec/changes/`.

## Use `/spectra-*` skills when:

- A discussion needs structure before coding → `/spectra-discuss`
- User wants to plan, propose, or design a change → `/spectra-propose`
- Tasks are ready to implement → `/spectra-apply`
- There's an in-progress change to continue → `/spectra-ingest`
- User asks about specs or how something works → `/spectra-ask`
- Implementation is done → `/spectra-archive`
- Commit only files related to a specific change → `/spectra-commit`

## Workflow

discuss? → propose → apply ⇄ ingest → archive

- `discuss` is optional — skip if requirements are clear
- Requirements change mid-work? Plan mode → `ingest` → resume `apply`

## Parked Changes

Changes can be parked（暫存）— temporarily moved out of `openspec/changes/`. Parked changes won't appear in `spectra list` but can be found with `spectra list --parked`. To restore: `spectra unpark <name>`. The `/spectra-apply` and `/spectra-ingest` skills handle parked changes automatically.

<!-- SPECTRA:END -->
