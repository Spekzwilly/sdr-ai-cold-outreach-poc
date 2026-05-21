# outreach-delivery Specification

## Purpose

TBD - created by archiving change 'sdr-ai-cold-outreach-poc'. Update Purpose after archive.

## Requirements

### Requirement: LinkedIn copy-to-clipboard

For leads with `channel` = `linkedin`, the drawer SHALL display a `Copy Message` button that copies the approved draft text to the system clipboard.

#### Scenario: Copy button copies draft

- **WHEN** the user clicks `Copy Message` in the drawer for a LinkedIn lead
- **THEN** the approved (or edited) draft text SHALL be copied to the clipboard and the button label SHALL briefly change to `Copied!` as confirmation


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
### Requirement: LinkedIn open profile

For leads with `channel` = `linkedin`, the drawer SHALL display an `Open LinkedIn` button. If the lead's `contact` field is a LinkedIn URL, clicking the button SHALL open that URL in a new browser tab. If the `contact` field is not a LinkedIn URL, the button SHALL be disabled with a tooltip: "No LinkedIn URL provided for this lead."

#### Scenario: Valid LinkedIn URL present

- **WHEN** the lead's `contact` field is a LinkedIn profile URL
- **THEN** clicking `Open LinkedIn` SHALL open the URL in a new browser tab

#### Scenario: LinkedIn URL absent

- **WHEN** the lead's `contact` field is an email address or is empty
- **THEN** the `Open LinkedIn` button SHALL be disabled and display a tooltip explaining the missing URL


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
### Requirement: Email send via SendGrid (nice-to-have)

For leads with `channel` = `email`, the drawer SHALL display a `Send Email` button. This feature SHALL be active only when a `SENDGRID_API_KEY` environment variable is configured. When active, clicking the button SHALL send the approved draft to the lead's `contact` email address via the SendGrid API.

#### Scenario: SendGrid configured and email sent

- **WHEN** `SENDGRID_API_KEY` is set and the user clicks `Send Email`
- **THEN** the system SHALL send the email via SendGrid and display a success confirmation: "Email sent to [contact]"

#### Scenario: SendGrid not configured

- **WHEN** `SENDGRID_API_KEY` is not set
- **THEN** the `Send Email` button SHALL be disabled with a tooltip: "Configure SENDGRID_API_KEY to enable email sending"

#### Scenario: SendGrid API error

- **WHEN** the SendGrid API returns an error response
- **THEN** the system SHALL display an error message with the failure reason and SHALL NOT mark the lead as sent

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