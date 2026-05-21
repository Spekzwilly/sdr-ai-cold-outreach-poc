# materials-catalog Specification

## Purpose

TBD - created by archiving change 'demo-ready-refactor'. Update Purpose after archive.

## Requirements

### Requirement: Repo-hosted materials catalog

The system SHALL load marketing materials from a `materials.json` file located in the project root at startup. The file SHALL contain a JSON array where each entry has four required string fields: `subject` (display name and match identifier), `link` (source URL), `summary` (matching brief for Claude), and `content` (full pitch narrative used during drafting). The system SHALL NOT provide a UI for uploading or editing materials.

#### Scenario: Catalog loaded successfully

- **WHEN** `materials.json` is present and well-formed at startup
- **THEN** the system SHALL parse all entries and make them available to the pipeline without displaying any materials upload UI

#### Scenario: Catalog file missing

- **WHEN** `materials.json` is absent from the project root
- **THEN** the system SHALL display a startup error message and SHALL block generation until the file is present

#### Scenario: Catalog file malformed

- **WHEN** `materials.json` contains invalid JSON or an entry is missing a required field
- **THEN** the system SHALL display an error message identifying the problem and SHALL block generation

##### Example: required fields validation

| Missing field | Expected error |
|---|---|
| `subject` | "materials.json entry N is missing required field: subject" |
| `summary` | "materials.json entry N is missing required field: summary" |
| `content` | "materials.json entry N is missing required field: content" |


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
### Requirement: Material summary used for matching, content used for drafting

The system SHALL pass each material's `summary` field (not `content`) to Claude during the match phase. The system SHALL pass the matched material's `content` field (not `summary`) to Claude during the draft phase. The `link` field SHALL be surfaced in the drawer UI as a source reference.

#### Scenario: Match phase uses summary only

- **WHEN** Claude performs material matching for a lead
- **THEN** the prompt SHALL contain all materials' `subject` and `summary` fields and SHALL NOT include the full `content` fields

#### Scenario: Draft phase uses content

- **WHEN** Claude drafts an outreach message for a lead
- **THEN** the prompt SHALL contain the matched material's full `content` field along with the lead profile and company research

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