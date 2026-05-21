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

## 1. Materials Catalog

- [x] 1.1 Create `materials.json` in the project root following the `materials.json` shape from design.md — a repo-hosted `materials.json` catalog with 5 Appier case study entries (INNISFREE, 世邦旅遊, DK Shoes, LANEIGE, airbubu); each entry SHALL have `subject`, `link`, `summary`, and `content` fields; verify: JSON is valid and all 5 entries pass the required-fields check (`json.load` succeeds, all 4 fields present per entry)
- [x] 1.2 Implement `load_materials()` in `ingestion.py` (`ingestion.py` interface changes): reads `materials.json`, validates required fields on each entry, returns a list of dicts; satisfies the repo-hosted materials catalog requirement and the material summary used for matching, content used for drafting requirement by exposing all four fields; if the file is missing or malformed SHALL raise a descriptive `ValueError`; verify: call with valid file → list of 5 dicts; call with missing file → `ValueError`

## 2. Lead Ingestion Changes

- [x] 2.1 Implement simulated leads upload (`app.py` sidebar changes): the Streamlit file uploader widget is retained for the demo narrative but its callback calls `load_sample_leads()` regardless of uploaded file content (simulated leads upload design decision); this satisfies the XML leads file upload requirement; verify: interact with the uploader → "4 leads loaded" banner appears; the leads list matches `sample_leads.xml` contents (4 valid, 1 skipped with warning)
- [x] 2.2 Remove the marketing materials upload section (`app.py` sidebar changes, `ingestion.py` interface changes): remove the multi-file uploader from the sidebar and `extract_material_text` from `ingestion.py`; the app SHALL load materials via `load_materials()` at startup; satisfies the company research via Tavily removal acceptance criteria (no upload widget present); verify: app renders without any materials upload widget; `st.session_state.materials` is populated on startup from `materials.json`

## 3. AI Pipeline — Use Claude Native Web Search Instead of Tavily

- [x] 3.1 Implement company research via web search: use Claude native web search instead of Tavily by updating `_research_company` in `pipeline.py` (`pipeline.py` interface changes) to drop `tavily_key` and call `client.messages.create` with `tools=[{"type": "web_search_20250305"}]`; on web search tool failure the function SHALL return an empty string (web search tool unavailable or fails scenario); verify: call `_research_company("Shopify", client)` → non-empty summary returned; simulate tool failure → empty string, no exception
- [x] 3.2 Remove company research via Tavily from `app.py` sidebar (`app.py` sidebar changes) and `pipeline.py` (`pipeline.py` interface changes): remove Tavily key input from "0 · API Keys", drop `tavily_key` from `_run_generation` and `run_pipeline`, remove `tavily-python` from `requirements.txt`; satisfies acceptance criteria: app starts with only `ANTHROPIC_API_KEY` set; verify: app renders with only Anthropic and SendGrid fields; `run_pipeline` call site passes no Tavily key

## 4. AI Pipeline — Two-Phase Pipeline Split

- [x] 4.1 Implement material matching with reasoning as a standalone `_match_material(lead, research, materials, client)` function in `pipeline.py` enforcing that material summary used for matching: only `subject` and `summary` fields (not `content`) are sent to Claude; returns `{matched_material, reasoning}`; verify: call with a test lead and 5 materials → returns valid dict with `matched_material` matching one of the 5 subjects and non-empty `reasoning`
- [x] 4.2 Implement channel-appropriate content drafting as a standalone `_draft_message(lead, research, matched_material, style, client)` function enforcing that content used for drafting: the full `content` field is passed to Claude; email drafts SHALL contain `Subject:` and reference the material `link`; LinkedIn drafts SHALL be ≤300 chars; verify: call with an email lead → draft contains "Subject:"; call with a LinkedIn lead → draft length ≤300 characters
- [x] 4.3 Implement two-phase parallel lead processing in `run_pipeline` so it calls `on_result` twice per lead — after match (with `status: "drafting"`) and after draft (with `status: "pending"`); the semaphore SHALL remain capped at 5; a failure in either phase SHALL mark the lead as `Error` without blocking others; verify: run pipeline for 4 leads → `on_result` called 8 times total (2 per lead); force one lead's match to fail → that lead shows `Error`, other 3 complete normally

## 5. Review UI — Summary Table Status Column Values

- [x] 5.1 Update the summary table Status column values in `app.py` (app.py sidebar changes, status column values) to use two-phase statuses: `Matching…`, `Drafting…`, `Ready`, `✅ Approved`, `Error`; the Approve action SHALL set status to `✅ Approved`; the Discard action SHALL reset draft and set status to `Ready` (not `Pending`); verify: run generation → table rows progress Matching… → Drafting… → Ready; approve a row → ✅ Approved; discard → Ready
- [x] 5.2 Update the side drawer Discard action in `app.py` to reset the draft to the original AI-generated text and return Status to `Ready`; verify: edit a draft, click Discard → text area reverts to original, Status shows `Ready`
