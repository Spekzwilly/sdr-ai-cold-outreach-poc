# ai-pipeline Specification

## Purpose

TBD - created by archiving change 'sdr-ai-cold-outreach-poc'. Update Purpose after archive.

## Requirements

### Requirement: Style parameter configuration

The system SHALL provide UI controls for the user to configure writing style parameters before generation: tone (`Professional`, `Friendly`, `Direct`), length (`Short` ~3 sentences, `Medium` ~5 sentences, `Long` ~8 sentences), and hook style (`Question`, `Observation`, `Compliment`). These parameters SHALL be injected into Claude's system prompt at generation time.

#### Scenario: Style parameters applied to draft

- **WHEN** the user selects `Friendly` tone, `Short` length, and `Question` hook, then clicks Generate
- **THEN** the drafted messages SHALL open with a question, be approximately 3 sentences long, and use a conversational tone

#### Scenario: Default style parameters

- **WHEN** the user does not change any style controls
- **THEN** the system SHALL default to `Professional` tone, `Medium` length, and `Observation` hook


<!-- @trace
source: sdr-ai-cold-outreach-poc
updated: 2026-05-21
code:
  - .github/prompts/spectra-propose.prompt.md
  - .opencode/commands/spectra-propose.md
  - .github/prompts/spectra-archive.prompt.md
  - .opencode/commands/spectra-audit.md
  - .opencode/skills/spectra-ingest/SKILL.md
  - __pycache__/app.cpython-314.pyc
  - .github/prompts/spectra-commit.prompt.md
  - __pycache__/ingestion.cpython-314.pyc
  - .github/skills/spectra-propose/SKILL.md
  - .github/skills/spectra-drift/SKILL.md
  - ingestion.py
  - .opencode/skills/spectra-commit/SKILL.md
  - .opencode/skills/spectra-archive/SKILL.md
  - .github/skills/spectra-ask/SKILL.md
  - .cursorrules
  - CLAUDE.md
  - app.py
  - .opencode/commands/spectra-discuss.md
  - .github/skills/spectra-apply/SKILL.md
  - .github/skills/spectra-commit/SKILL.md
  - .opencode/skills/spectra-ask/SKILL.md
  - GEMINI.md
  - __pycache__/pipeline.cpython-314.pyc
  - .env.example
  - .github/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-discuss.prompt.md
  - sample_leads.xml
  - .opencode/commands/spectra-archive.md
  - .opencode/skills/spectra-debug/SKILL.md
  - pipeline.py
  - .opencode/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-audit.prompt.md
  - .opencode/commands/spectra-debug.md
  - .opencode/commands/spectra-ask.md
  - .opencode/commands/spectra-apply.md
  - .github/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-drift.prompt.md
  - .github/prompts/spectra-apply.prompt.md
  - .github/prompts/spectra-ingest.prompt.md
  - AGENTS.md
  - .github/skills/spectra-audit/SKILL.md
  - .opencode/commands/spectra-ingest.md
  - .opencode/skills/spectra-audit/SKILL.md
  - .opencode/skills/spectra-drift/SKILL.md
  - .github/prompts/spectra-ask.prompt.md
  - .opencode/skills/spectra-apply/SKILL.md
  - .spectra.yaml
  - .opencode/commands/spectra-commit.md
  - .github/skills/spectra-debug/SKILL.md
  - requirements.txt
  - .opencode/skills/spectra-propose/SKILL.md
  - .opencode/commands/spectra-drift.md
  - .github/prompts/spectra-debug.prompt.md
-->

---
### Requirement: Parallel lead processing

The system SHALL process all valid leads concurrently using asyncio. A semaphore SHALL cap concurrency at 5 simultaneous Claude API calls. The system SHALL display a progress indicator in the UI showing how many leads have completed (e.g., "Processing… 3 / 8 complete").

#### Scenario: All leads processed successfully

- **WHEN** the user clicks Generate with valid leads and materials uploaded
- **THEN** the system SHALL initiate parallel API calls for all leads and populate the review table as each lead completes, within a reasonable time (target: ≤30 seconds for 10 leads)

#### Scenario: Single lead failure does not block others

