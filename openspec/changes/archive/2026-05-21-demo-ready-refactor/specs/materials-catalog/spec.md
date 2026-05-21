## ADDED Requirements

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

### Requirement: Material summary used for matching, content used for drafting

The system SHALL pass each material's `summary` field (not `content`) to Claude during the match phase. The system SHALL pass the matched material's `content` field (not `summary`) to Claude during the draft phase. The `link` field SHALL be surfaced in the drawer UI as a source reference.

#### Scenario: Match phase uses summary only

- **WHEN** Claude performs material matching for a lead
- **THEN** the prompt SHALL contain all materials' `subject` and `summary` fields and SHALL NOT include the full `content` fields

#### Scenario: Draft phase uses content

- **WHEN** Claude drafts an outreach message for a lead
- **THEN** the prompt SHALL contain the matched material's full `content` field along with the lead profile and company research
