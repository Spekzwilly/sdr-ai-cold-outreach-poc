<!--
Each task description MUST state:
- the behavior or contract being delivered (what is observably true when the
  task is complete), and
- the verification target that proves completion (test, CLI invocation,
  analyzer check, manual assertion, or content review).

File paths are supporting context for locating the work, never the task
itself. "Edit file X" is not a valid task — it is missing both behavior and
verification.
-->

## 1. Project Setup

- [ ] 1.1 Initialize Python project with dependencies (streamlit, anthropic, tavily-python, sendgrid, pdfplumber, pydantic); verify: `pip install -r requirements.txt` succeeds without errors and `streamlit hello` renders a page
- [ ] 1.2 Implement environment variable loading for ANTHROPIC_API_KEY, TAVILY_API_KEY, and optional SENDGRID_API_KEY; app SHALL start without error when optional keys are absent and SHALL fail fast with a clear message when ANTHROPIC_API_KEY is missing; verify: run app without ANTHROPIC_API_KEY → startup error shown; run with only required key → app loads normally

## 2. Lead Ingestion

- [ ] 2.1 Implement XML leads file upload and parser so the system accepts an XML file matching the expected schema and displays a success banner with lead count; verify: upload valid XML → "N leads loaded" banner appears; upload malformed XML → error message shown, generation blocked
- [ ] 2.2 Implement lead field validation so leads with missing required fields (name, company, industry, channel, contact) or invalid channel values are skipped with a per-lead warning; verify: XML with one missing-contact lead → warning lists the lead and field, lead excluded from the processing list
- [ ] 2.3 Implement lead count cap enforcement at 20 leads so XML files with more than 20 valid leads are truncated with a visible warning; verify: upload XML with 25 leads → warning "Only the first 20 leads will be processed" appears and the leads list contains exactly 20 entries
- [ ] 2.4 Implement marketing materials upload (multi-file) with text extraction; .txt files are read directly, .pdf files are extracted via pdfplumber; extraction failures produce a per-file warning and fall back to filename-only; verify: upload one .txt and one scanned .pdf → .txt content extracted, .pdf shows extraction warning and continues

## 3. AI Pipeline

- [ ] 3.1 Implement style parameter configuration UI controls for Tone (Professional / Friendly / Direct), Length (Short / Medium / Long), and Hook (Question / Observation / Compliment) with defaults (Professional, Medium, Observation); use Streamlit for the UI controls; style parameters injected into system prompt at generation time; verify: controls render above Generate button; selecting Friendly + Short + Question and generating produces a shorter, conversational opening draft compared to Professional + Long + Observation
- [ ] 3.2 Implement company research via web search using Tavily for web search integration; each lead triggers a Tavily query for the company name and Claude summarizes results into a ≤400-token context block; when Tavily returns no results the pipeline continues with XML-only context; verify: run pipeline for a real company name → research summary is non-empty; run for an unknown company → pipeline completes without error using XML fields only
- [ ] 3.3 Implement material matching with reasoning using LLM-in-context matching over embeddings; all material texts plus the enriched lead profile are passed to Claude in a single prompt; Claude returns structured JSON with fields: lead_id, matched_material (filename), reasoning (2–4 sentences), draft; style parameters injected into system prompt at call time; verify: pipeline for a test lead returns valid parseable JSON with all four fields populated
- [ ] 3.4 Implement channel-appropriate content drafting so email drafts contain a "Subject:" line followed by a body, and LinkedIn drafts are a single message ≤300 characters without a subject line; verify: email lead draft contains "Subject:", LinkedIn lead draft has no subject line and character count ≤300
- [ ] 3.5 Implement parallel lead processing via parallel async processing per lead using asyncio.gather with a concurrency semaphore capped at 5; a single lead's API failure SHALL NOT block other leads from completing; verify: process 5 leads in parallel → all results appear; simulate one lead failure → remaining leads still complete and the failed lead shows an error state in the table

## 4. Review UI

- [ ] 4.1 Implement channel tabs (Email, LinkedIn) using Streamlit with lead count badges; each tab shows only leads matching that channel; empty tabs display "No leads for this channel"; verify: generate results for a mix of email and LinkedIn leads → each lead appears in only the correct tab; all-email run → LinkedIn tab shows the empty message
- [ ] 4.2 Implement summary table with columns Lead Name, Company, Category, Matched Material (clickable filename link), Draft Preview (first 80 characters with ellipsis), and Status (Pending / Approved / Error); clicking a non-error row updates the selected lead for the side drawer; verify: table renders all columns; clicking a row changes drawer content to match that lead
- [ ] 4.3 Implement side drawer with reasoning and editable draft using side drawer over inline row expansion (st.columns([1, 2]) two-column layout); the right column shows the selected lead's name/company header, "Why this material?" reasoning, and the full draft as an editable text area; verify: selecting a row populates the drawer with that lead's reasoning and full draft text
- [ ] 4.4 Implement Approve and Discard actions in the drawer; Approve updates the lead's Status to Approved with a visual distinction in the table row; Discard resets the draft to the original AI-generated text and returns Status to Pending; verify: approve a lead → table row shows Approved state; discard → draft text area resets to AI original
- [ ] 4.5 Implement generation progress indicator displaying "Processing… N / M complete" that updates as each lead completes; verify: during generation, the count increments with each completed lead result without a full page reload

## 5. Outreach Delivery

- [ ] 5.1 Implement LinkedIn copy-to-clipboard button that copies the current draft text and briefly changes label to "Copied!" as confirmation; verify: click Copy Message → clipboard contains the draft; button label changes to Copied! and reverts after ~2 seconds
- [ ] 5.2 Implement LinkedIn open profile button that opens the lead's contact URL in a new browser tab if the contact field is a LinkedIn URL; if contact is not a LinkedIn URL, the button is disabled with tooltip "No LinkedIn URL provided for this lead"; verify: lead with LinkedIn URL → new tab opens; lead with email contact → button is disabled
- [ ] 5.3 (Nice-to-have) Implement email send via SendGrid (nice-to-have) so the Send Email button is active only when SENDGRID_API_KEY is configured; success shows "Email sent to [contact]" confirmation; API error shows failure reason; missing key disables the button with tooltip "Configure SENDGRID_API_KEY to enable email sending"; verify: with API key configured → email sent and confirmation shown; without key → button is disabled with the expected tooltip
