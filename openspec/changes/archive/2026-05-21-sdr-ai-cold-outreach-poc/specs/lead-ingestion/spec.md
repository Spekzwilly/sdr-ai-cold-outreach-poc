## ADDED Requirements

### Requirement: XML leads file upload

The system SHALL accept an uploaded XML file containing a list of leads via the Streamlit file uploader. The XML SHALL conform to the following schema: a root `<leads>` element containing one or more `<lead>` child elements, each with `<name>`, `<company>`, `<industry>`, `<channel>` (value: `email` or `linkedin`), and `<contact>` (email address or LinkedIn URL) fields.

#### Scenario: Valid XML uploaded

- **WHEN** the user uploads a well-formed XML file matching the expected schema
- **THEN** the system SHALL parse all lead entries and display a success banner showing the count of leads loaded (e.g., "8 leads loaded")

#### Scenario: Malformed XML uploaded

- **WHEN** the user uploads an XML file that is not well-formed (parse error)
- **THEN** the system SHALL display an error message identifying the file as invalid XML and SHALL NOT proceed to the generation step

#### Scenario: Missing required field in a lead

- **WHEN** a `<lead>` element is missing one or more required fields (`name`, `company`, `industry`, `channel`, `contact`)
- **THEN** the system SHALL display a warning listing the lead index and the missing fields, and SHALL skip that lead during processing

##### Example: field validation

| Lead index | Missing field | Expected behavior |
|------------|--------------|-------------------|
| 2 | `<contact>` | Warning: "Lead 2 (Acme Corp) missing: contact — skipped" |
| 5 | `<channel>` | Warning: "Lead 5 (Shopify) missing: channel — skipped" |

#### Scenario: Invalid channel value

- **WHEN** a lead's `<channel>` value is not `email` or `linkedin`
- **THEN** the system SHALL treat it as a validation error and skip that lead with a visible warning

### Requirement: Marketing materials upload

The system SHALL accept one or more uploaded marketing material files (plain text `.txt` or PDF `.pdf`) via a multi-file uploader. Each uploaded file is treated as one distinct marketing material, identified by its filename.

#### Scenario: Materials uploaded successfully

- **WHEN** the user uploads one or more valid material files
- **THEN** the system SHALL display the list of uploaded material filenames and SHALL extract readable text from each file

#### Scenario: PDF text extraction

- **WHEN** a `.pdf` file is uploaded
- **THEN** the system SHALL extract the text content using `pdfplumber` and use the extracted text as the material body

#### Scenario: PDF extraction fails

- **WHEN** `pdfplumber` cannot extract text from a PDF (e.g., scanned image PDF)
- **THEN** the system SHALL display a warning for that file (e.g., "Could not extract text from material.pdf — will use filename only") and SHALL include only the filename as a placeholder in the prompt

### Requirement: Lead count cap enforcement

The system SHALL enforce a maximum of 20 leads per processing run. If the uploaded XML contains more than 20 lead entries, the system SHALL display a warning and SHALL process only the first 20.

#### Scenario: Oversized lead list

- **WHEN** the uploaded XML contains more than 20 valid leads
- **THEN** the system SHALL show a warning: "Only the first 20 leads will be processed in this PoC run" and SHALL truncate the list accordingly
