# lead-ingestion Specification

## Purpose

TBD - created by archiving change 'sdr-ai-cold-outreach-poc'. Update Purpose after archive.

## Requirements

### Requirement: XML leads file upload

The system SHALL display a Streamlit file uploader widget for leads to communicate the demo narrative (the user would normally upload a CRM export here). When the user interacts with the uploader, the system SHALL discard any uploaded file content and SHALL instead automatically load and parse the bundled `sample_leads.xml` file from the project root. All validation and warning behavior from the original requirement SHALL apply to the bundled file's contents.

#### Scenario: User interacts with uploader

- **WHEN** the user clicks the leads uploader or selects any file
- **THEN** the system SHALL parse `sample_leads.xml` from the project root and SHALL display a success banner showing the count of valid leads loaded (e.g., "4 leads loaded")

#### Scenario: Malformed bundled XML

- **WHEN** `sample_leads.xml` is not well-formed
- **THEN** the system SHALL display an error message and SHALL NOT proceed to generation

#### Scenario: Missing required field in a lead

- **WHEN** a `<lead>` element in `sample_leads.xml` is missing one or more required fields (`name`, `company`, `industry`, `channel`, `contact`)
- **THEN** the system SHALL display a warning listing the lead index and the missing fields, and SHALL skip that lead during processing

##### Example: field validation

| Lead index | Missing field | Expected behavior |
|------------|--------------|-------------------|
| 2 | `<contact>` | Warning: "Lead 2 (Acme Corp) missing: contact — skipped" |
| 5 | `<channel>` | Warning: "Lead 5 (Shopify) missing: channel — skipped" |

#### Scenario: Invalid channel value

- **WHEN** a lead's `<channel>` value is not `email` or `linkedin`
- **THEN** the system SHALL treat it as a validation error and skip that lead with a visible warning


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
### Requirement: Lead count cap enforcement

The system SHALL enforce a maximum of 20 leads per processing run. If the uploaded XML contains more than 20 lead entries, the system SHALL display a warning and SHALL process only the first 20.

#### Scenario: Oversized lead list

- **WHEN** the uploaded XML contains more than 20 valid leads
- **THEN** the system SHALL show a warning: "Only the first 20 leads will be processed in this PoC run" and SHALL truncate the list accordingly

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