- **WHEN** one lead's API call fails (network error or Claude API error)
- **THEN** the system SHALL mark that lead's row with an error state and SHALL continue processing and displaying results for all other leads


<!-- @trace
source: sdr-ai-cold-outreach-poc
updated: 2026-05-21
code:
  - .github/prompts/spectra-propose.prompt.md
  - .opencode/commands/spectra-propose.md
  - .github/prompts/spectra-archive.prompt.md
  - .opencode/commands/spectra-audit.md
  - .opencode/skills/spectra-ingest/SKILL.md
  - __pycache__/app.cpython-314.pyc
  - .github/prompts/spectra-commit.prompt.md
  - __pycache__/ingestion.cpython-314.pyc
  - .github/skills/spectra-propose/SKILL.md
  - .github/skills/spectra-drift/SKILL.md
  - ingestion.py
  - .opencode/skills/spectra-commit/SKILL.md
  - .opencode/skills/spectra-archive/SKILL.md
  - .github/skills/spectra-ask/SKILL.md
  - .cursorrules
  - CLAUDE.md
  - app.py
  - .opencode/commands/spectra-discuss.md
  - .github/skills/spectra-apply/SKILL.md
  - .github/skills/spectra-commit/SKILL.md
  - .opencode/skills/spectra-ask/SKILL.md
  - GEMINI.md
  - __pycache__/pipeline.cpython-314.pyc
  - .env.example
  - .github/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-discuss.prompt.md
  - sample_leads.xml
  - .opencode/commands/spectra-archive.md
  - .opencode/skills/spectra-debug/SKILL.md
  - pipeline.py
  - .opencode/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-audit.prompt.md
  - .opencode/commands/spectra-debug.md
  - .opencode/commands/spectra-ask.md
  - .opencode/commands/spectra-apply.md
  - .github/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-drift.prompt.md
  - .github/prompts/spectra-apply.prompt.md
  - .github/prompts/spectra-ingest.prompt.md
  - AGENTS.md
  - .github/skills/spectra-audit/SKILL.md
  - .opencode/commands/spectra-ingest.md
  - .opencode/skills/spectra-audit/SKILL.md
  - .opencode/skills/spectra-drift/SKILL.md
  - .github/prompts/spectra-ask.prompt.md
  - .opencode/skills/spectra-apply/SKILL.md
  - .spectra.yaml
  - .opencode/commands/spectra-commit.md
  - .github/skills/spectra-debug/SKILL.md
  - requirements.txt
  - .opencode/skills/spectra-propose/SKILL.md
  - .opencode/commands/spectra-drift.md
  - .github/prompts/spectra-debug.prompt.md
-->

---
### Requirement: Company research via web search

The system SHALL perform company research for each lead using Claude's native `web_search_20250305` server-side tool declared in the `tools` array of the `messages.create` call. The system SHALL NOT use the Tavily API. Claude SHALL autonomously search for recent public information about the lead's company and SHALL return a summary not exceeding 400 tokens covering what the company does, recent notable events, and inferred priorities relevant to an SDR.

#### Scenario: Successful company research

- **WHEN** Claude's web search returns results for a company name query
- **THEN** Claude SHALL produce a summary covering: what the company does, any recent notable events, and inferred pain points or priorities relevant to an SDR

#### Scenario: Web search returns no results

- **WHEN** Claude's web search finds no relevant results for a lead's company
- **THEN** the system SHALL proceed with only the lead's XML-provided fields as context and SHALL NOT fail the lead's pipeline

#### Scenario: Web search tool unavailable or fails

- **WHEN** the `web_search_20250305` tool call fails or returns an error
- **THEN** the system SHALL fall back to an empty research string and SHALL continue processing the lead without surfacing the error to the user


