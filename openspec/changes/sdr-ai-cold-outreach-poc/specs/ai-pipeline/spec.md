## ADDED Requirements

### Requirement: Style parameter configuration

The system SHALL provide UI controls for the user to configure writing style parameters before generation: tone (`Professional`, `Friendly`, `Direct`), length (`Short` ~3 sentences, `Medium` ~5 sentences, `Long` ~8 sentences), and hook style (`Question`, `Observation`, `Compliment`). These parameters SHALL be injected into Claude's system prompt at generation time.

#### Scenario: Style parameters applied to draft

- **WHEN** the user selects `Friendly` tone, `Short` length, and `Question` hook, then clicks Generate
- **THEN** the drafted messages SHALL open with a question, be approximately 3 sentences long, and use a conversational tone

#### Scenario: Default style parameters

- **WHEN** the user does not change any style controls
- **THEN** the system SHALL default to `Professional` tone, `Medium` length, and `Observation` hook

### Requirement: Parallel lead processing

The system SHALL process all valid leads concurrently using asyncio. A semaphore SHALL cap concurrency at 5 simultaneous Claude API calls. The system SHALL display a progress indicator in the UI showing how many leads have completed (e.g., "Processing… 3 / 8 complete").

#### Scenario: All leads processed successfully

- **WHEN** the user clicks Generate with valid leads and materials uploaded
- **THEN** the system SHALL initiate parallel API calls for all leads and populate the review table as each lead completes, within a reasonable time (target: ≤30 seconds for 10 leads)

#### Scenario: Single lead failure does not block others

- **WHEN** one lead's API call fails (network error or Claude API error)
- **THEN** the system SHALL mark that lead's row with an error state and SHALL continue processing and displaying results for all other leads

### Requirement: Company research via web search

For each lead, the system SHALL call the Tavily search API to retrieve recent public information about the lead's company (e.g., recent news, product focus, company stage). The system SHALL pass the search results to Claude for summarization into a concise company context block (SHALL NOT exceed 400 tokens).

#### Scenario: Successful company research

- **WHEN** Tavily returns results for a company name query
- **THEN** Claude SHALL produce a summary covering: what the company does, any recent notable events, and inferred pain points or priorities relevant to an SDR

#### Scenario: Tavily returns no results

- **WHEN** Tavily returns an empty result set for a lead's company
- **THEN** the system SHALL proceed with only the lead's XML-provided fields (name, company, industry) as context and SHALL NOT fail the lead's pipeline

### Requirement: Material matching with reasoning

The system SHALL pass all marketing material texts and the enriched lead profile to Claude in a single prompt and SHALL instruct Claude to select the single best-fit material and provide a reasoning explanation of 2–4 sentences.

#### Scenario: Best material selected with reasoning

- **WHEN** Claude evaluates an e-commerce lead against a library of materials including a checkout optimization case study and a fintech compliance guide
- **THEN** Claude SHALL select the checkout optimization case study and SHALL return reasoning that references the lead's industry and the material's relevance

#### Scenario: Structured JSON output

- **WHEN** Claude completes material matching and draft generation
- **THEN** the system SHALL parse a structured JSON response with fields: `lead_id`, `matched_material` (filename), `reasoning` (string), `draft` (string). If JSON parsing fails, the lead SHALL be marked as errored.

##### Example: output shape

| Field | Type | Example value |
|-------|------|---------------|
| `lead_id` | string | `"lead_3"` |
| `matched_material` | string | `"checkout-case-study.pdf"` |
| `reasoning` | string | `"Sara's company is in e-commerce..."` |
| `draft` | string | `"Hi Sara, I noticed Shopify..."` |

### Requirement: Channel-appropriate content drafting

The system SHALL instruct Claude to produce draft content appropriate for the lead's preferred channel. Email drafts SHALL include a subject line and body. LinkedIn drafts SHALL be concise (SHALL NOT exceed 300 characters for the opening message) and SHALL NOT include a formal subject line.

#### Scenario: Email draft format

- **WHEN** a lead's channel is `email`
- **THEN** the draft SHALL contain a `Subject:` line followed by a message body

#### Scenario: LinkedIn draft format

- **WHEN** a lead's channel is `linkedin`
- **THEN** the draft SHALL be a single short message without a subject line, suitable for a LinkedIn connection request or InMail
