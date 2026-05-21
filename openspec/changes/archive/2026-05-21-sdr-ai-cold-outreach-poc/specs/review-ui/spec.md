## ADDED Requirements

### Requirement: Channel tabs

The system SHALL display generated results in two tabs: `Email` and `LinkedIn`. Each tab SHALL show only the leads whose `channel` field matches that tab. Tabs SHALL display a badge with the count of leads in each channel (e.g., `Email (5)`, `LinkedIn (3)`).

#### Scenario: Leads distributed across tabs

- **WHEN** results are generated for a mix of email and LinkedIn leads
- **THEN** email leads SHALL appear only in the Email tab and LinkedIn leads SHALL appear only in the LinkedIn tab

#### Scenario: Empty tab

- **WHEN** all leads belong to a single channel
- **THEN** the other tab SHALL be visible but SHALL display a message: "No leads for this channel"

### Requirement: Summary table

Each channel tab SHALL display a summary table with the following columns: Lead Name, Company, Category (industry), Matched Material (displayed as a clickable filename link), Draft Preview (first 80 characters of the draft, truncated with ellipsis), and Status (`Pending`, `Approved`, `Error`). Clicking any non-error row SHALL open the side drawer for that lead.

#### Scenario: Table populated after generation

- **WHEN** generation completes
- **THEN** every successfully processed lead SHALL appear as a row in the summary table with all columns populated

#### Scenario: Row click opens drawer

- **WHEN** the user clicks a table row
- **THEN** the side drawer SHALL update to display the full details for that lead

#### Scenario: Error row

- **WHEN** a lead's pipeline returned an error
- **THEN** that row's Status column SHALL display `Error` and the row SHALL NOT open a drawer on click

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

### Requirement: Generation progress indicator

While leads are being processed, the system SHALL display a progress bar or spinner with a text label showing completion count (e.g., "Processing… 4 / 8 complete"). The table SHALL populate incrementally as each lead completes.

#### Scenario: Progress updates during generation

- **WHEN** generation is in progress
- **THEN** the UI SHALL update the progress count each time a lead's result becomes available, without requiring a full page reload
