## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Marketing materials upload

**Reason**: Marketing materials are now sourced from the repo-hosted `materials.json` catalog. Runtime file upload is removed to simplify the demo and decouple material management from the application session.

**Migration**: Remove the multi-file uploader widget and `extract_material_text` function. Load materials at startup from `materials.json` via the `materials-catalog` capability.

#### Scenario: Materials upload widget no longer present

- **WHEN** the app is running after this change is applied
- **THEN** no multi-file materials uploader SHALL be visible in the sidebar and `extract_material_text` SHALL NOT exist in `ingestion.py`