<!-- @trace
source: demo-ready-refactor
updated: 2026-05-21
code:
  - .opencode/commands/spectra-audit.md
  - .opencode/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-archive.prompt.md
  - .opencode/commands/spectra-commit.md
  - __pycache__/pipeline.cpython-314.pyc
  - .opencode/skills/spectra-audit/SKILL.md
  - .github/prompts/spectra-audit.prompt.md
  - .opencode/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-apply.prompt.md
  - .github/prompts/spectra-propose.prompt.md
  - .opencode/skills/spectra-debug/SKILL.md
  - .github/skills/spectra-commit/SKILL.md
  - .github/prompts/spectra-debug.prompt.md
  - __pycache__/ingestion.cpython-314.pyc
  - GEMINI.md
  - .opencode/commands/spectra-ask.md
  - .env.example
  - .github/prompts/spectra-discuss.prompt.md
  - .github/skills/spectra-propose/SKILL.md
  - .spectra.yaml
  - AGENTS.md
  - requirements.txt
  - .github/prompts/spectra-ask.prompt.md
  - .github/skills/spectra-audit/SKILL.md
  - pipeline.py
  - .github/prompts/spectra-commit.prompt.md
  - .opencode/skills/spectra-drift/SKILL.md
  - sample_leads.xml
  - .opencode/commands/spectra-propose.md
  - .opencode/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-discuss.md
  - .opencode/skills/spectra-commit/SKILL.md
  - .github/skills/spectra-debug/SKILL.md
  - __pycache__/app.cpython-314.pyc
  - CLAUDE.md
  - materials.json
  - .github/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-drift.md
  - .github/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-ingest.prompt.md
  - .opencode/commands/spectra-debug.md
  - .github/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-propose/SKILL.md
  - .github/skills/spectra-drift/SKILL.md
  - .opencode/skills/spectra-discuss/SKILL.md
  - app.py
  - .github/prompts/spectra-drift.prompt.md
  - .cursorrules
  - .opencode/commands/spectra-archive.md
  - ingestion.py
  - .opencode/commands/spectra-ingest.md
  - .opencode/commands/spectra-apply.md
-->

---
### Requirement: Material matching with reasoning

The system SHALL perform material matching as a distinct first phase, separate from drafting. Claude SHALL receive the lead profile, company research summary, and all materials' `subject` and `summary` fields in a single prompt. Claude SHALL return a structured JSON response identifying the best-fit material and providing 2–4 sentences of reasoning. The system SHALL NOT pass material `content` fields during the match phase.

#### Scenario: Best material selected with reasoning

- **WHEN** Claude evaluates an e-commerce lead against the materials catalog
- **THEN** Claude SHALL select the material whose summary best fits the lead's industry and inferred pain points, and SHALL return reasoning that references the lead's profile and the material's relevance

#### Scenario: Match phase structured output

- **WHEN** Claude completes material matching
- **THEN** the system SHALL parse a structured JSON response with fields: `lead_id`, `matched_material` (subject string), `reasoning` (string). If JSON parsing fails, the lead SHALL be marked as errored.

##### Example: match output shape

| Field | Type | Example value |
|---|---|---|
| `lead_id` | string | `"lead_3"` |
| `matched_material` | string | `"LANEIGE — Precision Audience Intelligence"` |
| `reasoning` | string | `"This beauty brand is struggling with slow segmentation..."` |


<!-- @trace
source: demo-ready-refactor
updated: 2026-05-21
code:
  - .opencode/commands/spectra-audit.md
  - .opencode/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-archive.prompt.md
  - .opencode/commands/spectra-commit.md
  - __pycache__/pipeline.cpython-314.pyc
  - .opencode/skills/spectra-audit/SKILL.md
  - .github/prompts/spectra-audit.prompt.md
  - .opencode/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-apply.prompt.md
  - .github/prompts/spectra-propose.prompt.md
  - .opencode/skills/spectra-debug/SKILL.md
  - .github/skills/spectra-commit/SKILL.md
  - .github/prompts/spectra-debug.prompt.md
  - __pycache__/ingestion.cpython-314.pyc
  - GEMINI.md
  - .opencode/commands/spectra-ask.md
  - .env.example
  - .github/prompts/spectra-discuss.prompt.md
  - .github/skills/spectra-propose/SKILL.md
  - .spectra.yaml
  - AGENTS.md
  - requirements.txt
  - .github/prompts/spectra-ask.prompt.md
  - .github/skills/spectra-audit/SKILL.md
  - pipeline.py
  - .github/prompts/spectra-commit.prompt.md
  - .opencode/skills/spectra-drift/SKILL.md
  - sample_leads.xml
  - .opencode/commands/spectra-propose.md
  - .opencode/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-discuss.md
  - .opencode/skills/spectra-commit/SKILL.md
  - .github/skills/spectra-debug/SKILL.md
  - __pycache__/app.cpython-314.pyc
  - CLAUDE.md
  - materials.json
  - .github/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-drift.md
  - .github/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-ingest.prompt.md
  - .opencode/commands/spectra-debug.md
  - .github/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-propose/SKILL.md
  - .github/skills/spectra-drift/SKILL.md
  - .opencode/skills/spectra-discuss/SKILL.md
  - app.py
  - .github/prompts/spectra-drift.prompt.md
  - .cursorrules
  - .opencode/commands/spectra-archive.md
  - ingestion.py
  - .opencode/commands/spectra-ingest.md
  - .opencode/commands/spectra-apply.md
