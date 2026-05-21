## MODIFIED Requirements

### Requirement: Company research via web search

The system SHALL perform company research for each lead using Claude's native `web_search_20250305` server-side tool declared in the `tools` array of the `messages.create` call. The system SHALL NOT use the Tavily API. Claude SHALL autonomously search for recent public information about the lead's company and SHALL return a summary not exceeding 400 tokens covering what the company does, recent notable events, and inferred priorities relevant to an SDR.

#### Scenario: Successful company research

- **WHEN** Claude's web search returns results for a company name query
- **THEN** Claude SHALL produce a summary covering: what the company does, any recent notable events, and inferred pain points or priorities relevant to an SDR

#### Scenario: Web search returns no results

- **WHEN** Claude's web search finds no relevant results for a lead's company
- **THEN** the system SHALL proceed with only the lead's XML-provided fields as context and SHALL NOT fail the lead's pipeline

#### Scenario: Web search tool unavailable or fails

- **WHEN** the `web_search_20250305` tool call fails or returns an error
- **THEN** the system SHALL fall back to an empty research string and SHALL continue processing the lead without surfacing the error to the user

### Requirement: Material matching with reasoning

The system SHALL perform material matching as a distinct first phase, separate from drafting. Claude SHALL receive the lead profile, company research summary, and all materials' `subject` and `summary` fields in a single prompt. Claude SHALL return a structured JSON response identifying the best-fit material and providing 2–4 sentences of reasoning. The system SHALL NOT pass material `content` fields during the match phase.

#### Scenario: Best material selected with reasoning

- **WHEN** Claude evaluates an e-commerce lead against the materials catalog
- **THEN** Claude SHALL select the material whose summary best fits the lead's industry and inferred pain points, and SHALL return reasoning that references the lead's profile and the material's relevance

#### Scenario: Match phase structured output

- **WHEN** Claude completes material matching
- **THEN** the system SHALL parse a structured JSON response with fields: `lead_id`, `matched_material` (subject string), `reasoning` (string). If JSON parsing fails, the lead SHALL be marked as errored.

##### Example: match output shape

| Field | Type | Example value |
|---|---|---|
| `lead_id` | string | `"lead_3"` |
| `matched_material` | string | `"LANEIGE — Precision Audience Intelligence"` |
| `reasoning` | string | `"This beauty brand is struggling with slow segmentation..."` |

### Requirement: Channel-appropriate content drafting

The system SHALL perform content drafting as a distinct second phase, after matching. Claude SHALL receive the lead profile, company research, and the matched material's full `content` field. Email drafts SHALL include a subject line and body. LinkedIn drafts SHALL be concise (SHALL NOT exceed 300 characters) and SHALL NOT include a formal subject line. The matched material's `link` SHALL be included in email drafts as a call-to-action reference.

#### Scenario: Email draft format

- **WHEN** a lead's channel is `email`
- **THEN** the draft SHALL contain a `Subject:` line followed by a message body, and SHALL reference the material's `link` as a CTA

#### Scenario: LinkedIn draft format

- **WHEN** a lead's channel is `linkedin`
- **THEN** the draft SHALL be a single short message without a subject line, suitable for a LinkedIn connection request or InMail

### Requirement: Two-phase parallel lead processing

The system SHALL process all valid leads concurrently using asyncio. A semaphore SHALL cap concurrency at 5 simultaneous in-flight operations. Each lead SHALL complete the match phase before entering the draft phase. The system SHALL invoke the `on_result` callback twice per lead: once after the match phase completes (with `status: "drafting"`) and once after the draft phase completes (with `status: "pending"`). A failure in either phase SHALL mark the lead as errored without blocking other leads.

#### Scenario: Match phase callback fires first

- **WHEN** the match phase completes for a lead
- **THEN** the system SHALL invoke `on_result` with `matched_material`, `reasoning`, and `status: "drafting"`, causing the table row to populate immediately

#### Scenario: Draft phase callback fires second

- **WHEN** the draft phase completes for a lead
- **THEN** the system SHALL invoke `on_result` with the full draft and `status: "pending"`, updating the table row's Status to `Ready`

#### Scenario: Single lead failure does not block others

- **WHEN** one lead's API call fails in either phase
- **THEN** the system SHALL mark that lead's row as `Error` and SHALL continue processing all other leads

## REMOVED Requirements

### Requirement: Company research via Tavily

**Reason**: Replaced by Claude's native `web_search_20250305` tool, which eliminates a separate API key and SDK dependency while providing equivalent research capability.

**Migration**: Remove `_research_company` Tavily implementation and `tavily-python` from `requirements.txt`. Remove the Tavily API key input from the sidebar. Replace with the updated "Company research via web search" requirement above.

#### Scenario: Tavily integration no longer present

- **WHEN** the app is running after this change is applied
- **THEN** no Tavily API key field SHALL be visible in the sidebar and no `tavily-python` import SHALL exist in the codebase
