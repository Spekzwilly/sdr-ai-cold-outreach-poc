## Context

This is a greenfield PoC — no existing codebase. The goal is to demonstrate AI agent pipeline design and rapid prototyping ability for an Appier PM-AI Agent role interview. The application automates the SDR cold outreach workflow: leads in, personalized content out, with a human review step before delivery.

The audience is a technical interviewer evaluating product and system thinking, not production engineering. Correctness of the agentic pattern and clarity of the demo experience matter more than scalability or hardening.

## Goals / Non-Goals

**Goals:**

- End-to-end agentic pipeline: web research → material matching → content drafting, per lead
- Streamlit review UI that feels like a real product (not a script)
- Clear reasoning surfaced to the user for every AI decision
- Configurable writing style that visibly changes output
- LinkedIn and email delivery handoff

**Non-Goals:**

- Production auth, multi-tenancy, or persistent storage
- Embedding-based or vector search retrieval (context window is sufficient for PoC)
- LinkedIn programmatic API sending (API access is restricted to approved partners)
- CRM integration (Salesforce, HubSpot)
- Handling marketing libraries larger than ~30 documents

## Decisions

### Use Streamlit for the UI

Streamlit is the right tool for this PoC over Gradio or a React frontend.

**Alternatives considered:**
- **Gradio**: Better for model demos, weaker for multi-step review workflows with row-level state
- **React + FastAPI**: Most polished but would double build time with no interview-relevant payoff

Streamlit's `st.tabs`, `st.columns`, `st.dataframe`, and `st.session_state` cover all required UI patterns natively. A full review workflow in ~300 lines of Python is achievable.

### LLM-in-context matching over embeddings

All marketing materials fit directly in Claude's 200k-token context window for a PoC-scale library (≤30 docs). No embeddings, vector DB, or retrieval step needed.

**Why LLM-in-context wins here:**
- Embeddings measure surface-level semantic similarity; Claude reasons about narrative fit ("this case study mirrors the lead's Series B compliance challenge")
- The reasoning Claude produces is exactly what the review UI surfaces — embeddings produce no such explanation
- Eliminates a dependency (OpenAI embeddings, Pinecone, etc.) and a processing step

**When to add embeddings:** If the library grows past ~30 docs, add a pre-filter step (embeddings → top 5 candidates → Claude picks one). The pipeline architecture supports this without redesign.

### Tavily for web search

Tavily is purpose-built for LLM agent tool use: structured results, clean summaries, simple Python client. The alternative (SerpAPI, Bing Search API) returns raw HTML that requires additional parsing.

### Parallel async processing per lead

Each lead runs its own isolated Claude API call (research → summarize → match → draft). Calls run concurrently via `asyncio` + `asyncio.gather`.

**Why not one batch prompt for all leads:** Per-lead isolation makes error handling clean (one failed lead doesn't block others), allows streaming progress updates in the UI, and maps naturally to the agent mental model.

A semaphore caps concurrency at 5 simultaneous calls to stay within Claude API rate limits.

### Side drawer over inline row expansion

The review UI uses a two-column `st.columns([1, 2])` layout: lead summary table on the left, detail drawer on the right.

**Why:** Inline row expansion (e.g., `st.expander`) distorts table layout when drafts vary in length and doesn't allow the user to see the full list while reading a draft. The drawer keeps both panes visible simultaneously.

### Style parameters injected into system prompt

Tone, length, and hook style are UI toggles whose values are formatted into the Claude system prompt at generation time. No fine-tuning or separate model required.

## Implementation Contract

**Inputs:**
- XML file with leads: schema is `<leads><lead><name>`, `<company>`, `<industry>`, `<channel>` (`email`|`linkedin`), `<contact>` (email address or LinkedIn URL)</lead></leads>`
- Marketing materials: uploaded as a collection of plain-text or PDF files; each file is treated as one material with its filename as the display identifier

**AI pipeline output per lead (structured JSON from Claude):**
```json
{
  "lead_id": "<string>",
  "matched_material": "<filename>",
  "reasoning": "<string, 2-4 sentences>",
  "draft": "<string, channel-appropriate message>"
}
```

**UI state contract:**
- `st.session_state.leads`: list of parsed lead dicts
- `st.session_state.results`: dict keyed by lead_id → pipeline output
- `st.session_state.approved`: set of approved lead_ids
- `st.session_state.selected_lead`: currently selected lead_id for drawer

**Acceptance criteria:**
- Upload XML + materials → click Generate → all leads processed in parallel → table populated
- Clicking a table row opens the drawer with reasoning and editable draft
- Approving a lead visually marks it in the table (e.g., green row or checkmark)
- Style toggles (changed before generation) produce visibly different draft lengths and tones
- LinkedIn tab shows "Copy" and "Open LinkedIn" buttons; Email tab shows "Send via SendGrid" button (when API key configured)

**Scope boundaries:**
- In scope: local session only, no persistence between page reloads
- Out of scope: user accounts, saved drafts, audit logs, batch export of approved content

## Risks / Trade-offs

- **Tavily API cost for large batches** → Mitigation: cap leads per run to 20 in the PoC UI with a warning; display estimated API call count before generating
- **Claude API rate limits under parallel load** → Mitigation: asyncio semaphore limiting concurrency to 5; add exponential backoff on 429 errors
- **Marketing materials as PDF** → Mitigation: use `pdfplumber` for text extraction; fall back to filename-only if extraction fails, with a visible warning in the UI
- **LinkedIn URL absent from lead data** → Mitigation: "Open LinkedIn" button is disabled with tooltip if `contact` field is not a LinkedIn URL
