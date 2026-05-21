# SDR AI Cold Outreach PoC

A Streamlit-based proof-of-concept that uses Claude AI to automatically generate personalized cold outreach messages for sales development representatives (SDRs). Given a list of leads, the system researches each company, matches the best marketing case study, and drafts a channel-appropriate message — ready for review and one-click delivery.

---

## What It Does

1. **Load leads** — Click "Load Sample Leads" to populate a list of prospects (name, company, industry, channel, contact)
2. **Configure style** — Choose tone (Professional / Friendly / Direct), length (Short / Medium / Long), and hook style (Question / Observation / Compliment)
3. **Generate** — Click Generate; for each lead the system:
   - Researches the company using Claude's native web search
   - Matches the best-fit Appier case study from the materials catalog
   - Drafts a personalized, channel-appropriate outreach message
4. **Review** — Browse results in a tabbed table (Email / LinkedIn); click any row to open the detail drawer
5. **Edit & Approve** — Edit drafts inline, approve the ones you're happy with, discard to reset
6. **Send** — Copy LinkedIn messages to clipboard or open the prospect's profile directly

---

## Architecture

```
app.py          Streamlit UI — sidebar, results table, review drawer
pipeline.py     Async AI pipeline — web research, material matching, drafting
ingestion.py    Data loading — sample leads XML, materials catalog JSON
materials.json  Appier case study catalog (editable, no code changes needed)
sample_leads.xml  Demo lead list
```

### Two-Phase AI Pipeline

Each lead goes through two sequential Claude API calls:

```
Phase 1 — Match (fast, ~1s)
  Claude receives: lead profile + all material summaries
  Returns: matched_material + reasoning
  → Table row populates immediately with "Drafting…" status

Phase 2 — Draft (~3–5s)
  Claude receives: lead profile + company research + matched material content
  Returns: channel-appropriate draft message
  → Table row updates to "Ready"
```

All leads are processed concurrently (up to 5 simultaneous calls via `asyncio.Semaphore`).

### Materials Catalog

Marketing materials are stored in `materials.json` — a plain JSON array that any team member can edit without touching code. Each entry has:

```json
{
  "subject": "Display name and match identifier",
  "link":    "Source URL (shown in drawer, included as CTA in email drafts)",
  "summary": "Matching brief — 'Best for: [persona] with [pain]. [Product] delivered [metric].'",
  "content": "200–300 word pitch narrative passed to Claude during drafting"
}
```

The catalog currently includes 5 Appier case studies:

| # | Subject | Industry | Key Result |
|---|---------|----------|------------|
| 1 | INNISFREE — Omnichannel CDP & Personalization | Beauty/Cosmetics | +23% conversion, 1.33M NTD incremental revenue |
| 2 | 世邦旅遊 — Browse Abandonment Recovery | Travel/Tourism | 14% of monthly revenue from abandoned sessions |
| 3 | DK Shoes — AI-Powered Merchandising | Retail/Footwear | +28% AOV, 14× faster selection analysis |
| 4 | LANEIGE — Precision Audience Intelligence | Beauty/Cosmetics | 24× faster decisions, 3.3× ROI |
| 5 | airbubu — Conversion Optimization | Beauty/E-commerce | 19.9% of total site revenue attributed |

---

## Quick Start

### Prerequisites

- Python 3.11+
- An [Anthropic API key](https://console.anthropic.com)

### Setup

```bash
git clone <repo-url>
cd sdr-ai-cold-outreach-poc

python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Run

```bash
source .venv/bin/activate      # Windows: .venv\Scripts\activate
streamlit run app.py
```

> **Note:** Always activate the venv first. The project deps (including Streamlit) are installed in `.venv/`, not in the system Python. Running `streamlit` without activating will fail with "command not found" or "module not found".

Open [http://localhost:8501](http://localhost:8501) in your browser.

### Live demo (Streamlit Community Cloud)

**https://sdr-ai-cold-outreach-poc.streamlit.app**

Paste your Anthropic API key in the sidebar to run generation. To deploy or redeploy from GitHub: [Create app on Streamlit Cloud](https://share.streamlit.io/deploy?repository=Spekzwilly/sdr-ai-cold-outreach-poc&branch=main&mainModule=app.py) — set **Main file path** to `app.py`, branch `main`.

### Optional: Pre-fill API key via `.env`

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

---

## Usage Walkthrough

1. **Paste your Anthropic API key** in the "0 · API Keys" sidebar section
2. **Click "Load Sample Leads"** — loads 4 valid leads from `sample_leads.xml` (1 is intentionally invalid to demo validation)
3. **Choose writing style** — tone, length, hook
4. **Click "Generate Outreach"** — watch the progress indicator as leads are processed
5. **Review the table** — leads progress through `Matching… → Drafting… → Ready`
6. **Click a row** to open the detail drawer:
   - See which case study was matched and why
   - Edit the draft inline
   - Click **Approve** to mark it ready, or **Discard** to reset to the AI original
7. **Deliver**:
   - LinkedIn leads: **Copy Message** → paste into LinkedIn, or **Open LinkedIn →** to go directly to the profile
   - Email leads: draft is ready to copy/send

---

## Customizing Materials

Edit `materials.json` to add, remove, or update case studies. The file is a plain JSON array — no code changes needed. After saving, restart the app (or refresh the browser) to pick up changes.

Each entry requires all four fields: `subject`, `link`, `summary`, `content`. A missing or malformed file shows a clear error at startup.

---

## Project Structure

```
.
├── app.py               # Streamlit app — UI and session state
├── pipeline.py          # Async AI pipeline (research → match → draft)
├── ingestion.py         # Data loading utilities
├── materials.json       # Marketing materials catalog (editable)
├── sample_leads.xml     # Demo leads for the PoC
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
└── openspec/            # Spectra SDD artifacts (specs, design, change history)
```

---

## Tech Stack

| Component | Library |
|-----------|---------|
| UI | [Streamlit](https://streamlit.io) ≥ 1.35 |
| AI | [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python) — `claude-sonnet-4-6` |
| Web research | Claude native `web_search_20250305` tool |
| Async processing | Python `asyncio` with `asyncio.gather` |
| Data | `pandas`, `xml.etree.ElementTree` |

---

## Roadmap / Future Ideas

- [ ] Real CRM export upload (replace simulated leads)
- [ ] Google Drive / Notion integration for materials catalog
- [ ] Email delivery via SendGrid
- [ ] Approval export (CSV of approved drafts)
- [ ] Multi-language support
