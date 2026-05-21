# review-ui Specification

## Purpose

TBD - created by archiving change 'sdr-ai-cold-outreach-poc'. Update Purpose after archive.

## Requirements

### Requirement: Channel tabs

The system SHALL display generated results in two tabs: `Email` and `LinkedIn`. Each tab SHALL show only the leads whose `channel` field matches that tab. Tabs SHALL display a badge with the count of leads in each channel (e.g., `Email (5)`, `LinkedIn (3)`).

#### Scenario: Leads distributed across tabs

- **WHEN** results are generated for a mix of email and LinkedIn leads
- **THEN** email leads SHALL appear only in the Email tab and LinkedIn leads SHALL appear only in the LinkedIn tab

#### Scenario: Empty tab

- **WHEN** all leads belong to a single channel
- **THEN** the other tab SHALL be visible but SHALL display a message: "No leads for this channel"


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
### Requirement: Summary table

Each channel tab SHALL display a summary table with the following columns: Lead Name, Company, Category (industry), Matched Material (subject string from the catalog), Draft Preview (first 80 characters of the draft truncated with ellipsis, or `—` if draft not yet available), and Status. Clicking any non-error row SHALL open the side drawer for that lead.

The Status column SHALL use the following values reflecting the two-phase pipeline:

- `Matching…` — match phase in progress
- `Drafting…` — match complete, draft phase in progress
- `Ready` — both phases complete, draft available for review
- `✅ Approved` — user has approved the draft
- `Error` — pipeline failed for this lead

#### Scenario: Table row updates through phases

- **WHEN** the match phase completes for a lead
- **THEN** that lead's row SHALL appear in the table with Matched Material and reasoning populated and Status set to `Drafting…`

#### Scenario: Table row reaches Ready state

- **WHEN** the draft phase completes for a lead
- **THEN** that lead's row's Status SHALL update to `Ready` and Draft Preview SHALL populate with the first 80 characters of the draft

#### Scenario: Row click opens drawer

- **WHEN** the user clicks a table row with status `Ready` or `✅ Approved`
- **THEN** the side drawer SHALL update to display the full details for that lead

#### Scenario: Error row

- **WHEN** a lead's pipeline returned an error
- **THEN** that row's Status column SHALL display `Error` and the row SHALL NOT open a drawer on click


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
### Requirement: Side drawer with reasoning and editable draft

The review UI SHALL use a two-column layout (`st.columns([1, 2])`). The right column acts as the side drawer. It SHALL display the selected lead's: name and company as a header, matched material with reasoning explanation, and the full draft as an editable text area. It SHALL provide `Approve` and `Discard` action buttons.

#### Scenario: Drawer displays reasoning

- **WHEN** a lead row is selected
- **THEN** the drawer SHALL show the reasoning text under a "Why this material?" label before the draft

#### Scenario: Draft is editable

- **WHEN** the drawer is open
- **THEN** the user SHALL be able to edit the draft text inline in the text area before approving

#### Scenario: Approve action

- **WHEN** the user clicks Approve in the drawer
- **THEN** the lead's Status in the summary table SHALL update to `Approved` and the row SHALL be visually distinguished (e.g., highlighted or marked with a checkmark)

#### Scenario: Discard action

- **WHEN** the user clicks Discard in the drawer
- **THEN** the lead's draft SHALL be reset to the original AI-generated version and the Status SHALL return to `Pending`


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
### Requirement: Generation progress indicator

While leads are being processed, the system SHALL display a progress bar or spinner with a text label showing completion count (e.g., "Processing… 4 / 8 complete"). The table SHALL populate incrementally as each lead completes.

#### Scenario: Progress updates during generation

- **WHEN** generation is in progress
- **THEN** the UI SHALL update the progress count each time a lead's result becomes available, without requiring a full page reload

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