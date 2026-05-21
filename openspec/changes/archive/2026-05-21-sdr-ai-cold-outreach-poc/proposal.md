## Why

SDRs spend significant manual effort finding relevant marketing materials and crafting personalized outreach for each lead — a repetitive, time-consuming process prone to generic messaging. This PoC automates that workflow with an AI agent pipeline to demonstrate production-ready prototyping capability for the Appier PM-AI Agent role.

## What Changes

- New Streamlit web application for SDR cold outreach content generation and review
- AI agent pipeline per lead: web research (Tavily) → company context summarization → material matching → personalized content drafting (Claude)
- Channel-separated review UI (Email / LinkedIn tabs) with summary table and side drawer for per-lead inspection and editing
- Style customization controls (tone, length, hook style) that feed into Claude's system prompt
- LinkedIn delivery: copy-to-clipboard + open profile link
- Email delivery via SendGrid (nice-to-have, toggleable)

## Non-Goals (optional)

- LinkedIn API programmatic sending — LinkedIn restricts API access to approved partners; the PoC handles LinkedIn via copy + open instead
- Vector database or embedding-based retrieval — Claude's 200k context window accommodates the full marketing materials library for a PoC-scale collection (up to ~30 docs)
- CRM integration (Salesforce, HubSpot) — out of scope for PoC
- Multi-user auth or persistent storage — single-session, stateless PoC

## Capabilities

### New Capabilities

- `lead-ingestion`: Parse XML leads file into structured lead profiles (name, company, industry category, channel preference, contact info)
- `ai-pipeline`: Per-lead agentic workflow — Tavily web search for company research, Claude summarization, Claude material matching with reasoning, Claude content drafting with style parameters
- `review-ui`: Streamlit interface with channel tabs, summary table (lead name, category, material link, draft preview), and side drawer showing matching reasoning + editable draft with approve/discard actions
- `outreach-delivery`: LinkedIn copy-to-clipboard + open profile URL; email send via SendGrid (nice-to-have)

### Modified Capabilities

(none)

## Impact

- Affected specs: all four new capabilities above (new specs required)
- Affected code: new project — no existing codebase
- Dependencies: `streamlit`, `anthropic`, `tavily-python`, `sendgrid`, `pydantic`
- Environment variables required: `ANTHROPIC_API_KEY`, `TAVILY_API_KEY`, `SENDGRID_API_KEY` (optional)
