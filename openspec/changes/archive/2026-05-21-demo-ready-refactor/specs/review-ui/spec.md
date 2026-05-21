## MODIFIED Requirements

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

### Requirement: Discard action

The Discard action in the side drawer SHALL reset the lead's draft to the original AI-generated version and SHALL return the lead's Status to `Ready` (not `Pending`).

#### Scenario: Discard resets to Ready

- **WHEN** the user clicks Discard in the drawer
- **THEN** the lead's draft SHALL be reset to the original AI-generated text and the Status SHALL return to `Ready`