-->

---
### Requirement: Channel-appropriate content drafting

The system SHALL perform content drafting as a distinct second phase, after matching. Claude SHALL receive the lead profile, company research, and the matched material's full `content` field. Email drafts SHALL include a subject line and body. LinkedIn drafts SHALL be concise (SHALL NOT exceed 300 characters) and SHALL NOT include a formal subject line. The matched material's `link` SHALL be included in email drafts as a call-to-action reference.

#### Scenario: Email draft format

- **WHEN** a lead's channel is `email`
- **THEN** the draft SHALL contain a `Subject:` line followed by a message body, and SHALL reference the material's `link` as a CTA

#### Scenario: LinkedIn draft format

- **WHEN** a lead's channel is `linkedin`
- **THEN** the draft SHALL be a single short message without a subject line, suitable for a LinkedIn connection request or InMail

<!-- @trace
source: demo-ready-refactor
updated: 2026-05-21
code:
  - .opencode/commands/spectra-audit.md
  - .opencode/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-archive.prompt.md
  - .opencode/commands/spectra-commit.md
  - __pycache__/pipeline.cpython-314.pyc
  - .opencode/skills/spectra-audit/SKILL.md
  - .github/prompts/spectra-audit.prompt.md
  - .opencode/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-archive/SKILL.md
  - .github/prompts/spectra-apply.prompt.md
  - .github/prompts/spectra-propose.prompt.md
  - .opencode/skills/spectra-debug/SKILL.md
  - .github/skills/spectra-commit/SKILL.md
  - .github/prompts/spectra-debug.prompt.md
  - __pycache__/ingestion.cpython-314.pyc
  - GEMINI.md
  - .opencode/commands/spectra-ask.md
  - .env.example
  - .github/prompts/spectra-discuss.prompt.md
  - .github/skills/spectra-propose/SKILL.md
  - .spectra.yaml
  - AGENTS.md
  - requirements.txt
  - .github/prompts/spectra-ask.prompt.md
  - .github/skills/spectra-audit/SKILL.md
  - pipeline.py
  - .github/prompts/spectra-commit.prompt.md
  - .opencode/skills/spectra-drift/SKILL.md
  - sample_leads.xml
  - .opencode/commands/spectra-propose.md
  - .opencode/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-discuss.md
  - .opencode/skills/spectra-commit/SKILL.md
  - .github/skills/spectra-debug/SKILL.md
  - __pycache__/app.cpython-314.pyc
  - CLAUDE.md
  - materials.json
  - .github/skills/spectra-ask/SKILL.md
  - .opencode/commands/spectra-drift.md
  - .github/skills/spectra-discuss/SKILL.md
  - .github/prompts/spectra-ingest.prompt.md
  - .opencode/commands/spectra-debug.md
  - .github/skills/spectra-ingest/SKILL.md
  - .github/skills/spectra-apply/SKILL.md
  - .opencode/skills/spectra-propose/SKILL.md
  - .github/skills/spectra-drift/SKILL.md
  - .opencode/skills/spectra-discuss/SKILL.md
  - app.py
  - .github/prompts/spectra-drift.prompt.md
  - .cursorrules
  - .opencode/commands/spectra-archive.md
  - ingestion.py
  - .opencode/commands/spectra-ingest.md
  - .opencode/commands/spectra-apply.md
-->